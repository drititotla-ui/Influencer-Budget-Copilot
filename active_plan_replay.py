"""Reconstruct and validate active investment plans."""

import math

from optimization_extended import optimize_extended
from staged_plan_extended import create_adaptive_plan
from model_extended import predict_extended_performance
from performance_extended import evaluate_extended
from reallocation_extended import reallocate_extended
from active_plan import build_remaining_plan


def replay_active_plan(
    campaign,
    completed_stages,
    selected_influencer_ids=None,
    allow_repeat=True,
    profiles=None,
    bundle=None
):

    # 1. Extract analytical campaign settings

    settings = {
        key: value
        for key, value in campaign.items()
        if key not in {
            "campaign_name",
            "campaign_category",
            "duration_weeks",
            "risk_tolerance"
        }
    }

    # 2. Reconstruct the initial investment plan

    selected, summary = optimize_extended(
        **settings,
        selected_influencer_ids=selected_influencer_ids
    )

    active_plan = create_adaptive_plan(
        selected,
        summary,
        risk_tolerance=campaign.get(
            "risk_tolerance", "medium"
        )
    )

    predictions = predict_extended_performance(
        influencers=profiles,
        bundle=bundle
    )

    evaluations = []
    cumulative_spent = 0.0
    latest_result = None

    # 3. Replay completed stages sequentially

    for expected_number, completed in enumerate(
        completed_stages, start=1
    ):

        stage_number = completed["stage"]

        if stage_number != expected_number:
            raise ValueError("Invalid stage sequence.")

        if (
            evaluations
            and evaluations[-1]["stage_decision"]
            != "advance"
        ):
            raise ValueError(
                "Cannot continue after a hold or pause."
            )

        stage = next(
            (
                row for row in active_plan["stages"]
                if row["stage"] == stage_number
            ),
            None
        )

        if stage is None:
            raise ValueError(
                "Stage does not exist in the active plan."
            )

        end_stage = active_plan["stages"][-1]["stage"]

        expected_allocations = {
            row["influencer_id"]: row["budget"]
            for row in stage["allocations"]
        }

        entries = completed["entries"]

        # 4. Validate the latest authorized allocations

        for entry in entries:

            influencer_id = entry["influencer_id"]

            if influencer_id not in expected_allocations:
                raise ValueError(
                    f"{influencer_id} is not allocated "
                    "to this stage in the active plan."
                )

            if not math.isclose(
                entry["planned_spend"],
                expected_allocations[influencer_id],
                abs_tol=0.01,
                rel_tol=0
            ):
                raise ValueError(
                    "Planned spending does not match "
                    "the active investment plan."
                )

        # 5. Evaluate completed stage performance

        evaluation = evaluate_extended(
            plan=active_plan,
            selected=predictions,
            stage_number=stage_number,
            entries=entries,
            prior_cumulative_spent=cumulative_spent,
            is_simulated=completed["is_simulated"]
        )

        evaluations.append(evaluation)

        cumulative_spent = evaluation["cumulative_spent"]

        # 6. Reallocate only remaining funds

        latest_result = reallocate_extended(
            campaign=settings,
            evaluations=evaluations,
            allow_repeat=allow_repeat
        )

        # 7. Generate the latest active plan

        active_plan = build_remaining_plan(
            campaign=campaign,
            reallocation=latest_result,
            end_stage=end_stage,
            allow_repeat=allow_repeat,
            profiles=profiles,
            bundle=bundle
        )

        latest_result["active_plan"] = active_plan

    return (
        active_plan,
        predictions,
        evaluations,
        latest_result
    )