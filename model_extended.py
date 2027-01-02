"""Extended Random Forest models for synthetic campaign predictions."""

from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

from sklearn.model_selection import GroupShuffleSplit

from model import prepare_data, _pipeline, FEATURES


ROOT = Path(__file__).resolve().parent

DATA = ROOT / "data" / "extended"

MODEL_PATH = ROOT / "trained_model_extended.joblib"

TARGETS = [
    "actual_views",
    "actual_engagements",
    "actual_impressions",
    "actual_conversions",
    "actual_revenue"
]


# 1. Load and validate historical campaign data

def load_extended_history():

    history = pd.read_csv(
        DATA / "historical_campaigns.csv"
    )

    history = prepare_data(
        history,
        historical=True
    )

    for target in TARGETS:

        if target not in history.columns:
            raise ValueError(
                f"Missing target: {target}"
            )

        history[target] = pd.to_numeric(
            history[target],
            errors="coerce"
        )

    values = history[TARGETS].to_numpy(dtype=float)

    if not np.isfinite(values).all():
        raise ValueError("Invalid training values.")

    if (values < 0).any():
        raise ValueError("Negative training values.")

    if (
        history["actual_conversions"]
        > history["actual_engagements"]
    ).any():
        raise ValueError("Invalid conversion counts.")

    if (
        history["actual_impressions"]
        < history["actual_views"]
    ).any():
        raise ValueError("Invalid impression counts.")

    if (
        history["actual_engagements"]
        > history["actual_impressions"]
    ).any():
        raise ValueError("Invalid engagement counts.")

    return history


# 2. Generate logically consistent predictions

def predict_targets(df, models):

    predictions = {}

    for target in TARGETS:

        values = models[target].predict(
            df[FEATURES]
        )

        predictions[target] = np.maximum(
            values, 0
        )

    # Count predictions must be whole numbers
    for target in TARGETS:

        if target != "actual_revenue":

            predictions[target] = np.rint(
                predictions[target]
            ).astype(int)

    # Impressions must not be below views or engagements
    predictions["actual_impressions"] = np.maximum(
        predictions["actual_impressions"],
        np.maximum(
            predictions["actual_views"],
            predictions["actual_engagements"]
        )
    )

    # Conversions cannot exceed engagements
    predictions["actual_conversions"] = np.minimum(
        predictions["actual_conversions"],
        predictions["actual_engagements"]
    )

    # Revenue is zero when predicted conversions are zero
    predictions["actual_revenue"] = np.where(
        predictions["actual_conversions"] == 0,
        0,
        predictions["actual_revenue"]
    ).round(2)

    return predictions


# 3. Train and evaluate the extended models

def train_extended_model():

    history = load_extended_history()

    splitter = GroupShuffleSplit(
        n_splits=1,
        test_size=0.2,
        random_state=42
    )

    train_idx, test_idx = next(
        splitter.split(
            history,
            groups=history["influencer_id"]
        )
    )

    train = history.iloc[train_idx]

    test = history.iloc[test_idx]

    # Verify no influencer overlap
    assert set(train["influencer_id"]).isdisjoint(
        set(test["influencer_id"])
    )

    evaluation_models = {}

    final_models = {}

    metrics = {}

    # Train models using only training records
    for target in TARGETS:

        print(f"Training model: {target}")

        evaluation_models[target] = (
            _pipeline().fit(
                train[FEATURES],
                train[target]
            )
        )

    # Evaluate using unseen influencer records
    predictions = predict_targets(
        test,
        evaluation_models
    )

    for target in TARGETS:

        actual = test[target]

        predicted = predictions[target]

        metrics[target] = {

            "R2": float(
                r2_score(actual, predicted)
            ),

            "MAE": float(
                mean_absolute_error(
                    actual, predicted
                )
            ),

            "RMSE": float(
                np.sqrt(
                    mean_squared_error(
                        actual, predicted
                    )
                )
            )
        }

    # Train final deployment models on all records
    for target in TARGETS:

        final_models[target] = (
            _pipeline().fit(
                history[FEATURES],
                history[target]
            )
        )

    bundle = {
        "models": final_models,
        "metrics": metrics,
        "features": FEATURES,
        "targets": TARGETS,
        "train_rows": len(train),
        "test_rows": len(test),
        "is_synthetic": True
    }

    joblib.dump(bundle, MODEL_PATH)

    return bundle


# 4. Load the saved extended model

def load_extended_model():

    if not MODEL_PATH.exists():

        raise FileNotFoundError(
            "Extended model not found. "
            "Run model_extended.py first."
        )

    # Only load our locally generated trusted model
    return joblib.load(MODEL_PATH)


# 5. Predict influencer campaign performance

def predict_extended_performance(
    influencers=None,
    bundle=None
):

    if influencers is None:

        influencers = pd.read_csv(
            DATA / "influencers.csv"
        )

    df = prepare_data(influencers)

    if bundle is None:

        bundle = load_extended_model()

    predictions = predict_targets(
        df,
        bundle["models"]
    )

    for target in TARGETS:

        column = target.replace(
            "actual_",
            "predicted_"
        )

        df[column] = predictions[target]

    # Convert historical engagement percentage
    # into API-compatible decimal format
    df["engagement_rate_decimal"] = (
        df["engagement_rate"] / 100
    )

    # Calculate predicted ROAS
    df["predicted_roas"] = (
        df["predicted_revenue"]
        / df["promotion_cost"]
    ).round(4)

    # Cost per engagement
    df["cost_per_engagement"] = (
        df["promotion_cost"]
        / df["predicted_engagements"].replace(
            0, np.nan
        )
    ).round(2)

    # Cost per conversion
    df["cost_per_conversion"] = (
        df["promotion_cost"]
        / df["predicted_conversions"].replace(
            0, np.nan
        )
    ).round(2)

    # Cost per thousand impressions
    df["predicted_cpm"] = (
        1000 * df["promotion_cost"]
        / df["predicted_impressions"].replace(
            0, np.nan
        )
    ).round(2)

    df["is_synthetic"] = True

    return df


# 6. Execute training and display results

if __name__ == "__main__":

    print("\nEXTENDED RANDOM FOREST MODEL")
    print("=" * 50)

    bundle = train_extended_model()

    print("\nTraining rows:", bundle["train_rows"])

    print("Testing rows:", bundle["test_rows"])

    print("\nHELD-OUT MODEL METRICS")
    print("=" * 50)

    for target, metrics in bundle["metrics"].items():

        print(
            f"{target}: "
            f"R2={metrics['R2']:.4f}, "
            f"MAE={metrics['MAE']:.2f}, "
            f"RMSE={metrics['RMSE']:.2f}"
        )

    predictions = predict_extended_performance(
        bundle=bundle
    )

    columns = [
        "influencer_id",
        "category",
        "predicted_views",
        "predicted_engagements",
        "predicted_impressions",
        "predicted_conversions",
        "predicted_revenue",
        "predicted_roas"
    ]

    print("\nSAMPLE EXTENDED PREDICTIONS")
    print("=" * 50)

    print(
        predictions[columns]
        .head(10)
        .to_string(index=False)
    )

    print("\nTotal influencer predictions:", len(predictions))

    print("\nSaved extended model:", MODEL_PATH)

    print(
        "\nDisclosure: All models are trained "
        "on synthetic data. Predictions are not "
        "guaranteed real-world outcomes."
    )