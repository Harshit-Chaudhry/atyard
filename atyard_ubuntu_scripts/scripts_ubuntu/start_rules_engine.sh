#!/bin/bash
set -e

echo "=================================================="
echo "ATYard - Starting Rules Engine API"
echo "=================================================="
echo ""

# Check if running from project root
if [ ! -f "services/rules_engine/rules_api.py" ]; then
    echo "Error: Run this script from the project root directory"
    exit 1
fi

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Creating..."
    python3 -m venv venv
    echo ""
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Check if requirements installed
if ! python -c "import fastapi" 2>/dev/null; then
    echo "Installing dependencies..."
    pip install -q --upgrade pip
    pip install -q -r requirements.txt
    echo "✓ Dependencies installed"
    echo ""
fi

# Set PYTHONPATH
export PYTHONPATH="$PWD"

echo "✓ Environment ready"
echo ""
echo "=================================================="
echo "Starting Rules Engine on port 8003..."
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

# Start API
python services/rules_engine/rules_api.py
