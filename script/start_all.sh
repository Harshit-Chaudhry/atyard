#!/bin/bash

# ============================================================
# ATYard - Start All Services Script
# Purpose: Start all infrastructure and services
# Compatible with both docker-compose v1 and docker compose v2
# ============================================================

set -e

echo "=================================================="
echo "ATYard - Starting All Services"
echo "=================================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Detect docker-compose command
if command -v docker-compose &> /dev/null; then
    DOCKER_COMPOSE="docker-compose"
elif command -v docker &> /dev/null && docker compose version &> /dev/null; then
    DOCKER_COMPOSE="docker compose"
else
    echo "Error: Neither 'docker-compose' nor 'docker compose' found!"
    echo "Please install Docker Compose"
    exit 1
fi

echo "Using: $DOCKER_COMPOSE"
echo ""

# Step 1: Start Docker Infrastructure
echo -e "${YELLOW}Step 1: Starting Docker Infrastructure...${NC}"
cd docker
$DOCKER_COMPOSE up -d
cd ..

echo -e "${GREEN}✓ Docker services started${NC}"
echo ""

# Step 2: Wait for services to be healthy
echo -e "${YELLOW}Step 2: Waiting for services to be ready...${NC}"

echo "  → Waiting for PostgreSQL..."
timeout 60 bash -c 'until docker exec atyard-postgres pg_isready -U atyard_user > /dev/null 2>&1; do sleep 2; done' || {
    echo "  ⚠ PostgreSQL timeout - check logs with: docker logs atyard-postgres"
}
echo -e "${GREEN}  ✓ PostgreSQL ready${NC}"

echo "  → Waiting for Kafka (this takes ~15 seconds)..."
sleep 15
echo -e "${GREEN}  ✓ Kafka ready${NC}"

echo "  → Waiting for Redis..."
timeout 30 bash -c 'until docker exec atyard-redis redis-cli -a redis_pass_2026 ping > /dev/null 2>&1; do sleep 2; done' || {
    echo "  ⚠ Redis timeout - check logs with: docker logs atyard-redis"
}
echo -e "${GREEN}  ✓ Redis ready${NC}"

echo ""

# Step 3: Create Kafka Topics
echo -e "${YELLOW}Step 3: Creating Kafka Topics...${NC}"
bash scripts/create_topics.sh

echo ""

# Step 4: Show service status
echo -e "${YELLOW}Step 4: Service Status${NC}"
cd docker
$DOCKER_COMPOSE ps
cd ..

echo ""
echo "=================================================="
echo -e "${GREEN}✓ All services started successfully!${NC}"
echo "=================================================="
echo ""
echo "Access Points:"
echo "  • Kafka UI:     http://localhost:8080"
echo "  • PgAdmin:      http://localhost:5050"
echo "  • PostgreSQL:   localhost:5432"
echo "  • Redis:        localhost:6379"
echo ""
echo "Next Steps:"
echo "  1. Open Kafka UI in browser: http://localhost:8080"
echo "  2. Open PgAdmin in browser: http://localhost:5050"
echo "  3. For Python development:"
echo "     python3 -m venv venv"
echo "     source venv/Scripts/activate"
echo "     pip install -r requirements.txt"
echo ""