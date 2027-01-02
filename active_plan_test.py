"""Test the complete adaptive investment cycle."""

import math

from optimization_extended import optimize_extended
from staged_plan_extended import create_adaptive_plan
from model_extended import predict_extended_performance
from performance_extended import (
    evaluate_extended,
    simulate_stage
)
from reallocation_extended import reallocate_extended
from active_plan import build_remaining_plan


campaign = {
    "total_budget": 50000,
    "goal": "awareness",
    "audience_age_min": 18,
    "audience_age_max": 54,
    "audience_location": "Kolkata",
    "preferred_platform": "multi_platform",
    "target_niches": [
        "beauty", "skincare", "lifestyle",
        "fashion", "fitness", "technology", "food"
    ],
    "tier_preferences": [
        "nano", "micro", "mid", "macro"
    ],
    "min_engagement_rate": 0.02,
    "max_influencers": 8,
    "min_per_influencer": 500,
    "max_per_influencer": 25000
}

print("\nACTIVE INVESTMENT PLAN TEST")
print("=" * 55)


# 1. Generate the original investment plan

selected, summary = optimize_extended(**campaign)

original_plan = create_adaptive_plan(
    selected,
    summary,
    risk_tolerance="medium"
)

assert len(original_plan["stages"]) == 3

print("Original investment plan: PASSED")


# 2. Load influencer predictions

profiles = predict_extended_performance()

active_plan = original_plan
evaluations = []
cumulative_spent = 0


# 3. Complete each stage using the latest active plan

for stage_number in [1, 2, 3]:

    stage = next(
        (
            row for row in active_plan["stages"]
            if row["stage"] == stage_number
        ),
        None
    )

    assert stage is not None, (
        f"Stage {stage_number} is missing."
    )

    entries = simulate_stage(
        profiles,
        stage,
        factor=1.05
    )

    evaluation = evaluate_extended(
        plan=active_plan,
        selected=profiles,
        stage_number=stage_number,
        entries=entries,
        prior_cumulative_spent=cumulative_spent,
        is_simulated=True
    )

    assert evaluation["stage_decision"] == "advance"

    evaluations.append(evaluation)

    cumulative_spent = evaluation["cumulative_spent"]

    print(f"\nSTAGE {stage_number} COMPLETED")
    print("Performance evaluation: PASSED")
    print("Cumulative spent:", cumulative_spent)

    # Reallocate remaining funds

    revised = reallocate_extended(
        campaign=campaign,
        evaluations=evaluations,
        allow_repeat=True
    )

    # Generate the latest active plan

    active_plan = build_remaining_plan(
        campaign,
        revised,
        end_stage=3,
        allow_repeat=True
    )

    remaining_stages = [
        row["stage"]
        for row in active_plan["stages"]
    ]

    assert remaining_stages == list(
        range(stage_number + 1, 4)
    )

    # Verify that the campaign budget is protected

    assert math.isclose(
        cumulative_spent
        + active_plan["total_allocated"]
        + active_plan["unallocated_reserve"],
        campaign["total_budget"],
        abs_tol=0.01,
        rel_tol=0
    )

    print("Revised active plan: PASSED")
    print("Remaining stages:", remaining_stages)
    print("Remaining budget:", active_plan["remaining_budget"])
    print("Future allocation:", active_plan["total_allocated"])
    print("Reserve:", active_plan["unallocated_reserve"])
    print("Budget consistency: PASSED")


# 4. Verify final campaign completion

assert active_plan["stages"] == []
assert active_plan["total_allocated"] == 0

print("\n" + "=" * 55)
print("COMPLETE ADAPTIVE INVESTMENT CYCLE PASSED.")
print("=" * 55)