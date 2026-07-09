# BimaSentinel — Agent Guide

## Project
Motor insurance claims investigation platform powered by a LangGraph agent pipeline.
Stacks: LangGraph (Python) → FastAPI → React + Vite + Tailwind.

## Architecture

```
Frontend (React/Vite)  →  FastAPI (backend/)  →  LangGraph (graph/)
       │                        │                        │
       │  SSE stream            │  POST /investigate     │  astream_events
       └────────────────────────┴────────────────────────┘
```

- **graph/**: 10 LangGraph sub-graphs (7 domain agents + risk_assessment + recommendation + communication), wired in `graph/main.py` as a single `compiled_main` orchestrator
- **backend/**: FastAPI with async SQLAlchemy (SQLite), SSE streaming service, file upload, dashboard endpoints
- **frontend/**: React 18 + TypeScript + Tailwind v4, 3 pages (SubmitClaim, Investigation, Dashboard)

## How to run

```bash
# Backend (Terminal 1)
cd /home/mokuaxv/at/bimasential
/home/mokuaxv/at/bimasential/.venv/bin/python3 -m uvicorn backend.main:app --reload --port 8000

# Frontend (Terminal 2)
cd /home/mokuaxv/at/bimasential/frontend
npm run dev
```

Frontend dev server proxies `/api` and `/uploads` to `localhost:8000`.

## Key files

| File | Purpose |
|---|---|
| `graph/main.py` | Main orchestrator — fans out to 7 domain agents, fans in to risk → recommendation → communication |
| `graph/sub_graphs/*.py` | 10 individual sub-graph definitions |
| `graph/aggregator/risk.py` | Deterministic risk aggregation (weighted avg, CRITICAL override, 3+ HIGH escalation) |
| `graph/recommendation/risk.py` | Deterministic recommendation rules (REJECT / MANUAL_REVIEW / CONDITIONAL / AUTO_APPROVE) |
| `graph/communication/tools.py` | Email/SMS template generation tools |
| `backend/services/agent_service.py` | `run_investigation()` — invokes `compiled_main.astream_events()`, yields SSE, persists to DB |
| `backend/db/models.py` | ORM: `Claim` (90+ columns), `Document` |
| `frontend/src/hooks/useSSE.ts` | React hook that maps SSE events → `InvestigationState` |
| `frontend/src/components/investigation/AgentFlow.tsx` | Visual agent graph topology with live node animation |
| `frontend/src/components/investigation/SMSPreview.tsx` | SMS body display with Africastalking gateway badge |

## Design decisions

- **SSE over WebSocket** — one-directional stream from agent to frontend; no need for bidirectional
- **SQLite** — zero-config, swap to PostgreSQL by changing `DATABASE_URL` in config
- **10-node graph topology** — 7 parallel domain agents (fan-out) → risk_assessment (fan-in) → recommendation → communication (sequential)
- **Deterministic risk** — all risk score aggregation, recommendation, and communication channel logic is deterministic (no LLM calls) so results are predictable
- **LLM-only sub-graphs** — the 7 domain agents + communication use LLM calls via `llm()` factory (Groq fallback chain); all others are purely deterministic

## LLM config

Keys in `.env`:
```
GOOGLE_API_KEY=...
GROQ_API_KEY=...
```

The `llm()` factory (in `graph/llm.py`) tries Groq first, falls back to Gemini.

## SMS/email dispatch TODOs

In `backend/services/agent_service.py:128-134`:
```python
# TODO: Dispatch SMS via backend SMS gateway (e.g., Twilio, Africastalking)
#       - If db_claim.send_sms and db_claim.sms_body:
#           dispatch_sms(phone=db_claim.customer_phone, body=db_claim.sms_body)
#
# TODO: Dispatch email via backend email gateway (e.g., SMTP, SendGrid)
#       - If db_claim.send_email and db_claim.email_body:
#           dispatch_email(to=db_claim.customer_email,
#                          subject=db_claim.email_subject,
#                          body=db_claim.email_body)
```

## Tests

```bash
/home/mokuaxv/at/bimasential/.venv/bin/python3 \
  /home/mokuaxv/at/bimasential/graph/notebooks/test_e2e.py
```
Runs 30+ deterministic assertions — graph structure, risk aggregation, recommendation rules, communication templates. No API keys needed.

## Build frontend for production

```bash
cd /home/mokuaxv/at/bimasential/frontend && npm run build
```
Output goes to `frontend/dist/`. Mount via FastAPI `StaticFiles` when ready to deploy as a single service.
