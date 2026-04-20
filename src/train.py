"""
Training script for CSIRO Biomass Competition.

This module provides a complete training pipeline with mixed precision training,
learning rate scheduling, and checkpoint saving for the biomass regression task.
"""

import os
import time
import torch
import torch.nn as nn
from torch.cuda.amp import autocast, GradScaler
from tqdm import tqdm

from model import create_model, save_checkpoint
from dataloader import create_train_val_dataloaders
from loss import WeightedMSELoss


def train_one_epoch(model, train_loader, criterion, optimizer, scaler, device, epoch):
    """
    Train the model for one epoch.
    
    This function performs one complete pass through the training data with
    mixed precision training for memory efficiency on GPUs like GTX 1650.
    
    Args:
        model (nn.Module): The model to train.
        train_loader (DataLoader): DataLoader for training data.
        criterion (nn.Module): Loss function (MSELoss for regression).
        optimizer (torch.optim.Optimizer): Optimizer (AdamW).
        scaler (GradScaler): Gradient scaler for mixed precision training.
        device (torch.device): Device to train on (cuda or cpu).
        epoch (int): Current epoch number.
        
    Returns:
        float: Average training loss for the epoch.
    """
    model.train()  
    running_loss = 0.0
    
    pbar = tqdm(train_loader, desc=f'Epoch {epoch} [Train]')
    
    for batch_idx, (images, targets) in enumerate(pbar):
        images = images.to(device)
        targets = targets.to(device)  
        
        optimizer.zero_grad()
        
        with autocast():
            outputs = model(images)
            loss = criterion(outputs, targets)
        
        scaler.scale(loss).backward()
        
        scaler.step(optimizer)
        scaler.update()
        
        running_loss += loss.item()
        
        pbar.set_postfix({'loss': loss.item()})
    
    avg_loss = running_loss / len(train_loader)
    return avg_loss


def validate(model, val_loader, criterion, device, epoch):
    """
    Validate the model on the validation set.
    
    This function evaluates the model without gradient computation and
    without data augmentation (handled by dataset's is_training=False).
    
    Args:
        model (nn.Module): The model to validate.
        val_loader (DataLoader): DataLoader for validation data.
        criterion (nn.Module): Loss function (MSELoss for regression).
        device (torch.device): Device to validate on.
        epoch (int): Current epoch number.
        
    Returns:
        float: Average validation loss.
    """
    model.eval()  
    running_loss = 0.0
    
    pbar = tqdm(val_loader, desc=f'Epoch {epoch} [Val]')
    
    with torch.no_grad():
        for images, targets in pbar:
            images = images.to(device)
            targets = targets.to(device)
            
            outputs = model(images)
            loss = criterion(outputs, targets)
            
            running_loss += loss.item()
            
            pbar.set_postfix({'loss': loss.item()})
    
    avg_loss = running_loss / len(val_loader)
    return avg_loss


