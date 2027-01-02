
"""Risk-aware adaptive staged investment planning."""

import numpy as np

from scipy.optimize import milp, Bounds, LinearConstraint

from model_extended import load_extended_model
from model import FEATURES
from optimization_extended import optimize_extended


# 1. Estimate uncertainty using Random Forest trees

def assess_prediction_risk(selected, goal):

    targets = {
        "awareness": "actual_impressions",
        "engagement": "actual_engagements",
        "conversions": "actual_conversions"
    }

    if goal not in targets:
        raise ValueError("Unsupported campaign goal.")

    bundle = load_extended_model()

    pipeline = bundle["models"][targets[goal]]

    transformed = pipeline.named_steps[
        "preprocess"
    ].transform(selected[FEATURES])

    forest = pipeline.named_steps["regressor"]

    tree_predictions = np.array([
        tree.predict(transformed)
        for tree in forest.estimators_
    ])

    means = tree_predictions.mean(axis=0)
    deviations = tree_predictions.std(axis=0)

    relative_uncertainty = (
        deviations / np.maximum(means, 1)
    )

    # Convert uncertainty into a bounded heuristic score
    uncertainty_scores = (
        relative_uncertainty
        / (1 + relative_uncertainty)
    )

    uncertainty_scores = np.where(
        means <= 0,
        1.0,
        uncertainty_scores
    )

    result = selected.copy()

    result["uncertainty_score"] = uncertainty_scores

    result["confidence_proxy"] = (
        1 - uncertainty_scores
    )

    return result


# 2. Determine adaptive investment percentages

def calculate_stage_shares(selected, risk_tolerance):

    base_testing = {
        "low": 0.35,
        "medium": 0.20,
        "high": 0.15
    }

    if risk_tolerance not in base_testing:
        raise ValueError("Invalid risk tolerance.")

    costs = selected["allocated_budget"]

    total = float(costs.sum())

    if total <= 0:
        raise ValueError("Invalid allocation total.")

    average_uncertainty = float(
        np.average(
            selected["uncertainty_score"],
            weights=costs
        )
    )

    # Measure concentration of spending in one category
    category_shares = (
        selected.groupby("category")[
            "allocated_budget"
        ].sum() / total
    )

    concentration = float(category_shares.max())

    # Increase testing when uncertainty or
    # category concentration increases

    adjustment = (
        0.12 * (average_uncertainty - 0.25)
        + 0.08 * (concentration - 0.50)
    )

    testing = float(np.clip(
        base_testing[risk_tolerance] + adjustment,
        0.15,
        0.40
    ))

    expansion = 0.30

    scaling = 1 - testing - expansion

    return {
        "testing": testing,
        "expansion": expansion,
        "scaling": scaling,
        "average_uncertainty": average_uncertainty,
        "category_concentration": concentration
    }


# 3. Create the adaptive staged plan

