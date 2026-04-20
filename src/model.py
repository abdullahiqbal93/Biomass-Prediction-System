"""
PyTorch model architecture for CSIRO Biomass Competition.

This module provides a regression model based on EfficientNet-B4 for predicting
biomass from satellite/aerial imagery.
"""

import torch
import torch.nn as nn
import timm


class BiomassEfficientNet(nn.Module):
    """
    EfficientNet-B4 based model for multi-target biomass regression.
    
    This model uses a pretrained EfficientNet-B4 architecture and adapts it for
    multi-target regression by replacing the classification head with 5 outputs
    (one for each biomass component).
    
    Why EfficientNet-B4 for Image Regression:
    -----------------------------------------
    1. **Efficiency**: EfficientNet models achieve state-of-the-art accuracy with
       significantly fewer parameters and FLOPs compared to other architectures.
       B4 variant provides an excellent balance between accuracy and computational cost.
    
    2. **Compound Scaling**: EfficientNet uses compound scaling to uniformly scale
       network width, depth, and resolution, making it effective for high-resolution
       images like those in this competition (2000x1000 -> 380x380).
    
    3. **Transfer Learning**: Pretrained on ImageNet, the model has learned robust
       feature representations for natural images, which transfer well to remote
       sensing and biomass estimation tasks.
    
    4. **Feature Quality**: The multi-scale feature extraction through inverted
       residual blocks and squeeze-and-excitation layers helps capture both fine
       details (vegetation texture) and global patterns (field boundaries, shadows).
    
    5. **Proven Performance**: EfficientNet models have shown strong performance
       on various regression tasks including agriculture monitoring, crop yield
       prediction, and environmental assessment.
    
    Multi-Target Architecture:
    -------------------------
    The model outputs 5 values for each image:
    - Index 0: Dry_Green_g (10% weight)
    - Index 1: Dry_Dead_g (10% weight)
    - Index 2: Dry_Clover_g (10% weight)
    - Index 3: GDM_g (20% weight)
    - Index 4: Dry_Total_g (50% weight - most important)
    
    Attributes:
        backbone (nn.Module): The pretrained EfficientNet-B4 backbone.
        num_features (int): Number of features from the backbone.
        regressor (nn.Linear): Final linear layer for multi-target regression output.
    """
    
    def __init__(self, pretrained=True, dropout=0.3):
        """
        Initialize the BiomassEfficientNet model.
        
        Args:
            pretrained (bool, optional): Whether to use pretrained ImageNet weights.
                Default is True. Using pretrained weights is highly recommended for
                better feature extraction and faster convergence.
            dropout (float, optional): Dropout rate for regularization. Default is 0.3.
        """
        super(BiomassEfficientNet, self).__init__()
        
        # Load pretrained EfficientNet-B4
        self.backbone = timm.create_model(
            'efficientnet_b4',
            pretrained=pretrained,
            num_classes=0  # Remove classification head
        )
        
        # Get the number of features from the backbone
        self.num_features = self.backbone.num_features
        
        # Create multi-target regression head
        # Output 5 values: [Dry_Green_g, Dry_Dead_g, Dry_Clover_g, GDM_g, Dry_Total_g]
        self.regressor = nn.Sequential(
            nn.Dropout(p=dropout),
            nn.Linear(self.num_features, 5)
        )
        
        # Target names in order
        self.target_names = ['Dry_Green_g', 'Dry_Dead_g', 'Dry_Clover_g', 'GDM_g', 'Dry_Total_g']
        
    def forward(self, x):
        """
        Forward pass of the model.
        
        Args:
            x (torch.Tensor): Input tensor of shape (batch_size, 3, 380, 380).
            
        Returns:
            torch.Tensor: Predicted biomass values of shape (batch_size, 5).
                Each row contains: [Dry_Green_g, Dry_Dead_g, Dry_Clover_g, GDM_g, Dry_Total_g]
        """
        # Extract features using backbone
        features = self.backbone(x)
        
        # Perform multi-target regression
        output = self.regressor(features)
        
        return output


