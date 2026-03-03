.PHONY: run dev test coverage clean

run:
	uvicorn app.main:app --host 0.0.0.0 --port 8000

dev:
	uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

test:
	pytest tests/ -v

coverage:
	pytest tests/ -v --cov=app --cov-report=term-missing

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null; \
	find . -name "*.pyc" -delete 2>/dev/null; \
	rm -f ml_gateway.db; \
	rm -rf .coverage htmlcov/ .pytest_cache/
