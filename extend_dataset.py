"""Extend the original MATLAB-generated synthetic datasets."""

from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
OUTPUT = DATA / "extended"

rng = np.random.default_rng(42)


def classify_tier(followers):

    return np.select(
        [
            followers < 10000,
            followers < 100000,
            followers < 500000
        ],
        [
            "nano",
            "micro",
            "mid"
        ],
        default="macro"
    )


# 1. Load original datasets

influencers = pd.read_csv(DATA / "influencers.csv")

history = pd.read_csv(
    DATA / "historical_campaigns.csv"
)

original_profiles = len(influencers)
original_history = len(history)


# 2. Add influencer tiers

influencers["tier"] = classify_tier(
    influencers["followers"]
)


# 3. Generate synthetic audience demographics

age_ranges = np.array([
    [18, 24],
    [18, 34],
    [25, 34],
    [25, 44],
    [35, 54],
    [18, 44]
])

age_indices = rng.integers(
    0,
    len(age_ranges),
    size=len(influencers)
)

influencers["audience_age_min"] = (
    age_ranges[age_indices, 0]
)

influencers["audience_age_max"] = (
    age_ranges[age_indices, 1]
)


# 4. Generate synthetic primary audience locations

locations = [
    "Delhi",
    "Mumbai",
    "Bengaluru",
    "Hyderabad",
    "Chennai",
    "Kolkata",
    "Pune"
]

influencers["audience_location"] = rng.choice(
    locations,
    size=len(influencers)
)


# 5. Add demographics to historical campaign data

metadata = influencers[
    [
        "influencer_id",
        "audience_age_min",
        "audience_age_max",
        "audience_location"
    ]
]

history = history.merge(
    metadata,
    on="influencer_id",
    how="left",
    validate="many_to_one"
)

history["tier"] = classify_tier(
    history["followers"]
)


# 6. Simulate impressions separately from views

impression_multiplier = rng.uniform(
    1.1,
    1.8,
    size=len(history)
)

history["actual_impressions"] = np.maximum(
    np.ceil(
        history["actual_views"]
        * impression_multiplier
    ),
    history["actual_engagements"]
).astype(int)


# 7. Simulate campaign conversions

# These rates are fictional simulation assumptions.
# They are not measured industry conversion rates.

conversion_rates = {
    "Skincare": 0.035,
    "Beauty": 0.030,
    "Lifestyle": 0.020,
    "Fashion": 0.028,
    "Fitness": 0.025,
    "Technology": 0.018,
    "Food": 0.022
}

base_rates = (
    history["category"]
    .map(conversion_rates)
    .fillna(0.02)
    .to_numpy()
)

conversion_probability = np.clip(
    base_rates * rng.uniform(
        0.6,
        1.4,
        size=len(history)
    ),
    0,
    1
)

history["actual_conversions"] = rng.binomial(
    history["actual_engagements"].to_numpy(dtype=int),
    conversion_probability
)


# 8. Simulate campaign revenue

# Fictional average order values in INR

order_values = {
    "Skincare": 1200,
    "Beauty": 1000,
    "Lifestyle": 1500,
    "Fashion": 1800,
    "Fitness": 2000,
    "Technology": 3500,
    "Food": 600
}

average_order_value = (
    history["category"]
    .map(order_values)
    .fillna(1000)
    .to_numpy()
)

simulated_order_value = (
    average_order_value
    * rng.uniform(
        0.8,
        1.2,
        size=len(history)
    )
)

history["actual_revenue"] = np.round(
    history["actual_conversions"]
    * simulated_order_value,
    2
)


# 9. Calculate expenditure and revenue-based returns

# Assume expenditure equals the historical
# promotion cost for one paid collaboration.

history["actual_spend"] = history["promotion_cost"]

history["actual_roas"] = (
    history["actual_revenue"]
    / history["actual_spend"]
).round(4)


# 10. Synthetic data disclosure

influencers["is_synthetic"] = True
history["is_synthetic"] = True


# 11. Validate extended datasets

assert len(influencers) == original_profiles
assert len(history) == original_history

assert influencers["influencer_id"].is_unique
assert history["campaign_id"].is_unique

assert not influencers.isna().any().any()
assert not history.isna().any().any()

assert (
    history["actual_conversions"]
    <= history["actual_engagements"]
).all()

assert (
    history["actual_impressions"]
    >= history["actual_views"]
).all()

assert (
    history["actual_impressions"]
    >= history["actual_engagements"]
).all()

assert (history["actual_revenue"] >= 0).all()
assert (history["actual_spend"] > 0).all()


# 12. Save separately from original datasets

OUTPUT.mkdir(parents=True, exist_ok=True)

influencers.to_csv(
    OUTPUT / "influencers.csv",
    index=False
)

history.to_csv(
    OUTPUT / "historical_campaigns.csv",
    index=False
)


# 13. Display results

print("\nEXTENDED DATASET GENERATED")
print("=" * 45)

print("Influencer profiles:", len(influencers))
print("Historical campaigns:", len(history))

print("\nInfluencer tier distribution:")
print(influencers["tier"].value_counts())

print("\nExtended influencer columns:")
print(influencers.columns.tolist())

print("\nExtended campaign columns:")
print(history.columns.tolist())

print("\nSample influencer profiles:")
print(
    influencers[
        [
            "influencer_id",
            "followers",
            "tier",
            "audience_age_min",
            "audience_age_max",
            "audience_location"
        ]
    ].head().to_string(index=False)
)

print("\nSample historical campaign outcomes:")
print(
    history[
        [
            "campaign_id",
            "actual_impressions",
            "actual_engagements",
            "actual_conversions",
            "actual_revenue",
            "actual_spend",
            "actual_roas"
        ]
    ].head().to_string(index=False)
)

print("\nSaved extended datasets in:", OUTPUT)

print("\nAll validation checks passed.")

print(
    "Disclosure: All added demographic and "
    "financial information is synthetic."
)