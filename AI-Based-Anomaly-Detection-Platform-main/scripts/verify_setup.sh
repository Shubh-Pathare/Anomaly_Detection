#!/bin/bash

# Verification script to check all prerequisites

echo "================================================"
echo "  Healthcare Anomaly Detection System"
echo "  Prerequisites Verification"
echo "================================================"
echo ""

# Color codes
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check function
check_requirement() {
    if [ $1 -eq 0 ]; then
        echo -e "${GREEN}✓${NC} $2"
        return 0
    else
        echo -e "${RED}✗${NC} $2"
        return 1
    fi
}

FAILED=0

# 1. Check Python
echo "Checking Python..."
python3 --version > /dev/null 2>&1
check_requirement $? "Python 3 installed"
[ $? -ne 0 ] && FAILED=1

# 2. Check Virtual Environment
echo ""
echo "Checking Virtual Environment..."
if [ -d "venv" ]; then
    echo -e "${GREEN}✓${NC} Virtual environment exists at venv/"
else
    echo -e "${RED}✗${NC} Virtual environment not found"
    FAILED=1
fi

# 3. Check Python Packages
echo ""
echo "Checking Python Packages..."
source venv/bin/activate 2>/dev/null || true

pip list 2>/dev/null | grep -q "flask"
check_requirement $? "Flask installed"
[ $? -ne 0 ] && FAILED=1

pip list 2>/dev/null | grep -q "tensorflow"
check_requirement $? "TensorFlow installed"
[ $? -ne 0 ] && FAILED=1

pip list 2>/dev/null | grep -q "kafka-python"
check_requirement $? "Kafka-Python installed"
[ $? -ne 0 ] && FAILED=1

pip list 2>/dev/null | grep -q "psycopg2"
check_requirement $? "Psycopg2 installed"
[ $? -ne 0 ] && FAILED=1

# 4. Check Java (for Kafka)
echo ""
echo "Checking Java..."
java -version > /dev/null 2>&1
check_requirement $? "Java installed"
[ $? -ne 0 ] && echo -e "${YELLOW}  Note: Java is required for Apache Kafka${NC}"

# 5. Check Kafka
echo ""
echo "Checking Apache Kafka..."
KAFKA_HOME="$HOME/kafka"
if [ -d "$KAFKA_HOME" ]; then
    echo -e "${GREEN}✓${NC} Kafka installed at $KAFKA_HOME"
    
    # Check if Kafka is running
    if pgrep -f "kafka.Kafka" > /dev/null; then
        echo -e "${GREEN}✓${NC} Kafka server is running"
    else
        echo -e "${YELLOW}⚠${NC} Kafka is installed but not running"
        echo -e "  Run: ./scripts/start_kafka.sh"
    fi
else
    echo -e "${RED}✗${NC} Kafka not installed"
    echo -e "  Run: ./scripts/install_kafka.sh"
    FAILED=1
fi

# 6. Check PostgreSQL
echo ""
echo "Checking PostgreSQL..."
psql --version > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓${NC} PostgreSQL installed: $(psql --version)"
    
    # Check if PostgreSQL is running
    if systemctl is-active --quiet postgresql; then
        echo -e "${GREEN}✓${NC} PostgreSQL service is running"
        
        # Check if database exists
        sudo -u postgres psql -lqt 2>/dev/null | cut -d \| -f 1 | grep -qw healthcare_anomaly_db
        if [ $? -eq 0 ]; then
            echo -e "${GREEN}✓${NC} Database 'healthcare_anomaly_db' exists"
        else
            echo -e "${YELLOW}⚠${NC} Database 'healthcare_anomaly_db' not found"
            echo -e "  Run: ./scripts/setup_database.sh"
        fi
    else
        echo -e "${YELLOW}⚠${NC} PostgreSQL installed but not running"
        echo -e "  Run: sudo systemctl start postgresql"
    fi
else
    echo -e "${RED}✗${NC} PostgreSQL not installed"
    echo -e "  Run: ./scripts/install_postgresql.sh"
    FAILED=1
fi

# 7. Check Configuration
echo ""
echo "Checking Configuration..."
if [ -f ".env" ]; then
    echo -e "${GREEN}✓${NC} .env file exists"
else
    echo -e "${YELLOW}⚠${NC} .env file not found"
    echo -e "  Run: cp .env.example .env"
    echo -e "  Then edit .env with your configuration"
fi

# 8. Check Project Structure
echo ""
echo "Checking Project Structure..."
DIRS=("models" "kafka_streaming" "backend" "dashboard" "config" "scripts" "data" "logs")
for dir in "${DIRS[@]}"; do
    if [ -d "$dir" ]; then
        echo -e "${GREEN}✓${NC} Directory: $dir/"
    else
        echo -e "${RED}✗${NC} Directory missing: $dir/"
        FAILED=1
    fi
done

# Summary
echo ""
echo "================================================"
if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}✓ All Prerequisites Verified!${NC}"
    echo "================================================"
    echo ""
    echo "You can now:"
    echo "  1. Copy and configure .env file (if not done)"
    echo "  2. Start Kafka: ./scripts/start_kafka.sh"
    echo "  3. Proceed with model training and system setup"
else
    echo -e "${RED}✗ Some Prerequisites Are Missing${NC}"
    echo "================================================"
    echo ""
    echo "Please complete the missing prerequisites:"
    echo "  - Install missing components"
    echo "  - Run setup scripts in scripts/ directory"
    echo "  - Check README.md for detailed instructions"
fi
echo ""
