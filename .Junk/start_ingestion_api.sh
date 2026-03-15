#!/bin/bash

# ============================================================
# ATYard - Start Event Ingestion API
# ============================================================

set -e

echo "=================================================="
echo "ATYard - Starting Event Ingestion API"
echo "=================================================="
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

# Check if in correct directory
if [ ! -f "services/event_ingestion/api/ingestion_api.py" ]; then
    echo -e "${RED}Error: Must run from project root directory${NC}"
    echo "Current directory: $(pwd)"
    echo "Expected: ~/Desktop/work/atyard"
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}Virtual environment not found. Creating...${NC}"
    python3 -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
    echo ""
fi

# Activate virtual environment
echo -e "${YELLOW}Activating virtual environment...${NC}"
source venv/bin/activate
echo -e "${GREEN}✓ Virtual environment activated${NC}"
echo ""

# Check if dependencies installed
if ! python -c "import fastapi" 2>/dev/null; then
    echo -e "${YELLOW}Dependencies not found. Installing...${NC}"
    pip install -r requirements.txt
    echo -e "${GREEN}✓ Dependencies installed${NC}"
    echo ""
fi

# Set PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
echo -e "${GREEN}✓ PYTHONPATH set${NC}"
echo ""

# Check if infrastructure is running
echo -e "${YELLOW}Checking infrastructure...${NC}"

if ! docker ps | grep -q atyard-kafka-1; then
    echo -e "${RED}✗ Kafka not running!${NC}"
    echo "Please start infrastructure first:"
    echo "  cd docker && docker compose up -d"
    exit 1
fi

if ! docker ps | grep -q atyard-postgres; then
    echo -e "${RED}✗ PostgreSQL not running!${NC}"
    echo "Please start infrastructure first:"
    echo "  cd docker && docker compose up -d"
    exit 1
fi

echo -e "${GREEN}✓ Infrastructure running${NC}"
echo ""

# Start API
echo "=================================================="
echo -e "${GREEN}Starting Event Ingestion API...${NC}"
echo "=================================================="
echo ""
echo "API will be available at:"
echo "  • http://localhost:8000"
echo "  • http://localhost:8000/docs (Swagger UI)"
echo "  • http://localhost:8000/redoc (ReDoc)"
echo ""
echo "Press Ctrl+C to stop"
echo ""

python services/event_ingestion/api/ingestion_api.py
