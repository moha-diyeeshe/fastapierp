from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlmodel.ext.asyncio.session import AsyncSession
from typing import Optional, List
from api.core.permissions.schemas import (
    PaginatedPermissionsResponse,
    PermissionModel,
    PermissionCreateModel,
    PermissionUpdateModel,
)
from api.core.permissions.service import PermissionService
from api.db.main import get_session

permission_router = APIRouter()
permission_service = PermissionService()


@permission_router.post("/create", response_model=PermissionModel, status_code=201)
async def create_permission(
    permission_data: PermissionCreateModel, session: AsyncSession = Depends(get_session)
):
    """
    Create a new permission after validating the menu ID.
    """

    # Validate if the menu_id exists
    if not await permission_service.check_menu_exists(session, permission_data.menu_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Menu with ID {permission_data.menu_id} does not exist."
        )


    # Check for duplicate permission name
    existing_permission = await permission_service.check_permission_exists(session, permission_data.name)
    if existing_permission:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Permission with name '{permission_data.name}' already exists."
        )

    # Create permission
    return await permission_service.create_permission_query(session, permission_data.dict())







@permission_router.put("/permissions/{permission_id}", response_model=PermissionModel)
async def update_permission(
    permission_id: int,
    permission_data: PermissionUpdateModel,
    session: AsyncSession = Depends(get_session),
):
    """
    Update an existing permission by its ID after validating the data.
    """

    # Fetch the permission by ID
    permission = await permission_service.get_permission_by_id_query(session, permission_id)
    if not permission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Permission with ID {permission_id} not found."
        )

    # If updating `menu_id`, validate its existence
    if permission_data.menu_id and not await permission_service.check_menu_exists(session, permission_data.menu_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Menu with ID {permission_data.menu_id} does not exist."
        )

    # If updating `name`, ensure it does not duplicate another permission
    if permission_data.name and permission_data.name != permission.name:
        existing_permission = await permission_service.check_permission_exists(session, permission_data.name)
        if existing_permission:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Permission with name '{permission_data.name}' already exists."
            )

    # Update and return the updated permission
    return await permission_service.update_permission_query(session, permission, permission_data.dict(exclude_unset=True))


@permission_router.delete("/permissions/{permission_id}", status_code=status.HTTP_200_OK)
async def delete_permission(permission_id: int, session: AsyncSession = Depends(get_session)):
    """
    Delete a permission by its ID.
    """
    # Fetch permission
    permission = await permission_service.get_permission_by_id_query(session, permission_id)
    if not permission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Permission with ID {permission_id} not found."
        )
    # Delete permission
    await permission_service.delete_permission_query(session, permission)
    return {"message": f"Permission with ID {permission_id} has been deleted."}


@permission_router.get("", response_model=PaginatedPermissionsResponse)
async def get_permissions(
    query: Optional[str] = Query(None, description="Search query to filter permissions by name"),
    limit: int = Query(10, description="Number of permissions to return. Use -1 for no limit."),
    offset: int = Query(0, description="Number of permissions to skip."),
    session: AsyncSession = Depends(get_session),
):
    """
    Retrieve all permissions with optional filtering and pagination.
    """
    permissions = await permission_service.get_all_permissions_query(session, query=query)
    total = len(permissions)

    paginated_permissions = permissions[offset: offset + limit] if limit != -1 else permissions

    formatted_permissions = [
        {
            "id": perm.id,
            "name": perm.name,
            "description": perm.description,
            "menu_id": perm.menu_id,
            "menu_name": perm.menu.name if perm.menu else None,
        }
        for perm in paginated_permissions
    ]

    return {
        "permissions": formatted_permissions,
        "total": total,
        "limit": limit,
        "offset": offset,
        "query": query,
    }


@permission_router.get("/{permission_id}", response_model=PermissionModel)
async def get_permission_by_id(permission_id: int, session: AsyncSession = Depends(get_session)):
    """
    Retrieve a permission by its ID.
    """
    permission = await permission_service.get_permission_by_id_query(session, permission_id)
    if not permission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Permission with ID {permission_id} not found."
        )
    return permission
