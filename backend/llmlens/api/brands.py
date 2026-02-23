"""Brand management API routes."""

import json
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from llmlens.core.database import get_db
from llmlens.core.exceptions import not_found
from llmlens.models.brand import Brand, BrandGroup, BrandGroupMember
from llmlens.schemas.brand import (
    BrandCreate,
    BrandUpdate,
    BrandResponse,
    BrandGroupCreate,
    BrandGroupResponse,
)

router = APIRouter(prefix="/brands", tags=["brands"])


@router.get("", response_model=list[BrandResponse])
async def list_brands(
    active_only: bool = True,
    db: AsyncSession = Depends(get_db),
):
    query = select(Brand)
    if active_only:
        query = query.where(Brand.is_active == True)
    query = query.order_by(Brand.is_primary.desc(), Brand.name)
    result = await db.execute(query)
    brands = result.scalars().all()
    response = []
    for b in brands:
        resp = BrandResponse(
            id=b.id,
            name=b.name,
            domain=b.domain,
            category=b.category,
            description=b.description,
            aliases=json.loads(b.aliases) if b.aliases else None,
            is_primary=b.is_primary,
            is_active=b.is_active,
            created_at=b.created_at,
        )
        response.append(resp)
    return response


@router.post("", response_model=BrandResponse, status_code=201)
async def create_brand(
    brand: BrandCreate,
    db: AsyncSession = Depends(get_db),
):
    db_brand = Brand(
        name=brand.name,
        domain=brand.domain,
        category=brand.category,
        description=brand.description,
        aliases=json.dumps(brand.aliases) if brand.aliases else None,
        is_primary=brand.is_primary,
    )
    db.add(db_brand)
    await db.flush()
    await db.refresh(db_brand)
    return BrandResponse(
        id=db_brand.id,
        name=db_brand.name,
        domain=db_brand.domain,
        category=db_brand.category,
        description=db_brand.description,
        aliases=brand.aliases,
        is_primary=db_brand.is_primary,
        is_active=db_brand.is_active,
        created_at=db_brand.created_at,
    )


@router.get("/{brand_id}", response_model=BrandResponse)
async def get_brand(
    brand_id: int,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Brand).where(Brand.id == brand_id))
    brand = result.scalar_one_or_none()
    if not brand:
        raise not_found(f"Brand {brand_id} not found")
    return BrandResponse(
        id=brand.id,
        name=brand.name,
        domain=brand.domain,
        category=brand.category,
        description=brand.description,
        aliases=json.loads(brand.aliases) if brand.aliases else None,
        is_primary=brand.is_primary,
        is_active=brand.is_active,
        created_at=brand.created_at,
    )


@router.patch("/{brand_id}", response_model=BrandResponse)
async def update_brand(
    brand_id: int,
    update: BrandUpdate,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Brand).where(Brand.id == brand_id))
    brand = result.scalar_one_or_none()
    if not brand:
        raise not_found(f"Brand {brand_id} not found")

    update_data = update.model_dump(exclude_unset=True)
    if "aliases" in update_data and update_data["aliases"] is not None:
        update_data["aliases"] = json.dumps(update_data["aliases"])
    for key, value in update_data.items():
        setattr(brand, key, value)

    await db.flush()
    await db.refresh(brand)
    return BrandResponse(
        id=brand.id,
        name=brand.name,
        domain=brand.domain,
        category=brand.category,
        description=brand.description,
        aliases=json.loads(brand.aliases) if brand.aliases else None,
        is_primary=brand.is_primary,
        is_active=brand.is_active,
        created_at=brand.created_at,
    )


@router.delete("/{brand_id}", status_code=204)
async def delete_brand(
    brand_id: int,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Brand).where(Brand.id == brand_id))
    brand = result.scalar_one_or_none()
    if not brand:
        raise not_found(f"Brand {brand_id} not found")
    await db.delete(brand)


@router.post("/groups", response_model=BrandGroupResponse, status_code=201)
async def create_brand_group(
    group: BrandGroupCreate,
    db: AsyncSession = Depends(get_db),
):
    db_group = BrandGroup(name=group.name, description=group.description)
    db.add(db_group)
    await db.flush()

    for bid in group.brand_ids:
        role = "primary" if bid == group.primary_brand_id else "competitor"
        member = BrandGroupMember(group_id=db_group.id, brand_id=bid, role=role)
        db.add(member)

    await db.flush()
    await db.refresh(db_group)
    members = [
        {"brand_id": m.brand_id, "role": m.role}
        for m in db_group.members
    ]
    return BrandGroupResponse(
        id=db_group.id,
        name=db_group.name,
        description=db_group.description,
        members=members,
        created_at=db_group.created_at,
    )


@router.get("/groups", response_model=list[BrandGroupResponse])
async def list_brand_groups(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(BrandGroup))
    groups = result.scalars().all()
    response = []
    for g in groups:
        members = [{"brand_id": m.brand_id, "role": m.role} for m in g.members]
        response.append(
            BrandGroupResponse(
                id=g.id,
                name=g.name,
                description=g.description,
                members=members,
                created_at=g.created_at,
            )
        )
    return response
