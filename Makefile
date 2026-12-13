service ?= backend

.PHONY: up down recreate logs migrate migration migration-current lint test

up:
	docker compose up --build -d

down:
	docker compose down

recreate:
	docker compose up -d --build --force-recreate --no-deps "$(service)"

logs:
	docker compose logs -f backend

migration:
	docker compose exec backend alembic revision --autogenerate -m "$(message)"

migrate:
	docker compose exec backend alembic upgrade head

migration-current:
	docker compose exec backend alembic current

lint:
	docker compose exec backend ruff check .

format:
	docker compose exec backend sh -c 'ruff check --select I --fix . && ruff format .'

test:
	docker compose exec -T backend python -m pytest
