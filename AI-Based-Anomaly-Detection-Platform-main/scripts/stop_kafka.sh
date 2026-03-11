#!/bin/bash

# Script to stop Kafka and Zookeeper services

KAFKA_HOME="$HOME/kafka"

echo "Stopping Kafka Services..."
echo "================================================"

# Stop Kafka
echo "Stopping Kafka Server..."
$KAFKA_HOME/bin/kafka-server-stop.sh
sleep 3

# Stop Zookeeper
echo "Stopping Zookeeper..."
$KAFKA_HOME/bin/zookeeper-server-stop.sh
sleep 3

# Kill any remaining processes
pkill -f kafka
pkill -f zookeeper

echo ""
echo "✓ Kafka Services Stopped!"
echo ""
