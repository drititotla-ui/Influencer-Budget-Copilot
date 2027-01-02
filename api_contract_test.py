"""Verify updated shared API contract requirements."""

import math

import api_smoke_test as smoke

from backend.schemas.campaign import CampaignRequest


print("\nUPDATED API CONTRACT TESTING")
print("=" * 55)


def check_roi(actual_roi, revenue, cost):

    if cost == 0:
        assert actual_roi is None
    else:
        expected_roi = (revenue - cost) / cost

        assert math.isclose(
            actual_roi,
            expected_roi,
            abs_tol=0.0001
        )


# 1. Verify recommendation ROI and gross revenue

for row in smoke.analysis["recommendations"]:

    assert (
        row["predicted_gross_revenue"]
        == row["predicted_revenue"]
    )

    check_roi(
        row["predicted_roi"],
        row["predicted_revenue"],
        row["promotion_cost"]
    )

print("Predicted gross revenue: PASSED")
print("Recommendation ROI: PASSED")


# 2. Verify optimization ROI

optimization = smoke.optimization

for row in optimization["allocations"]:

    check_roi(
        row["expected_roi"],
        row["predicted_revenue"],
        row["allocated_budget"]
    )

for stage in optimization["staged_plan"]["stages"]:

    check_roi(
        stage["predicted_roi"],
        stage["predicted_revenue"],
        stage["budget"]
    )

check_roi(
    optimization["predicted_roi"],
    optimization["total_predicted_revenue"],
    optimization["total_allocated"]
)

print("Individual allocation ROI: PASSED")
print("Investment stage ROI: PASSED")
print("Overall campaign ROI: PASSED")


# 3. Verify performance ROI

evaluation = smoke.evaluation

for row in evaluation["evaluations"]:

    check_roi(
        row["actual_roi"],
        row["actual"]["revenue"],
        row["actual_spend"]
    )

    check_roi(
        row["predicted_roi"],
        row["predicted"]["revenue"],
        row["planned_spend"]
    )

    assert math.isclose(
        row["roi_variance"],
        row["actual_roi"] - row["predicted_roi"],
        abs_tol=0.0001
    )

assert (
    evaluation["roi_variance"]
    == evaluation["roas_variance"]
)

print("Actual performance ROI: PASSED")
print("ROI variance: PASSED")


# 4. Verify invalid audience ages and duration

invalid_cases = [
    ("audience_age_min", 12),
    ("audience_age_max", 81),
    ("duration_weeks", 0),
    ("duration_weeks", 53)
]

for field, value in invalid_cases:

    payload = {
        **smoke.campaign,
        field: value
    }

    error = smoke.call_api(
        "/api/campaigns/analyze",
        payload,
        expected_status=422
    )

    assert error["error"]["code"] == "VALIDATION_ERROR"

    print(f"Reject {field}={value}: PASSED")


# 5. Verify allocation defaults for small budgets

payload = smoke.campaign.copy()

payload.pop("min_per_influencer", None)
payload.pop("max_per_influencer", None)

payload["total_budget"] = 400

request = CampaignRequest(**payload)

assert request.min_per_influencer == 400
assert request.max_per_influencer == 400

print("Small budget allocation defaults: PASSED")


# 6. Verify normal allocation defaults

payload["total_budget"] = 25000

request = CampaignRequest(**payload)

assert request.min_per_influencer == 500
assert request.max_per_influencer == 8000

print("Normal allocation defaults: PASSED")


print("\n" + "=" * 55)
print("ALL UPDATED API CONTRACT TESTS PASSED.")
print("=" * 55)
# 7. Verify zero-denominator handling

print("\nADDITIONAL EDGE-CASE TESTING")
print("=" * 55)

zero_entries = smoke.generate_entries(0)

for entry in zero_entries:
    entry["actual_spend"] = 0

zero_result = smoke.call_api(
    "/api/performance/evaluate",
    {
        "stage": 1,
        "goal": smoke.campaign["goal"],
        "total_budget": smoke.campaign["total_budget"],
        "prior_cumulative_spent": 0,
        "is_simulated": True,
        "has_next_stage": True,
        "plan_context": {
            "campaign": smoke.campaign,
            "selected_influencer_ids": [],
            "completed_stages": [],
            "allow_repeat": True
        },
        "entries": zero_entries
    }
)

for metric in [
    "roi",
    "roas",
    "engagement_rate",
    "conversion_rate",
    "cpm",
    "cpa",
    "cost_per_engagement"
]:
    assert zero_result["actual_kpis"][metric] is None

for row in zero_result["evaluations"]:
    assert row["actual_roi"] is None
    assert row["roi_variance"] is None

print("Zero-denominator handling: PASSED")


# 8. Reject explicitly invalid allocation limits

invalid_limits = {
    **smoke.campaign,
    "total_budget": 400,
    "min_per_influencer": 500,
    "max_per_influencer": 400
}

error = smoke.call_api(
    "/api/campaigns/analyze",
    invalid_limits,
    expected_status=422
)

assert error["error"]["code"] == "VALIDATION_ERROR"

print("Invalid allocation limits: PASSED")

print("\nALL ADDITIONAL EDGE-CASE TESTS PASSED.")