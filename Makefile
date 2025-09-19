# 🚀 Makefile for Multimodal Personal Tutor
# One-command automation for development, testing, and deployment

.PHONY: help install setup dev build test clean deploy docker k8s

# Default target
help: ## Show this help message
	@echo "🎯 Multimodal Personal Tutor - Available Commands"
	@echo "================================================="
	@awk 'BEGIN {FS = ":.*##"; printf "\033[36m\033[0m\n"} /^[a-zA-Z_-]+:.*?##/ { printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2 } /^##@/ { printf "\n\033[1m%s\033[0m\n", substr($$0, 5) } ' $(MAKEFILE_LIST)

##@ Development
install: ## Install all dependencies
	@echo "📦 Installing backend dependencies..."
	cd backend && pip install -r requirements.txt
	@echo "📦 Installing frontend dependencies..."
	cd frontend && npm install
	@echo "✅ All dependencies installed!"

setup: install ## Complete project setup including environment
	@echo "🔧 Setting up environment..."
	cp secrets/.env.example .env
	@echo "🔥 Initializing Firebase..."
	@echo "⚠️  Please configure your Firebase and API keys in .env"
	@echo "✅ Setup complete! Run 'make dev' to start development."

dev: ## Start development servers
	@echo "🚀 Starting development environment..."
	docker-compose -f infrastructure/docker/docker-compose.yml up -d redis
	@echo "🐍 Starting backend server..."
	cd backend && python app/main.py &
	@echo "⚛️  Starting frontend server..."
	cd frontend && npm start &
	@echo "✅ Development servers running!"
	@echo "   Frontend: http://localhost:3000"
	@echo "   Backend:  http://localhost:5000"

dev-stop: ## Stop development servers
	@echo "⏹️  Stopping development servers..."
	pkill -f "python app/main.py" || true
	pkill -f "npm start" || true
	docker-compose -f infrastructure/docker/docker-compose.yml down
	@echo "✅ Development servers stopped!"

##@ Testing
test: ## Run all tests
	@echo "🧪 Running backend tests..."
	cd backend && python -m pytest tests/ -v --cov=app
	@echo "🧪 Running frontend tests..."
	cd frontend && npm test -- --coverage --watchAll=false
	@echo "✅ All tests completed!"

test-backend: ## Run only backend tests
	cd backend && python -m pytest tests/ -v --cov=app

test-frontend: ## Run only frontend tests
	cd frontend && npm test -- --coverage --watchAll=false

lint: ## Run linting for all code
	@echo "🔍 Linting backend code..."
	cd backend && flake8 app tests
	cd backend && black --check app tests
	@echo "🔍 Linting frontend code..."
	cd frontend && npm run lint
	@echo "✅ Linting completed!"

format: ## Format all code
	@echo "🎨 Formatting backend code..."
	cd backend && black app tests
	@echo "🎨 Formatting frontend code..."
	cd frontend && npm run format
	@echo "✅ Code formatting completed!"

##@ Building
build: ## Build production assets
	@echo "🏗️  Building frontend for production..."
	cd frontend && npm run build
	@echo "🏗️  Building backend for production..."
	cd backend && pip install --user -r requirements.txt
	@echo "✅ Build completed!"

build-docker: ## Build Docker images
	@echo "🐳 Building Docker images..."
	docker build -f infrastructure/docker/Dockerfile.backend -t aitutor/backend:latest .
	docker build -f infrastructure/docker/Dockerfile.frontend -t aitutor/frontend:latest .
	@echo "✅ Docker images built!"

##@ Deployment
docker: build-docker ## Run with Docker Compose
	@echo "🐳 Starting with Docker Compose..."
	cp secrets/.env.example .env
	docker-compose -f infrastructure/docker/docker-compose.yml up -d
	@echo "✅ Application running on:"
	@echo "   Frontend: http://localhost:3000"
	@echo "   Backend:  http://localhost:5000"
	@echo "   Grafana:  http://localhost:3001 (with --profile monitoring)"

docker-down: ## Stop Docker Compose
	docker-compose -f infrastructure/docker/docker-compose.yml down
	docker-compose -f infrastructure/docker/docker-compose.yml down --volumes

docker-logs: ## Show Docker logs
	docker-compose -f infrastructure/docker/docker-compose.yml logs -f

k8s-deploy: ## Deploy to Kubernetes
	@echo "☸️  Deploying to Kubernetes..."
	kubectl apply -f infrastructure/kubernetes/
	@echo "✅ Kubernetes deployment completed!"

