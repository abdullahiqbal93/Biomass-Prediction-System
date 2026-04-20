"""
Test-Time Augmentation (TTA) for CSIRO Biomass Competition.

This module implements TTA strategies to improve prediction accuracy by averaging
predictions across multiple augmented versions of each test image.
"""

import os
import pandas as pd
import numpy as np
import torch
import torch.nn.functional as F
from torch.utils.data import DataLoader
from torchvision import transforms
from PIL import Image
from tqdm import tqdm

from model import create_model, load_checkpoint
from dataset import BiomassDataset


class TTATransform:
    """
    Test-Time Augmentation transform wrapper.
    
    Why TTA Improves Leaderboard Score:
    -----------------------------------
    1. **Reduces Prediction Variance**: By averaging predictions across different
       views of the same image, TTA reduces the impact of random noise and model
       uncertainty, leading to more stable and reliable predictions.
    
    2. **Captures Multiple Perspectives**: Agricultural images may have different
       patterns visible from different orientations. Horizontal and vertical flips
       simulate viewing the pasture from different angles, helping the model capture
       all relevant biomass features.
    
    3. **Exploits Model Invariance**: Although the model is trained on augmented data,
       it may not be perfectly invariant to all transformations. TTA explicitly
       enforces this invariance at test time.
    
    4. **No Additional Training**: TTA improves performance without requiring more
       training data or longer training time. It's a pure inference-time technique
       that leverages existing model capacity.
    
    5. **Proven Effectiveness**: TTA typically provides 0.5-2% improvement in R²
       score on Kaggle competitions, which can be the difference between medal zones.
       For biomass estimation, averaging reduces outlier predictions that would
       negatively impact the weighted R² score.
    
    6. **Symmetry in Pasture Images**: Pastures have relatively uniform texture in
       all directions. Flipping the image doesn't change the actual biomass, so
       predictions should be consistent. TTA helps enforce this physical constraint.
    
    Attributes:
        base_transform (callable): Base preprocessing transform (resize, normalize).
        augmentations (list): List of augmentation transforms to apply.
    """
    
    def __init__(self, base_transform=None):
        """
        Initialize TTA transform.
        
        Args:
            base_transform (callable, optional): Base transform to apply before
                augmentation. If None, uses default validation transforms.
        """
        if base_transform is None:
            # Default validation transform (same as training validation)
            self.base_transform = transforms.Compose([
                transforms.Resize((380, 380)),
                transforms.ToTensor(),
                transforms.Normalize(
                    mean=[0.485, 0.456, 0.406],
                    std=[0.229, 0.224, 0.225]
                )
            ])
        else:
            self.base_transform = base_transform
        
        # Define TTA augmentations
        # We use horizontal and vertical flips as they preserve biomass amount
        # while providing different views of the pasture
        self.augmentations = [
            ('original', lambda x: x),
            ('hflip', transforms.functional.hflip),
            ('vflip', transforms.functional.vflip),
            ('hflip_vflip', lambda x: transforms.functional.vflip(transforms.functional.hflip(x)))
        ]
    
    def __call__(self, image):
        """
        Apply all TTA transforms to an image.
        
        Args:
            image (PIL.Image): Input image.
            
        Returns:
            list: List of (name, transformed_tensor) tuples.
        """
        augmented_images = []
        
        for aug_name, aug_func in self.augmentations:
            # Apply augmentation to PIL image
            aug_image = aug_func(image)
            
            # Apply base transform (resize, normalize)
            aug_tensor = self.base_transform(aug_image)
            
            augmented_images.append((aug_name, aug_tensor))
        
        return augmented_images


