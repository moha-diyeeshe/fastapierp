import os
from typing import Optional
from fastapi import HTTPException
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select
from datetime import datetime
from .models import ToDo

class ToDoService:
    async def create_todo(self, session: AsyncSession, user_id: int, data: dict) -> ToDo:
        """Create a new ToDo item with given data."""
        data.update({
            "created_by_id": user_id,
            "modified_by_id": user_id,
            "created_date": datetime.utcnow(),
            "modified_date": datetime.utcnow(),
        })
        db_todo = ToDo(**data)
        session.add(db_todo)
        await session.commit()
        await session.refresh(db_todo)
        return db_todo

    async def get_todo_by_id(self, session: AsyncSession, todo_id: int) -> ToDo:
        """Retrieve a ToDo by its ID."""
        result = await session.exec(select(ToDo).where(ToDo.id == todo_id,ToDo.disabled==False))
        db_todo = result.first()
        if not db_todo:
            raise HTTPException(status_code=404, detail="ToDo not found")
        return db_todo

    async def update_todo(self, session: AsyncSession, todo_id: int, updates: dict, user_id: int) -> ToDo:
        """Update ToDo details based on provided updates."""
        db_todo = await self.get_todo_by_id(session, todo_id)
        for key, value in updates.items():
            if hasattr(db_todo, key):
                setattr(db_todo, key, value)
        db_todo.modified_date = datetime.utcnow()
        db_todo.modified_by_id = user_id
        session.add(db_todo)
        await session.commit()
        await session.refresh(db_todo)
        return db_todo

    async def delete_todo(self, session: AsyncSession, todo_id: int, user_id: int) -> bool:
        """Soft delete a ToDo by marking it as disabled."""
        db_todo = await self.get_todo_by_id(session, todo_id)
        if db_todo.disabled:
            return False
        db_todo.disabled = True
        db_todo.modified_by_id = user_id
        db_todo.modified_date = datetime.utcnow()
        session.add(db_todo)
        await session.commit()
        return True

    async def get_all_todos(self, session: AsyncSession, skip: int = 0, limit: int = 10, search_query: Optional[str] = None) -> list[ToDo]:
        """Retrieve all ToDo items with optional search, pagination."""
        query = select(ToDo).where(ToDo.disabled == False)  # Filter out disabled ToDos
        if search_query:
            search_condition = (
                ToDo.description.ilike(f"%{search_query}%") |
                ToDo.priority.ilike(f"%{search_query}%")
            )
            query = query.where(search_condition)
        query = query.offset(skip).limit(limit)
        result = await session.exec(query)
        return result.all()

    # Additional methods can be added for more specific queries like filtering by status, priority, etc.
