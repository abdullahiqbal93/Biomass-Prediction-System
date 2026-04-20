"""
Test client for CSIRO Biomass Prediction API.

This script demonstrates how to send image files to the API and receive
biomass predictions.
"""

import requests
import json
from pathlib import Path


def test_health_check(base_url="http://127.0.0.1:8000"):
    """Test the root health check endpoint."""
    print("Testing health check endpoint...")
    response = requests.get(f"{base_url}/")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    print()


def test_model_info(base_url="http://127.0.0.1:8000"):
    """Test the model info endpoint."""
    print("Testing model info endpoint...")
    response = requests.get(f"{base_url}/info")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    print()


def predict_image(image_path, base_url="http://127.0.0.1:8000"):
    """
    Send an image to the API for prediction.
    
    Args:
        image_path (str): Path to the image file.
        base_url (str): Base URL of the API.
        
    Returns:
        dict: Prediction response from the API.
    """
    print(f"Predicting biomass for: {image_path}")
    
    # Check if file exists
    if not Path(image_path).exists():
        print(f"ERROR: File not found: {image_path}")
        return None
    
    # Open and send the image file
    with open(image_path, 'rb') as f:
        files = {'file': (Path(image_path).name, f, 'image/jpeg')}
        response = requests.post(f"{base_url}/predict", files=files)
    
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"Response: {json.dumps(result, indent=2)}")
        
        # Display predictions in a formatted way
        print("\nPredicted Biomass Components (grams):")
        print("-" * 40)
        predictions = result['predictions']
        for target, value in predictions.items():
            print(f"{target:20s}: {value:8.2f} g")
        print("-" * 40)
        print(f"Total Biomass: {predictions['Dry_Total_g']:.2f} g")
        
        return result
    else:
        print(f"ERROR: {response.text}")
        return None


def test_invalid_file(base_url="http://127.0.0.1:8000"):
    """Test API with an invalid file type."""
    print("Testing with invalid file type...")
    
    # Create a dummy text file
    import tempfile
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
        f.write("This is not an image")
        temp_path = f.name
    
    try:
        with open(temp_path, 'rb') as f:
            files = {'file': ('test.txt', f, 'text/plain')}
            response = requests.post(f"{base_url}/predict", files=files)
        
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
    finally:
        Path(temp_path).unlink()
    print()


if __name__ == "__main__":
    import sys
    
    BASE_URL = "http://127.0.0.1:8000"
    
    print("="*60)
    print("CSIRO Biomass API - Test Client")
    print("="*60)
    print()
    
    # Test health check
    test_health_check(BASE_URL)
    
    # Test model info
    test_model_info(BASE_URL)
    
    # Test with a sample image
    if len(sys.argv) > 1:
        # Use provided image path
        image_path = sys.argv[1]
        predict_image(image_path, BASE_URL)
    else:
        # Try to use a training image as example
        sample_image = "../data/train/ID1011485656.jpg"
        if Path(sample_image).exists():
            predict_image(sample_image, BASE_URL)
        else:
            print("No image provided. Usage: python test_client.py <image_path>")
            print("Example: python test_client.py ../data/train/ID1011485656.jpg")
    
    print()
    
    # Test invalid file type
    test_invalid_file(BASE_URL)
    
    print("="*60)
    print("Testing complete!")
    print("="*60)
