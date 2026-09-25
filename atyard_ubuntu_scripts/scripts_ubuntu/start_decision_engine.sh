#!/bin/bash
set -e

echo "=================================================="
echo "ATYard - Starting Decision Engine API"
echo "=================================================="
echo ""

# Check if running from project root
if [ ! -f "services/decision_engine/decision_api.py" ]; then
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

# Check dependencies
echo "Checking dependencies..."

if ! curl -s http://localhost:8001/health > /dev/null 2>&1; then
    echo "✗ Digital Twin (port 8001) not running!"
    echo ""
    echo "Please start it first:"
    echo "  bash scripts/start_digital_twin.sh"
    echo ""
    exit 1
fi
echo "✓ Digital Twin running"

if ! curl -s http://localhost:8002/health > /dev/null 2>&1; then
    echo "✗ ML Service (port 8002) not running!"
    echo ""
    echo "Please start it first:"
    echo "  bash scripts/start_ml_api.sh"
    echo ""
    exit 1
fi
echo "✓ ML Service running"

if ! curl -s http://localhost:8003/health > /dev/null 2>&1; then
    echo "✗ Rules Engine (port 8003) not running!"
    echo ""
    echo "Please start it first:"
    echo "  bash scripts/start_rules_engine.sh"
    echo ""
    exit 1
fi
echo "✓ Rules Engine running"

echo ""
echo "=================================================="
echo "Starting Decision Engine on port 8004..."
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

# Start API
python services/decision_engine/decision_api.py
