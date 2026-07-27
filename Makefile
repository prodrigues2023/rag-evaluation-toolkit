.PHONY: up down eval eval-check logs test

up:
	docker compose up -d --build
	@echo "waiting for the API..."
	@until curl -sf http://localhost:8000/health > /dev/null; do sleep 1; done
	@echo "up: http://localhost:8000 (console at /). POST /run to evaluate, or click Run in the console."

down:
	docker compose down -v

eval:
	docker compose exec api python -m rageval.runner

eval-check:
	docker compose exec api python -m rageval.gate

logs:
	docker compose logs -f api

test:
	pip install -e ".[dev]" > /dev/null
	pytest -q
