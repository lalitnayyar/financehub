#!/bin/bash
# Start MyFinanceHub - Backend and Frontend
# Developed by: Lalit Nayyar (lalitnayyar@gmail.com)

echo "💰 Starting MyFinanceHub Application..."
echo "========================================"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found!"
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Start backend
echo -e "${GREEN}🚀 Starting backend server...${NC}"
./start_backend.sh &
BACKEND_PID=$!
echo -e "${GREEN}✅ Backend started (PID: $BACKEND_PID)${NC}"

# Wait for backend to be ready
echo -e "${YELLOW}⏳ Waiting for backend to be ready...${NC}"
sleep 5

# Check if backend is running
if curl -s http://localhost:8000/health > /dev/null; then
    echo -e "${GREEN}✅ Backend is ready!${NC}"
else
    echo -e "${YELLOW}⚠️  Backend might still be starting...${NC}"
fi

# Start frontend
echo -e "${GREEN}🎨 Starting frontend...${NC}"
./start_frontend.sh &
FRONTEND_PID=$!

echo ""
echo "========================================"
echo -e "${BLUE}🌐 Access the application at:${NC}"
echo -e "   ${GREEN}Frontend: http://localhost:8501${NC}"
echo -e "   ${GREEN}Backend:  http://localhost:8000${NC}"
echo -e "   ${GREEN}API Docs: http://localhost:8000/docs${NC}"
echo "========================================"
echo ""
echo -e "${YELLOW}📝 Note: Ignore the 'gio: Operation not supported' message - it's harmless${NC}"
echo -e "${GREEN}✅ Application is running! Open http://localhost:8501 in your browser${NC}"
echo ""
echo -e "${RED}Press Ctrl+C to stop all services${NC}"
echo ""

# Trap Ctrl+C to cleanup
trap 'echo -e "\n${YELLOW}🛑 Stopping services...${NC}"; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; echo -e "${GREEN}✅ Services stopped${NC}"; exit 0' INT

# Wait for user interrupt
wait
