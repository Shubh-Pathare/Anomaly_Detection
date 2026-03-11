#!/bin/bash

echo "=========================================="
echo " PostgreSQL Database Setup for Milestone 5"
echo "=========================================="
echo ""

# Check if PostgreSQL is installed
if ! command -v psql &> /dev/null; then
    echo "❌ PostgreSQL is not installed!"
    echo ""
    echo "Please install PostgreSQL:"
    echo "  Ubuntu/Debian: sudo apt-get install postgresql postgresql-contrib"
    echo "  Fedora: sudo dnf install postgresql postgresql-server"
    echo "  Arch: sudo pacman -S postgresql"
    echo ""
    exit 1
fi

echo "✅ PostgreSQL is installed"
echo ""

# Check PostgreSQL service status
if systemctl is-active --quiet postgresql; then
    echo "✅ PostgreSQL service is running"
else
    echo "⚠️  PostgreSQL service is not running"
    echo "Starting PostgreSQL service..."
    sudo systemctl start postgresql
    if systemctl is-active --quiet postgresql; then
        echo "✅ PostgreSQL service started successfully"
    else
        echo "❌ Failed to start PostgreSQL service"
        exit 1
    fi
fi

echo ""
echo "=========================================="
echo " Creating Database and User"
echo "=========================================="
echo ""

# Database configuration
DB_NAME="healthcare_anomaly_db"
DB_USER="anomaly_user"
DB_PASSWORD="anomaly_password_2024"

echo "Database: $DB_NAME"
echo "User: $DB_USER"
echo ""

# Create user and database as postgres user
sudo -u postgres psql << EOF
-- Create user if not exists
DO \$\$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_user WHERE usename = '$DB_USER') THEN
        CREATE USER $DB_USER WITH PASSWORD '$DB_PASSWORD';
        RAISE NOTICE 'User $DB_USER created';
    ELSE
        RAISE NOTICE 'User $DB_USER already exists';
    END IF;
END
\$\$;

-- Create database if not exists
SELECT 'CREATE DATABASE $DB_NAME OWNER $DB_USER'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = '$DB_NAME')\gexec

-- Grant privileges
GRANT ALL PRIVILEGES ON DATABASE $DB_NAME TO $DB_USER;

\c $DB_NAME

-- Grant schema privileges
GRANT ALL ON SCHEMA public TO $DB_USER;

\q
EOF

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Database and user created successfully!"
else
    echo ""
    echo "❌ Failed to create database or user"
    exit 1
fi

echo ""
echo "=========================================="
echo " Updating .env Configuration"
echo "=========================================="
echo ""

# Update or create .env file with database credentials
if [ -f .env ]; then
    # Check if DB variables already exist
    if grep -q "DB_HOST" .env; then
        echo "⚠️  Database configuration already exists in .env"
        echo "Please update manually if needed:"
        echo "  DB_HOST=localhost"
        echo "  DB_PORT=5432"
        echo "  DB_NAME=$DB_NAME"
        echo "  DB_USER=$DB_USER"
        echo "  DB_PASSWORD=$DB_PASSWORD"
    else
        echo "Adding database configuration to .env..."
        cat >> .env << EOF

# PostgreSQL Database Configuration (Milestone 5)
DB_HOST=localhost
DB_PORT=5432
DB_NAME=$DB_NAME
DB_USER=$DB_USER
DB_PASSWORD=$DB_PASSWORD
EOF
        echo "✅ Database configuration added to .env"
    fi
else
    echo "Creating .env file with database configuration..."
    cat > .env << EOF
# PostgreSQL Database Configuration (Milestone 5)
DB_HOST=localhost
DB_PORT=5432
DB_NAME=$DB_NAME
DB_USER=$DB_USER
DB_PASSWORD=$DB_PASSWORD

# Email Configuration (Milestone 4)
SENDER_EMAIL=your-email@gmail.com
SENDER_APP_PASSWORD=your-16-char-app-password
RECIPIENT_EMAILS=doctor@hospital.com,admin@hospital.com
EOF
    echo "✅ .env file created with database configuration"
fi

echo ""
echo "=========================================="
echo " Installing Python Dependencies"
echo "=========================================="
echo ""

# Activate virtual environment
if [ -d ".venv" ]; then
    source .venv/bin/activate
    echo "✅ Virtual environment activated"
else
    echo "⚠️  Virtual environment not found at .venv"
    echo "Creating virtual environment..."
    python3 -m venv .venv
    source .venv/bin/activate
    echo "✅ Virtual environment created and activated"
fi

echo ""
echo "Installing psycopg2-binary and Flask..."
pip install psycopg2-binary flask flask-cors --quiet

if [ $? -eq 0 ]; then
    echo "✅ Python dependencies installed"
else
    echo "❌ Failed to install Python dependencies"
    exit 1
fi

echo ""
echo "=========================================="
echo " Initializing Database Schema"
echo "=========================================="
echo ""

python database_config.py

if [ $? -eq 0 ]; then
    echo "✅ Database schema initialized"
else
    echo "❌ Failed to initialize database schema"
    exit 1
fi

echo ""
echo "=========================================="
echo " ✅ PostgreSQL Setup Complete!"
echo "=========================================="
echo ""
echo "Database Details:"
echo "  Host: localhost"
echo "  Port: 5432"
echo "  Database: $DB_NAME"
echo "  User: $DB_USER"
echo "  Password: $DB_PASSWORD"
echo ""
echo "Next Steps:"
echo "  1. Run Flask API: python app.py"
echo "  2. View Dashboard: http://localhost:5000"
echo "  3. API Endpoint: http://localhost:5000/api/anomalies"
echo ""
echo "To access database directly:"
echo "  psql -U $DB_USER -d $DB_NAME"
echo ""
