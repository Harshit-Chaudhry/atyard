#!/bin/bash
set -e

echo "=================================================="
echo "ATYard - Training ML Models"
echo "=================================================="
echo ""

# Check if running from project root
if [ ! -f "services/ml_service/model_trainer.py" ]; then
    echo "Error: Run this script from the project root directory"
    echo "Current directory: $(pwd)"
    exit 1
fi

# Check if venv exists, create if not
if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Creating..."
    python3 -m venv venv
    echo ""
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Check if requirements are installed
if ! python -c "import fastapi" 2>/dev/null; then
    echo ""
    echo "Installing dependencies..."
    pip install -q --upgrade pip
    pip install -q -r requirements.txt
    echo "✓ Dependencies installed"
    echo ""
fi

# Set PYTHONPATH
export PYTHONPATH="$PWD"

# Number of samples (default 10000)
N_SAMPLES=${1:-10000}

echo "Training Configuration:"
echo "  Samples per model: $N_SAMPLES"
echo "  Models: Dwell Time, Move Time"
echo "  Algorithm: Random Forest Regressor"
echo ""
echo "This will take 1-2 minutes..."
echo ""

# Train models
python services/ml_service/model_trainer.py $N_SAMPLES

if [ $? -ne 0 ]; then
    echo ""
    echo "✗ Training failed!"
    exit 1
fi

echo ""
echo "=================================================="
echo "✓ Training Complete!"
echo "=================================================="
echo ""
echo "Models saved to: models/"
echo "  • dwell_time_model.pkl"
echo "  • move_time_model.pkl"
echo ""
echo "You can now start the ML API:"
echo "  bash scripts/start_ml_api.sh"
echo ""
