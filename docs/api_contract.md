# API Contract — Influencer Budget Copilot

Shared REST contract between the **React + TypeScript frontend** (`frontend/`) and the **FastAPI backend** (`backend/`).

All endpoints are prefixed with `/api`, exchange JSON, use Pydantic validation, and require no database or authentication.

> **Honest Data Disclosure:** Every analytical response must include `"is_synthetic": true`. Performance responses must additionally include `"is_simulated"` to identify whether submitted performance entries are simulated. Predictions are estimates based on synthetic data and are not guaranteed real-world outcomes.

---

## Common Conventions

- **Base URL:** `VITE_API_BASE_URL` (local default: `http://localhost:8000`).
- **CORS:** Controlled through the backend `ALLOWED_ORIGINS` environment variable. Accept comma-separated origins, including local development and the deployed frontend URL.
- **Content type:** Requests and responses use `application/json`.
- **Currency:** All monetary values are INR and represented as plain JSON numbers.
- **Numeric values:** Numeric fields must be sent as JSON numbers, not formatted strings.
- **Rates:** Rates and percentages are represented as decimals unless explicitly suffixed `_pct`. For example, `0.045` represents 4.5%.
- **IDs:** Influencer identifiers are strings, e.g. `"INF-014"`.
- **Optional fields:** Backend defaults apply when optional request fields are omitted. Defaults marked as proposed below require agreement between both owners before implementation.
- **Validation:** Invalid request bodies return HTTP `422`.

### Standard Error Envelope

All `4xx` and `5xx` responses should follow this structure:

```json
{
  "error": {
    "code": "INFEASIBLE_BUDGET",
    "message": "Total budget is below the minimum spend required for selected constraints.",
    "details": {
      "min_required": 1500,
      "available_budget": 800
    }
  }
}
```

Recommended error codes:

| Code | HTTP status | Meaning |
|---|---:|---|
| `VALIDATION_ERROR` | 422 | Invalid request fields |
| `MODEL_UNAVAILABLE` | 503 | ML model unavailable |
| `DATASET_UNAVAILABLE` | 503 | Dataset unavailable |
| `NO_ELIGIBLE_INFLUENCERS` | 422 | No creators satisfy campaign constraints |
| `INFEASIBLE_BUDGET` | 422 | Budget cannot satisfy allocation constraints |
| `INTERNAL_ERROR` | 500 | Unexpected server error |

---

## 1. Health Check — `GET /api/health`

**Owner:** Pritika (`mailtopritika-ux`)

**Purpose:** Check backend readiness, dataset availability and model availability.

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

### Field descriptions

- `status`: Backend health status.
- `dataset_loaded`: Whether the influencer dataset is available.
- `model_loaded`: Whether the required prediction model is available.
- `influencer_count`: Number of available influencer records.
- `is_synthetic`: Confirms that the data is synthetic.

The endpoint should return an appropriate unsuccessful HTTP status if the service cannot satisfy its readiness requirements.

---

## 2. Campaign Analysis — `POST /api/campaigns/analyze`

**Owner:** Pritika (`mailtopritika-ux`)

**Purpose:** Validate campaign requirements, apply creator filters, run ML predictions, rank eligible influencers and generate human-readable recommendation explanations.

### Request (`200 OK` on successful processing)

```json
{
  "campaign_name": "Summer Skincare Launch",
  "campaign_category": "skincare",
  "total_budget": 25000,
  "goal": "awareness",
  "audience_age_min": 18,
  "audience_age_max": 28,
  "audience_location": "Delhi",
  "preferred_platform": "instagram",
  "target_niches": [
    "beauty",
    "skincare"
  ],
  "duration_weeks": 6,
  "tier_preferences": [
    "micro",
    "mid"
  ],
  "min_engagement_rate": 0.02,
  "risk_tolerance": "medium",
  "max_influencers": 8,
  "min_per_influencer": 500,
  "max_per_influencer": 8000
}
```

### Frontend-to-API Field Mapping

The frontend collects the following fields in `CampaignFormValues`. They must be converted and mapped to the corresponding API names before submission.

| Frontend field | API field | API type |
|---|---|---|
| `campaignName` | `campaign_name` | string |
| `campaignCategory` | `campaign_category` | string |
| `objective` | `goal` | string |
| `totalBudgetInr` | `total_budget` | number |
| `audienceAgeMin` | `audience_age_min` | integer |
| `audienceAgeMax` | `audience_age_max` | integer |
| `audienceLocation` | `audience_location` | string |
| `preferredPlatform` | `preferred_platform` | string |
| `creatorCategories` | `target_niches` | string array |
| `durationWeeks` | `duration_weeks` | integer |

**Important:** Frontend form values for budget, audience ages and duration are strings. The frontend must convert them to numeric JSON values before making the API request.

### Backend-only Recommendation Settings

The following fields are not directly collected by the current campaign form. They are optional API fields.

