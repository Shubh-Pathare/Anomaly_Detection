#!/bin/bash

echo "=========================================="
echo " Milestone 5: Complete System Test"
echo " Backend API & Interactive Dashboard"
echo "=========================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Test counter
PASSED=0
FAILED=0

test_check() {
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✅ PASSED${NC}"
        ((PASSED++))
    else
        echo -e "${RED}❌ FAILED${NC}"
        ((FAILED++))
    fi
}

echo "Test 1: Virtual Environment"
echo "----------------------------"
if [ -d ".venv" ]; then
    echo "Virtual environment exists"
    source .venv/bin/activate
    test_check
else
    echo "Virtual environment not found"
    false
    test_check
fi

echo ""
echo "Test 2: Python Dependencies"
echo "----------------------------"
python -c "import psycopg2, flask, tensorflow, kafka" 2>/dev/null
if [ $? -eq 0 ]; then
    echo "All required packages installed"
    test_check
else
    echo "Missing required packages"
    test_check
fi

echo ""
echo "Test 3: PostgreSQL Connection"
echo "----------------------------"
psql -U anomaly_user -d healthcare_anomaly_db -c "SELECT version();" > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo "PostgreSQL connection successful"
    test_check
else
    echo "PostgreSQL connection failed"
    echo "Run: ./setup_postgres.sh"
    test_check
fi

echo ""
echo "Test 4: Database Schema"
echo "----------------------------"
python -c "from database_config import test_connection; test_connection()" 2>/dev/null
test_check

echo ""
echo "Test 5: Flask Application"
echo "----------------------------"
if [ -f "app.py" ]; then
    echo "Flask app exists"
    python -c "from app import app; print('Flask app loaded')" 2>/dev/null
    test_check
else
    echo "Flask app not found"
    false
    test_check
fi

echo ""
echo "Test 6: Dashboard Template"
echo "----------------------------"
if [ -f "templates/dashboard.html" ]; then
    echo "Dashboard template exists"
    test_check
else
    echo "Dashboard template not found"
    false
    test_check
fi

echo ""
echo "Test 7: Database Configuration"
echo "----------------------------"
if [ -f ".env" ] && grep -q "DB_HOST" .env; then
    echo "Database environment variables configured"
    test_check
else
    echo "Database configuration missing in .env"
    false
    test_check
fi

echo ""
echo "Test 8: Kafka Services"
echo "----------------------------"
if pgrep -f "kafka.Kafka" > /dev/null && pgrep -f "zookeeper" > /dev/null; then
    echo "Kafka and Zookeeper are running"
    test_check
else
    echo "Kafka services not running"
    echo "Run: ./start_kafka_guide.sh"
    test_check
fi

echo ""
echo "Test 9: ML Models"
echo "----------------------------"
MODEL_COUNT=0
[ -f "models/autoencoder_model.h5" ] && ((MODEL_COUNT++))
[ -f "models/isolation_forest_model.pkl" ] && ((MODEL_COUNT++))
[ -f "models/scaler.pkl" ] && ((MODEL_COUNT++))

if [ $MODEL_COUNT -eq 3 ]; then
    echo "All ML models present (3/3)"
    test_check
else
    echo "Missing ML models ($MODEL_COUNT/3)"
    false
    test_check
fi

echo ""
echo "Test 10: Dataset"
echo "----------------------------"
if [ -f "datasets/human_vital_signs_dataset_2024.csv" ]; then
    LINES=$(wc -l < datasets/human_vital_signs_dataset_2024.csv)
    echo "Dataset exists with $LINES lines"
    test_check
else
    echo "Dataset not found"
    false
    test_check
fi

echo ""
echo "=========================================="
echo " Test Summary"
echo "=========================================="
echo -e "${GREEN}Passed: $PASSED${NC}"
echo -e "${RED}Failed: $FAILED${NC}"
echo ""

if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}✅ All tests passed! System ready.${NC}"
    echo ""
    echo "To start the complete system:"
    echo "  1. Terminal 1: python app.py              (Flask API)"
    echo "  2. Terminal 2: python streaming_consumer_enhanced.py"
    echo "  3. Terminal 3: python streaming_producer.py"
    echo "  4. Browser: http://localhost:5000"
    echo ""
else
    echo -e "${RED}⚠️  Some tests failed. Please fix issues before proceeding.${NC}"
    echo ""
fi

# Additional system information
echo "=========================================="
echo " System Status"
echo "=========================================="
echo ""

# Kafka topics
echo "Kafka Topics:"
if command -v kafka-topics.sh &> /dev/null; then
    /home/aditya/kafka/bin/kafka-topics.sh --list --bootstrap-server localhost:9092 2>/dev/null | grep patient_vitals
    if [ $? -eq 0 ]; then
        echo "  ✅ patient_vitals topic exists"
    else
        echo "  ⚠️  patient_vitals topic not found"
    fi
fi

echo ""
echo "PostgreSQL Database:"
if psql -U anomaly_user -d healthcare_anomaly_db -c "\dt" 2>/dev/null | grep -q "anomaly_logs"; then
    echo "  ✅ anomaly_logs table exists"
    COUNT=$(psql -U anomaly_user -d healthcare_anomaly_db -t -c "SELECT COUNT(*) FROM anomaly_logs;" 2>/dev/null | xargs)
    echo "  📊 Records in database: $COUNT"
else
    echo "  ⚠️  anomaly_logs table not found"
fi

echo ""
