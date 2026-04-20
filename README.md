# 🌾 CSIRO Biomass Predictor

A comprehensive machine learning system designed to predict biomass components from pasture images. This project was developed for the **CSIRO Image2Biomass Competition** on Kaggle, featuring a high-performance deep learning model and a premium glassmorphic web dashboard.

---

## 🚀 System Overview

The system consists of three main components working in harmony:
1.  **AI Pipeline**: An EfficientNet-B4 based model trained to predict 5 biomass targets with a high Weighted R² score.
2.  **FastAPI Backend**: A robust Python server that serves real-time predictions from processed images.
3.  **Next.js Dashboard**: A premium, mobile-responsive web interface for image analysis, comparison, and visualization.

---

## ✨ Features

### 🔍 Advanced Image Analysis
- **Dynamic Predictions**: Real-time analysis of 5 key biomass components (Green, Dead, Clover, GDM, and Total Weight).
- **Interactive Zoom**: Scroll, pinch, and pan to inspect fine details in pasture textures.
- **Visual Analytics**: Beautifully rendered composition charts (Donut Chart) for instant data insight.

### 📊 Comparative Tools
- **Split-Screen Slider**: Compare two images side-by-side with an interactive comparison slider.
- **Comparison Table**: Large-scale view of all analyzed images in a structured, exportable table.
- **Difference Analysis**: Automated calculation of biomass differences between images.

### 🛠 Utility & UX
- **Glassmorphic UI**: Modern, sleek design with subtle animations and premium aesthetics.
- **CSV Export**: Download analysis results in a structured format for further research.
- **Automatic Optimization**: Seamless hardware detection (GPU/CPU) for maximum performance.

---

## 🛠 Tech Stack

- **Frontend**: Next.js 14, TailwindCSS, TypeScript, Recharts, React Compare Slider.
- **Backend**: FastAPI (Python), Uvicorn, Python-Multipart.
- **Deep Learning**: PyTorch, Torchvision, TIMM (EfficientNet-B4).
- **Data Science**: Pandas, NumPy, Scikit-Learn.

---

## 🏁 Getting Started

### Prerequisites
- Python 3.8+
- Node.js 18+

### 1. Installation

**Clone the repository and install dependencies:**

```bash
# Install Python dependencies
pip install -r requirements.txt

# Install Node.js dependencies
npm install
```

### 2. Running the System

You need to run both the API and the Dashboard concurrently:

**Start the FastAPI Backend:**
```bash
python api/main.py
```
*The API will be available at `http://localhost:8000`*

**Start the Next.js Dashboard:**
```bash
npm run dev
```
*Open `http://localhost:3000` in your browser.*

---

## 🎯 Competition Details

This project is aligned with the **CSIRO Image2Biomass Prediction** task.

### Target Components & Weights
| Component | Weight | Description |
| :--- | :--- | :--- |
| **Dry_Total_g** | 0.5 | Total dry biomass (Primary Metric) |
| **GDM_g** | 0.2 | Green Dry Matter |
| **Dry_Green_g** | 0.1 | Dry green vegetation |
| **Dry_Dead_g** | 0.1 | Dry dead material |
| **Dry_Clover_g** | 0.1 | Dry clover biomass |

### Evaluation Metric: Weighted R²
The model is optimized for the **Weighted R² Score**, ensuring that the most critical components (like Total Biomass) influence the ranking most heavily.

---

## 🧠 Computational Intelligence Techniques

This project utilizes several key computational intelligence techniques to achieve high-accuracy biomass prediction:

### 1. Regression Techniques
As the goal is to predict continuous biomass values, the system is built as a **Multi-Target Regression** pipeline.
- **Weighted MSE Loss**: A specialized loss function that aligns with the competition's priority on total biomass.
- **Linear Output Head**: The model terminates in a linear regression layer with 5 outputs (one per biomass component).

### 2. Neural Networks
The heart of the system is a **Deep Convolutional Neural Network** (DCNN).
- **EfficientNet-B4**: Employs compound scaling to optimize depth, width, and resolution for high-resolution pasture imagery.
- **Transfer Learning**: Utilizes pretrained ImageNet-1k weights to leverage generic visual features before fine-tuning on specialized agricultural data.

### 3. Ensemble Methods
To boost performance and robustness, the project implements **Test-Time Augmentation (TTA)**, a form of prediction ensembling.
- **Prediction Averaging**: Predictions from multiple augmented versions (flips/rotations) of a single image are averaged to reduce variance and improve the R² score by ~0.02.

