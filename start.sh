#!/bin/bash

# Stock Keyword Analysis API - Startup Script

echo "============================================================"
echo "🚀 Starting Stock Keyword Analysis API"
echo "============================================================"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found!"
    echo "Please run: python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt"
    exit 1
fi

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "⚠️  .env file not found!"
    echo "Creating .env file from template..."
    cat > .env << EOF
# API Configuration
FLASK_ENV=development
PORT=5000

# Adobe Stock Configuration
ADOBE_STOCK_SEARCH_URL=https://stock.adobe.com/search

# React Client Origin (for CORS)
REACT_CLIENT_ORIGIN=http://localhost:3000
EOF
    echo "✅ .env file created!"
fi

# Activate virtual environment
echo "🔄 Activating virtual environment..."
source venv/bin/activate

# Check if dependencies are installed
if ! python -c "import flask" 2>/dev/null; then
    echo "📦 Installing dependencies..."
    pip install -r requirements.txt
fi

# Start the API
echo "🚀 Starting Flask server..."
python app.py

