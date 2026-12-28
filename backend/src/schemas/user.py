from datetime import date, datetime

from pydantic import BaseModel, EmailStr

from utils.enums import UserRole


class UserCreate(BaseModel):
    name: str
    last_name: str
    patronymic: str
    email: EmailStr
    phone_number: str
    password: str
    position: str
    role: UserRole
    subdivision: str
    birth_date: date | None = None


class UserUpdate(BaseModel):
    name: str | None = None
    last_name: str | None = None
    patronymic: str | None = None
    email: EmailStr | None = None
    phone_number: str | None = None
    role: UserRole | None = None
    position: str | None = None
    subdivision: str | None = None
    birth_date: date | None = None


class UserLogin(BaseModel):
    phone_number: str
    password: str


class User(BaseModel):
    id: int
    name: str
    last_name: str
    patronymic: str
    email: EmailStr
    phone_number: str
    password: str
    position: str
    role: UserRole
    subdivision: str
    birth_date: date | None = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class UserOut(BaseModel):
    id: int
    name: str
    last_name: str
    patronymic: str
    email: EmailStr
    phone_number: str
    position: str
    role: UserRole
    subdivision: str
    birth_date: date | None = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class UserShort(BaseModel):
    id: int
    name: str
    last_name: str
    patronymic: str
    position: str
    subdivision: str
    birth_date: date | None = None

    class Config:
        from_attributes = True