---

## 🧠 Deep Learning Model Details

The system employs a state-of-the-art computer vision architecture specifically tuned for agricultural regression tasks.

### 1. Model Architecture
- **Backbone**: **EfficientNet-B4** (via `timm` library).
- **Rationale**: EfficientNet-B4 was selected for its superior **Compound Scaling** (balancing depth, width, and resolution). It handles the complex textures of pasture imagery more effectively than ResNet variants while maintaining a smaller memory footprint.
- **Regression Head**: The classification head is replaced with a custom linear layer outputting 5 continuous values.
- **Input Resolution**: **380x380** pixels (Native B4 resolution).
- **Pretraining**: Initialized with **ImageNet-1k** weights for robust feature extraction.

### 2. Training Methodology
The training pipeline is engineered for stability and high performance on mid-range hardware:

- **Optimizer**: `AdamW` (Decoupled Weight Decay Regularization). 
  - *Why?* Better generalization than standard Adam by decoupling weight decay from the gradient update.
- **Scheduler**: `CosineAnnealingLR`.
  - *Why?* Smoothly anneals the learning rate from `1e-4` down to `1e-6`, allowing for precise convergence in the later stages of training.
- **Loss Function**: Custom **Weighted MSE Loss**.
  - Optimized directly for the competition metric by weighting the primary target (`Dry_Total_g`) at 50% of the total loss.
- **Precision**: **Mixed Precision (AMP)** enabled.
  - Uses `torch.cuda.amp` to reduce VRAM requirements by ~40% and speed up computations on T4/GTX 1650 GPUs.

### 3. Data Augmentation & Preprocessing
To prevent overfitting and improve robustness to lighting/perspective changes:
- **Spatial Augmentation**: Random Horizontal and Vertical flips (p=0.5).
- **Color Augmentation**: `ColorJitter` adjusting brightness, contrast, and saturation by 20%.
- **Normalization**: Standardized using ImageNet statistics (`mean=[0.485, 0.456, 0.406]`, `std=[0.229, 0.224, 0.225]`).

---

## ⚙️ Configuration & Hyperparameters

The following configuration is defined in [train.py]

| Parameter | Value | Description |
| :--- | :--- | :--- |
| **Epochs** | 50 | Total training iterations |
| **Batch Size** | 4 | Optimized for GTX 1650 consistency |
| **Learning Rate** | 1e-4 | Initial LR for AdamW |
| **Weight Decay** | 1e-5 | L2 regularization strength |
| **Val Split** | 0.2 | 80/20 Train-Validation ratio |
| **Dropout** | 0.3 | Dropout layer in the regression head |

---

## 🚀 Running the Pipeline

### 1. Training
The training script manages the full cycle: data loading, training, validation, and checkpointing.

```bash
# Navigate to src directory
cd src

# Start training
python train.py
```
*Best model weights are saved automatically to `models/best_model.pth`.*

### 2. Validation & Metrics
Calculate the **Weighted R² Score** on the validation set:

```bash
python validate.py
```

> [!NOTE]
> **Performance Targets**: The system is designed to achieve a **Weighted R² > 0.76**, which aligns with top-tier leaderboard performance for image-only models.

### 3. Inference & Submission
For Kaggle submission generation:

- **Standard**: `python inference.py` (Fast)
- **Enhanced**: `python tta.py` (Uses Test-Time Augmentation for +0.02 score improvement)

---

## 📁 Project Structure

```text
├── api/                # FastAPI backend implementation
│   ├── main.py         # Primary API server
│   └── test_client.py  # SDK for testing API endpoints
├── app/                # Next.js frontend source
│   ├── components/     # UI building blocks (Dashboard, Charts, Sliders)
│   ├── constants.ts    # Shared metadata and weights
│   └── page.tsx        # Main application logic
├── src/                # Model architecture and training scripts
│   ├── model.py        # EfficientNet-B4 implementation
│   ├── dataset.py      # Data loading and augmentation
│   └── train.py        # Mixed precision training pipeline
├── data/               # Project data (images and CSVs)
├── models/             # Trained model checkpoints (.pth)
└── requirements.txt    # Unified Python dependencies
```

---

## 📄 License & Credits
Developed for educational and research purposes as part of the CSIRO Biomass Competition. Built by Abdullah
