# API Contract — Influencer Budget Copilot

Shared REST contract between the **React + TypeScript frontend** (`frontend/`) and the **FastAPI backend** (`app/`).  
All endpoints are prefixed with `/api`, exchange JSON, use Pydantic validation, and require **no database or authentication**.

> **Honest Data Disclosure:** Every analytical response must include `"is_synthetic": true` (and `"is_simulated"` where performance entries are involved). Predictions are model estimates on synthetic data — never guaranteed real-world outcomes.

---

## Common Conventions

- **Base URL (env):** `VITE_API_BASE_URL` (local default: `http://localhost:8000`)
- **CORS:** Controlled via backend `ALLOWED_ORIGINS` env var (comma-separated origins, e.g. `http://localhost:5173` and the Vercel production URL).
- **Currency & numbers:** Numeric values are plain JSON numbers (no formatted strings). Percentages/rates are decimals (e.g., `0.045` = `4.5%`) unless suffixed `_pct`.
- **Standard error envelope (`4xx` / `5xx`):**

```json
{
  "error": {
    "code": "INFEASIBLE_BUDGET",
    "message": "Total budget is below the minimum spend required for selected constraints.",
    "details": { "min_required": 1500, "available_budget": 800 }
  }
}
```

Recommended error codes: `VALIDATION_ERROR` (`422`), `MODEL_UNAVAILABLE` (`503`), `DATASET_UNAVAILABLE` (`503`), `NO_ELIGIBLE_INFLUENCERS` (`422`), `INFEASIBLE_BUDGET` (`422`), `INTERNAL_ERROR` (`500`).

---

## 1. Health Check — `GET /api/health`

**Owner:** Pritika (`mailtopritika-ux`)  
**Purpose:** Readiness probe for Render, local dev checks, and frontend startup banner.

### Response (`200 OK`)
```json
{
  "status": "ok",
  "dataset_loaded": true,
  "model_loaded": true,
  "influencer_count": 200,
  "is_synthetic": true,
  "disclaimer": "Dataset and ML estimates are synthetic; not live Instagram data."
}
```

---

## 2. Campaign Analysis — `POST /api/campaigns/analyze`

**Owner:** Pritika (`mailtopritika-ux`)  
**Purpose:** Validate a campaign brief, run ML predictions, filter eligible influencers, rank candidates, and generate human-readable explanations.

### Request
```json
{
  "campaign_name": "Summer Skincare Launch",
  "total_budget": 25000,
  "goal": "roi",
  "target_niches": ["beauty", "skincare"],
  "tier_preferences": ["micro", "mid"],
  "min_engagement_rate": 0.02,
  "duration_weeks": 6,
  "risk_tolerance": "medium",
  "max_influencers": 8,
  "min_per_influencer": 500,
  "max_per_influencer": 8000
}
```
Validation rules: `total_budget > 0`, `goal` ∈ `["awareness", "engagement", "conversions", "roi"]`, `risk_tolerance` ∈ `["low", "medium", "high"]`, `target_niches` non-empty, `0 <= min_per_influencer <= max_per_influencer <= total_budget`, `duration_weeks >= 1`.

### Response (`200 OK`)
```json
{
  "is_synthetic": true,
  "disclaimer": "Predictions are estimates derived from synthetic data and are not guaranteed outcomes.",
  "filter_summary": {
    "total_candidates": 200,
    "eligible_count": 42,
    "removed_by_rule": { "niche": 118, "tier": 20, "engagement": 12, "budget": 8 }
  },
  "recommendations": [
    {
      "influencer_id": "INF-014",
      "name": "Sample Creator",
      "niche": "skincare",
      "tier": "micro",
      "followers": 48000,
      "estimated_cost": 1800,
      "engagement_rate": 0.052,
      "predicted_reach": 31000,
      "predicted_engagements": 1612,
      "predicted_conversions": 84,
      "predicted_roi": 2.35,
      "rank": 1,
      "composite_score": 0.87,
      "sub_scores": { "roi_fit": 0.91, "engagement_fit": 0.84, "cost_efficiency": 0.88, "risk_score": 0.80 },
      "explanations": [
        "High predicted ROI relative to estimated collaboration cost.",
        "Strong skincare niche alignment and above-median engagement rate."
      ]
    }
  ]
}
```

---

## 3. Budget Optimization & Staged Plan — `POST /api/campaigns/optimize`

**Owner:** Pritika (`mailtopritika-ux`)  
**Purpose:** Solve constrained budget allocation via SciPy and generate the adaptive three-stage investment plan (**~20% Test, 30% Expansion, 50% Scaling** baseline, adjusted dynamically by prediction confidence, pool diversity, and risk tolerance).

### Request
```json
{
  "campaign": { "...same schema as /api/campaigns/analyze..." },
  "selected_influencer_ids": ["INF-014", "INF-022", "INF-041"]
}
```
*(If `selected_influencer_ids` is omitted or empty, optimize across the top eligible ranked candidates.)*

