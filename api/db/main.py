from datetime import datetime
from typing import List, Optional
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlmodel import Field, Text,Column, SQLModel,BigInteger
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy.orm import sessionmaker
from config import Config as settings

async_engine = create_async_engine(url=settings.database_url)
Base = declarative_base()
async_session = sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False
)

def get_all_subclasses(cls):
    """
    Recursively get all subclasses of a given class.
    """
    subclasses = set(cls.__subclasses__())
    for subclass in cls.__subclasses__():
        subclasses.update(get_all_subclasses(subclass))
    return subclasses








def get_model_names() -> List[str]:
    """
    Retrieves the names of models (class names) that inherit from either the custom Base class 
    or SQLModel and are registered in the database with a __tablename__ attribute.
    """
    # Get all subclasses of Base and SQLModel
    all_classes = get_all_subclasses(Base) | get_all_subclasses(SQLModel)

    # Filter classes with the __tablename__ attribute
    models = [
        cls.__name__ for cls in all_classes if hasattr(cls, "__tablename__")
    ]
    return models



class Base(SQLModel):
    id: Optional[int] = Field(
        default=None,
        primary_key=True,
        sa_type=BigInteger,  # Specify BIGINT type
        sa_column_kwargs={"autoincrement": True}
    )
    created_by_id: Optional[int] = Field(default=None, foreign_key="user.id", nullable=True)
    modified_by_id: Optional[int] = Field(default=None, foreign_key="user.id", nullable=True)
    created_date: datetime = Field(default_factory=datetime.utcnow)
    modified_date: Optional[datetime] = Field(default_factory=datetime.utcnow)
    disabled: Optional[bool] = Field(default=False)
    idx: Optional[int] = Field(default=None)
    comment: Optional[str] = Field(
        default=None,
        sa_type=Text,  # Use SQLAlchemy Text type directly
        nullable=True
    )


async def init_db():
    """Create the database tables"""
    async with async_engine.begin() as conn:
        # from db.models import Book, User, Review, Tag
        await conn.run_sync(SQLModel.metadata.create_all)


async def get_session() -> AsyncSession:
    """Dependency to provide the session object"""
    async with async_session() as session:
        yield session





