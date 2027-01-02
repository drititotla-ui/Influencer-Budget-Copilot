
"""Dynamic budget reallocation schemas."""

from typing import Literal
from backend.schemas.active_plan import ActiveInvestmentPlan

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator
)

from backend.schemas.optimization import (
    OptimizationRequest
)

from backend.schemas.performance import (
    PerformanceEntry
)


class CompletedStage(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        allow_inf_nan=False
    )

    stage: int = Field(ge=1, le=3)

    is_simulated: bool

    entries: list[PerformanceEntry] = Field(
        min_length=1
    )


class ReallocationRequest(OptimizationRequest):

    completed_stages: list[CompletedStage] = Field(
        min_length=1,
        max_length=3
    )

    allow_repeat: bool = True

    @model_validator(mode="after")
    def validate_completed_stages(self):

        stage_numbers = [
            stage.stage
            for stage in self.completed_stages
        ]

        expected = list(
            range(1, len(stage_numbers) + 1)
        )

        if stage_numbers != expected:

            raise ValueError(
                "Completed stages must be submitted "
                "in sequential order starting at Stage 1."
            )

        return self


class RevisedAllocation(BaseModel):

    influencer_id: str

    category: str

    allocated_budget: float

    is_repeat: bool

    previous_spend: float

    performance_factor: float

    updated_utility: float

    rationale: str


class ReallocationResponse(BaseModel):

    is_synthetic: Literal[True] = True

    is_simulated: bool

    goal: str

    completed_stage: int

    stage_decision: Literal[
        "advance",
        "hold",
        "pause"
    ]

    total_budget: float

    cumulative_spent: float

    remaining_budget: float

    reallocated_total: float

    unallocated_reserve: float

    future_collaborations: int = 0

    repeat_collaborations: int = 0

    allocations: list[RevisedAllocation]
    active_plan: ActiveInvestmentPlan

    rationale: str

    disclaimer: str
