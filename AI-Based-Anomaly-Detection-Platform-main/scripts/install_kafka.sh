#!/bin/bash

# Apache Kafka Installation Script for Linux
# This script downloads and sets up Apache Kafka with Zookeeper

echo "================================================"
echo "  Apache Kafka Installation Script"
echo "================================================"

# Configuration
KAFKA_VERSION="3.6.1"
SCALA_VERSION="2.13"
KAFKA_DIR="$HOME/kafka"

echo "Installing Apache Kafka ${KAFKA_VERSION}..."

# Step 1: Install Java if not present
echo "Checking for Java installation..."
if ! command -v java &> /dev/null; then
    echo "Java not found. Installing OpenJDK 11..."
    sudo apt-get update
    sudo apt-get install -y openjdk-11-jdk
else
    echo "Java is already installed: $(java -version 2>&1 | head -n 1)"
fi

# Step 2: Download Kafka
echo "Downloading Kafka ${KAFKA_VERSION}..."
cd $HOME
wget https://downloads.apache.org/kafka/${KAFKA_VERSION}/kafka_${SCALA_VERSION}-${KAFKA_VERSION}.tgz

# Step 3: Extract Kafka
echo "Extracting Kafka..."
tar -xzf kafka_${SCALA_VERSION}-${KAFKA_VERSION}.tgz
mv kafka_${SCALA_VERSION}-${KAFKA_VERSION} kafka
rm kafka_${SCALA_VERSION}-${KAFKA_VERSION}.tgz

# Step 4: Create Kafka data directories
echo "Creating Kafka data directories..."
mkdir -p $KAFKA_DIR/data/zookeeper
mkdir -p $KAFKA_DIR/data/kafka

# Step 5: Configure Zookeeper
echo "Configuring Zookeeper..."
cat > $KAFKA_DIR/config/zookeeper.properties << EOF
dataDir=$KAFKA_DIR/data/zookeeper
clientPort=2181
maxClientCnxns=0
admin.enableServer=false
EOF

# Step 6: Configure Kafka Server
echo "Configuring Kafka Server..."
cat > $KAFKA_DIR/config/server.properties << EOF
broker.id=0
listeners=PLAINTEXT://localhost:9092
advertised.listeners=PLAINTEXT://localhost:9092
log.dirs=$KAFKA_DIR/data/kafka
num.partitions=1
log.retention.hours=168
log.segment.bytes=1073741824
zookeeper.connect=localhost:2181
zookeeper.connection.timeout.ms=18000
EOF

# Step 7: Add Kafka to PATH
echo "Adding Kafka to PATH..."
if ! grep -q "KAFKA_HOME" ~/.bashrc; then
    echo "export KAFKA_HOME=$KAFKA_DIR" >> ~/.bashrc
    echo "export PATH=\$PATH:\$KAFKA_HOME/bin" >> ~/.bashrc
    source ~/.bashrc
fi

echo ""
echo "================================================"
echo "✓ Kafka Installation Complete!"
echo "================================================"
echo ""
echo "Kafka Location: $KAFKA_DIR"
echo ""
echo "To start Kafka services, run:"
echo "  1. Start Zookeeper:"
echo "     $KAFKA_DIR/bin/zookeeper-server-start.sh $KAFKA_DIR/config/zookeeper.properties"
echo ""
echo "  2. Start Kafka Server (in new terminal):"
echo "     $KAFKA_DIR/bin/kafka-server-start.sh $KAFKA_DIR/config/server.properties"
echo ""
echo "Or use the provided helper scripts:"
echo "  ./scripts/start_kafka.sh"
echo ""
