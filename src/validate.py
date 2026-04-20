"""
Validation and evaluation metrics for CSIRO Biomass Competition.

This module provides validation functions and metric calculations including RMSE
and the competition's Weighted R² Score.
"""

import torch
import torch.nn as nn
from tqdm import tqdm
import numpy as np


def calculate_rmse(predictions, targets):
    """
    Calculate Root Mean Squared Error (RMSE).
    
    RMSE is used for biomass regression because:
    1. **Interpretability**: RMSE is in the same units as the target variable (grams),
       making it easy to understand the average prediction error in practical terms.
    
    2. **Sensitivity to Large Errors**: RMSE penalizes large errors more heavily due
       to squaring, which is important in biomass estimation where large errors could
       lead to poor grazing management decisions.
    
    3. **Standard Practice**: RMSE is widely used in agriculture and environmental
       sciences for regression tasks, making results comparable to existing literature.
    
    4. **Optimization Compatibility**: RMSE (or MSE) is differentiable and convex,
       making it well-suited for gradient-based optimization during training.
    
    5. **Physical Meaning**: For biomass prediction, RMSE tells farmers the expected
       error in grams when estimating pasture biomass, directly informing their
       stocking rate and grazing decisions.
    
    Args:
        predictions (torch.Tensor or np.ndarray): Predicted values.
        targets (torch.Tensor or np.ndarray): Ground truth values.
        
    Returns:
        float: Root Mean Squared Error.
    """
    if isinstance(predictions, torch.Tensor):
        predictions = predictions.cpu().numpy()
    if isinstance(targets, torch.Tensor):
        targets = targets.cpu().numpy()
    
    mse = np.mean((predictions - targets) ** 2)
    rmse = np.sqrt(mse)
    return rmse


def calculate_weighted_r2(predictions, targets, weights=None):
    """
    Calculate Weighted R² Score as per competition metric.
    
    The competition uses a weighted R² where different biomass components have
    different importance weights:
    - Dry_Total_g: 0.5 (most important - total biomass)
    - GDM_g: 0.2 (green dry matter)
    - Dry_Green_g, Dry_Dead_g, Dry_Clover_g: 0.1 each
    
    Formula: R²_w = 1 - (SS_res / SS_tot)
    Where:
    - SS_res = Σ w_j * (y_j - ŷ_j)²  (Weighted Residual Sum of Squares)
    - SS_tot = Σ w_j * (y_j - ȳ_w)²  (Weighted Total Sum of Squares)
    - ȳ_w = Σ w_j * y_j / Σ w_j     (Weighted mean)
    
    Args:
        predictions (np.ndarray): Predicted values of shape (n_samples, 5).
        targets (np.ndarray): Ground truth values of shape (n_samples, 5).
        weights (np.ndarray, optional): Per-target weights. If None, uses competition weights.
        
    Returns:
        float: Weighted R² Score.
    """
    if isinstance(predictions, torch.Tensor):
        predictions = predictions.cpu().numpy()
    if isinstance(targets, torch.Tensor):
        targets = targets.cpu().numpy()
    
    # Default competition weights: [Dry_Green_g, Dry_Dead_g, Dry_Clover_g, GDM_g, Dry_Total_g]
    if weights is None:
        weights = np.array([0.1, 0.1, 0.1, 0.2, 0.5])
    
    # Flatten arrays and repeat weights for each sample
    # Shape: (n_samples * 5,)
    predictions_flat = predictions.flatten()
    targets_flat = targets.flatten()
    weights_flat = np.tile(weights, len(predictions))
    
    # Calculate weighted mean
    weighted_mean = np.sum(weights_flat * targets_flat) / np.sum(weights_flat)
    
    # Calculate weighted residual sum of squares
    ss_res = np.sum(weights_flat * (targets_flat - predictions_flat) ** 2)
    
    # Calculate weighted total sum of squares
    ss_tot = np.sum(weights_flat * (targets_flat - weighted_mean) ** 2)
    
    # Calculate R²
    if ss_tot == 0:
        return 0.0
    
    r2_weighted = 1 - (ss_res / ss_tot)
    return r2_weighted


