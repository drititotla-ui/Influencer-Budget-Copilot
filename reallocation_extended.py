
"""Goal-specific dynamic budget reallocation."""

import math
import numpy as np

from scipy.optimize import milp, Bounds, LinearConstraint

from recommendation_extended import recommend_extended
from optimization_extended import optimize_extended
from staged_plan_extended import create_adaptive_plan

from performance_extended import (
    evaluate_extended,
    simulate_stage,
    GOAL_METRICS
)


def reallocate_extended(
    campaign,
    evaluations,
    allow_repeat=True
):

    # 1. Validate completed performance evaluations

    if not evaluations:
        raise ValueError("Performance evaluation required.")

    total_budget = campaign["total_budget"]
    goal = campaign["goal"]
    metric = GOAL_METRICS[goal]

    max_influencers = campaign.get("max_influencers", 8)

    min_per_influencer = campaign.get(
        "min_per_influencer", 500
    )

    max_per_influencer = campaign.get(
        "max_per_influencer"
    )

    if max_per_influencer is None:
        max_per_influencer = min(8000, total_budget)

    completed = {}
    spent_by_creator = {}

    cumulative_spent = 0.0

    for stage_number, evaluation in enumerate(
        evaluations, start=1
    ):

        if evaluation["stage"] != stage_number:
            raise ValueError("Invalid stage sequence.")

        if evaluation["goal"] != goal:
            raise ValueError("Campaign objective mismatch.")

        cumulative_spent += evaluation["actual_spend"]

        if not math.isclose(
            cumulative_spent,
            evaluation["cumulative_spent"],
            abs_tol=0.01,
            rel_tol=0
        ):
            raise ValueError("Expenditure records mismatch.")

        for row in evaluation["evaluations"]:

            influencer_id = row["influencer_id"]

            completed[influencer_id] = row

            spent_by_creator[influencer_id] = (
                spent_by_creator.get(influencer_id, 0)
                + row["actual_spend"]
            )

    if not 0 <= cumulative_spent <= total_budget:
        raise ValueError("Invalid cumulative expenditure.")

    remaining_budget = round(
        total_budget - cumulative_spent, 2
    )

    latest = evaluations[-1]

    # 2. Initialize financial summary

    summary = {
        "is_synthetic": True,

        "is_simulated": any(
            e["is_simulated"] for e in evaluations
        ),

        "goal": goal,

        "completed_stage": latest["stage"],

        "stage_decision": latest["stage_decision"],

        "total_budget": total_budget,

        "cumulative_spent": cumulative_spent,

        "remaining_budget": remaining_budget,

        "reallocated_total": 0.0,

        "unallocated_reserve": remaining_budget,

        "allocations": []
    }

    # 3. Protect remaining funds if investment
    # should not continue

    if latest["stage_decision"] != "advance":

        summary["rationale"] = (
            "Further investment is not authorized "
            "by the current stage decision."
        )

        return summary

    if not latest["has_next_stage"]:

        summary["rationale"] = (
            "Final investment stage completed."
        )

        return summary

    if remaining_budget <= 0:

        summary["rationale"] = "No remaining funds."

        return summary

    # 4. Obtain eligible influencers

    candidates, _ = recommend_extended(
        **campaign,
        return_all=True
    )

    remaining_slots = (
        max_influencers - len(completed)
    )

    if remaining_slots < 0:
        raise ValueError("Influencer limit exceeded.")

    eligible = []

    # 5. Update utility using individual performance

    for _, creator in candidates.iterrows():

        influencer_id = creator["influencer_id"]

        cost = float(creator["promotion_cost"])

        if not min_per_influencer <= cost <= max_per_influencer:
            continue

        if cost > remaining_budget:
            continue

        previous_spend = spent_by_creator.get(
            influencer_id, 0
        )

        if previous_spend + cost > max_per_influencer:
            continue

        is_repeat = influencer_id in completed

        utility = float(
            creator[f"predicted_{metric}"]
        )

        performance_factor = 1.0

        rationale = (
            "Selected using goal-specific ML predictions."
        )

        if is_repeat:

            if not allow_repeat:
                continue

            previous = completed[influencer_id]

            # Only reconsider satisfactory performers

            if previous["decision"] != "advance":
                continue

            achievement = previous["goal_achievement"]

            if achievement is None:
                continue

            # Limit extreme performance adjustments

            performance_factor = float(
                np.clip(achievement, 0, 2)
            )

            utility *= performance_factor

            rationale = (
                "Repeat collaboration considered using "
                "satisfactory observed performance."
            )

        eligible.append({
            "influencer_id": influencer_id,
            "category": creator["category"],
            "allocated_budget": cost,
            "is_repeat": is_repeat,
            "previous_spend": previous_spend,
            "performance_factor": performance_factor,
            "updated_utility": utility,
            "rationale": rationale
        })

    if not eligible:

        summary["rationale"] = (
            "No eligible future collaborations."
        )

        return summary

    # 6. Prepare optimization problem

    costs = np.array([
        row["allocated_budget"]
        for row in eligible
    ])

    utilities = np.array([
        row["updated_utility"]
        for row in eligible
    ])

    new_creator_flags = np.array([
        0 if row["is_repeat"] else 1
        for row in eligible
    ])

    n = len(eligible)

    constraints = LinearConstraint(
        np.vstack([
            costs,
            new_creator_flags
        ]),
        lb=[0, 0],
        ub=[
            remaining_budget,
            remaining_slots
        ]
    )

    # 7. Optimize remaining campaign budget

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

    allocations = [
        row
        for i, row in enumerate(eligible)
        if result.x[i] > 0.5
    ]

    allocations.sort(
        key=lambda row: (
            -row["updated_utility"]
            / row["allocated_budget"],
            row["influencer_id"]
        )
    )

    # 8. Calculate revised financial totals

    reallocated_total = round(
        sum(
            row["allocated_budget"]
            for row in allocations
        ),
        2
    )

    reserve = round(
        remaining_budget - reallocated_total,
        2
    )

    # 9. Verify financial and creator constraints

    if reserve < -0.01:
        raise RuntimeError("Budget constraint violated.")

    if not math.isclose(
        cumulative_spent + reallocated_total + reserve,
        total_budget,
        abs_tol=0.01,
        rel_tol=0
    ):
        raise RuntimeError("Budget invariant violated.")

    all_creator_ids = set(completed) | {
        row["influencer_id"]
        for row in allocations
    }

    if len(all_creator_ids) > max_influencers:
        raise RuntimeError("Influencer limit violated.")

    for row in allocations:

        if (
            row["previous_spend"]
            + row["allocated_budget"]
            > max_per_influencer + 0.01
        ):
            raise RuntimeError(
                "Individual spending cap violated."
            )

    # 10. Return revised allocation

    summary["reallocated_total"] = reallocated_total

    summary["unallocated_reserve"] = reserve

    summary["allocations"] = allocations

    summary["future_collaborations"] = len(allocations)

    summary["repeat_collaborations"] = sum(
        row["is_repeat"] for row in allocations
    )

    summary["rationale"] = (
        "Remaining funds optimized using campaign "
        "objectives, eligible influencers and "
        "completed performance evaluations."
    )

    summary["disclaimer"] = (
        "Allocations use synthetic predictions. "
        "Observed performance does not guarantee "
        "future outcomes."
    )

    return summary


