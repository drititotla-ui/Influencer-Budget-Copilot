
"""FastAPI backend for Influencer Budget Copilot."""

import os
import logging

from contextlib import asynccontextmanager

import pandas as pd

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from model import prepare_data

from model_extended import (
    DATA,
    TARGETS,
    load_extended_model
)


logger = logging.getLogger(__name__)


# 1. Load backend resources at startup

@asynccontextmanager
async def lifespan(app: FastAPI):

    app.state.dataset_loaded = False
    app.state.model_loaded = False
    app.state.influencer_count = 0

    app.state.profiles = None
    app.state.model_bundle = None

    # Load and validate the extended dataset

    try:

        profiles = prepare_data(
            pd.read_csv(DATA / "influencers.csv")
        )

        required = {
            "tier",
            "audience_age_min",
            "audience_age_max",
            "audience_location"
        }

        if not required.issubset(profiles.columns):
            raise ValueError(
                "Extended dataset columns missing."
            )

        app.state.profiles = profiles
        app.state.dataset_loaded = True
        app.state.influencer_count = len(profiles)

        print(
            f"Dataset loaded: {len(profiles)} influencers."
        )

    except Exception:

        logger.exception("Dataset loading failed.")

    # Load the trained Random Forest models

    try:

        bundle = load_extended_model()

        if not set(TARGETS).issubset(bundle["models"]):
            raise ValueError("Required models missing.")

        app.state.model_bundle = bundle
        app.state.model_loaded = True

        print("All five Random Forest models loaded.")

    except Exception:

        logger.exception("Model loading failed.")

    yield

    print("Backend server shutting down.")


# 2. Initialize the FastAPI application

app = FastAPI(
    title="Influencer Budget Copilot API",
    description=(
        "AI-assisted influencer recommendations, "
        "budget optimization and campaign evaluation "
        "using synthetic data."
    ),
    version="1.0.0",
    lifespan=lifespan
)


# 3. Configure CORS for frontend communication

allowed_origins = [
    origin.strip()
    for origin in os.getenv(
        "ALLOWED_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173"
    ).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"]
)


# 4. Root endpoint

@app.get("/")
def root():

    return {
        "message": "Influencer Budget Copilot API",
        "documentation": "/docs",
        "is_synthetic": True
    }


# 5. Backend health check

@app.get("/api/health")
def health_check():

    status = {
        "status": "ok",
        "dataset_loaded": app.state.dataset_loaded,
        "model_loaded": app.state.model_loaded,
        "influencer_count": app.state.influencer_count,
        "is_synthetic": True
    }

    if not app.state.dataset_loaded:

        return JSONResponse(
            status_code=503,
            content={
                "error": {
                    "code": "DATASET_UNAVAILABLE",
                    "message": "Dataset could not be loaded.",
                    "details": {}
                }
            }
        )

    if not app.state.model_loaded:

        return JSONResponse(
            status_code=503,
            content={
                "error": {
                    "code": "MODEL_UNAVAILABLE",
                    "message": "ML models could not be loaded.",
                    "details": {}
                }
            }
        )

    return status

# 6. Campaign analysis endpoint

import json

from fastapi import Request
from fastapi.exceptions import RequestValidationError

from backend.schemas.campaign import (
    CampaignRequest,
    CampaignAnalysisResponse
)

from recommendation_extended import recommend_extended


# Standard API error format

def api_error(status_code, code, message, details=None):

    return JSONResponse(
        status_code=status_code,
        content={
            "error": {
                "code": code,
                "message": message,
                "details": details or {}
            }
        }
    )


# Handle Pydantic validation errors

@app.exception_handler(RequestValidationError)
async def validation_error_handler(
    request: Request,
    exc: RequestValidationError
):

    errors = [
        {
            "field": ".".join(
                str(part) for part in error["loc"]
            ),
            "message": error["msg"]
        }
        for error in exc.errors()
    ]

    return api_error(
        422,
        "VALIDATION_ERROR",
        "Invalid request fields.",
        {"fields": errors}
    )


