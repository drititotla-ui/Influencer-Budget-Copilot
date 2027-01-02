
"""End-to-end API smoke tests for Influencer Budget Copilot."""

import json
import math

from urllib.request import Request, urlopen
from urllib.error import HTTPError


BASE_URL = "http://127.0.0.1:8000"


def call_api(path, payload=None, expected_status=200):

    data = (
        json.dumps(payload).encode("utf-8")
        if payload is not None
        else None
    )

    request = Request(
        BASE_URL + path,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST" if payload is not None else "GET"
    )

    try:

        with urlopen(request, timeout=120) as response:

            status = response.status
            result = json.loads(response.read())

    except HTTPError as error:

        status = error.code
        result = json.loads(error.read())

    if status != expected_status:

        raise RuntimeError(
            f"{path}: Expected HTTP {expected_status}, "
            f"received {status}\n{result}"
        )

    return result


# 1. Test backend health

print("\nEND-TO-END API TESTING")
print("=" * 55)

health = call_api("/api/health")

assert health["dataset_loaded"]
assert health["model_loaded"]
assert health["influencer_count"] == 100

print("\nHealth check: PASSED")


# 2. Configure a broader campaign

campaign = {
    "campaign_name": "Integration Test Campaign",
    "campaign_category": "general",
    "total_budget": 50000,
    "goal": "awareness",
    "audience_age_min": 18,
    "audience_age_max": 54,
    "audience_location": "Kolkata",
    "preferred_platform": "multi_platform",
    "target_niches": [
        "beauty",
        "skincare",
        "lifestyle",
        "fashion",
        "fitness",
        "technology",
        "food"
    ],
    "duration_weeks": 6,
    "tier_preferences": [
        "nano", "micro", "mid", "macro"
    ],
    "min_engagement_rate": 0.02,
    "risk_tolerance": "medium",
    "max_influencers": 8,
    "min_per_influencer": 500,
    "max_per_influencer": 25000
}


# 3. Find a campaign with enough eligible creators

for city in [
    "Kolkata", "Delhi", "Mumbai",
    "Bengaluru", "Hyderabad", "Chennai", "Pune"
]:

    campaign["audience_location"] = city

    try:

        analysis = call_api(
            "/api/campaigns/analyze",
            campaign
        )

    except RuntimeError as error:

        if "NO_ELIGIBLE_INFLUENCERS" in str(error):
            continue

        raise

    if analysis["filter_summary"]["eligible_count"] < 3:
        continue

    optimization = call_api(
        "/api/campaigns/optimize",
        {
            "campaign": campaign,
            "selected_influencer_ids": []
        }
    )

    if len(optimization["staged_plan"]["stages"]) == 3:
        break

else:

    raise RuntimeError(
        "Could not find a feasible three-stage campaign."
    )


assert analysis["is_synthetic"] is True

print("\nCampaign analysis: PASSED")
print("Campaign location:", campaign["audience_location"])
print(
    "Eligible influencers:",
    analysis["filter_summary"]["eligible_count"]
)


# 4. Verify optimization results

assert math.isclose(
    optimization["total_allocated"]
    + optimization["unallocated_reserve"],
    campaign["total_budget"],
    abs_tol=0.01
)

assert optimization["selected_influencers"] <= 8

stages = optimization["staged_plan"]["stages"]

assert math.isclose(
    sum(stage["budget"] for stage in stages),
    optimization["total_allocated"],
    abs_tol=0.01
)

stage_ids = [
    allocation["influencer_id"]
    for stage in stages
    for allocation in stage["allocations"]
]

assert len(stage_ids) == len(set(stage_ids))

print("\nBudget optimization: PASSED")
print("Total budget:", campaign["total_budget"])
print("Allocated:", optimization["total_allocated"])
print("Reserve:", optimization["unallocated_reserve"])
print("Investment stages:", len(stages))

for stage in stages:

    print(
        f"Stage {stage['stage']} "
        f"({stage['name']}): INR {stage['budget']:,.2f}"
    )