def train_model(
    train_csv_path,
    root_dir,
    num_epochs=50,
    batch_size=4,
    learning_rate=1e-4,
    weight_decay=1e-5,
    val_split=0.2,
    save_dir='../models',
    device=None
):
    """
    Complete training pipeline for the biomass regression model.
    
    This function orchestrates the entire training process including:
    - Data loading with train/val split
    - Model initialization with EfficientNet-B4
    - Mixed precision training setup for GPU efficiency
    - AdamW optimizer with weight decay for regularization
    - CosineAnnealingLR for smooth learning rate decay
    - Training loop with validation
    - Checkpoint saving for best model and regular intervals
    
    Args:
        train_csv_path (str): Path to training CSV file.
        root_dir (str): Root directory containing images.
        num_epochs (int, optional): Number of training epochs. Default is 50.
        batch_size (int, optional): Batch size (4 is GPU-safe for GTX 1650). Default is 4.
        learning_rate (float, optional): Initial learning rate. Default is 1e-4.
        weight_decay (float, optional): Weight decay for AdamW regularization. Default is 1e-5.
        val_split (float, optional): Validation split ratio. Default is 0.2 (20%).
        save_dir (str, optional): Directory to save checkpoints. Default is '../outputs'.
        device (str or torch.device, optional): Device to train on. Auto-detects if None.
        
    Returns:
        tuple: A tuple containing:
            - model (nn.Module): Trained model.
            - train_losses (list): Training losses per epoch.
            - val_losses (list): Validation losses per epoch.
    """
    os.makedirs(save_dir, exist_ok=True)
    
    if device is None:
        device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    else:
        device = torch.device(device)
    
    print("="*60)
    print("CSIRO Biomass Competition - Training Pipeline")
    print("="*60)
    print(f"Device: {device}")
    print(f"Batch Size: {batch_size} (GPU-safe for GTX 1650)")
    print(f"Epochs: {num_epochs}")
    print(f"Learning Rate: {learning_rate}")
    print(f"Weight Decay: {weight_decay}")
    print("="*60)
    

    print("\nCreating dataloaders...")
    train_loader, val_loader, train_dataset, val_dataset = create_train_val_dataloaders(
        train_csv_path=train_csv_path,
        root_dir=root_dir,
        batch_size=batch_size,
        val_split=val_split,
        num_workers=0  
    )
    
    print("\nInitializing model...")
    model, _ = create_model(pretrained=True, dropout=0.3, device=device)
    

    criterion = WeightedMSELoss()
    print(f"\nLoss Function: WeightedMSELoss (matching competition metric)")
    

    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=learning_rate,
        weight_decay=weight_decay
    )
    print(f"Optimizer: AdamW (lr={learning_rate}, weight_decay={weight_decay})")
    

    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(
        optimizer,
        T_max=num_epochs,
        eta_min=1e-6
    )
    print(f"Scheduler: CosineAnnealingLR (T_max={num_epochs}, eta_min=1e-6)")
    

    scaler = GradScaler()
    print("Mixed Precision: Enabled (torch.cuda.amp)")
    
    train_losses = []
    val_losses = []
    best_val_loss = float('inf')
    
    print("\n" + "="*60)
    print("Starting Training...")
    print("="*60 + "\n")
    
    for epoch in range(1, num_epochs + 1):
        epoch_start_time = time.time()
        
        train_loss = train_one_epoch(
            model, train_loader, criterion, optimizer, scaler, device, epoch
        )
        
        val_loss = validate(model, val_loader, criterion, device, epoch)
        
        scheduler.step()
        current_lr = optimizer.param_groups[0]['lr']
        
        train_losses.append(train_loss)
        val_losses.append(val_loss)
        
        epoch_time = time.time() - epoch_start_time
        
        print(f"\nEpoch {epoch}/{num_epochs} Summary:")
        print(f"  Train Loss: {train_loss:.6f}")
        print(f"  Val Loss:   {val_loss:.6f}")
        print(f"  LR:         {current_lr:.8f}")
        print(f"  Time:       {epoch_time:.2f}s")
        
        if val_loss < best_val_loss:
            best_val_loss = val_loss
            best_model_path = os.path.join(save_dir, 'best_model.pth')
            save_checkpoint(
                model, optimizer, epoch, val_loss, best_model_path
            )
            print(f"  ✓ Best model saved (val_loss: {val_loss:.6f})")
        
        if epoch % 10 == 0:
            checkpoint_path = os.path.join(save_dir, f'checkpoint_epoch_{epoch}.pth')
            save_checkpoint(
                model, optimizer, epoch, val_loss, checkpoint_path
            )
        
        print("-" * 60)
    
    final_model_path = os.path.join(save_dir, 'final_model.pth')
    save_checkpoint(
        model, optimizer, num_epochs, val_losses[-1], final_model_path
    )
    
    print("\n" + "="*60)
    print("Training Complete!")
    print("="*60)
    print(f"Best Validation Loss: {best_val_loss:.6f}")
    print(f"Final Validation Loss: {val_losses[-1]:.6f}")
    print(f"Models saved to: {save_dir}")
    
    return model, train_losses, val_losses


if __name__ == '__main__':
    TRAIN_CSV = '../data/train.csv'
    ROOT_DIR = '../data'  
    NUM_EPOCHS = 50
    BATCH_SIZE = 4  
    LEARNING_RATE = 1e-4
    WEIGHT_DECAY = 1e-5
    VAL_SPLIT = 0.2
    SAVE_DIR = '../models'
    
    model, train_losses, val_losses = train_model(
        train_csv_path=TRAIN_CSV,
        root_dir=ROOT_DIR,
        num_epochs=NUM_EPOCHS,
        batch_size=BATCH_SIZE,
        learning_rate=LEARNING_RATE,
        weight_decay=WEIGHT_DECAY,
        val_split=VAL_SPLIT,
        save_dir=SAVE_DIR
    )
    
    print("\nTraining Summary:")
    print(f"Initial Train Loss: {train_losses[0]:.6f}")
    print(f"Final Train Loss:   {train_losses[-1]:.6f}")
    print(f"Initial Val Loss:   {val_losses[0]:.6f}")
    print(f"Final Val Loss:     {val_losses[-1]:.6f}")
    print(f"Best Val Loss:      {min(val_losses):.6f}")
