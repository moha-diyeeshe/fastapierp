from fastapi import APIRouter, Depends, HTTPException
from sqlmodel.ext.asyncio.session import AsyncSession
from typing import List
from api.core.permissions.schemas import (
    PermissionModel,
    PermissionCreateModel,
    PermissionUpdateModel,
)
from api.core.permissions.service import PermissionService
from api.db.main import get_session

permission_router = APIRouter()
permission_service = PermissionService()


@permission_router.post("/permissions", response_model=PermissionModel, status_code=201)
async def create_permission(
    permission_data: PermissionCreateModel, session: AsyncSession = Depends(get_session)
):
    """
    Create a new permission.
    """
    return await permission_service.create_permission(session, permission_data)


@permission_router.put("/permissions/{permission_id}", response_model=PermissionModel)
async def update_permission(
    permission_id: int,
    permission_data: PermissionUpdateModel,
    session: AsyncSession = Depends(get_session),
):
    """
    Update an existing permission by its ID.
    """
    return await permission_service.update_permission(
        session, permission_id, permission_data
    )


@permission_router.delete("/permissions/{permission_id}", status_code=204)
async def delete_permission(permission_id: int, session: AsyncSession = Depends(get_session)):
    """
    Delete a permission by its ID.
    """
    await permission_service.delete_permission(session, permission_id)
    return {"message": f"Permission with ID {permission_id} has been deleted."}


@permission_router.get("/permissions", response_model=List[PermissionModel])
async def get_permissions(session: AsyncSession = Depends(get_session)):
    """
    Get a list of all permissions.
    """
    return await permission_service.get_permissions(session)


@permission_router.get("/permissions/{permission_id}", response_model=PermissionModel)
async def get_permission_by_id(permission_id: int, session: AsyncSession = Depends(get_session)):
    """
    Get a permission by its ID.
    """
    return await permission_service.get_permission_by_id(session, permission_id)
