
"""Extended campaign performance evaluation."""

import math

from optimization_extended import optimize_extended
from staged_plan_extended import create_adaptive_plan


GOAL_METRICS = {
    "awareness": "impressions",
    "engagement": "engagements",
    "conversions": "conversions"
}

COUNT_METRICS = [
    "impressions",
    "engagements",
    "conversions"
]


# 1. Safe mathematical calculations

def safe_divide(numerator, denominator):

    if denominator == 0:
        return None

    return numerator / denominator


def variance(actual, predicted):

    if actual is None or predicted is None:
        return None

    return actual - predicted


# 2. Validate numerical values

def validate_number(value, field, integer=False):

    if isinstance(value, (bool, str)):
        raise ValueError(f"Invalid {field}.")

    if not math.isfinite(value) or value < 0:
        raise ValueError(f"Invalid {field}.")

    if integer and value % 1 != 0:
        raise ValueError(
            f"{field} must be an integer."
        )

    return int(value) if integer else float(value)


# 3. Calculate campaign KPIs

def calculate_kpis(values, spend):

    impressions = values["impressions"]
    engagements = values["engagements"]
    conversions = values["conversions"]
    revenue = values["revenue"]

    return {
        "engagement_rate": safe_divide(
            engagements, impressions
        ),

        "conversion_rate": safe_divide(
            conversions, engagements
        ),

        "cpm": safe_divide(
            spend * 1000, impressions
        ),

        "cost_per_engagement": safe_divide(
            spend, engagements
        ),

        "cpa": safe_divide(
            spend, conversions
        ),

        "roas": safe_divide(
            revenue, spend
        )
    }


# 4. Decide whether investment should continue

def make_decision(
    predicted,
    actual,
    planned_spend,
    actual_spend,
    goal
):

    metric = GOAL_METRICS[goal]

    achievement = safe_divide(
        actual[metric],
        predicted[metric]
    )

    if actual_spend > planned_spend + 0.01:

        decision = "hold"
        rationale = "Planned expenditure exceeded."

    elif achievement is None:

        decision = "hold"
        rationale = "Prediction baseline unavailable."

    elif achievement >= 0.90:

        decision = "advance"
        rationale = (
            f"Predicted {metric} target achieved "
            "at an acceptable level."
        )

    elif achievement >= 0.70:

        decision = "hold"
        rationale = (
            f"Observed {metric} require further review."
        )

    else:

        decision = "pause"
        rationale = (
            f"Observed {metric} are below "
            "the acceptable threshold."
        )

    return achievement, decision, rationale


# 5. Evaluate an entire investment stage

