#!/bin/bash

# ============================================================
# ATYard - Start Decision Engine API (Port 8004)
# ============================================================

set -e

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo "=================================================="
echo "ATYard - Starting Decision Engine API"
echo "=================================================="
echo ""

# Must run from project root
if [ ! -f "services/decision_engine/decision_api.py" ]; then
    echo -e "${RED}Error: Run from project root${NC}"
    exit 1
fi

# Activate virtual environment
source venv/bin/activate

# Set PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)"

# Check dependencies
echo -e "${YELLOW}Checking dependencies...${NC}"

# Check Digital Twin
if ! curl -s http://localhost:8001/health > /dev/null 2>&1; then
    echo -e "${RED}✗ Digital Twin (port 8001) not running!${NC}"
    echo "Please start it first: bash scripts/start_digital_twin.sh"
    exit 1
fi
echo -e "${GREEN}✓ Digital Twin running${NC}"

# Check ML Service
if ! curl -s http://localhost:8002/health > /dev/null 2>&1; then
    echo -e "${RED}✗ ML Service (port 8002) not running!${NC}"
    echo "Please start it first: bash scripts/start_ml_api.sh"
    exit 1
fi
echo -e "${GREEN}✓ ML Service running${NC}"

# Check Rules Engine
if ! curl -s http://localhost:8003/health > /dev/null 2>&1; then
    echo -e "${RED}✗ Rules Engine (port 8003) not running!${NC}"
    echo "Please start it first: bash scripts/start_rules_engine.sh"
    exit 1
fi
echo -e "${GREEN}✓ Rules Engine running${NC}"

echo ""
echo "=================================================="
echo -e "${GREEN}Starting Decision Engine on port 8004...${NC}"
echo "=================================================="
echo ""
echo "  • API:  http://localhost:8004"
echo "  • Docs: http://localhost:8004/docs"
echo ""
echo "Main Endpoint:"
echo "  POST /api/v1/decide/storage-location"
echo ""
echo "This is THE BRAIN that combines:"
echo "  1. Digital Twin    → Available blocks"
echo "  2. Rules Engine    → Safety validation"
echo "  3. ML Service      → Predictions"
echo "  4. Scoring System  → Optimal choice"
echo ""
echo "Press Ctrl+C to stop"
echo ""

python services/decision_engine/decision_api.py
