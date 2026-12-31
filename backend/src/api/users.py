import json
import uuid
from typing import Annotated, Any, Sequence

from fastapi import APIRouter, Depends, File, HTTPException, Request, UploadFile
from redis.asyncio import Redis
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from crud import user as user_crud
from database.db import get_db_session
from models import user as user_model
from schemas import user as user_schema
from utils.auth import (
    get_current_admin,
    get_current_user,
    get_optional_current_user,
    require_permission,
)
from utils.enums import (
    ALL_PERMISSIONS,
    DEFAULT_WORKER_PERMISSIONS,
    Permission,
    UserRole,
)
from utils.metrics import CACHE_OPS
from utils.modules.limiter import limiter
from utils.modules.redis import get_redis
from utils.modules.s3 import s3_client

router = APIRouter(prefix="/v1/users", tags=["Users"])


@router.post("/", response_model=user_schema.UserOut, status_code=201)
@limiter.limit("5/second")
async def create_user(
    request: Request,
    user: user_schema.UserCreate,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    current_user: Annotated[user_model.User | None, Depends(get_optional_current_user)],
) -> user_model.User:
    user_count: int | None = await db.scalar(select(func.count()).select_from(user_model.User))

    if not user_count:
        user = user.model_copy(
            update={"role": UserRole.ADMIN, "permissions": list(ALL_PERMISSIONS)}
        )
        is_approved = True
    elif current_user is not None and current_user.role == UserRole.ADMIN:
        is_approved = True
    else:
        user = user.model_copy(
            update={"role": UserRole.WORKER, "permissions": list(DEFAULT_WORKER_PERMISSIONS)}
        )
        is_approved = False

    existing_phone: user_model.User | None = await user_crud.get_user_by_phone_number(
        session=db, phone_number=user.phone_number
    )
    if existing_phone:
        raise HTTPException(
            status_code=400, detail="Phone number already registered"
        )

    existing_email: user_model.User | None = await user_crud.get_user_by_email(
        session=db, email=user.email
    )
    if existing_email:
        raise HTTPException(
            status_code=400, detail="Email already registered"
        )

    return await user_crud.create_user(
        session=db, user=user, is_approved=is_approved
    )


@router.get("/permissions")
@limiter.limit("10/second")
async def get_available_permissions(
    request: Request,
    current_admin: Annotated[user_model.User, Depends(get_current_admin)],
) -> list[str]:
    return list(ALL_PERMISSIONS)


@router.put("/{user_id}/permissions", response_model=user_schema.UserOut)
@limiter.limit("5/second")
async def set_user_permissions(
    request: Request,
    user_id: int,
    permissions: list[Permission],
    db: Annotated[AsyncSession, Depends(get_db_session)],
    redis: Annotated[Redis, Depends(get_redis)],
    current_admin: Annotated[user_model.User, Depends(get_current_admin)],
) -> user_model.User:
    updated_user: user_model.User | None = await user_crud.update_user(
        session=db,
        user_id=user_id,
        user=user_schema.UserUpdate(permissions=permissions),
    )
    if updated_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    await redis.delete(f"user:{user_id}")
    return updated_user


@router.get("/pending", response_model=list[user_schema.UserOut])
@limiter.limit("10/second")
async def list_pending_users(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    current_user: Annotated[user_model.User, Depends(require_permission(Permission.USERS_MANAGE))],
) -> Sequence[user_model.User]:
    return await user_crud.get_pending_users(session=db)


@router.patch("/{user_id}/approve", response_model=user_schema.UserOut)
@limiter.limit("10/second")
async def approve_user(
    request: Request,
    user_id: int,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    redis: Annotated[Redis, Depends(get_redis)],
    current_user: Annotated[user_model.User, Depends(require_permission(Permission.USERS_MANAGE))],
) -> user_model.User:
    approved_user: user_model.User | None = await user_crud.approve_user(session=db, user_id=user_id)
    if approved_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    await redis.delete(f"user:{user_id}")
    return approved_user


@router.post("/me/avatar", response_model=user_schema.UserOut)
@limiter.limit("5/minute")
async def upload_my_avatar(
    request: Request,
    file: Annotated[UploadFile, File(...)],
    db: Annotated[AsyncSession, Depends(get_db_session)],
    redis: Annotated[Redis, Depends(get_redis)],
    current_user: Annotated[user_model.User, Depends(get_current_user)],
) -> user_model.User:
    if file.size is not None and file.size > 5242880:
        raise HTTPException(status_code=413, detail="Размер аватара не должен превышать 5 МБ")
    content_type: str = file.content_type or ""
    if content_type not in {"image/jpeg", "image/png", "image/webp"}:
        raise HTTPException(status_code=415, detail="Разрешены только JPEG, PNG и WebP")

    ext: str = file.filename.split(".")[-1].lower() if file.filename and "." in file.filename else "jpg"
    new_key: str = f"avatars/{current_user.id}_{uuid.uuid4()}.{ext}"
    old_key: str | None = current_user.avatar_key

    await s3_client.upload_file(file.file, new_key, content_type)
    try:
        current_user.avatar_key = new_key
        db.add(current_user)
        await db.flush()
        await db.refresh(current_user)
    except Exception:
        await s3_client.delete_file(new_key)
        raise

    if old_key:
        await s3_client.delete_file(old_key)
    await redis.delete(f"user:{current_user.id}", f"avatar_url:{current_user.id}")
    return current_user


