.PHONY: install install-dev test lint format docker-build docker-up docker-down

install:
	python -m pip install -r requirements.txt

install-dev:
	python -m pip install -r requirements-dev.txt

test:
	python -m pytest

lint:
	python -m ruff check .

format:
	python -m ruff format .

docker-build:
	docker compose build

docker-up:
	docker compose up -d --build

docker-down:
	docker compose down
