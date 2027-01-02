"""Schemas for revised active investment plans."""

from typing import Literal

from pydantic import BaseModel, Field

from backend.schemas.optimization import InvestmentStage


class ActivePlanConstraints(BaseModel):

    max_influencers: int = Field(ge=1)

    min_per_influencer: float = Field(ge=0)

    max_per_influencer: float | None

    allow_repeat: bool


class ActiveInvestmentPlan(BaseModel):

    is_synthetic: Literal[True] = True

    is_simulated: bool

    goal: Literal[
        "awareness",
        "engagement",
        "conversions"
    ]

    risk_tolerance: Literal[
        "low",
        "medium",
        "high"
    ]

    after_stage: int = Field(ge=1, le=3)

    total_budget: float = Field(gt=0)

    cumulative_spent: float = Field(ge=0)

    remaining_budget: float = Field(ge=0)

    total_allocated: float = Field(ge=0)

    unallocated_reserve: float = Field(ge=0)

    constraints: ActivePlanConstraints

    stages: list[InvestmentStage]

    average_uncertainty: float | None = None

    confidence_proxy: float | None = None

    category_concentration: float | None = None

    disclaimer: str