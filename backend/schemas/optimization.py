
"""Budget optimization request and response schemas."""

from typing import Literal
from pydantic import computed_field

from pydantic import BaseModel, ConfigDict

from backend.schemas.campaign import (
    CampaignRequest,
    InfluencerRecommendation,
    NonEmptyString
)


class OptimizationRequest(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        strict=True
    )

    campaign: CampaignRequest

    selected_influencer_ids: list[
        NonEmptyString
    ] | None = None


class OptimizedInfluencer(InfluencerRecommendation):

    allocated_budget: float

    @computed_field
    @property
    def expected_roi(self) -> float | None:
        if self.allocated_budget == 0:
            return None

        return round(
            (self.predicted_revenue - self.allocated_budget)
            / self.allocated_budget,
            4
        )


class StageAllocation(BaseModel):

    influencer_id: str

    budget: float

    uncertainty_score: float

    confidence_proxy: float


class InvestmentStage(BaseModel):

    stage: int

    name: str

    target_budget: float

    budget: float

    share_of_allocated: float

    predicted_views: int

    predicted_impressions: int

    predicted_engagements: int

    predicted_conversions: int

    predicted_revenue: float

    predicted_roas: float

    rationale: str

    gate_criteria: str

    allocations: list[StageAllocation]
    @computed_field
    @property
    def predicted_roi(self) -> float | None:
        if self.budget == 0:
            return None

        return round(
            (self.predicted_revenue - self.budget)
            / self.budget,
            4
        )


class StagedPlanResponse(BaseModel):

    is_synthetic: Literal[True] = True

    goal: str

    risk_tolerance: str

    average_uncertainty: float

    confidence_proxy: float

    category_concentration: float

    total_budget: float

    total_allocated: float

    unallocated_reserve: float

    stages: list[InvestmentStage]

    disclaimer: str


class OptimizationResponse(BaseModel):

    is_synthetic: Literal[True] = True

    campaign_name: str

    goal: str

    total_budget: float

    total_allocated: float

    unallocated_reserve: float

    eligible_influencers: int

    selected_influencers: int

    total_predicted_views: int

    total_predicted_impressions: int

    total_predicted_engagements: int

    total_predicted_conversions: int

    total_predicted_revenue: float

    predicted_roas: float | None

    total_objective_utility: float

    budget_utilization_pct: float

    allocations: list[OptimizedInfluencer]

    staged_plan: StagedPlanResponse

    disclaimer: str
    @computed_field
    @property
    def predicted_roi(self) -> float | None:
        if self.total_allocated == 0:
            return None

        return round(
            (self.total_predicted_revenue - self.total_allocated)
            / self.total_allocated,
            4
        )
