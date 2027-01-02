# API Contract — Influencer Budget Copilot

**Status:** Proposed synchronization for PR #65 / Issue #3; frontend history handoff for Issue #16. Review jointly before merging.

Shared REST contract between the React + TypeScript frontend (`frontend/`) and the implemented FastAPI backend (`backend/`, with supporting Python modules at repository root). This document reflects the supplied `backend_openapi.json` (API version 1.0.0, OpenAPI 3.1.0), the passing API test outputs, and `api_active_plan_test.py`. The schema reference below is generated from that OpenAPI file, not from the previous draft contract. Runtime behaviors not represented in OpenAPI are identified separately.

> **Honest data disclosure:** Analytical results use synthetic data and predictions are estimates, not guarantees. Preserve `is_synthetic`, `is_simulated` where returned, and `disclaimer` in the UI. Simulated performance is not observed real-world performance.

## 1. Common conventions

- Local API base URL: `http://localhost:8000` (frontend configuration convention: `VITE_API_BASE_URL`). The test server uses `http://127.0.0.1:8000`.
- Start from the repository root: `python -m uvicorn backend.main:app --reload`. Interactive documentation: `/docs`; machine-readable specification: `/openapi.json`. The checked-in snapshot is `backend_openapi.json`.
- Business endpoints use `/api`; the root `GET /` is also exposed. POST requests and responses use JSON. Send `Content-Type: application/json`.
- Amounts are plain numbers in INR, not currency-formatted strings. Rates and ROI/ROAS are decimal ratios; multiply by 100 only for percentage display. `budget_utilization_pct` is a percentage field, not a decimal-rate field.
- `ROAS = gross revenue / spend`; `ROI = (gross revenue - spend) / spend`. Thus ROAS 2.35 corresponds to ROI 1.35 (135%). `predicted_gross_revenue` is the computed gross-revenue alias where exposed. Do not subtract spend twice. A zero denominator can produce `null`; render unavailable metrics as such, not as zero or infinity.
- Use actual API field names, including `influencer_name`, `category`, `promotion_cost`, `ranking_score`, `predicted_impressions`, `actual_*` and `evaluations`. Do not send the old draft's predicted KPI inputs or a client's evaluation response in place of performance entries.
- Request schemas with `additionalProperties: false` reject unknown keys. Read-only computed fields are response fields, not request inputs.
- The campaign workflow is stateless. It does not establish durable server-side history, authentication, or a tamper-proof audit trail. The frontend owns campaign state for replay; the supplied history is validated but is not independently authenticated or checked against persisted history.
- The prior contract specifies `ALLOWED_ORIGINS` for CORS. The supplied OpenAPI does not describe CORS configuration; confirm the actual backend configuration and allowed frontend origin during integration, rather than assuming the old document is authoritative.

### Error handling

