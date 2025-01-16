from datetime import datetime, timedelta
import logging
from typing import Any, Dict, List, Optional

from api.core.roles.schemas import AssignRolesSchema
import pyotp
from fastapi import APIRouter, Depends, Query, status, BackgroundTasks
from fastapi.exceptions import HTTPException
from fastapi.responses import JSONResponse
from sqlmodel.ext.asyncio.session import AsyncSession
from starlette.responses import StreamingResponse

from celery_tasks import send_email
from config import Config
from api.db.main import get_session
from api.db.redis import add_jti_to_blocklist
from api.utility.errors import BecoException
from api.utility.sms import HormuudSMS
from api.utility.dependencies import (
    AccessTokenBearer,
    RefreshTokenBearer,
    RoleChecker,
    get_current_user,
)
from .schemas import (
    AssignRolesResponseModel,
    PaginatedUsersResponse,
    RolesDifferenceResponseModel,
    UserBooksModel,
    UserCreateModel,
    UserLoginModel,
    EmailModel,
    PasswordResetRequestModel,
    PasswordResetConfirmModel, UserTotpModel, UserModel,
)
from .service import UserService
from api.utility.utils import (
    create_access_token,
    verify_password,
    generate_passwd_hash,
    create_url_safe_token,
    decode_url_safe_token, verify_check_password,
)
from ...utility.totp import TOTPService
from api.core.roles.service import RoleService

auth_router = APIRouter()
user_service = UserService()
role_service = RoleService()
role_checker = RoleChecker(["admin", "user"])

REFRESH_TOKEN_EXPIRY = 720
totp_service = TOTPService()
hormuud_sms = HormuudSMS()


# Bearer Token


@auth_router.post("/send_mail",
                    dependencies=[Depends(RoleChecker(allowed_permissions=["send_email"]))],
                  )
async def send_mail(emails: EmailModel, token_details: dict = Depends(AccessTokenBearer())):
    logging.info(token_details)
    emails = emails.addresses

    html = "<h1>Welcome to the app</h1>"
    subject = "Welcome to our app"

    send_email.delay(emails, subject, html)

    return {"message": "Email sent successfully"}


@auth_router.post("/signup", status_code=status.HTTP_201_CREATED,
                      dependencies=[Depends(RoleChecker(allowed_permissions=["add_users"]))],
                  )
async def create_user_account(user_data: UserCreateModel, session: AsyncSession = Depends(get_session)):
    """
    Create user account using phone, email and password.
    params: user_data: UserCreateModel
    """
    phone = user_data.phone
    email = user_data.email
    username = user_data.username

    user_exists = await user_service.user_exists(session=session, username=username)
    phone_exists = await user_service.user_exists(session=session, phone=phone)
    email_exists = await user_service.user_exists(session=session, email=email)
    if phone_exists:
        raise BecoException(
            status_code=status.HTTP_403_FORBIDDEN,
            message="Phone already exists",
            error_code="phone_exists"
        )
    if email_exists:
        raise BecoException(
            status_code=status.HTTP_403_FORBIDDEN,
            message="Email already exists",
            error_code="Email_exists"
        )
    if user_exists:
        raise BecoException(
            status_code=status.HTTP_403_FORBIDDEN,
            message="UserName already exists",
            error_code="user_exists"
        )
    new_user = await user_service.create_user(user_data, session)

    token = create_url_safe_token({"email": email})

    link = f"http://{Config.DOMAIN}/api/v1/auth/verify/{token}"

    html = f"""
    <h1>Verify your Email</h1>
    <p>Please click this <a href="{link}">link</a> to verify your email</p>
    """

    emails = [email]

    subject = "Verify Your email"
    send_email.delay(emails, subject, html)

    return {
        "message": "Account Created! Check email to verify your account",
        "username": new_user.username,
        "phone": new_user.phone,
        "email": user_data.email,
        "scm_request": new_user.scm_request,
    }


@auth_router.get("/verify/{token}")
async def verify_user_account(token: str, session: AsyncSession = Depends(get_session)):
    token_data = decode_url_safe_token(token)

    user_phone = token_data.get("phone")

    if user_phone:
        user = await user_service.get_user_by_phone(phone=user_phone, session=session)

        if not user:
            raise BecoException(
                status_code=status.HTTP_404_NOT_FOUND,
                message="User not found",
                error_code="user_not_found"
            )
        await user_service.update_user(user, {"is_verified": True}, session)

        return JSONResponse(
            content={"message": "Account verified successfully"},
            status_code=status.HTTP_200_OK,
        )

    return JSONResponse(
        content={"message": "Error occured during verification"},
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )


