from typing import List, Optional
from api.core.auth.schemas import UserModel
from fastapi import APIRouter, Depends, status
from sqlmodel.ext.asyncio.session import AsyncSession
from api.db.main import get_session
from .service import RoleService
from .schemas import AssignRolesSchema, PaginatedRolesResponse, RoleCreateModel, RoleModel, RoleUpdateModel

role_router = APIRouter()
role_service = RoleService()


@role_router.post("/create", status_code=status.HTTP_201_CREATED, response_model=RoleModel)
async def create_role(role_data: RoleCreateModel, session: AsyncSession = Depends(get_session)):
    return await role_service.create_role(session, role_data)

@role_router.get("/roles", response_model=PaginatedRolesResponse)
async def get_roles(
    query: Optional[str] = None,
    limit: int = 10,
    offset: int = 0,
    session: AsyncSession = Depends(get_session),
):
    """
    Retrieve all roles with optional filtering and pagination.

    Args:
        query (str): Search query to filter roles by name.
        limit (int): Number of roles to return. Use -1 for no limit.
        offset (int): Number of roles to skip.

    Returns:
        PaginatedRolesResponse: Roles with metadata for pagination.
    """
    return await role_service.get_all_roles(session, query=query, limit=limit, offset=offset)


@role_router.get("/get/{role_id}", response_model=PaginatedRolesResponse)
async def get_role(role_id: int, session: AsyncSession = Depends(get_session)):
    return await role_service.get_role_by_id(session, role_id)


@role_router.put("/update/{role_id}", response_model=RoleModel)
async def update_role(role_id: int, role_data: RoleUpdateModel, session: AsyncSession = Depends(get_session)):
    return await role_service.update_role(session, role_id, role_data)


@role_router.delete("/delete/{role_id}", status_code=status.HTTP_200_OK)
async def delete_role(role_id: int, session: AsyncSession = Depends(get_session)):
    return await role_service.delete_role(session, role_id)




