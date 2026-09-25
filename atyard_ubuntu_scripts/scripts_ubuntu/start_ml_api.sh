#!/bin/bash
set -e

echo "=================================================="
echo "ATYard - Starting ML Prediction API"
echo "=================================================="
echo ""

# Check if running from project root
if [ ! -f "services/ml_service/ml_api.py" ]; then
    echo "Error: Run this script from the project root directory"
    exit 1
fi

# Check if models exist
if [ ! -f "models/dwell_time_model.pkl" ]; then
    echo "⚠ Models not found!"
    echo ""
    echo "Please train models first:"
    echo "  bash scripts/train_models.sh"
    echo ""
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

echo "✓ Models found"
echo ""
echo "=================================================="
echo "Starting ML API on port 8002..."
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

# Start API
python services/ml_service/ml_api.py
