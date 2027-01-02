"""Campaign performance evaluation and stage decisions."""

import math

from optimization import optimize_budget
from staged_plan import create_staged_plan


def safe_divide(numerator, denominator):
    if denominator == 0:
        return None
    return numerator / denominator


def evaluate_stage(
    plan,
    stage_number,
    entries,
    prior_cumulative_spent=0,
    is_simulated=True
):

    total_budget = plan["total_budget"]

    if not isinstance(is_simulated, bool):
        raise ValueError("is_simulated must be a boolean.")

    if not math.isfinite(prior_cumulative_spent):
        raise ValueError("Invalid cumulative expenditure.")

    if not 0 <= prior_cumulative_spent <= total_budget:
        raise ValueError("Invalid cumulative expenditure.")

    # Find the requested investment stage
    stage = next(
        (
            s for s in plan["stages"]
            if s["stage"] == stage_number
        ),
        None
    )

    if stage is None:
        raise ValueError("Invalid stage number.")

    # Verify submitted influencers
    expected_ids = {
        row["influencer_id"]
        for row in stage["allocations"]
    }

    submitted_ids = [
        row["influencer_id"]
        for row in entries
    ]

    if len(submitted_ids) != len(set(submitted_ids)):
        raise ValueError("Duplicate performance entries.")

    if set(submitted_ids) != expected_ids:
        raise ValueError(
            "Performance entries must match stage influencers."
        )

    # Validate performance values
    for entry in entries:
        for field in [
            "actual_views",
            "actual_engagements",
            "actual_spend"
        ]:
            value = entry[field]

            if not math.isfinite(value) or value < 0:
                raise ValueError(f"Invalid {field}.")

        for field in [
            "actual_views",
            "actual_engagements"
        ]:
            if entry[field] % 1 != 0:
                raise ValueError(f"{field} must be an integer.")

    # Predicted performance
    predicted_views = stage["predicted_views"]
    predicted_engagements = stage["predicted_engagements"]
    planned_spend = stage["budget"]

    # Observed or simulated performance
    actual_views = sum(
        row["actual_views"] for row in entries
    )

    actual_engagements = sum(
        row["actual_engagements"] for row in entries
    )

    actual_spend = sum(
        row["actual_spend"] for row in entries
    )

    # Calculate performance achievement ratios
    views_achievement = safe_divide(
        actual_views, predicted_views
    )

    engagement_achievement = safe_divide(
        actual_engagements, predicted_engagements
    )

    # Cost-effectiveness metrics
    cost_per_engagement = safe_divide(
        actual_spend, actual_engagements
    )

    cost_per_1000_views = safe_divide(
        actual_spend * 1000, actual_views
    )

    engagements_per_view = safe_divide(
        actual_engagements, actual_views
    )

    # Track expenditure
    cumulative_spent = (
        prior_cumulative_spent + actual_spend
    )

    if cumulative_spent > total_budget:
        raise ValueError("Total campaign budget exceeded.")

    remaining_budget = total_budget - cumulative_spent

    # Stage advancement decision
    if actual_spend > planned_spend:
        decision = "hold"
        rationale = "Planned stage budget exceeded."

    elif (
        views_achievement is None
        or engagement_achievement is None
    ):
        decision = "hold"
        rationale = "Insufficient prediction baseline."

    elif (
        views_achievement >= 0.90
        and engagement_achievement >= 0.90
    ):
        decision = "advance"
        rationale = "Both performance targets are satisfactory."

    elif (
        views_achievement >= 0.70
        and engagement_achievement >= 0.70
    ):
        decision = "hold"
        rationale = "Performance requires further review."

    else:
        decision = "pause"
        rationale = "Performance is below acceptable thresholds."

    return {
        "is_synthetic": True,
        "is_simulated": is_simulated,
        "stage": stage_number,

        "predicted_views": predicted_views,
        "actual_views": actual_views,

        "predicted_engagements": predicted_engagements,
        "actual_engagements": actual_engagements,

        "views_achievement": views_achievement,
        "engagement_achievement": engagement_achievement,

        "engagements_per_view": engagements_per_view,
        "cost_per_engagement": cost_per_engagement,
        "cost_per_1000_views": cost_per_1000_views,

        "planned_spend": planned_spend,
        "actual_spend": actual_spend,

        "cumulative_spent": cumulative_spent,
        "remaining_budget": remaining_budget,

        "stage_decision": decision,
        "rationale": rationale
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

    # Simulate performance for Stage 1
    stage = plan["stages"][0]

    entries = []

    for allocation in stage["allocations"]:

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

    result = evaluate_stage(
        plan=plan,
        stage_number=1,
        entries=entries,
        prior_cumulative_spent=0,
        is_simulated=True
    )

    print("\nSTAGE 1 PERFORMANCE EVALUATION")
    print("=" * 45)

    for key, value in result.items():

        if isinstance(value, float):
            print(f"{key}: {value:.4f}")
        else:
            print(f"{key}: {value}")

    print(
        "\nDisclosure: Performance entries are simulated."
    )