# 5. Prepare Stage 1 performance entries

stage = stages[0]

creators = {
    row["influencer_id"]: row
    for row in optimization["allocations"]
}


def generate_entries(factor):

    entries = []

    for allocation in stage["allocations"]:

        creator = creators[allocation["influencer_id"]]

        conversions = round(
            creator["predicted_conversions"] * factor
        )

        entries.append({
            "influencer_id": creator["influencer_id"],

            "planned_spend": allocation["budget"],

            "actual_spend": allocation["budget"],

            "actual_views": round(
                creator["predicted_views"] * factor
            ),

            "actual_impressions": round(
                creator["predicted_impressions"] * factor
            ),

            "actual_engagements": round(
                creator["predicted_engagements"] * factor
            ),

            "actual_conversions": conversions,

            "actual_revenue": (
                round(
                    creator["predicted_revenue"] * factor,
                    2
                )
                if conversions > 0
                else 0
            )
        })

    return entries


# 6. Test performance evaluation and reallocation

scenarios = [
    ("Good performance", 1.05, "advance"),
    ("Moderate performance", 0.80, "hold"),
    ("Poor performance", 0.50, "pause")
]

for name, factor, expected_decision in scenarios:

    entries = generate_entries(factor)

    evaluation = call_api(
        "/api/performance/evaluate",
        {
            "stage": 1,
            "goal": campaign["goal"],
            "total_budget": campaign["total_budget"],
            "prior_cumulative_spent": 0,
            "is_simulated": True,
            "has_next_stage": True,
            "plan_context": {
                "campaign": campaign,
                "selected_influencer_ids": [],
                "completed_stages": [],
                "allow_repeat": True
            },
            "entries": entries
        }
    )

    assert (
        evaluation["stage_decision"]
        == expected_decision
    )

    reallocation = call_api(
        "/api/budgets/reallocate",
        {
            "campaign": campaign,
            "selected_influencer_ids": [],
            "completed_stages": [
                {
                    "stage": 1,
                    "is_simulated": True,
                    "entries": entries
                }
            ],
            "allow_repeat": True
        }
    )

    assert (
        reallocation["stage_decision"]
        == expected_decision
    )

    assert math.isclose(
        reallocation["cumulative_spent"],
        stage["budget"],
        abs_tol=0.01
    )

    assert math.isclose(
        reallocation["cumulative_spent"]
        + reallocation["reallocated_total"]
        + reallocation["unallocated_reserve"],
        campaign["total_budget"],
        abs_tol=0.01
    )

    if expected_decision != "advance":

        assert reallocation["reallocated_total"] == 0
        assert not reallocation["allocations"]

    else:

        assert reallocation["reallocated_total"] > 0

    print(f"\n{name.upper()}")
    print("Decision:", reallocation["stage_decision"])
    print("Previously spent:", reallocation["cumulative_spent"])
    print("Reallocated:", reallocation["reallocated_total"])
    print("Reserve:", reallocation["unallocated_reserve"])
    print("Performance evaluation: PASSED")
    print("Budget reallocation: PASSED")


# 7. Verify invalid request handling

invalid_campaign = {
    **campaign,
    "total_budget": -5000
}

error = call_api(
    "/api/campaigns/analyze",
    invalid_campaign,
    expected_status=422
)

assert error["error"]["code"] == "VALIDATION_ERROR"

print("\nNegative budget validation: PASSED")


# 8. Verify invalid influencer handling

error = call_api(
    "/api/campaigns/optimize",
    {
        "campaign": campaign,
        "selected_influencer_ids": ["INVALID_ID"]
    },
    expected_status=422
)

assert error["error"]["code"] == "VALIDATION_ERROR"

print("Invalid influencer validation: PASSED")

print("\n" + "=" * 55)
print("ALL END-TO-END API TESTS PASSED.")
print("=" * 55)

print(
    "Disclosure: All campaign predictions "
    "and test performance are synthetic."
)