k8s-status: ## Check Kubernetes deployment status
	kubectl get pods,services,deployments -l app=aitutor-backend
	kubectl get pods,services,deployments -l app=aitutor-frontend

##@ Data & ML
setup-data: ## Setup initial data and models
	@echo "📊 Setting up training data..."
	mkdir -p backend/app/ml/models/fine_tuned
	mkdir -p backend/app/ml/models/tokenizers
	@echo "🤖 Downloading base models..."
	cd backend && python -c "from transformers import AutoTokenizer; AutoTokenizer.from_pretrained('gpt2')"
	@echo "✅ Data setup completed!"

train-models: ## Fine-tune models (requires GPU)
	@echo "🏃‍♂️ Starting model training..."
	cd backend && python app/ml/training/train_text.py
	@echo "✅ Model training completed!"

##@ Monitoring
logs: ## Show application logs
	@echo "📋 Showing application logs..."
	docker-compose -f infrastructure/docker/docker-compose.yml logs -f backend frontend

monitor: ## Start monitoring stack
	@echo "📊 Starting monitoring stack..."
	docker-compose -f infrastructure/docker/docker-compose.yml --profile monitoring up -d
	@echo "✅ Monitoring available at:"
	@echo "   Prometheus: http://localhost:9090"
	@echo "   Grafana:    http://localhost:3001"

health: ## Check application health
	@echo "🏥 Checking application health..."
	curl -f http://localhost:5000/api/health || echo "❌ Backend unhealthy"
	curl -f http://localhost:3000/ || echo "❌ Frontend unhealthy"

##@ Maintenance
clean: ## Clean build artifacts and caches
	@echo "🧹 Cleaning build artifacts..."
	rm -rf frontend/build/
	rm -rf frontend/node_modules/.cache/
	find backend -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null || true
	find backend -name "*.pyc" -delete 2>/dev/null || true
	docker system prune -f
	@echo "✅ Cleanup completed!"

reset: clean ## Complete reset (removes node_modules, venv, etc.)
	@echo "🔄 Performing complete reset..."
	rm -rf frontend/node_modules/
	rm -rf backend/.venv/
	docker-compose -f infrastructure/docker/docker-compose.yml down --volumes
	@echo "✅ Reset completed! Run 'make setup' to reinitialize."

backup: ## Backup important data
	@echo "💾 Creating backup..."
	mkdir -p backups/$(shell date +%Y%m%d_%H%M%S)
	cp -r secrets/ backups/$(shell date +%Y%m%d_%H%M%S)/
	@echo "✅ Backup created in backups/"

##@ Documentation
docs: ## Generate documentation
	@echo "📚 Generating documentation..."
	cd backend && python -m pydoc -w app
	cd frontend && npm run build-storybook || echo "Storybook not configured"
	@echo "✅ Documentation generated!"

##@ Quick Commands
demo: docker ## Quick demo setup (alias for docker)
	@echo "🎬 Demo ready! Visit http://localhost:3000"

hackathon: ## Full hackathon setup in one command
	@echo "🏆 Setting up for hackathon demo..."
	make setup
	make build-docker
	make docker
	make health
	@echo "🎉 Hackathon setup complete!"
	@echo "   🌐 Visit http://localhost:3000 to start!"

##@ Information
status: ## Show project status
	@echo "📊 Project Status"
	@echo "================"
	@echo "Backend Dependencies: $(shell cd backend && pip list | wc -l) packages"
	@echo "Frontend Dependencies: $(shell cd frontend && npm list --depth=0 2>/dev/null | wc -l) packages"
	@echo "Docker Images: $(shell docker images | grep aitutor | wc -l) built"
	@echo "Tests: $(shell find . -name "*test*.py" -o -name "*.test.js" | wc -l) files"
	@echo "Documentation: $(shell find docs -name "*.md" | wc -l) files"

info: ## Show useful project information
	@echo "ℹ️  Multimodal Personal Tutor"
	@echo "============================="
	@echo "🏗️  Architecture: Microservices with React + Flask"
	@echo "🤖 AI Models: Claude Sonnet 4 + Hugging Face"
	@echo "🎙️  Features: Text + Voice + Vision + Memory"
	@echo "🐳 Deployment: Docker + Kubernetes ready"
	@echo "📊 Monitoring: Prometheus + Grafana"
	@echo ""
	@echo "🚀 Quick Start: make hackathon"
	@echo "📖 Full Docs: docs/PRD.md"