#!/bin/bash

# Configuration
VENV_DIR=".venv"
FRONTEND_DIR="frontend"
PORT=8000

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${BLUE}=== Bulk Emailer UI Startup ===${NC}"

# Step 1: Python Environment
echo -e "\n${BLUE}[1/4] Setting up Python environment...${NC}"
if [ ! -f "$VENV_DIR/bin/activate" ]; then
    echo "Creating virtual environment..."
    rm -rf "$VENV_DIR"
    python3 -m venv $VENV_DIR
fi

source $VENV_DIR/bin/activate

echo "Installing Python dependencies..."
# Upgrade pip first to avoid issues
pip install --upgrade pip > /dev/null 2>&1
if pip install -r requirements.txt; then
    echo -e "${GREEN}✓ Python dependencies installed${NC}"
else
    echo -e "${RED}✗ Failed to install Python dependencies${NC}"
    echo "Please check requirements.txt and try again."
    exit 1
fi

# Step 2: Frontend Setup
echo -e "\n${BLUE}[2/4] Setting up Frontend...${NC}"
if [ -d "$FRONTEND_DIR" ]; then
    cd $FRONTEND_DIR
    
    # Check if node_modules exists
    if [ ! -d "node_modules" ]; then
        echo "Installing Node dependencies..."
        if npm install; then
            echo -e "${GREEN}✓ Node dependencies installed${NC}"
        else
            echo -e "${RED}✗ Failed to install Node dependencies${NC}"
            exit 1
        fi
    fi
    
    echo "Building Frontend..."
    if npm run build; then
        echo -e "${GREEN}✓ Frontend built successfully${NC}"
    else
        echo -e "${RED}✗ Failed to build Frontend${NC}"
        exit 1
    fi
    
    cd ..
else
    echo -e "${RED}✗ Frontend directory not found!${NC}"
    exit 1
fi

# Step 3: Run Application
echo -e "\n${BLUE}[3/4] Starting Application...${NC}"
echo -e "${GREEN}✓ Ready!${NC}"
echo -e "Access the UI at: ${BLUE}http://localhost:${PORT}${NC}"
echo -e "Press Ctrl+C to stop.\n"

# Run uvicorn
# We use python -m uvicorn to ensure we use the venv's uvicorn
python3 -m uvicorn app.api:app --host 0.0.0.0 --port $PORT --reload --log-level info
