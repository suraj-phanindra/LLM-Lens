"""Brand management business logic."""

import json
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from llmlens.models.brand import Brand, BrandGroup, BrandGroupMember


class BrandService:
    """Business logic for brand operations."""

    @staticmethod
    async def get_brand_names_map(db: AsyncSession) -> dict[int, list[str]]:
        """Get a mapping of brand_id -> [name, alias1, alias2, ...]."""
        result = await db.execute(select(Brand).where(Brand.is_active == True))
        brands = result.scalars().all()

        brand_map = {}
        for b in brands:
            names = [b.name]
            if b.aliases:
                try:
                    aliases = json.loads(b.aliases)
                    names.extend(aliases)
                except (json.JSONDecodeError, TypeError):
                    pass
            brand_map[b.id] = names

        return brand_map

    @staticmethod
    async def get_primary_brand(db: AsyncSession) -> Brand | None:
        """Get the primary brand."""
        result = await db.execute(
            select(Brand).where(Brand.is_primary == True, Brand.is_active == True)
        )
        return result.scalar_one_or_none()

    @staticmethod
    async def get_competitors(db: AsyncSession) -> list[Brand]:
        """Get all active competitor brands."""
        result = await db.execute(
            select(Brand).where(Brand.is_primary == False, Brand.is_active == True)
        )
        return list(result.scalars().all())

    @staticmethod
    async def get_competitive_set(db: AsyncSession, group_id: int) -> list[Brand]:
        """Get all brands in a competitive group."""
        result = await db.execute(
            select(BrandGroupMember).where(BrandGroupMember.group_id == group_id)
        )
        members = result.scalars().all()
        brand_ids = [m.brand_id for m in members]

        if not brand_ids:
            return []

        result = await db.execute(select(Brand).where(Brand.id.in_(brand_ids)))
        return list(result.scalars().all())
