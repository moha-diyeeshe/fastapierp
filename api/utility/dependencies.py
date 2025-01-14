from typing import Any, List
import logging
from fastapi import Depends, Request, status
from fastapi.exceptions import HTTPException
from fastapi.security import HTTPBearer
from fastapi.security.http import HTTPAuthorizationCredentials
from sqlmodel.ext.asyncio.session import AsyncSession

from api.db.main import get_session
from api.core.auth.models import User as Users
from api.db.redis import token_in_blocklist

from api.core.auth.service import UserService
from .utils import decode_token
from api.utility.errors import (
    InvalidToken,
    RefreshTokenRequired,
    AccessTokenRequired,
    InsufficientPermission,
    AccountNotVerified,
)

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
            raise InvalidToken()

        if await token_in_blocklist(token_data["jti"]):
            raise InvalidToken()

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
            raise AccessTokenRequired()


class RefreshTokenBearer(TokenBearer):
    def verify_token_data(self, token_data: dict) -> None:
        if token_data and not token_data["refresh"]:
            raise RefreshTokenRequired()


async def get_current_user(
        token_details: dict = Depends(AccessTokenBearer()),
        session: AsyncSession = Depends(get_session),
):
    user_phone = token_details["user"]["phone"]

    user = await user_service.get_user_by_email(user_phone, session)

    return user


# class RoleChecker:
#     def __init__(self, allowed_roles: List[str]) -> None:
#         self.allowed_roles = allowed_roles

#     def __call__(self, current_user: Users = Depends(get_current_user)) -> Any:
#         if not current_user.is_verified:
#             raise AccountNotVerified()
#         if current_user.role in self.allowed_roles:
#             return True

#         raise InsufficientPermission()






from typing import List, Optional
from fastapi import Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

class RoleChecker:
    def __init__(self, allowed_roles: Optional[List[str]] = None, allowed_permissions: Optional[List[str]] = None):
        self.allowed_roles = allowed_roles or []
        self.allowed_permissions = allowed_permissions or []

    async def __call__(self, current_user: Users = Depends(get_current_user), session: AsyncSession = Depends(get_session)):
        # Check if the user is verified
        if not current_user.is_verified:
            raise AccountNotVerified()

        # Fetch the user's roles and permissions with hierarchy
        user_with_hierarchy = await UserService.get_user_with_hierarchy(session, current_user.id)
        user_roles = [role.name for role in user_with_hierarchy.roles]
        user_permissions = [perm.name for perm in user_with_hierarchy.permissions]

        # Tier 1: Role-based check
        if any(role in self.allowed_roles for role in user_roles):
            return True  # Role is allowed, grant access directly

        # Tier 2: Permission-based check
        if self.allowed_permissions and any(perm in self.allowed_permissions for perm in user_permissions):
            return True  # Permissions match, grant access

        # If neither roles nor permissions allow access, deny
        logging.error(f"you have not insuficient ------{InsufficientPermission()}")
        raise InsufficientPermission()

