# SDC backend

Python 3.12 · FastAPI · managed with [uv](https://docs.astral.sh/uv/) · ruff · pytest.

```bash
uv sync                     # create .venv and install everything (incl. dev group)
uv run sdc                  # API on http://127.0.0.1:8000 (docs at /docs)
uv run pytest               # tests
uv run ruff check . && uv run ruff format .
uv run python evals/run_evals.py     # offline eval on the golden set
uv sync --extra aws         # add boto3 when you start the Bedrock work
uv add langgraph            # when you start increment 2.6
```

Config comes from `SDC_*` env vars or `backend/.env` (copy `.env.example`).
