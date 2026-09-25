#!/bin/bash

# ============================================================
# ATYard - Stop All Services Script
# Purpose: Stop all infrastructure and services
# Compatible with both docker-compose v1 and docker compose v2
# ============================================================

echo "=================================================="
echo "ATYard - Stopping All Services"
echo "=================================================="
echo ""

# Colors for output
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Detect docker-compose command
if command -v docker-compose &> /dev/null; then
    DOCKER_COMPOSE="docker-compose"
elif command -v docker &> /dev/null && docker compose version &> /dev/null; then
    DOCKER_COMPOSE="docker compose"
else
    echo "Error: Neither 'docker-compose' nor 'docker compose' found!"
    exit 1
fi

echo "Using: $DOCKER_COMPOSE"
echo ""

echo -e "${YELLOW}Stopping Docker services...${NC}"
cd docker
$DOCKER_COMPOSE down
cd ..

echo ""
echo "=================================================="
echo -e "${RED}All services stopped${NC}"
echo "=================================================="
echo ""
echo "To remove volumes (CAUTION - deletes all data):"
echo "  cd docker && $DOCKER_COMPOSE down -v"
echo ""
echo "To restart services:"
echo "  bash scripts/start_all.sh"
echo ""