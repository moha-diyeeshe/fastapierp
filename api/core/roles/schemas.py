from typing import List, Optional
from api.core.permissions.schemas import PermissionModel
from pydantic import BaseModel, Field, field_validator, ConfigDict


class RoleCreateModel(BaseModel):
    name: str = Field(..., max_length=50, example="Admin")
    description: Optional[str] = Field(None, max_length=255, example="Administrator role with full access")

    @field_validator("name")
    def validate_name(cls, value):
        if len(value.strip()) == 0:
            raise ValueError("Role name cannot be empty or whitespace.")
        return value

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {
            "title": "Role Create Schema",
            "description": "Schema for creating a role in the system.",
            "examples": [
                {"name": "Admin", "description": "Administrator role with full access"},
                {"name": "Editor", "description": "Role with limited editing rights"},
            ],
        },
    }


class RoleModel(BaseModel):
    id: int
    name: str
    description: Optional[str]
    permissions: List[PermissionModel] = []  # Permissions are nested here
    model_config = ConfigDict(from_attributes=True)


class RoleUpdateModel(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=50, example="Manager")
    description: Optional[str] = Field(None, max_length=255, example="Updated role description")

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {
            "title": "Role Update Schema",
            "description": "Schema for updating role details.",
            "examples": [
                {"name": "Manager", "description": "Updated manager role description"}
            ],
        },
    }


class PaginatedRolesResponse(BaseModel):
    roles: List[RoleModel]
    total: int
    limit: int
    offset: int
    query: Optional[str] = None


class RoleCreationResponseModel(BaseModel):
    message: str
    role: RoleModel = []

    model_config = ConfigDict(from_attributes=True)


class AssignRolesSchema(BaseModel):
    user_id: int
    role_ids: List[int]

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "user_id": 1,
                "role_ids": [1, 2, 3]  # List of role IDs to assign to the user
            }
        }
    )


class AssignPermissionsSchema(BaseModel):
    role_id: int
    permission_ids: List[int]


class AssignPermissionsResponseModel(BaseModel):
    message: str
    new_permissions: List[str]

    # existing_permissions: List[str]
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "message": "Permissions assigned successfully.",
                "new_permissions": ["View Dashboard", "Edit Users"],
                "existing_permissions": ["Delete Records"],
            }
        }
    )
