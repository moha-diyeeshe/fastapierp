from typing import List, Optional, Tuple
from api.core.permissions.schemas import PermissionModel
from pydantic import BaseModel, Field, field_validator, ConfigDict


class RoleCreateModel(BaseModel):
    name: str = Field(...,min_length=1, max_length=50, example="Admin")
    description: Optional[str] = Field(None, max_length=255, example="Administrator role with full access")

   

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
    role_ids: List[int]

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "role_ids": [1, 2, 3]  # List of role IDs to assign to the user
            }
        }
    )


class AssignPermissionsSchema(BaseModel):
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



class Roledifferencemodel(BaseModel):

    id: int
    name: str
    description:str

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "name": "Admin",
                "description": "role admin has the access to manage"
            }
        }
    )
    


class RolePermissionsDifferenceResponseModel(BaseModel):
    assigned_permissions: List[Roledifferencemodel]
    unassigned_permissions: List[Roledifferencemodel]

    model_config = ConfigDict(
        json_schema_extra = {
            "example": {
                "assigned_permissions": ["Read Articles", "Edit Articles"],
                "unassigned_permissions": ["Delete Articles", "Publish Articles"]
            }
        }
    
    )