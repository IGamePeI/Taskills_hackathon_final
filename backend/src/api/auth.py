from datetime import timedelta
from typing import Annotated, Dict

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlalchemy.ext.asyncio import AsyncSession

from crud import user as user_crud
from database.db import get_db_session
from models.user import User
from schemas import user as schema
from utils import auth
from utils.metrics import AUTH_EVENTS
from utils.modules.limiter import limiter
from utils.security import config, security, verify_password

router = APIRouter(prefix="/v1/auth", tags=["Auth"])


@router.post("/login")
@limiter.limit("5/second")
async def login(
    request: Request,
    user: schema.UserLogin,
    response: Response,
    db: Annotated[AsyncSession, Depends(get_db_session)],
) -> Dict[str, str]:
    db_user: User | None = await user_crud.get_user_by_phone_number(
        session=db, phone_number=user.phone_number
    )
    if not db_user:
        AUTH_EVENTS.labels(status="invalid_phone").inc()
        raise HTTPException(status_code=401, detail="Invalid phone number")

    if not verify_password(user.password, db_user.password):
        AUTH_EVENTS.labels(status="invalid_password").inc()
        raise HTTPException(status_code=401, detail="Invalid password")

    access_token: str = security.create_access_token(
        uid=str(db_user.id), expiry=timedelta(minutes=15)
    )
    refresh_token: str = security.create_refresh_token(
        uid=str(db_user.id), expiry=timedelta(days=7)
    )

    response.set_cookie(
        config.JWT_ACCESS_COOKIE_NAME,
        access_token,
        httponly=True,
        samesite="lax",
    )
    response.set_cookie(
        config.JWT_REFRESH_COOKIE_NAME,
        refresh_token,
        httponly=True,
        samesite="lax",
    )
    response.set_cookie("is_login", "True", httponly=False, samesite="lax")
    AUTH_EVENTS.labels(status="success").inc()
    return {"user_access_token": access_token}


@router.post(
    "/refresh", dependencies=[Depends(security.refresh_token_required)]
)
async def refresh_access_token(
    request: Request,
    response: Response,
    user_id: Annotated[str, Depends(auth.get_refresh_token)],
) -> Dict[str, str]:
    new_access_token: str = security.create_access_token(
        uid=user_id, expiry=timedelta(minutes=15)
    )
    response.set_cookie(
        config.JWT_ACCESS_COOKIE_NAME,
        new_access_token,
        httponly=True,
        samesite="lax",
    )
    return {"status": "refreshed"}
