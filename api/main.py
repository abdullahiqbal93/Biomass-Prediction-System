"""
FastAPI Backend for CSIRO Biomass Competition Model Inference.

This module provides a REST API for serving predictions from a trained
EfficientNet-B4 model that predicts 5 biomass components from pasture images.
"""

import os
import io
import sys
from typing import Dict, List
from pathlib import Path

import torch
from PIL import Image
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn

# Add src directory to Python path to import custom modules
sys.path.append(str(Path(__file__).parent.parent / 'src'))

from model import BiomassEfficientNet
from dataset import BiomassDataset


# ============================================================================
# Configuration
# ============================================================================

# Path to the trained model checkpoint
MODEL_PATH = os.environ.get(
    'MODEL_PATH', 
    '../models/best_model.pth'
)

# Device configuration (GPU if available, else CPU)
DEVICE = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

# Target names in model output order
TARGET_NAMES = ['Dry_Green_g', 'Dry_Dead_g', 'Dry_Clover_g', 'GDM_g', 'Dry_Total_g']

# Competition weights for reference (not used in inference)
TARGET_WEIGHTS = {
    'Dry_Green_g': 0.1,
    'Dry_Dead_g': 0.1,
    'Dry_Clover_g': 0.1,
    'GDM_g': 0.2,
    'Dry_Total_g': 0.5
}

# Allowed image file extensions
ALLOWED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.JPG', '.JPEG', '.PNG'}


# ============================================================================
# Global Model Instance
# ============================================================================

# Model will be loaded at startup and stored globally
model = None


def load_model() -> BiomassEfficientNet:
    """
    Load the trained PyTorch model from checkpoint.
    
    This function is called once during application startup to load the model
    into memory. The model is set to evaluation mode and moved to the appropriate
    device (GPU/CPU).
    
    Returns:
        BiomassEfficientNet: Loaded model ready for inference.
        
    Raises:
        FileNotFoundError: If model checkpoint file doesn't exist.
        RuntimeError: If model loading fails.
    """
    print(f"Loading model from: {MODEL_PATH}")
    print(f"Device: {DEVICE}")
    
    # Check if model file exists
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(
            f"Model checkpoint not found at: {MODEL_PATH}. "
            f"Please train the model first or set MODEL_PATH environment variable."
        )
    
    try:
        # Initialize model architecture
        model = BiomassEfficientNet(pretrained=False, dropout=0.3)
        
        # Load trained weights
        checkpoint = torch.load(MODEL_PATH, map_location=DEVICE)
        
        # Handle different checkpoint formats
        if isinstance(checkpoint, dict) and 'model_state_dict' in checkpoint:
            model.load_state_dict(checkpoint['model_state_dict'])
            print(f"Loaded model from epoch {checkpoint.get('epoch', 'unknown')}")
        else:
            model.load_state_dict(checkpoint)
        
        # Move model to device and set to evaluation mode
        model = model.to(DEVICE)
        model.eval()
        
        print("Model loaded successfully!")
        return model
        
    except Exception as e:
        raise RuntimeError(f"Failed to load model: {str(e)}")


def get_preprocessing_transforms():
    """
    Get image preprocessing transforms for inference.
    
    Uses the same transforms as validation (no augmentation):
    1. Resize to 380x380
    2. Convert to tensor
    3. Normalize using ImageNet statistics
    
    Returns:
        torchvision.transforms.Compose: Transform pipeline.
    """
    from torchvision import transforms
    
    return transforms.Compose([
        transforms.Resize((380, 380)),
        transforms.ToTensor(),
        transforms.Normalize(
            mean=[0.485, 0.456, 0.406],
            std=[0.229, 0.224, 0.225]
        )
    ])


def preprocess_image(image_bytes: bytes) -> torch.Tensor:
    """
    Preprocess uploaded image for model inference.
    
    Steps:
    1. Load image from bytes
    2. Convert to RGB (handle grayscale/RGBA)
    3. Apply transforms (resize, normalize)
    4. Add batch dimension
    
    Args:
        image_bytes (bytes): Raw image file bytes.
        
    Returns:
        torch.Tensor: Preprocessed image tensor of shape (1, 3, 380, 380).
        
    Raises:
        ValueError: If image cannot be opened or processed.
    """
    try:
        # Load image from bytes
        image = Image.open(io.BytesIO(image_bytes))
        
        # Convert to RGB (handles grayscale and RGBA)
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Apply preprocessing transforms
        transform = get_preprocessing_transforms()
        image_tensor = transform(image)
        
        # Add batch dimension: (3, 380, 380) -> (1, 3, 380, 380)
        image_tensor = image_tensor.unsqueeze(0)
        
        return image_tensor
        
    except Exception as e:
        raise ValueError(f"Failed to preprocess image: {str(e)}")


