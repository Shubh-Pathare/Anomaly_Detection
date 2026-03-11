# Datasets Directory

This directory contains the patient vital signs dataset for model training and real-time streaming.

## Required File

Download and place the following dataset in this directory:

**human_vital_signs_dataset_2024.csv** (~37 MB)
- 200,020 patient records
- 8 vital sign measurements per record
- Columns: Patient ID, Heart Rate, Respiratory Rate, Body Temperature, Oxygen Saturation, Systolic BP, Diastolic BP, Derived HRV, Derived MAP

## Dataset Specifications

| Attribute | Details |
|-----------|---------|
| **Records** | 200,020 rows |
| **Patients** | 200+ unique patient IDs |
| **Features** | 8 vital signs |
| **File Size** | ~37 MB |
| **Format** | CSV (comma-separated) |

## Dataset Columns

1. **Patient ID** - Unique patient identifier (e.g., P001, P002, ...)
2. **Heart Rate** - Beats per minute (40-200 BPM)
3. **Respiratory Rate** - Breaths per minute (10-40)
4. **Body Temperature** - Celsius (35.0-42.0°C)
5. **Oxygen Saturation (SpO₂)** - Percentage (70-100%)
6. **Systolic Blood Pressure** - mmHg (80-200)
7. **Diastolic Blood Pressure** - mmHg (40-150)
8. **Derived HRV** - Heart Rate Variability (calculated)
9. **Derived MAP** - Mean Arterial Pressure (calculated)

## Download Options

**Option 1: Generate Synthetic Dataset**
- Use the data generation scripts in the project (if provided)
- Or create your own synthetic healthcare data

**Option 2: Kaggle/UCI Repository**
- Search for healthcare vital signs datasets
- Ensure data has similar structure (8 vital signs)
- Rename file to `human_vital_signs_dataset_2024.csv`

**Option 3: Contact Repository Owner**
- Request access to the original dataset
- Follow data privacy and HIPAA guidelines

## File Verification

After downloading, verify the dataset:

```bash
# Check file exists and size
ls -lh datasets/human_vital_signs_dataset_2024.csv

# View first few rows
head -n 5 datasets/human_vital_signs_dataset_2024.csv

# Count total records
wc -l datasets/human_vital_signs_dataset_2024.csv
# Should show: 200020 (or similar)
```

## Dataset Preprocessing

The dataset should be preprocessed using notebooks:
1. `notebooks/1_Data_Preprocessing.ipynb` - Cleaning, imputation, scaling
2. `notebooks/2_EDA_Feature_Engineering.ipynb` - Analysis and derived features

## Privacy & Ethics

⚠️ **Important Notes:**
- This is synthetic/simulated data for educational purposes
- Do NOT use real patient data without proper authorization
- Follow HIPAA, GDPR, and local healthcare data regulations
- Anonymize any real data before use

## Note

This directory is excluded from git tracking to prevent large file uploads (see `.gitignore`).
Each user must obtain their own dataset following the instructions above.
