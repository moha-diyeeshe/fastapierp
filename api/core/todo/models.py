from datetime import datetime
from sqlmodel import SQLModel, Field, String, Integer
from typing import Optional
from sqlalchemy import Column, ForeignKey

from api.db.main import Base

class ToDo(Base, table=True):
    __tablename__ = 'todo'
    status: Optional[str] = Field(default=None, sa_column=Column(String(140), nullable=True))
    priority: Optional[str] = Field(default=None, sa_column=Column(String(140), nullable=True))
    color: Optional[str] = Field(default=None, sa_column=Column(String(140), nullable=True))
    date: Optional[datetime] = Field(default=None, nullable=True)
    allocated_to_id: Optional[int] = Field(default=None, sa_column=Column(Integer, ForeignKey("user.id"), nullable=True))
    description: Optional[str] = Field(default=None, nullable=True)
    reference_type: Optional[str] = Field(default=None, sa_column=Column(String(140), nullable=True))
    reference_name: Optional[str] = Field(default=None, sa_column=Column(String(140), nullable=True))
    role_id: Optional[int] = Field(default=None, sa_column=Column(Integer, ForeignKey("role.id"), nullable=True))
    assigned_by_id: Optional[int] = Field(default=None, sa_column=Column(Integer, ForeignKey("user.id"), nullable=True))
    assigned_by_full_name: Optional[str] = Field(default=None, sa_column=Column(String(140), nullable=False))
    sender: Optional[str] = Field(default=None, sa_column=Column(String(140), nullable=True))


    # assignment_rule_id: Optional[int] = Field(foreign_key="assignment_rule.id", nullable=True)




    