| Field | Type | Proposed default |
|---|---|---|
| `tier_preferences` | string array | `["micro", "mid", "macro"]` |
| `min_engagement_rate` | number | `0.02` |
| `risk_tolerance` | string | `"medium"` |
| `max_influencers` | integer | `8` |
| `min_per_influencer` | number | `500` |
| `max_per_influencer` | number | `8000` |

**Default status:** These are proposed defaults for initial implementation, not confirmed backend behaviour. Driti and Pritika must agree on them before implementation. The backend must apply the agreed defaults consistently when optional fields are omitted.

### Validation Rules

- `campaign_name`: Must not be empty.
- `campaign_category`: Must not be empty.
- `total_budget`: Must be greater than zero.
- `goal`: Must be one of `awareness`, `engagement`, or `conversions`.
- `audience_age_min` and `audience_age_max`: Must be valid positive integers, with minimum age not exceeding maximum age.
- `audience_location`: Must not be empty.
- `preferred_platform`: Must be one of `instagram`, `youtube`, `linkedin`, or `multi_platform`.
- `target_niches`: Must contain at least one creator category.
- `duration_weeks`: Must be an integer greater than or equal to 1.
- `tier_preferences`: If provided, must contain supported creator tiers.
- `min_engagement_rate`: If provided, must be between 0 and 1.
- `risk_tolerance`: Must be one of `low`, `medium`, or `high`.
- `max_influencers`: Must be at least 1.
- `min_per_influencer` and `max_per_influencer`: Must satisfy `0 <= min_per_influencer <= max_per_influencer <= total_budget`.

### Response (`200 OK`)

```json
{
  "is_synthetic": true,
  "disclaimer": "Predictions are estimates derived from synthetic data and are not guaranteed outcomes.",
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
      "followers": 48000,
      "estimated_cost": 1800,
      "engagement_rate": 0.052,
      "predicted_reach": 31000,
      "predicted_engagements": 1612,
      "predicted_conversions": 84,
      "predicted_roi": 2.35,
      "rank": 1,
      "composite_score": 0.87,
      "sub_scores": {
        "roi_fit": 0.91,
        "engagement_fit": 0.84,
        "cost_efficiency": 0.88,
        "risk_score": 0.80
      },
      "explanations": [
        "High predicted ROI relative to estimated collaboration cost.",
        "Strong skincare niche alignment and above-median engagement rate."
      ]
    }
  ]
}
```

All recommendation values above are illustrative examples.

---

## 3. Budget Optimization & Staged Investment — `POST /api/campaigns/optimize`

**Owner:** Pritika (`mailtopritika-ux`)

**Purpose:** Optimize influencer budget allocation using constrained optimization and generate a three-stage investment plan.

The baseline allocation is approximately:

- Test: 20%
- Expansion: 30%
- Scaling: 50%

The actual stage distribution may be adjusted according to prediction confidence, creator-pool diversity, risk tolerance and optimization constraints. The baseline is not a guaranteed fixed split.

### Request

