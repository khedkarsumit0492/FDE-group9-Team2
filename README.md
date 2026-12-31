# Settlement Desk Copilot (SDC)

AI copilot for post-trade exception handling at **Northbridge Securities** (fictional), built sprint by
sprint as the FDE Capability Program's evolving project. See `docs/Evolving_Project_Settlement_Desk_Copilot.pdf`.

**Team:** FDE group 9 · Team 2

**Stack:** Python 3.12 + FastAPI backend (uv, ruff, pytest) · React 19 + TypeScript + Vite ops console
(Vitest, Testing Library, oxlint). Bedrock, LangGraph, MCP and AgentCore are added sprint by sprint.

## Team and roles

| Member | Sprint 1 | Sprint 2 | Sprint 3 | Sprint 4 |
|--------|----------|----------|----------|----------|
| M1 – _name_ | Client Lead | Trust and Eval | Platform | Builder |
| M2 – _name_ | Architect | Client Lead | Trust and Eval | Platform |
| M3 – _name_ | Builder | Architect | Client Lead | Trust and Eval |
| M4 – _name_ | Platform | Builder | Architect | Client Lead |
| M5 – _name_ | Trust and Eval | Platform | Builder | Architect |

## Layout

```
backend/                 uv project "sdc"
  src/sdc/
    main.py config.py    FastAPI app factory, SDC_* settings
    api/                 routes: health, breaks (+ triage), trades/ssi lookups
    domain/models.py     BreakType, TradeBreak, Trade, SSI, TriageResult
    repository.py        read-only access to the mock data
    triage/              rules baseline (works offline) + Bedrock Converse triager (2.1)
    mcp_servers/         trade_lookup, ssi_lookup - local tools now, MCP servers in 2.7
    agent/               LangGraph state + graph stub (2.6, 2.8)
    rag/                 SOP ingest + retriever interface with citations (2.3)
    guardrails/          account-number redaction (3.7)
    integrations/        Settlement Core batch file, blocks unapproved writes (3.4)
    observability/       redacting logger; Langfuse later (4.3)
  tests/                 pytest
  evals/                 golden_set.jsonl + run_evals.py (CI eval gate)
frontend/                Ops console: break queue + triage panel
data/sample/             6 hand-made breaks used by the unit tests
data/synthetic/          full synthetic pack: 5,000 trades, 150 SSIs, 300 breaks (`make data`)
01-…07-                  deliverables per area (discovery → runbook)
docs/                    training decks (PDF)
infra/                   CDK or Terraform
.github/workflows/ci.yml lint, tests, eval gate, frontend build
```

## Getting started

Prerequisites: [uv](https://docs.astral.sh/uv/) and Node.js 20+.

```bash
make install
make dev-backend    # http://127.0.0.1:8000  (API docs at /docs)
make dev-frontend   # http://localhost:5173  (proxies /api to the backend)
make dev-backend-synthetic   # same API, on the full synthetic pack
make data           # regenerate data/synthetic (fixed seed)
make check          # lint + typecheck + tests + offline eval - run before every PR
```

## Conventions (from the brief)

- One small PR per increment, reviewed by someone in a **different role**.
- Disclose AI-assisted commits in the PR description; the author must be able to explain every line.
- No real client data, no secrets, no model keys in the repo, notebooks or logs.
- Human approval before any outbound message or write to Settlement Core (`unapproved writes = 0`).
- PRs that change prompts or retrieval must pass the offline eval.
