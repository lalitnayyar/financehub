#!/bin/bash
# Check MyFinanceHub Status

echo "🔍 MyFinanceHub Status Check"
echo "=============================="
echo ""

# Check backend
echo "Backend (Port 8000):"
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo "✅ Backend is running"
    curl -s http://localhost:8000/health | python3 -m json.tool 2>/dev/null || echo "  Response received"
else
    echo "❌ Backend is not responding"
fi

echo ""

# Check frontend
echo "Frontend (Port 8501):"
if curl -s http://localhost:8501 > /dev/null 2>&1; then
    echo "✅ Frontend is running"
else
    echo "❌ Frontend is not responding"
fi

echo ""
echo "=============================="
echo "Access URLs:"
echo "  Frontend: http://localhost:8501"
echo "  Backend:  http://localhost:8000"
echo "  API Docs: http://localhost:8000/docs"
echo "=============================="
