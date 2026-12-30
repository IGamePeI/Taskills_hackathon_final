from typing import Annotated, Dict

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from config import settings
from crud import user as user_crud
from database.db import get_db_session
from models.user import User
from schemas import user as schema
from utils import auth
from utils.metrics import AUTH_EVENTS, BUSINESS_ACTIONS
from utils.modules.limiter import limiter
from utils.security import config, security, verify_password

router = APIRouter(prefix="/v1/auth", tags=["Auth"])


@router.post("/login")
@limiter.limit("5/minute")
async def login(
    request: Request,
    user: schema.UserLogin,
    response: Response,
    db: Annotated[AsyncSession, Depends(get_db_session)],
) -> Dict[str, str]:
    db_user: User | None = await user_crud.get_user_by_phone_number(
        session=db, phone_number=user.phone_number
    )

    if not db_user or not verify_password(user.password, db_user.password):
        status_label = "invalid_phone" if not db_user else "invalid_password"
        AUTH_EVENTS.labels(status=status_label).inc()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid phone number or password",
        )

    if not db_user.is_approved:
        AUTH_EVENTS.labels(status="not_approved").inc()
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Ваша заявка на регистрацию ещё не подтверждена администратором",
        )

    access_token: str = security.create_access_token(
        uid=str(db_user.id), expiry=config.JWT_ACCESS_TOKEN_EXPIRES
    )
    refresh_token: str = security.create_refresh_token(
        uid=str(db_user.id), expiry=config.JWT_REFRESH_TOKEN_EXPIRES
    )

    response.set_cookie(
        config.JWT_ACCESS_COOKIE_NAME,
        access_token,
        httponly=True,
        samesite="lax",
        secure=settings.COOKIE_SECURE,
    )
    response.set_cookie(
        config.JWT_REFRESH_COOKIE_NAME,
        refresh_token,
        httponly=True,
        samesite="lax",
        secure=settings.COOKIE_SECURE,
    )
    response.set_cookie(
        "is_login",
        "True",
        httponly=False,
        samesite="lax",
        secure=settings.COOKIE_SECURE,
    )

    AUTH_EVENTS.labels(status="success").inc()
    BUSINESS_ACTIONS.labels(action="user_login").inc()
    return {"status": "success"}


@router.post(
    "/refresh", dependencies=[Depends(security.refresh_token_required)]
)
@limiter.limit("10/minute")
async def refresh_access_token(
    request: Request,
    response: Response,
    user_id: Annotated[str, Depends(auth.get_refresh_token)],
) -> Dict[str, str]:
    new_access_token: str = security.create_access_token(
        uid=user_id, expiry=config.JWT_ACCESS_TOKEN_EXPIRES
    )
    response.set_cookie(
        config.JWT_ACCESS_COOKIE_NAME,
        new_access_token,
        httponly=True,
        samesite="lax",
        secure=settings.COOKIE_SECURE,
    )
    AUTH_EVENTS.labels(status="refreshed").inc()
    return {"status": "refreshed"}


@router.get("/me", response_model=schema.UserOut)
@limiter.limit("10/second")
async def get_current_user(
    request: Request,
    user_data: Annotated[User, Depends(auth.get_current_user)],
) -> User:
    return user_data


@router.post("/logout")
@limiter.limit("5/second")
async def logout(request: Request, response: Response) -> Dict[str, str]:
    response.delete_cookie("is_login", samesite="lax", secure=settings.COOKIE_SECURE)
    response.delete_cookie(
        config.JWT_ACCESS_COOKIE_NAME, samesite="lax", secure=settings.COOKIE_SECURE
    )
    response.delete_cookie(
        config.JWT_REFRESH_COOKIE_NAME, samesite="lax", secure=settings.COOKIE_SECURE
    )
    AUTH_EVENTS.labels(status="logout").inc()
    return {"status": "success"}
