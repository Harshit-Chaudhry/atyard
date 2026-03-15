#!/bin/bash

# ============================================================
# ATYard - Start Rules Engine API (Port 8003)
# ============================================================

set -e

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo "=================================================="
echo "ATYard - Starting Rules Engine API"
echo "=================================================="
echo ""

# Must run from project root
if [ ! -f "services/rules_engine/rules_api.py" ]; then
    echo -e "${RED}Error: Run from project root${NC}"
    exit 1
fi

# Activate virtual environment
source venv/bin/activate

# Set PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)"

echo -e "${GREEN}✓ Environment ready${NC}"
echo ""
echo "=================================================="
echo -e "${GREEN}Starting Rules Engine on port 8003...${NC}"
echo "=================================================="
echo ""
echo "  • API:  http://localhost:8003"
echo "  • Docs: http://localhost:8003/docs"
echo ""
echo "Endpoints:"
echo "  POST /api/v1/validate/storage    - Validate storage location"
echo "  POST /api/v1/validate/equipment  - Validate equipment assignment"
echo "  POST /api/v1/filter/valid-blocks - Filter valid blocks"
echo ""
echo "Rules Enforced:"
echo "  ✓ Hazmat segregation"
echo "  ✓ Reefer power requirements"
echo "  ✓ Weight limits"
echo "  ✓ Block capacity"
echo "  ✓ Equipment capability"
echo ""
echo "Press Ctrl+C to stop"
echo ""

python services/rules_engine/rules_api.py