@app.post(
    "/api/campaigns/analyze",
    response_model=CampaignAnalysisResponse,
    tags=["Campaigns"]
)
def analyze_campaign(campaign: CampaignRequest):

    # Check backend readiness

    if not app.state.dataset_loaded:

        return api_error(
            503,
            "DATASET_UNAVAILABLE",
            "Influencer dataset is unavailable."
        )

    if not app.state.model_loaded:

        return api_error(
            503,
            "MODEL_UNAVAILABLE",
            "Prediction model is unavailable."
        )

    try:

        # Pass campaign requirements to our
        # existing recommendation engine

        settings = campaign.model_dump(
            exclude={
                "campaign_name",
                "campaign_category",
                "duration_weeks",
                "risk_tolerance"
            }
        )

        recommendations, summary = recommend_extended(
            **settings
        )

        if recommendations.empty:

            return api_error(
                422,
                "NO_ELIGIBLE_INFLUENCERS",
                "No influencers satisfy all "
                "campaign requirements.",
                {
                    "total_candidates": (
                        summary["total_candidates"]
                    ),
                    "removed_by_rule": (
                        summary["removed_by_rule"]
                    )
                }
            )

        # Use decimal engagement rates in API responses

        recommendations["engagement_rate"] = (
            recommendations["engagement_rate_decimal"]
        )

        # Select the response fields

        columns = [
            "influencer_id",
            "influencer_name",
            "platform",
            "category",
            "tier",
            "followers",
            "engagement_rate",
            "promotion_cost",
            "predicted_views",
            "predicted_impressions",
            "predicted_engagements",
            "predicted_conversions",
            "predicted_revenue",
            "predicted_roas",
            "cost_per_engagement",
            "cost_per_conversion",
            "predicted_cpm",
            "rank",
            "ranking_score",
            "explanations"
        ]

        # Convert Pandas data into JSON-safe records.
        # Missing numerical values become null.

        records = json.loads(
            recommendations[columns].to_json(
                orient="records"
            )
        )

        return {
            "is_synthetic": True,

            "campaign_name": campaign.campaign_name,

            "goal": campaign.goal,

            "filter_summary": {
                "total_candidates": (
                    summary["total_candidates"]
                ),
                "eligible_count": (
                    summary["eligible_count"]
                ),
                "recommended_count": (
                    summary["recommended_count"]
                ),
                "removed_by_rule": (
                    summary["removed_by_rule"]
                )
            },

            "recommendations": records,

            "disclaimer": summary["disclaimer"]
        }

    except ValueError as error:

        return api_error(
            422,
            "VALIDATION_ERROR",
            str(error)
        )

    except Exception:

        logger.exception("Campaign analysis failed.")

        return api_error(
            500,
            "INTERNAL_ERROR",
            "Campaign analysis could not be completed."
        )

# 7. Budget optimization endpoint

from backend.schemas.optimization import (
    OptimizationRequest,
    OptimizationResponse,
    OptimizedInfluencer
)

from optimization_extended import optimize_extended

from staged_plan_extended import create_adaptive_plan


@app.post(
    "/api/campaigns/optimize",
    response_model=OptimizationResponse,
    tags=["Campaigns"]
)
def optimize_campaign(request: OptimizationRequest):

    # Check backend readiness

    if not app.state.dataset_loaded:

        return api_error(
            503,
            "DATASET_UNAVAILABLE",
            "Influencer dataset is unavailable."
        )

    if not app.state.model_loaded:

        return api_error(
            503,
            "MODEL_UNAVAILABLE",
            "Prediction model is unavailable."
        )

    try:

        campaign = request.campaign

        # Extract settings required by the optimizer

        settings = campaign.model_dump(
            exclude={
                "campaign_name",
                "campaign_category",
                "duration_weeks",
                "risk_tolerance"
            }
        )

        # Optimize influencer selection

        selected, summary = optimize_extended(
            **settings,
            selected_influencer_ids=(
                request.selected_influencer_ids
            )
        )

        # Generate the adaptive investment plan

        plan = create_adaptive_plan(
            selected,
            summary,
            risk_tolerance=campaign.risk_tolerance
        )

        # Convert engagement percentage to decimal

        selected["engagement_rate"] = (
            selected["engagement_rate_decimal"]
        )

        # Select fields required by the response schema

        columns = list(
            OptimizedInfluencer.model_fields.keys()
        )

        # Convert Pandas records into JSON-safe values

        allocations = json.loads(
            selected[columns].to_json(
                orient="records"
            )
        )

        # Return optimization results

        return {
            **summary,

            "campaign_name": campaign.campaign_name,

            "allocations": allocations,

            "staged_plan": plan
        }

    except ValueError as error:

        message = str(error)

        if message == "NO_ELIGIBLE_INFLUENCERS":

            return api_error(
                422,
                "NO_ELIGIBLE_INFLUENCERS",
                "No influencers satisfy all "
                "campaign requirements."
            )

        if message == "INFEASIBLE_BUDGET":

            return api_error(
                422,
                "INFEASIBLE_BUDGET",
                "The campaign budget cannot satisfy "
                "the allocation constraints."
            )

        return api_error(
            422,
            "VALIDATION_ERROR",
            message
        )

    except Exception:

        logger.exception(
            "Campaign optimization failed."
        )

        return api_error(
            500,
            "INTERNAL_ERROR",
            "Campaign optimization could not "
            "be completed."
        )

