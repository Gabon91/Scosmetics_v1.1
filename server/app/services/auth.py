from uuid import uuid4

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password
from app.core.tokens import (
    IssuedTokenPair,
    TokenType,
    TokenValidationError,
    decode_token,
    issue_token_pair,
)
from app.models.user import User, UserRole
from app.schemas.auth import UserLoginRequest

DUMMY_PASSWORD_HASH = hash_password("not-a-real-user-password")


class InvalidCredentialsError(Exception):
    pass


class InactiveUserError(Exception):
    pass


class InvalidRefreshTokenError(Exception):
    pass


class AdministratorRequiredError(Exception):
    pass


class PasswordChangeConflictError(Exception):
    pass


class AuthService:
    def __init__(self, session: Session):
        self.session = session

    def login(self, data: UserLoginRequest) -> IssuedTokenPair:
        normalized_email = str(data.email).strip().lower()
        user = self.session.scalar(
            select(User).where(User.email == normalized_email)
        )

        if user is None:
            verify_password(data.password, DUMMY_PASSWORD_HASH)
            raise InvalidCredentialsError

        if not verify_password(data.password, user.password_hash):
            raise InvalidCredentialsError

        if not user.active:
            raise InactiveUserError

        if user.role != UserRole.ADMIN:
            raise AdministratorRequiredError

        return issue_token_pair(user.id, user.role, user.session_version)

    def refresh(self, refresh_token: str) -> IssuedTokenPair:
        try:
            claims = decode_token(refresh_token, TokenType.REFRESH)
        except TokenValidationError as error:
            raise InvalidRefreshTokenError from error

        user = self.session.get(User, claims.user_id)
        if (
            user is None or not user.active or user.role != UserRole.ADMIN
            or claims.session_version != user.session_version
        ):
            raise InvalidRefreshTokenError

        return issue_token_pair(user.id, user.role, user.session_version)

    def change_password(self, user: User, current_password: str, new_password: str) -> None:
        previous_hash = user.password_hash
        if not verify_password(current_password, previous_hash):
            raise InvalidCredentialsError
        result = self.session.execute(
            update(User)
            .where(User.id == user.id, User.password_hash == previous_hash)
            .values(password_hash=hash_password(new_password), session_version=uuid4().hex)
            .execution_options(synchronize_session=False)
        )
        if result.rowcount != 1:
            self.session.rollback()
            raise PasswordChangeConflictError
        self.session.commit()