def create_adaptive_plan(
    selected,
    summary,
    risk_tolerance="medium",
    *,
    start_stage=1,
    end_stage=3
):

    if not 1 <= start_stage <= end_stage <= 3:
        raise ValueError("Invalid investment stage range.")

    if selected.empty:
        raise ValueError("No selected influencers.")

    if selected["influencer_id"].duplicated().any():
        raise ValueError("Duplicate influencers.")

    selected = assess_prediction_risk(
        selected,
        summary["goal"]
    ).reset_index(drop=True)

    risk = calculate_stage_shares(
        selected,
        risk_tolerance
    )

    costs = selected[
        "allocated_budget"
    ].to_numpy(dtype=float)

    total = float(costs.sum())

    if not np.isfinite(costs).all() or (costs <= 0).any():
        raise ValueError("Invalid collaboration costs.")

    if not np.isclose(
        total,
        summary["total_allocated"],
        atol=0.01,
        rtol=0
    ):
        raise ValueError("Allocation totals do not match.")

    n = len(selected)

    # Use fewer active stages if necessary
    k = min(end_stage - start_stage + 1, n)

    stage_names = [
        "Testing",
        "Expansion",
        "Scaling"
    ]

    shares = np.array([
        risk["testing"],
        risk["expansion"],
        risk["scaling"]
    ][start_stage - 1:start_stage - 1 + k])

    shares = shares / shares.sum()

    # Binary stage assignment and deviation variables

    size = n * k + k

    rows = []
    lower = []
    upper = []

    def add_constraint(row, lb, ub):

        rows.append(row)
        lower.append(lb)
        upper.append(ub)

    # Assign each influencer exactly once

    for i in range(n):

        row = np.zeros(size)

        row[i * k:(i + 1) * k] = 1

        add_constraint(row, 1, 1)

    # Stage budget constraints

    for s in range(k):

        # Every active stage receives a creator

        row = np.zeros(size)

        row[s:n * k:k] = 1

        add_constraint(row, 1, np.inf)

        # Positive deviation from desired share

        row = np.zeros(size)

        row[s:n * k:k] = costs / total

        row[n * k + s] = -1

        add_constraint(
            row, -np.inf, shares[s]
        )

        # Negative deviation from desired share

        row = np.zeros(size)

        row[s:n * k:k] = -costs / total

        row[n * k + s] = -1

        add_constraint(
            row, -np.inf, -shares[s]
        )

    # Minimize deviation from adaptive stage shares

    result = milp(
        c=np.r_[
            np.zeros(n * k),
            np.ones(k)
        ],
        integrality=np.r_[
            np.ones(n * k),
            np.zeros(k)
        ],
        bounds=Bounds(
            np.zeros(size),
            np.r_[
                np.ones(n * k),
                np.full(k, np.inf)
            ]
        ),
        constraints=LinearConstraint(
            np.array(rows),
            lower,
            upper
        )
    )

    if not result.success:
        raise RuntimeError(
            f"Adaptive planning failed: {result.message}"
        )

    assignment = (
        result.x[:n * k]
        .reshape(n, k) > 0.5
    )

    if not (assignment.sum(axis=1) == 1).all():
        raise RuntimeError("Invalid stage assignment.")

    stages = []

    goal_metrics = {
        "awareness": "impressions",
        "engagement": "engagements",
        "conversions": "conversions"
    }

    metric = goal_metrics[summary["goal"]]

    # 4. Generate complete stage information

    for s in range(k):

        creators = selected.loc[
            assignment[:, s]
        ]

        budget = float(
            creators["allocated_budget"].sum()
        )

        revenue = float(
            creators["predicted_revenue"].sum()
        )

        stage = {
            "stage": start_stage + s,

            "name": stage_names[start_stage + s - 1],

            "target_budget": round(
                total * shares[s], 2
            ),

            "budget": budget,

            "share_of_allocated": budget / total,

            "predicted_views": int(
                creators["predicted_views"].sum()
            ),

            "predicted_impressions": int(
                creators["predicted_impressions"].sum()
            ),

            "predicted_engagements": int(
                creators["predicted_engagements"].sum()
            ),

            "predicted_conversions": int(
                creators["predicted_conversions"].sum()
            ),

            "predicted_revenue": round(revenue, 2),

            "predicted_roas": round(
                revenue / budget, 4
            ),

            "rationale": (
                "Allocation based on risk tolerance, "
                "prediction uncertainty and fixed "
                "collaboration costs."
            ),

            "gate_criteria": (
                f"Proposed advancement target: "
                f"achieve at least 90% of predicted "
                f"{metric} without stage overspending."
            ),

            "allocations": [
                {
                    "influencer_id": row["influencer_id"],

                    "budget": float(
                        row["allocated_budget"]
                    ),

                    "uncertainty_score": round(
                        row["uncertainty_score"], 4
                    ),

                    "confidence_proxy": round(
                        row["confidence_proxy"], 4
                    )
                }
                for _, row in creators.iterrows()
            ]
        }

        stages.append(stage)

    # 5. Verify budget consistency

    planned_total = sum(
        stage["budget"] for stage in stages
    )

    if not np.isclose(
        planned_total,
        total,
        atol=0.01,
        rtol=0
    ):
        raise RuntimeError("Stage budget mismatch.")

    if planned_total > summary["total_budget"] + 0.01:
        raise RuntimeError("Campaign budget exceeded.")

    return {
        "is_synthetic": True,

        "goal": summary["goal"],

        "risk_tolerance": risk_tolerance,

        "average_uncertainty": (
            risk["average_uncertainty"]
        ),

        "confidence_proxy": (
            1 - risk["average_uncertainty"]
        ),

        "category_concentration": (
            risk["category_concentration"]
        ),

        "total_budget": summary["total_budget"],

        "total_allocated": total,

        "unallocated_reserve": (
            summary["unallocated_reserve"]
        ),

        "stages": stages,

        "disclaimer": (
            "Synthetic predictions and provisional "
            "investment recommendations. Confidence "
            "scores are uncalibrated heuristics."
        )
    }


# 6. Test all three risk tolerance levels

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

    for tolerance in ["low", "medium", "high"]:

        plan = create_adaptive_plan(
            selected,
            summary,
            risk_tolerance=tolerance
        )

        print(
            f"\nRISK TOLERANCE: {tolerance.upper()}"
        )

        print("=" * 55)

        print(
            "Average uncertainty:",
            round(plan["average_uncertainty"], 4)
        )

        print(
            "Confidence proxy:",
            round(plan["confidence_proxy"], 4)
        )

        print(
            "Category concentration:",
            round(plan["category_concentration"], 4)
        )

        for stage in plan["stages"]:

            print(
                f"\nStage {stage['stage']}: "
                f"{stage['name']}"
            )

            print(
                f"Target budget: "
                f"INR {stage['target_budget']:,.2f}"
            )

            print(
                f"Allocated budget: "
                f"INR {stage['budget']:,.2f}"
            )

            print(
                f"Budget share: "
                f"{stage['share_of_allocated'] * 100:.2f}%"
            )

            print(
                "Predicted impressions:",
                stage["predicted_impressions"]
            )

            print("Influencers:")

            for row in stage["allocations"]:

                print(
                    f"  {row['influencer_id']} | "
                    f"INR {row['budget']:,.2f} | "
                    f"Uncertainty: "
                    f"{row['uncertainty_score']:.4f}"
                )

        print("\nTotal allocated:", plan["total_allocated"])
        print("Reserve:", plan["unallocated_reserve"])

    print(
        "\nDisclosure: All predictions are synthetic. "
        "Confidence scores are heuristic estimates."
    )
