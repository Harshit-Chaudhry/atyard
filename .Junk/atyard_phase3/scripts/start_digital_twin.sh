#!/bin/bash

# ============================================================
# ATYard - Start Digital Twin Service (Port 8001)
# ============================================================

set -e

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo "=================================================="
echo "ATYard - Starting Digital Twin Service"
echo "=================================================="
echo ""

# Must run from project root
if [ ! -f "services/digital_twin/twin_api.py" ]; then
    echo -e "${RED}Error: Run from project root (~/Desktop/work/atyard)${NC}"
    exit 1
fi

# Activate virtual environment
source venv/bin/activate

# Set PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)"

# Check infrastructure
if ! docker ps | grep -q atyard-postgres; then
    echo -e "${RED}✗ PostgreSQL not running! Start infrastructure first.${NC}"
    exit 1
fi

if ! docker ps | grep -q atyard-kafka-1; then
    echo -e "${RED}✗ Kafka not running! Start infrastructure first.${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Infrastructure running${NC}"
echo ""
echo "=================================================="
echo -e "${GREEN}Starting Digital Twin on port 8001...${NC}"
echo "=================================================="
echo ""
echo "  • API:  http://localhost:8001"
echo "  • Docs: http://localhost:8001/docs"
echo ""
echo "On startup the twin will:"
echo "  1. Load all blocks from PostgreSQL"
echo "  2. Load all equipment from PostgreSQL"
echo "  3. Load all active containers from PostgreSQL"
echo "  4. Start listening to Kafka for live updates"
echo ""
echo "Press Ctrl+C to stop"
echo ""

python services/digital_twin/twin_api.py
