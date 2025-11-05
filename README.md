# CherryWorks - Accounts Payable Automation SaaS

Complete Accounts Payable Automation platform with FastAPI backend, Next.js frontend, and MongoDB database.

## 🚀 Quick Start

### Prerequisites

- Docker and Docker Compose installed
- Git

### Run Everything with One Command

```bash
# Clone the repository
git clone <repository-url>
cd cherryworks

# Start all services (production)
docker-compose up -d

# Or start in development mode
docker-compose -f docker-compose.dev.yml up -d
```

That's it! All services are now running:

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **MongoDB**: localhost:27017

## 📁 Project Structure

```
cherryworks/
├── backend/          # FastAPI backend
│   ├── app/          # Application code
│   ├── Dockerfile     # Backend container
│   └── requirements.txt
├── frontend/          # Next.js frontend
│   ├── app/           # Next.js app directory
│   ├── Dockerfile     # Frontend container
│   └── package.json
└── docker-compose.yml # Root compose file
```

## 🐳 Docker Commands

### Production

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down

# Rebuild and restart
docker-compose up -d --build
```

### Development

```bash
# Start in development mode (with hot-reload)
docker-compose -f docker-compose.dev.yml up -d

# View logs
docker-compose -f docker-compose.dev.yml logs -f

# Stop development services
docker-compose -f docker-compose.dev.yml down
```

## 🔧 Services

### MongoDB
- Port: 27017
- Username: admin
- Password: password
- Database: ap_automation

### Backend (FastAPI)
- Port: 8000
- API: http://localhost:8000/api/v1
- Docs: http://localhost:8000/docs

### Frontend (Next.js)
- Port: 3000
- URL: http://localhost:3000

## 📝 Environment Variables

### Backend
Create `backend/.env` file:
```env
MONGODB_URL=mongodb://admin:password@mongodb:27017/?authSource=admin
DATABASE_NAME=ap_automation
SECRET_KEY=your-secret-key
CORS_ORIGINS=http://localhost:3000,http://localhost:8000
```

### Frontend
Create `frontend/.env.local` file:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## 🛠️ Development

### Running Individual Services

**Backend only:**
```bash
cd backend
docker-compose up -d
```

**Frontend only:**
```bash
cd frontend
npm install
npm run dev
```

### Accessing Services

**MongoDB Shell:**
```bash
docker exec -it ap_automation_mongodb mongosh -u admin -p password
```

**Backend Shell:**
```bash
docker exec -it ap_automation_backend bash
```

**Frontend Shell:**
```bash
docker exec -it ap_automation_frontend sh
```

## 📚 API Documentation

Once the backend is running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 🔐 Default Credentials

⚠️ **Change these in production!**

- MongoDB: admin / password
- Backend Secret Key: change-this-secret-key-in-production

## 🧪 Testing

```bash
# Test backend health
curl http://localhost:8000/health

# Test frontend
curl http://localhost:3000
```

## 🐛 Troubleshooting

### Port conflicts
If ports 3000, 8000, or 27017 are already in use:
1. Stop conflicting services
2. Or modify ports in `docker-compose.yml`

### Container won't start
```bash
# Check logs
docker-compose logs [service-name]

# Rebuild containers
docker-compose up -d --build

# Remove volumes and start fresh
docker-compose down -v
docker-compose up -d
```

### Frontend can't connect to backend
- Ensure `NEXT_PUBLIC_API_URL` is set correctly
- Check backend is healthy: `curl http://localhost:8000/health`
- Verify CORS settings in backend

## 📦 Production Deployment

1. Update environment variables
2. Set strong SECRET_KEY
3. Configure proper CORS_ORIGINS
4. Use production docker-compose.yml
5. Set up SSL/TLS certificates
6. Configure proper backup strategy for MongoDB

## 📄 License

[Your License Here]