def evaluate_extended(
    plan,
    selected,
    stage_number,
    entries,
    prior_cumulative_spent=0,
    is_simulated=True
):

    if not isinstance(is_simulated, bool):
        raise ValueError("is_simulated must be boolean.")

    total_budget = validate_number(
        plan["total_budget"],
        "total_budget"
    )

    prior_cumulative_spent = validate_number(
        prior_cumulative_spent,
        "prior_cumulative_spent"
    )

    if total_budget <= 0:
        raise ValueError("Invalid total budget.")

    if prior_cumulative_spent > total_budget:
        raise ValueError("Invalid cumulative expenditure.")

    goal = plan["goal"]

    if goal not in GOAL_METRICS:
        raise ValueError("Unsupported campaign objective.")

    stage = next(
        (
            row for row in plan["stages"]
            if row["stage"] == stage_number
        ),
        None
    )

    if stage is None:
        raise ValueError("Invalid stage number.")

    if not entries:
        raise ValueError("No performance entries.")

    # Verify influencer identities

    expected = {
        row["influencer_id"]: row
        for row in stage["allocations"]
    }

    submitted_ids = [
        row["influencer_id"]
        for row in entries
    ]

    if len(submitted_ids) != len(set(submitted_ids)):
        raise ValueError("Duplicate performance entries.")

    if set(submitted_ids) != set(expected):
        raise ValueError(
            "Performance entries must match stage influencers."
        )

    if selected["influencer_id"].duplicated().any():
        raise ValueError("Duplicate selected influencers.")

    profiles = selected.set_index("influencer_id")

    predicted_totals = {
        "views": 0,
        "impressions": 0,
        "engagements": 0,
        "conversions": 0,
        "revenue": 0.0
    }

    actual_totals = predicted_totals.copy()

    evaluations = []

    actual_spend_total = 0.0
    planned_spend_total = 0.0
    views_available = True

    # 6. Evaluate each influencer individually

    for entry in entries:

        influencer_id = entry["influencer_id"]

        if influencer_id not in profiles.index:
            raise ValueError("Unknown influencer.")

        creator = profiles.loc[influencer_id]

        planned_spend = float(
            expected[influencer_id]["budget"]
        )

        actual_spend = validate_number(
            entry["actual_spend"],
            "actual_spend"
        )

        predicted = {}

        actual = {}

        for metric in COUNT_METRICS:

            predicted[metric] = int(
                creator[f"predicted_{metric}"]
            )

            actual[metric] = validate_number(
                entry[f"actual_{metric}"],
                f"actual_{metric}",
                integer=True
            )

        predicted["views"] = int(
            creator["predicted_views"]
        )

        # Views are optional because some platforms
        # may report impressions without views.

        if "actual_views" in entry:

            actual["views"] = validate_number(
                entry["actual_views"],
                "actual_views",
                integer=True
            )

        else:

            actual["views"] = None
            views_available = False

        predicted["revenue"] = float(
            creator["predicted_revenue"]
        )

        actual["revenue"] = validate_number(
            entry["actual_revenue"],
            "actual_revenue"
        )

        # Logical consistency checks

        if actual["engagements"] > actual["impressions"]:
            raise ValueError(
                "Engagements exceed impressions."
            )

        if actual["conversions"] > actual["engagements"]:
            raise ValueError(
                "Conversions exceed engagements."
            )

        if (
            actual["views"] is not None
            and actual["views"] > actual["impressions"]
        ):
            raise ValueError("Views exceed impressions.")

        predicted_kpis = calculate_kpis(
            predicted,
            planned_spend
        )

        actual_kpis = calculate_kpis(
            actual,
            actual_spend
        )

        achievement, decision, rationale = make_decision(
            predicted,
            actual,
            planned_spend,
            actual_spend,
            goal
        )

        evaluations.append({
            "influencer_id": influencer_id,
            "planned_spend": planned_spend,
            "actual_spend": actual_spend,
            "predicted": predicted,
            "actual": actual,
            "predicted_kpis": predicted_kpis,
            "actual_kpis": actual_kpis,
            "predicted_roas": predicted_kpis["roas"],
            "actual_roas": actual_kpis["roas"],
            "engagement_rate": actual_kpis["engagement_rate"],
            "goal_achievement": achievement,
            "decision": decision,
            "rationale": rationale
        })

        for metric in predicted_totals:

            predicted_totals[metric] += predicted[metric]

            if actual[metric] is not None:
                actual_totals[metric] += actual[metric]

        planned_spend_total += planned_spend
        actual_spend_total += actual_spend

    if not views_available:
        actual_totals["views"] = None

    # 7. Verify campaign budget

    if not math.isclose(
        planned_spend_total,
        stage["budget"],
        abs_tol=0.01,
        rel_tol=0
    ):
        raise ValueError("Stage allocation mismatch.")

    actual_spend_total = round(
        actual_spend_total, 2
    )

    cumulative_spent = round(
        prior_cumulative_spent + actual_spend_total,
        2
    )

    if cumulative_spent > total_budget:
        raise ValueError("Total campaign budget exceeded.")

    remaining_budget = round(
        total_budget - cumulative_spent,
        2
    )

    # 8. Calculate overall stage performance

    predicted_kpis = calculate_kpis(
        predicted_totals,
        planned_spend_total
    )

    actual_kpis = calculate_kpis(
        actual_totals,
        actual_spend_total
    )

    achievement, decision, rationale = make_decision(
        predicted_totals,
        actual_totals,
        planned_spend_total,
        actual_spend_total,
        goal
    )

    has_next_stage = any(
        row["stage"] > stage_number
        for row in plan["stages"]
    )

    # 9. Return complete evaluation

    return {
        "is_synthetic": True,

        "is_simulated": is_simulated,

        "stage": stage_number,

        "goal": goal,

        "primary_metric": GOAL_METRICS[goal],

        "predicted": predicted_totals,

        "actual": actual_totals,

        "predicted_kpis": predicted_kpis,

        "actual_kpis": actual_kpis,

        "goal_achievement": achievement,

        "roas_variance": variance(
            actual_kpis["roas"],
            predicted_kpis["roas"]
        ),

        "engagement_variance": variance(
            actual_kpis["engagement_rate"],
            predicted_kpis["engagement_rate"]
        ),

        "planned_spend": planned_spend_total,

        "actual_spend": actual_spend_total,

        "spend_utilization": safe_divide(
            actual_spend_total,
            planned_spend_total
        ),

        "cumulative_spent": cumulative_spent,

        "remaining_budget": remaining_budget,

        "stage_decision": decision,

        "has_next_stage": has_next_stage,

        "rationale": rationale,

        "evaluations": evaluations,

        "disclaimer": (
            "Prediction baselines are based on synthetic data. "
            "Performance inputs may be observed or simulated."
        )
    }