@auth_router.post("/login")
async def login_users(login_data: UserLoginModel, session: AsyncSession = Depends(get_session)):
    phone = login_data.phone
    password = login_data.password
    user = await user_service.get_user_by_phone(phone=phone, session=session)
    if user is not None:
        password_valid = verify_check_password(user.password_hash, password)
        if password_valid:
            # secret = totp_service.generate_user_secret()
            # user = await user_service.update_user_session_token(user.id,secret, session)
            totp = totp_service.generate_otp(user.session_token)
            response = hormuud_sms.send_sms(
                phone_number=user.phone, message="Your OTP is " + str(totp['OTP']))
            if response['ResponseCode'] == '200':
                return JSONResponse(
                    content={
                        "message": "Enter the OTP:",
                        "expire at": totp['expires_at'],
                        "OTP": totp['OTP'],
                        "user": {
                            "email": user.email,
                            "id": str(user.id)
                        },
                    }
                )
            logging.info(response)
    raise BecoException(
        status_code=status.HTTP_400_BAD_REQUEST,
        message="Invalid Email Or Password",
        error_code="invalid_email_or_password",
    )


@auth_router.post("/totp")
async def verify_users_otp(login_data: UserTotpModel, session: AsyncSession = Depends(get_session)):
    phone = login_data.phone
    totp = login_data.totp_code

    user = await user_service.get_user_by_phone(phone=phone, session=session)

    if user is not None:
        # totp_valid = verify_otp(user.session_token,totp)
        totp_valid = totp_service.verify_otp(
            otp=totp, user_secret=user.session_token)
        if totp_valid:
            access_token = create_access_token(
                user_data={
                    "email": user.email,
                    "phone": user.phone,
                    "user_id": str(user.id),
                    "role": user.username,
                }
            )

            refresh_token = create_access_token(
                user_data={
                    "email": user.email,
                    "phone": user.phone,
                    "user_uid": str(user.id)
                },
                refresh=True,
                expiry=timedelta(seconds=REFRESH_TOKEN_EXPIRY),
            )

            return JSONResponse(
                content={
                    "message": "Login successful",
                    "access_token": access_token,
                    "refresh_token": refresh_token,
                    "user": {
                        "phone": user.phone,
                        "email": user.email,
                        "id": str(user.id)
                    },
                }
            )

    raise BecoException(status_code=status.HTTP_400_BAD_REQUEST,
                        message="OTP Verification Or OTP Expiration Failed",
                        error_code="OTP_verification_or_OTP_expiration_failed", )


@auth_router.get("/generate-qr-code/{username}")
async def generate_qr_code(username: str):
    """
    Generate a QR code for the user's TOTP setup.

    Args:
        username (str): The username of the user.

    Returns:
        StreamingResponse: The QR code image as a response.
    """
    try:
        # Generate a unique secret for the user
        user_secret = totp_service.generate_user_secret()

        # Generate the QR code
        qr_code_image = totp_service.generate_qr_code(
            user_secret, username=username)

        # Return the QR code as a streaming response
        return StreamingResponse(qr_code_image, media_type="image/png")

    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error generating QR code: {e}")


@auth_router.get("/refresh_token")
async def get_new_access_token(token_details: dict = Depends(RefreshTokenBearer())):
    expiry_timestamp = token_details["exp"]
    if datetime.fromtimestamp(expiry_timestamp) > datetime.now():
        new_access_token = create_access_token(user_data=token_details["user"])
        return JSONResponse(content={"access_token": new_access_token})
    raise BecoException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        message="Token is invalid Or expired",
        error_code="invalid_token",
    )


# response_model=UserBooksModel
@auth_router.get("/me", response_model=UserModel)
async def get_current_user(user=Depends(get_current_user)):
    # Convert user to UserModel
    # user_model = UserModel(**user.__dict__)
    # user_model = UserModel.model_dump(user)  # Use this if `user` is an ORM object
    # Alternatively, use UserModel(**user.__dict__) for custom objects
    return user


@auth_router.get("/logout")
async def revoke_token(token_details: dict = Depends(AccessTokenBearer())):
    jti = token_details["jti"]

    await add_jti_to_blocklist(jti)

    return JSONResponse(
        content={"message": "Logged Out Successfully"}, status_code=status.HTTP_200_OK
    )


@auth_router.post("/password-reset-request")
async def password_reset_request(email_data: PasswordResetRequestModel):
    email = email_data.email

    token = create_url_safe_token({"email": email})

    link = f"http://{Config.DOMAIN}/api/v1/auth/password-reset-confirm/{token}"

    html_message = f"""
    <h1>Reset Your Password</h1>
    <p>Please click this <a href="{link}">link</a> to Reset Your Password</p>
    """
    subject = "Reset Your Password"

    send_email.delay([email], subject, html_message)
    return JSONResponse(
        content={
            "message": "Please check your email for instructions to reset your password",
        },
        status_code=status.HTTP_200_OK,
    )


