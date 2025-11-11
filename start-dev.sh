#!/bin/bash

# Beacon Development Startup Script
# This script starts both the backend and frontend in development mode

set -e

echo "🚀 Starting Beacon Development Environment..."
echo ""

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if backend .env exists
if [ ! -f "backend/.env" ]; then
    echo -e "${YELLOW}⚠️  Warning: backend/.env not found. Copying from .env.example...${NC}"
    cp backend/.env.example backend/.env
    echo -e "${YELLOW}⚠️  Please update backend/.env with your API keys before continuing!${NC}"
    exit 1
fi

# Check if frontend .env.local exists
if [ ! -f "web/.env.local" ]; then
    echo -e "${YELLOW}⚠️  Creating web/.env.local...${NC}"
    echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > web/.env.local
fi

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "🛑 Shutting down services..."
    kill $BACKEND_PID $FRONTEND_PID 2>/dev/null
    exit 0
}

trap cleanup SIGINT SIGTERM

# Start Backend
echo -e "${GREEN}📦 Starting FastAPI Backend (Port 8000)...${NC}"
cd backend

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies if needed
if [ ! -f "venv/installed" ]; then
    echo "Installing Python dependencies..."
    pip install -r requirements.txt
    touch venv/installed
fi

# Start backend in background
python main.py &
BACKEND_PID=$!

cd ..

# Wait for backend to be ready
echo "⏳ Waiting for backend to be ready..."
for i in {1..30}; do
    if curl -s http://localhost:8000/health > /dev/null 2>&1; then
        echo -e "${GREEN}✅ Backend is ready!${NC}"
        break
    fi
    sleep 1
    if [ $i -eq 30 ]; then
        echo -e "${YELLOW}⚠️  Backend didn't start in time. Check logs above.${NC}"
    fi
done

# Start Frontend
echo -e "${GREEN}🌐 Starting Next.js Frontend (Port 3000)...${NC}"
cd web

# Install dependencies if needed
if [ ! -d "node_modules" ]; then
    echo "Installing Node.js dependencies..."
    npm install
fi

# Start frontend in background
npm run dev &
FRONTEND_PID=$!

cd ..

# Display status
echo ""
echo -e "${GREEN}✨ Beacon is running!${NC}"
echo ""
echo "📊 Frontend: http://localhost:3000"
echo "🔧 Backend:  http://localhost:8000"
echo "💊 Health:   http://localhost:8000/health"
echo "📚 API Docs: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop all services"
echo ""

# Wait for processes
wait
