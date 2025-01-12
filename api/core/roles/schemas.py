from typing import List, Optional
from pydantic import BaseModel, Field


class RoleCreateModel(BaseModel):
    name: str = Field(..., max_length=50, example="Admin")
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

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {
            "title": "Role Schema",
            "description": "Schema representing a role in the system.",
            "examples": [
                {"id": 1, "name": "Admin", "description": "Administrator role"},
                {"id": 2, "name": "Editor", "description": "Content editor role"},
            ],
        },
    }


class RoleUpdateModel(BaseModel):
    name: Optional[str] = Field(None, max_length=50, example="Manager")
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













class AssignRolesSchema(BaseModel):
    user_id: int
    role_ids: List[int]

    class Config:
        schema_extra = {
            "example": {
                "user_id": 1,
                "role_ids": [1, 2, 3]  # List of role IDs to assign to the user
            }
        }
