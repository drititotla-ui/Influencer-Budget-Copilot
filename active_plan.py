"""Build revised investment plans for remaining stages."""

import math

from model_extended import predict_extended_performance
from staged_plan_extended import create_adaptive_plan


def build_remaining_plan(
    campaign,
    reallocation,
    *,
    end_stage=3,
    allow_repeat=True,
    profiles=None,
    bundle=None
):

    total_budget = reallocation["total_budget"]
    cumulative_spent = reallocation["cumulative_spent"]
    remaining_budget = reallocation["remaining_budget"]

    total_allocated = reallocation["reallocated_total"]
    reserve = reallocation["unallocated_reserve"]

    completed_stage = reallocation["completed_stage"]

    allocations = reallocation["allocations"]

    # 1. Verify financial consistency

    if not math.isclose(
        cumulative_spent + remaining_budget,
        total_budget,
        abs_tol=0.01,
        rel_tol=0
    ):
        raise ValueError("Remaining budget mismatch.")

    if not math.isclose(
        total_allocated + reserve,
        remaining_budget,
        abs_tol=0.01,
        rel_tol=0
    ):
        raise ValueError("Revised allocation mismatch.")

    # 2. Initialize the revised active plan

    active_plan = {
        "is_synthetic": True,
        "is_simulated": reallocation["is_simulated"],
        "goal": campaign["goal"],
        "risk_tolerance": campaign.get(
            "risk_tolerance", "medium"
        ),
        "after_stage": completed_stage,
        "total_budget": total_budget,
        "cumulative_spent": cumulative_spent,
        "remaining_budget": remaining_budget,
        "total_allocated": total_allocated,
        "unallocated_reserve": reserve,
        "constraints": {
            "max_influencers": campaign.get(
                "max_influencers", 8
            ),
            "min_per_influencer": campaign.get(
                "min_per_influencer", 500
            ),
            "max_per_influencer": campaign.get(
                "max_per_influencer"
            ),
            "allow_repeat": allow_repeat
        },
        "stages": [],
        "disclaimer": (
            "Revised investment recommendations "
            "are based on synthetic predictions "
            "and submitted performance."
        )
    }

    # 3. Check whether investment should continue

    if (
        reallocation["stage_decision"] != "advance"
        or completed_stage >= end_stage
        or not allocations
    ):
        if allocations or total_allocated != 0:
            raise ValueError(
                "Unexpected future allocations."
            )

        return active_plan

    # 4. Obtain predictions for revised influencers

    predictions = predict_extended_performance(
        influencers=profiles,
        bundle=bundle
    )

    ids = [
        row["influencer_id"]
        for row in allocations
    ]

    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate revised influencers.")

    selected = (
        predictions
        .set_index("influencer_id", drop=False)
        .loc[ids]
        .copy()
        .reset_index(drop=True)
    )

    budgets = {
        row["influencer_id"]: row["allocated_budget"]
        for row in allocations
    }

    selected["allocated_budget"] = (
        selected["influencer_id"].map(budgets)
    )

    # 5. Generate the remaining investment stages

    summary = {
        "goal": campaign["goal"],
        "total_budget": remaining_budget,
        "total_allocated": total_allocated,
        "unallocated_reserve": reserve
    }

    revised_plan = create_adaptive_plan(
        selected,
        summary,
        risk_tolerance=campaign.get(
            "risk_tolerance", "medium"
        ),
        start_stage=completed_stage + 1,
        end_stage=end_stage
    )

    active_plan["stages"] = revised_plan["stages"]

    active_plan["average_uncertainty"] = (
        revised_plan["average_uncertainty"]
    )

    active_plan["confidence_proxy"] = (
        revised_plan["confidence_proxy"]
    )

    active_plan["category_concentration"] = (
        revised_plan["category_concentration"]
    )

    # 6. Verify the revised stage budgets

    stage_total = sum(
        stage["budget"]
        for stage in active_plan["stages"]
    )

    if not math.isclose(
        stage_total,
        total_allocated,
        abs_tol=0.01,
        rel_tol=0
    ):
        raise RuntimeError(
            "Revised stage budget mismatch."
        )

    return active_plan