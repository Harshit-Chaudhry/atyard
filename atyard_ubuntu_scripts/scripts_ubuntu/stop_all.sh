#!/bin/bash

echo "=================================================="
echo "ATYard - Stopping All Services"
echo "=================================================="
echo ""

# Check for docker-compose or docker compose
if command -v docker-compose &> /dev/null; then
    DOCKER_COMPOSE="docker-compose"
elif command -v docker &> /dev/null && docker compose version &> /dev/null; then
    DOCKER_COMPOSE="docker compose"
else
    echo "Error: Docker not found!"
    exit 1
fi

echo "Stopping Docker services..."
$DOCKER_COMPOSE down

if [ $? -eq 0 ]; then
    echo ""
    echo "✓ All services stopped successfully!"
else
    echo ""
    echo "Warning: Some services may still be running"
fi

echo ""