The passing active-plan tests explicitly assert a runtime HTTP 422 response with `error.code == "VALIDATION_ERROR"` for missing context, an incorrect planned spend and an unauthorized influencer. The prior shared contract specifies an envelope of the form:

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Human-readable validation message",
    "details": {}
  }
}
```

The example message and details are illustrative, not a captured response. The generated OpenAPI still advertises FastAPI's `HTTPValidationError` (`detail` array) for 422; that is a known documentation discrepancy. Use the observed `error` envelope for tested validation failures and handle an unexpected `detail` or other non-2xx response defensively. The exact `message`, `details` shape and complete non-validation error catalogue have not been verified from this snapshot; do not hard-code the old draft's recommended codes as guaranteed runtime behavior.

## 2. Endpoint overview

| Method and path | Request | Success response |
|---|---|---|
| `GET /` | None | JSON; response shape unspecified in OpenAPI |
| `GET /api/health` | None | JSON; response shape unspecified in OpenAPI |
| `POST /api/campaigns/analyze` | [CampaignRequest](#campaignrequest) | [CampaignAnalysisResponse](#campaignanalysisresponse) |
| `POST /api/campaigns/optimize` | [OptimizationRequest](#optimizationrequest) | [OptimizationResponse](#optimizationresponse) |
| `POST /api/performance/evaluate` | [PerformanceRequest](#performancerequest) | [PerformanceResponse](#performanceresponse) |
| `POST /api/budgets/reallocate` | [ReallocationRequest](#reallocationrequest) | [ReallocationResponse](#reallocationresponse) |

All four POST endpoints document HTTP 200 and 422. Other runtime statuses may occur. See the error-handling note above.

### Health check

The current extended dataset was verified to contain 100 influencers; health tests passed. The OpenAPI does not specify the response properties for health or root. The previous contract listed `status`, `dataset_loaded`, `model_loaded`, `influencer_count`, `is_synthetic` and `disclaimer` for health; confirm these keys against a live response before defining a strict frontend type. Do not hard-code a count of 200 or assume the count will remain 100.

## 3. Campaign analysis

`POST /api/campaigns/analyze` accepts a campaign brief and returns `filter_summary` and ranked `recommendations`. The supported goals are `awareness`, `engagement`, and `conversions`; `roi` is a metric, not an accepted goal.

The current dataset contains platforms Instagram, YouTube and TikTok and tiers `nano`, `micro`, `mid`, `macro`. Category values verified from the dataset are Food, Lifestyle, Skincare, Fitness, Fashion, Beauty and Technology. `preferred_platform` accepts lowercase `instagram`, `youtube`, `tiktok`, `linkedin`, `multi_platform` according to the schema. LinkedIn has no current dataset coverage; do not present it as a populated option. `multi_platform` is a filter option, not a dataset platform. No platform or tier has been removed from the schema by this documentation change.

The following is an illustrative request (not a captured test payload):

```json
{
  "campaign_name": "Sample Kolkata campaign",
  "campaign_category": "Beauty",
  "total_budget": 50000,
  "goal": "engagement",
  "audience_age_min": 18,
  "audience_age_max": 35,
  "audience_location": "Kolkata",
  "preferred_platform": "multi_platform",
  "target_niches": [
    "Beauty",
    "Skincare"
  ],
  "duration_weeks": 6,
  "tier_preferences": [
    "nano",
    "micro",
    "mid",
    "macro"
  ],
  "min_engagement_rate": 0.02,
  "risk_tolerance": "medium",
  "max_influencers": 8,
  "min_per_influencer": 500,
  "max_per_influencer": 8000
}
```

Runtime validation supplements the JSON schema: keep minimum age <= maximum age and allocation limits ordered within total budget. For small budgets, the tested effective minimum default is `min(500, effective maximum)` and the omitted maximum defaults to `min(8000, total_budget)`. The OpenAPI displays a static minimum default of 500 and does not express this conditional logic. Use explicitly valid bounds or let the backend apply defaults. The schema does not publish a default for `tier_preferences`; supplying it explicitly avoids ambiguity.

See [CampaignRequest](#campaignrequest), [CampaignAnalysisResponse](#campaignanalysisresponse), [FilterSummary](#filtersummary) and [InfluencerRecommendation](#influencerrecommendation) for every field.

## 4. Budget optimization and initial staged plan

`POST /api/campaigns/optimize` accepts the original campaign under `campaign` and optional `selected_influencer_ids`. Use the empty array for automatic selection, as in the passing test. Preserve the original selection for subsequent replay. Example request construction (JavaScript):

```js
const optimizationRequest = {
  campaign: originalCampaign,
  selected_influencer_ids: []
};
```

Read totals and `allocations` from `OptimizationResponse`, and initialize the active plan from `response.staged_plan`. Save the initial plan separately for comparison and history. Stages are adaptive, not fixed percentages to be recomputed by the frontend. Use the returned `stages`, `stage`, `budget` and `allocations` rather than assuming every campaign has exactly three stages. Stage allocations use `budget`; top-level optimized/revised influencer allocations use `allocated_budget`.

Budget checks: `total_allocated + unallocated_reserve` should reconcile to `total_budget` and `sum(staged_plan.stages[].budget)` to `total_allocated` (allow 0.01 INR rounding tolerance in integration checks). Use the actual returned allocation rather than deriving spend from a baseline split.

See [OptimizationRequest](#optimizationrequest), [OptimizationResponse](#optimizationresponse), [OptimizedInfluencer](#optimizedinfluencer), [StagedPlanResponse](#stagedplanresponse), [InvestmentStage](#investmentstage) and [StageAllocation](#stageallocation).

## 5. Performance evaluation

`POST /api/performance/evaluate` accepts the current stage's original performance entries, campaign goal, total budget, previous cumulative spend, simulation flag, next-stage flag and `plan_context`.

A performance entry contains an ID and original planned spend from the **current active stage**, actual spend, actual impressions, actual engagements, actual conversions, actual revenue, and optional nullable actual views. The backend computes predicted and actual KPIs; do not send predicted ROI or predicted engagement rate as entry fields.

The `plan_context` field is required and non-null for all three stages. Stage 1 must submit an empty completed_stages history. Every performance submission is validated against the reconstructed active investment plan. It carries the original campaign, original selected influencer IDs, the previously completed stages (at most two), and `allow_repeat` (default true). History must contain the submitted entries for those earlier stages, not their evaluation responses.

`prior_cumulative_spent` must be the previous successful evaluation's cumulative spend, zero for stage 1. Derive `has_next_stage` from the current active plan, not a hard-coded assumption. Current entries must match the stage's assigned influencer IDs and planned budgets. The passing tests confirm that missing context, an altered planned budget and an unauthorized ID each yield HTTP 422 in both Stages 1 and 2. Backend replay also requires sequential history; do not advance past a hold/pause decision.

The response includes stage-level `predicted`, `actual`, `predicted_kpis`, `actual_kpis`, `goal_achievement`, spend totals, `stage_decision`, `rationale` and individual `evaluations`. ROI/ROAS and engagement variance are returned metrics, not fields to resubmit as original entries. Gate logic is goal-specific: awareness uses impressions, engagement uses engagements, conversions uses conversions. Use the returned decision rather than reconstructing gate thresholds in the UI.

See [PerformanceRequest](#performancerequest), [PerformancePlanContext](#performanceplancontext), [CompletedPerformanceStage](#completedperformancestage), [PerformanceEntry](#performanceentry), [PerformanceResponse](#performanceresponse), [IndividualEvaluation](#individualevaluation), [PerformanceMetrics](#performancemetrics) and [PerformanceKPIs](#performancekpis).

## 6. Budget reallocation and active investment plan

`POST /api/budgets/reallocate` accepts the original campaign, original influencer selection, all completed stages (one to three, including the stage just evaluated), and `allow_repeat`. It does not accept the old `current_allocations`, `evaluations`, `cumulative_spent` or top-level risk/budget fields as request substitutes. The backend reconstructs the plan from the supplied history, evaluates the stages and reallocates remaining funds.

The response includes `cumulative_spent`, `remaining_budget`, `reallocated_total`, `unallocated_reserve`, `allocations`, `stage_decision`, and the authoritative revised `active_plan`. Use `active_plan.stages` for subsequent evaluation and display. Keep original and prior plans separately; do not use them to determine future stage membership. Do not reconstruct revised stages from the flat allocation list. On hold/pause or when there are no remaining stages, do not advance automatically. In the tested hold/pause scenarios reallocated total is zero; in the tested completed campaign the active stages are empty.

`active_plan` includes `after_stage`, campaign goal and risk, total/cumulative/remaining budgets, future allocation and reserve, allocation constraints, revised stages, optional nullable uncertainty/confidence/concentration values, and disclosures. `active_plan.total_allocated` refers to future allocation, not lifetime spend. Use these financial identities for integration checks (0.01 INR tolerance). The active-plan test explicitly asserts the latter two and the reported results also reconcile the first:

- `cumulative_spent + remaining_budget = total_budget`
- `cumulative_spent + active_plan.total_allocated + active_plan.unallocated_reserve = total_budget`
- `sum(active_plan.stages[].budget) = active_plan.total_allocated`

See [ReallocationRequest](#reallocationrequest), [CompletedStage](#completedstage), [ReallocationResponse](#reallocationresponse), [RevisedAllocation](#revisedallocation), [ActiveInvestmentPlan](#activeinvestmentplan) and [ActivePlanConstraints](#activeplanconstraints).

## 7. Frontend state and replay protocol — Issue #16

Retain the following per campaign, with stable original inputs:

| State | Purpose |
|---|---|
| `originalCampaign` | Original complete campaign request; reuse for replay |
| `selectedInfluencerIds` | Original selection (empty array in the tested automatic-selection case) |
| `allowRepeat` | Consistent reallocation/replay setting (true in the tested case) |
| `initialPlan` | Initial optimization response's `staged_plan`, kept unchanged |
| `activePlan` | Initially `initialPlan`; subsequently latest reallocation response's `active_plan` |
| `completedStages` | Ordered raw submissions: `{ stage, is_simulated, entries }` for each completed stage |
| `cumulativeSpent` | Last successful evaluation's cumulative spend (initially zero) |
| Evaluation and reallocation history | For UI audit/display; not a substitute for raw entries |

The following JavaScript request-building example mirrors the successful `api_active_plan_test.py` workflow. Variables represent existing frontend state and user/simulator input, not hard-coded sample IDs or budgets. `apiPost` is a placeholder for the frontend's JSON POST helper that rejects non-success responses.

```js
// Initialize once after successful optimization.
const originalCampaign = structuredClone(campaign);
const selectedInfluencerIds = structuredClone(originalSelection ?? []);
const allowRepeat = true; // tested setting; preserve the chosen value
const initialPlan = structuredClone(optimizationResponse.staged_plan);
let activePlan = structuredClone(initialPlan);
let completedStages = [];
let cumulativeSpent = 0;

