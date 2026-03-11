#!/usr/bin/env python3
"""
Enhanced Kafka Consumer - Real-Time ML Inference with Explainability
Activities 4.2, 4.3, 4.4: Patient-wise monitoring, Explainability, Email alerts

Consumes patient vitals, performs ML inference with detailed explainability,
and sends email alerts for critical anomalies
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
from email_alert_system import EmailAlertSystem
from database_config import insert_anomaly_log

# Suppress TensorFlow warnings
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'

# Kafka Configuration
KAFKA_BOOTSTRAP_SERVERS = ['localhost:9092']
KAFKA_TOPIC = 'patient_vitals'
KAFKA_GROUP_ID = 'anomaly_detection_group_v2'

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

class EnhancedAnomalyDetectionConsumer:
    """Real-time anomaly detection with explainability and email alerts"""
    
    def __init__(self):
        """Initialize consumer and load ML models"""
        self.consumer = None
        self.autoencoder = None
        self.isolation_forest = None
        self.scaler = None
        
        # Patient-wise tracking (Activity 4.2)
        self.patient_windows = defaultdict(lambda: deque(maxlen=WINDOW_SIZE))
        self.patient_baselines = defaultdict(lambda: {  # Track patient baselines
            'heart_rate_avg': 0,
            'temp_avg': 0,
            'spo2_avg': 0,
            'bp_systolic_avg': 0,
            'samples_count': 0
        })
        
        # Statistics
        self.message_count = 0
        self.anomaly_count = 0
        
        # Email alert system (Activity 4.4)
        self.email_system = EmailAlertSystem(cooldown_minutes=15)
        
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
    
    def update_patient_baseline(self, patient_id, vitals):
        """
        Update patient baseline statistics (Activity 4.2)
        
        Args:
            patient_id: Patient identifier
            vitals: Current vital signs
        """
        baseline = self.patient_baselines[patient_id]
        n = baseline['samples_count']
        
        # Running average update
        baseline['heart_rate_avg'] = (baseline['heart_rate_avg'] * n + vitals['Heart Rate']) / (n + 1)
        baseline['temp_avg'] = (baseline['temp_avg'] * n + vitals['Body Temperature']) / (n + 1)
        baseline['spo2_avg'] = (baseline['spo2_avg'] * n + vitals['Oxygen Saturation']) / (n + 1)
        baseline['bp_systolic_avg'] = (baseline['bp_systolic_avg'] * n + vitals['Systolic Blood Pressure']) / (n + 1)
        baseline['samples_count'] = n + 1
    
    def extract_features(self, vital_data):
        """Extract feature values in correct order"""
        return [vital_data[feature] for feature in SELECTED_FEATURES]
    
    def calculate_explainability(self, window_scaled, reconstructed, current_vitals, patient_id):
        """
        Calculate detailed explainability with percentages (Activity 4.3)
        
        Args:
            window_scaled: Scaled window data
            reconstructed: Autoencoder reconstruction
            current_vitals: Current vital sign values (original scale)
            patient_id: Patient identifier
            
        Returns:
            dict: Explainability information
        """
        # Calculate per-feature reconstruction errors (across window)
        feature_errors = np.mean(np.square(window_scaled - reconstructed), axis=1)[0]
        
        # Get baseline for comparison
        baseline = self.patient_baselines[patient_id]
        
        # Calculate percentage contributions
        total_error = np.sum(feature_errors)
        feature_percentages = (feature_errors / total_error * 100) if total_error > 0 else np.zeros_like(feature_errors)
        
        # Get top 3 contributing features
        top_indices = np.argsort(feature_errors)[-3:][::-1]
        
        # Build explainability factors
        contributing_factors = []
        for idx in top_indices:
            feature_name = SELECTED_FEATURES[idx]
            current_value = current_vitals[feature_name]
            
            # Determine if elevated/decreased
            if feature_name == 'Heart Rate':
                baseline_val = baseline['heart_rate_avg']
                if current_value > baseline_val * 1.1:
                    status = 'elevated'
                elif current_value < baseline_val * 0.9:
                    status = 'decreased'
                else:
                    status = 'abnormal pattern'
            elif feature_name == 'Body Temperature':
                baseline_val = baseline['temp_avg']
                if current_value > baseline_val * 1.05:
                    status = 'elevated'
                elif current_value < baseline_val * 0.95:
                    status = 'decreased'
                else:
                    status = 'abnormal pattern'
            elif feature_name == 'Oxygen Saturation':
                baseline_val = baseline['spo2_avg']
                if current_value < baseline_val * 0.95:
                    status = 'decreased'
                else:
                    status = 'abnormal pattern'
            elif feature_name == 'Systolic Blood Pressure':
                baseline_val = baseline['bp_systolic_avg']
                if current_value > baseline_val * 1.1:
                    status = 'elevated'
                else:
                    status = 'abnormal pattern'
            else:
                status = 'abnormal pattern'
            
            contributing_factors.append(f"{feature_name} {status}")
        
        # Primary contributor
        primary_idx = top_indices[0]
        primary_contributor = SELECTED_FEATURES[primary_idx]
        primary_percentage = feature_percentages[primary_idx]
        
        return {
            'contributing_factors': contributing_factors,
            'primary_contributor': primary_contributor,
            'primary_percentage': float(primary_percentage),
            'feature_errors': feature_errors.tolist(),
            'feature_percentages': feature_percentages.tolist()
        }
    
    def perform_inference(self, patient_id, window_data, current_vitals):
        """
        Perform ML inference on sliding window with explainability
        
        Args:
            patient_id: Patient identifier
            window_data: Sliding window of vital signs
            current_vitals: Current (most recent) vital signs
            
        Returns:
            dict: Anomaly detection results with explainability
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
            
            # Calculate explainability (Activity 4.3)
            explainability = self.calculate_explainability(
                window_input, reconstructed, current_vitals, patient_id
            )
            
            return {
                'patient_id': patient_id,
                'is_anomaly': is_anomaly,
                'severity': severity,
                'combined_score': float(combined_score),
                'autoencoder_error': float(reconstruction_error),
                'isolation_score': float(iso_score),
                'explainability': explainability,
                'current_vitals': current_vitals,
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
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
                alert_window.geometry("600x400")
                alert_window.configure(bg='#FF6B6B')
                
                # Alert header
                header = tk.Label(
                    alert_window,
                    text=f"🚨 CRITICAL HEALTH ANOMALY",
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
                    text=f"Anomaly Score: {result['combined_score']:.4f}",
                    font=('Arial', 12),
                    bg='white'
                ).pack(anchor='w', padx=10, pady=2)
                
                # Explainability section
                expl = result['explainability']
                tk.Label(
                    info_frame,
                    text="Explainability:",
                    font=('Arial', 11, 'bold'),
                    bg='white'
                ).pack(anchor='w', padx=10, pady=(10, 5))
                
                for factor in expl['contributing_factors']:
                    tk.Label(
                        info_frame,
                        text=f"  • {factor}",
                        font=('Arial', 10),
                        bg='white'
                    ).pack(anchor='w', padx=20, pady=2)
                
                tk.Label(
                    info_frame,
                    text=f"Primary Contributor: {expl['primary_contributor']} ({expl['primary_percentage']:.1f}%)",
                    font=('Arial', 10, 'bold'),
                    bg='white',
                    fg='#FF6B6B'
                ).pack(anchor='w', padx=10, pady=5)
                
                tk.Label(
                    info_frame,
                    text=f"Time: {result['timestamp']}",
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
                
                # Auto-close after 15 seconds
                alert_window.after(15000, close_alert)
                
        except Exception as e:
            print(f"Warning: Could not create GUI alert: {e}")
            self.alert_active = False
    
    def log_anomaly(self, result):
        """Log anomaly to file"""
        try:
            log_file = 'data/anomaly_alerts.log'
            expl = result['explainability']
            with open(log_file, 'a') as f:
                f.write(f"{result['timestamp']} | {result['patient_id']} | "
                       f"{result['severity']} | Score={result['combined_score']:.4f} | "
                       f"Primary: {expl['primary_contributor']} ({expl['primary_percentage']:.1f}%) | "
                       f"Factors: {', '.join(expl['contributing_factors'])}\n")
        except Exception as e:
            print(f"Warning: Could not write to log file: {e}")
    
    def save_to_database(self, result):
        """Save anomaly to PostgreSQL database (Activity 5.3)"""
        try:
            expl = result['explainability']
            vitals = result['current_vitals']
            
            anomaly_data = {
                'patient_id': str(result['patient_id']),
                'anomaly_score': result['combined_score'],
                'severity': result['severity'],
                'heart_rate': vitals.get('Heart Rate', 0),
                'respiratory_rate': vitals.get('Respiratory Rate', 0),
                'body_temperature': vitals.get('Body Temperature', 0),
                'oxygen_saturation': vitals.get('Oxygen Saturation', 0),
                'systolic_bp': vitals.get('Systolic Blood Pressure', 0),
                'diastolic_bp': vitals.get('Diastolic Blood Pressure', 0),
                'derived_hrv': vitals.get('Derived_HRV', 0),
                'derived_map': vitals.get('Derived_MAP', 0),
                'contributing_vitals': ', '.join(expl['contributing_factors']),
                'primary_contributor': expl['primary_contributor'],
                'contributor_percentage': expl['primary_percentage']
            }
            
            insert_anomaly_log(anomaly_data)
        except Exception as e:
            print(f"Warning: Could not save to database: {e}")

    
    def consume_and_detect(self):
        """Main consumption and detection loop"""
        print("\n" + "=" * 80)
        print(" ENHANCED KAFKA CONSUMER - REAL-TIME ANOMALY DETECTION")
        print(" Activities 4.2, 4.3, 4.4: Patient monitoring with explainability & email alerts")
        print("=" * 80)
        print(f"Topic: {KAFKA_TOPIC}")
        print(f"Group ID: {KAFKA_GROUP_ID}")
        print(f"Window Size: {WINDOW_SIZE} timesteps")
        print(f"Email Alerts: {'Enabled' if self.email_system.sender_email else 'Disabled (configure .env)'}")
        print("Press Ctrl+C to stop")
        print("=" * 80 + "\n")
        
        try:
            for message in self.consumer:
                vital_data = message.value
                patient_id = vital_data['patient_id']
                
                # Create vitals dictionary with proper keys
                current_vitals = {
                    'Heart Rate': vital_data['Heart Rate'],
                    'Respiratory Rate': vital_data['Respiratory Rate'],
                    'Body Temperature': vital_data['Body Temperature'],
                    'Oxygen Saturation': vital_data['Oxygen Saturation'],
                    'Systolic Blood Pressure': vital_data['Systolic Blood Pressure'],
                    'Diastolic Blood Pressure': vital_data['Diastolic Blood Pressure'],
                    'Derived_HRV': vital_data['Derived_HRV'],
                    'Derived_MAP': vital_data['Derived_MAP']
                }
                
                # Update patient baseline (Activity 4.2)
                self.update_patient_baseline(patient_id, current_vitals)
                
                # Extract features
                features = self.extract_features(current_vitals)
                
                # Add to patient's sliding window
                self.patient_windows[patient_id].append(features)
                
                self.message_count += 1
                
                # Perform inference when window is full
                if len(self.patient_windows[patient_id]) == WINDOW_SIZE:
                    result = self.perform_inference(
                        patient_id,
                        list(self.patient_windows[patient_id]),
                        current_vitals
                    )
                    
                    if result:
                        # Display result with explainability (Activity 4.3)
                        if result['is_anomaly']:
                            self.anomaly_count += 1
                            status = f"🔴 ANOMALY"
                            
                            # Print detailed info matching reference image
                            expl = result['explainability']
                            print(f"\n{status} : {{'patient_id': '{patient_id}', "
                                  f"'Severity': '{result['severity']}', "
                                  f"'Score': {result['combined_score']:.3f}}}")
                            print(f"  Explainability:")
                            for factor in expl['contributing_factors']:
                                print(f"    • {factor}")
                            print(f"  Primary Contributor: {expl['primary_contributor']} "
                                  f"({expl['primary_percentage']:.1f}%)\n")
                            
                            # Log to file
                            self.log_anomaly(result)
                            
                            # Save to database (Activity 5.3)
                            self.save_to_database(result)
                            
                            # Trigger GUI alert for HIGH severity
                            if result['severity'] == 'HIGH':
                                if self.root:
                                    threading.Thread(
                                        target=self.show_anomaly_alert,
                                        args=(result,),
                                        daemon=True
                                    ).start()
                                
                                # Send email alert (Activity 4.4)
                                self.email_system.send_alert(result)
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
        print(" MILESTONE 4: ENHANCED REAL-TIME ANOMALY DETECTION")
        print(" Activities 4.2, 4.3, 4.4 Complete")
        print("=" * 80)
        
        # Load ML models
        if not self.load_models():
            sys.exit(1)
        
        # Test email system
        print("\n" + "=" * 80)
        print(" EMAIL ALERT SYSTEM STATUS")
        print("=" * 80)
        self.email_system.test_connection()
        print("=" * 80)
        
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
    consumer = EnhancedAnomalyDetectionConsumer()
    consumer.run()

if __name__ == "__main__":
    main()
