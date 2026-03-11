#!/bin/bash
# Start Kafka Services - Milestone 4
# This script provides instructions for starting Kafka in separate terminals

echo "================================================================================================"
echo " KAFKA STARTUP GUIDE"
echo "================================================================================================"
echo ""
echo "You need to start Kafka services in 2 SEPARATE terminals:"
echo ""
echo "================================================================================================"
echo " TERMINAL 1: Start Zookeeper"
echo "================================================================================================"
echo ""
echo "cd /home/aditya/kafka"
echo "bin/zookeeper-server-start.sh config/zookeeper.properties"
echo ""
echo "⏳ Wait for: 'binding to port 0.0.0.0/0.0.0.0:2181'"
echo ""
echo "================================================================================================"
echo " TERMINAL 2: Start Kafka Server"
echo "================================================================================================"
echo ""
echo "cd /home/aditya/kafka"
echo "bin/kafka-server-start.sh config/server.properties"
echo ""
echo "⏳ Wait for: '[KafkaServer id=0] started'"
echo ""
echo "================================================================================================"
echo " TERMINAL 3: Start Enhanced Consumer (THIS PROJECT)"
echo "================================================================================================"
echo ""
echo "cd '$PWD'"
echo "source .venv/bin/activate"
echo "python streaming_consumer_enhanced.py"
echo ""
echo "================================================================================================"
echo " TERMINAL 4: Start Producer (THIS PROJECT)"
echo "================================================================================================"
echo ""
echo "cd '$PWD'"
echo "source .venv/bin/activate"
echo "python streaming_producer.py"
echo ""
echo "================================================================================================"
echo " Quick Check: Is Kafka Already Running?"
echo "================================================================================================"
echo ""

# Check if Kafka is already running
if pgrep -f "kafka.Kafka" > /dev/null; then
    echo "✅ Kafka Server is ALREADY RUNNING!"
    KAFKA_PID=$(pgrep -f "kafka.Kafka")
    echo "   PID: $KAFKA_PID"
else
    echo "❌ Kafka Server is NOT running"
fi

if pgrep -f "zookeeper" > /dev/null; then
    echo "✅ Zookeeper is ALREADY RUNNING!"
    ZK_PID=$(pgrep -f "zookeeper")
    echo "   PID: $ZK_PID"
else
    echo "❌ Zookeeper is NOT running"
fi

echo ""
echo "================================================================================================"

# If both are running, we can proceed directly
if pgrep -f "kafka.Kafka" > /dev/null && pgrep -f "zookeeper" > /dev/null; then
    echo ""
    echo "🎉 Both services are already running! You can skip to Terminal 3 & 4"
    echo ""
    echo "Ready to start streaming:"
    echo ""
    echo "  Terminal 3: python streaming_consumer_enhanced.py"
    echo "  Terminal 4: python streaming_producer.py"
    echo ""
else
    echo ""
    echo "⚠️  Services not running. Start them in separate terminals as shown above."
    echo ""
fi

echo "================================================================================================"
