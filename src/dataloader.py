"""
DataLoader utilities for CSIRO Biomass Competition.

This module provides functions to create train and validation DataLoaders
with proper splitting and configuration.
"""

import pandas as pd
from sklearn.model_selection import train_test_split
from torch.utils.data import DataLoader

from dataset import BiomassDataset


def create_train_val_dataloaders(
    train_csv_path,
    root_dir,
    batch_size=4,
    val_split=0.2,
    random_state=42,
    num_workers=0
):
    """
    Create training and validation DataLoaders from a single train CSV.
    
    This function splits the training data into train and validation sets,
    creates Dataset instances for each, and wraps them in DataLoaders with
    appropriate configurations.
    
    Args:
        train_csv_path (str): Path to the training CSV file.
        root_dir (str): Root directory containing the images.
        batch_size (int, optional): Number of samples per batch. Default is 4 (GPU safe).
        val_split (float, optional): Fraction of data to use for validation. Default is 0.2 (20%).
        random_state (int, optional): Random seed for reproducibility. Default is 42.
        num_workers (int, optional): Number of worker processes for data loading. Default is 0.
        
    Returns:
        tuple: A tuple containing:
            - train_loader (DataLoader): DataLoader for training data (shuffled).
            - val_loader (DataLoader): DataLoader for validation data (not shuffled).
            - train_dataset (BiomassDataset): Training dataset instance.
            - val_dataset (BiomassDataset): Validation dataset instance.
    """
    # Load the full training CSV
    df = pd.read_csv(train_csv_path)
    
    # Split into train and validation sets
    train_df, val_df = train_test_split(
        df,
        test_size=val_split,
        random_state=random_state,
        shuffle=True
    )
    
    # Reset indices for clean indexing
    train_df = train_df.reset_index(drop=True)
    val_df = val_df.reset_index(drop=True)
    
    # Save temporary CSV files for the splits
    import os
    temp_dir = os.path.dirname(train_csv_path)
    train_split_path = os.path.join(temp_dir, 'train_split.csv')
    val_split_path = os.path.join(temp_dir, 'val_split.csv')
    
    train_df.to_csv(train_split_path, index=False)
    val_df.to_csv(val_split_path, index=False)
    
    # Create datasets
    train_dataset = BiomassDataset(
        csv_file=train_split_path,
        root_dir=root_dir,
        is_training=True
    )
    
    val_dataset = BiomassDataset(
        csv_file=val_split_path,
        root_dir=root_dir,
        is_training=False
    )
    
    # Create DataLoaders
    train_loader = DataLoader(
        train_dataset,
        batch_size=batch_size,
        shuffle=True,  # Shuffle training data
        num_workers=num_workers,
        pin_memory=True if num_workers > 0 else False,
        drop_last=False
    )
    
    val_loader = DataLoader(
        val_dataset,
        batch_size=batch_size,
        shuffle=False,  # Do not shuffle validation data
        num_workers=num_workers,
        pin_memory=True if num_workers > 0 else False,
        drop_last=False
    )
    
    print(f"Training samples: {len(train_dataset)}")
    print(f"Validation samples: {len(val_dataset)}")
    print(f"Batch size: {batch_size}")
    print(f"Training batches: {len(train_loader)}")
    print(f"Validation batches: {len(val_loader)}")
    
    return train_loader, val_loader, train_dataset, val_dataset


def create_test_dataloader(test_csv_path, root_dir, batch_size=4, num_workers=0):
    """
    Create a DataLoader for test/inference data.
    
    Args:
        test_csv_path (str): Path to the test CSV file.
        root_dir (str): Root directory containing the test images.
        batch_size (int, optional): Number of samples per batch. Default is 4.
        num_workers (int, optional): Number of worker processes for data loading. Default is 0.
        
    Returns:
        tuple: A tuple containing:
            - test_loader (DataLoader): DataLoader for test data (not shuffled).
            - test_dataset (BiomassDataset): Test dataset instance.
    """
    # Create test dataset (with is_training=False for no augmentation)
    test_dataset = BiomassDataset(
        csv_file=test_csv_path,
        root_dir=root_dir,
        is_training=False
    )
    
    # Create test DataLoader
    test_loader = DataLoader(
        test_dataset,
        batch_size=batch_size,
        shuffle=False,  # Never shuffle test data
        num_workers=num_workers,
        pin_memory=True if num_workers > 0 else False,
        drop_last=False
    )
    
    print(f"Test samples: {len(test_dataset)}")
    print(f"Test batches: {len(test_loader)}")
    
    return test_loader, test_dataset


def get_dataloader_info(dataloader):
    """
    Print information about a DataLoader.
    
    Args:
        dataloader (DataLoader): The DataLoader to inspect.
    """
    print(f"Dataset size: {len(dataloader.dataset)}")
    print(f"Batch size: {dataloader.batch_size}")
    print(f"Number of batches: {len(dataloader)}")
    print(f"Shuffle: {dataloader.sampler is not None}")
    print(f"Num workers: {dataloader.num_workers}")
