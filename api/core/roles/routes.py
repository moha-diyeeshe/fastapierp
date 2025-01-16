from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import List, Optional
from sqlmodel.ext.asyncio.session import AsyncSession
from api.core.permissions.service import PermissionService
from api.db.main import get_session
from api.utility.dependencies import RoleChecker
from .schemas import (
    AssignPermissionsResponseModel,
    AssignPermissionsSchema,
    PaginatedRolesResponse,
    RoleCreateModel,
    RoleCreationResponseModel,
    RoleModel,
    RolePermissionsDifferenceResponseModel,
    RoleUpdateModel,
)
from .service import RoleService
from .models import Role

role_router = APIRouter()
role_service = RoleService()
permission_service = PermissionService()


@role_router.post(
    "/add",
    response_model=RoleCreationResponseModel,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(RoleChecker(allowed_permissions=["add_role"]))]
)
async def create_role(role_data: RoleCreateModel, session: AsyncSession = Depends(get_session)):
    """
    Create a new role and return it with all associated data and a success message.
    """
    # Check if the role already exists
    existing_role = await role_service.get_role_by_name(session, role_data.name)
    if existing_role:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Role with this name already exists."
        )

    # Create the new role
    role = Role(**role_data.model_dump())
    await role_service.create_role(session, role)

    # Fetch the created role with relationships using `get_role_with_relationships`
    created_role = await role_service.get_role_with_relationships(session, role.id)
    if not created_role:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch the created role with relationships."
        )

    # Convert the created role to RoleModel
    role_model = RoleModel.model_validate(created_role)

    # Return the success message and the role
    return RoleCreationResponseModel(
        message=f"Role {role_model.name} created successfully.",
        role=role_model
    )


@role_router.get("/roles", response_model=PaginatedRolesResponse,
                 dependencies=[
                     Depends(RoleChecker(allowed_permissions=["role"]))]
                 )
async def get_roles(
        query: Optional[str] = Query(None, description="Filter roles by name"),
        limit: int = Query(
            10, description="Limit the number of roles returned"),
        offset: int = Query(0, description="Offset for pagination"),
        session: AsyncSession = Depends(get_session),
):
    """
    Retrieve all roles with optional filtering and pagination, including nested permissions and menus.
    """
    roles = await role_service.get_all_roles(session, query=query)

    # Total count
    total = len(roles)

    # Apply pagination
    paginated_roles = roles[offset: offset + limit] if limit != -1 else roles

    # Return paginated roles
    return {
        "roles": paginated_roles,
        "total": total,
        "limit": limit,
        "offset": offset,
        "query": query,
    }


@role_router.get("/get/{role_id}", response_model=RoleModel,
                 dependencies=[Depends(RoleChecker(allowed_permissions=["role"]))])
async def get_role(role_id: int, session: AsyncSession = Depends(get_session)):
    """
    Retrieve a role by its ID with permissions and menus.
    """
    role = await role_service.get_role_with_relationships(session, role_id)
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Role with ID {role_id} not found."
        )
    return role


@role_router.put("/update/{role_id}", response_model=RoleCreationResponseModel,
                 dependencies=[Depends(RoleChecker(allowed_permissions=["update_role"]))])
async def update_role(
        role_id: int,
        role_data: RoleUpdateModel,
        session: AsyncSession = Depends(get_session),
):
    """
    Update a role by its ID and return it with all associated relationships.
    """
    # Fetch the role to update
    role = await role_service.get_role_by_id(session, role_id)
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Role with ID {role_id} not found."
        )

    # Update role fields
    for key, value in role_data.model_dump(exclude_unset=True).items():
        setattr(role, key, value)

    # Commit the update
    await role_service.update_role(session, role)

    # Fetch the updated role with relationships
    updated_role = await role_service.get_role_with_relationships(session, role_id)
    if not updated_role:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch the updated role with relationships."
        )

    # Convert to RoleModel
    role_model = RoleModel.model_validate(updated_role)

    # Return the response
    return RoleCreationResponseModel(
        message=f"Role '{role_model.name}' updated successfully.",
        role=role_model
    )


@role_router.delete("/delete/{role_id}", status_code=status.HTTP_200_OK,
                    dependencies=[Depends(RoleChecker(allowed_permissions=["delete_role"]))])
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











@role_router.post(
    "/roles/{role_id}/assign-permissions",
    response_model=AssignPermissionsResponseModel,
    dependencies=[Depends(RoleChecker(allowed_permissions=["assign_permission_to_role"]))],
)
async def assign_permissions_to_role(
    role_id: int,  # Path parameter
    assign_data: AssignPermissionsSchema,  # Request body
    session: AsyncSession = Depends(get_session),
    role_service: RoleService = Depends(),
    permission_service: PermissionService = Depends(),
):
    """
    Assign permissions to a role after removing all existing permissions.
    Return details about the new and previous permissions.
    """
    # Validate role existence
    role = await role_service.get_role_by_id(session, role_id)
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Role with ID {role_id} not found.",
        )

    # Fetch existing permissions
    existing_permissions = await role_service.get_existing_permissions(session, role_id)

    # Validate new permissions
    permissions = []
    for permission_id in assign_data.permission_ids:
        permission = await permission_service.get_permission_by_id_query(session, permission_id)
        if not permission:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Permission with ID {permission_id} not found.",
            )
        permissions.append(permission)

    # Remove all existing permissions for the role
    await role_service.delete_existing_permissions(session, role_id)

    # Assign new permissions
    await role_service.add_permissions_to_role(session, role_id, assign_data.permission_ids)

    return AssignPermissionsResponseModel(
        message="Permissions assigned successfully.",
        new_permissions=[perm.name for perm in permissions],
    )



@role_router.get(
    "/roles/{role_id}/permissions-difference",
    response_model=RolePermissionsDifferenceResponseModel,
    dependencies=[Depends(RoleChecker(allowed_permissions=["assign_permission_to_role"]))],
)
async def get_role_permissions_difference(
    role_id: int,
    session: AsyncSession = Depends(get_session),
    role_service: RoleService = Depends(),
):
    """
    Retrieve the permissions a role currently has and the permissions it does not have.

    Args:
        role_id (int): ID of the role to fetch permissions for.

    Returns:
        RolePermissionsDifferenceResponseModel: Details of assigned and unassigned permissions.
    """
    # Validate role existence
    role = await role_service.get_role_by_id(session, role_id)
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Role with ID {role_id} not found.",
        )

    # Get permissions difference using the service function
    assigned_permissions, all_permissions = await role_service.get_role_permissions_difference(session, role_id)

    # Calculate unassigned permissions
    assigned_permission_ids = {perm.id for perm in assigned_permissions}
    unassigned_permissions = [perm for perm in all_permissions if perm.id not in assigned_permission_ids]

    return RolePermissionsDifferenceResponseModel(
        assigned_permissions=[perm for perm in assigned_permissions],
        unassigned_permissions=[perm for perm in unassigned_permissions],
    )
