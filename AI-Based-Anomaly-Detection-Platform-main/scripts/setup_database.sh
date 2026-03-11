#!/bin/bash

# Database Setup Script
# Creates the healthcare anomaly detection database and tables

echo "================================================"
echo "  Database Setup Script"
echo "================================================"

DB_NAME="healthcare_anomaly_db"
DB_USER="postgres"

echo "Setting up database: $DB_NAME"

# Create database
echo "Creating database..."
sudo -u postgres psql -c "CREATE DATABASE $DB_NAME;" 2>/dev/null || echo "Database already exists"

# Create tables
echo "Creating tables..."
sudo -u postgres psql -d $DB_NAME << EOF

-- Drop table if exists
DROP TABLE IF EXISTS anomalies;

-- Create anomalies table
CREATE TABLE IF NOT EXISTS anomalies (
    id SERIAL PRIMARY KEY,
    patient_id VARCHAR(50) NOT NULL,
    heart_rate FLOAT NOT NULL,
    spo2 FLOAT NOT NULL,
    temperature FLOAT NOT NULL,
    blood_pressure_systolic FLOAT NOT NULL,
    blood_pressure_diastolic FLOAT NOT NULL,
    anomaly_score FLOAT NOT NULL,
    severity VARCHAR(20) NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    alert_sent BOOLEAN DEFAULT FALSE
);

-- Create index for faster queries
CREATE INDEX idx_patient_id ON anomalies(patient_id);
CREATE INDEX idx_timestamp ON anomalies(timestamp);
CREATE INDEX idx_severity ON anomalies(severity);

-- Display table structure
\d anomalies

EOF

echo ""
echo "================================================"
echo "✓ Database Setup Complete!"
echo "================================================"
echo ""
echo "Database: $DB_NAME"
echo "Table: anomalies"
echo ""
echo "You can now:"
echo "  1. Update the .env file with database credentials"
echo "  2. Test connection: psql -U $DB_USER -d $DB_NAME"
echo ""
