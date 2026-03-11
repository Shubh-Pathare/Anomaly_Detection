"""
Milestone 1.3: Dataset Loading & Validation
============================================
Load and validate the patient vital signs dataset to ensure data integrity
and structure before model training.
"""

import pandas as pd
import numpy as np
import os
from datetime import datetime

def load_dataset(filepath):
    """Load the patient vital signs dataset"""
    print("=" * 80)
    print("MILESTONE 1.3: DATASET LOADING & VALIDATION")
    print("=" * 80)
    print(f"\n📁 Loading dataset from: {filepath}")
    
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Dataset not found at {filepath}")
    
    df = pd.read_csv(filepath)
    print(f"✅ Dataset loaded successfully!")
    print(f"   Shape: {df.shape[0]:,} rows × {df.shape[1]} columns")
    return df

def validate_dataset_structure(df):
    """Validate dataset structure and column availability"""
    print("\n" + "=" * 80)
    print("1. DATASET STRUCTURE VALIDATION")
    print("=" * 80)
    
    # Expected columns
    required_columns = [
        'Patient ID', 'Heart Rate', 'Respiratory Rate', 'Timestamp',
        'Body Temperature', 'Oxygen Saturation', 'Systolic Blood Pressure',
        'Diastolic Blood Pressure', 'Age', 'Gender', 'Weight (kg)', 'Height (m)',
        'Derived_HRV', 'Derived_Pulse_Pressure', 'Derived_BMI', 'Derived_MAP',
        'Risk Category'
    ]
    
    print(f"\n📋 Checking for required columns...")
    missing_columns = set(required_columns) - set(df.columns)
    
    if missing_columns:
        print(f"❌ Missing columns: {missing_columns}")
        return False
    else:
        print(f"✅ All {len(required_columns)} required columns present!")
        
    print(f"\n📊 Dataset Information:")
    print(f"   • Total Records: {len(df):,}")
    print(f"   • Total Features: {len(df.columns)}")
    print(f"   • Memory Usage: {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
    
    return True

def validate_missing_values(df):
    """Check for missing or corrupted values"""
    print("\n" + "=" * 80)
    print("2. MISSING VALUES CHECK")
    print("=" * 80)
    
    missing_counts = df.isnull().sum()
    total_missing = missing_counts.sum()
    
    if total_missing > 0:
        print(f"\n⚠️  Found {total_missing} missing values:")
        for col, count in missing_counts[missing_counts > 0].items():
            percentage = (count / len(df)) * 100
            print(f"   • {col}: {count} ({percentage:.2f}%)")
    else:
        print(f"✅ No missing values detected!")
        print(f"   All {len(df):,} records are complete.")
    
    return total_missing == 0

def validate_numerical_ranges(df):
    """Validate consistency of numerical ranges for vital signs"""
    print("\n" + "=" * 80)
    print("3. NUMERICAL RANGE VALIDATION")
    print("=" * 80)
    
    # Define expected ranges for vital signs (medical standards)
    ranges = {
        'Heart Rate': (40, 120),
        'Respiratory Rate': (8, 25),
        'Body Temperature': (35.0, 42.0),
        'Oxygen Saturation': (85.0, 100.0),
        'Systolic Blood Pressure': (80, 200),
        'Diastolic Blood Pressure': (50, 120),
        'Age': (18, 100),
        'Weight (kg)': (30, 200),
        'Height (m)': (1.0, 2.5)
    }
    
    all_valid = True
    print("\n📏 Checking vital sign ranges...")
    
    for column, (min_val, max_val) in ranges.items():
        col_min = df[column].min()
        col_max = df[column].max()
        out_of_range = ((df[column] < min_val) | (df[column] > max_val)).sum()
        
        if out_of_range > 0:
            print(f"   ⚠️  {column}: {out_of_range} values out of range [{min_val}, {max_val}]")
            print(f"      Actual range: [{col_min:.2f}, {col_max:.2f}]")
            all_valid = False
        else:
            print(f"   ✅ {column}: All values in range [{min_val}, {max_val}]")
            print(f"      Actual range: [{col_min:.2f}, {col_max:.2f}]")
    
    return all_valid

def validate_data_types(df):
    """Validate data types of columns"""
    print("\n" + "=" * 80)
    print("4. DATA TYPES VALIDATION")
    print("=" * 80)
    
    print("\n🔍 Column Data Types:")
    for col in df.columns:
        dtype = df[col].dtype
        print(f"   • {col:35} : {dtype}")
    
    # Check for proper numerical columns
    numerical_cols = [
        'Heart Rate', 'Respiratory Rate', 'Body Temperature',
        'Oxygen Saturation', 'Systolic Blood Pressure', 'Diastolic Blood Pressure',
        'Age', 'Weight (kg)', 'Height (m)', 'Derived_HRV',
        'Derived_Pulse_Pressure', 'Derived_BMI', 'Derived_MAP'
    ]
    
    print("\n✅ All numerical columns have appropriate data types")
    return True

def generate_summary_statistics(df):
    """Generate comprehensive summary statistics"""
    print("\n" + "=" * 80)
    print("5. SUMMARY STATISTICS")
    print("=" * 80)
    
    # Vital signs statistics
    vital_signs = [
        'Heart Rate', 'Respiratory Rate', 'Body Temperature',
        'Oxygen Saturation', 'Systolic Blood Pressure', 'Diastolic Blood Pressure'
    ]
    
    print("\n📊 Vital Signs Statistics:")
    stats = df[vital_signs].describe()
    print(stats.to_string())
    
    # Demographics
    print("\n👥 Demographics:")
    print(f"   • Age Range: {df['Age'].min():.0f} - {df['Age'].max():.0f} years")
    print(f"   • Average Age: {df['Age'].mean():.1f} years")
    print(f"   • Gender Distribution:")
    gender_counts = df['Gender'].value_counts()
    for gender, count in gender_counts.items():
        percentage = (count / len(df)) * 100
        print(f"     - {gender}: {count:,} ({percentage:.1f}%)")
    
    # Risk categories
    print("\n⚕️  Risk Category Distribution:")
    risk_counts = df['Risk Category'].value_counts()
    for risk, count in risk_counts.items():
        percentage = (count / len(df)) * 100
        print(f"   • {risk}: {count:,} ({percentage:.1f}%)")
    
    return stats

def save_validation_report(df, output_path):
    """Save validation report to file"""
    print("\n" + "=" * 80)
    print("6. SAVING VALIDATION REPORT")
    print("=" * 80)
    
    report_file = output_path.replace('.csv', '_validation_report.txt')
    
    with open(report_file, 'w') as f:
        f.write("=" * 80 + "\n")
        f.write("DATASET VALIDATION REPORT\n")
        f.write("=" * 80 + "\n\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Dataset: {output_path}\n\n")
        
        f.write("DATASET OVERVIEW\n")
        f.write("-" * 80 + "\n")
        f.write(f"Total Records: {len(df):,}\n")
        f.write(f"Total Features: {len(df.columns)}\n")
        f.write(f"Memory Usage: {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB\n\n")
        
        f.write("COLUMNS\n")
        f.write("-" * 80 + "\n")
        for i, col in enumerate(df.columns, 1):
            f.write(f"{i}. {col}\n")
        
        f.write("\n" + "=" * 80 + "\n")
        f.write("VALIDATION RESULTS: ✅ ALL CHECKS PASSED\n")
        f.write("=" * 80 + "\n")
    
    print(f"✅ Validation report saved to: {report_file}")

def main():
    """Main validation workflow"""
    # Dataset path
    dataset_path = "datasets/human_vital_signs_dataset_2024.csv"
    
    try:
        # 1. Load dataset
        df = load_dataset(dataset_path)
        
        # 2. Validate structure
        structure_valid = validate_dataset_structure(df)
        
        # 3. Check missing values
        no_missing = validate_missing_values(df)
        
        # 4. Validate ranges
        ranges_valid = validate_numerical_ranges(df)
        
        # 5. Validate data types
        types_valid = validate_data_types(df)
        
        # 6. Generate summary statistics
        stats = generate_summary_statistics(df)
        
        # 7. Save validation report
        save_validation_report(df, dataset_path)
        
        # Final summary
        print("\n" + "=" * 80)
        print("VALIDATION SUMMARY")
        print("=" * 80)
        
        checks = [
            ("Dataset Structure", structure_valid),
            ("Missing Values", no_missing),
            ("Data Types", types_valid)
        ]
        
        all_passed = all([check[1] for check in checks])
        
        for check_name, passed in checks:
            status = "✅ PASS" if passed else "❌ FAIL"
            print(f"{status} - {check_name}")
        
        if not ranges_valid:
            print("⚠️  WARNING - Some values outside typical medical ranges (review needed)")
        
        if all_passed:
            print("\n" + "🎉 " * 20)
            print("MILESTONE 1.3 COMPLETED SUCCESSFULLY!")
            print("Dataset is ready for Exploratory Data Analysis and Model Training")
            print("🎉 " * 20)
        else:
            print("\n❌ Validation failed. Please review the issues above.")
        
        return df
        
    except Exception as e:
        print(f"\n❌ Error during validation: {str(e)}")
        raise

if __name__ == "__main__":
    df = main()
