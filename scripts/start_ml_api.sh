#!/bin/bash

# ============================================================
# ATYard - Start ML Prediction API (Port 8002)
# ============================================================

set -e

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo "=================================================="
echo "ATYard - Starting ML Prediction API"
echo "=================================================="
echo ""

# Must run from project root
if [ ! -f "services/ml_service/ml_api.py" ]; then
    echo -e "${RED}Error: Run from project root${NC}"
    exit 1
fi

# Check if models exist
if [ ! -f "models/dwell_time_model.pkl" ]; then
    echo -e "${YELLOW}⚠ Models not found!${NC}"
    echo ""
    echo "Please train models first:"
    echo "  bash scripts/train_models.sh"
    echo ""
    exit 1
fi

# Activate virtual environment
source venv/bin/activate

# Set PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)"

echo -e "${GREEN}✓ Models found${NC}"
echo ""
echo "=================================================="
echo -e "${GREEN}Starting ML API on port 8002...${NC}"
echo "=================================================="
echo ""
echo "  • API:  http://localhost:8002"
echo "  • Docs: http://localhost:8002/docs"
echo ""
echo "Endpoints:"
echo "  POST /api/v1/predict/dwell-time"
echo "  POST /api/v1/predict/move-time"
echo ""
echo "Press Ctrl+C to stop"
echo ""

python services/ml_service/ml_api.py
