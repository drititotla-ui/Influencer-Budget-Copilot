# Shared API Contract

**Project:** Influencer Budget Copilot
**Backend root:** `backend/`
**Frontend:** React + TypeScript
**Backend:** Python + FastAPI
**Contract ownership:** Joint — Driti and Pritika

This document defines the shared frontend/backend API contract. Both implementations must follow the request fields, response structures, validation rules and metric conventions below.

All example influencer data, predictions, recommendations and performance results are synthetic and illustrative.

---

## 1. Common Conventions

### Base URL

Frontend environment variable:

`VITE_API_BASE_URL`

Local backend default:

`http://localhost:8000`

All endpoints use the `/api` prefix.

### Data conventions

- Monetary values are INR, represented as numbers.
- Rates and percentages are represented as decimal fractions.
- ROI is represented as a decimal fraction.
- Unavailable calculated metrics must be `null`, never `NaN` or `Infinity`.
- IDs are strings.
- Dates and timestamps, when introduced, must use ISO 8601.
- All responses must include synthetic-data disclosure where applicable.

### Error response

Use a consistent error structure:

```json
{
  "detail": {
    "code": "VALIDATION_ERROR",
    "message": "The supplied campaign data is invalid.",
    "fields": {
      "total_budget": "Budget must be greater than zero."
    }
  }
}
```

Expected HTTP statuses:

- `200`: Successful request.
- `400`: Invalid request or business-rule violation.
- `404`: Requested resource not found.
- `422`: Request schema validation failure.
- `500`: Unexpected server error.

---

## 2. Health Check

`GET /api/health`

### Response

```json
{
  "status": "ok",
  "service": "Influencer Budget Copilot API"
}
```

---

## 3. Campaign Analysis

`POST /api/campaigns/analyze`

**Owner:** Pritika

Purpose: Validate campaign requirements, filter eligible synthetic influencer candidates, rank recommendations and return predicted performance indicators.

### Request schema: CampaignRequest

```json
{
  "campaign_name": "Summer Skincare Launch",
  "campaign_category": "Beauty",
  "goal": "awareness",
  "total_budget": 25000,
  "audience_age_min": 18,
  "audience_age_max": 30,
  "audience_location": "Delhi",
  "preferred_platform": "instagram",
  "target_niches": ["beauty", "skincare"],
  "duration_weeks": 6,
  "tier_preferences": ["micro", "mid"],
  "min_engagement_rate": 0.02,
  "risk_tolerance": "medium",
  "max_influencers": 8,
  "min_per_influencer": 500,
  "max_per_influencer": 8000
}
```

### Supported values

`goal`:
- `awareness`
- `engagement`
- `conversions`

`preferred_platform`:
- `instagram`
- `youtube`
- `linkedin`
- `multi_platform`

`risk_tolerance`:
- `low`
- `medium`
- `high`

`tier_preferences`:
- `micro`
- `mid`
- `macro`

### Defaults and allocation constraints

Optional recommendation settings may use these defaults:

```python
max_per_influencer = min(8000, total_budget)
min_per_influencer = min(500, max_per_influencer)
max_influencers = 8
min_engagement_rate = 0.02
risk_tolerance = "medium"
```

All allocation limits must be validated against the total campaign budget.

### Validation

- Campaign name and category must be non-empty.
- Budget must be greater than zero.
- Goal and platform must use supported values.
- Audience age values must be whole numbers between 13 and 80.
- Minimum audience age must not exceed maximum audience age.
- Audience location must be non-empty.
- Target niches must contain at least one valid value.
- Duration must be a whole number between 1 and 52 weeks.
- Allocation minimum must not exceed allocation maximum.

### Response

```json
{
  "is_synthetic": true,
  "disclaimer": "Predictions are illustrative estimates derived from synthetic data and are not guaranteed outcomes.",
  "filter_summary": {
    "total_candidates": 200,
    "eligible_count": 42,
    "removed_by_rule": {
      "niche": 118,
      "tier": 20,
      "engagement": 12,
      "budget": 8
    }
  },
  "recommendations": [
    {
      "influencer_id": "INF-014",
      "name": "Sample Creator",
      "niche": "skincare",
      "tier": "micro",
      "platform": "instagram",
      "followers": 48000,
      "estimated_cost": 1800,
      "engagement_rate": 0.052,
      "predicted_reach": 31000,
      "predicted_engagements": 1612,
      "predicted_conversions": 84,
      "predicted_gross_revenue": 4230,
      "predicted_roi": 1.35,
      "rank": 1,
      "composite_score": 0.87,
      "sub_scores": {
        "roi_fit": 0.91,
        "engagement_fit": 0.84,
        "cost_efficiency": 0.88,
        "risk_score": 0.80
      },
      "explanations": [
        "Strong skincare niche alignment and above-median engagement rate.",
        "Favourable predicted ROI relative to estimated collaboration cost."
      ]
    }
  ]
}
```

