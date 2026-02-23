"""Analysis and dashboard API endpoints."""

import json
from datetime import datetime, timezone, timedelta
from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from llmlens.core.database import get_db
from llmlens.core.exceptions import not_found
from llmlens.models.brand import Brand
from llmlens.models.query import QueryExecution, ExecutionStatus
from llmlens.models.analysis import VisibilitySnapshot, Recommendation, RecommendationStatus
from llmlens.schemas.analysis import (
    ConfidenceInterval,
    BrandVisibility,
    LLMBreakdown,
    ComparisonResult,
    DashboardResponse,
    VisibilitySnapshotResponse,
    RecommendationResponse,
    TrendPoint,
    TrendResponse,
)
from llmlens.analysis.pipeline import AnalysisPipeline

router = APIRouter(tags=["analysis"])
pipeline = AnalysisPipeline()


# --- Analysis triggers ---

async def _run_analysis(execution_ids: list[int]):
    await pipeline.run(execution_ids)


@router.post("/analysis/run")
async def trigger_analysis(
    execution_ids: list[int],
    background_tasks: BackgroundTasks,
):
    """Trigger analysis pipeline for completed executions."""
    background_tasks.add_task(_run_analysis, execution_ids)
    return {"status": "analysis_started", "execution_ids": execution_ids}


# --- Dashboard ---

@router.get("/dashboard", response_model=DashboardResponse)
async def get_dashboard(db: AsyncSession = Depends(get_db)):
    """Get dashboard data for the primary brand."""
    # Find primary brand
    result = await db.execute(select(Brand).where(Brand.is_primary == True))
    primary = result.scalar_one_or_none()

    if not primary:
        return DashboardResponse(
            primary_brand=None,
            competitors=[],
            llm_breakdown=[],
            recent_comparisons=[],
            last_updated=None,
        )

    # Get all active brands
    result = await db.execute(select(Brand).where(Brand.is_active == True))
    all_brands = result.scalars().all()

    # Get latest snapshots per brand/provider/model
    brand_visibilities = {}
    llm_breakdown = []

    for brand in all_brands:
        snapshots = await _get_latest_snapshots(db, brand.id)
        if snapshots:
            visibility = _snapshots_to_visibility(brand, snapshots)
            brand_visibilities[brand.id] = visibility

            if brand.id == primary.id:
                for snap in snapshots:
                    llm_breakdown.append(LLMBreakdown(
                        provider=snap.llm_provider,
                        model=snap.llm_model,
                        visibility=_snapshot_to_visibility(brand, snap),
                    ))

    primary_vis = brand_visibilities.get(primary.id)
    competitors = [
        v for bid, v in brand_visibilities.items() if bid != primary.id
    ]

    # Get the most recent snapshot timestamp
    last_snap = await db.execute(
        select(VisibilitySnapshot)
        .order_by(VisibilitySnapshot.created_at.desc())
        .limit(1)
    )
    latest = last_snap.scalar_one_or_none()

    return DashboardResponse(
        primary_brand=primary_vis,
        competitors=competitors,
        llm_breakdown=llm_breakdown,
        recent_comparisons=[],  # TODO: compute from mentions
        last_updated=latest.created_at if latest else None,
    )


# --- Visibility ---

@router.get("/analysis/visibility/{brand_id}")
async def get_visibility(brand_id: int, db: AsyncSession = Depends(get_db)):
    snapshots = await _get_latest_snapshots(db, brand_id)
    return [_snapshot_to_response(s) for s in snapshots]


# --- Trends ---

@router.get("/analysis/trends/{brand_id}")
async def get_trends(
    brand_id: int,
    metric: str = "appearance_frequency",
    days: int = 30,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Brand).where(Brand.id == brand_id))
    brand = result.scalar_one_or_none()
    if not brand:
        raise not_found(f"Brand {brand_id} not found")

    since = datetime.now(timezone.utc) - timedelta(days=days)
    snap_result = await db.execute(
        select(VisibilitySnapshot)
        .where(
            VisibilitySnapshot.brand_id == brand_id,
            VisibilitySnapshot.created_at >= since,
        )
        .order_by(VisibilitySnapshot.created_at.asc())
    )
    snapshots = snap_result.scalars().all()

    data_points = []
    for s in snapshots:
        value = getattr(s, metric, None)
        if value is not None:
            ci_attr_lower = f"{metric.replace('_frequency', '_ci').replace('_rate', '_rate_ci')}_lower"
            ci_attr_upper = f"{metric.replace('_frequency', '_ci').replace('_rate', '_rate_ci')}_upper"
            data_points.append(TrendPoint(
                timestamp=s.created_at,
                value=value,
                ci_lower=getattr(s, ci_attr_lower, value),
                ci_upper=getattr(s, ci_attr_upper, value),
            ))

    # Compute trend direction
    change_pct = None
    direction = "stable"
    if len(data_points) >= 2:
        first_val = data_points[0].value
        last_val = data_points[-1].value
        if first_val > 0:
            change_pct = ((last_val - first_val) / first_val) * 100
            direction = "up" if change_pct > 5 else ("down" if change_pct < -5 else "stable")

    return TrendResponse(
        brand_id=brand_id,
        brand_name=brand.name,
        metric=metric,
        data_points=data_points,
        change_pct=change_pct,
        trend_direction=direction,
    )


