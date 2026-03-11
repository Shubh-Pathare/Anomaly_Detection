"""
PostgreSQL Database Configuration
Handles database connection and table schema for anomaly logs
"""

import psycopg2
from psycopg2.extras import RealDictCursor
from contextlib import contextmanager
import os
from dotenv import load_dotenv

load_dotenv()

# Database configuration
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': os.getenv('DB_PORT', '5432'),
    'database': os.getenv('DB_NAME', 'healthcare_anomaly_db'),
    'user': os.getenv('DB_USER', 'postgres'),
    'password': os.getenv('DB_PASSWORD', 'postgres')
}

@contextmanager
def get_db_connection():
    """Context manager for database connections"""
    conn = None
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        yield conn
        conn.commit()
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"❌ Database error: {e}")
        raise
    finally:
        if conn:
            conn.close()

def init_database():
    """Initialize database and create tables if they don't exist"""
    
    create_table_query = """
    CREATE TABLE IF NOT EXISTS anomaly_logs (
        id SERIAL PRIMARY KEY,
        timestamp TIMESTAMP WITHOUT TIME ZONE DEFAULT CURRENT_TIMESTAMP,
        patient_id VARCHAR(50) NOT NULL,
        anomaly_score DOUBLE PRECISION NOT NULL,
        severity VARCHAR(20) NOT NULL,
        heart_rate DOUBLE PRECISION,
        respiratory_rate DOUBLE PRECISION,
        body_temperature DOUBLE PRECISION,
        oxygen_saturation DOUBLE PRECISION,
        systolic_bp DOUBLE PRECISION,
        diastolic_bp DOUBLE PRECISION,
        derived_hrv DOUBLE PRECISION,
        derived_map DOUBLE PRECISION,
        contributing_vitals TEXT,
        primary_contributor VARCHAR(100),
        contributor_percentage DOUBLE PRECISION
    );
    
    CREATE INDEX IF NOT EXISTS idx_patient_id ON anomaly_logs(patient_id);
    CREATE INDEX IF NOT EXISTS idx_timestamp ON anomaly_logs(timestamp DESC);
    CREATE INDEX IF NOT EXISTS idx_severity ON anomaly_logs(severity);
    """
    
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(create_table_query)
        print("✅ Database tables initialized successfully")
        return True
    except Exception as e:
        print(f"❌ Failed to initialize database: {e}")
        return False

def insert_anomaly_log(anomaly_data):
    """Insert anomaly log into database"""
    
    insert_query = """
    INSERT INTO anomaly_logs (
        patient_id, anomaly_score, severity, heart_rate, respiratory_rate,
        body_temperature, oxygen_saturation, systolic_bp, diastolic_bp,
        derived_hrv, derived_map, contributing_vitals, primary_contributor,
        contributor_percentage
    ) VALUES (
        %(patient_id)s, %(anomaly_score)s, %(severity)s, %(heart_rate)s, %(respiratory_rate)s,
        %(body_temperature)s, %(oxygen_saturation)s, %(systolic_bp)s, %(diastolic_bp)s,
        %(derived_hrv)s, %(derived_map)s, %(contributing_vitals)s, %(primary_contributor)s,
        %(contributor_percentage)s
    )
    """
    
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(insert_query, anomaly_data)
        return True
    except Exception as e:
        print(f"❌ Failed to insert anomaly log: {e}")
        return False

def test_connection():
    """Test database connection"""
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT version();")
                version = cursor.fetchone()
                print(f"✅ Connected to PostgreSQL: {version[0]}")
                return True
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False

if __name__ == "__main__":
    print("🔧 Testing database connection...")
    if test_connection():
        print("🔧 Initializing database schema...")
        init_database()