# 8. Performance evaluation endpoint

import math

from backend.schemas.performance import (
    PerformanceRequest,
    PerformanceResponse
)

from model_extended import predict_extended_performance

from performance_extended import evaluate_extended


@app.post(
    "/api/performance/evaluate",
    response_model=PerformanceResponse,
    tags=["Performance"]
)
def evaluate_performance(request: PerformanceRequest):

    # 1. Check backend readiness

    if not app.state.dataset_loaded:

        return api_error(
            503,
            "DATASET_UNAVAILABLE",
            "Influencer dataset is unavailable."
        )

    if not app.state.model_loaded:

        return api_error(
            503,
            "MODEL_UNAVAILABLE",
            "Prediction model is unavailable."
        )

    try:

        # Validate against the authoritative reconstructed plan

        if request.plan_context is None and request.stage > 1:
            raise ValueError(
                "Active plan context is required for later stages."
            )

        if request.plan_context is not None:

            context = request.plan_context

            if len(context.completed_stages) != request.stage - 1:
                raise ValueError("Invalid completed stage history.")

            if request.goal != context.campaign.goal:
                raise ValueError("Campaign objective mismatch.")

            if not math.isclose(
                request.total_budget,
                context.campaign.total_budget,
                abs_tol=0.01,
                rel_tol=0
            ):
                raise ValueError("Campaign budget mismatch.")

            active_plan, predictions, history, previous = (
                replay_active_plan(
                    campaign=context.campaign.model_dump(),
                    completed_stages=[
                        stage.model_dump(exclude_none=True)
                        for stage in context.completed_stages
                    ],
                    selected_influencer_ids=context.selected_influencer_ids,
                    allow_repeat=context.allow_repeat,
                    profiles=app.state.profiles,
                    bundle=app.state.model_bundle
                )
            )

            expected_spent = (
                history[-1]["cumulative_spent"]
                if history else 0
            )

            if not math.isclose(
                request.prior_cumulative_spent,
                expected_spent,
                abs_tol=0.01,
                rel_tol=0
            ):
                raise ValueError("Cumulative expenditure mismatch.")

            stage = next(
                (
                    row for row in active_plan["stages"]
                    if row["stage"] == request.stage
                ),
                None
            )

            if stage is None:
                raise ValueError("Stage is not in the active plan.")

            expected = {
                row["influencer_id"]: row["budget"]
                for row in stage["allocations"]
            }

            for entry in request.entries:

                if entry.influencer_id not in expected:
                    raise ValueError(
                        "Influencer is not allocated to the active stage."
                    )

                if not math.isclose(
                    entry.planned_spend,
                    expected[entry.influencer_id],
                    abs_tol=0.01,
                    rel_tol=0
                ):
                    raise ValueError(
                        "Planned spending does not match the active plan."
                    )

            result = evaluate_extended(
                plan=active_plan,
                selected=predictions,
                stage_number=request.stage,
                entries=[
                    entry.model_dump(exclude_none=True)
                    for entry in request.entries
                ],
                prior_cumulative_spent=expected_spent,
                is_simulated=request.is_simulated
            )

            if request.has_next_stage != result["has_next_stage"]:
                raise ValueError("Next stage status mismatch.")

            for key in ["actual", "predicted"]:
                result[key]["revenue"] = round(
                    result[key]["revenue"], 2
                )

            if (
                result["stage_decision"] == "advance"
                and not result["has_next_stage"]
            ):
                result["rationale"] += (
                    " This is the final planned stage."
                )

            return result

        # 2. Identify submitted influencers

        requested_ids = {
            entry.influencer_id
            for entry in request.entries
        }

        profiles = app.state.profiles

        known_ids = set(profiles["influencer_id"])

        unknown_ids = requested_ids - known_ids

        if unknown_ids:

            return api_error(
                422,
                "VALIDATION_ERROR",
                "Unknown influencer IDs.",
                {
                    "unknown_ids": sorted(unknown_ids)
                }
            )

        # 3. Obtain predictions from the backend model

        selected_profiles = profiles[
            profiles["influencer_id"].isin(
                requested_ids
            )
        ].copy()

        selected = predict_extended_performance(
            influencers=selected_profiles,
            bundle=app.state.model_bundle
        )

        indexed_profiles = selected.set_index(
            "influencer_id"
        )

        # 4. Reconstruct the current stage allocations

        allocations = []

        for entry in request.entries:

            creator = indexed_profiles.loc[
                entry.influencer_id
            ]

            expected_cost = float(
                creator["promotion_cost"]
            )

            if not math.isclose(
                entry.planned_spend,
                expected_cost,
                abs_tol=0.01,
                rel_tol=0
            ):

                raise ValueError(
                    f"Planned spend does not match "
                    f"the collaboration cost for "
                    f"{entry.influencer_id}."
                )

            allocations.append({
                "influencer_id": entry.influencer_id,
                "budget": entry.planned_spend
            })

        stage_budget = sum(
            row["budget"]
            for row in allocations
        )

        plan = {
            "total_budget": request.total_budget,

            "goal": request.goal,

            "stages": [
                {
                    "stage": request.stage,
                    "budget": stage_budget,
                    "allocations": allocations
                }
            ]
        }

        # 5. Convert validated entries to dictionaries

        entries = [
            entry.model_dump(exclude_none=True)
            for entry in request.entries
        ]

        # 6. Evaluate the current investment stage

        result = evaluate_extended(
            plan=plan,
            selected=selected,
            stage_number=request.stage,
            entries=entries,
            prior_cumulative_spent=(
                request.prior_cumulative_spent
            ),
            is_simulated=request.is_simulated
        )

        # The frontend supplies whether its original
        # investment plan contains another stage.

        result["has_next_stage"] = (
            request.has_next_stage
        )

        # 7. Round monetary response values

        result["actual"]["revenue"] = round(
            result["actual"]["revenue"], 2
        )

        result["predicted"]["revenue"] = round(
            result["predicted"]["revenue"], 2
        )

        if (
            result["stage_decision"] == "advance"
            and not result["has_next_stage"]
        ):

            result["rationale"] += (
                " This is the final planned stage; "
                "no further stage is scheduled."
            )

        return result

    except ValueError as error:

        return api_error(
            422,
            "VALIDATION_ERROR",
            str(error)
        )

    except Exception:

        logger.exception(
            "Performance evaluation failed."
        )

        return api_error(
            500,
            "INTERNAL_ERROR",
            "Performance evaluation could not "
            "be completed."
        )

