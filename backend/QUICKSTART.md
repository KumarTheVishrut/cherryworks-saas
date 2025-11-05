# Quick Start Guide

Get the AP Automation backend up and running in minutes!

## Prerequisites

- Docker and Docker Compose installed
- Git (to clone the repository)

## Quick Start

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd cherryworks/backend
   ```

2. **Start everything with Docker Compose**
   ```bash
   docker-compose up -d
   ```

3. **Verify it's running**
   ```bash
   # Check container status
   docker-compose ps
   
   # Check logs
   docker-compose logs -f backend
   ```

4. **Access the API**
   - API Documentation: http://localhost:8000/docs
   - Health Check: http://localhost:8000/health
   - API Base: http://localhost:8000/api/v1

That's it! The backend is now running.

## Using Makefile (Optional)

If you have `make` installed, you can use these shortcuts:

```bash
make up          # Start services
make down        # Stop services
make logs        # View logs
make restart     # Restart services
make rebuild     # Rebuild and restart
make shell-mongo # Access MongoDB shell
```

## First Steps

1. **Create a tenant** (via API or MongoDB)
2. **Create a user** (via API)
3. **Login** to get an access token
4. **Start using the API**

## Development Mode

For development with hot-reload:

```bash
docker-compose -f docker-compose.dev.yml up -d
```

Or use Makefile:
```bash
make dev
```

## Troubleshooting

### Port already in use
If port 8000 or 27017 is already in use:
- Change ports in `docker-compose.yml`
- Or stop the conflicting service

### MongoDB connection issues
```bash
# Check MongoDB is running
docker-compose ps mongodb

# Check MongoDB logs
docker-compose logs mongodb

# Restart MongoDB
docker-compose restart mongodb
```

### Reset everything
```bash
# Stop and remove all containers and volumes
docker-compose down -v

# Then start fresh
docker-compose up -d
```

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Explore the API at http://localhost:8000/docs
- Check out the API endpoints documentation

