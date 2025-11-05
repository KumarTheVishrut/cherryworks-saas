# Debug Setup Guide - Running Services Separately

This guide helps you run frontend, backend, and database separately for debugging purposes.

## Prerequisites

- Python 3.11+ installed
- Node.js 20+ installed
- Docker installed (for MongoDB only)

## Step 1: Start MongoDB Database (Docker)

```bash
# Start MongoDB in Docker
docker run -d \
  --name ap_automation_mongodb \
  -p 27017:27017 \
  -e MONGO_INITDB_ROOT_USERNAME=admin \
  -e MONGO_INITDB_ROOT_PASSWORD=password \
  mongo:7

# Verify it's running
docker ps | grep mongodb
```

**To stop MongoDB:**
```bash
docker stop ap_automation_mongodb
```

**To remove MongoDB container:**
```bash
docker rm ap_automation_mongodb
```

## Step 2: Setup and Start Backend (FastAPI)

```bash
# Navigate to backend directory
cd backend

# Create virtual environment (if not exists)
python3 -m venv venv

# Activate virtual environment
# On Linux/Mac:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
# Create .env file or export variables:
export MONGODB_URL="mongodb://admin:password@localhost:27017/?authSource=admin"
export DATABASE_NAME="ap_automation"
export SECRET_KEY="your-secret-key-for-debugging"
export CORS_ORIGINS="http://localhost:3000,http://localhost:8000"

# Run the backend
python run.py
# OR
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be available at: http://localhost:8000
API Docs: http://localhost:8000/docs

## Step 3: Setup and Start Frontend (Next.js)

```bash
# Open a new terminal window
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Create .env.local file
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local

# Run development server
npm run dev
```

Frontend will be available at: http://localhost:3000

## Quick Start Scripts

### Backend Quick Start (bash script)
Save as `backend/start-dev.sh`:
```bash
#!/bin/bash
cd "$(dirname "$0")"
source venv/bin/activate
export MONGODB_URL="mongodb://admin:password@localhost:27017/?authSource=admin"
export DATABASE_NAME="ap_automation"
export SECRET_KEY="dev-secret-key"
export CORS_ORIGINS="http://localhost:3000,http://localhost:8000"
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Make it executable:
```bash
chmod +x backend/start-dev.sh
```

### Frontend Quick Start
Just run:
```bash
cd frontend
npm run dev
```

## Environment Variables Reference

### Backend (.env or export)
```bash
MONGODB_URL=mongodb://admin:password@localhost:27017/?authSource=admin
DATABASE_NAME=ap_automation
SECRET_KEY=dev-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
CORS_ORIGINS=http://localhost:3000,http://localhost:8000
```

### Frontend (.env.local)
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Troubleshooting

### MongoDB Connection Issues
```bash
# Check if MongoDB is running
docker ps | grep mongodb

# Check MongoDB logs
docker logs ap_automation_mongodb

# Test MongoDB connection
docker exec -it ap_automation_mongodb mongosh -u admin -p password
```

### Backend Issues
```bash
# Check if port 8000 is in use
lsof -i :8000  # Linux/Mac
# or
netstat -ano | findstr :8000  # Windows

# Kill process on port 8000 (Linux/Mac)
kill -9 $(lsof -t -i:8000)
```

### Frontend Issues
```bash
# Check if port 3000 is in use
lsof -i :3000  # Linux/Mac

# Clear Next.js cache
rm -rf .next
npm run dev
```

## Stopping Services

```bash
# Stop MongoDB
docker stop ap_automation_mongodb

# Stop Backend
# Press Ctrl+C in the backend terminal

# Stop Frontend
# Press Ctrl+C in the frontend terminal
```

## Development Tips

1. **Backend hot-reload**: Use `uvicorn app.main:app --reload` for automatic restarts
2. **Frontend hot-reload**: Next.js dev server automatically reloads on changes
3. **Database persistence**: MongoDB data persists even if container stops (unless you remove it)
4. **View backend logs**: Check terminal where backend is running
5. **View frontend logs**: Check browser console and terminal

## Testing the Setup

1. **Test Backend**: Visit http://localhost:8000/health
2. **Test Frontend**: Visit http://localhost:3000
3. **Test API Docs**: Visit http://localhost:8000/docs
4. **Test Registration**: Go to http://localhost:3000/register

