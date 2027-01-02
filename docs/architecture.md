# System Architecture — Influencer Budget Copilot

**Stack:** React + Vite + TypeScript (Vercel) → FastAPI + Python + Pydantic (Render) → scikit-learn / SciPy / Pandas (`src/`).  
**No database, authentication, payments, Instagram API, or scraping.** Workflow state persists client-side in the browser.

## High-Level Flow

```mermaid
flowchart LR
  User["User (Browser)"] --> FE["React + Vite + TS<br/>(frontend/, Vercel)"]
  FE -->|"JSON over HTTPS (native fetch)<br/>CORS-protected"| API["FastAPI + Uvicorn + Pydantic<br/>(app/, Render)"]
  API --> Core["ML, Ranking, Optimization,<br/>Staged Investment & Reallocation<br/>(src/)"]
  Core --> Data["Synthetic Dataset<br/>(data/influencers.csv)"]
  Core --> Model["Serialized ML Artifact<br/>(models/)"]
```

## Directory Layout

| Path | Purpose | Owner |
|---|---|---|
| `frontend/` | React 19 + Vite + TypeScript + Tailwind CSS v4 + shadcn/ui + Motion + React Router + Recharts + Lucide React | Driti (`drititotla-ui`) |
| `frontend/src/components/` | Reusable layout, disclosure banners, charts, and `ui/` shadcn primitives | Driti |
| `frontend/src/pages/` | Workflow pages (Campaign Brief, Recommendations, Budget Plan, Staged Investment, Performance & Reallocation) | Driti |
| `frontend/src/services/` | Typed native `fetch` API client + temporary fixture adapter (swapped out at integration) | Driti |
| `frontend/src/hooks/` | State/context persistence (`localStorage`) and helper hooks | Driti |
| `frontend/src/types/` | TypeScript types mirroring `docs/api_contract.md` | Driti |
| `app/` | FastAPI entry point (`main.py`), `routers/`, `schemas/` (Pydantic), `services/`, `core/` (config & CORS) | Pritika (`mailtopritika-ux`) |
| `src/` | Pure reusable Python logic: validation, EDA, preprocessing, ML training/evaluation/inference, recommendations, SciPy optimizer, adaptive staged investment (~20/30/50 baseline), KPI evaluation, reallocation | Pritika |
| `data/` | Existing synthetic dataset `data/influencers.csv` (submitted via PR; not regenerated) | Pritika |
| `models/` | Serialized scikit-learn pipeline and evaluation metrics JSON | Pritika |
| `tests/` | `pytest` unit, edge-case, and `httpx`/FastAPI integration tests | Shared (`mailtopritika-ux` backend/API, `drititotla-ui` E2E) |
| `docs/` | API contract (`api_contract.md`), architecture (`architecture.md`), dataset/EDA/model docs, screenshots | Shared |

## Core Product Workflow

1. **Campaign creation** (`frontend/` form → validated brief)
2. **ML predictions & recommendations** (`POST /api/campaigns/analyze`)
3. **Constrained budget optimization & adaptive staged plan** (`POST /api/campaigns/optimize` — ~20% Test, 30% Expansion, 50% Scaling baseline adjusted by evidence, variance, and risk tolerance)
4. **Actual or simulated performance entry** (clearly labeled simulated when demo values are used)
5. **Predicted-vs-actual evaluation & stage gate** (`POST /api/performance/evaluate`)
6. **Evidence-based reallocation of remaining unspent funds** (`POST /api/budgets/reallocate`)

## Environment Variables

| Scope | Variable | Example | Purpose |
|---|---|---|---|
| Backend (`.env` / Render) | `ALLOWED_ORIGINS` | `http://localhost:5173,https://<app>.vercel.app` | Comma-separated CORS allowlist |
| Backend (`.env` / Render) | `DATA_PATH` | `data/influencers.csv` | Path to synthetic influencer dataset |
| Backend (`.env` / Render) | `MODEL_PATH` | `models/roi_model.joblib` | Path to serialized ML pipeline |
| Frontend (`frontend/.env` / Vercel) | `VITE_API_BASE_URL` | `http://localhost:8000` | Base URL for FastAPI backend |

## Deployment Targets

- **Backend (Render):** Python Web Service installing `requirements.txt`, starting with `uvicorn app.main:app --host 0.0.0.0 --port $PORT`, health check `/api/health`.
- **Frontend (Vercel):** Root directory `frontend/`, build command `npm run build`, output directory `dist`, SPA rewrite configured in `frontend/vercel.json`.

## Disclaimers & Guardrails

- Dataset records, ML predictions, and simulated demo results are synthetic/simulated and labeled honestly across API responses and UI views.
- Predictions are estimates — never presented as guaranteed outcomes.
- Hard budget invariants (`allocated + reserve <= total_budget`; spent funds frozen during reallocation) are enforced in backend logic and verified by tests.