// For the next stage from activePlan.stages, construct entries using
// each allocated influencer's ID and stage allocation budget.
// actualMetricsById contains validated user-entered/simulated metrics.
const currentStage = activePlan.stages[0];
const stageNumber = currentStage.stage;
const entries = currentStage.allocations.map(allocation => {
  const actual = actualMetricsById[allocation.influencer_id];
  return {
    influencer_id: allocation.influencer_id,
    planned_spend: allocation.budget,
    actual_spend: actual.actual_spend,
    actual_views: actual.actual_views ?? null,
    actual_impressions: actual.actual_impressions,
    actual_engagements: actual.actual_engagements,
    actual_conversions: actual.actual_conversions,
    actual_revenue: actual.actual_revenue
  };
});

const performanceRequest = {
  stage: stageNumber,
  goal: originalCampaign.goal,
  total_budget: originalCampaign.total_budget,
  prior_cumulative_spent: cumulativeSpent,
  is_simulated: isSimulated,
  has_next_stage: activePlan.stages.some(s => s.stage > stageNumber),
  plan_context: {
    campaign: originalCampaign,
    selected_influencer_ids: selectedInfluencerIds,
    completed_stages: structuredClone(completedStages),
    allow_repeat: allowRepeat
  },
  entries: structuredClone(entries)
};
const evaluation = await apiPost('/api/performance/evaluate', performanceRequest);

