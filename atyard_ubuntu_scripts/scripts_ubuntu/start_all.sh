#!/bin/bash
set -e

echo "=================================================="
echo "ATYard - Starting All Services"
echo "=================================================="
echo ""

# Check for docker-compose or docker compose
if command -v docker-compose &> /dev/null; then
    DOCKER_COMPOSE="docker-compose"
    echo "Using: docker-compose"
elif command -v docker &> /dev/null && docker compose version &> /dev/null; then
    DOCKER_COMPOSE="docker compose"
    echo "Using: docker compose"
else
    echo "Error: Neither 'docker-compose' nor 'docker compose' found!"
    echo ""
    echo "Please install Docker Desktop and enable WSL2 integration:"
    echo "  Settings -> Resources -> WSL Integration"
    echo ""
    exit 1
fi

echo "Step 1: Starting Docker Infrastructure..."
$DOCKER_COMPOSE up -d

if [ $? -ne 0 ]; then
    echo ""
    echo "Error: Failed to start Docker services!"
    echo ""
    echo "Make sure Docker Desktop is running and WSL integration is enabled:"
    echo "  Docker Desktop -> Settings -> Resources -> WSL Integration"
    echo ""
    exit 1
fi

echo ""
echo "Step 2: Waiting for services to initialize..."
sleep 15

echo ""
echo "Step 3: Verifying services..."
docker ps --format "table {{.Names}}\t{{.Status}}" | grep atyard || true

echo ""
echo "=================================================="
echo "✓ Infrastructure Started Successfully!"
echo "=================================================="
echo ""
echo "Services available:"
echo "  Kafka UI:  http://localhost:8080"
echo "  PgAdmin:   http://localhost:5050"
echo ""
echo "Next steps:"
echo "  1. Train ML models (first time): bash scripts/train_models.sh"
echo "  2. Start microservices in separate terminals"
echo ""
