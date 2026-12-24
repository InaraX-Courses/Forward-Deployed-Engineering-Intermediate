# Harbour Commercial Bank - Business Account Onboarding Agent (FDE Intermediate Capstone)

You are the Forward Deployed Engineer. Build, test, containerise, deploy and hand over an AI agent that prepares
business-account applications for the bank's onboarding team. **The agent never approves anything**: it reads documents,
proposes a route, and code decides what happens next. Staff create the account.

```
applicant docs --> [B1 retrieve] --> [B2 mask] --> [B3 agent + local LLM (Ollama)] --> [B2 verify + route in code]
                                                                          |-> ready_for_account_creation -> staff approve -> [B4 core banking, idempotent]
                                                                          |-> request_more_docs / compliance_review / manual_fallback
 wrapped by [B5 API: /process /override /create-account /metrics kill switch]   gated by [B6 evals]   shipped by [B7 Docker, CI, deploy, runbook]
```

## Setup
```
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest -q                     # everything fails at first - that is the point
```
Work through the builds in order; run only your build's tests: `pytest tests/test_b1_docstore.py -q`.

| Build | You write | Tests |
|---|---|---|
| B1 | `app/docstore.py` - complete retrieval despite a silent page cap | `test_b1_docstore.py` |
| B2 | `app/masking.py`, `app/guard.py` - masking, injection scan, evidence check, routing rules | `test_b2_safety.py` |
| B3 | `app/llm.py`, `app/agent.py`, `app/pipeline.py` - Ollama client, tool loop, safe fallback | `test_b3_agent.py` |
| B4 | `app/corebank.py` - idempotent write-back with retries | `test_b4_corebank.py` |
| B5 | `app/metrics.py`, `app/api.py` - service, metrics, kill switch | `test_b5_api.py` |
| B6 | `evals/run_eval.py` - golden-set evaluation and release gate | `test_b6_eval.py` |
| B7 | `Dockerfile`, `docker-compose.yml`, `render.yaml`, `.github/workflows/ci.yml`, `scripts/smoke_test.py`, `docs/RUNBOOK.md` | `test_b7_deploy.py` |

## Provided (do not edit)
`mock_services/` (the bank's document store, core-banking gateway and CRM; `python -m uvicorn mock_services.main:app --port 9000`),
`app/config.py`, `app/fakes.py` (offline stand-in models), `app/main.py`, `evals/golden.json`, `tests/conftest.py`.

## Running for real
```
uvicorn mock_services.main:app --port 9000 &
LLM_PROVIDER=rule ADMIN_TOKEN=dev uvicorn app.main:app --port 8000          # offline demo model
# real local model:  ollama pull llama3.1:8b ; LLM_PROVIDER=ollama ... (default)
curl -X POST localhost:8000/cases/A-001/process
BASE_URL=http://localhost:8000 ADMIN_TOKEN=dev python scripts/smoke_test.py
python -m evals.run_eval --llm rule        # or --llm ollama once your model is running
```
Rules: no secrets in files; no editing tests or `mock_services`; commit after each build with a meaningful message.
