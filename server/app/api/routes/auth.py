from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from typing import Annotated

from app.api.dependencies.auth import require_roles
from app.core.tokens import IssuedTokenPair
from app.db.session import get_db
from app.schemas.auth import (
    ChangePasswordRequest,
    RefreshTokenRequest,
    TokenPairResponse,
    UserLoginRequest,
    UserRead,
)
from app.services.auth import (
    AdministratorRequiredError,
    AuthService,
    InactiveUserError,
    InvalidCredentialsError,
    InvalidRefreshTokenError,
    PasswordChangeConflictError,
)
from app.models.user import User, UserRole

router = APIRouter()
Administrator = Annotated[User, Depends(require_roles(UserRole.ADMIN))]


def token_response(token_pair: IssuedTokenPair) -> TokenPairResponse:
    return TokenPairResponse.model_validate(token_pair)


def unauthorized(detail: str) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
        headers={"WWW-Authenticate": "Bearer"},
    )


@router.post(
    "/login",
    response_model=TokenPairResponse,
    summary="Log in to the administrator CMS",
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "description": "Invalid email or password",
        },
        status.HTTP_403_FORBIDDEN: {
            "description": "User account is inactive",
        },
    },
)
def login(
    data: UserLoginRequest,
    session: Session = Depends(get_db),
) -> TokenPairResponse:
    try:
        return token_response(AuthService(session).login(data))
    except InvalidCredentialsError:
        raise unauthorized("Invalid email or password") from None
    except InactiveUserError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive",
        ) from None
    except AdministratorRequiredError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator access required",
        ) from None


@router.post(
    "/refresh",
    response_model=TokenPairResponse,
    summary="Refresh an access token",
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "description": "Invalid or expired refresh token",
        }
    },
)
def refresh_tokens(
    data: RefreshTokenRequest,
    session: Session = Depends(get_db),
) -> TokenPairResponse:
    try:
        return token_response(AuthService(session).refresh(data.refresh_token))
    except InvalidRefreshTokenError:
        raise unauthorized("Invalid or expired refresh token") from None


@router.get(
    "/me",
    response_model=UserRead,
    summary="Get the authenticated user",
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "description": "Missing or invalid access token",
        },
        status.HTTP_403_FORBIDDEN: {
            "description": "User account is inactive",
        },
    },
)
def read_current_user(current_user: Administrator) -> UserRead:
    return UserRead.model_validate(current_user)


@router.post("/password", status_code=status.HTTP_204_NO_CONTENT, summary="Change own CMS password")
def change_password(
    data: ChangePasswordRequest, current_user: Administrator, session: Session = Depends(get_db),
) -> None:
    current = data.current_password.get_secret_value()
    new = data.new_password.get_secret_value()
    if new != data.confirm_password.get_secret_value():
        raise HTTPException(422, "הסיסמה החדשה ואישור הסיסמה אינם תואמים.")
    if current == new:
        raise HTTPException(422, "יש לבחור סיסמה חדשה ששונה מהסיסמה הנוכחית.")
    try:
        AuthService(session).change_password(current_user, current, new)
    except InvalidCredentialsError:
        raise HTTPException(400, "הסיסמה הנוכחית שגויה.") from None
    except PasswordChangeConflictError:
        raise HTTPException(409, "הסיסמה כבר השתנתה. יש להתחבר מחדש ולנסות שוב.") from None
