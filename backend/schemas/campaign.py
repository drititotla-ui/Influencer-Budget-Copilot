
"""Campaign request and response schemas."""

from typing import Annotated, Literal
from pydantic import computed_field

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator
)


NonEmptyString = Annotated[
    str, Field(min_length=1)
]


class CampaignRequest(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
        allow_inf_nan=False,
        strict=True
    )

    # Main campaign details

    campaign_name: NonEmptyString

    campaign_category: NonEmptyString

    total_budget: float = Field(gt=0)

    goal: Literal[
        "awareness",
        "engagement",
        "conversions"
    ]

    # Audience requirements

    audience_age_min: int = Field(ge=13, le=80)

    audience_age_max: int = Field(ge=13, le=80)

    audience_location: NonEmptyString

    preferred_platform: Literal[
        "instagram",
        "youtube",
        "tiktok",
        "linkedin",
        "multi_platform"
    ]

    target_niches: list[NonEmptyString] = Field(
        min_length=1
    )

    duration_weeks: int = Field(ge=1, le=52)

    # Optional recommendation settings

    tier_preferences: list[
        Literal["nano", "micro", "mid", "macro"]
    ] = Field(
        default_factory=lambda: [
            "micro", "mid", "macro"
        ],
        min_length=1
    )

    min_engagement_rate: float = Field(
        default=0.02,
        ge=0,
        le=1
    )

    risk_tolerance: Literal[
        "low", "medium", "high"
    ] = "medium"

    max_influencers: int = Field(
        default=8,
        ge=1
    )

    min_per_influencer: float = Field(
        default=500,
        ge=0
    )

    max_per_influencer: float | None = Field(
        default=None,
        ge=0
    )

    # Validate relationships between fields

    @model_validator(mode="after")
    def validate_campaign(self):

        if self.audience_age_min > self.audience_age_max:
            raise ValueError(
                "Minimum audience age cannot exceed "
                "maximum audience age."
            )

        if self.max_per_influencer is None:

          self.max_per_influencer = min(
            8000,
            self.total_budget
    )

        if "min_per_influencer" not in self.model_fields_set:

           self.min_per_influencer = min(
            500,
            self.max_per_influencer
    )
        

        if not (
            0 <= self.min_per_influencer
            <= self.max_per_influencer
            <= self.total_budget
        ):

            raise ValueError(
                "Invalid individual budget limits."
            )

        return self


class FilterSummary(BaseModel):

    total_candidates: int

    eligible_count: int

    recommended_count: int

    removed_by_rule: dict[str, int]


class InfluencerRecommendation(BaseModel):

    influencer_id: str

    influencer_name: str

    platform: str

    category: str

    tier: str

    followers: int

    engagement_rate: float

    promotion_cost: float

    predicted_views: int

    predicted_impressions: int

    predicted_engagements: int

    predicted_conversions: int

    predicted_revenue: float

    predicted_roas: float

    cost_per_engagement: float | None

    cost_per_conversion: float | None

    predicted_cpm: float | None

    rank: int

    ranking_score: float

    explanations: list[str]
    @computed_field
    @property
    def predicted_gross_revenue(self) -> float:
        return self.predicted_revenue

    @computed_field
    @property
    def predicted_roi(self) -> float | None:
        if self.promotion_cost == 0:
            return None

        return round(
            (self.predicted_revenue - self.promotion_cost)
            / self.promotion_cost,
            4
        )


class CampaignAnalysisResponse(BaseModel):

    is_synthetic: Literal[True] = True

    campaign_name: str

    goal: str

    filter_summary: FilterSummary

    recommendations: list[InfluencerRecommendation]

    disclaimer: str
