from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import List, Optional
from sqlmodel.ext.asyncio.session import AsyncSession
from api.db.main import get_session
from .schemas import (
    AssignPermissionsResponseModel,
    AssignPermissionsSchema,
    PaginatedRolesResponse,
    RoleCreateModel,
    RoleModel,
    RoleUpdateModel,
)
from .service import RoleService
from .models import Role

role_router = APIRouter()
role_service = RoleService()


@role_router.post("/create", response_model=RoleModel, status_code=status.HTTP_201_CREATED)
async def create_role(role_data: RoleCreateModel, session: AsyncSession = Depends(get_session)):
    """
    Create a new role.
    """
    existing_role = await role_service.get_role_by_name(session, role_data.name)
    if existing_role:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Role with this name already exists."
        )
    role = Role(**role_data.model_dump())
    return await role_service.create_role(session, role)


@role_router.get("/roles", response_model=PaginatedRolesResponse)
async def get_roles(
    query: Optional[str] = Query(None),
    limit: int = Query(10, description="Limit the number of roles returned"),
    offset: int = Query(0, description="Offset for pagination"),
    session: AsyncSession = Depends(get_session),
):
    """
    Retrieve all roles with optional filtering and pagination.
    """
    roles = await role_service.get_all_roles(session, query=query)
    total = len(roles)
    paginated_roles = roles[offset: offset + limit] if limit != -1 else roles
    return {
        "roles": paginated_roles,
        "total": total,
        "limit": limit,
        "offset": offset,
        "query": query,
    }


@role_router.get("/get/{role_id}", response_model=RoleModel)
async def get_role(role_id: int, session: AsyncSession = Depends(get_session)):
    """
    Retrieve a role by its ID.
    """
    role = await role_service.get_role_by_id(session, role_id)
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Role with ID {role_id} not found."
        )
    return role


@role_router.put("/update/{role_id}", response_model=RoleModel)
async def update_role(
    role_id: int,
    role_data: RoleUpdateModel,
    session: AsyncSession = Depends(get_session),
):
    """
    Update a role by its ID.
    """
    role = await role_service.get_role_by_id(session, role_id)
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Role with ID {role_id} not found."
        )
    for key, value in role_data.model_dump(exclude_unset=True).items():
        setattr(role, key, value)
    return await role_service.update_role(session, role)


@role_router.delete("/delete/{role_id}", status_code=status.HTTP_200_OK)
async def delete_role(role_id: int, session: AsyncSession = Depends(get_session)):
    """
    Delete a role by its ID.
    """
    role = await role_service.get_role_by_id(session, role_id)
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Role with ID {role_id} not found."
        )
    await role_service.delete_role(session, role)
    return {"message": f"Role with ID {role_id} has been deleted."}


# @role_router.post("/assign-permissions", response_model=AssignPermissionsResponseModel)
# async def assign_permissions_to_role(
#     assign_data: AssignPermissionsSchema,
#     session: AsyncSession = Depends(get_session),
# ):
#     """
#     Assign permissions to a role after removing all existing permissions.
#     """
#     # Validate role existence
#     role = await role_service.get_role_by_id(session, assign_data.role_id)
#     if not role:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail=f"Role with ID {assign_data.role_id} not found."
#         )

#     # Validate permission existence
#     permissions = []
#     for permission_id in assign_data.permission_ids:
#         permission = await role_service.get_permission_by_id(session, permission_id)
#         if not permission:
#             raise HTTPException(
#                 status_code=status.HTTP_404_NOT_FOUND,
#                 detail=f"Permission with ID {permission_id} not found."
#             )
#         permissions.append(permission)

#     # Remove existing permissions and assign new ones
#     await role_service.delete_existing_permissions(session, assign_data.role_id)
#     await role_service.add_permissions_to_role(session, assign_data.role_id, assign_data.permission_ids)

#     return {
#         "message": "Permissions assigned successfully.",
#         "new_permissions": [perm.name for perm in permissions],
#     }










@role_router.post("/assign-permissions", response_model=AssignPermissionsResponseModel)
async def assign_permissions_to_role(
    assign_data: AssignPermissionsSchema,
    session: AsyncSession = Depends(get_session),
):
    """
    Assign permissions to a role after removing all existing permissions.
    Return details about the new and previous permissions.
    """
    # Validate role existence
    role = await role_service.get_role_by_id(session, assign_data.role_id)
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Role with ID {assign_data.role_id} not found."
        )

    # Fetch existing permissions using service
    existing_permissions = await role_service.get_existing_permissions(session, assign_data.role_id)

    # Remove all existing permissions for the role
    await role_service.delete_existing_permissions(session, assign_data.role_id)

    # Fetch and validate new permissions
    permissions = []
    for permission_id in assign_data.permission_ids:
        permission = await role_service.get_permission_by_id(session, permission_id)
        if not permission:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Permission with ID {permission_id} not found."
            )
        permissions.append(permission)

    # Assign new permissions
    await role_service.add_permissions_to_role(session, assign_data.role_id, assign_data.permission_ids)

    return {
        "message": "Permissions assigned successfully.",
        "new_permissions": [perm.name for perm in permissions],
        "existing_permissions": [perm.name for perm in existing_permissions],
    }