@router.delete("/me/avatar", status_code=204)
@limiter.limit("5/minute")
async def delete_my_avatar(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    redis: Annotated[Redis, Depends(get_redis)],
    current_user: Annotated[user_model.User, Depends(get_current_user)],
) -> None:
    if current_user.avatar_key:
        old_key: str = current_user.avatar_key
        current_user.avatar_key = None
        db.add(current_user)
        await db.flush()
        await s3_client.delete_file(old_key)
        await redis.delete(f"user:{current_user.id}", f"avatar_url:{current_user.id}")


@router.get("/{user_id}/avatar")
@limiter.limit("20/second")
async def get_user_avatar_url(
    request: Request,
    user_id: int,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    redis: Annotated[Redis, Depends(get_redis)],
    current_user: Annotated[user_model.User, Depends(get_current_user)],
) -> dict[str, str | None]:
    cache_key: str = f"avatar_url:{user_id}"
    cached = await redis.get(cache_key)
    if cached is not None:
        return {"avatar_url": cached or None}
    db_user: user_model.User | None = await user_crud.get_user(session=db, user_id=user_id)
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    if not db_user.avatar_key:
        await redis.setex(cache_key, 300, "")
        return {"avatar_url": None}
    url: str = await s3_client.get_presigned_url(db_user.avatar_key, expires_in=3600)
    await redis.setex(cache_key, 3000, url)
    return {"avatar_url": url}


@router.get("/", response_model=list[user_schema.UserShort])
@limiter.limit("5/second")
async def list_users(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    current_user: Annotated[user_model.User, Depends(get_current_user)],
    name: str | None = None,
    last_name: str | None = None,
    subdivision: str | None = None,
    phone_number: str | None = None,
    search: str | None = None,
) -> Sequence[user_model.User]:
    return await user_crud.get_users(
        session=db,
        subdivision=subdivision,
        name=name,
        last_name=last_name,
        phone_number=phone_number,
        search=search,
    )


@router.get("/birthdays", response_model=list[user_schema.UserShort])
@limiter.limit("10/second")
async def upcoming_birthdays(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    current_user: Annotated[user_model.User, Depends(get_current_user)],
    days: int = 14,
) -> Sequence[user_model.User]:
    return await user_crud.get_upcoming_birthdays(session=db, days=days)


@router.get("/{user_id}", response_model=user_schema.UserOut)
@limiter.limit("5/second")
async def read_user(
    request: Request,
    user_id: int,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    redis: Annotated[Redis, Depends(get_redis)],
    current_user: Annotated[user_model.User, Depends(get_current_user)],
) -> Any:
    cache_key: str = f"user:{user_id}"
    cached_user = await redis.get(cache_key)
    if cached_user:
        CACHE_OPS.labels(entity="user", result="hit").inc()
        return json.loads(cached_user)
    CACHE_OPS.labels(entity="user", result="miss").inc()
    db_user: user_model.User | None = await user_crud.get_user(
        session=db, user_id=user_id
    )
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    user_data: dict[str, Any] = user_schema.UserOut.model_validate(
        db_user
    ).model_dump(mode="json")
    await redis.setex(cache_key, 600, json.dumps(user_data))
    return db_user


@router.patch("/{user_id}", response_model=user_schema.UserOut)
@limiter.limit("5/second")
async def update_user(
    request: Request,
    user_id: int,
    user: user_schema.UserUpdate,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    redis: Annotated[Redis, Depends(get_redis)],
    current_user: Annotated[user_model.User, Depends(require_permission(Permission.USERS_MANAGE))],
) -> user_model.User:
    if current_user.role != UserRole.ADMIN:
        update_fields: dict[str, Any] = user.model_dump(exclude_unset=True)
        if "role" in update_fields or "permissions" in update_fields:
            raise HTTPException(
                status_code=403,
                detail="Только администратор может изменять роль и права доступа",
            )
    updated_user: user_model.User | None = await user_crud.update_user(
        session=db, user_id=user_id, user=user
    )
    if updated_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    await redis.delete(f"user:{user_id}")
    return updated_user


@router.delete("/{user_id}", status_code=204)
@limiter.limit("5/second")
async def delete_user(
    request: Request,
    user_id: int,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    redis: Annotated[Redis, Depends(get_redis)],
    current_user: Annotated[user_model.User, Depends(require_permission(Permission.USERS_MANAGE))],
) -> None:
    db_user: user_model.User | None = await user_crud.get_user(session=db, user_id=user_id)
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    avatar_key: str | None = db_user.avatar_key
    await user_crud.delete_user(session=db, user_id=user_id)
    if avatar_key:
        await s3_client.delete_file(avatar_key)
    await redis.delete(f"user:{user_id}", f"avatar_url:{user_id}")
