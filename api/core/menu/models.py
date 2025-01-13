from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
from datetime import datetime


class Menu(SQLModel, table=True):
    __tablename__ = 'menus'

    id: Optional[int] = Field(default=None, primary_key=True)
    parent_id: Optional[int] = Field(default=None, foreign_key="menus.id", nullable=True)
    name: str = Field(max_length=100)
    icon: Optional[str] = Field(default=None, max_length=50)
    url: str = Field(max_length=255)
    sort_by: int
    created_at: datetime = Field(default_factory=datetime.utcnow)

    updated_at: datetime = Field(default_factory=datetime.utcnow, nullable=True)

    # Menus → Permissions (One-to-Many)
    permissions: List["Permission"] = Relationship(back_populates="menu")

