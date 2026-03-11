#!/usr/bin/env python3
"""
Kafka Consumer - Real-Time ML Inference & Anomaly Detection
Milestone 4.1: Kafka Streaming Integration

Consumes patient vitals, performs ML inference, and detects anomalies in real-time
"""

import json
import sys
import os
import numpy as np
from datetime import datetime
from collections import defaultdict, deque
from kafka import KafkaConsumer
import tensorflow as tf
import joblib
import threading
import tkinter as tk
from tkinter import messagebox

# Suppress TensorFlow warnings
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'

# Kafka Configuration
KAFKA_BOOTSTRAP_SERVERS = ['localhost:9092']
KAFKA_TOPIC = 'patient_vitals'
KAFKA_GROUP_ID = 'anomaly_detection_group'

# Model Configuration
WINDOW_SIZE = 10  # Number of timesteps for sliding window
SELECTED_FEATURES = [
    'Heart Rate', 'Respiratory Rate', 'Body Temperature', 'Oxygen Saturation',
    'Systolic Blood Pressure', 'Diastolic Blood Pressure', 'Derived_HRV', 'Derived_MAP'
]

# Anomaly Thresholds
SEVERITY_THRESHOLDS = {
    'LOW': 0.33,
    'MEDIUM': 0.67,
    'HIGH': 0.67  # Anything >= 0.67 is HIGH
}