Predicted ROI convention:

```text
predicted_roi =
(predicted_gross_revenue - estimated_cost) / estimated_cost
```

Predicted gross revenue represents revenue, not profit.

---

## 4. Budget Optimization and Staged Investment

`POST /api/campaigns/optimize`

**Owner:** Pritika

Purpose: Optimize influencer budget allocation and generate an adaptive three-stage investment plan.

The `campaign` object must use the same `CampaignRequest` schema and validation rules as `/api/campaigns/analyze`.

### Request

```json
{
  "campaign": {
    "campaign_name": "Summer Skincare Launch",
    "campaign_category": "Beauty",
    "goal": "awareness",
    "total_budget": 25000,
    "audience_age_min": 18,
    "audience_age_max": 30,
    "audience_location": "Delhi",
    "preferred_platform": "instagram",
    "target_niches": ["beauty", "skincare"],
    "duration_weeks": 6,
    "tier_preferences": ["micro", "mid"],
    "min_engagement_rate": 0.02,
    "risk_tolerance": "medium",
    "max_influencers": 8,
    "min_per_influencer": 500,
    "max_per_influencer": 8000
  },
  "selected_influencer_ids": [
    "INF-014",
    "INF-022",
    "INF-041"
  ]
}
```

If `selected_influencer_ids` is omitted or empty, optimization uses eligible ranked candidates.

### Stage distribution

Baseline allocation:

- Stage 1: approximately 20% — Test.
- Stage 2: approximately 30% — Expansion.
- Stage 3: approximately 50% — Scaling.

The distribution can adapt to prediction confidence, candidate diversity, remaining budget and risk tolerance. These percentages are not mandatory fixed allocations.

### Response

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
      "expected_roi": 1.35
    }
  ],
  "staged_plan": {
    "baseline_split_note": "Approximately 20% Test, 30% Expansion and 50% Scaling, adapted to prediction confidence and risk.",
    "stages": [
      {
        "stage": 1,
        "name": "Test",
        "budget": 5500,
        "share_of_allocated": 0.224,
        "rationale": "Initial investment to evaluate creator performance.",
        "gate_criteria": "Review observed ROI and engagement against agreed targets.",
        "allocations": [
          {
            "influencer_id": "INF-014",
            "budget": 1400
          }
        ]
      },
      {
        "stage": 2,
        "name": "Expansion",
        "budget": 7500,
        "share_of_allocated": 0.306,
        "rationale": "Expand investment in creators meeting first-stage criteria.",
        "gate_criteria": "Review sustained performance against agreed KPIs.",
        "allocations": [
          {
            "influencer_id": "INF-014",
            "budget": 1900
          }
        ]
      },
      {
        "stage": 3,
        "name": "Scaling",
        "budget": 11500,
        "share_of_allocated": 0.470,
        "rationale": "Allocate remaining investment according to validated performance and available funds.",
        "gate_criteria": "Review Stage 2 results and remaining budget.",
        "allocations": [
          {
            "influencer_id": "INF-014",
            "budget": 2900
          }
        ]
      }
    ]
  },
  "disclaimer": "Allocations and expected returns are synthetic model estimates, not guaranteed outcomes."
}
```

### Invariants

- `total_allocated + unallocated_reserve <= total_budget`.
- Sum of stage budgets must equal total allocated budget, within rounding tolerance.
- Individual influencer allocations must satisfy allocation limits.
- All stage allocations together must not exceed total allocated budget.
- Expected ROI uses the same conventional ROI definition:

```text
expected_roi =
(expected_return - allocated_budget) / allocated_budget
```

`expected_return` represents predicted gross revenue.

---

## 5. Performance Evaluation

`POST /api/performance/evaluate`

**Owner:** Pritika

Purpose: Compare observed or simulated performance against predicted KPIs and decide whether to advance, hold or pause the next investment stage.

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
      "predicted_roi": 1.35
    }
  ]
}
```