```json
{
  "campaign": {
    "campaign_name": "Summer Skincare Launch",
    "campaign_category": "skincare",
    "total_budget": 25000,
    "goal": "awareness",
    "audience_age_min": 18,
    "audience_age_max": 28,
    "audience_location": "Delhi",
    "preferred_platform": "instagram",
    "target_niches": [
      "beauty",
      "skincare"
    ],
    "duration_weeks": 6,
    "tier_preferences": [
      "micro",
      "mid"
    ],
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

The `campaign` object must follow the exact same schema, validation rules and optional-field defaults as `/api/campaigns/analyze`.

`selected_influencer_ids` is optional.

- If supplied, optimization should use the specified eligible influencers.
- If omitted or empty, optimization should use the top eligible candidates from campaign analysis.
- Invalid or ineligible influencer IDs must be handled with a clear validation error.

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
        "rationale": "Scales validated Stage 1 performers while preserving upside reserve.",
        "gate_criteria": "Sustained efficiency with >= 70% of Stage 1 KPI benchmark.",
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
        "rationale": "Commits remaining capital to proven high-return creators.",
        "gate_criteria": "Confirmed Stage 2 KPIs and remaining budget check.",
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

### Optimization Invariants

- `total_allocated + unallocated_reserve <= total_budget` (tolerance <= `0.01`).
- The sum of all stage budgets must equal `total_allocated` within rounding tolerance.
- No influencer allocation may violate the agreed minimum and maximum allocation constraints.
- All stage allocations must refer to eligible selected influencers.
- The optimizer must not allocate more than the available campaign budget.

---

## 4. Performance Evaluation — `POST /api/performance/evaluate`

**Owner:** Pritika (`mailtopritika-ux`)

**Purpose:** Evaluate observed or simulated performance for a completed investment stage, calculate predicted-versus-actual KPIs, track cumulative expenditure and determine whether the next stage should advance, hold or pause.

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

### Request Validation

- `stage` must identify a valid investment stage.
- `total_budget` must be greater than zero.
- `prior_cumulative_spent` must be non-negative and must not exceed `total_budget`.
- `is_simulated` must be a boolean.
- `entries` must contain at least one performance entry.
- `actual_spend`, `planned_spend`, impressions, engagements, conversions and revenue must be non-negative.
- Engagements must not exceed impressions.
- All submitted influencer IDs must correspond to known campaign influencers.
- Cumulative expenditure must not exceed the total campaign budget.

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

### Performance Calculation Conventions

- Engagement rate = engagements / impressions.
- CPM = actual spend / impressions * 1000.
- Conversion rate = conversions / engagements.
- CPA = actual spend / conversions.
- Actual ROI = revenue / actual spend.
- ROI variance = actual ROI - predicted ROI.
- Engagement variance = actual engagement rate - predicted engagement rate.
- Spend utilization = actual spend / planned spend.

For zero denominators, return a safe `null` or `0.0` as appropriate. Never return `NaN` or `Infinity`.

### Stage Decision

`stage_decision` must be one of:

- `advance`
- `hold`
- `pause`

The backend must evaluate the stage against the agreed KPI gate criteria. A decision should include an explanatory rationale.

### Budget Invariant

`cumulative_spent = prior_cumulative_spent + sum(entries.actual_spend)`.

`cumulative_spent + remaining_budget = total_budget`.

---

## 5. Budget Reallocation — `POST /api/budgets/reallocate`

**Owner:** Pritika (`mailtopritika-ux`)

**Purpose:** Re-optimize only remaining unspent funds after a performance evaluation. Shift allocations toward validated performers while preserving already-spent funds and campaign budget constraints.

### Request

```json
{
  "total_budget": 25000,
  "cumulative_spent": 5200,
  "risk_tolerance": "medium",
  "current_allocations": [
    {
      "influencer_id": "INF-014",
      "remaining_allocation": 4800,
      "prior_expected_roi": 2.35
    }
  ],
  "evaluations": [
    {
      "influencer_id": "INF-014",
      "actual_roi": 2.73,
      "engagement_rate": 0.0579,
      "decision": "advance"
    }
  ],
  "min_per_influencer": 0,
  "max_per_influencer": 12000
}
```

### Request Validation

- `total_budget` must be greater than zero.
- `cumulative_spent` must be non-negative and not exceed `total_budget`.
- `risk_tolerance` must be one of `low`, `medium`, or `high`.
- `current_allocations` and `evaluations` must contain valid influencer IDs.
- Allocation limits must be non-negative and internally consistent.
- Reallocation must operate only on unspent funds.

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
  "summary": "Shifted INR 1,600 from underperforming creators to validated performers while keeping spent funds locked.",
  "disclaimer": "Reallocation uses observed/simulated stage inputs and synthetic model priors; outcomes are not guaranteed."
}
```

### Reallocation Invariants

- `remaining_budget = total_budget - cumulative_spent`.
- `reallocated_total + unallocated_reserve = remaining_budget` within rounding tolerance.
- `cumulative_spent + reallocated_total + unallocated_reserve <= total_budget`.
- Previously spent funds must never be included in the reallocation pool.
- Allocation changes must respect the agreed per-influencer limits.

---

## Frontend Integration Conventions

The frontend is responsible for:

1. Collecting campaign details through the React campaign form.
2. Converting numeric string values to the correct JSON numeric types.
3. Mapping camelCase form fields to snake_case API fields.
4. Sending requests to the configured `VITE_API_BASE_URL`.
5. Handling loading, success and error states.
6. Displaying synthetic-data disclosures wherever analytical outputs are presented.
7. Avoiding presentation of model estimates as guaranteed results.

The backend is responsible for:

1. Validating incoming request schemas through Pydantic.
2. Applying agreed defaults for optional recommendation settings.
3. Running the prediction, ranking and optimization logic.
4. Returning consistent response structures.
5. Handling errors through the standard error envelope.
6. Including synthetic-data disclosures in analytical responses.

---

## Ownership Summary

| Layer | Owner |
|---|---|
| `docs/api_contract.md` | Joint (`drititotla-ui` and `mailtopritika-ux`) |
| FastAPI application, routers, Pydantic schemas and CORS | Pritika (`mailtopritika-ux`) |
| Dataset, preprocessing, ML models and prediction logic | Pritika (`mailtopritika-ux`) |
| Optimization, performance evaluation and reallocation logic | Pritika (`mailtopritika-ux`) |
| Backend API tests | Pritika (`mailtopritika-ux`) |
| React fetch client, TypeScript types and application state | Driti (`drititotla-ui`) |
| Frontend pages, components and Recharts visualizations | Driti (`drititotla-ui`) |
| Frontend tests | Driti (`drititotla-ui`) |
| Full-stack integration and end-to-end verification | Joint (accountable lead: `drititotla-ui`) |

---

## Contract Change Policy

- Changes to request or response schemas must be communicated to both owners.
- Frontend and backend implementations must follow the same agreed schema.
- Changes to defaults, validation rules, KPI thresholds or optimization constraints require joint agreement.
- Example response values are illustrative and must not be treated as expected model performance.
- The contract must be updated whenever an agreed API change is introduced.