### Response (`200 OK`)
```json
{
  "is_synthetic": true,
  "solver_status": "optimal",
  "constraints_passed": true,
  "total_budget": 25000,
  "total_allocated": 24500,
  "unallocated_reserve": 500,
  "expected_total_return": 53200,
  "allocations": [
    {
      "influencer_id": "INF-014",
      "allocated_budget": 6200,
      "share_of_budget": 0.248,
      "expected_return": 14570,
      "expected_roi": 2.35
    }
  ],
  "staged_plan": {
    "baseline_split_note": "~20% Test / 30% Expansion / 50% Scaling baseline, adapted using risk tolerance and prediction confidence.",
    "stages": [
      {
        "stage": 1,
        "name": "Test",
        "budget": 5500,
        "share_of_allocated": 0.224,
        "rationale": "Elevated test tranche due to moderate prediction variance.",
        "gate_criteria": "Observed ROI >= 1.1x or engagement rate >= target threshold across funded creators.",
        "allocations": [{ "influencer_id": "INF-014", "budget": 1400 }]
      },
      {
        "stage": 2,
        "name": "Expansion",
        "budget": 7500,
        "share_of_allocated": 0.306,
        "rationale": "Scales validated Stage 1 performers while preserving upside reserve.",
        "gate_criteria": "Sustained efficiency with >= 70% of Stage 1 KPI benchmark.",
        "allocations": [{ "influencer_id": "INF-014", "budget": 1900 }]
      },
      {
        "stage": 3,
        "name": "Scaling",
        "budget": 11500,
        "share_of_allocated": 0.470,
        "rationale": "Commits remaining capital to proven high-return creators.",
        "gate_criteria": "Confirmed Stage 2 KPIs and remaining budget check.",
        "allocations": [{ "influencer_id": "INF-014", "budget": 2900 }]
      }
    ]
  },
  "disclaimer": "Allocations and expected returns are synthetic model estimates, not guaranteed outcomes."
}
```

Invariant: `total_allocated + unallocated_reserve <= total_budget` (tolerance ≤ `0.01`) and `sum(stages.budget) == total_allocated` (within rounding tolerance).

---

## 4. Performance Evaluation — `POST /api/performance/evaluate`

**Owner:** Pritika (`mailtopritika-ux`)  
**Purpose:** Record observed or simulated results for a completed stage, compute predicted-vs-actual KPIs, track cumulative spend & remaining funds, and emit the stage advancement gate decision (`advance` / `hold` / `pause`).

### Request
```json
{
  "stage": 1,
  "total_budget": 25000,
  "prior_cumulative_spent": 0,
  "is_simulated": true,
  "entries": [
    {
      "influencer_id": "INF-014",
      "planned_spend": 1400,
      "actual_spend": 1350,
      "impressions": 29000,
      "engagements": 1680,
      "conversions": 92,
      "revenue": 3680,
      "predicted_engagement_rate": 0.052,
      "predicted_roi": 2.35
    }
  ]
}
```

### Response (`200 OK`)
```json
{
  "stage": 1,
  "is_simulated": true,
  "is_synthetic": true,
  "cumulative_spent": 1350,
  "remaining_budget": 23650,
  "stage_decision": "advance",
  "stage_rationale": "Aggregate stage ROI and engagement exceeded Stage 1 validation thresholds.",
  "influencer_evaluations": [
    {
      "influencer_id": "INF-014",
      "actual_spend": 1350,
      "spend_utilization": 0.964,
      "engagement_rate": 0.0579,
      "cpm": 46.55,
      "conversion_rate": 0.0548,
      "cpa": 14.67,
      "actual_roi": 2.73,
      "roi_variance": 0.38,
      "engagement_variance": 0.0059,
      "decision": "advance",
      "rationale": "Outperformed predicted ROI (+0.38x) and engagement rate (+0.59 pp)."
    }
  ]
}
```

Invariant: `cumulative_spent + remaining_budget == total_budget`. Zero denominators return safe `null` / `0.0` (never `NaN`/`Infinity`).

---

## 5. Budget Reallocation — `POST /api/budgets/reallocate`

**Owner:** Pritika (`mailtopritika-ux`)  
**Purpose:** Re-optimize **only remaining unspent funds** after evaluating a stage, shifting capital toward validated performers while preserving already-spent funds and hard budget caps.

### Request
```json
{
  "total_budget": 25000,
  "cumulative_spent": 5200,
  "risk_tolerance": "medium",
  "current_allocations": [
    { "influencer_id": "INF-014", "remaining_allocation": 4800, "prior_expected_roi": 2.35 }
  ],
  "evaluations": [
    { "influencer_id": "INF-014", "actual_roi": 2.73, "engagement_rate": 0.0579, "decision": "advance" }
  ],
  "min_per_influencer": 0,
  "max_per_influencer": 12000
}
```

### Response (`200 OK`)
```json
{
  "is_synthetic": true,
  "cumulative_spent": 5200,
  "remaining_budget": 19800,
  "reallocated_total": 19300,
  "unallocated_reserve": 500,
  "constraints_passed": true,
  "allocations": [
    {
      "influencer_id": "INF-014",
      "previous_remaining": 4800,
      "new_remaining": 6400,
      "delta": 1600,
      "rationale": "Increased share after Stage 1 ROI beat prediction."
    }
  ],
  "summary": "Shifted $1,600 from underperforming creators to validated performers while keeping spent funds locked.",
  "disclaimer": "Reallocation uses observed/simulated stage inputs and synthetic model priors; outcomes are not guaranteed."
}
```

Invariant: `cumulative_spent + reallocated_total + unallocated_reserve <= total_budget`.

---

## Ownership Summary

| Layer | Owner |
|---|---|
| `docs/api_contract.md` | Joint (`drititotla-ui` & `mailtopritika-ux`) |
| FastAPI routers, Pydantic schemas, CORS, `src/` ML/optimization/performance logic, backend API tests | Pritika (`mailtopritika-ux`) |
| React native `fetch` client, types, state, pages, Recharts visualizations, frontend tests | Driti (`drititotla-ui`) |
| Full-stack integration & end-to-end verification | Joint (accountable lead: `drititotla-ui`) |
