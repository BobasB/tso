.PHONY: install test lint format typecheck backend-build frontend-build build dev

install:
	cd backend && poetry install
	cd frontend && npm ci

test:
	cd backend && poetry run pytest

lint:
	cd backend && poetry run ruff check . && poetry run ruff format --check .
	cd frontend && npm run lint && npm run format:check

format:
	cd backend && poetry run ruff format .
	cd frontend && npm run format

typecheck:
	cd backend && poetry run mypy
	cd frontend && npm run typecheck

backend-build:
	cd backend && poetry build

frontend-build:
	cd frontend && npm run build

build: backend-build frontend-build

dev:
	@cd backend; poetry run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000 & \
	pid=$$!; trap 'kill $$pid 2>/dev/null || true' EXIT INT TERM; \
	cd ../frontend; npm run dev
