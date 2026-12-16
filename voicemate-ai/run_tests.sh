#!/bin/bash
# VoiceMate AI Test Runner Script

set -e

echo "================================"
echo "VoiceMate AI Test Suite"
echo "================================"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}Creating virtual environment...${NC}"
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo -e "${YELLOW}Installing dependencies...${NC}"
pip install -q -r requirements.txt

echo ""
echo -e "${GREEN}✓ Dependencies installed${NC}"
echo ""

# Run tests with coverage
echo -e "${YELLOW}Running test suite...${NC}"
echo ""

python -m pytest tests/ -v --tb=short --cov=app --cov-report=term-missing

echo ""
echo -e "${GREEN}✓ All tests completed${NC}"
echo ""

# Run coverage report
echo -e "${YELLOW}Coverage Report:${NC}"
python -m pytest tests/ --cov=app --cov-report=term-missing | tail -5

echo ""
echo -e "${GREEN}✓ Test suite completed successfully!${NC}"
