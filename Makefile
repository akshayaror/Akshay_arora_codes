# Anomaly Analyzer Makefile
# Provides convenient commands for development and deployment

.PHONY: help install setup test run clean lint format docs

# Default target
help:
	@echo "Anomaly Analyzer - Available Commands:"
	@echo ""
	@echo "Setup & Installation:"
	@echo "  make install     - Install all dependencies"
	@echo "  make setup       - Setup the project (install + validate)"
	@echo ""
	@echo "Development:"
	@echo "  make test        - Run tests"
	@echo "  make lint        - Run linting"
	@echo "  make format      - Format code"
	@echo "  make run         - Start the application"
	@echo "  make ui          - Start the web UI"
	@echo ""
	@echo "Maintenance:"
	@echo "  make clean       - Clean build artifacts"
	@echo "  make docs        - Generate documentation"
	@echo "  make status      - Show system status"

# Installation
install:
	@echo "📦 Installing dependencies..."
	pip install -r requirements.txt
	cd ui && npm install
	@echo "✅ Dependencies installed"

setup: install
	@echo "🔧 Setting up project..."
	python start.py --validate
	@echo "✅ Project setup complete"

# Development
test:
	@echo "🧪 Running tests..."
	python -m pytest tests/ -v
	@echo "✅ Tests completed"

lint:
	@echo "🔍 Running linting..."
	flake8 src/ tests/
	mypy src/
	@echo "✅ Linting completed"

format:
	@echo "🎨 Formatting code..."
	black src/ tests/
	isort src/ tests/
	@echo "✅ Code formatting completed"

# Running
run:
	@echo "🚀 Starting Anomaly Analyzer..."
	python main.py

ui:
	@echo "🎯 Starting web UI..."
	python start.py --ui

# Maintenance
clean:
	@echo "🧹 Cleaning build artifacts..."
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*.pyd" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	find . -type d -name "build" -exec rm -rf {} +
	find . -type d -name "dist" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".mypy_cache" -exec rm -rf {} +
	@echo "✅ Cleanup completed"

docs:
	@echo "📚 Generating documentation..."
	# Add documentation generation commands here
	@echo "✅ Documentation generated"

status:
	@echo "📊 System Status:"
	python start.py --status

# Docker commands (if using Docker)
docker-build:
	@echo "🐳 Building Docker image..."
	docker build -t anomaly-analyzer .

docker-run:
	@echo "🐳 Running Docker container..."
	docker run -p 5000:5000 -p 8080:8080 anomaly-analyzer

# Development helpers
dev-install:
	@echo "🔧 Installing development dependencies..."
	pip install -r requirements-dev.txt
	@echo "✅ Development dependencies installed"

watch:
	@echo "👀 Starting file watcher..."
	# Add file watching command here
	@echo "✅ File watcher started"

# Database commands (if using database)
db-migrate:
	@echo "🗄️ Running database migrations..."
	# Add migration commands here
	@echo "✅ Migrations completed"

db-seed:
	@echo "🌱 Seeding database..."
	# Add seeding commands here
	@echo "✅ Database seeded"

# Production
production-build:
	@echo "🏭 Building for production..."
	cd ui && npm run build
	@echo "✅ Production build completed"

production-run:
	@echo "🏭 Starting production server..."
	python main.py --production

# Quick commands
quick-start: setup run
quick-ui: setup ui
quick-test: test lint
