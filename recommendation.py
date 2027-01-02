"""Campaign-specific influencer filtering and recommendations."""

from model import rank_influencers


def recommend_influencers(
    total_budget,
    target_niches=None,
    preferred_platform="multi_platform",
    min_engagement_rate=0.02,
    max_influencers=8,
    max_per_influencer=None
):
    # Validate campaign inputs
    if total_budget <= 0:
        raise ValueError("Total budget must be positive.")

    if not 0 <= min_engagement_rate <= 1:
        raise ValueError("Engagement rate must be between 0 and 1.")

    if max_influencers < 1:
        raise ValueError("At least one influencer must be allowed.")

    if max_per_influencer is None:
        max_per_influencer = total_budget

    if max_per_influencer <= 0:
        raise ValueError("Maximum influencer budget must be positive.")

    max_per_influencer = min(
        max_per_influencer, total_budget
    )

    # Load predictions and existing ranking
    df = rank_influencers()

    total_candidates = len(df)

    # Convert percentage engagement rates to decimals
    df["engagement_rate_decimal"] = (
        df["engagement_rate"] / 100
    )

    # Filter by campaign niches
    if target_niches:
        if isinstance(target_niches, str):
            target_niches = [target_niches]

        niches = [
            niche.strip().casefold()
            for niche in target_niches
        ]

        df = df[
            df["category"].str.casefold().isin(niches)
        ]

    # Filter by preferred platform
    platform = preferred_platform.strip().casefold()

    if platform != "multi_platform":
        df = df[
            df["platform"].str.casefold() == platform
        ]

    # Filter by engagement rate
    df = df[
        df["engagement_rate_decimal"]
        >= min_engagement_rate
    ]

    # Filter by affordability
    df = df[
        df["promotion_cost"] <= max_per_influencer
    ]

    eligible_count = len(df)

    # Select top-ranked eligible influencers
    df = df.sort_values(
        ["ranking_score", "influencer_id"],
        ascending=[False, True]
    ).head(max_influencers).copy()

    df = df.reset_index(drop=True)
    df["rank"] = df.index + 1

    print("Total candidates:", total_candidates)
    print("Eligible influencers:", eligible_count)
    print("Recommended influencers:", len(df))

    return df


if __name__ == "__main__":

    recommendations = recommend_influencers(
        total_budget=25000,
        target_niches=["Beauty", "Skincare"],
        preferred_platform="Instagram",
        min_engagement_rate=0.02,
        max_influencers=8,
        max_per_influencer=8000
    )

    print("\nCampaign Recommendations:\n")

    if recommendations.empty:
        print("No eligible influencers found.")
    else:
        columns = [
            "rank",
            "influencer_id",
            "influencer_name",
            "category",
            "platform",
            "promotion_cost",
            "predicted_views",
            "predicted_engagements",
            "ranking_score"
        ]

        print(
            recommendations[columns].to_string(index=False)
        )

    print("\nDisclosure: Predictions use synthetic data.")