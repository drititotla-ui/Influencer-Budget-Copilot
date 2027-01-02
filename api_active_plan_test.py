"""End-to-end active investment plan testing."""

import math

import api_smoke_test as smoke

from model_extended import predict_extended_performance
from performance_extended import simulate_stage


print("\nACTIVE PLAN API TESTING")
print("=" * 55)

campaign = smoke.campaign
original_plan = smoke.optimization["staged_plan"]

active_plan = original_plan

original_stage2_ids = {
    row["influencer_id"]
    for stage in original_plan["stages"]
    if stage["stage"] == 2
    for row in stage["allocations"]
}

original_campaign_ids = {
    row["influencer_id"]
    for stage in original_plan["stages"]
    for row in stage["allocations"]
}

profiles = predict_extended_performance()

history = []
cumulative_spent = 0.0


# Complete all three stages using the latest active plan

for stage_number in [1, 2, 3]:

    stage = next(
        row for row in active_plan["stages"]
        if row["stage"] == stage_number
    )

    entries = simulate_stage(
        profiles,
        stage,
        factor=1.05
    )

    budgets = {
        row["influencer_id"]: row["budget"]
        for row in stage["allocations"]
    }

    for entry in entries:

        entry["planned_spend"] = float(
            budgets[entry["influencer_id"]]
        )

    context = {
        "campaign": campaign,
        "selected_influencer_ids": [],
        "completed_stages": list(history),
        "allow_repeat": True
    }

    payload = {
        "stage": stage_number,
        "goal": campaign["goal"],
        "total_budget": campaign["total_budget"],
        "prior_cumulative_spent": cumulative_spent,
        "is_simulated": True,
        "has_next_stage": any(
            row["stage"] > stage_number
            for row in active_plan["stages"]
        ),
        "entries": entries,
        "plan_context": context
    }

    # Explicitly verify a newly introduced Stage 2 influencer

    target_index = 0
    new_influencer_id = None

    if stage_number == 2:

        new_ids = set(budgets) - original_stage2_ids

        assert new_ids, (
            "Regression scenario did not introduce "
            "a different Stage 2 influencer."
        )

        entirely_new_ids = new_ids - original_campaign_ids

        new_influencer_id = sorted(
            entirely_new_ids or new_ids
        )[0]

        target_index = next(
            i for i, entry in enumerate(entries)
            if entry["influencer_id"] == new_influencer_id
        )

        print("\nOriginal Stage 2 influencers:",
              sorted(original_stage2_ids))
        print("Revised Stage 2 influencers:", sorted(budgets))
        print("New Stage 2 influencer:", new_influencer_id)
        print("New to entire original plan:",
              new_influencer_id not in original_campaign_ids)
        print("Revised allocation:",
              budgets[new_influencer_id])

    # Test invalid submissions during Stages 1 and 2

    if stage_number in (1, 2):

        print(f"\nSTAGE {stage_number} VALIDATION TESTING")

        invalid_payload = payload.copy()
        invalid_payload.pop("plan_context")

        error = smoke.call_api(
            "/api/performance/evaluate",
            invalid_payload,
            expected_status=422
        )

        assert error["error"]["code"] == "VALIDATION_ERROR"

        print("\nMissing active plan context: PASSED")

        invalid_entries = [
            dict(entry) for entry in entries
        ]

        invalid_entries[target_index]["planned_spend"] += 1

        error = smoke.call_api(
            "/api/performance/evaluate",
            {
                **payload,
                "entries": invalid_entries
            },
            expected_status=422
        )

        assert error["error"]["code"] == "VALIDATION_ERROR"

        print("Incorrect planned expenditure: PASSED")

        unauthorized_id = next(
            creator_id
            for creator_id in profiles["influencer_id"]
            if creator_id not in budgets
        )

        invalid_entries = [
            dict(entry) for entry in entries
        ]

        invalid_entries[target_index]["influencer_id"] = unauthorized_id

        error = smoke.call_api(
            "/api/performance/evaluate",
            {
                **payload,
                "entries": invalid_entries
            },
            expected_status=422
        )

        assert error["error"]["code"] == "VALIDATION_ERROR"

        print("Unauthorized influencer rejection: PASSED")

    # Evaluate the current stage

    evaluation = smoke.call_api(
        "/api/performance/evaluate",
        payload
    )

    assert evaluation["stage_decision"] == "advance"

    if stage_number == 2:

        accepted = next(
            row for row in evaluation["evaluations"]
            if row["influencer_id"] == new_influencer_id
        )

        assert math.isclose(
            accepted["planned_spend"],
            budgets[new_influencer_id],
            abs_tol=0.01,
            rel_tol=0
        )

        print("New Stage 2 influencer acceptance: PASSED")
        print("Correct revised allocation validation: PASSED")

    cumulative_spent = evaluation["cumulative_spent"]

    history.append({
        "stage": stage_number,
        "is_simulated": True,
        "entries": entries
    })

    # Generate the latest revised investment plan

    result = smoke.call_api(
        "/api/budgets/reallocate",
        {
            "campaign": campaign,
            "selected_influencer_ids": [],
            "completed_stages": history,
            "allow_repeat": True
        }
    )

    active_plan = result["active_plan"]

    remaining_stages = [
        row["stage"]
        for row in active_plan["stages"]
    ]

    assert remaining_stages == list(
        range(stage_number + 1, 4)
    )

    assert math.isclose(
        result["cumulative_spent"],
        cumulative_spent,
        abs_tol=0.01
    )

    assert math.isclose(
        cumulative_spent
        + active_plan["total_allocated"]
        + active_plan["unallocated_reserve"],
        campaign["total_budget"],
        abs_tol=0.01
    )

    assert math.isclose(
        sum(
            row["budget"]
            for row in active_plan["stages"]
        ),
        active_plan["total_allocated"],
        abs_tol=0.01
    )

    print(f"\nSTAGE {stage_number} COMPLETED")
    print("Active plan validation: PASSED")
    print("Performance evaluation: PASSED")
    print("Budget reallocation: PASSED")
    print("Budget consistency: PASSED")
    print("Cumulative spent:", cumulative_spent)
    print("Remaining stages:", remaining_stages)
    print("Remaining budget:", result["remaining_budget"])
    print("Future allocation:", result["reallocated_total"])
    print("Reserve:", result["unallocated_reserve"])


# Verify campaign completion

assert active_plan["stages"] == []
assert active_plan["total_allocated"] == 0

print("\n" + "=" * 55)
print("COMPLETE ACTIVE PLAN API WORKFLOW PASSED.")
print("=" * 55)