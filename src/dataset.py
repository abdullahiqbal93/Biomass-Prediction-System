"""
PyTorch Dataset class for CSIRO Biomass Competition.

This module provides a custom Dataset implementation for loading and preprocessing
images for the biomass prediction task.
"""

import os
import pandas as pd
import torch
from torch.utils.data import Dataset
from PIL import Image
from torchvision import transforms


class BiomassDataset(Dataset):
    """
    PyTorch Dataset for CSIRO Biomass Competition.
    
    This dataset handles loading images from disk, applying transformations,
    and preparing data for multi-target model training/inference.
    
    The competition requires predicting 5 biomass components per image:
    - Dry_Green_g (10% weight)
    - Dry_Dead_g (10% weight)
    - Dry_Clover_g (10% weight)
    - GDM_g (20% weight)
    - Dry_Total_g (50% weight)
    
    The CSV file has one row per (image, target_name) pair, so each unique
    image appears 5 times. This dataset groups by unique images and returns
    all 5 targets as a vector.
    
    Attributes:
        csv_file (str): Path to the CSV file.
        root_dir (str): Root directory where images are stored.
        transform (callable, optional): Optional transform to be applied on images.
        unique_images (pd.DataFrame): DataFrame with one row per unique image.
        target_order (list): Order of targets in the output vector.
    """
    
    def __init__(self, csv_file, root_dir, transform=None, is_training=True):
        """
        Initialize the BiomassDataset.
        
        Args:
            csv_file (str): Path to the CSV file with annotations.
            root_dir (str): Directory with all the images.
            transform (callable, optional): Optional transform to be applied on a sample.
            is_training (bool): Whether this dataset is for training (applies data augmentation).
                Note: For test data (inference), set is_training=False.
        """
        self.data = pd.read_csv(csv_file)
        self.root_dir = root_dir
        self.is_training = is_training
        
        # Check if this is test data (no 'target' column)
        self.has_targets = 'target' in self.data.columns
        
        # Define the target order (must match model output order)
        self.target_order = ['Dry_Green_g', 'Dry_Dead_g', 'Dry_Clover_g', 'GDM_g', 'Dry_Total_g']
        
        # Group data by unique images
        # Extract unique image ID from sample_id (format: ID123__Dry_Green_g)
        self.data['image_id'] = self.data['sample_id'].str.split('__').str[0]
        
        # Get unique images
        self.unique_images = self.data.groupby('image_id').first().reset_index()
        
        if transform is None:
            self.transform = self._get_default_transform(is_training)
        else:
            self.transform = transform
    
    def _get_default_transform(self, is_training):
        """
        Get the default transformation pipeline.
        
        For training, applies data augmentation (flips, color jitter) along with
        resizing and normalization. For validation/test, only applies resizing
        and normalization.
        
        Args:
            is_training (bool): Whether to apply training augmentations.
            
        Returns:
            torchvision.transforms.Compose: Composition of transforms.
        """
        if is_training:
            return transforms.Compose([
                transforms.Resize((380, 380)),
                transforms.RandomHorizontalFlip(p=0.5),
                transforms.RandomVerticalFlip(p=0.5),
                transforms.ColorJitter(
                    brightness=0.2,
                    contrast=0.2,
                    saturation=0.2,
                    hue=0.1
                ),
                transforms.ToTensor(),
                transforms.Normalize(
                    mean=[0.485, 0.456, 0.406],
                    std=[0.229, 0.224, 0.225]
                )
            ])
        else:
            return transforms.Compose([
                transforms.Resize((380, 380)),
                transforms.ToTensor(),
                transforms.Normalize(
                    mean=[0.485, 0.456, 0.406],
                    std=[0.229, 0.224, 0.225]
                )
            ])
    
    def __len__(self):
        """
        Get the total number of unique images in the dataset.
        
        Returns:
            int: Number of unique images in the dataset.
        """
        return len(self.unique_images)
    
    def __getitem__(self, idx):
        """
        Get a sample from the dataset at the specified index.
        
        Args:
            idx (int): Index of the sample to retrieve.
            
        Returns:
            tuple: (image_tensor, targets) where:
                - image_tensor (torch.Tensor): Transformed image tensor of shape (3, 380, 380).
                - targets (torch.Tensor): Target values for all 5 components, shape (5,).
                  Order: [Dry_Green_g, Dry_Dead_g, Dry_Clover_g, GDM_g, Dry_Total_g]
                  For test data (no targets), returns zeros.
        """
        if torch.is_tensor(idx):
            idx = idx.tolist()
        
        # Get unique image information
        image_id = self.unique_images.iloc[idx]['image_id']
        img_name = self.unique_images.iloc[idx]['image_path']
        img_path = os.path.join(self.root_dir, img_name)
        
        # Load image
        image = Image.open(img_path).convert('RGB')
        
        # Get targets if available (training/validation data)
        if self.has_targets:
            # Get all 5 targets for this image
            image_data = self.data[self.data['image_id'] == image_id]
            
            # Create target vector in the correct order
            targets = []
            for target_name in self.target_order:
                target_row = image_data[image_data['target_name'] == target_name]
                if len(target_row) > 0:
                    targets.append(target_row['target'].values[0])
                else:
                    # If target is missing, use 0
                    targets.append(0.0)
            
            targets = torch.tensor(targets, dtype=torch.float32)
        else:
            # Test data - return dummy targets (not used during inference)
            targets = torch.zeros(5, dtype=torch.float32)
        
        # Apply transformations
        if self.transform:
            image = self.transform(image)
        
        return image, targets
    
    def get_image_id(self, idx):
        """
        Get the image ID for a given index.
        
        Args:
            idx (int): Index of the sample.
            
        Returns:
            str: Image ID from the dataset.
        """
        return self.unique_images.iloc[idx]['image_id']
    
    def get_sample_ids(self, idx):
        """
        Get all 5 sample IDs for a given image index.
        
        Args:
            idx (int): Index of the sample.
            
        Returns:
            list: List of 5 sample IDs in target order.
        """
        image_id = self.unique_images.iloc[idx]['image_id']
        sample_ids = []
        for target_name in self.target_order:
            sample_ids.append(f"{image_id}__{target_name}")
        return sample_ids


def create_dataloaders(train_csv, val_csv, root_dir, batch_size=32, num_workers=4):
    """
    Create training and validation DataLoaders.
    
    Args:
        train_csv (str): Path to training CSV file.
        val_csv (str): Path to validation CSV file.
        root_dir (str): Root directory containing images.
        batch_size (int): Batch size for DataLoader.
        num_workers (int): Number of worker processes for data loading.
        
    Returns:
        tuple: (train_loader, val_loader) DataLoader objects.
    """
    from torch.utils.data import DataLoader
    
    train_dataset = BiomassDataset(train_csv, root_dir, is_training=True)
    val_dataset = BiomassDataset(val_csv, root_dir, is_training=False)
    
    train_loader = DataLoader(
        train_dataset,
        batch_size=batch_size,
        shuffle=True,
        num_workers=num_workers,
        pin_memory=True
    )
    
    val_loader = DataLoader(
        val_dataset,
        batch_size=batch_size,
        shuffle=False,
        num_workers=num_workers,
        pin_memory=True
    )
    
    return train_loader, val_loader
