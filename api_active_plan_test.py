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

    # Test invalid submissions during Stage 2

    if stage_number == 2:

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

        invalid_entries[0]["planned_spend"] += 1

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

        invalid_entries[0]["influencer_id"] = unauthorized_id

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