@auth_router.post("/password-reset-confirm/{token}")
async def reset_account_password(
        token: str,
        passwords: PasswordResetConfirmModel,
        session: AsyncSession = Depends(get_session),
):
    new_password = passwords.new_password
    confirm_password = passwords.confirm_new_password

    if new_password != confirm_password:
        raise HTTPException(
            detail="Passwords do not match", status_code=status.HTTP_400_BAD_REQUEST
        )

    token_data = decode_url_safe_token(token)

    user_email = token_data.get("email")

    if user_email:
        user = await user_service.get_user_by_phone(user_email=user_email, session=session)

        if not user:
            raise BecoException(
                status_code=status.HTTP_404_NOT_FOUND,
                message="User not found",
                error_code="user_not_found"
            )
        passwd_hash = generate_passwd_hash(new_password)
        await user_service.update_user(user, {"password_hash": passwd_hash}, session)

        return JSONResponse(
            content={"message": "Password reset Successfully"},
            status_code=status.HTTP_200_OK,
        )

    return JSONResponse(
        content={"message": "Error occured during password reset."},
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )


@auth_router.get(
    "/users",
    response_model=PaginatedUsersResponse,
    dependencies=[Depends(RoleChecker(allowed_permissions=["users"]))],
)
async def get_all_users_with_hierarchy(
    session: AsyncSession = Depends(get_session),
    query: Optional[str] = Query(None, description="Search term for email or phone"),
    limit: int = Query(10, description="Number of records to return. Use -1 for all."),
    offset: int = Query(0, description="Number of records to skip"),
):
    """
    Get all users with their roles, permissions, and menus.
    Supports pagination and search by email or phone.
    """
    users, total_count = await user_service.get_all_users_with_hierarchy(
        session=session,
        query=query,
        limit=limit,
        offset=offset,
    )

    return PaginatedUsersResponse(
        users=users,
        total=total_count,
        limit=limit,
        offset=offset,
        query=query,
    )



@auth_router.get("/users/{user_id}", response_model=UserModel, dependencies=[
    Depends(RoleChecker(allowed_permissions=["users"]))])
async def get_user(user_id: int, session: AsyncSession = Depends(get_session)):
    """
    Retrieve a single user with their roles, permissions, and menus.
    """
    user = await user_service.get_user_with_hierarchy(session, user_id)
    if not user:
        raise BecoException(
                status_code=status.HTTP_404_NOT_FOUND,
                message="User not found",
                error_code="user_not_found"
            )
    return user


@auth_router.post(
    "/users/{user_id}/assign-roles",
    response_model=AssignRolesResponseModel,
    dependencies=[Depends(RoleChecker(allowed_permissions=["assign_roles"]))],
)
async def assign_roles_to_user(
    user_id: int,
    assign_data: AssignRolesSchema,  # Define a schema similar to AssignPermissionsSchema
    session: AsyncSession = Depends(get_session),
):
    """
    Assign roles to a user after removing all existing roles.
    Return details about the new and previous roles.
    """
    # Validate user existence
    user = await user_service.get_user_by_id(session, user_id)
    if not user:
         raise BecoException(
                status_code=status.HTTP_404_NOT_FOUND,
                message="User not found",
                error_code="user_not_found"
            )

    # Fetch existing roles using service
    existing_roles = await user_service.get_existing_user_roles(session, user_id)

    # Fetch and validate new roles
    roles = []
    for role_id in assign_data.role_ids:
        role = await role_service.get_role_by_id(session, role_id)
        if not role:
             raise BecoException(
                status_code=status.HTTP_404_NOT_FOUND,
                message="Role not found",
                error_code="Role_not_found"
            )
        roles.append(role)

    # Remove all existing roles for the user
    await user_service.delete_user_roles(session, user_id)

    # Assign new roles to the user
    await user_service.assign_roles(session, user_id, assign_data.role_ids)

    return AssignRolesResponseModel(
        message="Roles assigned successfully.",
        new_roles=[role.name for role in roles],
        existing_roles=[role.name for role in existing_roles],
    )







@auth_router.get(
    "/users/{user_id}/roles-difference",
    response_model=RolesDifferenceResponseModel,
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(RoleChecker(allowed_permissions=["assign_roles"]))],
)
async def get_user_roles_difference(
    user_id: int,
    session: AsyncSession = Depends(get_session),
    user_service: UserService = Depends(),
    role_service: RoleService = Depends(),
):
    """
    Retrieve the roles a user currently has and the roles they do not have.

    Args:
        user_id (int): ID of the user to fetch roles for.

    Returns:
        RolesDifferenceResponseModel: Details of existing and non-assigned roles.
    """
    # Validate user existence
    user = await user_service.get_user_by_id(session, user_id)
    if not user:
         raise BecoException(
                status_code=status.HTTP_404_NOT_FOUND,
                message="User not found",
                error_code="user_not_found"
            )

    # Get all roles
    all_roles = await role_service.get_all_roles(session)

    # Get roles assigned to the user
    existing_roles = await user_service.get_existing_user_roles(session, user_id)

    # Calculate roles the user does not have
    existing_role_ids = {role.id for role in existing_roles}
    not_assigned_roles = [role for role in all_roles if role.id not in existing_role_ids]

    return RolesDifferenceResponseModel(
        existing_roles=[role for role in existing_roles],
        not_assigned_roles=[role for role in not_assigned_roles],
    )