// Save raw submitted entries exactly once, only after successful evaluation.
// The UI should also retain evaluation separately for display.
cumulativeSpent = evaluation.cumulative_spent;
completedStages = [...completedStages, {
  stage: performanceRequest.stage,
  is_simulated: performanceRequest.is_simulated,
  entries: structuredClone(performanceRequest.entries)
}];

const reallocationRequest = {
  campaign: originalCampaign,
  selected_influencer_ids: selectedInfluencerIds,
  completed_stages: structuredClone(completedStages),
  allow_repeat: allowRepeat
};
const result = await apiPost('/api/budgets/reallocate', reallocationRequest);
activePlan = result.active_plan;
// Save result separately for display. Do not advance if hold/pause
// or if activePlan.stages is empty.
```

Only run the stage portion when a next active stage exists. Do not send `active_plan` itself as a performance or reallocation request field. Do not append a stage twice on retry: if evaluation succeeded but reallocation failed, retry reallocation using the same saved history; do not advance using the stale plan. Keep campaign, selection and repeat setting stable during replay. If these settings change, do not silently reuse the prior campaign history as though it were the same campaign.

| Stage being evaluated | `plan_context.completed_stages` | `reallocation.completed_stages` after evaluation |
|---|---|---|
| 1 | `[]` | Stage 1 raw submission |
| 2 | Stage 1 raw submission | Stages 1 and 2 raw submissions |
| 3 | Stages 1 and 2 raw submissions | Stages 1, 2 and 3 raw submissions |

This sequence assumes advancement and a three-stage plan. A hold/pause or empty active plan ends automatic progression. The stateless replay design depends on consistent inputs and unchanged backend data/model/settings and does not independently detect tampering or stale history.

## 8. Verification and remaining integration checks

Reported passing tests in the shared repository, including after creating a fresh virtual environment and installing dependencies with the requirements and constraints files:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt -c constraints-backend.txt
python -m pip check
python -m uvicorn backend.main:app --reload
```

In a second terminal at the repository root, activate the same fresh environment and execute:

```powershell
.\.venv\Scripts\Activate.ps1
python api_contract_test.py
python api_active_plan_test.py
```

Both scripts include end-to-end smoke coverage. The reported test outputs verify ROI/revenue fields, age/duration boundaries, budget defaults, zero denominators, invalid allocation limits, advance/hold/pause behavior and full active-plan replay. The fresh-environment claim is based on the reported local setup and test results, not independently verified machine logs. The following is the tested synthetic advancing workflow, not a promised allocation for other campaigns:

| Completed stage | Cumulative spent (INR) | Remaining budget (INR) | Future allocation (INR) | Reserve (INR) | Remaining stages |
|---|---:|---:|---:|---:|---|
| 1 | 9,500 | 40,500 | 40,000 | 500 | 2, 3 |
| 2 | 24,500 | 25,500 | 25,500 | 0 | 3 |
| 3 | 50,000 | 0 | 0 | 0 | None |

The updated regression test also confirms that Stage 1 reallocation replaces INF035 with INF028 in Stage 2. INF028 is accepted with its revised allocation of INR 3500 and rejected with an incorrect allocation. INF028 was already present elsewhere in the original campaign plan.

