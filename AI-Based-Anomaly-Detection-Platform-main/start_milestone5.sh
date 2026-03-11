#!/bin/bash

# Milestone 5: Complete System Startup Guide
# This script provides instructions for starting all components

echo "=========================================="
echo " Milestone 5: Complete System Startup"
echo " Backend API & Interactive Dashboard"
echo "=========================================="
echo ""

# Check system readiness
echo "Checking system readiness..."
echo ""

# Check virtual environment
if [ ! -d ".venv" ]; then
    echo "❌ Virtual environment not found at .venv"
    echo "Run: python3 -m venv .venv && source .venv/bin/activate"
    exit 1
fi

# Check PostgreSQL
if ! pgrep -f "postgres" > /dev/null; then
    echo "⚠️  PostgreSQL is not running"
    echo "Run: sudo systemctl start postgresql"
else
    echo "✅ PostgreSQL is running"
fi

# Check Kafka
KAFKA_PID=$(pgrep -f "kafka.Kafka")
ZOOKEEPER_PID=$(pgrep -f "zookeeper")

if [ -z "$KAFKA_PID" ] || [ -z "$ZOOKEEPER_PID" ]; then
    echo "⚠️  Kafka services are not running"
    echo "Run: ./start_kafka_guide.sh"
else
    echo "✅ Kafka is running (PID: $KAFKA_PID)"
    echo "✅ Zookeeper is running (PID: $ZOOKEEPER_PID)"
fi

echo ""
echo "=========================================="
echo " System Component Status"
echo "=========================================="
echo ""

# Check if consumer is running
if pgrep -f "streaming_consumer_enhanced" > /dev/null; then
    echo "✅ Consumer is already running"
else
    echo "⚠️  Consumer is not running"
fi

# Check if producer is running
if pgrep -f "streaming_producer" > /dev/null; then
    echo "✅ Producer is already running"
else
    echo "⚠️  Producer is not running"
fi

# Check if Flask is running
if pgrep -f "flask run" > /dev/null || lsof -ti:5000 > /dev/null 2>&1; then
    echo "✅ Flask API is running on port 5000"
else
    echo "⚠️  Flask API is not running"
fi

echo ""
echo "=========================================="
echo " Startup Instructions"
echo "=========================================="
echo ""
echo "You need 4 terminal windows:"
echo ""
echo "📍 Terminal 1: Kafka Services"
echo "   cd /home/aditya/kafka"
echo "   bin/zookeeper-server-start.sh config/zookeeper.properties"
echo "   # In another tab:"
echo "   bin/kafka-server-start.sh config/server.properties"
echo ""
echo "📍 Terminal 2: Flask API Server (NEW!)"
echo "   cd /media/aditya/Adi/AI-Based\ Anomaly\ Detection\ Platform"
echo "   source .venv/bin/activate"
echo "   python app.py"
echo ""
echo "📍 Terminal 3: Streaming Consumer"
echo "   cd /media/aditya/Adi/AI-Based\ Anomaly\ Detection\ Platform"
echo "   source .venv/bin/activate"
echo "   python streaming_consumer_enhanced.py"
echo ""
echo "📍 Terminal 4: Streaming Producer"
echo "   cd /media/aditya/Adi/AI-Based\ Anomaly\ Detection\ Platform"
echo "   source .venv/bin/activate"
echo "   python streaming_producer.py"
echo ""
echo "=========================================="
echo " Access Points"
echo "=========================================="
echo ""
echo "🌐 Dashboard:    http://localhost:5000/"
echo "🔌 API Health:   http://localhost:5000/health"
echo "📊 Anomalies:    http://localhost:5000/api/anomalies"
echo "📈 Statistics:   http://localhost:5000/api/stats"
echo "📉 Trends:       http://localhost:5000/api/trends"
echo ""
echo "=========================================="
echo " Quick Start Commands"
echo "=========================================="
echo ""
echo "Start Flask API (Terminal 2):"
echo "  source .venv/bin/activate && python app.py"
echo ""
echo "Start Consumer (Terminal 3):"
echo "  source .venv/bin/activate && python streaming_consumer_enhanced.py"
echo ""
echo "Start Producer (Terminal 4):"
echo "  source .venv/bin/activate && python streaming_producer.py"
echo ""
echo "=========================================="
echo " Database Access"
echo "=========================================="
echo ""
echo "Connect to database:"
echo "  psql -U postgres -d healthcare_anomaly_db"
echo ""
echo "View anomaly logs:"
echo "  psql -U postgres -d healthcare_anomaly_db -c \"SELECT * FROM anomaly_logs LIMIT 10;\""
echo ""
echo "Count anomalies by severity:"
echo "  psql -U postgres -d healthcare_anomaly_db -c \"SELECT severity, COUNT(*) FROM anomaly_logs GROUP BY severity;\""
echo ""
echo "=========================================="
echo " Testing Guide"
echo "=========================================="
echo ""
echo "1. Start all 4 components as described above"
echo "2. Wait for consumer to show 'Listening on topic: patient_vitals'"
echo "3. Producer will start streaming patient vitals"
echo "4. Consumer will detect anomalies and save to database"
echo "5. Open dashboard in browser: http://localhost:5000"
echo "6. Verify charts and tables populate with data"
echo "7. Test API endpoints with curl commands"
echo ""
echo "=========================================="
echo " Troubleshooting"
echo "=========================================="
echo ""
echo "If Flask port 5000 is busy:"
echo "  lsof -ti:5000 | xargs kill -9"
echo ""
echo "If database connection fails:"
echo "  python setup_database_simple.py"
echo ""
echo "If Kafka topic is missing:"
echo "  /home/aditya/kafka/bin/kafka-topics.sh --create --topic patient_vitals --bootstrap-server localhost:9092"
echo ""
echo "View system logs:"
echo "  tail -f data/anomaly_alerts.log"
echo ""
echo "=========================================="
echo " Documentation"
echo "=========================================="
echo ""
echo "📖 Milestone 5 Guide: MILESTONE_5_README.md"
echo "📖 System Test: ./test_milestone5_system.sh"
echo ""
