"""
Custom loss functions for CSIRO Biomass Competition.

This module provides weighted loss functions that match the competition's
evaluation metric.
"""

import torch
import torch.nn as nn


class WeightedMSELoss(nn.Module):
    """
    Weighted Mean Squared Error Loss for multi-target biomass regression.
    
    The competition uses a weighted R² score where different biomass components
    have different importance. This loss function applies the same weights to
    the MSE loss to guide training toward the competition metric.
    
    Target Weights (from competition):
    - Dry_Green_g: 0.1 (10%)
    - Dry_Dead_g: 0.1 (10%)
    - Dry_Clover_g: 0.1 (10%)
    - GDM_g: 0.2 (20%)
    - Dry_Total_g: 0.5 (50%) - Most important!
    
    The model outputs targets in this order:
    [Dry_Green_g, Dry_Dead_g, Dry_Clover_g, GDM_g, Dry_Total_g]
    """
    
    def __init__(self):
        """Initialize the Weighted MSE Loss."""
        super(WeightedMSELoss, self).__init__()
        
        # Define weights in the same order as model output
        # [Dry_Green_g, Dry_Dead_g, Dry_Clover_g, GDM_g, Dry_Total_g]
        self.weights = torch.tensor([0.1, 0.1, 0.1, 0.2, 0.5], dtype=torch.float32)
    
    def forward(self, predictions, targets):
        """
        Calculate weighted MSE loss.
        
        Args:
            predictions (torch.Tensor): Predicted values of shape (batch_size, 5).
            targets (torch.Tensor): Ground truth values of shape (batch_size, 5).
            
        Returns:
            torch.Tensor: Weighted MSE loss (scalar).
        """
        # Move weights to same device as predictions
        if self.weights.device != predictions.device:
            self.weights = self.weights.to(predictions.device)
        
        # Calculate squared errors: (batch_size, 5)
        squared_errors = (predictions - targets) ** 2
        
        # Apply weights: (batch_size, 5)
        weighted_squared_errors = squared_errors * self.weights
        
        # Return mean of weighted squared errors
        loss = weighted_squared_errors.mean()
        
        return loss


class WeightedL1Loss(nn.Module):
    """
    Weighted L1 (MAE) Loss for multi-target biomass regression.
    
    Alternative loss function using Mean Absolute Error with competition weights.
    L1 loss is more robust to outliers than MSE.
    """
    
    def __init__(self):
        """Initialize the Weighted L1 Loss."""
        super(WeightedL1Loss, self).__init__()
        
        # Define weights in the same order as model output
        self.weights = torch.tensor([0.1, 0.1, 0.1, 0.2, 0.5], dtype=torch.float32)
    
    def forward(self, predictions, targets):
        """
        Calculate weighted L1 loss.
        
        Args:
            predictions (torch.Tensor): Predicted values of shape (batch_size, 5).
            targets (torch.Tensor): Ground truth values of shape (batch_size, 5).
            
        Returns:
            torch.Tensor: Weighted L1 loss (scalar).
        """
        # Move weights to same device as predictions
        if self.weights.device != predictions.device:
            self.weights = self.weights.to(predictions.device)
        
        # Calculate absolute errors
        absolute_errors = torch.abs(predictions - targets)
        
        # Apply weights
        weighted_absolute_errors = absolute_errors * self.weights
        
        # Return mean
        loss = weighted_absolute_errors.mean()
        
        return loss


class CombinedWeightedLoss(nn.Module):
    """
    Combined Weighted Loss using both MSE and L1.
    
    Combines the benefits of both MSE (smooth gradients) and L1 (outlier robustness).
    """
    
    def __init__(self, mse_weight=0.7, l1_weight=0.3):
        """
        Initialize the Combined Weighted Loss.
        
        Args:
            mse_weight (float): Weight for MSE component. Default 0.7.
            l1_weight (float): Weight for L1 component. Default 0.3.
        """
        super(CombinedWeightedLoss, self).__init__()
        
        self.mse_loss = WeightedMSELoss()
        self.l1_loss = WeightedL1Loss()
        self.mse_weight = mse_weight
        self.l1_weight = l1_weight
    
    def forward(self, predictions, targets):
        """
        Calculate combined weighted loss.
        
        Args:
            predictions (torch.Tensor): Predicted values of shape (batch_size, 5).
            targets (torch.Tensor): Ground truth values of shape (batch_size, 5).
            
        Returns:
            torch.Tensor: Combined weighted loss (scalar).
        """
        mse = self.mse_loss(predictions, targets)
        l1 = self.l1_loss(predictions, targets)
        
        loss = self.mse_weight * mse + self.l1_weight * l1
        
        return loss


def get_loss_function(loss_type='weighted_mse'):
    """
    Factory function to get the appropriate loss function.
    
    Args:
        loss_type (str): Type of loss function.
            Options: 'weighted_mse', 'weighted_l1', 'combined'
            
    Returns:
        nn.Module: The requested loss function.
    """
    if loss_type == 'weighted_mse':
        return WeightedMSELoss()
    elif loss_type == 'weighted_l1':
        return WeightedL1Loss()
    elif loss_type == 'combined':
        return CombinedWeightedLoss()
    else:
        raise ValueError(f"Unknown loss type: {loss_type}")
