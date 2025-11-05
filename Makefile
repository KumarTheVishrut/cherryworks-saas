.PHONY: help up down restart logs build clean shell-backend shell-frontend shell-mongo test

help: ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Available targets:'
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  %-20s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

up: ## Start all services (production)
	docker-compose up -d

down: ## Stop all services
	docker-compose down

restart: ## Restart all services
	docker-compose restart

logs: ## Show logs from all services
	docker-compose logs -f

logs-backend: ## Show backend logs
	docker-compose logs -f backend

logs-frontend: ## Show frontend logs
	docker-compose logs -f frontend

logs-mongo: ## Show MongoDB logs
	docker-compose logs -f mongodb

build: ## Build Docker images
	docker-compose build

rebuild: ## Rebuild and restart services
	docker-compose up -d --build

clean: ## Stop services and remove volumes
	docker-compose down -v

shell-backend: ## Open shell in backend container
	docker exec -it ap_automation_backend bash

shell-frontend: ## Open shell in frontend container
	docker exec -it ap_automation_frontend sh

shell-mongo: ## Open MongoDB shell
	docker exec -it ap_automation_mongodb mongosh -u admin -p password

dev: ## Start in development mode with hot reload
	docker-compose -f docker-compose.dev.yml up -d

dev-down: ## Stop development services
	docker-compose -f docker-compose.dev.yml down

dev-logs: ## Show development logs
	docker-compose -f docker-compose.dev.yml logs -f

status: ## Show status of services
	docker-compose ps

test: ## Run tests (if available)
	@echo "Backend health:"
	@curl -s http://localhost:8000/health || echo "Backend not responding"
	@echo "\nFrontend:"
	@curl -s http://localhost:3000 > /dev/null && echo "Frontend is up" || echo "Frontend not responding"

