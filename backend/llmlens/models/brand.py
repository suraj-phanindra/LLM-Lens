"""Brand and competitive group models."""

from datetime import datetime
from sqlalchemy import String, Boolean, Integer, DateTime, ForeignKey, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from llmlens.core.database import Base


class Brand(Base):
    __tablename__ = "brands"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    domain: Mapped[str | None] = mapped_column(String(255))
    category: Mapped[str | None] = mapped_column(String(100))
    description: Mapped[str | None] = mapped_column(Text)
    aliases: Mapped[str | None] = mapped_column(Text)  # JSON array as text
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    mentions: Mapped[list["BrandMention"]] = relationship(back_populates="brand", lazy="selectin")
    snapshots: Mapped[list["VisibilitySnapshot"]] = relationship(
        back_populates="brand", lazy="selectin"
    )


class BrandGroup(Base):
    __tablename__ = "brand_groups"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255))
    description: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    members: Mapped[list["BrandGroupMember"]] = relationship(
        back_populates="group", lazy="selectin", cascade="all, delete-orphan"
    )


class BrandGroupMember(Base):
    __tablename__ = "brand_group_members"

    id: Mapped[int] = mapped_column(primary_key=True)
    group_id: Mapped[int] = mapped_column(ForeignKey("brand_groups.id", ondelete="CASCADE"))
    brand_id: Mapped[int] = mapped_column(ForeignKey("brands.id", ondelete="CASCADE"))
    role: Mapped[str] = mapped_column(String(50), default="competitor")  # primary, competitor

    group: Mapped["BrandGroup"] = relationship(back_populates="members")
    brand: Mapped["Brand"] = relationship()
