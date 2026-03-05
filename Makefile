PYTHON ?= python
APP_MODULE ?= src.app.main:app
HOST ?= 0.0.0.0
PORT ?= 8000

.PHONY: install lint format typecheck test run-api run-ui db-up db-down

venv:
	$(PYTHON) -m venv $(VENV)
	@echo "Activate with: source $(VENV)/bin/activate"

install:
	$(PYTHON) -m pip install -e ".[dev]"

lint:
	ruff check src tests

format:
	ruff format src tests

typecheck:
	mypy src

test:
	pytest

run-api:
	uvicorn $(APP_MODULE) --host $(HOST) --port $(PORT) --reload

run-ui:
	streamlit run src/ui/streamlit_app.py

db-up:
	docker compose up -d postgres

db-down:
	docker compose stop postgres
