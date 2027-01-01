from datetime import datetime
import re
from string import punctuation
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, SecretStr, field_validator

from app.models.user import UserRole

PASSWORD_REQUIREMENTS = "הסיסמה החדשה צריכה להכיל 8–128 תווים, כולל אות גדולה ואות קטנה באנגלית, מספר וסימן מיוחד."


class UserLoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class RefreshTokenRequest(BaseModel):
    refresh_token: str = Field(min_length=1)


class ChangePasswordRequest(BaseModel):
    current_password: SecretStr = Field(min_length=1, max_length=128)
    new_password: SecretStr = Field(min_length=8, max_length=128)
    confirm_password: SecretStr = Field(min_length=8, max_length=128)

    @field_validator("new_password")
    @classmethod
    def check_password_composition(cls, value: SecretStr) -> SecretStr:
        password = value.get_secret_value()
        if not (
            all(re.search(pattern, password) for pattern in (r"[A-Z]", r"[a-z]", r"[0-9]"))
            and any(char in punctuation for char in password)
        ):
            raise ValueError(PASSWORD_REQUIREMENTS)
        return value


class TokenPairResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: Literal["bearer"] = "bearer"
    access_token_expires_in: int
    refresh_token_expires_in: int

    model_config = ConfigDict(from_attributes=True)


class UserRead(BaseModel):
    id: int
    first_name: str
    last_name: str
    email: EmailStr
    phone: str
    role: UserRole
    active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
