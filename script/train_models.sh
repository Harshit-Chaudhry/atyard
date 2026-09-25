#!/bin/bash

# ============================================================
# ATYard - Train ML Models
# Generates synthetic data and trains both models
# ============================================================

set -e

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo "=================================================="
echo "ATYard - Training ML Models"
echo "=================================================="
echo ""

# Must run from project root
if [ ! -f "services/ml_service/model_trainer.py" ]; then
    echo -e "${YELLOW}Error: Run from project root${NC}"
    exit 1
fi

# Activate virtual environment
# source venv/Scripts/activate

# Set PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)"

# Default number of samples
N_SAMPLES=${1:-10000}

echo -e "${YELLOW}Training Configuration:${NC}"
echo "  Samples per model: $N_SAMPLES"
echo "  Models: Dwell Time, Move Time"
echo "  Algorithm: Random Forest Regressor"
echo ""
echo "This will take 1-2 minutes..."
echo ""

# Train models
python services/ml_service/model_trainer.py $N_SAMPLES

echo ""
echo "=================================================="
echo -e "${GREEN}✓ Training Complete!${NC}"
echo "=================================================="
echo ""
echo "Models saved to: models/"
echo "  • dwell_time_model.pkl"
echo "  • move_time_model.pkl"
echo ""
echo "You can now start the ML API:"
echo "  bash scripts/start_ml_api.sh"
echo ""
