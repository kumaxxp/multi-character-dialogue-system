# Makefile for Conda environment
SHELL := /bin/bash
CONDA_ENV := dialogue-system
PYTHON := conda run -n $(CONDA_ENV) python
PIP := conda run -n $(CONDA_ENV) pip

.PHONY: help setup clean test run dev

help:
	@echo "Available commands:"
	@echo "  make setup    - Create conda environment and install dependencies"
	@echo "  make run      - Run the application"
	@echo "  make dev      - Run in development mode with auto-reload"
	@echo "  make test     - Run tests"
	@echo "  make clean    - Remove conda environment"
	@echo "  make update   - Update dependencies"
	@echo "  make gpu-test - Test GPU availability"

setup:
	@bash setup.sh

run:
	@echo "Starting application..."
	@$(PYTHON) src/main.py

dev:
	@echo "Starting in development mode..."
	@$(PYTHON) -m uvicorn src.main:app --reload --host 0.0.0.0 --port 8080

test:
	@echo "Running tests..."
	@$(PYTHON) -m pytest tests/ -v

test-dialogue:
	@$(PYTHON) scripts/test_dialogue.py

validate-characters:
	@$(PYTHON) scripts/validate_characters.py

clean:
	@echo "Removing conda environment..."
	@conda env remove -n $(CONDA_ENV) -y
	@rm -rf __pycache__ .pytest_cache
	@find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true

update:
	@echo "Updating dependencies..."
	@conda env update -n $(CONDA_ENV) -f environment.yml --prune

gpu-test:
	@$(PYTHON) -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}'); print(f'GPU: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else \"None\"}')"

freeze:
	@conda env export -n $(CONDA_ENV) > environment-lock.yml
	@echo "Environment exported to environment-lock.yml"

jupyter:
	@$(PYTHON) -m jupyter lab --ip=0.0.0.0 --port=8888

format:
	@$(PYTHON) -m black src/ tests/ scripts/
	@$(PYTHON) -m flake8 src/ tests/ scripts/

ollama-status:
	@systemctl status ollama || echo "Ollama service not running"
	@ollama list || echo "Ollama not available"

install-kernel:
	@$(PYTHON) -m ipykernel install --user --name=$(CONDA_ENV) --display-name="Python ($(CONDA_ENV))"