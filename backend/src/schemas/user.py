import re
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from utils.enums import Permission, UserRole


def normalize_phone(value: str) -> str:
    digits = re.sub(r"\D", "", value)
    if len(digits) == 11 and digits.startswith("8"):
        digits = "7" + digits[1:]
    if len(digits) < 10 or len(digits) > 15:
        raise ValueError("Некорректный формат номера телефона")
    return digits


class UserCreate(BaseModel):
    name: str
    last_name: str
    patronymic: str
    email: EmailStr
    phone_number: str
    password: str = Field(min_length=8, max_length=128)
    position: str
    role: UserRole = UserRole.WORKER
    permissions: list[Permission] | None = None
    subdivision: str
    birth_date: date | None = None

    @field_validator("phone_number")
    @classmethod
    def validate_phone(cls, v: str) -> str:
        return normalize_phone(v)


class UserUpdate(BaseModel):
    name: str | None = None
    last_name: str | None = None
    patronymic: str | None = None
    email: EmailStr | None = None
    phone_number: str | None = None
    password: str | None = Field(default=None, min_length=8, max_length=128)
    role: UserRole | None = None
    permissions: list[Permission] | None = None
    position: str | None = None
    subdivision: str | None = None
    birth_date: date | None = None
    is_approved: bool | None = None

    @field_validator("phone_number")
    @classmethod
    def validate_phone(cls, v: str | None) -> str | None:
        if v is None:
            return None
        return normalize_phone(v)


class UserLogin(BaseModel):
    phone_number: str
    password: str

    @field_validator("phone_number")
    @classmethod
    def validate_phone(cls, v: str) -> str:
        return normalize_phone(v)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    last_name: str
    patronymic: str
    email: EmailStr
    phone_number: str
    position: str
    role: UserRole
    permissions: list[str]
    subdivision: str
    birth_date: date | None = None
    avatar_key: str | None = None
    is_approved: bool
    created_at: datetime
    updated_at: datetime


class UserShort(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    last_name: str
    patronymic: str
    position: str
    subdivision: str
    birth_date: date | None = None
    avatar_key: str | None = None