Before joint sign-off, verify frontend types and Issue #16 state against the following schema reference, test the browser's actual API base URL/CORS configuration, confirm live health/error payloads, and perform full-stack tests. Regenerate this schema snapshot if the backend changes. This document does not itself close either issue or merge PR #65.

## 9. Schema reference (from OpenAPI)

Tables reproduce property names, types, required status, defaults and explicit constraints from the supplied OpenAPI. **Required** means listed in the schema's `required` array. Optional and nullable are distinct: optional fields may be omitted; `null` is only allowed where the type includes it. Runtime rules described above may be stricter than the schema. A dash means no explicit default/constraint was published. Response fields marked read-only are computed. References link to the corresponding schema table.

### CampaignRequest

Unknown properties are rejected.

| Field | Type | Required | Constraints / default |
|---|---|---|---|
| `campaign_name` | string | Yes | min length 1 |
| `campaign_category` | string | Yes | min length 1 |
| `total_budget` | number | Yes | strictly greater than 0 |
| `goal` | string | Yes | one of `awareness`, `engagement`, `conversions` |
| `audience_age_min` | integer | Yes | min 13; max 80 |
| `audience_age_max` | integer | Yes | min 13; max 80 |
| `audience_location` | string | Yes | min length 1 |
| `preferred_platform` | string | Yes | one of `instagram`, `youtube`, `tiktok`, `linkedin`, `multi_platform` |
| `target_niches` | array of string | Yes | min items 1; item: min length 1 |
| `duration_weeks` | integer | Yes | min 1; max 52 |
| `tier_preferences` | array of string | No | min items 1; item: one of `nano`, `micro`, `mid`, `macro` |
| `min_engagement_rate` | number | No | min 0; max 1; default `0.02` |
| `risk_tolerance` | string | No | one of `low`, `medium`, `high`; default `"medium"` |
| `max_influencers` | integer | No | min 1; default `8` |
| `min_per_influencer` | number | No | min 0; default `500` |
| `max_per_influencer` | number / null | No | min 0 |

### CampaignAnalysisResponse

