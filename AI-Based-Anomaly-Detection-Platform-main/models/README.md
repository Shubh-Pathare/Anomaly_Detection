# Models Directory

This directory contains the trained machine learning models for anomaly detection.

## Required Files

Download the following trained models and place them in this directory:

1. **autoencoder_model.keras** (~2.5 MB)
   - LSTM-based Autoencoder for reconstruction error calculation
   - Trained on 200K+ patient records
   - Architecture: 10 timesteps × 8 features

2. **isolation_forest.pkl** (~1.5 MB)
   - Tree-based outlier detection model
   - 200 estimators, 5% contamination rate

3. **scaler.pkl** (~2 KB)
   - MinMaxScaler for feature normalization
   - Fitted on training data range

## Download Links

**Option 1: Google Colab (Recommended)**
- Train models using the notebooks in `/notebooks/` directory
- Download models from Colab to this directory

**Option 2: Pre-trained Models**
- Contact repository owner for pre-trained model access
- Or train your own using the provided notebooks

## Model Training

See [notebooks/README.md](../notebooks/README.md) for complete training instructions.

Models should be trained using:
- Milestone 1: Data Preprocessing
- Milestone 2: EDA & Feature Engineering  
- Milestone 3: Model Training (GPU recommended)

## File Verification

Once downloaded, verify files exist:
```bash
ls -lh models/
# Should show:
# autoencoder_model.keras  (~2.5 MB)
# isolation_forest.pkl     (~1.5 MB)
# scaler.pkl               (~2 KB)
```

## Note

These files are excluded from git tracking due to their size (see `.gitignore`).
Each user must obtain their own copies following the instructions above.
