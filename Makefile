.PHONY: dev test test-slow lint format typecheck docker-up

dev:
	docker compose up --build

test:
	cd backend && pytest -q -m "not slow"
	cd frontend && npm run test -- --run

test-slow:
	cd backend && pytest -q -m slow

lint:
	cd backend && ruff check .
	cd frontend && npm run lint

format:
	cd backend && ruff format .
	cd frontend && npm run format

typecheck:
	cd backend && mypy app
	cd frontend && npm run typecheck

docker-up:
	docker compose up --build
