from typing import List, Optional
from datetime import datetime
from api.core.roles.schemas import RoleModel
from pydantic import BaseModel, Field, field_validator, ConfigDict
import re


class UserCreateModel(BaseModel):
    username: Optional[str] = Field(default=None, max_length=24)
    phone: Optional[str] = Field(default=None, min_length=12, max_length=12)
    email: Optional[str] = Field(default=None, max_length=255)
    password: str = Field(default='', max_length=255)
    scm_request: bool = Field(default=False, alias='scm_request')

    @field_validator("phone")
    def validate_phone(cls, value):
        if value is None:
            return value  # Allow `None` if the field is optional
        # Ensure the phone number contains only digits
        if not value.isdigit():
            raise ValueError("Phone number must contain only numeric digits (0-9).")
        allowed_prefixes = [str(prefix) for prefix in range(25260, 25281)]  # List of allowed prefixes
        if not any(value.startswith(prefix) for prefix in allowed_prefixes):
            raise ValueError(
                f"Phone number must start with one of the following prefixes: {', '.join(allowed_prefixes)}")
        return value

    @field_validator("email")
    def validate_email(cls, value):
        if value is None:
            return value  # Allow `None` if the field is optional

        # Ensure the email contains "@" and "."
        if "@" not in value or "." not in value:
            raise ValueError("Email must contain both '@' and '.' symbols.")
        # Ensure the email contains only valid characters
        allowed_characters_regex = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        if not re.match(allowed_characters_regex, value):
            raise ValueError(
                "Email contains invalid characters. Only letters, numbers, '@', '.', '_', '+', and '-' are allowed.")

        return value

    model_config = {
        "from_attributes": True,  # Enables working with ORM objects
        "populate_by_name": True,  # Enables alias support
        "json_schema_extra": {  # Adds extra metadata for JSON Schema
            "title": "User Schema",
            "description": "Schema representing a user in the system.",
            "examples": [
                {
                    "username": "Garaad",
                    "password": "Abc@1234567890",
                    "phone": "+1234567890",
                    "email": "no_reply@example.com",
                    "scm_request": False
                }
            ]
        }
    }


class UserModel(BaseModel):
    id:int
    active: bool = Field(default=True, alias='is_active')
    username: Optional[str] = None
    phone: Optional[str] = None
    is_verified: bool = False
    email: Optional[str] = None
    password: Optional[str] = None
    sign_in_count: int = 0
    current_sign_in_on: Optional[datetime] = None
    current_sign_in_ip: Optional[str] = None
    last_sign_in_on: Optional[datetime] = None
    last_sign_in_ip: Optional[str] = None
    session_token: Optional[str] = None
    user_id: Optional[str] = None
    employee_id: Optional[int] = None
    branch_id: Optional[int] = None
    dept_approve_role_id: Optional[int] = None
    division_approve_role_id: Optional[int] = None
    scm_request: bool = False
    roles: List[RoleModel] = []  # Nested roles with permissions

    model_config = ConfigDict(from_attributes=True)


class UserBooksModel(UserModel):
    pass
    # books: list[BookResponseModel]
    # reviews: list[ReviewModel]


class UserLoginModel(BaseModel):
    phone: str = Field(max_length=15)
    password: str = Field(min_length=6)


class UserTotpModel(BaseModel):
    phone: str = Field(max_length=15)
    totp_code: str = Field(min_length=6, max_length=6)


class EmailModel(BaseModel):
    addresses: list[str]


class PasswordResetRequestModel(BaseModel):
    email: str


class PasswordResetConfirmModel(BaseModel):
    new_password: str
    confirm_new_password: str




class RoleIdNameModel(BaseModel):
    id: int
    name: str

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "name": "Admin"
            }
        }
    )




class AssignRolesResponseModel(BaseModel):
    message: str
    new_roles: List[str] = []  # Default to an empty list
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "message": "Roles assigned successfully.",
                "new_roles": ["Admin", "Editor"],
                "existing_roles": ["Viewer"]
            }
        })


class RolesDifferenceResponseModel(BaseModel):
    existing_roles: List[RoleIdNameModel]
    not_assigned_roles: List[RoleIdNameModel]



    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "not_assigned_roles": ["Admin", "Editor"],
                "existing_roles": ["Viewer"]
            }
        })








class PaginatedUsersResponse(BaseModel):
    users: List[UserModel]
    total: int
    limit: int
    offset: int
    query: Optional[str] = None

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "users": [
                    {"id": 1, "email": "john@example.com", "phone": "1234567890", "roles": ["Admin"]},
                    {"id": 2, "email": "jane@example.com", "phone": "0987654321", "roles": ["Editor"]},
                ],
                "total": 50,
                "limit": 10,
                "offset": 0,
                "query": "john",
            }
        }
    )