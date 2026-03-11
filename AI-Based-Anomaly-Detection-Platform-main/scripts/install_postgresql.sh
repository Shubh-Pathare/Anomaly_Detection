#!/bin/bash

# PostgreSQL Installation Script for Linux (Ubuntu/Debian)

echo "================================================"
echo "  PostgreSQL Installation Script"
echo "================================================"

# Step 1: Update package list
echo "Updating package list..."
sudo apt-get update

# Step 2: Install PostgreSQL
echo "Installing PostgreSQL..."
sudo apt-get install -y postgresql postgresql-contrib

# Step 3: Start PostgreSQL service
echo "Starting PostgreSQL service..."
sudo systemctl start postgresql
sudo systemctl enable postgresql

# Step 4: Check PostgreSQL status
echo "Checking PostgreSQL status..."
sudo systemctl status postgresql --no-pager

echo ""
echo "================================================"
echo "✓ PostgreSQL Installation Complete!"
echo "================================================"
echo ""
echo "PostgreSQL version: $(psql --version)"
echo ""
echo "Next Steps:"
echo "  1. Set password for postgres user:"
echo "     sudo -u postgres psql -c \"ALTER USER postgres PASSWORD 'your_password';\""
echo ""
echo "  2. Create the database:"
echo "     sudo -u postgres psql -c \"CREATE DATABASE healthcare_anomaly_db;\""
echo ""
echo "  3. Or run the database setup script:"
echo "     ./scripts/setup_database.sh"
echo ""