def validate_epoch(model, val_loader, device):
    """
    Validate the model on the validation set and calculate RMSE.
    
    This function:
    1. Sets model to evaluation mode (disables dropout, batch norm updates)
    2. Disables gradient computation for memory efficiency
    3. Moves data to GPU for faster inference
    4. Calculates RMSE to track prediction accuracy in grams
    
    Args:
        model (nn.Module): The trained model to evaluate.
        val_loader (DataLoader): DataLoader for validation data.
        device (torch.device): Device to run validation on (cuda or cpu).
        
    Returns:
        tuple: A tuple containing:
            - rmse (float): Root Mean Squared Error on validation set.
            - predictions (np.ndarray): All predictions concatenated.
            - targets (np.ndarray): All ground truth values concatenated.
    """
    # Set model to evaluation mode
    # This disables dropout and sets batch normalization to use running statistics
    # instead of batch statistics, ensuring consistent predictions
    model.eval()
    
    all_predictions = []
    all_targets = []
    
    # Progress bar for validation
    pbar = tqdm(val_loader, desc='Validation')
    
    # Disable gradient computation
    # torch.no_grad() reduces memory consumption and speeds up computation
    # since we don't need gradients during validation
    with torch.no_grad():
        for images, targets in pbar:
            # Move images and targets to GPU for faster inference
            # GPU acceleration is crucial for processing large batches of images
            images = images.to(device)
            targets = targets.to(device)
            
            # Forward pass - no mixed precision needed for validation
            # Model outputs predictions in shape (batch_size, 1)
            outputs = model(images)
            
            # Collect predictions and targets for metric calculation
            # Move to CPU and convert to numpy for metric computation
            all_predictions.append(outputs.squeeze().cpu())
            all_targets.append(targets.cpu())
    
    # Concatenate all batches
    all_predictions = torch.cat(all_predictions).numpy()
    all_targets = torch.cat(all_targets).numpy()
    
    # Calculate RMSE
    # RMSE provides an interpretable measure of prediction error in grams,
    # which directly informs farmers about the accuracy of biomass estimates
    rmse = calculate_rmse(all_predictions, all_targets)
    
    return rmse, all_predictions, all_targets


