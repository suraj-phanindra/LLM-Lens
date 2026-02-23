"""Brand schemas."""

from pydantic import BaseModel
from datetime import datetime


class BrandCreate(BaseModel):
    name: str
    domain: str | None = None
    category: str | None = None
    description: str | None = None
    aliases: list[str] | None = None
    is_primary: bool = False


class BrandUpdate(BaseModel):
    name: str | None = None
    domain: str | None = None
    category: str | None = None
    description: str | None = None
    aliases: list[str] | None = None
    is_primary: bool | None = None
    is_active: bool | None = None


class BrandResponse(BaseModel):
    id: int
    name: str
    domain: str | None
    category: str | None
    description: str | None
    aliases: list[str] | None
    is_primary: bool
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class BrandGroupCreate(BaseModel):
    name: str
    description: str | None = None
    brand_ids: list[int]
    primary_brand_id: int


class BrandGroupResponse(BaseModel):
    id: int
    name: str
    description: str | None
    members: list[dict]
    created_at: datetime

    model_config = {"from_attributes": True}
