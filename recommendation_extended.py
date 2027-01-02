"""Extended campaign-specific influencer recommendations."""

import math

from model_extended import predict_extended_performance


def recommend_extended(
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
    return_all=False
):

    # 1. Validate campaign requirements

    if not math.isfinite(total_budget) or total_budget <= 0:
        raise ValueError("Budget must be positive.")

    goal = goal.strip().casefold()

    supported_goals = [
        "awareness",
        "engagement",
        "conversions"
    ]

    if goal not in supported_goals:
        raise ValueError("Unsupported campaign objective.")

    if not 0 <= min_engagement_rate <= 1:
        raise ValueError("Invalid engagement rate.")

    if not isinstance(max_influencers, int) or max_influencers < 1:
        raise ValueError("Invalid influencer limit.")

    # Dynamic default for smaller campaign budgets
    if max_per_influencer is None:
        max_per_influencer = min(8000, total_budget)

    if not 0 <= min_per_influencer <= max_per_influencer <= total_budget:
        raise ValueError("Infeasible individual budget limits.")

    if (
        (audience_age_min is None)
        != (audience_age_max is None)
    ):
        raise ValueError("Provide both audience age limits.")

    if audience_age_min is not None:

        if not (
            isinstance(audience_age_min, int)
            and isinstance(audience_age_max, int)
            and 0 < audience_age_min <= audience_age_max
        ):
            raise ValueError("Invalid audience age range.")

    platform = preferred_platform.strip().casefold()

    if platform not in {
        "instagram", "youtube", "tiktok",
        "linkedin", "multi_platform"
    }:
        raise ValueError("Unsupported platform.")

    # Proposed default tiers from API contract
    if tier_preferences is None:
        tier_preferences = ["micro", "mid", "macro"]

    if isinstance(tier_preferences, str):
        tier_preferences = [tier_preferences]

    tiers = {
        tier.strip().casefold()
        for tier in tier_preferences
    }

    if not tiers or not tiers.issubset(
        {"nano", "micro", "mid", "macro"}
    ):
        raise ValueError("Invalid influencer tiers.")

    # 2. Generate extended ML predictions

    df = predict_extended_performance()

    total_candidates = len(df)

    removed_by_rule = {}

    # Helper function to track filtering
    def apply_filter(frame, condition, rule):

        filtered = frame.loc[condition].copy()

        removed_by_rule[rule] = (
            len(frame) - len(filtered)
        )

        return filtered

    # 3. Filter by niche

    if target_niches:

        if isinstance(target_niches, str):
            target_niches = [target_niches]

        niches = {
            niche.strip().casefold()
            for niche in target_niches
        }

        df = apply_filter(
            df,
            df["category"].str.casefold().isin(niches),
            "niche"
        )

    # 4. Filter by platform

    if platform != "multi_platform":

        df = apply_filter(
            df,
            df["platform"].str.casefold() == platform,
            "platform"
        )

    # 5. Filter by influencer tier

    df = apply_filter(
        df,
        df["tier"].str.casefold().isin(tiers),
        "tier"
    )

    # 6. Filter by engagement rate

    df = apply_filter(
        df,
        df["engagement_rate_decimal"]
        >= min_engagement_rate,
        "engagement"
    )

    # 7. Filter by affordability

    df = apply_filter(
        df,
        df["promotion_cost"].between(
            min_per_influencer,
            max_per_influencer
        ),
        "budget"
    )

    # 8. Filter by audience age overlap

    if audience_age_min is not None:

        age_match = (
            (
                df["audience_age_min"]
                <= audience_age_max
            )
            &
            (
                df["audience_age_max"]
                >= audience_age_min
            )
        )

        df = apply_filter(
            df,
            age_match,
            "audience_age"
        )

    # 9. Filter by audience location

    if audience_location:

        location = audience_location.strip().casefold()

        df = apply_filter(
            df,
            df["audience_location"].str.casefold()
            == location,
            "audience_location"
        )

    eligible_count = len(df)

    # 10. Goal-specific utility

    if goal == "awareness":

        df["utility"] = df["predicted_impressions"]

    elif goal == "engagement":

        df["utility"] = df["predicted_engagements"]

    else:

        df["utility"] = df["predicted_conversions"]

    # Utility obtained per INR 1,000 spent

    df["ranking_score"] = (
        1000 * df["utility"]
        / df["promotion_cost"]
    )

    # 11. Rank eligible influencers

    df = df.sort_values(
        ["ranking_score", "influencer_id"],
        ascending=[False, True]
    )

    if not return_all:

        df = df.head(max_influencers)

    df = df.reset_index(drop=True)

    df["rank"] = df.index + 1

    # 12. Generate recommendation explanations

    explanations = []

    for _, row in df.iterrows():

        explanations.append([

            f"Matches the selected {row['category']} niche "
            "or unrestricted niche requirements.",

            f"Estimated collaboration cost: "
            f"INR {row['promotion_cost']:,.0f}.",

            f"Predicted {goal} utility per INR 1000: "
            f"{row['ranking_score']:.2f}."

        ])

    df["explanations"] = explanations

    # 13. Generate filtering summary

    summary = {
        "is_synthetic": True,
        "goal": goal,
        "total_candidates": total_candidates,
        "eligible_count": eligible_count,
        "recommended_count": len(df),
        "removed_by_rule": removed_by_rule,
        "disclaimer": (
            "Predictions are based on synthetic data "
            "and are not guaranteed outcomes."
        )
    }

    return df, summary


# 14. Test the recommendation engine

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
        "tier",
        "promotion_cost",
        "predicted_impressions",
        "predicted_engagements",
        "predicted_conversions",
        "predicted_roas",
        "ranking_score"
    ]

    # Test all three campaign objectives

    for goal in [
        "awareness",
        "engagement",
        "conversions"
    ]:

        recommendations, summary = recommend_extended(
            goal=goal,
            **campaign
        )

        print(f"\nCAMPAIGN GOAL: {goal.upper()}")
        print("=" * 50)

        print(
            recommendations[columns]
            .to_string(index=False)
        )

        print("\nFilter summary:")

        for key, value in summary.items():
            print(f"{key}: {value}")

    # Test demographic filtering

    print("\nAUDIENCE TARGETING TEST")
    print("=" * 50)

    recommendations, summary = recommend_extended(
        goal="awareness",
        audience_age_min=18,
        audience_age_max=28,
        audience_location="Delhi",
        **campaign
    )

    if recommendations.empty:

        print("No influencers match all audience requirements.")

    else:

        print(
            recommendations[
                columns + [
                    "audience_age_min",
                    "audience_age_max",
                    "audience_location"
                ]
            ].to_string(index=False)
        )

    print("\nFilter summary:", summary)

    print("\nDisclosure: All predictions use synthetic data.")