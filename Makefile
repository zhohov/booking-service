.PHONY: up down logs migrate migration migration-current lint

up:
	docker compose up --build -d

down:
	docker compose down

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
	docker compose exec backend ruff format .