# 10. Generate simulated performance for testing

def simulate_stage(selected, stage, factor=1.05):

    profiles = selected.set_index("influencer_id")

    entries = []

    for allocation in stage["allocations"]:

        creator = profiles.loc[
            allocation["influencer_id"]
        ]

        views = round(
            creator["predicted_views"] * factor
        )

        engagements = round(
            creator["predicted_engagements"] * factor
        )

        impressions = max(
            views,
            engagements,
            round(
                creator["predicted_impressions"] * factor
            )
        )

        conversions = min(
            engagements,
            round(
                creator["predicted_conversions"] * factor
            )
        )

        revenue = (
            round(
                creator["predicted_revenue"] * factor,
                2
            )
            if conversions > 0
            else 0.0
        )

        entries.append({
            "influencer_id": allocation["influencer_id"],
            "actual_views": views,
            "actual_impressions": impressions,
            "actual_engagements": engagements,
            "actual_conversions": conversions,
            "actual_revenue": revenue,
            "actual_spend": allocation["budget"]
        })

    return entries


# 11. Test all three stage decisions

if __name__ == "__main__":

    selected, summary = optimize_extended(
        total_budget=25000,
        goal="awareness",
        target_niches=["Beauty", "Skincare"],
        preferred_platform="Instagram",
        tier_preferences=["micro", "mid", "macro"],
        min_engagement_rate=0.02,
        max_influencers=8,
        min_per_influencer=500,
        max_per_influencer=8000
    )

    plan = create_adaptive_plan(
        selected,
        summary,
        risk_tolerance="medium"
    )

    stage = plan["stages"][0]

    scenarios = [
        ("GOOD PERFORMANCE", 1.05, "advance"),
        ("MODERATE PERFORMANCE", 0.80, "hold"),
        ("POOR PERFORMANCE", 0.50, "pause")
    ]

    for name, factor, expected_decision in scenarios:

        entries = simulate_stage(
            selected,
            stage,
            factor
        )

        result = evaluate_extended(
            plan=plan,
            selected=selected,
            stage_number=1,
            entries=entries,
            prior_cumulative_spent=0,
            is_simulated=True
        )

        print(f"\n{name}")
        print("=" * 55)

        for key, value in result.items():

            if key != "evaluations":
                print(f"{key}: {value}")

        print("\nIndividual influencer evaluations:")

        for row in result["evaluations"]:

            print(
                f"{row['influencer_id']} | "
                f"Achievement: "
                f"{row['goal_achievement'] * 100:.2f}% | "
                f"Decision: {row['decision']}"
            )

        assert (
            result["stage_decision"]
            == expected_decision
        ), "Unexpected stage decision."

        assert math.isclose(
            result["cumulative_spent"]
            + result["remaining_budget"],
            plan["total_budget"],
            abs_tol=0.01,
            rel_tol=0
        ), "Budget invariant violated."

        print("\nScenario validation: PASSED")

    print("\nALL THREE SCENARIO TESTS PASSED.")
    print("Disclosure: Performance entries are simulated.")