### Response

```json
{
  "stage": 1,
  "is_simulated": true,
  "is_synthetic": true,
  "cumulative_spent": 1350,
  "remaining_budget": 23650,
  "stage_decision": "advance",
  "stage_rationale": "Observed performance met the configured stage criteria.",
  "influencer_evaluations": [
    {
      "influencer_id": "INF-014",
      "actual_roi": 1.7259,
      "predicted_roi": 1.35,
      "roi_variance": 0.3759,
      "actual_engagement_rate": 0.0579,
      "engagement_variance": 0.0059,
      "decision": "advance",
      "rationale": "Observed ROI and engagement exceeded predictions."
    }
  ]
}
```

### Metric definitions

```text
engagement_rate = engagements / impressions

CPM = actual_spend / impressions * 1000

conversion_rate = conversions / engagements

CPA = actual_spend / conversions

ROI = (revenue - actual_spend) / actual_spend

ROI variance = actual ROI - predicted ROI

engagement variance =
actual engagement rate - predicted engagement rate

spend utilization = actual spend / planned spend
```

ROI is a decimal fraction. For example, `1.7259` represents approximately 172.59% ROI.

`revenue / spend` alone is ROAS, not ROI.

Zero denominators must return `null`.

### Invariants

- Cumulative spent equals prior cumulative spent plus current actual spend.
- Remaining budget equals total budget minus cumulative spent.
- Cumulative spent plus remaining budget equals total budget.
- Actual spend cannot exceed available campaign funds.
- Stage decisions must use documented, configurable performance criteria.

---

## 6. Budget Reallocation

`POST /api/budgets/reallocate`

**Owner:** Pritika

Purpose: Reallocate unspent campaign funds based on observed or simulated performance while preserving already-spent funds.

### Request

```json
{
  "total_budget": 25000,
  "cumulative_spent": 5200,
  "unallocated_reserve": 500,
  "prior_allocations": [
    {
      "influencer_id": "INF-014",
      "remaining_budget": 4800,
      "actual_roi": 1.7259,
      "predicted_roi": 1.35
    }
  ],
  "is_simulated": true
}
```

### Response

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
      "rationale": "Allocation increased following stronger observed performance."
    }
  ],
  "summary": "Remaining funds were redistributed while preserving already-spent funds.",
  "disclaimer": "Reallocation uses observed or simulated inputs and synthetic model estimates; outcomes are not guaranteed."
}
```

### Invariant

```text
cumulative_spent + reallocated_total + unallocated_reserve
<= total_budget
```

Already-spent funds must never be reallocated.

---

## 7. Dataset Compatibility Requirements

The frontend collects audience age, location, platform and creator niche information.

Before implementing filtering and recommendation behaviour, verify that the actual synthetic dataset and its data dictionary support:

| Campaign field | Required dataset support |
|---|---|
| Audience age | Age values or age-group information |
| Audience location | Geographic or audience-location information |
| Preferred platform | Platform identifiers or categories |
| Creator niche | Creator category or niche labels |

Do not claim dataset support without verification.

If a field is unavailable:

- Do not fabricate dataset values.
- Document the limitation.
- Agree on an explicit fallback.
- Separate request validation from model-supported filtering.
- Update the data dictionary and contract when compatibility is verified.

This verification is a required implementation dependency.

---

## 8. Ownership and Integration

| Responsibility | Owner |
|---|---|
| Shared API contract | Joint |
| FastAPI application, schemas and CORS | Pritika |
| Dataset, preprocessing and ML models | Pritika |
| Optimization, performance and reallocation logic | Pritika |
| Backend tests | Pritika |
| React fetch client and TypeScript types | Driti |
| Frontend pages, state and visualizations | Driti |
| Frontend tests | Driti |
| Full-stack integration and end-to-end verification | Joint, coordinated by Driti |

### Backend directory convention

The project-level backend directory is `backend/`.

The FastAPI application, routers, schemas, services and tests must be organized inside this directory. Internal package structure can be finalized during backend setup.

---

## 9. Contract Change Policy

- Changes to endpoint names, request fields, response fields or metric definitions require joint agreement.
- Frontend TypeScript types and backend Pydantic schemas must remain synchronized.
- Breaking changes must be documented and communicated before implementation.
- Synthetic data and simulated results must remain clearly disclosed.
- Predictions are estimates and must never be presented as guaranteed campaign outcomes.
