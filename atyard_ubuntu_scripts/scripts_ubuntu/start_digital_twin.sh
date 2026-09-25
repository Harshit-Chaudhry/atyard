#!/bin/bash
set -e

echo "=================================================="
echo "ATYard - Starting Digital Twin API"
echo "=================================================="
echo ""

# Check if running from project root
if [ ! -f "services/digital_twin/twin_api.py" ]; then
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

# Check if PostgreSQL is running
if ! docker ps | grep -q "atyard-postgres"; then
    echo "✗ PostgreSQL not running!"
    echo ""
    echo "Please start infrastructure first:"
    echo "  bash scripts/start_all.sh"
    echo ""
    exit 1
fi

echo "✓ Infrastructure running"
echo ""
echo "=================================================="
echo "Starting Digital Twin on port 8001..."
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

# Start API
python services/digital_twin/twin_api.py