def predict_with_tta(model, image_tensor, device, tta_mode='simple'):
    """
    Generate prediction with Test-Time Augmentation.
    
    This function applies multiple augmentations to a single image and averages
    the predictions to get more robust final predictions for all 5 targets.
    
    Args:
        model (nn.Module): Trained model for inference.
        image_tensor (torch.Tensor): Input image tensor (3, H, W).
        device (torch.device): Device to run inference on.
        tta_mode (str, optional): TTA strategy. Options:
            - 'simple': Original + horizontal flip (2 predictions)
            - 'full': All 4 augmentations (original, hflip, vflip, both)
            Default is 'simple'.
            
    Returns:
        np.ndarray: Averaged predictions for all 5 targets, shape (5,).
    """
    model.eval()
    predictions = []
    
    # Define augmentations based on TTA mode
    if tta_mode == 'simple':
        augmentations = [
            lambda x: x,  # Original
            lambda x: torch.flip(x, dims=[2])  # Horizontal flip
        ]
    elif tta_mode == 'full':
        augmentations = [
            lambda x: x,  # Original
            lambda x: torch.flip(x, dims=[2]),  # Horizontal flip
            lambda x: torch.flip(x, dims=[1]),  # Vertical flip
            lambda x: torch.flip(torch.flip(x, dims=[2]), dims=[1])  # Both
        ]
    else:
        raise ValueError(f"Unknown TTA mode: {tta_mode}")
    
    # Generate predictions for each augmentation
    with torch.no_grad():
        for aug_func in augmentations:
            # Apply augmentation
            aug_tensor = aug_func(image_tensor)
            
            # Add batch dimension and move to device
            aug_batch = aug_tensor.unsqueeze(0).to(device)
            
            # Generate prediction - shape: (1, 5)
            output = model(aug_batch)
            prediction = output.squeeze(0).cpu().numpy()  # Shape: (5,)
            
            predictions.append(prediction)
    
    # Average predictions across all augmentations
    # Shape: (n_augmentations, 5) -> (5,)
    avg_prediction = np.mean(predictions, axis=0)
    
    return avg_prediction


def generate_tta_predictions(
    model,
    test_loader,
    device,
    tta_mode='simple',
    verbose=True
):
    """
    Generate predictions with TTA for entire test set.
    
    This function processes all test images with TTA and returns averaged
    predictions for all 5 biomass components. Memory-efficient implementation.
    
    Args:
        model (nn.Module): Trained model for inference.
        test_loader (DataLoader): DataLoader for test data.
        device (torch.device): Device to run inference on.
        tta_mode (str, optional): TTA strategy ('simple' or 'full').
            Default is 'simple' for memory efficiency.
        verbose (bool, optional): Whether to show progress bar. Default is True.
        
    Returns:
        tuple: A tuple containing:
            - predictions (list): List of predictions (one per row/target).
            - sample_ids (list): Corresponding sample IDs.
    """
    model.eval()
    
    all_predictions = []
    all_sample_ids = []
    
    # Target names in model output order
    target_names = ['Dry_Green_g', 'Dry_Dead_g', 'Dry_Clover_g', 'GDM_g', 'Dry_Total_g']
    
    # Progress bar
    pbar = tqdm(test_loader, desc=f'TTA Inference ({tta_mode})') if verbose else test_loader
    
    # Process each batch with TTA
    for batch_idx, (images, targets) in enumerate(pbar):
        # Process each image individually to save memory
        for i in range(len(images)):
            image_tensor = images[i]
            
            # Generate TTA prediction for single image - shape: (5,)
            avg_preds = predict_with_tta(model, image_tensor, device, tta_mode)
            
            # Get image ID
            dataset_idx = batch_idx * test_loader.batch_size + i
            if dataset_idx < len(test_loader.dataset):
                image_id = test_loader.dataset.get_image_id(dataset_idx)
                
                # Create one row per target
                for j, target_name in enumerate(target_names):
                    sample_id = f"{image_id}__{target_name}"
                    prediction = float(avg_preds[j])
                    
                    all_sample_ids.append(sample_id)
                    all_predictions.append(prediction)
        
        # Update progress bar
        if verbose and len(all_predictions) > 0:
            pbar.set_postfix({'last_pred': f'{all_predictions[-1]:.2f}'})
    
    return all_predictions, all_sample_ids