# --- Recommendations ---

@router.get("/recommendations", response_model=list[RecommendationResponse])
async def list_recommendations(
    brand_id: int | None = None,
    db: AsyncSession = Depends(get_db),
):
    query = select(Recommendation).where(Recommendation.status == RecommendationStatus.ACTIVE)
    if brand_id:
        query = query.where(Recommendation.brand_id == brand_id)
    query = query.order_by(Recommendation.created_at.desc())

    result = await db.execute(query)
    recs = result.scalars().all()

    return [
        RecommendationResponse(
            id=r.id,
            brand_id=r.brand_id,
            title=r.title,
            description=r.description,
            priority=r.priority.value,
            category=r.category,
            evidence=json.loads(r.evidence) if r.evidence else None,
            suggested_actions=json.loads(r.suggested_actions) if r.suggested_actions else None,
            status=r.status.value,
            created_at=r.created_at,
        )
        for r in recs
    ]


@router.post("/recommendations/{rec_id}/dismiss")
async def dismiss_recommendation(rec_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Recommendation).where(Recommendation.id == rec_id))
    rec = result.scalar_one_or_none()
    if not rec:
        raise not_found(f"Recommendation {rec_id} not found")
    rec.status = RecommendationStatus.DISMISSED
    await db.flush()
    return {"status": "dismissed"}


# --- Helpers ---

async def _get_latest_snapshots(db: AsyncSession, brand_id: int) -> list[VisibilitySnapshot]:
    """Get the most recent snapshot per provider/model for a brand."""
    result = await db.execute(
        select(VisibilitySnapshot)
        .where(VisibilitySnapshot.brand_id == brand_id)
        .order_by(VisibilitySnapshot.created_at.desc())
        .limit(20)
    )
    snapshots = result.scalars().all()

    # Deduplicate by provider+model (keep latest)
    seen = set()
    unique = []
    for s in snapshots:
        key = (s.llm_provider, s.llm_model)
        if key not in seen:
            seen.add(key)
            unique.append(s)
    return unique


def _snapshots_to_visibility(brand: Brand, snapshots: list[VisibilitySnapshot]) -> BrandVisibility:
    """Aggregate multiple snapshots into a single BrandVisibility."""
    if not snapshots:
        return _empty_visibility(brand)

    # Average across providers
    n = len(snapshots)
    avg_app = sum(s.appearance_frequency for s in snapshots) / n
    avg_sov = sum(s.share_of_voice for s in snapshots) / n
    avg_wr = sum(s.win_rate for s in snapshots) / n

    positions = [s.avg_position for s in snapshots if s.avg_position is not None]
    avg_pos = sum(positions) / len(positions) if positions else None

    total_queries = sum(s.total_queries for s in snapshots)

    # Gather positioning labels
    all_labels = []
    for s in snapshots:
        if s.top_positioning_labels:
            try:
                all_labels.extend(json.loads(s.top_positioning_labels))
            except (json.JSONDecodeError, TypeError):
                pass

    # Average sentiment
    avg_pos_sent = sum(s.positive_pct for s in snapshots) / n
    avg_neu_sent = sum(s.neutral_pct for s in snapshots) / n
    avg_neg_sent = sum(s.negative_pct for s in snapshots) / n

    return BrandVisibility(
        brand_id=brand.id,
        brand_name=brand.name,
        appearance_rate=ConfidenceInterval(
            value=avg_app,
            ci_lower=min(s.appearance_ci_lower for s in snapshots),
            ci_upper=max(s.appearance_ci_upper for s in snapshots),
            sample_size=total_queries,
        ),
        avg_position=ConfidenceInterval(
            value=avg_pos,
            ci_lower=min(s.position_ci_lower for s in snapshots if s.position_ci_lower is not None) if positions else 0,
            ci_upper=max(s.position_ci_upper for s in snapshots if s.position_ci_upper is not None) if positions else 0,
            sample_size=len(positions),
        ) if avg_pos is not None else None,
        share_of_voice=ConfidenceInterval(
            value=avg_sov,
            ci_lower=min(s.sov_ci_lower for s in snapshots),
            ci_upper=max(s.sov_ci_upper for s in snapshots),
            sample_size=total_queries,
        ),
        win_rate=ConfidenceInterval(
            value=avg_wr,
            ci_lower=min(s.win_rate_ci_lower for s in snapshots),
            ci_upper=max(s.win_rate_ci_upper for s in snapshots),
            sample_size=sum(s.comparison_total for s in snapshots),
        ),
        sentiment_distribution={
            "positive": avg_pos_sent,
            "neutral": avg_neu_sent,
            "negative": avg_neg_sent,
        },
        top_positioning=list(set(all_labels))[:5],
    )


