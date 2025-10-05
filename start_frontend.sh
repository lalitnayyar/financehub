#!/bin/bash
# Start MyFinanceHub Frontend
# Developed by: Lalit Nayyar (lalitnayyar@gmail.com)

echo "🎨 Starting MyFinanceHub Frontend..."
echo "===================================="

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found!"
    echo "Please run: python3 -m venv venv"
    exit 1
fi

# Activate virtual environment
echo "📦 Activating virtual environment..."
source venv/bin/activate

# Check if backend is running
echo "🔍 Checking backend connection..."
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo "✅ Backend is running"
else
    echo "⚠️  Backend is not running!"
    echo "Please start backend first: ./start_backend.sh"
    echo "Continuing anyway..."
fi

# Start frontend
echo "🎨 Starting Streamlit frontend on http://localhost:8501"
echo "===================================="
echo ""

streamlit run frontend/app.py --server.port=8501 --server.address=0.0.0.0
