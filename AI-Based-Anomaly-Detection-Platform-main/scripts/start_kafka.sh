#!/bin/bash

# Script to start Kafka and Zookeeper services

KAFKA_HOME="$HOME/kafka"

echo "Starting Kafka Services..."
echo "================================================"

# Check if Kafka is installed
if [ ! -d "$KAFKA_HOME" ]; then
    echo "ERROR: Kafka not found at $KAFKA_HOME"
    echo "Please run ./scripts/install_kafka.sh first"
    exit 1
fi

# Start Zookeeper in background
echo "Starting Zookeeper..."
$KAFKA_HOME/bin/zookeeper-server-start.sh $KAFKA_HOME/config/zookeeper.properties > logs/zookeeper.log 2>&1 &
ZOOKEEPER_PID=$!
echo "Zookeeper started with PID: $ZOOKEEPER_PID"

# Wait for Zookeeper to start
echo "Waiting for Zookeeper to initialize..."
sleep 5

# Start Kafka in background
echo "Starting Kafka Server..."
$KAFKA_HOME/bin/kafka-server-start.sh $KAFKA_HOME/config/server.properties > logs/kafka.log 2>&1 &
KAFKA_PID=$!
echo "Kafka started with PID: $KAFKA_PID"

# Wait for Kafka to start
echo "Waiting for Kafka to initialize..."
sleep 5

# Create topic
echo "Creating Kafka topic: patient_vitals"
$KAFKA_HOME/bin/kafka-topics.sh --create --topic patient_vitals --bootstrap-server localhost:9092 --partitions 1 --replication-factor 1 2>/dev/null || echo "Topic already exists"

echo ""
echo "================================================"
echo "✓ Kafka Services Started Successfully!"
echo "================================================"
echo ""
echo "Zookeeper PID: $ZOOKEEPER_PID"
echo "Kafka PID: $KAFKA_PID"
echo ""
echo "Logs located at:"
echo "  - logs/zookeeper.log"
echo "  - logs/kafka.log"
echo ""
echo "To stop services:"
echo "  ./scripts/stop_kafka.sh"
echo ""
