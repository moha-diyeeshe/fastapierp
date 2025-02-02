from datetime import datetime
from sqlmodel import SQLModel, Field
from sqlalchemy import Column, Integer, String, Text, ForeignKey
from typing import Optional

from api.db.main import Base

class ErrorLog(Base, table=True):
    seen: Optional[int] = Field(default=None, sa_column=Column(Integer, nullable=True))
    line: Optional[int] = Field(default=None, sa_column=Column(Integer, nullable=True))
    reference_doctype: Optional[str] = Field(default=None, sa_column=Column(String(140), nullable=True))
    reference_name: Optional[str] = Field(default=None, sa_column=Column(String(140), nullable=True))
    path: Optional[str] = Field(default=None, sa_column=Column(String(140), nullable=True))
    file: Optional[str] = Field(default=None, sa_column=Column(String(140), nullable=True))
    method: Optional[str] = Field(default=None, sa_column=Column(String(140), nullable=True))
    error: str = Field(sa_column=Column(Text, nullable=False))  # Use Text for potentially very large texts
    full_traceback: str = Field(sa_column=Column(Text, nullable=True))  # Use Text for potentially very large texts
    trace_id: Optional[str] = Field(default=None, sa_column=Column(String(140), nullable=True))
    user_tags: Optional[str] = Field(default=None, alias="user_tags", sa_column=Column(Text, nullable=True))

