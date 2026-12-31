.PHONY: install dev-backend dev-frontend dev-backend-synthetic data lint format test eval check

install:            ## Install backend and frontend dependencies
	cd backend && uv sync
	cd frontend && npm install

dev-backend:        ## Run FastAPI with reload on :8000
	cd backend && SDC_DEBUG=true uv run sdc

dev-backend-synthetic: ## Run the API on the full synthetic pack instead of data/sample
	cd backend && SDC_DEBUG=true SDC_DATA_DIR=../data/synthetic uv run sdc

data:               ## Regenerate the synthetic data pack (fixed seed, same files every time)
	cd backend && uv run sdc-generate-data --out ../data/synthetic

dev-frontend:       ## Run Vite dev server on :5173 (proxies /api -> :8000)
	cd frontend && npm run dev

lint:               ## Lint + typecheck both sides
	cd backend && uv run ruff check . && uv run ruff format --check .
	cd frontend && npm run lint && npm run typecheck

format:             ## Auto-format / auto-fix backend
	cd backend && uv run ruff format . && uv run ruff check --fix .

test:               ## Run all tests
	cd backend && uv run pytest
	cd frontend && npm test

eval:               ## Offline eval on the golden set
	cd backend && uv run python evals/run_evals.py

check: lint test eval   ## Everything CI runs - use before opening a PR
