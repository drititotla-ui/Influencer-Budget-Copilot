"""Goal-specific constrained budget optimization."""

import numpy as np

from scipy.optimize import milp, Bounds, LinearConstraint

from recommendation_extended import recommend_extended


def optimize_extended(
    total_budget,
    goal="awareness",
    target_niches=None,
    preferred_platform="multi_platform",
    audience_age_min=None,
    audience_age_max=None,
    audience_location=None,
    tier_preferences=None,
    min_engagement_rate=0.02,
    max_influencers=8,
    min_per_influencer=500,
    max_per_influencer=None,
    selected_influencer_ids=None
):

    # 1. Obtain all eligible influencers

    candidates, filter_summary = recommend_extended(
        total_budget=total_budget,
        goal=goal,
        target_niches=target_niches,
        preferred_platform=preferred_platform,
        audience_age_min=audience_age_min,
        audience_age_max=audience_age_max,
        audience_location=audience_location,
        tier_preferences=tier_preferences,
        min_engagement_rate=min_engagement_rate,
        max_influencers=max_influencers,
        min_per_influencer=min_per_influencer,
        max_per_influencer=max_per_influencer,
        return_all=True
    )

    if candidates.empty:
        raise ValueError("NO_ELIGIBLE_INFLUENCERS")

    # 2. Optional user-selected influencer pool

    if selected_influencer_ids:

        requested_ids = set(selected_influencer_ids)

        eligible_ids = set(
            candidates["influencer_id"]
        )

        invalid_ids = requested_ids - eligible_ids

        if invalid_ids:
            raise ValueError(
                f"Invalid or ineligible influencers: "
                f"{sorted(invalid_ids)}"
            )

        candidates = candidates[
            candidates["influencer_id"].isin(
                requested_ids
            )
        ].copy()

    candidates = candidates.reset_index(drop=True)

    # 3. Prepare optimization variables

    n = len(candidates)

    costs = candidates["promotion_cost"].to_numpy(
        dtype=float
    )

    utilities = candidates["utility"].to_numpy(
        dtype=float
    )

    if not np.isfinite(utilities).all():
        raise ValueError("Invalid predicted utilities.")

    # 4. Define optimization constraints
    #
    # Total cost <= total campaign budget
    # Number of selected influencers <= allowed maximum
    # Select at least one influencer

    constraints = LinearConstraint(
        np.vstack([
            costs,
            np.ones(n)
        ]),
        lb=[0, 1],
        ub=[total_budget, max_influencers]
    )

    # 5. Solve binary optimization
    #
    # x = 1 means influencer is selected
    # x = 0 means influencer is not selected

    result = milp(
        c=-utilities,
        integrality=np.ones(n),
        bounds=Bounds(
            np.zeros(n),
            np.ones(n)
        ),
        constraints=constraints
    )

    if not result.success:

        if result.status == 2:
            raise ValueError("INFEASIBLE_BUDGET")

        raise RuntimeError(
            f"Optimization failed: {result.message}"
        )

    # 6. Extract selected influencers

    selected = candidates.loc[
        result.x > 0.5
    ].copy()

    selected["allocated_budget"] = (
        selected["promotion_cost"]
    )

    selected = selected.sort_values(
        ["ranking_score", "influencer_id"],
        ascending=[False, True]
    ).reset_index(drop=True)

    selected["rank"] = selected.index + 1

    # 7. Calculate financial results

    total_allocated = float(
        selected["allocated_budget"].sum()
    )

    reserve = total_budget - total_allocated

    total_revenue = float(
        selected["predicted_revenue"].sum()
    )

    predicted_roas = (
        total_revenue / total_allocated
        if total_allocated > 0
        else None
    )

    # 8. Validate final allocation

    if reserve < -0.01:
        raise RuntimeError("Campaign budget exceeded.")

    if len(selected) > max_influencers:
        raise RuntimeError("Influencer limit exceeded.")

    if selected["influencer_id"].duplicated().any():
        raise RuntimeError("Duplicate influencers.")

    effective_max = (
        min(8000, total_budget)
        if max_per_influencer is None
        else max_per_influencer
    )

    if not selected["allocated_budget"].between(
        min_per_influencer,
        effective_max
    ).all():
        raise RuntimeError(
            "Individual allocation limits violated."
        )

    # 9. Build optimization summary

    summary = {
        "is_synthetic": True,

        "goal": filter_summary["goal"],

        "total_budget": total_budget,

        "total_allocated": total_allocated,

        "unallocated_reserve": round(reserve, 2),

        "eligible_influencers": len(candidates),

        "selected_influencers": len(selected),

        "total_predicted_views": int(
            selected["predicted_views"].sum()
        ),

        "total_predicted_impressions": int(
            selected["predicted_impressions"].sum()
        ),

        "total_predicted_engagements": int(
            selected["predicted_engagements"].sum()
        ),

        "total_predicted_conversions": int(
            selected["predicted_conversions"].sum()
        ),

        "total_predicted_revenue": round(
            total_revenue, 2
        ),

        "predicted_roas": (
            round(predicted_roas, 4)
            if predicted_roas is not None
            else None
        ),

        "total_objective_utility": float(
            selected["utility"].sum()
        ),

        "budget_utilization_pct": round(
            100 * total_allocated / total_budget,
            2
        ),

        "disclaimer": (
            "Predictions and financial estimates "
            "are based on synthetic data and "
            "are not guaranteed outcomes."
        )
    }

    return selected, summary


# 10. Test all three campaign objectives

if __name__ == "__main__":

    campaign = {
        "total_budget": 25000,
        "target_niches": ["Beauty", "Skincare"],
        "preferred_platform": "Instagram",
        "tier_preferences": ["micro", "mid", "macro"],
        "min_engagement_rate": 0.02,
        "max_influencers": 8,
        "min_per_influencer": 500,
        "max_per_influencer": 8000
    }

    columns = [
        "rank",
        "influencer_id",
        "category",
        "allocated_budget",
        "predicted_impressions",
        "predicted_engagements",
        "predicted_conversions",
        "predicted_roas"
    ]

    for goal in [
        "awareness",
        "engagement",
        "conversions"
    ]:

        selected, summary = optimize_extended(
            goal=goal,
            **campaign
        )

        print(f"\nOPTIMIZATION GOAL: {goal.upper()}")
        print("=" * 60)

        print(
            selected[columns].to_string(index=False)
        )

        print("\nOptimization Summary:")

        for key, value in summary.items():
            print(f"{key}: {value}")

    # 11. Test the no-eligible-influencers scenario

    print("\nAUDIENCE CONSTRAINT TEST")
    print("=" * 60)

    try:

        optimize_extended(
            goal="awareness",
            audience_age_min=18,
            audience_age_max=28,
            audience_location="Delhi",
            **campaign
        )

    except ValueError as error:

        print(f"Handled error: {error}")

    print(
        "\nDisclosure: All predictions and allocations "
        "are based on synthetic data."
    )