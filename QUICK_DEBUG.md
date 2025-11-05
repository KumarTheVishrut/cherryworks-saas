# Quick Debug Setup - TL;DR

## 1. Start MongoDB (Docker)

```bash
docker run -d \
  --name ap_automation_mongodb \
  -p 27017:27017 \
  -e MONGO_INITDB_ROOT_USERNAME=admin \
  -e MONGO_INITDB_ROOT_PASSWORD=password \
  mongo:7
```

## 2. Start Backend

```bash
cd backend
source venv/bin/activate  # or: venv\Scripts\activate (Windows)
pip install -r requirements.txt  # if not already installed
export MONGODB_URL="mongodb://admin:password@localhost:27017/?authSource=admin"
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Or use the script:**
```bash
cd backend
./start-dev.sh  # Linux/Mac
# or
start-dev.bat  # Windows
```

## 3. Start Frontend

```bash
cd frontend
npm install  # if not already installed
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local
npm run dev
```

## URLs

- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- API Docs: http://localhost:8000/docs
- MongoDB: localhost:27017

## Stop Services

```bash
# Stop MongoDB
docker stop ap_automation_mongodb

# Stop Backend/Frontend: Press Ctrl+C in their terminals
```

