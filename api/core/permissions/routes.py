from api.core.menu.schemas import MenuModel
from api.core.permissions.models import Permission
from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlmodel.ext.asyncio.session import AsyncSession
from typing import Optional, List
from api.core.permissions.schemas import (
    PaginatedPermissionsResponse,
    PermissionCreationResponseModel,
    PermissionModel,
    PermissionCreateModel,
    PermissionUpdateModel,
)
from api.core.permissions.service import PermissionService
from api.db.main import get_session
from sqlmodel import select
from sqlalchemy.orm import selectinload

from api.utility.dependencies import RoleChecker

permission_router = APIRouter()
permission_service = PermissionService()


@permission_router.post("/add",
                        response_model=PermissionCreationResponseModel,
                        status_code=201,
                        dependencies=[Depends(RoleChecker(allowed_permissions=["add_permissions"]))]
                        )
async def create_permission(
        permission_data: PermissionCreateModel, session: AsyncSession = Depends(get_session)
):
    """
    Create a new permission and return it with all associated data.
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

    # Create the permission
    created_permission = await permission_service.create_permission_query(session, permission_data.dict())

    # Fetch the created permission with relationships
    fetched_permission = await permission_service.get_permission_by_id_query(session, created_permission.id)
    if not fetched_permission:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch the created permission."
        )

    # Convert the fetched permission to the Pydantic model
    permission_model = PermissionModel.model_validate(fetched_permission)

    # Return the success message and the permission details
    return PermissionCreationResponseModel(
        message=f"Permission '{permission_model.name}' created successfully.",
        permission=permission_model
    )


@permission_router.put("/update/{permission_id}", response_model=PermissionCreationResponseModel,
                       dependencies=[Depends(RoleChecker(allowed_permissions=["update_permissions"]))])
async def update_permission(
        permission_id: int,
        permission_data: PermissionUpdateModel,
        session: AsyncSession = Depends(get_session),
):
    """
    Update an existing permission by its ID and return it with all associated relationships.
    """

    # Fetch the permission to update
    permission = await permission_service.get_permission_by_id_query(session, permission_id)
    if not permission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Permission with ID {permission_id} not found."
        )

    # Check if updating `menu_id`, validate its existence
    if permission_data.menu_id and not await permission_service.check_menu_exists(session, permission_data.menu_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Menu with ID {permission_data.menu_id} does not exist."
        )

    # Check if updating `name`, ensure it doesn't duplicate an existing permission (other than itself)
    if permission_data and permission_data.name != permission.name:
        existing_permission = await permission_service.check_permission_exists(session, permission_data.name)
        if existing_permission and existing_permission.id != permission.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Permission with name '{permission_data.name}' already exists."
            )

    # Prepare the update data
    update_data = permission_data.model_dump(exclude_unset=True)

    # Update the permission
    updated_permission = await permission_service.update_permission_query(session, permission, update_data)

    # Fetch the updated permission with relationships
    fetched_permission = await permission_service.get_permission_by_id_query(session, updated_permission.id)
    if not fetched_permission:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch the updated permission with relationships."
        )

    # Convert to PermissionModel, ensuring nested relationships are converted
    permission_model = PermissionModel(
        id=fetched_permission.id,
        name=fetched_permission.name,
        description=fetched_permission.description,
        menu=MenuModel.model_validate(fetched_permission.menu) if fetched_permission.menu else None,
    )

    # Return the response
    return PermissionCreationResponseModel(
        message=f"Permission '{updated_permission.name}' updated successfully.",
        permission=permission_model
    )


@permission_router.delete("/delete/{permission_id}", status_code=status.HTTP_200_OK,
                          dependencies=[Depends(RoleChecker(allowed_permissions=["delete_permissions"]))])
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


@permission_router.get("", response_model=PaginatedPermissionsResponse,
                       dependencies=[Depends(RoleChecker(allowed_permissions=["permissions"]))])
async def get_permissions(
        query: Optional[str] = Query(None, description="Search query to filter permissions by name"),
        limit: int = Query(10, description="Number of permissions to return. Use -1 for no limit."),
        offset: int = Query(0, description="Number of permissions to skip."),
        session: AsyncSession = Depends(get_session),
):
    """
    Retrieve all permissions with optional filtering and pagination.
    """
    # Fetch permissions using the service
    permissions = await permission_service.get_all_permissions_query(session, query=query)

    # Total count
    total = len(permissions)

    # Apply pagination
    paginated_permissions = permissions[offset: offset + limit] if limit != -1 else permissions

    # Return the paginated permissions (Pydantic will handle nested serialization)
    return {
        "permissions": paginated_permissions,
        "total": total,
        "limit": limit,
        "offset": offset,
        "query": query,
    }


@permission_router.get("/{permission_id}", response_model=PermissionModel,
                       dependencies=[Depends(RoleChecker(allowed_permissions=["permissions"]))])
async def get_permission_by_id(permission_id: int, session: AsyncSession = Depends(get_session)):
    """
    Retrieve a permission by its ID.
    """
    # Fetch permission from the service
    permission = await permission_service.get_permission_by_id_query(session, permission_id)

    # Handle the case where the permission does not exist
    if not permission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Permission with ID {permission_id} not found."
        )

    # Return the permission (Pydantic will handle nested serialization)
    return permission