class AnomalyDetectionConsumer:
    """Real-time anomaly detection consumer"""
    
    def __init__(self):
        """Initialize consumer and load ML models"""
        self.consumer = None
        self.autoencoder = None
        self.isolation_forest = None
        self.scaler = None
        self.patient_windows = defaultdict(lambda: deque(maxlen=WINDOW_SIZE))
        self.message_count = 0
        self.anomaly_count = 0
        self.alert_queue = []
        
        # Initialize GUI root (for popup alerts)
        self.root = None
        self.alert_active = False
        
    def load_models(self):
        """Load trained ML models"""
        print("\n" + "=" * 80)
        print(" LOADING TRAINED MODELS")
        print("=" * 80)
        
        try:
            # Load Autoencoder
            print("Loading Autoencoder...")
            self.autoencoder = tf.keras.models.load_model('models/autoencoder_model.keras')
            print(f"✅ Autoencoder loaded - Input shape: {self.autoencoder.input_shape}")
            
            # Load Isolation Forest
            print("Loading Isolation Forest...")
            self.isolation_forest = joblib.load('models/isolation_forest.pkl')
            print(f"✅ Isolation Forest loaded - {self.isolation_forest.n_estimators} estimators")
            
            # Load Scaler
            print("Loading MinMaxScaler...")
            self.scaler = joblib.load('models/scaler.pkl')
            print(f"✅ Scaler loaded - {len(self.scaler.data_min_)} features")
            
            print("=" * 80)
            return True
            
        except Exception as e:
            print(f"❌ Failed to load models: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def create_consumer(self):
        """Initialize Kafka consumer"""
        try:
            self.consumer = KafkaConsumer(
                KAFKA_TOPIC,
                bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
                group_id=KAFKA_GROUP_ID,
                value_deserializer=lambda m: json.loads(m.decode('utf-8')),
                key_deserializer=lambda k: k.decode('utf-8') if k else None,
                auto_offset_reset='latest',  # Start from latest messages
                enable_auto_commit=True,
                max_poll_records=10
            )
            print("✅ Kafka Consumer initialized successfully")
            return True
        except Exception as e:
            print(f"❌ Failed to initialize Kafka Consumer: {e}")
            return False
    
    def extract_features(self, vital_data):
        """Extract feature values in correct order"""
        return [vital_data[feature] for feature in SELECTED_FEATURES]
    
    def perform_inference(self, patient_id, window_data):
        """
        Perform ML inference on sliding window
        
        Returns:
            dict: Anomaly detection results with severity
        """
        try:
            # Convert to numpy array and scale
            window_array = np.array(window_data)  # Shape: (10, 8)
            window_scaled = self.scaler.transform(window_array)
            
            # Prepare for Autoencoder (batch dimension)
            window_input = window_scaled.reshape(1, WINDOW_SIZE, 8)  # Shape: (1, 10, 8)
            
            # Autoencoder reconstruction
            reconstructed = self.autoencoder.predict(window_input, verbose=0)
            reconstruction_error = np.mean(np.square(window_input - reconstructed))
            
            # Isolation Forest scoring
            window_flat = window_input.reshape(1, -1)  # Shape: (1, 80)
            iso_score = self.isolation_forest.score_samples(window_flat)[0]
            iso_prediction = self.isolation_forest.predict(window_flat)[0]
            
            # Normalize scores
            autoencoder_norm = min(reconstruction_error / 0.1, 1.0)
            iso_norm = 1 / (1 + np.exp(iso_score))  # Sigmoid transformation
            
            # Combined score (60% Autoencoder, 40% Isolation Forest)
            combined_score = 0.6 * autoencoder_norm + 0.4 * iso_norm
            
            # Severity classification
            if combined_score < SEVERITY_THRESHOLDS['LOW']:
                severity = 'LOW'
                is_anomaly = False
            elif combined_score < SEVERITY_THRESHOLDS['MEDIUM']:
                severity = 'MEDIUM'
                is_anomaly = True
            else:
                severity = 'HIGH'
                is_anomaly = True
            
            # Feature importance (identify anomalous vitals)
            feature_errors = np.mean(np.square(window_input - reconstructed), axis=1)[0]
            top_contributing_features = np.argsort(feature_errors)[-3:][::-1]
            contributing_vitals = [SELECTED_FEATURES[i] for i in top_contributing_features]
            
            return {
                'patient_id': patient_id,
                'is_anomaly': is_anomaly,
                'severity': severity,
                'combined_score': float(combined_score),
                'autoencoder_error': float(reconstruction_error),
                'isolation_score': float(iso_score),
                'contributing_vitals': contributing_vitals,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"❌ Inference error for {patient_id}: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def show_anomaly_alert(self, result):
        """Display GUI alert for critical anomalies"""
        try:
            if not self.alert_active:
                self.alert_active = True
                
                # Create alert window
                alert_window = tk.Toplevel(self.root)
                alert_window.title(f"⚠️ Anomaly Detected - {result['patient_id']}")
                alert_window.geometry("500x300")
                alert_window.configure(bg='#FF6B6B')
                
                # Alert header
                header = tk.Label(
                    alert_window,
                    text=f"🚨 ANOMALY DETECTED",
                    font=('Arial', 20, 'bold'),
                    bg='#FF6B6B',
                    fg='white'
                )
                header.pack(pady=10)
                
                # Patient info
                info_frame = tk.Frame(alert_window, bg='white')
                info_frame.pack(pady=10, padx=20, fill='both', expand=True)
                
                tk.Label(
                    info_frame,
                    text=f"Patient ID: {result['patient_id']}",
                    font=('Arial', 14, 'bold'),
                    bg='white'
                ).pack(anchor='w', padx=10, pady=5)
                
                tk.Label(
                    info_frame,
                    text=f"Severity: {result['severity']}",
                    font=('Arial', 12),
                    bg='white',
                    fg='red' if result['severity'] == 'HIGH' else 'orange'
                ).pack(anchor='w', padx=10, pady=2)
                
                tk.Label(
                    info_frame,
                    text=f"Anomaly Score: {result['combined_score']:.3f}",
                    font=('Arial', 12),
                    bg='white'
                ).pack(anchor='w', padx=10, pady=2)
                
                tk.Label(
                    info_frame,
                    text=f"Contributing Vitals: {', '.join(result['contributing_vitals'])}",
                    font=('Arial', 10),
                    bg='white',
                    wraplength=450
                ).pack(anchor='w', padx=10, pady=5)
                
                tk.Label(
                    info_frame,
                    text=f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
                    font=('Arial', 9),
                    bg='white',
                    fg='gray'
                ).pack(anchor='w', padx=10, pady=2)
                
                # Close button
                def close_alert():
                    self.alert_active = False
                    alert_window.destroy()
                
                btn = tk.Button(
                    alert_window,
                    text="Acknowledge",
                    command=close_alert,
                    font=('Arial', 12, 'bold'),
                    bg='white',
                    fg='#FF6B6B',
                    padx=20,
                    pady=5
                )
                btn.pack(pady=10)
                
                # Auto-close after 10 seconds
                alert_window.after(10000, close_alert)
                
        except Exception as e:
            print(f"Warning: Could not create GUI alert: {e}")
            self.alert_active = False
    
    def log_anomaly(self, result):
        """Log anomaly to file"""
        try:
            log_file = 'data/anomaly_alerts.log'
            with open(log_file, 'a') as f:
                f.write(f"{result['timestamp']} | {result['patient_id']} | "
                       f"{result['severity']} | Score={result['combined_score']:.3f} | "
                       f"Vitals: {', '.join(result['contributing_vitals'])}\n")
        except Exception as e:
            print(f"Warning: Could not write to log file: {e}")
    
    def consume_and_detect(self):
        """Main consumption and detection loop"""
        print("\n" + "=" * 80)
        print(" KAFKA CONSUMER - REAL-TIME ANOMALY DETECTION")
        print("=" * 80)
        print(f"Topic: {KAFKA_TOPIC}")
        print(f"Group ID: {KAFKA_GROUP_ID}")
        print(f"Window Size: {WINDOW_SIZE} timesteps")
        print("Press Ctrl+C to stop")
        print("=" * 80 + "\n")
        
        try:
            for message in self.consumer:
                vital_data = message.value
                patient_id = vital_data['patient_id']
                
                # Extract features
                features = self.extract_features(vital_data)
                
                # Add to patient's sliding window
                self.patient_windows[patient_id].append(features)
                
                self.message_count += 1
                
                # Perform inference when window is full
                if len(self.patient_windows[patient_id]) == WINDOW_SIZE:
                    result = self.perform_inference(
                        patient_id,
                        list(self.patient_windows[patient_id])
                    )
                    
                    if result:
                        # Display result
                        if result['is_anomaly']:
                            self.anomaly_count += 1
                            status = f"🔴 ANOMALY"
                            print(f"{status} : {result}")
                            
                            # Log to file
                            self.log_anomaly(result)
                            
                            # Trigger GUI alert for HIGH severity
                            if result['severity'] == 'HIGH' and self.root:
                                threading.Thread(
                                    target=self.show_anomaly_alert,
                                    args=(result,),
                                    daemon=True
                                ).start()
                        else:
                            print(f"🟢 NORMAL | Patient={patient_id} | Score={result['combined_score']:.3f}")
                
                # Progress update every 100 messages
                if self.message_count % 100 == 0:
                    print(f"\n📊 Processed: {self.message_count} messages | "
                          f"Anomalies detected: {self.anomaly_count}\n")
                          
        except KeyboardInterrupt:
            print(f"\n\n⏹️  Consumer stopped by user")
        except Exception as e:
            print(f"\n❌ Consumer error: {e}")
            import traceback
            traceback.print_exc()
        finally:
            print(f"\n📊 Final Statistics:")
            print(f"   Total messages: {self.message_count}")
            print(f"   Anomalies detected: {self.anomaly_count}")
            print(f"   Anomaly rate: {(self.anomaly_count/max(self.message_count,1))*100:.2f}%")
            self.consumer.close()
            print("✅ Consumer closed successfully")
    
    def run(self):
        """Main execution"""
        print("\n" + "=" * 80)
        print(" MILESTONE 4.1: KAFKA STREAMING CONSUMER WITH ML INFERENCE")
        print(" Real-Time Patient Anomaly Detection System")
        print("=" * 80)
        
        # Load ML models
        if not self.load_models():
            sys.exit(1)
        
        # Create Kafka consumer
        if not self.create_consumer():
            sys.exit(1)
        
        # Initialize Tkinter root for alerts (in background)
        try:
            self.root = tk.Tk()
            self.root.withdraw()  # Hide main window
        except Exception as e:
            print(f"Warning: Could not initialize GUI (alerts will be text-only): {e}")
        
        # Start consuming
        self.consume_and_detect()

def main():
    """Entry point"""
    consumer = AnomalyDetectionConsumer()
    consumer.run()

if __name__ == "__main__":
    main()
