#!/usr/bin/env python3
"""
Kafka Producer - Real-Time Patient Vitals Streaming
Milestone 4.1: Kafka Streaming Integration

Simulates live patient vital signs streaming to Kafka topic
"""

import json
import time
import random
import os
from datetime import datetime
from kafka import KafkaProducer
import pandas as pd
import sys

# Kafka Configuration
KAFKA_BOOTSTRAP_SERVERS = ['localhost:9092']
KAFKA_TOPIC = 'patient_vitals'

def create_kafka_producer():
    """Initialize Kafka producer with JSON serialization"""
    try:
        producer = KafkaProducer(
            bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
            value_serializer=lambda v: json.dumps(v).encode('utf-8'),
            key_serializer=lambda k: k.encode('utf-8') if k else None,
            acks='all',  # Wait for all replicas to acknowledge
            retries=3,
            max_in_flight_requests_per_connection=1
        )
        print("✅ Kafka Producer initialized successfully")
        return producer
    except Exception as e:
        print(f"❌ Failed to initialize Kafka Producer: {e}")
        sys.exit(1)

def load_patient_data():
    """Load patient vitals dataset"""
    try:
        # Try datasets/ folder first, then data/ folder
        if os.path.exists('datasets/human_vital_signs_dataset_2024.csv'):
            df = pd.read_csv('datasets/human_vital_signs_dataset_2024.csv')
        elif os.path.exists('data/human_vital_signs_dataset_2024.csv'):
            df = pd.read_csv('data/human_vital_signs_dataset_2024.csv')
        else:
            raise FileNotFoundError("Dataset not found in datasets/ or data/ folder")
        
        print(f"✅ Loaded {len(df)} patient vital records")
        return df
    except Exception as e:
        print(f"❌ Failed to load dataset: {e}")
        sys.exit(1)

def stream_patient_vitals(producer, df, delay=0.5):
    """
    Stream patient vitals to Kafka topic
    
    Args:
        producer: Kafka producer instance
        df: DataFrame with patient vitals
        delay: Seconds between messages (default 0.5s = 2 messages/sec)
    """
    print("\n" + "=" * 80)
    print("KAFKA PRODUCER - STREAMING PATIENT VITALS")
    print("=" * 80)
    print(f"Topic: {KAFKA_TOPIC}")
    print(f"Streaming Rate: {1/delay:.1f} messages/second")
    print(f"Total Records: {len(df)}")
    print("Press Ctrl+C to stop streaming")
    print("=" * 80 + "\n")
    
    message_count = 0
    
    try:
        # Stream continuously, looping through dataset
        while True:
            for idx, row in df.iterrows():
                # Create patient vitals message
                vital_data = {
                    'patient_id': row['Patient ID'],
                    'Heart Rate': int(row['Heart Rate']),
                    'Respiratory Rate': int(row['Respiratory Rate']),
                    'Body Temperature': float(row['Body Temperature']),
                    'Oxygen Saturation': float(row['Oxygen Saturation']),
                    'Systolic Blood Pressure': int(row['Systolic Blood Pressure']),
                    'Diastolic Blood Pressure': int(row['Diastolic Blood Pressure']),
                    'Derived_HRV': float(row['Derived_HRV']),
                    'Derived_MAP': float(row['Derived_MAP']),
                    'timestamp': datetime.now().isoformat()
                }
                
                # Send to Kafka topic with patient_id as key (for partitioning)
                future = producer.send(
                    KAFKA_TOPIC,
                    key=str(row['Patient ID']),
                    value=vital_data
                )
                
                # Wait for send to complete
                record_metadata = future.get(timeout=10)
                
                message_count += 1
                
                # Display status (every message)
                status_indicator = "🟢 NORMAL"  # Will be determined by consumer
                print(f"{status_indicator} : {vital_data}")
                
                # Progress update every 100 messages
                if message_count % 100 == 0:
                    producer.flush()
                    print(f"\n📊 Streamed {message_count} messages | "
                          f"Partition: {record_metadata.partition} | "
                          f"Offset: {record_metadata.offset}\n")
                
                time.sleep(delay)
                
    except KeyboardInterrupt:
        print(f"\n\n⏹️  Streaming stopped by user")
        print(f"📊 Total messages sent: {message_count}")
    except Exception as e:
        print(f"\n❌ Error during streaming: {e}")
        import traceback
        traceback.print_exc()
    finally:
        print("\n🔄 Flushing remaining messages...")
        producer.flush()
        producer.close()
        print("✅ Producer closed successfully")

def main():
    """Main execution"""
    print("\n" + "=" * 80)
    print(" MILESTONE 4.1: KAFKA STREAMING PRODUCER")
    print(" Real-Time Patient Vitals Streaming System")
    print("=" * 80)
    
    # Initialize producer
    producer = create_kafka_producer()
    
    # Load patient data
    df = load_patient_data()
    
    # Start streaming
    stream_patient_vitals(producer, df, delay=0.5)

if __name__ == "__main__":
    main()
