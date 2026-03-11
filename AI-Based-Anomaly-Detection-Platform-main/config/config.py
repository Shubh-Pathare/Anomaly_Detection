"""
Configuration module for Healthcare Anomaly Detection System
Loads environment variables and provides app-wide configuration
"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Application Configuration"""
    
    # Database Configuration
    DB_HOST = os.getenv('DB_HOST', 'localhost')
    DB_PORT = os.getenv('DB_PORT', '5432')
    DB_NAME = os.getenv('DB_NAME', 'healthcare_anomaly_db')
    DB_USER = os.getenv('DB_USER', 'postgres')
    DB_PASSWORD = os.getenv('DB_PASSWORD', 'postgres')
    
    # Kafka Configuration
    KAFKA_BOOTSTRAP_SERVERS = os.getenv('KAFKA_BOOTSTRAP_SERVERS', 'localhost:9092')
    KAFKA_TOPIC = os.getenv('KAFKA_TOPIC', 'patient_vitals')
    
    # Email Configuration
    EMAIL_SENDER = os.getenv('EMAIL_SENDER', '')
    EMAIL_PASSWORD = os.getenv('EMAIL_PASSWORD', '')
    EMAIL_RECIPIENT = os.getenv('EMAIL_RECIPIENT', '')
    
    # Flask Configuration
    FLASK_HOST = os.getenv('FLASK_HOST', '0.0.0.0')
    FLASK_PORT = int(os.getenv('FLASK_PORT', 5000))
    FLASK_DEBUG = os.getenv('FLASK_DEBUG', 'True') == 'True'
    
    # Model Paths
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    AUTOENCODER_MODEL_PATH = os.path.join(BASE_DIR, 'models', 'autoencoder_model.h5')
    ISOLATION_FOREST_PATH = os.path.join(BASE_DIR, 'models', 'isolation_forest_model.pkl')
    SCALER_PATH = os.path.join(BASE_DIR, 'models', 'scaler.pkl')
    
    # Thresholds
    LOW_THRESHOLD = float(os.getenv('LOW_THRESHOLD', 0.3))
    MEDIUM_THRESHOLD = float(os.getenv('MEDIUM_THRESHOLD', 0.6))
    HIGH_THRESHOLD = float(os.getenv('HIGH_THRESHOLD', 0.8))
    
    # Database Connection String
    @staticmethod
    def get_db_connection_string():
        """Returns connection string for psycopg3"""
        return f"host={Config.DB_HOST} port={Config.DB_PORT} dbname={Config.DB_NAME} user={Config.DB_USER} password={Config.DB_PASSWORD}"
