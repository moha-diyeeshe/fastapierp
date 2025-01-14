from typing import List, Optional
from datetime import datetime
from api.core.roles.schemas import RoleModel
from pydantic import BaseModel, Field, field_validator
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


# class UserModel(BaseModel):
#     active: bool = Field(default=True, alias='is_active')
#     username: Optional[str] = Field(default=None, max_length=24)
#     phone: Optional[str] = Field(default=None, max_length=15)
#     is_verified: bool = Field(default=False)
#     email: Optional[str] = Field(default=None, max_length=255)
#     password: str = Field(default='', max_length=255)
#     sign_in_count: int = Field(default=0)
#     current_sign_in_on: Optional[datetime] = Field(default=None)
#     current_sign_in_ip: Optional[str] = Field(default=None, max_length=45)
#     last_sign_in_on: Optional[datetime] = Field(default=None)
#     last_sign_in_ip: Optional[str] = Field(default=None, max_length=45)
#     session_token: Optional[str] = Field(default=None, max_length=100)
#     user_id: Optional[str] = Field(default=None, max_length=4)
#     employee_id: Optional[int] = Field(default=None)
#     branch_id: Optional[int] = Field(default=None)
#     dept_approve_role_id: Optional[int] = Field(default=None)
#     division_approve_role_id: Optional[int] = Field(default=None)
#     scm_request: bool = Field(default=False, alias='scm_request')
#     roles: list[RoleModel]=[]

#     model_config = {
#         "from_attributes": True,  # Enables working with ORM objects
#         "populate_by_name": True,  # Enables alias support
#         "json_schema_extra": {  # Adds extra metadata for JSON Schema
#             "title": "User Schema",
#             "description": "Schema representing a user in the system.",
#             "examples": [
#                 {
#                     "active": True,
#                     "username": "john_doe",
#                     "phone": "+1234567890",
#                     "is_verified": True,
#                     "email": "john.doe@example.com",
#                     "password": "hashed_password",
#                     "sign_in_count": 5,
#                     "current_sign_in_on": "2023-10-01T12:00:00",
#                     "current_sign_in_ip": "192.168.1.1",
#                     "last_sign_in_on": "2023-09-30T12:00:00",
#                     "last_sign_in_ip": "192.168.1.2",
#                     "session_token": "abc123xyz",
#                     "user_id": "U123",
#                     "employee_id": 101,
#                     "branch_id": 2,
#                     "dept_approve_role_id": 3,
#                     "division_approve_role_id": 4,
#                     "scm_request": False
#                 }
#             ]
#         }
#     }


class UserModel(BaseModel):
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

    class Config:
        orm_mode = True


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


class AssignRolesResponseModel(BaseModel):
    message: str
    new_roles: List[str] = []  # Default to an empty list

    # existing_roles: List[str] = []  # Default to an empty list

    class Config:
        json_schema_extra = {
            "example": {
                "message": "Roles assigned successfully.",
                "new_roles": ["Admin", "Editor"],
                "existing_roles": ["Viewer"]
            }
        }
