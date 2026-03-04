.PHONY: help build up down restart logs clean test migrate

help:
	@echo "Available commands:"
	@echo "  make build       - Build Docker images"
	@echo "  make up          - Start all services"
	@echo "  make down        - Stop all services"
	@echo "  make restart     - Restart all services"
	@echo "  make logs        - View logs"
	@echo "  make clean       - Remove all containers and volumes"
	@echo "  make test        - Run tests"
	@echo "  make migrate     - Run database migrations"
	@echo "  make shell       - Open shell in API container"

build:
	docker-compose build

up:
	docker-compose up -d

down:
	docker-compose down

restart:
	docker-compose restart

logs:
	docker-compose logs -f

clean:
	docker-compose down -v
	rm -rf logs/*.log

test:
	pytest tests/ -v

migrate:
	docker-compose exec api alembic upgrade head

shell:
	docker-compose exec api /bin/bash

dev:
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

celery-worker:
	celery -A app.tasks.celery_app worker --loglevel=info
