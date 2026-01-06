#!/bin/bash
# Activation script for CookieFlow-IPRotator virtual environment

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Creating..."
    python3 -m venv venv
    source venv/bin/activate
    pip install --upgrade pip setuptools wheel
    pip install -r requirements.txt
    playwright install chromium
    echo "Virtual environment created and dependencies installed!"
else
    source venv/bin/activate
    echo "Virtual environment activated!"
fi

echo ""
echo "CookieFlow-IPRotator is ready to use!"
echo "Python: $(which python)"
echo "Working directory: $(pwd)"
echo ""
echo "To deactivate, run: deactivate"

