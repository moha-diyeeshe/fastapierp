import os
from typing import List, Optional
from fastapi import HTTPException
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select
from datetime import datetime

from api.core.activity_log.service import ActivityLogService
from api.core.todo.schemas import ToDoBase, ToDoRead
from .models import ToDo


activity_log_service = ActivityLogService()


class ToDoService:
    async def create_todos(
    self, 
    session: AsyncSession, 
    user_id: int, 
    todos_data: List[ToDoBase]
) -> List[ToDoRead]:
        """Create multiple ToDo items with given data."""
        todos_to_create = []
        for idx, todo_data in enumerate(todos_data, start=1):
            comment = f"Record {idx}: {todo_data.description or 'No description'}"
            if todo_data.comment:
                comment = f"{todo_data.comment}\n{comment}"

            todo_dict = todo_data.model_dump()
            todo_dict.update({
                "created_by_id": user_id,
                "modified_by_id": user_id,
                "created_date": datetime.utcnow(),
                "modified_date": datetime.utcnow(),
                "idx": idx,
                "comment": comment,
            })
            todos_to_create.append(ToDo(**todo_dict))

        session.add_all(todos_to_create)
        await session.commit()

        
        # Refresh and convert SQLModel objects to Pydantic models
        todos_read = []
        for todo in todos_to_create:
            await session.refresh(todo)
            # Convert using the dict and then validate
            todo_dict = todo.dict()
            todos_read.append(ToDoRead(**todo_dict))
       
        # Serialize the todo_dict before logging
        serialized_data_after = activity_log_service.serialize_data(todo_dict)

        # Log the activity for each created ToDo
        await activity_log_service.create_activity_log(
            session=session,
            user_id=user_id,
            action="CREATE",
            model_name="ToDo",
            record_id=todo.id,
            data_after=serialized_data_after,  # Use serialized data
        )
        return todos_read

    
    async def get_todo_by_id(self, session: AsyncSession, todo_id: int) -> ToDo:
        """Retrieve a ToDo by its ID."""
        result = await session.exec(select(ToDo).where(ToDo.id == todo_id,ToDo.disabled==False))
        db_todo = result.first()
        if not db_todo:
            raise HTTPException(status_code=404, detail="ToDo not found")
        return db_todo

    async def update_todo(self, session: AsyncSession, todo_id: int, updates: dict, user_id: int) -> ToDo:
        """Update a single ToDo item's details based on provided updates, particularly appending comments."""
        db_todo = await self.get_todo_by_id(session, todo_id)
        if not db_todo:
            raise HTTPException(status_code=404, detail="ToDo not found")
        

        # Save the data before the update
        data_before = db_todo.model_dump()

        # Special handling for the 'comment' field
        if 'comment' in updates and updates['comment']:
            current_comment = db_todo.comment or ""
            # Append the new comment to the existing one, separated by a newline or other delimiter
            db_todo.comment = f"{current_comment}\n{updates['comment']}" if current_comment else updates['comment']

        # Update other fields as usual
        for key, value in updates.items():
            if key != 'comment' and hasattr(db_todo, key):  # Ensure we do not re-update the comment
                setattr(db_todo, key, value)

        db_todo.modified_date = datetime.utcnow()
        db_todo.modified_by_id = user_id
        session.add(db_todo)
        await session.commit()
        await session.refresh(db_todo)
        
        # Save the data after the update
        data_after = db_todo.model_dump()

        # Serialize the data before and after the update
        serialized_data_before = activity_log_service.serialize_data(data_before)
        serialized_data_after = activity_log_service.serialize_data(data_after)


        print("Logging Update Activity - Before:", serialized_data_before)
        print("Logging Update Activity - After:", serialized_data_after)


        try:
            # Ensure logging happens inside try block
            await activity_log_service.create_activity_log(
                session=session,
                user_id=user_id,
                action="UPDATE",
                model_name="ToDo",
                record_id=todo_id,
                data_before=serialized_data_before,  # Log the data before the update
                data_after=serialized_data_after,    # Log the data after the update
            )
        except Exception as e:
            print(f"Failed to log update activity: {e}")


        return db_todo


    async def delete_todo(self, session: AsyncSession, todo_id: int, user_id: int) -> bool:
        """Soft delete a ToDo by marking it as disabled."""
        db_todo = await self.get_todo_by_id(session, todo_id)
        if db_todo.disabled:
            return False
        
        data_before = db_todo.model_dump()


        db_todo.disabled = True
        db_todo.modified_by_id = user_id
        db_todo.modified_date = datetime.utcnow()
        session.add(db_todo)
        await session.commit()
        # Serialize data for logging
        serialized_data_before = activity_log_service.serialize_data(data_before)
        serialized_data_after = activity_log_service.serialize_data(db_todo.model_dump())

        # Log the delete action
        await activity_log_service.create_activity_log(
            session=session,
            user_id=user_id,
            action="DELETE",  # Mark as DELETE
            model_name="ToDo",
            record_id=todo_id,
            data_before=serialized_data_before,
            data_after=serialized_data_after,  # Still logs soft-deleted state
        )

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
