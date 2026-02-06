#!/bin/bash
# Script to run the calculator app locally

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -e ".[dev]"

# Run the app
python -m src.calculator_app.main
