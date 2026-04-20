"""
Inference script for CSIRO Biomass Competition.

This module generates predictions on the test set using a trained model
and creates a submission file in the required Kaggle format.
"""

import os
import pandas as pd
import torch
from torch.utils.data import DataLoader
from tqdm import tqdm

from model import create_model, load_checkpoint
from dataset import BiomassDataset


def generate_predictions(model, test_loader, device):
    """
    Generate predictions for the test dataset.
    
    This function runs inference on all test images and returns predictions
    for all 5 biomass components. It uses the same validation-mode transforms
    (no augmentation) to ensure consistency.
    
    Args:
        model (nn.Module): Trained model for inference.
        test_loader (DataLoader): DataLoader for test data.
        device (torch.device): Device to run inference on (cuda or cpu).
        
    Returns:
        tuple: A tuple containing:
            - predictions (list): List of predicted biomass values (one per row).
            - sample_ids (list): Corresponding sample IDs from test set.
    """
    # Set model to evaluation mode
    model.eval()
    
    all_predictions = []
    all_sample_ids = []
    
    # Progress bar for inference
    pbar = tqdm(test_loader, desc='Generating predictions')
    
    # Target names in model output order
    target_names = ['Dry_Green_g', 'Dry_Dead_g', 'Dry_Clover_g', 'GDM_g', 'Dry_Total_g']
    
    # Disable gradient computation
    with torch.no_grad():
        for batch_idx, (images, targets) in enumerate(pbar):
            # Move images to device
            images = images.to(device)
            
            # Forward pass - outputs shape: (batch_size, 5)
            outputs = model(images)
            
            # Move predictions to CPU
            batch_predictions = outputs.cpu().numpy()
            
            # For each image in batch, create 5 rows (one per target)
            for i in range(len(images)):
                dataset_idx = batch_idx * test_loader.batch_size + i
                if dataset_idx < len(test_loader.dataset):
                    # Get image ID
                    image_id = test_loader.dataset.get_image_id(dataset_idx)
                    
                    # Get predictions for this image: shape (5,)
                    image_preds = batch_predictions[i]
                    
                    # Create one row per target
                    for j, target_name in enumerate(target_names):
                        sample_id = f"{image_id}__{target_name}"
                        prediction = float(image_preds[j])
                        
                        all_sample_ids.append(sample_id)
                        all_predictions.append(prediction)
    
    return all_predictions, all_sample_ids


def create_submission_file(
    test_csv_path,
    checkpoint_path,
    output_path='../data/submission.csv',
    root_dir='../data',  # CSV contains folder prefix
    batch_size=4,
    device=None
):
    """
    Create a Kaggle submission file from test predictions.
    
    This function orchestrates the complete inference pipeline:
    1. Loads the test CSV file
    2. Creates a test DataLoader with validation transforms (no augmentation)
    3. Loads the trained model from checkpoint
    4. Generates predictions on all test images
    5. Creates submission CSV in Kaggle format (sample_id, target)
    
    Args:
        test_csv_path (str): Path to test.csv file.
        checkpoint_path (str): Path to trained model checkpoint.
        output_path (str, optional): Path to save submission file. 
            Default is '../data/sample_submission.csv'.
        root_dir (str, optional): Root directory (CSV contains folder prefix).
            Default is '../data'.
        batch_size (int, optional): Batch size for inference. Default is 4.
        device (str or torch.device, optional): Device for inference.
            Auto-detects if None.
    """
    print("="*60)
    print("CSIRO Biomass Competition - Inference Pipeline")
    print("="*60)
    
    # Step 1: Determine device (GPU preferred for faster inference)
    if device is None:
        device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    else:
        device = torch.device(device)
    print(f"Device: {device}")
    
    # Step 2: Load test CSV
    # The test CSV contains sample_id, image_path, and target_name columns
    # Each unique image appears 5 times (once per target_name)
    print(f"\nLoading test data from: {test_csv_path}")
    test_df = pd.read_csv(test_csv_path)
    print(f"Test rows: {len(test_df)}")
    
    # Count unique images
    test_df['image_id'] = test_df['sample_id'].str.split('__').str[0]
    unique_images = test_df['image_id'].nunique()
    print(f"Unique images: {unique_images}")
    print(f"Expected predictions: {len(test_df)} (5 per image)")
    
    # Step 3: Create test dataset with validation transforms
    # is_training=False ensures no data augmentation is applied
    # This maintains consistency with validation and ensures reproducible predictions
    print("\nCreating test dataset...")
    test_dataset = BiomassDataset(
        csv_file=test_csv_path,
        root_dir=root_dir,
        is_training=False  # Use validation transforms (no augmentation)
    )
    
    # Step 4: Create test DataLoader
    # shuffle=False ensures predictions align with sample IDs in order
    # pin_memory=True speeds up GPU data transfer
    test_loader = DataLoader(
        test_dataset,
        batch_size=batch_size,
        shuffle=False,  # IMPORTANT: Don't shuffle for consistent ordering
        num_workers=0,  # Use 0 for Windows compatibility
        pin_memory=True if torch.cuda.is_available() else False
    )
    print(f"Test batches: {len(test_loader)}")
    
    # Step 5: Load trained model from checkpoint
    print(f"\nLoading model from: {checkpoint_path}")
    model, _ = create_model(pretrained=True, device=device)
    model = load_checkpoint(model, checkpoint_path, device)
    print("Model loaded successfully")
    
    # Step 6: Generate predictions on test set
    print("\nGenerating predictions...")
    predictions, sample_ids = generate_predictions(model, test_loader, device)
    print(f"Generated {len(predictions)} predictions")
    
    # Step 7: Create submission DataFrame
    # Kaggle requires exactly two columns: sample_id and target
    print("\nCreating submission file...")
    submission_df = pd.DataFrame({
        'sample_id': sample_ids,
        'target': predictions
    })
    
    # Verify submission format
    assert len(submission_df) == len(test_df), \
        f"Prediction count mismatch: {len(submission_df)} vs {len(test_df)}"
    assert list(submission_df.columns) == ['sample_id', 'target'], \
        "Submission must have columns: sample_id, target"
    
    # Step 8: Save submission file
    # Ensure output directory exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    submission_df.to_csv(output_path, index=False)
    
    print(f"\n{'='*60}")
    print("Submission file created successfully!")
    print(f"{'='*60}")
    print(f"File saved to: {output_path}")
    print(f"Total predictions: {len(submission_df)}")
    print(f"\nFirst 5 rows:")
    print(submission_df.head())
    print(f"\nPrediction statistics:")
    print(submission_df['target'].describe())
    print(f"\n{'='*60}")
    print("Ready to submit to Kaggle!")
    print(f"{'='*60}\n")


