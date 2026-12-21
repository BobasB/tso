.PHONY: install test lint format typecheck build dev \
	backend-install backend-test backend-lint backend-format-check backend-typecheck backend-build \
	frontend-install frontend-test frontend-lint frontend-format-check frontend-typecheck frontend-build

install: backend-install frontend-install

backend-install:
	cd backend && poetry install

frontend-install:
	cd frontend && npm ci

test: backend-test frontend-test

backend-test:
	cd backend && poetry run pytest

frontend-test:
	cd frontend && npm run test --if-present

lint: backend-lint backend-format-check frontend-lint frontend-format-check

backend-lint:
	cd backend && poetry run ruff check .

backend-format-check:
	cd backend && poetry run ruff format --check .

frontend-lint:
	cd frontend && npm run lint

frontend-format-check:
	cd frontend && npm run format:check

format:
	cd backend && poetry run ruff format .
	cd frontend && npm run format

typecheck: backend-typecheck frontend-typecheck

backend-typecheck:
	cd backend && poetry run mypy

frontend-typecheck:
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
