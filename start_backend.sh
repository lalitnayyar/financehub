#!/bin/bash
# Start MyFinanceHub Backend Server
# Developed by: Lalit Nayyar (lalitnayyar@gmail.com)

echo "🚀 Starting MyFinanceHub Backend..."
echo "=================================="

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found!"
    echo "Please run: python3 -m venv venv"
    exit 1
fi

# Activate virtual environment
echo "📦 Activating virtual environment..."
source venv/bin/activate

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "⚠️  .env file not found!"
    echo "Creating from .env.example..."
    cp .env.example .env
    echo "✅ Please edit .env file with your API keys"
fi

# Create data directory if it doesn't exist
mkdir -p data

# Install/update dependencies
echo "📦 Checking dependencies..."
pip install -q -r requirements.txt

# Start backend server
echo "🚀 Starting FastAPI backend on http://localhost:8000"
echo "📚 API Documentation: http://localhost:8000/docs"
echo "=================================="
echo ""

uvicorn backend.main:app --host 0.0.0.0 --port 8000