def create_model(pretrained=True, dropout=0.3, device=None):
    """
    Create and initialize a BiomassEfficientNet model.
    
    This function creates the model, moves it to the appropriate device (GPU if
    available), and prints model information.
    
    Args:
        pretrained (bool, optional): Whether to use pretrained ImageNet weights.
            Default is True.
        dropout (float, optional): Dropout rate for regularization. Default is 0.3.
        device (str or torch.device, optional): Device to move the model to.
            If None, automatically selects CUDA if available, otherwise CPU.
            
    Returns:
        tuple: A tuple containing:
            - model (BiomassEfficientNet): The initialized model.
            - device (torch.device): The device the model is on.
    """
    # Determine device
    if device is None:
        device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    else:
        device = torch.device(device)
    
    # Create model
    model = BiomassEfficientNet(pretrained=pretrained, dropout=dropout)
    
    # Move model to device
    model = model.to(device)
    
    # Print model information
    print(f"Model: EfficientNet-B4 for Biomass Regression")
    print(f"Device: {device}")
    print(f"Pretrained: {pretrained}")
    print(f"Dropout: {dropout}")
    print(f"Number of features: {model.num_features}")
    print(f"Total parameters: {count_parameters(model):,}")
    print(f"Trainable parameters: {count_trainable_parameters(model):,}")
    
    return model, device


def count_parameters(model):
    """
    Count the total number of parameters in the model.
    
    Args:
        model (nn.Module): The model to count parameters for.
        
    Returns:
        int: Total number of parameters.
    """
    return sum(p.numel() for p in model.parameters())


def count_trainable_parameters(model):
    """
    Count the number of trainable parameters in the model.
    
    Args:
        model (nn.Module): The model to count trainable parameters for.
        
    Returns:
        int: Number of trainable parameters.
    """
    return sum(p.numel() for p in model.parameters() if p.requires_grad)


def freeze_backbone(model, freeze=True):
    """
    Freeze or unfreeze the backbone parameters.
    
    This is useful for transfer learning where you might want to freeze the
    pretrained backbone initially and only train the regression head, then
    later unfreeze for fine-tuning.
    
    Args:
        model (BiomassEfficientNet): The model to modify.
        freeze (bool, optional): If True, freeze backbone parameters.
            If False, unfreeze them. Default is True.
    """
    for param in model.backbone.parameters():
        param.requires_grad = not freeze
    
    status = "frozen" if freeze else "unfrozen"
    print(f"Backbone parameters {status}")
    print(f"Trainable parameters: {count_trainable_parameters(model):,}")


def load_checkpoint(model, checkpoint_path, device):
    """
    Load model weights from a checkpoint.
    
    Args:
        model (nn.Module): The model to load weights into.
        checkpoint_path (str): Path to the checkpoint file.
        device (torch.device): Device to load the model to.
        
    Returns:
        nn.Module: The model with loaded weights.
    """
    checkpoint = torch.load(checkpoint_path, map_location=device)
    
    if 'model_state_dict' in checkpoint:
        model.load_state_dict(checkpoint['model_state_dict'])
    else:
        model.load_state_dict(checkpoint)
    
    print(f"Loaded checkpoint from {checkpoint_path}")
    return model


def save_checkpoint(model, optimizer, epoch, loss, filepath):
    """
    Save model checkpoint.
    
    Args:
        model (nn.Module): The model to save.
        optimizer (torch.optim.Optimizer): The optimizer state to save.
        epoch (int): Current epoch number.
        loss (float): Current loss value.
        filepath (str): Path where to save the checkpoint.
    """
    checkpoint = {
        'epoch': epoch,
        'model_state_dict': model.state_dict(),
        'optimizer_state_dict': optimizer.state_dict(),
        'loss': loss
    }
    torch.save(checkpoint, filepath)
    print(f"Checkpoint saved to {filepath}")
