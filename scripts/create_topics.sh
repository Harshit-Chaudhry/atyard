#!/bin/bash

# ============================================================
# ATYard Kafka Topics Creation Script
# Purpose: Create all required Kafka topics with proper configuration
# ============================================================

set -e  # Exit on error

echo "=================================================="
echo "ATYard - Creating Kafka Topics"
echo "=================================================="
echo ""

# Kafka connection details
KAFKA_BROKER="localhost:19092"
REPLICATION_FACTOR=2
PARTITIONS_DEFAULT=3

# Wait for Kafka to be ready
echo "Waiting for Kafka to be ready..."
sleep 10

# Function to create topic
create_topic() {
    local TOPIC_NAME=$1
    local PARTITIONS=$2
    local RETENTION_MS=$3
    
    echo "Creating topic: $TOPIC_NAME (partitions: $PARTITIONS, retention: $RETENTION_MS ms)"
    
    docker exec atyard-kafka-1 kafka-topics --create \
        --bootstrap-server kafka-1:9092 \
        --topic $TOPIC_NAME \
        --partitions $PARTITIONS \
        --replication-factor $REPLICATION_FACTOR \
        --config retention.ms=$RETENTION_MS \
        --config min.insync.replicas=2 \
        --if-not-exists
    
    echo "✓ Topic $TOPIC_NAME created successfully"
    echo ""
}

# ============================================================
# CREATE ALL TOPICS
# ============================================================

# 1. Container Events (7 days retention)
create_topic "container-events" 3 604800000

# 2. Equipment Events (7 days retention)
create_topic "equipment-events" 3 604800000

# 3. Task Events (30 days retention)
create_topic "task-events" 5 2592000000

# 4. Decision Events (30 days retention)
create_topic "decision-events" 2 2592000000

# 5. ML Events (90 days retention)
create_topic "ml-events" 2 7776000000

# 6. Feedback Events (180 days retention)
create_topic "feedback-events" 2 15552000000

# 7. Exception Events (90 days retention)
create_topic "exception-events" 1 7776000000

# 8. Twin State Events (7 days retention)
create_topic "twin-state-events" 2 604800000

# 9. Rules Events (30 days retention)
create_topic "rules-events" 2 2592000000

# 10. Dead Letter Queue (180 days retention)
create_topic "dlq-events" 1 15552000000

echo "=================================================="
echo "All topics created successfully!"
echo "=================================================="
echo ""

# List all topics
echo "Verifying topics..."
docker exec atyard-kafka-1 kafka-topics --list --bootstrap-server kafka-1:9092

echo ""
echo "=================================================="
echo "Topic Details:"
echo "=================================================="

# Describe each topic
docker exec atyard-kafka-1 kafka-topics --describe --bootstrap-server kafka-1:9092

echo ""
echo "=================================================="
echo "✓ Kafka topics setup completed!"
echo "=================================================="
