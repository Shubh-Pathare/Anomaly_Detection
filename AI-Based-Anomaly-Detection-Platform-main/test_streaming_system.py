#!/usr/bin/env python3
"""
Quick Test - Verify Kafka Streaming System Readiness
Milestone 4.1 Pre-flight Check
"""

import sys
import os

def print_header(title):
    print("\n" + "=" * 80)
    print(f" {title}")
    print("=" * 80)

def check_kafka_connection():
    """Check if Kafka is running and accessible"""
    print_header("STEP 1: KAFKA CONNECTION CHECK")
    
    try:
        from kafka import KafkaProducer, KafkaConsumer
        from kafka.errors import NoBrokersAvailable
        
        print("Attempting to connect to Kafka on localhost:9092...")
        
        # Try to create a test producer
        try:
            producer = KafkaProducer(
                bootstrap_servers=['localhost:9092'],
                request_timeout_ms=5000,
                connections_max_idle_ms=5000
            )
            producer.close()
            print("✅ Kafka broker is RUNNING and accessible")
            return True
        except NoBrokersAvailable:
            print("❌ Kafka broker is NOT accessible")
            print("\n   Start Kafka with:")
            print("   1. bin/zookeeper-server-start.sh config/zookeeper.properties")
            print("   2. bin/kafka-server-start.sh config/server.properties")
            return False
            
    except ImportError:
        print("❌ kafka-python-ng not installed")
        print("   Install with: pip install kafka-python-ng")
        return False
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return False

def check_models():
    """Check if ML models exist"""
    print_header("STEP 2: ML MODELS CHECK")
    
    models = {
        'models/autoencoder_model.keras': 'Autoencoder',
        'models/isolation_forest.pkl': 'Isolation Forest',
        'models/scaler.pkl': 'MinMaxScaler'
    }
    
    all_exist = True
    for filepath, name in models.items():
        if os.path.exists(filepath):
            size_mb = os.path.getsize(filepath) / (1024 * 1024)
            print(f"✅ {name:20} - {size_mb:.2f} MB")
        else:
            print(f"❌ {name:20} - NOT FOUND")
            all_exist = False
    
    if not all_exist:
        print("\n   Run the Jupyter notebook (Milestone 3) to train models")
    
    return all_exist

def check_dataset():
    """Check if dataset exists"""
    print_header("STEP 3: DATASET CHECK")
    
    dataset_paths = [
        'datasets/human_vital_signs_dataset_2024.csv',
        'data/human_vital_signs_dataset_2024.csv'
    ]
    
    for dataset_path in dataset_paths:
        if os.path.exists(dataset_path):
            import pandas as pd
            df = pd.read_csv(dataset_path)
            print(f"✅ Dataset found at {dataset_path} - {len(df):,} records")
            return True
    
    print(f"❌ Dataset not found in datasets/ or data/ folder")
    return False

def check_dependencies():
    """Check if required packages are installed"""
    print_header("STEP 4: PYTHON DEPENDENCIES CHECK")
    
    required = {
        'kafka': 'kafka-python-ng',
        'tensorflow': 'tensorflow',
        'sklearn': 'scikit-learn',
        'joblib': 'joblib',
        'pandas': 'pandas',
        'numpy': 'numpy'
    }
    
    all_installed = True
    for module, package in required.items():
        try:
            __import__(module)
            print(f"✅ {package:25}")
        except ImportError:
            print(f"❌ {package:25} - NOT INSTALLED")
            all_installed = False
    
    return all_installed

def create_topic_if_needed():
    """Create Kafka topic if it doesn't exist"""
    print_header("STEP 5: KAFKA TOPIC CHECK")
    
    try:
        from kafka.admin import KafkaAdminClient, NewTopic
        
        admin_client = KafkaAdminClient(
            bootstrap_servers=['localhost:9092'],
            request_timeout_ms=5000
        )
        
        existing_topics = admin_client.list_topics()
        
        if 'patient_vitals' in existing_topics:
            print("✅ Topic 'patient_vitals' already exists")
        else:
            print("⚠️  Topic 'patient_vitals' does not exist")
            print("   Creating topic...")
            
            topic = NewTopic(
                name='patient_vitals',
                num_partitions=3,
                replication_factor=1
            )
            
            admin_client.create_topics([topic])
            print("✅ Topic 'patient_vitals' created successfully")
        
        admin_client.close()
        return True
        
    except Exception as e:
        print(f"❌ Topic check failed: {e}")
        print("\n   Create manually with:")
        print("   bin/kafka-topics.sh --create --topic patient_vitals \\")
        print("     --bootstrap-server localhost:9092 --partitions 3 --replication-factor 1")
        return False

def main():
    """Run all checks"""
    print("\n" + "=" * 80)
    print(" MILESTONE 4.1: STREAMING SYSTEM READINESS CHECK")
    print("=" * 80)
    
    checks = [
        ("Dependencies", check_dependencies()),
        ("Models", check_models()),
        ("Dataset", check_dataset()),
        ("Kafka Connection", check_kafka_connection()),
        ("Kafka Topic", create_topic_if_needed())
    ]
    
    print_header("SUMMARY")
    
    passed = sum(1 for _, result in checks if result)
    total = len(checks)
    
    for name, result in checks:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status:10} - {name}")
    
    print("\n" + "=" * 80)
    if passed == total:
        print(" ✅ ALL CHECKS PASSED - SYSTEM READY")
        print("=" * 80)
        print("\nNext steps:")
        print("  1. Start consumer: python streaming_consumer_ml.py")
        print("  2. Start producer: python streaming_producer.py")
        print("\nSee MILESTONE_4_1_README.md for detailed instructions")
        sys.exit(0)
    else:
        print(f" ❌ {total - passed}/{total} CHECKS FAILED - SYSTEM NOT READY")
        print("=" * 80)
        print("\nPlease fix the issues above before starting the streaming system")
        sys.exit(1)

if __name__ == "__main__":
    main()