def predict_biomass(image_tensor: torch.Tensor) -> Dict[str, float]:
    """
    Run model inference on preprocessed image.
    
    Args:
        image_tensor (torch.Tensor): Preprocessed image of shape (1, 3, 380, 380).
        
    Returns:
        dict: Predictions for all 5 biomass components with keys:
            - Dry_Green_g: Dry green vegetation (grams)
            - Dry_Dead_g: Dry dead material (grams)
            - Dry_Clover_g: Dry clover biomass (grams)
            - GDM_g: Green dry matter (grams)
            - Dry_Total_g: Total dry biomass (grams)
    """
    global model
    
    # Move image to device
    image_tensor = image_tensor.to(DEVICE)
    
    # Run inference (no gradient computation)
    with torch.no_grad():
        outputs = model(image_tensor)  # Shape: (1, 5)
    
    # Convert to CPU numpy array and extract single row
    predictions = outputs.cpu().numpy()[0]  # Shape: (5,)
    
    # Create response dictionary
    result = {
        target_name: float(predictions[i])
        for i, target_name in enumerate(TARGET_NAMES)
    }
    
    return result


# ============================================================================
# FastAPI Application
# ============================================================================

# Initialize FastAPI app
app = FastAPI(
    title="CSIRO Biomass Prediction API",
    description="REST API for predicting pasture biomass from images using EfficientNet-B4",
    version="1.0.0"
)

# Add CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Change to specific origins in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    """
    Application startup event handler.
    
    Loads the trained model into memory when the API server starts.
    This ensures the model is ready for predictions as soon as the server is up.
    """
    global model
    try:
        model = load_model()
    except Exception as e:
        print(f"ERROR: Failed to load model during startup: {e}")
        print("API will start but /predict endpoint will not work.")


@app.get("/")
async def root():
    """
    Root endpoint for health check.
    
    Returns:
        dict: Status information about the API.
    """
    return {
        "status": "ok",
        "message": "CSIRO Biomass Prediction API",
        "model_loaded": model is not None,
        "device": str(DEVICE),
        "endpoints": {
            "/": "Health check",
            "/predict": "POST - Upload image for biomass prediction",
            "/info": "GET - Model information"
        }
    }


@app.get("/info")
async def model_info():
    """
    Get information about the loaded model.
    
    Returns:
        dict: Model configuration and target information.
    """
    return {
        "model": "EfficientNet-B4",
        "targets": TARGET_NAMES,
        "weights": TARGET_WEIGHTS,
        "input_size": "380x380",
        "device": str(DEVICE),
        "model_loaded": model is not None
    }


@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    """
    Predict biomass components from uploaded pasture image.
    
    This endpoint accepts an image file and returns predictions for all 5 biomass
    components. The image is preprocessed using the same pipeline as during training
    (resize to 380x380, normalize), and inference is run using the loaded model.
    
    Args:
        file (UploadFile): Uploaded image file (JPG, JPEG, or PNG).
        
    Returns:
        JSONResponse: Predictions for all biomass components in grams.
        
    Example Response:
        {
            "predictions": {
                "Dry_Green_g": 12.5,
                "Dry_Dead_g": 24.3,
                "Dry_Clover_g": 4.5,
                "GDM_g": 21.8,
                "Dry_Total_g": 44.0
            },
            "status": "success"
        }
    
    Raises:
        HTTPException: If model not loaded, invalid file type, or prediction fails.
    """
    # Check if model is loaded
    if model is None:
        raise HTTPException(
            status_code=503,
            detail="Model not loaded. Please check server logs."
        )
    
    # Validate file extension
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed types: {', '.join(ALLOWED_EXTENSIONS)}"
        )
    
    try:
        # Read image file bytes
        image_bytes = await file.read()
        
        # Preprocess image
        image_tensor = preprocess_image(image_bytes)
        
        # Run prediction
        predictions = predict_biomass(image_tensor)
        
        # Return response
        return JSONResponse(
            content={
                "predictions": predictions,
                "status": "success",
                "filename": file.filename
            }
        )
        
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=f"Image processing error: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Prediction error: {str(e)}"
        )


# ============================================================================
# Main Entry Point
# ============================================================================

if __name__ == "__main__":
    """
    Run the FastAPI server using Uvicorn.
    
    Usage:
        python api/main.py
        
    Or with custom host/port:
        python api/main.py --host 0.0.0.0 --port 8000
    """
    import argparse
    
    parser = argparse.ArgumentParser(description='CSIRO Biomass Prediction API Server')
    parser.add_argument('--host', type=str, default='127.0.0.1', help='Host address')
    parser.add_argument('--port', type=int, default=8000, help='Port number')
    parser.add_argument('--reload', action='store_true', help='Enable auto-reload')
    args = parser.parse_args()
    
    print("="*60)
    print("CSIRO Biomass Prediction API")
    print("="*60)
    print(f"Starting server on http://{args.host}:{args.port}")
    print(f"Model path: {MODEL_PATH}")
    print(f"Device: {DEVICE}")
    print("="*60)
    
    uvicorn.run(
        "main:app",
        host=args.host,
        port=args.port,
        reload=args.reload
    )
