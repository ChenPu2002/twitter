#!/bin/bash

echo "🚀 Starting Twitter Data Analysis Platform..."

# Kill existing processes
echo "🔄 Stopping existing servers..."
lsof -ti:8000 | xargs kill -9 2>/dev/null
lsof -ti:5173 | xargs kill -9 2>/dev/null
sleep 1

# Start backend
echo "🔧 Starting backend server..."
cd backend
nohup python main.py > /tmp/backend.log 2>&1 &
BACKEND_PID=$!
cd ..

sleep 3

# Check backend health
if curl -s http://localhost:8000/health > /dev/null; then
    echo "✅ Backend is running on http://localhost:8000"
else
    echo "❌ Backend failed to start. Check /tmp/backend.log"
    exit 1
fi

# Start frontend
echo "🎨 Starting frontend server..."
cd frontend
nohup npm run dev > /tmp/frontend.log 2>&1 &
FRONTEND_PID=$!
cd ..

sleep 3

# Check frontend health
if curl -s http://localhost:5173 > /dev/null; then
    echo "✅ Frontend is running on http://localhost:5173"
else
    echo "❌ Frontend failed to start. Check /tmp/frontend.log"
    exit 1
fi

echo ""
echo "🎉 All services are running!"
echo ""
echo "📊 Backend API: http://localhost:8000"
echo "    API Docs: http://localhost:8000/docs"
echo ""
echo "🖥️  Frontend: http://localhost:5173"
echo ""
echo "📝 Logs:"
echo "    Backend: tail -f /tmp/backend.log"
echo "    Frontend: tail -f /tmp/frontend.log"
echo ""
echo "🛑 To stop: ./stop.sh"

