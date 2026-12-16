service ?= backend
TEST_DC := docker compose -p booking-service-tests -f docker-compose.test.yaml

.PHONY: up down recreate logs migrate migration migration-current seed lint test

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

seed:
	docker compose exec -T db sh -c 'psql -v ON_ERROR_STOP=1 -U "$$POSTGRES_USER" -d "$$POSTGRES_DB"' < seeds/seed.sql

lint:
	docker compose exec backend ruff check .

format:
	docker compose exec backend sh -c 'ruff check --select I --fix . && ruff format .'

test:
	@trap '$(TEST_DC) down' EXIT; \
	$(TEST_DC) up --build --exit-code-from tests --attach tests