# 9. Dynamic budget reallocation endpoint

from backend.schemas.reallocation import (
    ReallocationRequest,
    ReallocationResponse
)

from reallocation_extended import reallocate_extended
from active_plan import build_remaining_plan
from active_plan_replay import replay_active_plan


@app.post(
    "/api/budgets/reallocate",
    response_model=ReallocationResponse,
    tags=["Budgets"]
)
def reallocate_campaign(request: ReallocationRequest):

    # 1. Check backend readiness

    if not app.state.dataset_loaded:

        return api_error(
            503,
            "DATASET_UNAVAILABLE",
            "Influencer dataset is unavailable."
        )

    if not app.state.model_loaded:

        return api_error(
            503,
            "MODEL_UNAVAILABLE",
            "Prediction model is unavailable."
        )

    try:

        active_plan, predictions, evaluations, result = (
            replay_active_plan(
                campaign=request.campaign.model_dump(),
                completed_stages=[
                    stage.model_dump(exclude_none=True)
                    for stage in request.completed_stages
                ],
                selected_influencer_ids=(
                    request.selected_influencer_ids
                ),
                allow_repeat=request.allow_repeat,
                profiles=app.state.profiles,
                bundle=app.state.model_bundle
            )
        )

        if result is None:
            raise ValueError(
                "Completed stage performance required."
            )

        result["active_plan"] = active_plan

        result.setdefault(
            "future_collaborations",
            len(result["allocations"])
        )

        result.setdefault(
            "repeat_collaborations",
            sum(
                row["is_repeat"]
                for row in result["allocations"]
            )
        )

        result.setdefault(
            "disclaimer",
            "Allocations use synthetic predictions."
        )

        for field in [
            "total_budget",
            "cumulative_spent",
            "remaining_budget",
            "reallocated_total",
            "unallocated_reserve"
        ]:
            result[field] = round(result[field], 2)

        if not math.isclose(
            result["cumulative_spent"]
            + result["reallocated_total"]
            + result["unallocated_reserve"],
            result["total_budget"],
            abs_tol=0.01,
            rel_tol=0
        ):
            raise RuntimeError(
                "Budget invariant violated."
            )

        return result

    except ValueError as error:

        message = str(error)

        if message == "NO_ELIGIBLE_INFLUENCERS":

            return api_error(
                422,
                "NO_ELIGIBLE_INFLUENCERS",
                "No eligible influencers found."
            )

        if message == "INFEASIBLE_BUDGET":

            return api_error(
                422,
                "INFEASIBLE_BUDGET",
                "The budget cannot satisfy "
                "the allocation constraints."
            )

        return api_error(
            422,
            "VALIDATION_ERROR",
            message
        )

    except Exception:

        logger.exception(
            "Budget reallocation failed."
        )

        return api_error(
            500,
            "INTERNAL_ERROR",
            "Budget reallocation could not "
            "be completed."
        )
