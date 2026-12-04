.PHONY: build test test-local lint coverage clean run help

help: ## Show available commands
	@echo "Available commands:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  make %-12s - %s\n", $$1, $$2}'

build: ## Build Docker image for Flask API
	docker compose build

test: ## Run tests inside Docker container
	docker compose down -v
	docker compose run --rm api pytest -v
	docker compose down -v

test-local: ## Run tests locally with Python without Docker
	pytest -v

lint: ## Check Python code syntax
	python3 -m py_compile app.py

coverage: ## Run tests and check test coverage
	pytest --cov=. 2>/dev/null || pytest -v

run: ## Start app containers in background
	docker compose up -d

clean: ## Stop containers and clean temporary files
	docker compose down -v --remove-orphans
	rm -rf __pycache__ .pytest_cache *.pyc
