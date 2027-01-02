
"""Performance evaluation request and response schemas."""

from typing import Literal
from pydantic import computed_field

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator
)


from backend.schemas.optimization import OptimizationRequest


class PerformanceEntry(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        allow_inf_nan=False,
        str_strip_whitespace=True
    )

    influencer_id: str = Field(min_length=1)

    planned_spend: float = Field(gt=0)

    actual_spend: float = Field(ge=0)

    actual_views: int | None = Field(
        default=None, ge=0
    )

    actual_impressions: int = Field(ge=0)

    actual_engagements: int = Field(ge=0)

    actual_conversions: int = Field(ge=0)

    actual_revenue: float = Field(ge=0)

    @model_validator(mode="after")
    def validate_performance(self):

        if (
            self.actual_engagements
            > self.actual_impressions
        ):
            raise ValueError(
                "Engagements cannot exceed impressions."
            )

        if (
            self.actual_conversions
            > self.actual_engagements
        ):
            raise ValueError(
                "Conversions cannot exceed engagements."
            )

        if (
            self.actual_views is not None
            and self.actual_views > self.actual_impressions
        ):
            raise ValueError(
                "Views cannot exceed impressions."
            )

        return self


class CompletedPerformanceStage(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        allow_inf_nan=False
    )

    stage: int = Field(ge=1, le=3)

    is_simulated: bool

    entries: list[PerformanceEntry] = Field(min_length=1)


class PerformancePlanContext(OptimizationRequest):

    completed_stages: list[CompletedPerformanceStage] = Field(
        default_factory=list,
        max_length=2
    )

    allow_repeat: bool = True


class PerformanceRequest(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        allow_inf_nan=False
    )

    stage: int = Field(ge=1, le=3)

    goal: Literal[
        "awareness",
        "engagement",
        "conversions"
    ]

    total_budget: float = Field(gt=0)

    prior_cumulative_spent: float = Field(
        default=0, ge=0
    )

    is_simulated: bool

    has_next_stage: bool

    plan_context: PerformancePlanContext | None = None

    entries: list[PerformanceEntry] = Field(
        min_length=1
    )

    @model_validator(mode="after")
    def validate_stage(self):

        if self.prior_cumulative_spent > self.total_budget:
            raise ValueError(
                "Prior expenditure exceeds total budget."
            )

        if (
            self.stage == 1
            and self.prior_cumulative_spent != 0
        ):
            raise ValueError(
                "Stage 1 cannot have prior expenditure."
            )

        ids = [
            entry.influencer_id
            for entry in self.entries
        ]

        if len(ids) != len(set(ids)):
            raise ValueError(
                "Duplicate influencer entries."
            )

        total_spent = (
            self.prior_cumulative_spent
            + sum(e.actual_spend for e in self.entries)
        )

        if total_spent > self.total_budget + 0.000001:
            raise ValueError(
                "Total campaign budget exceeded."
            )

        total_planned = (
            self.prior_cumulative_spent
            + sum(e.planned_spend for e in self.entries)
        )

        if total_planned > self.total_budget + 0.000001:
            raise ValueError(
                "Planned expenditure exceeds budget."
            )

        if self.stage == 3 and self.has_next_stage:
            raise ValueError(
                "Stage 3 is the final investment stage."
            )

        return self


class PerformanceMetrics(BaseModel):

    views: int | None

    impressions: int

    engagements: int

    conversions: int

    revenue: float


class PerformanceKPIs(BaseModel):

    engagement_rate: float | None

    conversion_rate: float | None

    cpm: float | None

    cost_per_engagement: float | None

    cpa: float | None

    roas: float | None
    @computed_field
    @property
    def roi(self) -> float | None:
        if self.roas is None:
            return None

        return self.roas - 1


class IndividualEvaluation(BaseModel):

    influencer_id: str

    planned_spend: float

    actual_spend: float

    predicted: PerformanceMetrics

    actual: PerformanceMetrics

    predicted_kpis: PerformanceKPIs

    actual_kpis: PerformanceKPIs

    predicted_roas: float | None

    actual_roas: float | None

    engagement_rate: float | None

    goal_achievement: float | None

    decision: Literal["advance", "hold", "pause"]

    rationale: str
    @computed_field
    @property
    def predicted_roi(self) -> float | None:
        return self.predicted_kpis.roi

    @computed_field
    @property
    def actual_roi(self) -> float | None:
        return self.actual_kpis.roi

    @computed_field
    @property
    def roi_variance(self) -> float | None:
        if self.actual_roi is None or self.predicted_roi is None:
            return None

        return self.actual_roi - self.predicted_roi


class PerformanceResponse(BaseModel):

    is_synthetic: Literal[True] = True

    is_simulated: bool

    stage: int

    goal: str

    primary_metric: str

    predicted: PerformanceMetrics

    actual: PerformanceMetrics

    predicted_kpis: PerformanceKPIs

    actual_kpis: PerformanceKPIs

    goal_achievement: float | None

    roas_variance: float | None

    engagement_variance: float | None

    planned_spend: float

    actual_spend: float

    spend_utilization: float | None

    cumulative_spent: float

    remaining_budget: float

    stage_decision: Literal["advance", "hold", "pause"]

    has_next_stage: bool

    rationale: str

    evaluations: list[IndividualEvaluation]

    disclaimer: str
    @computed_field
    @property
    def roi_variance(self) -> float | None:
        return self.roas_variance