def create_tta_submission(
    test_csv_path,
    checkpoint_path,
    output_path='../data/submission_tta.csv',
    root_dir='../data',  # CSV contains folder prefix
    batch_size=4,
    tta_mode='simple',
    device=None
):
    """
    Create Kaggle submission with Test-Time Augmentation.
    
    This is the main function to generate TTA predictions for submission.
    It provides improved accuracy over standard inference by averaging
    predictions across multiple augmented views of each image.
    
    Args:
        test_csv_path (str): Path to test.csv file.
        checkpoint_path (str): Path to trained model checkpoint.
        output_path (str, optional): Path to save submission file.
            Default is '../data/submission_tta.csv'.
        root_dir (str, optional): Root directory containing test images.
            Default is '../data/test'.
        batch_size (int, optional): Batch size for loading images. Default is 4.
            Note: TTA processes images individually to save memory.
        tta_mode (str, optional): TTA strategy ('simple' or 'full').
            - 'simple': 2 augmentations (faster, memory-efficient)
            - 'full': 4 augmentations (better accuracy, more memory)
            Default is 'simple'.
        device (str or torch.device, optional): Device for inference.
            Auto-detects if None.
    """
    print("="*60)
    print("CSIRO Biomass Competition - TTA Inference Pipeline")
    print("="*60)
    
    # Determine device
    if device is None:
        device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    else:
        device = torch.device(device)
    
    print(f"Device: {device}")
    print(f"TTA Mode: {tta_mode}")
    if tta_mode == 'simple':
        print("  → Using 2 augmentations (original + hflip)")
        print("  → Memory-efficient for GTX 1650")
    elif tta_mode == 'full':
        print("  → Using 4 augmentations (all flips)")
        print("  → Best accuracy, higher memory usage")
    
    # Load test data
    print(f"\nLoading test data from: {test_csv_path}")
    test_df = pd.read_csv(test_csv_path)
    print(f"Test samples: {len(test_df)}")
    
    # Create test dataset
    print("\nCreating test dataset...")
    test_dataset = BiomassDataset(
        csv_file=test_csv_path,
        root_dir=root_dir,
        is_training=False  # Use validation transforms
    )
    
    # Create test DataLoader
    test_loader = DataLoader(
        test_dataset,
        batch_size=batch_size,
        shuffle=False,
        num_workers=0,
        pin_memory=True if torch.cuda.is_available() else False
    )
    print(f"Test batches: {len(test_loader)}")
    
    # Load model
    print(f"\nLoading model from: {checkpoint_path}")
    model, _ = create_model(pretrained=True, device=device)
    model = load_checkpoint(model, checkpoint_path, device)
    print("Model loaded successfully")
    
    # Generate TTA predictions
    print("\nGenerating TTA predictions...")
    print("Note: TTA processes images individually for memory efficiency")
    predictions, sample_ids = generate_tta_predictions(
        model, test_loader, device, tta_mode=tta_mode, verbose=True
    )
    print(f"Generated {len(predictions)} TTA predictions")
    
    # Create submission DataFrame
    print("\nCreating submission file...")
    submission_df = pd.DataFrame({
        'sample_id': sample_ids,
        'target': predictions
    })
    
    # Verify format
    assert len(submission_df) == len(test_df), \
        f"Prediction count mismatch: {len(submission_df)} vs {len(test_df)}"
    
    # Save submission
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    submission_df.to_csv(output_path, index=False)
    
    print(f"\n{'='*60}")
    print("TTA Submission file created successfully!")
    print(f"{'='*60}")
    print(f"File saved to: {output_path}")
    print(f"Total predictions: {len(submission_df)}")
    print(f"\nFirst 5 rows:")
    print(submission_df.head())
    print(f"\nPrediction statistics:")
    print(submission_df['target'].describe())
    print(f"\n{'='*60}")
    print("TTA Benefits:")
    print("  ✓ More robust predictions through averaging")
    print("  ✓ Expected R² improvement: 0.005-0.020")
    print("  ✓ Better handling of edge cases and outliers")
    print(f"{'='*60}\n")


if __name__ == '__main__':
    """
    Main execution: Generate TTA predictions for Kaggle submission.
    """
    # Configuration
    TEST_CSV = '../data/test.csv'
    ROOT_DIR = '../data'  # CSV contains 'test/ID123.jpg'
    CHECKPOINT = '../models/best_model.pth'
    OUTPUT_PATH = '../data/submission_tta.csv'
    BATCH_SIZE = 4
    TTA_MODE = 'simple'  # Use 'full' for maximum accuracy
    
    # Verify files exist
    if not os.path.exists(TEST_CSV):
        print(f"Error: Test CSV not found at {TEST_CSV}")
        exit(1)
    
    if not os.path.exists(CHECKPOINT):
        print(f"Error: Model checkpoint not found at {CHECKPOINT}")
        exit(1)
    
    # Generate TTA submission
    create_tta_submission(
        test_csv_path=TEST_CSV,
        checkpoint_path=CHECKPOINT,
        output_path=OUTPUT_PATH,
        root_dir=ROOT_DIR,
        batch_size=BATCH_SIZE,
        tta_mode=TTA_MODE
    )
    
    print("\nNext steps:")
    print("1. Compare TTA predictions with standard inference")
    print("2. Upload to Kaggle via notebook")
    print("3. Check if TTA improves your leaderboard score")
    print("\nTip: TTA typically adds 0.5-2% R² improvement!")
    print("Good luck! 🍀")
