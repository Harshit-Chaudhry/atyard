#!/bin/bash

echo "=================================================="
echo "ATYard - Ubuntu/WSL Setup"
echo "=================================================="
echo ""

# Check if running from project root
if [ ! -f "docker-compose.yml" ]; then
    echo "Error: Run this script from the project root directory"
    exit 1
fi

# Make scripts executable
echo "Step 1: Making scripts executable..."
chmod +x scripts/*.sh
echo "✓ Scripts are now executable"
echo ""

# Check Python
echo "Step 2: Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "✗ Python3 not found!"
    echo "Install with: sudo apt install python3"
    exit 1
fi
PYTHON_VERSION=$(python3 --version)
echo "✓ $PYTHON_VERSION found"
echo ""

# Check if python3-venv is installed
echo "Step 3: Checking python3-venv..."
if ! python3 -m venv --help &> /dev/null; then
    echo "✗ python3-venv not installed"
    echo ""
    echo "Installing python3-venv..."
    sudo apt update
    sudo apt install -y python3-venv python3-pip
    echo "✓ python3-venv installed"
else
    echo "✓ python3-venv already installed"
fi
echo ""

# Create virtual environment
echo "Step 4: Creating virtual environment..."
if [ -d "venv" ]; then
    echo "⚠ venv already exists, skipping..."
else
    python3 -m venv venv
    echo "✓ Virtual environment created"
fi
echo ""

# Activate and install requirements
echo "Step 5: Installing Python dependencies..."
source venv/bin/activate
pip install --upgrade pip -q
pip install -r requirements.txt -q
echo "✓ Dependencies installed"
echo ""

# Check Docker
echo "Step 6: Checking Docker..."
if ! command -v docker &> /dev/null; then
    echo "✗ Docker not found!"
    echo ""
    echo "For WSL, enable Docker Desktop WSL integration:"
    echo "  Docker Desktop -> Settings -> Resources -> WSL Integration"
    echo "  Enable for your distro"
    echo ""
    exit 1
fi

if ! docker ps &> /dev/null; then
    echo "✗ Docker daemon not accessible!"
    echo ""
    echo "For WSL, enable Docker Desktop WSL integration:"
    echo "  Docker Desktop -> Settings -> Resources -> WSL Integration"
    echo ""
    exit 1
fi

echo "✓ Docker is accessible"
echo ""

echo "=================================================="
echo "✓ Setup Complete!"
echo "=================================================="
echo ""
echo "Next steps:"
echo "  1. Start infrastructure:  bash scripts/start_all.sh"
echo "  2. Train ML models:       bash scripts/train_models.sh"
echo "  3. Start services in separate terminals (see README)"
echo ""
