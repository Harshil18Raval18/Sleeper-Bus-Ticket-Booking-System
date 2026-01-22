.PHONY: help install run test clean docker-build docker-up docker-down format lint

help:
	@echo "Sleeper Bus Booking System - Available Commands"
	@echo "================================================"
	@echo "install       - Install dependencies"
	@echo "run           - Run the application"
	@echo "test          - Run all tests"
	@echo "test-unit     - Run unit tests only"
	@echo "test-property - Run property-based tests only"
	@echo "coverage      - Run tests with coverage report"
	@echo "format        - Format code with black"
	@echo "lint          - Run linters (flake8, mypy)"
	@echo "clean         - Remove generated files"
	@echo "docker-build  - Build Docker image"
	@echo "docker-up     - Start Docker containers"
	@echo "docker-down   - Stop Docker containers"

install:
	pip install -r requirements.txt

run:
	python app/main.py

test:
	pytest

test-unit:
	pytest -m unit

test-property:
	pytest -m property

coverage:
	pytest --cov=app --cov-report=html --cov-report=term

format:
	black app/ tests/

lint:
	flake8 app/ tests/
	mypy app/

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf .pytest_cache
	rm -rf .coverage
	rm -rf htmlcov
	rm -rf dist
	rm -rf build

docker-build:
	docker-compose build

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

docker-logs:
	docker-compose logs -f app
