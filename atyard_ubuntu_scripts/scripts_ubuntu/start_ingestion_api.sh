#!/bin/bash
set -e

echo "=================================================="
echo "ATYard - Starting Event Ingestion API"
echo "=================================================="
echo ""

# Check if running from project root
if [ ! -f "services/event_ingestion/api/ingestion_api.py" ]; then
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

# Check if Kafka is running
if ! docker ps | grep -q "atyard-kafka-1"; then
    echo "✗ Kafka not running!"
    echo ""
    echo "Please start infrastructure first:"
    echo "  bash scripts/start_all.sh"
    echo ""
    exit 1
fi

echo "✓ Infrastructure running"
echo ""
echo "=================================================="
echo "Starting Event Ingestion API on port 8000..."
echo "=================================================="
echo ""
echo "  • API:  http://localhost:8000"
echo "  • Docs: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop"
echo ""

# Start API
python services/event_ingestion/api/ingestion_api.py
