"""Dashboard data aggregation service."""

import json
from datetime import datetime, timezone, timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from llmlens.models.brand import Brand
from llmlens.models.analysis import VisibilitySnapshot, Recommendation, RecommendationStatus
from llmlens.services.brand_service import BrandService
from llmlens.schemas.analysis import (
    ConfidenceInterval,
    BrandVisibility,
    DashboardResponse,
)


class DashboardService:
    """Aggregates data for the dashboard view."""

    def __init__(self):
        self.brand_service = BrandService()

    async def get_dashboard_summary(self, db: AsyncSession) -> dict:
        """Get a summary of the latest metrics."""
        primary = await self.brand_service.get_primary_brand(db)
        if not primary:
            return {"has_data": False}

        # Latest snapshot for primary brand
        result = await db.execute(
            select(VisibilitySnapshot)
            .where(VisibilitySnapshot.brand_id == primary.id)
            .order_by(VisibilitySnapshot.created_at.desc())
            .limit(1)
        )
        latest = result.scalar_one_or_none()

        # Active recommendations count
        rec_result = await db.execute(
            select(Recommendation)
            .where(
                Recommendation.brand_id == primary.id,
                Recommendation.status == RecommendationStatus.ACTIVE,
            )
        )
        active_recs = len(rec_result.scalars().all())

        return {
            "has_data": latest is not None,
            "primary_brand": primary.name,
            "latest_visibility": latest.appearance_frequency if latest else None,
            "latest_win_rate": latest.win_rate if latest else None,
            "active_recommendations": active_recs,
            "last_updated": latest.created_at.isoformat() if latest else None,
        }
