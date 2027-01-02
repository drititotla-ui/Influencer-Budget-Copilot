"""Constrained influencer budget optimization."""

import numpy as np
from scipy.optimize import milp, Bounds, LinearConstraint
from model import load_data
from recommendation import recommend_influencers


def optimize_budget(
    total_budget,
    target_niches=None,
    preferred_platform="multi_platform",
    min_engagement_rate=0.02,
    max_influencers=8,
    min_per_influencer=500,
    max_per_influencer=8000
):

    # Validate budget constraints
    if total_budget <= 0:
        raise ValueError("Budget must be positive.")

    if max_influencers < 1:
        raise ValueError("At least one influencer must be allowed.")

    max_per_influencer = min(
        max_per_influencer, total_budget
    )

    if not 0 <= min_per_influencer <= max_per_influencer:
        raise ValueError("Infeasible individual budget limits.")

    # Obtain ALL eligible influencers
    candidates = recommend_influencers(
        total_budget=total_budget,
        target_niches=target_niches,
        preferred_platform=preferred_platform,
        min_engagement_rate=min_engagement_rate,
        max_influencers=len(load_data()),
        max_per_influencer=max_per_influencer
    )

    candidates = candidates[
        candidates["promotion_cost"] >= min_per_influencer
    ].reset_index(drop=True)

    if candidates.empty:
        raise ValueError("No eligible influencers found.")

    n = len(candidates)

    costs = candidates["promotion_cost"].to_numpy(
        dtype=float
    )

    utility = candidates["utility"].to_numpy(
        dtype=float
    )

    # Constraints:
    # 1. Total expenditure <= campaign budget
    # 2. Number of influencers <= maximum allowed

    constraints = LinearConstraint(
        np.vstack([costs, np.ones(n)]),
        lb=[0, 1],
        ub=[total_budget, max_influencers]
    )

    # Binary optimization:
    # 1 = select influencer
    # 0 = do not select influencer

    result = milp(
        c=-utility,
        integrality=np.ones(n),
        bounds=Bounds(np.zeros(n), np.ones(n)),
        constraints=constraints
    )

    if not result.success:
        raise RuntimeError(
            f"Optimization failed: {result.message}"
        )

    # Extract selected influencers
    selected = candidates.loc[
        result.x > 0.5
    ].copy()

    selected["allocated_budget"] = selected[
        "promotion_cost"
    ]

    selected = selected.reset_index(drop=True)

    total_allocated = float(
        selected["allocated_budget"].sum()
    )

    remaining_budget = total_budget - total_allocated

    if remaining_budget < -0.01:
        raise RuntimeError("Budget constraint violated.")

    summary = {
        "is_synthetic": True,
        "total_budget": total_budget,
        "total_allocated": total_allocated,
        "unallocated_reserve": remaining_budget,
        "selected_influencers": len(selected),
        "total_predicted_views": int(
            selected["predicted_views"].sum()
        ),
        "total_predicted_engagements": int(
            selected["predicted_engagements"].sum()
        ),
        "budget_utilization_pct": round(
            100 * total_allocated / total_budget, 2
        )
    }

    return selected, summary


if __name__ == "__main__":

    selected, summary = optimize_budget(
        total_budget=25000,
        target_niches=["Beauty", "Skincare"],
        preferred_platform="Instagram",
        min_engagement_rate=0.02,
        max_influencers=8,
        min_per_influencer=500,
        max_per_influencer=8000
    )

    print("\nOptimized Influencer Selection:\n")

    columns = [
        "influencer_id",
        "category",
        "allocated_budget",
        "predicted_views",
        "predicted_engagements"
    ]

    print(
        selected[columns].to_string(index=False)
    )

    print("\nOptimization Summary:\n")

    for key, value in summary.items():
        print(f"{key}: {value}")

    print(
        "\nDisclosure: All predictions and allocations "
        "are based on synthetic data."
    )