def _snapshot_to_visibility(brand: Brand, snap: VisibilitySnapshot) -> BrandVisibility:
    """Convert a single snapshot to BrandVisibility."""
    labels = []
    if snap.top_positioning_labels:
        try:
            labels = json.loads(snap.top_positioning_labels)
        except (json.JSONDecodeError, TypeError):
            pass

    return BrandVisibility(
        brand_id=brand.id,
        brand_name=brand.name,
        appearance_rate=ConfidenceInterval(
            value=snap.appearance_frequency,
            ci_lower=snap.appearance_ci_lower,
            ci_upper=snap.appearance_ci_upper,
            sample_size=snap.total_queries,
        ),
        avg_position=ConfidenceInterval(
            value=snap.avg_position,
            ci_lower=snap.position_ci_lower or snap.avg_position,
            ci_upper=snap.position_ci_upper or snap.avg_position,
            sample_size=snap.appearances,
        ) if snap.avg_position is not None else None,
        share_of_voice=ConfidenceInterval(
            value=snap.share_of_voice,
            ci_lower=snap.sov_ci_lower,
            ci_upper=snap.sov_ci_upper,
            sample_size=snap.total_queries,
        ),
        win_rate=ConfidenceInterval(
            value=snap.win_rate,
            ci_lower=snap.win_rate_ci_lower,
            ci_upper=snap.win_rate_ci_upper,
            sample_size=snap.comparison_total,
        ),
        sentiment_distribution={
            "positive": snap.positive_pct,
            "neutral": snap.neutral_pct,
            "negative": snap.negative_pct,
        },
        top_positioning=labels,
    )


def _snapshot_to_response(snap: VisibilitySnapshot) -> VisibilitySnapshotResponse:
    labels = []
    if snap.top_positioning_labels:
        try:
            labels = json.loads(snap.top_positioning_labels)
        except (json.JSONDecodeError, TypeError):
            pass

    return VisibilitySnapshotResponse(
        id=snap.id,
        brand_id=snap.brand_id,
        llm_provider=snap.llm_provider,
        llm_model=snap.llm_model,
        query_type=snap.query_type,
        appearance_frequency=ConfidenceInterval(
            value=snap.appearance_frequency,
            ci_lower=snap.appearance_ci_lower,
            ci_upper=snap.appearance_ci_upper,
            sample_size=snap.total_queries,
        ),
        avg_position=ConfidenceInterval(
            value=snap.avg_position or 0,
            ci_lower=snap.position_ci_lower or 0,
            ci_upper=snap.position_ci_upper or 0,
            sample_size=snap.appearances,
        ) if snap.avg_position is not None else None,
        share_of_voice=ConfidenceInterval(
            value=snap.share_of_voice,
            ci_lower=snap.sov_ci_lower,
            ci_upper=snap.sov_ci_upper,
            sample_size=snap.total_queries,
        ),
        win_rate=ConfidenceInterval(
            value=snap.win_rate,
            ci_lower=snap.win_rate_ci_lower,
            ci_upper=snap.win_rate_ci_upper,
            sample_size=snap.comparison_total,
        ),
        sentiment_distribution={
            "positive": snap.positive_pct,
            "neutral": snap.neutral_pct,
            "negative": snap.negative_pct,
        },
        top_positioning=labels,
        period_start=snap.period_start,
        period_end=snap.period_end,
        created_at=snap.created_at,
    )


def _empty_visibility(brand: Brand) -> BrandVisibility:
    empty_ci = ConfidenceInterval(value=0.0, ci_lower=0.0, ci_upper=0.0, sample_size=0)
    return BrandVisibility(
        brand_id=brand.id,
        brand_name=brand.name,
        appearance_rate=empty_ci,
        avg_position=None,
        share_of_voice=empty_ci,
        win_rate=empty_ci,
        sentiment_distribution={"positive": 0, "neutral": 0, "negative": 0},
        top_positioning=[],
    )