def predict_single_image(model, image_path, device, transform=None):
    """
    Generate prediction for a single image.
    
    This is useful for debugging or testing the model on individual images.
    
    Args:
        model (nn.Module): Trained model.
        image_path (str): Path to the image file.
        device (torch.device): Device to run inference on.
        transform (callable, optional): Transform to apply to image.
            If None, uses default validation transforms.
            
    Returns:
        float: Predicted biomass value.
    """
    from PIL import Image
    from torchvision import transforms
    
    # Set model to evaluation mode
    model.eval()
    
    # Load and preprocess image
    image = Image.open(image_path).convert('RGB')
    
    # Apply transforms (same as validation)
    if transform is None:
        transform = transforms.Compose([
            transforms.Resize((380, 380)),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            )
        ])
    
    image_tensor = transform(image).unsqueeze(0)  # Add batch dimension
    image_tensor = image_tensor.to(device)
    
    # Generate prediction
    with torch.no_grad():
        output = model(image_tensor)
        prediction = output.item()
    
    return prediction


if __name__ == '__main__':
    """
    Main execution: Generate predictions for Kaggle submission.
    """
    # Configuration
    TEST_CSV = '../data/test.csv'
    ROOT_DIR = '../data'  # CSV contains 'test/ID123.jpg'
    CHECKPOINT = '../models/best_model.pth'  # Use best validation model
    OUTPUT_PATH = '../data/submission.csv'  # Must be named 'submission.csv' for Kaggle
    BATCH_SIZE = 4  # Same as training
    
    # Verify files exist
    if not os.path.exists(TEST_CSV):
        print(f"Error: Test CSV not found at {TEST_CSV}")
        print("Please ensure test.csv is in the data directory")
        exit(1)
    
    if not os.path.exists(CHECKPOINT):
        print(f"Error: Model checkpoint not found at {CHECKPOINT}")
        print("Please train the model first using train.py")
        exit(1)
    
    # Generate submission
    create_submission_file(
        test_csv_path=TEST_CSV,
        checkpoint_path=CHECKPOINT,
        output_path=OUTPUT_PATH,
        root_dir=ROOT_DIR,
        batch_size=BATCH_SIZE
    )
    
    print("\nNext steps:")
    print("1. Review the predictions in submission.csv")
    print("2. Rename to 'submission.csv' if different (REQUIRED by Kaggle)")
    print("3. Upload to Kaggle via notebook (internet disabled during inference)")
    print("4. Submit to competition leaderboard")
    print("\nGood luck! 🍀")
