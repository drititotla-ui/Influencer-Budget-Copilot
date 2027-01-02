"""Dynamic budget reallocation after Stage 1."""

import numpy as np
from scipy.optimize import milp, Bounds, LinearConstraint

from model import load_data
from recommendation import recommend_influencers
from optimization import optimize_budget
from staged_plan import create_staged_plan
from performance import evaluate_stage


def reallocate_budget(
    plan,
    entries,
    target_niches=None,
    preferred_platform="multi_platform",
    min_engagement_rate=0.02,
    max_influencers=8,
    min_per_influencer=500,
    max_per_influencer=8000,
    allow_repeat=False,
    is_simulated=True
):

    # Evaluate completed Stage 1
    evaluation = evaluate_stage(
        plan=plan,
        stage_number=1,
        entries=entries,
        prior_cumulative_spent=0,
        is_simulated=is_simulated
    )

    total_budget = plan["total_budget"]
    cumulative_spent = evaluation["cumulative_spent"]
    remaining_budget = evaluation["remaining_budget"]

    summary = {
        "is_synthetic": True,
        "is_simulated": is_simulated,
        "stage_decision": evaluation["stage_decision"],
        "total_budget": total_budget,
        "cumulative_spent": cumulative_spent,
        "remaining_budget": remaining_budget,
        "reallocated_total": 0.0,
        "unallocated_reserve": remaining_budget,
        "allocations": []
    }

    # Do not release further funds on hold or pause
    if evaluation["stage_decision"] != "advance":
        summary["rationale"] = (
            "Further investment is on hold."
        )
        return summary

    if remaining_budget <= 0:
        summary["rationale"] = "No remaining budget."
        return summary

    if not 0 <= min_per_influencer <= max_per_influencer:
        raise ValueError("Invalid allocation limits.")

    completed = {
        entry["influencer_id"]: entry
        for entry in entries
    }

    if max_influencers < len(completed):
        raise ValueError("Invalid influencer limit.")

    # Retrieve all eligible influencers
    candidates = recommend_influencers(
        total_budget=remaining_budget,
        target_niches=target_niches,
        preferred_platform=preferred_platform,
        min_engagement_rate=min_engagement_rate,
        max_influencers=len(load_data()),
        max_per_influencer=max_per_influencer
    ).copy()

    eligible_rows = []

    for _, creator in candidates.iterrows():

        influencer_id = creator["influencer_id"]
        cost = float(creator["promotion_cost"])

        if cost < min_per_influencer:
            continue

        row = creator.to_dict()

        row["is_repeat"] = influencer_id in completed

        # Start with ML-predicted utility
        row["updated_utility"] = float(
            creator["utility"]
        )

        row["rationale"] = (
            "Selected using predicted campaign performance."
        )

        # Consider repeat collaborations
        if influencer_id in completed:

            if not allow_repeat:
                continue

            observed = completed[influencer_id]

            # Respect cumulative individual spending cap
            if (
                observed["actual_spend"] + cost
                > max_per_influencer
            ):
                continue

            predicted_views = creator["predicted_views"]
            predicted_engagements = (
                creator["predicted_engagements"]
            )

            if (
                predicted_views <= 0
                or predicted_engagements <= 0
            ):
                continue

            views_ratio = (
                observed["actual_views"] / predicted_views
            )

            engagement_ratio = (
                observed["actual_engagements"]
                / predicted_engagements
            )

            # Repeat only satisfactory performers
            if min(views_ratio, engagement_ratio) < 0.90:
                continue

            # Use observed utility as a repeat-campaign estimate
            row["updated_utility"] = (
                observed["actual_engagements"]
                + 0.05 * observed["actual_views"]
            )

            row["rationale"] = (
                "Repeat collaboration considered using "
                "satisfactory Stage 1 performance."
            )

        eligible_rows.append(row)

    if not eligible_rows:
        summary["rationale"] = (
            "No eligible future collaborations."
        )
        return summary

    n = len(eligible_rows)

    costs = np.array([
        row["promotion_cost"]
        for row in eligible_rows
    ], dtype=float)

    utilities = np.array([
        row["updated_utility"]
        for row in eligible_rows
    ], dtype=float)

    new_creator_flags = np.array([
        0 if row["is_repeat"] else 1
        for row in eligible_rows
    ], dtype=float)

    remaining_creator_slots = (
        max_influencers - len(completed)
    )

    # Protect remaining budget and campaign creator limit
    constraints = LinearConstraint(
        np.vstack([costs, new_creator_flags]),
        lb=[0, 0],
        ub=[
            remaining_budget,
            remaining_creator_slots
        ]
    )

    # Select the best affordable future collaborations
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
        raise RuntimeError(
            f"Reallocation failed: {result.message}"
        )

    allocations = []

    for i, row in enumerate(eligible_rows):

        if result.x[i] > 0.5:

            allocations.append({
                "influencer_id": row["influencer_id"],
                "category": row["category"],
                "allocated_budget": float(
                    row["promotion_cost"]
                ),
                "is_repeat": row["is_repeat"],
                "updated_utility": float(
                    row["updated_utility"]
                ),
                "rationale": row["rationale"]
            })

    reallocated_total = sum(
        row["allocated_budget"]
        for row in allocations
    )

    reserve = remaining_budget - reallocated_total

    # Final budget safety check
    if reserve < -0.01:
        raise RuntimeError("Budget constraint violated.")

    summary["reallocated_total"] = reallocated_total
    summary["unallocated_reserve"] = reserve
    summary["allocations"] = allocations
    summary["rationale"] = (
        "Remaining budget optimized using eligible "
        "creators and available performance information."
    )

    return summary


if __name__ == "__main__":

    # Original campaign settings
    campaign = {
        "total_budget": 25000,
        "target_niches": ["Beauty", "Skincare"],
        "preferred_platform": "Instagram",
        "min_engagement_rate": 0.02,
        "max_influencers": 8,
        "min_per_influencer": 500,
        "max_per_influencer": 8000
    }

    selected, summary = optimize_budget(**campaign)

    plan = create_staged_plan(selected, summary)

    # Simulate completed Stage 1 performance
    entries = []

    for allocation in plan["stages"][0]["allocations"]:

        creator = selected[
            selected["influencer_id"]
            == allocation["influencer_id"]
        ].iloc[0]

        entries.append({
            "influencer_id": allocation["influencer_id"],

            "actual_views": round(
                creator["predicted_views"] * 1.05
            ),

            "actual_engagements": round(
                creator["predicted_engagements"] * 1.08
            ),

            "actual_spend": allocation["budget"]
        })

    settings = {
        key: value
        for key, value in campaign.items()
        if key != "total_budget"
    }

    # Explicitly allow repeat collaborations in this demo
    result = reallocate_budget(
        plan=plan,
        entries=entries,
        allow_repeat=True,
        is_simulated=True,
        **settings
    )

    print("\nDYNAMIC BUDGET REALLOCATION")
    print("=" * 45)

    for key, value in result.items():

        if key != "allocations":
            print(f"{key}: {value}")

    print("\nRevised Allocations:\n")

    for row in result["allocations"]:

        print(
            f"{row['influencer_id']} | "
            f"{row['category']} | "
            f"INR {row['allocated_budget']:,.2f} | "
            f"Repeat: {row['is_repeat']}"
        )

        print(f"Reason: {row['rationale']}\n")

    print(
        "Disclosure: Reallocation is based on "
        "synthetic predictions and simulated performance."
    )