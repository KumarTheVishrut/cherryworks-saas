#!/bin/bash

# Backend Development Startup Script
cd "$(dirname "$0")"

# Activate virtual environment
if [ -d "venv" ]; then
    source venv/bin/activate
else
    echo "Creating virtual environment..."
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
fi

# Set environment variables
export MONGODB_URL="mongodb://admin:password@localhost:27017/?authSource=admin"
export DATABASE_NAME="ap_automation"
export SECRET_KEY="dev-secret-key-change-in-production"
export ALGORITHM="HS256"
export ACCESS_TOKEN_EXPIRE_MINUTES=30
export REFRESH_TOKEN_EXPIRE_DAYS=7
export CORS_ORIGINS="http://localhost:3000,http://localhost:8000,http://127.0.0.1:3000"

# Start the server
echo "Starting backend server on http://localhost:8000"
echo "API docs available at http://localhost:8000/docs"
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

