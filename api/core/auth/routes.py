from datetime import datetime, timedelta
import logging
from typing import Any, Dict, List

from api.core.roles.schemas import AssignRolesSchema
import pyotp
from fastapi import APIRouter, Depends, status, BackgroundTasks
from fastapi.exceptions import HTTPException
from fastapi.responses import JSONResponse
from sqlmodel.ext.asyncio.session import AsyncSession
from starlette.responses import StreamingResponse

from celery_tasks import send_email
from config import Config
from api.db.main import get_session
from api.db.redis import add_jti_to_blocklist
from api.utility.errors import UserAlreadyExists, UserNotFound, InvalidCredentials, InvalidToken, \
    InvalidTokenCredentials, EmailAlreadyExists, PhoneAlreadyExists
from api.utility.sms import HormuudSMS
from api.utility.dependencies import (
    AccessTokenBearer,
    RefreshTokenBearer,
    RoleChecker,
    get_current_user,
)
from .schemas import (
    AssignRolesResponseModel,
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


@auth_router.post("/send_mail")
async def send_mail(emails: EmailModel, token_details: dict = Depends(AccessTokenBearer())):
    logging.info(token_details)
    emails = emails.addresses

    html = "<h1>Welcome to the app</h1>"
    subject = "Welcome to our app"

    send_email.delay(emails, subject, html)

    return {"message": "Email sent successfully"}


@auth_router.post("/signup", status_code=status.HTTP_201_CREATED)
async def create_user_account(user_data: UserCreateModel, session: AsyncSession = Depends(get_session)):
    """
    Create user account using phone, email and password.
    params: user_data: UserCreateModel
    """
    phone = user_data.phone
    email = user_data.email
    username = user_data.username

    user_exists = await user_service.user_exists(session, username=username)
    phone_exists = await user_service.user_exists(session, phone=phone)
    email_exists = await user_service.user_exists(session, email=email)
    if phone_exists:
        raise PhoneAlreadyExists()
    if email_exists:
        raise EmailAlreadyExists()
    if user_exists:
        raise UserAlreadyExists()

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

    user_email = token_data.get("email")

    if user_email:
        user = await user_service.get_user_by_email(user_email, session)

        if not user:
            raise UserNotFound()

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
    user = await user_service.get_user_by_email(phone, session)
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
    raise InvalidCredentials()


@auth_router.post("/totp")
async def verify_users_otp(login_data: UserTotpModel, session: AsyncSession = Depends(get_session)):
    phone = login_data.phone
    totp = login_data.totp_code

    user = await user_service.get_user_by_email(phone, session)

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

    raise InvalidTokenCredentials()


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
    raise InvalidToken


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
        user = await user_service.get_user_by_email(user_email, session)

        if not user:
            raise UserNotFound()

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


@auth_router.get("/users", response_model=List[UserModel])
async def get_all_users_with_hierarchy(session: AsyncSession = Depends(get_session)):
    """
    Get all users with their roles, permissions, and menus.
    """
    users = await user_service.get_all_users_with_hierarchy(session)
    return users  # Pydantic models automatically handle serialization

@auth_router.get("/users/{user_id}", response_model=UserModel)
async def get_user(user_id: int, session: AsyncSession = Depends(get_session)):
    """
    Retrieve a single user with their roles, permissions, and menus.
    """
    user = await user_service.get_user_with_hierarchy(session, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user







# @auth_router.post(
#     "/assign-roles",
#     response_model=AssignRolesResponseModel,
#     status_code=status.HTTP_200_OK,
# )
# async def assign_roles_to_user(
#     user_id: int,
#     role_ids: List[int],
#     session: AsyncSession = Depends(get_session),
# ):
#     """
#     Assign roles to a user after identifying new and existing roles.

#     Args:
#         user_id (int): ID of the user to assign roles.
#         role_ids (List[int]): List of role IDs to assign.

#     Returns:
#         AssignRolesResponseModel: Details about the newly and previously assigned roles.
#     """
#     logging.info(f"Assigning roles {role_ids} to user {user_id} with lone assignment")

#     # Validate user existence
#     user = await user_service.get_user_by_id(session, user_id)
#     if not user:
#         logging.error(f"User with ID {user_id} not found.")
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

#     # Validate roles existence
#     roles = []
#     for role_id in role_ids:
#         role = await role_service.get_role_by_id(session, role_id)
#         if not role:
#             raise HTTPException(
#                 status_code=status.HTTP_404_NOT_FOUND,
#                 detail=f"Role with ID {role_id} not found",
#             )
#         roles.append(role)

#     # Fetch existing roles
#     existing_role_ids = await user_service.get_existing_user_roles(session, user_id, role_ids)
#     existing_role_names = [
#         role.name for role in roles if role.id in existing_role_ids]

#     # Identify new roles to assign
#     new_roles = [role for role in roles if role.id not in existing_role_ids]
#     new_role_ids = [role.id for role in new_roles]

#     if not new_roles:
#         logging.info(f"No new roles to assign to user {user_id}.")
#         return AssignRolesResponseModel(
#             message="User already has the following roles assigned.",
#             new_roles=[],
#             existing_roles=existing_role_names,
#         )

#     # Remove all existing roles
#     await user_service.delete_user_roles(session, user_id)

#     # Assign new roles
#     await user_service.assign_roles(session, user_id, new_role_ids)

#     logging.info(f"Roles {new_role_ids} successfully assigned to user {user.username}")

#     return AssignRolesResponseModel(
#         message="Roles assigned successfully.",
#         new_roles=[role.name for role in new_roles],
#         existing_roles=existing_role_names,
#     )






@auth_router.post(
    "/assign-roles",
    response_model=AssignRolesResponseModel,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(RoleChecker(
            allowed_roles=["admin"],  # Only admins can assign roles
            allowed_permissions=["assign_roles"]  # Or users with the "assign_roles" permission
        ))
    ],
)
async def assign_roles_to_user(
    user_id: int,
    role_ids: List[int],
    session: AsyncSession = Depends(get_session),
):
    """
    Assign roles to a user after identifying new and existing roles.

    Access Control:
        - Only users with the "admin" role or "assign_roles" permission can access this endpoint.

    Args:
        user_id (int): ID of the user to assign roles.
        role_ids (List[int]): List of role IDs to assign.

    Returns:
        AssignRolesResponseModel: Details about the newly and previously assigned roles.
    """
    logging.info(f"Assigning roles {role_ids} to user {user_id} with lone assignment")

    # Validate user existence
    user = await user_service.get_user_by_id(session, user_id)
    if not user:
        logging.error(f"User with ID {user_id} not found.")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )

    # Validate roles existence
    roles = []
    for role_id in role_ids:
        role = await role_service.get_role_by_id(session, role_id)
        if not role:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Role with ID {role_id} not found",
            )
        roles.append(role)

    # Fetch existing roles
    existing_role_ids = await user_service.get_existing_user_roles(session, user_id, role_ids)
    existing_role_names = [
        role.name for role in roles if role.id in existing_role_ids
    ]

    # Identify new roles to assign
    new_roles = [role for role in roles if role.id not in existing_role_ids]
    new_role_ids = [role.id for role in new_roles]

    if not new_roles:
        logging.info(f"No new roles to assign to user {user_id}.")
        return AssignRolesResponseModel(
            message="User already has the following roles assigned.",
            new_roles=[],
            existing_roles=existing_role_names,
        )

    # Remove all existing roles
    await user_service.delete_user_roles(session, user_id)

    # Assign new roles
    await user_service.assign_roles(session, user_id, new_role_ids)

    logging.info(f"Roles {new_role_ids} successfully assigned to user {user.username}")

    return AssignRolesResponseModel(
        message="Roles assigned successfully.",
        new_roles=[role.name for role in new_roles],
        existing_roles=existing_role_names,
    )
