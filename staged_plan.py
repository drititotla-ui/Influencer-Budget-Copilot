"""Three-stage influencer investment planning."""

import numpy as np
from scipy.optimize import milp, Bounds, LinearConstraint
from optimization import optimize_budget


def create_staged_plan(selected, summary):

    selected = selected.reset_index(drop=True).copy()

    if selected.empty:
        raise ValueError("No influencers selected.")

    costs = selected["allocated_budget"].to_numpy(
        dtype=float
    )

    if not np.isfinite(costs).all() or (costs <= 0).any():
        raise ValueError("Invalid collaboration costs.")

    if selected["influencer_id"].duplicated().any():
        raise ValueError("Duplicate influencers found.")

    total_allocated = float(costs.sum())
    n = len(selected)

    if not np.isclose(
        total_allocated,
        summary["total_allocated"],
        atol=0.01,
        rtol=0
    ):
        raise ValueError("Allocation totals do not match.")

    stage_names = ["Testing", "Expansion", "Scaling"]

    # Use fewer stages if fewer creators are available
    k = min(3, n)

    target_shares = np.array([0.20, 0.30, 0.50][:k])
    target_shares = target_shares / target_shares.sum()

    # Binary assignment variables and deviation variables
    size = n * k + k

    rows = []
    lower = []
    upper = []

    def add_constraint(row, lb, ub):
        rows.append(row)
        lower.append(lb)
        upper.append(ub)

    # Every influencer belongs to exactly one stage
    for i in range(n):
        row = np.zeros(size)
        row[i * k:(i + 1) * k] = 1
        add_constraint(row, 1, 1)

    for s in range(k):

        # Each active stage must contain an influencer
        row = np.zeros(size)
        row[s:n * k:k] = 1
        add_constraint(row, 1, np.inf)

        # Positive deviation from target share
        row = np.zeros(size)
        row[s:n * k:k] = costs / total_allocated
        row[n * k + s] = -1

        add_constraint(
            row, -np.inf, target_shares[s]
        )

        # Negative deviation from target share
        row = np.zeros(size)
        row[s:n * k:k] = -costs / total_allocated
        row[n * k + s] = -1

        add_constraint(
            row, -np.inf, -target_shares[s]
        )

    # Minimize deviation from desired stage percentages
    result = milp(
        c=np.r_[np.zeros(n * k), np.ones(k)],
        integrality=np.r_[
            np.ones(n * k), np.zeros(k)
        ],
        bounds=Bounds(
            np.zeros(size),
            np.r_[np.ones(n * k), np.full(k, np.inf)]
        ),
        constraints=LinearConstraint(
            np.array(rows), lower, upper
        )
    )

    if not result.success:
        raise RuntimeError(
            f"Stage planning failed: {result.message}"
        )

    assignment = result.x[:n * k].reshape(n, k) > 0.5

    stages = []

    for s in range(k):

        creators = selected.loc[assignment[:, s]]

        stage_budget = float(
            creators["allocated_budget"].sum()
        )

        stages.append({
            "stage": s + 1,
            "name": stage_names[s],
            "target_budget": round(
                total_allocated * target_shares[s], 2
            ),
            "budget": stage_budget,
            "share_of_allocated": (
                stage_budget / total_allocated
            ),
            "predicted_views": int(
                creators["predicted_views"].sum()
            ),
            "predicted_engagements": int(
                creators["predicted_engagements"].sum()
            ),
            "allocations": [
                {
                    "influencer_id": row["influencer_id"],
                    "budget": float(row["allocated_budget"])
                }
                for _, row in creators.iterrows()
            ]
        })

    # Verify budget consistency
    planned_total = sum(s["budget"] for s in stages)

    if not np.isclose(
        planned_total, total_allocated,
        atol=0.01, rtol=0
    ):
        raise RuntimeError("Stage budget mismatch.")

    return {
        "is_synthetic": True,
        "total_budget": summary["total_budget"],
        "total_allocated": total_allocated,
        "unallocated_reserve": summary[
            "unallocated_reserve"
        ],
        "stages": stages
    }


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

    plan = create_staged_plan(selected, summary)

    print("\nTHREE-STAGE INVESTMENT PLAN")
    print("=" * 45)

    for stage in plan["stages"]:

        print(f"\nStage {stage['stage']}: {stage['name']}")

        print(
            f"Target budget: INR {stage['target_budget']:,.2f}"
        )

        print(
            f"Allocated budget: INR {stage['budget']:,.2f}"
        )

        print(
            f"Budget share: "
            f"{stage['share_of_allocated'] * 100:.2f}%"
        )

        print("Influencers:")

        for creator in stage["allocations"]:
            print(
                f"  {creator['influencer_id']}: "
                f"INR {creator['budget']:,.2f}"
            )

        print(
            "Predicted views:",
            stage["predicted_views"]
        )

        print(
            "Predicted engagements:",
            stage["predicted_engagements"]
        )

    print("\nFINAL SUMMARY")
    print("Total budget:", plan["total_budget"])
    print("Total allocated:", plan["total_allocated"])
    print("Reserve:", plan["unallocated_reserve"])

    print(
        "\nDisclosure: This is a provisional investment "
        "plan based on synthetic data. Later stages "
        "are subject to performance evaluation."
    )