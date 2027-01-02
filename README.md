# Influencer Budget Copilot

Full-stack MVP helping marketing teams plan influencer campaigns with ML-estimated ROI predictions, constrained budget optimization, adaptive staged investment (~20% Test / 30% Expansion / 50% Scaling baseline), performance evaluation, and evidence-based reallocation of remaining funds.

> **Synthetic Data Disclosure:** This project uses an existing **synthetic** influencer dataset (`data/influencers.csv`) and supports **simulated** performance inputs for demonstration. ML predictions and ROI figures are estimates only — never guaranteed real-world outcomes.

## Core Workflow

```text
Campaign creation
  → ML predictions & influencer recommendations
  → Constrained budget optimization (SciPy)
  → Adaptive 3-stage investment (~20% Test · 30% Expansion · 50% Scaling)
  → Actual / simulated performance entry
  → Predicted-vs-actual evaluation & stage gate (Advance / Hold / Pause)
  → Evidence-based budget reallocation (remaining unspent funds only)
```

## Tech Stack

- **Frontend (`frontend/`, Vercel):** React 19, Vite, TypeScript, Tailwind CSS v4, shadcn/ui, Motion, React Router, Recharts, Lucide React (native `fetch`, no unnecessary dependencies).
- **Backend (`app/`, Render):** Python 3.12, FastAPI, Uvicorn, Pydantic, CORS.
- **ML & Optimization (`src/`):** Pandas, NumPy, scikit-learn, SciPy, joblib.
- **Testing:** `pytest` + `httpx` (backend/API), `vitest` + `tsc` (frontend).

**Explicitly excluded:** database, authentication, payments, Instagram API/scraping, mobile app, and chatbot.

## Repository Structure

```text
├── app/          # FastAPI entry point, routers, Pydantic schemas, services, config
├── src/          # Reusable ML, recommendation, optimization, staging, KPI & reallocation logic
├── frontend/     # React + Vite + TypeScript app (components, pages, services, hooks, types)
├── data/         # Existing synthetic dataset (data/influencers.csv submitted via PR)
├── models/       # Serialized scikit-learn pipeline & evaluation metrics
├── tests/        # pytest unit, API (httpx), edge-case & E2E tests
└── docs/         # API contract, architecture, dataset/EDA/model docs
```

Key references:
- [API Contract](docs/api_contract.md) — REST endpoints, Pydantic-aligned schemas, error codes, and invariants.
- [System Architecture](docs/architecture.md) — data flow, module ownership, and deployment design.

## Local Setup

### Backend (FastAPI)
```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux:        source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

### Frontend (React + Vite)
```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```
Local URLs: Frontend `http://localhost:5173` · Backend `http://localhost:8000` (OpenAPI docs at `/docs` once implemented).

### Environment Variables
See `.env.example` (backend: `ALLOWED_ORIGINS`, `DATA_PATH`, `MODEL_PATH`) and `frontend/.env.example` (frontend: `VITE_API_BASE_URL`).

## Testing
```bash
pytest                        # Backend, ML, optimization, API & E2E tests
cd frontend && npm test       # Frontend unit/validation checks
cd frontend && npm run build  # TypeScript check + production build
```

## Deployment Targets
- **Backend:** Render (`uvicorn app.main:app --host 0.0.0.0 --port $PORT`, health check `/api/health`).
- **Frontend:** Vercel (root directory `frontend/`, build `npm run build`, output `dist`, SPA rewrites via `frontend/vercel.json`).

## Team Roles & Collaboration Workflow

| Contributor | GitHub | Ownership |
|---|---|---|
| Driti Totla | `@drititotla-ui` | Repository owner, frontend (`frontend/`), integration, deployment coordination, final PR merges |
| Pritika | `@mailtopritika-ux` | Dataset (`data/influencers.csv`), ML & logic (`src/`), FastAPI backend (`app/`), backend/API tests |
| Shared | Both | API contract (`docs/api_contract.md`), full-stack integration, end-to-end testing |

- Work on feature branches named `<type>/<issue-number>-<slug>` and open PRs targeting `main` referencing `Closes #<issue-number>`.
- Keep PRs small and preserve individual commit authorship.
- No mandatory approval count is enforced; Driti reviews and performs final merges to `main`.
- Auto-merge is disabled. Target MVP deadline: **January 4, 2027**.
