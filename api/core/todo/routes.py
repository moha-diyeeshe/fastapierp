from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel.ext.asyncio.session import AsyncSession

from api.core.auth.models import User
from api.utility.dependencies import get_current_user
from .schemas import ToDoBase, ToDoRead,  PaginatedToDosResponse, ToDoUpdate
from .service import ToDoService
from api.db.main import get_session

todo_router = APIRouter()
todo_service = ToDoService()

# Create a new ToDo
@todo_router.post("/todos", response_model=List[ToDoRead], status_code=status.HTTP_201_CREATED)
async def create_todos_bulk(
    todos_data: List[ToDoBase],  # Accept a list of ToDoBase objects
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session)
):
    db_todos = await todo_service.create_todos(
        session=session,
        user_id=current_user.id,
        todos_data=todos_data
    )
    if not db_todos:
        raise HTTPException(status_code=500, detail="Failed to create the ToDos")
    return db_todos

# Get a ToDo by ID
@todo_router.get("/todos/{todo_id}", response_model=ToDoRead)
async def read_todo(
    todo_id: int,
    session: AsyncSession = Depends(get_session)
):
    return await todo_service.get_todo_by_id(session, todo_id)

@todo_router.put("/todos/{todo_id}", response_model=ToDoRead, summary="Update a ToDo item")
async def update_todo(
    todo_id: int,
    todo_updates: ToDoUpdate,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user)
) -> ToDoRead:
    """
    Update a specific ToDo item by ID.

    Parameters:
    - todo_id (int): The unique identifier for the ToDo item.
    - todo_updates (ToDoUpdate): Fields within the ToDo item that should be updated.
    - session (AsyncSession): The database session.
    - current_user (User): The currently authenticated user.

    Returns:
    - ToDoRead: The updated ToDo item.

    Raises:
    - HTTPException: If the ToDo item cannot be found.
    """
    updated_todo = await todo_service.update_todo(session, todo_id, todo_updates.dict(exclude_unset=True), user_id=current_user.id)
    if not updated_todo:
        raise HTTPException(status_code=404, detail="ToDo not found")
    return updated_todo

# Delete a ToDo
@todo_router.delete("/todos/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_todo_route(
    todo_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    success = await todo_service.delete_todo(session, todo_id, user_id=current_user.id)
    if not success:
        raise HTTPException(status_code=404, detail="ToDo not found or already disabled")
    return {"message": "ToDo deleted successfully"}

# Get all ToDos with pagination
@todo_router.get("/todos", response_model=PaginatedToDosResponse)
async def read_todos(
    skip: int = Query(0, description="Number of ToDos to skip for pagination"),
    limit: int = Query(10, description="Maximum number of ToDos returned"),
    search_query: Optional[str] = Query(None, description="Search query to filter ToDos"),
    session: AsyncSession = Depends(get_session)
):
    todos = await todo_service.get_all_todos(session, skip=skip, limit=limit, search_query=search_query)
    total = len(await todo_service.get_all_todos(session, search_query=search_query))  # Inefficient for large datasets
    return {"todos": todos, "total": total, "limit": limit, "offset": skip}






@todo_router.get("/test-error")
async def test_error():
    raise HTTPException(status_code=500, detail="This is a simulated server error.")