def validate_with_metrics(model, val_loader, device, epoch=None):
    """
    Comprehensive validation with multiple metrics.
    
    This function calculates RMSE, competition Weighted R², and other
    useful metrics for biomass regression analysis.
    
    Args:
        model (nn.Module): The trained model to evaluate.
        val_loader (DataLoader): DataLoader for validation data.
        device (torch.device): Device to run validation on.
        epoch (int, optional): Current epoch number for display.
        
    Returns:
        dict: Dictionary containing all calculated metrics.
    """
    # Set model to evaluation mode
    model.eval()
    
    all_predictions = []
    all_targets = []
    
    # Progress bar
    desc = f'Validation (Epoch {epoch})' if epoch else 'Validation'
    pbar = tqdm(val_loader, desc=desc)
    
    # No gradient computation during validation
    with torch.no_grad():
        for images, targets in pbar:
            # Move data to GPU
            images = images.to(device)
            targets = targets.to(device)
            
            # Forward pass - outputs shape: (batch_size, 5)
            outputs = model(images)
            
            # Collect predictions and targets
            all_predictions.append(outputs.cpu())
            all_targets.append(targets.cpu())
    
    # Concatenate all batches
    all_predictions = torch.cat(all_predictions).numpy()  # Shape: (n_samples, 5)
    all_targets = torch.cat(all_targets).numpy()  # Shape: (n_samples, 5)
    
    # Calculate metrics
    rmse = calculate_rmse(all_predictions, all_targets)
    mae = np.mean(np.abs(all_predictions - all_targets))
    
    # Calculate competition metric: Weighted R²
    weighted_r2 = calculate_weighted_r2(all_predictions, all_targets)
    
    # Calculate per-target metrics
    target_names = ['Dry_Green_g', 'Dry_Dead_g', 'Dry_Clover_g', 'GDM_g', 'Dry_Total_g']
    per_target_rmse = {}
    per_target_r2 = {}
    
    for i, target_name in enumerate(target_names):
        pred_i = all_predictions[:, i]
        targ_i = all_targets[:, i]
        per_target_rmse[target_name] = calculate_rmse(pred_i, targ_i)
        
        # Calculate unweighted R² for this target
        ss_res = np.sum((targ_i - pred_i) ** 2)
        ss_tot = np.sum((targ_i - np.mean(targ_i)) ** 2)
        per_target_r2[target_name] = 1 - (ss_res / ss_tot) if ss_tot > 0 else 0.0
    
    # Create metrics dictionary
    metrics = {
        'rmse': rmse,
        'mae': mae,
        'weighted_r2': weighted_r2,
        'per_target_rmse': per_target_rmse,
        'per_target_r2': per_target_r2,
        'predictions': all_predictions,
        'targets': all_targets
    }
    
    # Print metrics
    print(f"\n{'='*60}")
    if epoch:
        print(f"Validation Metrics - Epoch {epoch}")
    else:
        print("Validation Metrics")
    print(f"{'='*60}")
    print(f"⭐ Weighted R² (Competition Metric): {weighted_r2:.4f}")
    print(f"   → This is the ACTUAL competition score!")
    print(f"   → Target: >0.76 for medal zone")
    print(f"\nRMSE (Root Mean Squared Error):     {rmse:.4f} grams")
    print(f"MAE (Mean Absolute Error):           {mae:.4f} grams")
    
    print(f"\n{'='*60}")
    print("Per-Target Performance:")
    print(f"{'='*60}")
    weights = [0.1, 0.1, 0.1, 0.2, 0.5]
    for i, target_name in enumerate(target_names):
        weight_str = f"(weight: {weights[i]*100:.0f}%)"
        print(f"{target_name:15} RMSE: {per_target_rmse[target_name]:6.2f}g  R²: {per_target_r2[target_name]:.4f}  {weight_str}")
    print(f"{'='*60}\n")
    
    return metrics


def print_validation_summary(rmse, epoch=None):
    """
    Print a formatted summary of validation results.
    
    Args:
        rmse (float): Root Mean Squared Error value.
        epoch (int, optional): Current epoch number.
    """
    if epoch:
        print(f"\nEpoch {epoch} - Validation RMSE: {rmse:.4f} grams")
    else:
        print(f"\nValidation RMSE: {rmse:.4f} grams")
    
    # Provide context for RMSE value
    print(f"  → This means predictions are off by ~{rmse:.1f}g on average")
    
    # Interpret RMSE for biomass context
    if rmse < 10:
        print("  ✓ Excellent accuracy for biomass prediction")
    elif rmse < 20:
        print("  ✓ Good accuracy - suitable for practical use")
    elif rmse < 50:
        print("  ⚠ Moderate accuracy - room for improvement")
    else:
        print("  ⚠ High error - model needs refinement")


if __name__ == '__main__':
    """
    Example usage of validation functions.
    """
    from model import create_model, load_checkpoint
    from dataloader import create_train_val_dataloaders
    
    # Configuration
    TRAIN_CSV = '../data/train.csv'
    ROOT_DIR = '../data'
    CHECKPOINT = '../models/best_model.pth'
    BATCH_SIZE = 4
    
    # Create validation dataloader
    print("Creating dataloaders...")
    _, val_loader, _, _ = create_train_val_dataloaders(
        train_csv_path=TRAIN_CSV,
        root_dir=ROOT_DIR,
        batch_size=BATCH_SIZE,
        val_split=0.2
    )
    
    # Load model
    print("\nLoading model...")
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    model, _ = create_model(device=device)
    model = load_checkpoint(model, CHECKPOINT, device)
    
    # Validate
    print("\nRunning validation...")
    metrics = validate_with_metrics(model, val_loader, device)
    
    print("\nValidation complete!")
    print(f"Final RMSE: {metrics['rmse']:.4f} grams")
