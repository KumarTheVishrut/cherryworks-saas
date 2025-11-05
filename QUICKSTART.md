# Quick Start Guide

Get the entire AP Automation platform running in minutes!

## 🚀 One Command Setup

```bash
# Clone the repository
git clone <repository-url>
cd cherryworks

# Start everything!
docker-compose up -d
```

That's it! Your full stack is now running:

- ✅ **Frontend**: http://localhost:3000
- ✅ **Backend API**: http://localhost:8000
- ✅ **API Docs**: http://localhost:8000/docs
- ✅ **MongoDB**: localhost:27017

## 📋 What's Included

- **Next.js Frontend** - Modern React application
- **FastAPI Backend** - RESTful API with automatic docs
- **MongoDB** - Database with persistent storage

## 🛠️ Common Commands

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop all services
docker-compose down

# Restart services
docker-compose restart

# Rebuild after code changes
docker-compose up -d --build
```

## 🔧 Development Mode

For hot-reload during development:

```bash
docker-compose -f docker-compose.dev.yml up -d
```

## 🐛 Troubleshooting

**Ports already in use?**
- Stop conflicting services or change ports in `docker-compose.yml`

**Containers not starting?**
```bash
# Check logs
docker-compose logs [service-name]

# Rebuild
docker-compose up -d --build
```

**Need a fresh start?**
```bash
docker-compose down -v  # Remove volumes
docker-compose up -d    # Start fresh
```

## 📚 Next Steps

1. Visit http://localhost:3000 to see the frontend
2. Visit http://localhost:8000/docs to explore the API
3. Check the main [README.md](README.md) for detailed documentation

## 🎉 You're Ready!

Everything is set up and running. Happy coding!

