from sqlmodel import Relationship, SQLModel, Field
from typing import List, Optional
from datetime import datetime
from api.core.permissions.models import Permission


class Menu(SQLModel, table=True):
    __tablename__ = 'menus'  # Corrected table name with double underscores

    id: Optional[int] = Field(default=None, primary_key=True)
    parent_id: Optional[int] = Field(default=None, foreign_key="menus.id", nullable=True)
    name: str = Field(max_length=100,unique=True)
    icon: Optional[str] = Field(default=None, max_length=50)
    url: str = Field(max_length=255,unique=True)
    # disable: Optional[bool] = False
    sort_by: int
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow, nullable=True)
    # disabled: bool = Field(default=False, index=True)  # Soft delete indicator

    permissions: List["Permission"] = Relationship(back_populates="menu")