| Field | Type | Required | Constraints / default |
|---|---|---|---|
| `is_synthetic` | boolean | No | constant true; default `true` |
| `campaign_name` | string | Yes | — |
| `goal` | string | Yes | — |
| `filter_summary` | [FilterSummary](#filtersummary) | Yes | — |
| `recommendations` | array of [InfluencerRecommendation](#influencerrecommendation) | Yes | — |
| `disclaimer` | string | Yes | — |

### FilterSummary

| Field | Type | Required | Constraints / default |
|---|---|---|---|
| `total_candidates` | integer | Yes | — |
| `eligible_count` | integer | Yes | — |
| `recommended_count` | integer | Yes | — |
| `removed_by_rule` | object (string keys, integer values) | Yes | — |

### InfluencerRecommendation

| Field | Type | Required | Constraints / default |
|---|---|---|---|
| `influencer_id` | string | Yes | — |
| `influencer_name` | string | Yes | — |
| `platform` | string | Yes | — |
| `category` | string | Yes | — |
| `tier` | string | Yes | — |
| `followers` | integer | Yes | — |
| `engagement_rate` | number | Yes | — |
| `promotion_cost` | number | Yes | — |
| `predicted_views` | integer | Yes | — |
| `predicted_impressions` | integer | Yes | — |
| `predicted_engagements` | integer | Yes | — |
| `predicted_conversions` | integer | Yes | — |
| `predicted_revenue` | number | Yes | — |
| `predicted_roas` | number | Yes | — |
| `cost_per_engagement` | number / null | Yes | — |
| `cost_per_conversion` | number / null | Yes | — |
| `predicted_cpm` | number / null | Yes | — |
| `rank` | integer | Yes | — |
| `ranking_score` | number | Yes | — |
| `explanations` | array of string | Yes | — |
| `predicted_gross_revenue` | number | Yes | read-only |
| `predicted_roi` | number / null | Yes | read-only |

### OptimizationRequest

Unknown properties are rejected.

| Field | Type | Required | Constraints / default |
|---|---|---|---|
| `campaign` | [CampaignRequest](#campaignrequest) | Yes | — |
| `selected_influencer_ids` | array of string / null | No | item: min length 1 |

### OptimizationResponse

| Field | Type | Required | Constraints / default |
|---|---|---|---|
| `is_synthetic` | boolean | No | constant true; default `true` |
| `campaign_name` | string | Yes | — |
| `goal` | string | Yes | — |
| `total_budget` | number | Yes | — |
| `total_allocated` | number | Yes | — |
| `unallocated_reserve` | number | Yes | — |
| `eligible_influencers` | integer | Yes | — |
| `selected_influencers` | integer | Yes | — |
| `total_predicted_views` | integer | Yes | — |
| `total_predicted_impressions` | integer | Yes | — |
| `total_predicted_engagements` | integer | Yes | — |
| `total_predicted_conversions` | integer | Yes | — |
| `total_predicted_revenue` | number | Yes | — |
| `predicted_roas` | number / null | Yes | — |
| `total_objective_utility` | number | Yes | — |
| `budget_utilization_pct` | number | Yes | — |
| `allocations` | array of [OptimizedInfluencer](#optimizedinfluencer) | Yes | — |
| `staged_plan` | [StagedPlanResponse](#stagedplanresponse) | Yes | — |
| `disclaimer` | string | Yes | — |
| `predicted_roi` | number / null | Yes | read-only |

### OptimizedInfluencer

| Field | Type | Required | Constraints / default |
|---|---|---|---|
| `influencer_id` | string | Yes | — |
| `influencer_name` | string | Yes | — |
| `platform` | string | Yes | — |
| `category` | string | Yes | — |
| `tier` | string | Yes | — |
| `followers` | integer | Yes | — |
| `engagement_rate` | number | Yes | — |
| `promotion_cost` | number | Yes | — |
| `predicted_views` | integer | Yes | — |
| `predicted_impressions` | integer | Yes | — |
| `predicted_engagements` | integer | Yes | — |
| `predicted_conversions` | integer | Yes | — |
| `predicted_revenue` | number | Yes | — |
| `predicted_roas` | number | Yes | — |
| `cost_per_engagement` | number / null | Yes | — |
| `cost_per_conversion` | number / null | Yes | — |
| `predicted_cpm` | number / null | Yes | — |
| `rank` | integer | Yes | — |
| `ranking_score` | number | Yes | — |
| `explanations` | array of string | Yes | — |
| `allocated_budget` | number | Yes | — |
| `predicted_gross_revenue` | number | Yes | read-only |
| `predicted_roi` | number / null | Yes | read-only |
| `expected_roi` | number / null | Yes | read-only |

### StagedPlanResponse

| Field | Type | Required | Constraints / default |
|---|---|---|---|
| `is_synthetic` | boolean | No | constant true; default `true` |
| `goal` | string | Yes | — |
| `risk_tolerance` | string | Yes | — |
| `average_uncertainty` | number | Yes | — |
| `confidence_proxy` | number | Yes | — |
| `category_concentration` | number | Yes | — |
| `total_budget` | number | Yes | — |
| `total_allocated` | number | Yes | — |
| `unallocated_reserve` | number | Yes | — |
| `stages` | array of [InvestmentStage](#investmentstage) | Yes | — |
| `disclaimer` | string | Yes | — |

### InvestmentStage

| Field | Type | Required | Constraints / default |
|---|---|---|---|
| `stage` | integer | Yes | — |
| `name` | string | Yes | — |
| `target_budget` | number | Yes | — |
| `budget` | number | Yes | — |
| `share_of_allocated` | number | Yes | — |
| `predicted_views` | integer | Yes | — |
| `predicted_impressions` | integer | Yes | — |
| `predicted_engagements` | integer | Yes | — |
| `predicted_conversions` | integer | Yes | — |
| `predicted_revenue` | number | Yes | — |
| `predicted_roas` | number | Yes | — |
| `rationale` | string | Yes | — |
| `gate_criteria` | string | Yes | — |
| `allocations` | array of [StageAllocation](#stageallocation) | Yes | — |
| `predicted_roi` | number / null | Yes | read-only |

### StageAllocation

| Field | Type | Required | Constraints / default |
|---|---|---|---|
| `influencer_id` | string | Yes | — |
| `budget` | number | Yes | — |
| `uncertainty_score` | number | Yes | — |
| `confidence_proxy` | number | Yes | — |

### PerformanceRequest

Unknown properties are rejected.

| Field | Type | Required | Constraints / default |
|---|---|---|---|
| `stage` | integer | Yes | min 1; max 3 |
| `goal` | string | Yes | one of `awareness`, `engagement`, `conversions` |
| `total_budget` | number | Yes | strictly greater than 0 |
| `prior_cumulative_spent` | number | No | min 0; default `0` |
| `is_simulated` | boolean | Yes | — |
| `has_next_stage` | boolean | Yes | — |
| `plan_context` | [PerformancePlanContext](#performanceplancontext) | Yes | — |
| `entries` | array of [PerformanceEntry](#performanceentry) | Yes | min items 1 |

### PerformancePlanContext

Unknown properties are rejected.

| Field | Type | Required | Constraints / default |
|---|---|---|---|
| `campaign` | [CampaignRequest](#campaignrequest) | Yes | — |
| `selected_influencer_ids` | array of string / null | No | item: min length 1 |
| `completed_stages` | array of [CompletedPerformanceStage](#completedperformancestage) | No | max items 2 |
| `allow_repeat` | boolean | No | default `true` |

### CompletedPerformanceStage

Unknown properties are rejected.

| Field | Type | Required | Constraints / default |
|---|---|---|---|
| `stage` | integer | Yes | min 1; max 3 |
| `is_simulated` | boolean | Yes | — |
| `entries` | array of [PerformanceEntry](#performanceentry) | Yes | min items 1 |

### PerformanceEntry

Unknown properties are rejected.

| Field | Type | Required | Constraints / default |
|---|---|---|---|
| `influencer_id` | string | Yes | min length 1 |
| `planned_spend` | number | Yes | strictly greater than 0 |
| `actual_spend` | number | Yes | min 0 |
| `actual_views` | integer / null | No | min 0 |
| `actual_impressions` | integer | Yes | min 0 |
| `actual_engagements` | integer | Yes | min 0 |
| `actual_conversions` | integer | Yes | min 0 |
| `actual_revenue` | number | Yes | min 0 |

### PerformanceResponse

| Field | Type | Required | Constraints / default |
|---|---|---|---|
| `is_synthetic` | boolean | No | constant true; default `true` |
| `is_simulated` | boolean | Yes | — |
| `stage` | integer | Yes | — |
| `goal` | string | Yes | — |
| `primary_metric` | string | Yes | — |
| `predicted` | [PerformanceMetrics](#performancemetrics) | Yes | — |
| `actual` | [PerformanceMetrics](#performancemetrics) | Yes | — |
| `predicted_kpis` | [PerformanceKPIs](#performancekpis) | Yes | — |
| `actual_kpis` | [PerformanceKPIs](#performancekpis) | Yes | — |
| `goal_achievement` | number / null | Yes | — |
| `roas_variance` | number / null | Yes | — |
| `engagement_variance` | number / null | Yes | — |
| `planned_spend` | number | Yes | — |
| `actual_spend` | number | Yes | — |
| `spend_utilization` | number / null | Yes | — |
| `cumulative_spent` | number | Yes | — |
| `remaining_budget` | number | Yes | — |
| `stage_decision` | string | Yes | one of `advance`, `hold`, `pause` |
| `has_next_stage` | boolean | Yes | — |
| `rationale` | string | Yes | — |
| `evaluations` | array of [IndividualEvaluation](#individualevaluation) | Yes | — |
| `disclaimer` | string | Yes | — |
| `roi_variance` | number / null | Yes | read-only |

### PerformanceMetrics

| Field | Type | Required | Constraints / default |
|---|---|---|---|
| `views` | integer / null | Yes | — |
| `impressions` | integer | Yes | — |
| `engagements` | integer | Yes | — |
| `conversions` | integer | Yes | — |
| `revenue` | number | Yes | — |

### PerformanceKPIs

| Field | Type | Required | Constraints / default |
|---|---|---|---|
| `engagement_rate` | number / null | Yes | — |
| `conversion_rate` | number / null | Yes | — |
| `cpm` | number / null | Yes | — |
| `cost_per_engagement` | number / null | Yes | — |
| `cpa` | number / null | Yes | — |
| `roas` | number / null | Yes | — |
| `roi` | number / null | Yes | read-only |

### IndividualEvaluation

| Field | Type | Required | Constraints / default |
|---|---|---|---|
| `influencer_id` | string | Yes | — |
| `planned_spend` | number | Yes | — |
| `actual_spend` | number | Yes | — |
| `predicted` | [PerformanceMetrics](#performancemetrics) | Yes | — |
| `actual` | [PerformanceMetrics](#performancemetrics) | Yes | — |
| `predicted_kpis` | [PerformanceKPIs](#performancekpis) | Yes | — |
| `actual_kpis` | [PerformanceKPIs](#performancekpis) | Yes | — |
| `predicted_roas` | number / null | Yes | — |
| `actual_roas` | number / null | Yes | — |
| `engagement_rate` | number / null | Yes | — |
| `goal_achievement` | number / null | Yes | — |
| `decision` | string | Yes | one of `advance`, `hold`, `pause` |
| `rationale` | string | Yes | — |
| `predicted_roi` | number / null | Yes | read-only |
| `actual_roi` | number / null | Yes | read-only |
| `roi_variance` | number / null | Yes | read-only |

### ReallocationRequest

Unknown properties are rejected.

| Field | Type | Required | Constraints / default |
|---|---|---|---|
| `campaign` | [CampaignRequest](#campaignrequest) | Yes | — |
| `selected_influencer_ids` | array of string / null | No | item: min length 1 |
| `completed_stages` | array of [CompletedStage](#completedstage) | Yes | min items 1; max items 3 |
| `allow_repeat` | boolean | No | default `true` |

### CompletedStage

Unknown properties are rejected.

| Field | Type | Required | Constraints / default |
|---|---|---|---|
| `stage` | integer | Yes | min 1; max 3 |
| `is_simulated` | boolean | Yes | — |
| `entries` | array of [PerformanceEntry](#performanceentry) | Yes | min items 1 |

### ReallocationResponse

| Field | Type | Required | Constraints / default |
|---|---|---|---|
| `is_synthetic` | boolean | No | constant true; default `true` |
| `is_simulated` | boolean | Yes | — |
| `goal` | string | Yes | — |
| `completed_stage` | integer | Yes | — |
| `stage_decision` | string | Yes | one of `advance`, `hold`, `pause` |
| `total_budget` | number | Yes | — |
| `cumulative_spent` | number | Yes | — |
| `remaining_budget` | number | Yes | — |
| `reallocated_total` | number | Yes | — |
| `unallocated_reserve` | number | Yes | — |
| `future_collaborations` | integer | No | default `0` |
| `repeat_collaborations` | integer | No | default `0` |
| `allocations` | array of [RevisedAllocation](#revisedallocation) | Yes | — |
| `active_plan` | [ActiveInvestmentPlan](#activeinvestmentplan) | Yes | — |
| `rationale` | string | Yes | — |
| `disclaimer` | string | Yes | — |

### RevisedAllocation

| Field | Type | Required | Constraints / default |
|---|---|---|---|
| `influencer_id` | string | Yes | — |
| `category` | string | Yes | — |
| `allocated_budget` | number | Yes | — |
| `is_repeat` | boolean | Yes | — |
| `previous_spend` | number | Yes | — |
| `performance_factor` | number | Yes | — |
| `updated_utility` | number | Yes | — |
| `rationale` | string | Yes | — |

### ActiveInvestmentPlan

| Field | Type | Required | Constraints / default |
|---|---|---|---|
| `is_synthetic` | boolean | No | constant true; default `true` |
| `is_simulated` | boolean | Yes | — |
| `goal` | string | Yes | one of `awareness`, `engagement`, `conversions` |
| `risk_tolerance` | string | Yes | one of `low`, `medium`, `high` |
| `after_stage` | integer | Yes | min 1; max 3 |
| `total_budget` | number | Yes | strictly greater than 0 |
| `cumulative_spent` | number | Yes | min 0 |
| `remaining_budget` | number | Yes | min 0 |
| `total_allocated` | number | Yes | min 0 |
| `unallocated_reserve` | number | Yes | min 0 |
| `constraints` | [ActivePlanConstraints](#activeplanconstraints) | Yes | — |
| `stages` | array of [InvestmentStage](#investmentstage) | Yes | — |
| `average_uncertainty` | number / null | No | — |
| `confidence_proxy` | number / null | No | — |
| `category_concentration` | number / null | No | — |
| `disclaimer` | string | Yes | — |

### ActivePlanConstraints

| Field | Type | Required | Constraints / default |
|---|---|---|---|
| `max_influencers` | integer | Yes | min 1 |
| `min_per_influencer` | number | Yes | min 0 |
| `max_per_influencer` | number / null | Yes | — |
| `allow_repeat` | boolean | Yes | — |

### HTTPValidationError

| Field | Type | Required | Constraints / default |
|---|---|---|---|
| `detail` | array of [ValidationError](#validationerror) | No | — |

### ValidationError

| Field | Type | Required | Constraints / default |
|---|---|---|---|
| `loc` | array of string / integer | Yes | — |
| `msg` | string | Yes | — |
| `type` | string | Yes | — |
| `input` | any | No | — |
| `ctx` | object | No | — |

## 10. Ownership and sign-off

| Layer | Owner |
|---|---|
| Shared API contract / Issue #3 | Joint (Driti and Pritika) |
| FastAPI endpoints, schemas, ML/optimization/performance logic and backend tests | Pritika |
| React/TypeScript API client, types, campaign state / Issue #16, pages and frontend tests | Driti |
| Full-stack integration and end-to-end verification | Joint |

Proposed for review in PR #65. Merge/close decisions remain with the collaborators after contract and state compatibility have been confirmed.
