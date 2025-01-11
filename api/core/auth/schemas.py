from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field


class UserCreateModel(BaseModel):
    username: Optional[str] = Field(default=None, max_length=24)
    phone: Optional[str] = Field(default=None, max_length=15)
    email: Optional[str] = Field(default=None, max_length=255)
    password: str = Field(default='', max_length=255)
    scm_request: bool = Field(default=False, alias='scm_request')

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
    active: bool = Field(default=True, alias='is_active')
    username: Optional[str] = Field(default=None, max_length=24)
    phone: Optional[str] = Field(default=None, max_length=15)
    is_verified: bool = Field(default=False)
    email: Optional[str] = Field(default=None, max_length=255)
    password: str = Field(default='', max_length=255)
    sign_in_count: int = Field(default=0)
    current_sign_in_on: Optional[datetime] = Field(default=None)
    current_sign_in_ip: Optional[str] = Field(default=None, max_length=45)
    last_sign_in_on: Optional[datetime] = Field(default=None)
    last_sign_in_ip: Optional[str] = Field(default=None, max_length=45)
    session_token: Optional[str] = Field(default=None, max_length=100)
    user_id: Optional[str] = Field(default=None, max_length=4)
    employee_id: Optional[int] = Field(default=None)
    branch_id: Optional[int] = Field(default=None)
    dept_approve_role_id: Optional[int] = Field(default=None)
    division_approve_role_id: Optional[int] = Field(default=None)
    scm_request: bool = Field(default=False, alias='scm_request')

    model_config = {
        "from_attributes": True,  # Enables working with ORM objects
        "populate_by_name": True,  # Enables alias support
        "json_schema_extra": {  # Adds extra metadata for JSON Schema
            "title": "User Schema",
            "description": "Schema representing a user in the system.",
            "examples": [
                {
                    "active": True,
                    "username": "john_doe",
                    "phone": "+1234567890",
                    "is_verified": True,
                    "email": "john.doe@example.com",
                    "password": "hashed_password",
                    "sign_in_count": 5,
                    "current_sign_in_on": "2023-10-01T12:00:00",
                    "current_sign_in_ip": "192.168.1.1",
                    "last_sign_in_on": "2023-09-30T12:00:00",
                    "last_sign_in_ip": "192.168.1.2",
                    "session_token": "abc123xyz",
                    "user_id": "U123",
                    "employee_id": 101,
                    "branch_id": 2,
                    "dept_approve_role_id": 3,
                    "division_approve_role_id": 4,
                    "scm_request": False
                }
            ]
        }
    }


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