# 11. Test the reallocation engine

if __name__ == "__main__":

    campaign = {
        "total_budget": 25000,
        "goal": "awareness",
        "target_niches": ["Beauty", "Skincare"],
        "preferred_platform": "Instagram",
        "tier_preferences": ["micro", "mid", "macro"],
        "min_engagement_rate": 0.02,
        "max_influencers": 8,
        "min_per_influencer": 500,
        "max_per_influencer": 8000
    }

    selected, summary = optimize_extended(**campaign)

    plan = create_adaptive_plan(
        selected,
        summary,
        risk_tolerance="medium"
    )

    stage = plan["stages"][0]

    scenarios = [
        ("GOOD PERFORMANCE", 1.05, "advance"),
        ("MODERATE PERFORMANCE", 0.80, "hold"),
        ("POOR PERFORMANCE", 0.50, "pause"),
        ("MIXED PERFORMANCE", None, "advance")
    ]

    for name, factor, expected_decision in scenarios:

        if factor is not None:

            entries = simulate_stage(
                selected,
                stage,
                factor
            )

        else:

            # One strong performer and one or more
            # weaker performers

            strong_entries = simulate_stage(
                selected, stage, 2.0
            )

            weak_entries = simulate_stage(
                selected, stage, 0.5
            )

            stage_ids = [
                row["influencer_id"]
                for row in stage["allocations"]
            ]

            stage_profiles = selected[
                selected["influencer_id"].isin(stage_ids)
            ]

            strongest_id = stage_profiles.loc[
                stage_profiles["predicted_impressions"].idxmax(),
                "influencer_id"
            ]

            entries = [
                row for row in strong_entries
                if row["influencer_id"] == strongest_id
            ] + [
                row for row in weak_entries
                if row["influencer_id"] != strongest_id
            ]

        evaluation = evaluate_extended(
            plan=plan,
            selected=selected,
            stage_number=1,
            entries=entries,
            prior_cumulative_spent=0,
            is_simulated=True
        )

        result = reallocate_extended(
            campaign=campaign,
            evaluations=[evaluation],
            allow_repeat=True
        )

        print(f"\n{name}")
        print("=" * 60)

        print("\nIndividual performance:")

        for row in evaluation["evaluations"]:

            print(
                f"{row['influencer_id']} | "
                f"Achievement: "
                f"{row['goal_achievement'] * 100:.2f}% | "
                f"Decision: {row['decision']}"
            )

        print("\nReallocation Summary:")

        for key, value in result.items():

            if key != "allocations":
                print(f"{key}: {value}")

        print("\nRevised Allocations:")

        for row in result["allocations"]:

            print(
                f"{row['influencer_id']} | "
                f"INR {row['allocated_budget']:,.2f} | "
                f"Repeat: {row['is_repeat']} | "
                f"Performance factor: "
                f"{row['performance_factor']:.2f}"
            )

        if not result["allocations"]:
            print("No additional funds committed.")

        # Verify scenario decision

        assert (
            result["stage_decision"]
            == expected_decision
        )

        # Verify protected expenditure

        assert math.isclose(
            result["cumulative_spent"]
            + result["reallocated_total"]
            + result["unallocated_reserve"],
            campaign["total_budget"],
            abs_tol=0.01,
            rel_tol=0
        )

        if expected_decision != "advance":

            assert result["reallocated_total"] == 0

        # Poor individual performers must not
        # receive repeat collaborations

        poor_ids = {
            row["influencer_id"]
            for row in evaluation["evaluations"]
            if row["decision"] != "advance"
        }

        assert not any(
            row["is_repeat"]
            and row["influencer_id"] in poor_ids
            for row in result["allocations"]
        )

        print("\nScenario validation: PASSED")

    print("\nALL FOUR REALLOCATION TESTS PASSED.")

    print(
        "Disclosure: Predictions and test "
        "performance are synthetic."
    )
