import logging
from fastapi import Depends, Request
from fastapi.security import HTTPBearer
from sqlmodel.ext.asyncio.session import AsyncSession

from api.core.auth.models import User as Users
from api.core.auth.service import UserService
from api.db.main import get_session
from api.db.redis import token_in_blocklist
from api.utility.errors import BecoException
from .utils import decode_token

user_service = UserService()
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")


class TokenBearer(HTTPBearer):
    def __init__(self, auto_error=True):
        super().__init__(auto_error=auto_error)

    async def __call__(self, request: Request) -> dict:
        creds = await super().__call__(request)
        # logging.info(creds)
        token = creds.credentials

        token_data = decode_token(token)

        if not self.token_valid(token):
            raise BecoException(
                status_code=status.HTTP_400_BAD_REQUEST,
                message="OTP Verification Or OTP Expiration Failed",
                error_code="OTP_verification_or_OTP_expiration_failed"
            )
        if await token_in_blocklist(token_data["jti"]):
            raise BecoException(
                status_code=status.HTTP_400_BAD_REQUEST,
                message="OTP Verification Or OTP Expiration Failed",
                error_code="OTP_verification_or_OTP_expiration_failed"
            )
        self.verify_token_data(token_data)

        return token_data

    def token_valid(self, token: str) -> bool:
        token_data = decode_token(token)

        return token_data is not None

    def verify_token_data(self, token_data):
        raise NotImplementedError("Please Override this method in child classes")


class AccessTokenBearer(TokenBearer):
    def verify_token_data(self, token_data: dict) -> None:
        if token_data and token_data["refresh"]:
            raise BecoException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                message="Please provide a valid access token",
                error_code="Please get an access token",
            )


class RefreshTokenBearer(TokenBearer):
    def verify_token_data(self, token_data: dict) -> None:
        if token_data and not token_data["refresh"]:
            raise BecoException(
                status_code=status.HTTP_403_FORBIDDEN,
                message="Please provide a valid refresh token",
                error_code="refresh_token_required",
            )


async def get_current_user(
        token_details: dict = Depends(AccessTokenBearer()),
        session: AsyncSession = Depends(get_session),
):
    user_phone = token_details["user"]["phone"]

    user = await user_service.get_user_by_phone(phone=user_phone, session=session)

    return user


from typing import List, Optional
from fastapi import Depends, status
from sqlalchemy.ext.asyncio import AsyncSession


class RoleChecker:
    def __init__(self, allowed_permissions: Optional[List[str]] = None):
        self.allowed_permissions = allowed_permissions or []

    async def __call__(self, current_user: Users = Depends(get_current_user),
                       session: AsyncSession = Depends(get_session)):
        # Check if the user is verified
        if not current_user.is_verified:
            raise BecoException(
                status_code=status.HTTP_403_FORBIDDEN,
                message="Account Not verified",
                error_code="account_not_verified"
            )
        # Fetch the user's roles and permissions with hierarchy
        user_with_hierarchy = await user_service.get_user_with_hierarchy(session, current_user.id)
        user_roles = [permission.name for role in user_with_hierarchy.roles for permission in role.permissions]
        # Tier 1: Role-permission-based check
        if any(role in self.allowed_permissions for role in user_roles):
            return True  # Permission is allowed, grant access directly

        # If neither roles nor permissions allow access, deny
        raise BecoException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            message="You do not have enough permissions to perform this action",
            error_code="insufficient_permissions"
        )
