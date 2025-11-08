#!/bin/bash

echo "🛑 Stopping Twitter Data Analysis Platform..."

# Stop backend
echo "Stopping backend..."
lsof -ti:8000 | xargs kill -9 2>/dev/null

# Stop frontend  
echo "Stopping frontend..."
lsof -ti:5173 | xargs kill -9 2>/dev/null

sleep 1

echo "✅ All services stopped"

