from typing import Annotated, Sequence

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession

from crud import notification as notif_crud
from database.db import get_db_session
from models import notification as notif_model
from models import user as user_model
from schemas import notification as notif_schema
from utils.auth import get_current_user
from utils.modules.limiter import limiter

router = APIRouter(prefix="/v1/notifications", tags=["Notifications"])


@router.get("/", response_model=list[notif_schema.NotificationResponse])
@limiter.limit("10/second")
async def list_my_notifications(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    current_user: Annotated[user_model.User, Depends(get_current_user)],
    unread_only: bool = False,
) -> Sequence[notif_model.Notification]:
    return await notif_crud.get_user_notifications(
        session=db, user_id=current_user.id, unread_only=unread_only
    )


@router.patch("/{notification_id}/read")
@limiter.limit("10/second")
async def read_notification(
    request: Request,
    notification_id: int,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    current_user: Annotated[user_model.User, Depends(get_current_user)],
) -> dict[str, str]:
    updated = await notif_crud.mark_as_read(
        session=db, notification_id=notification_id, user_id=current_user.id
    )
    if not updated:
        raise HTTPException(status_code=404, detail="Уведомление не найдено")
    return {"status": "read"}


@router.post("/read-all")
@limiter.limit("5/second")
async def read_all_notifications(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    current_user: Annotated[user_model.User, Depends(get_current_user)],
) -> dict[str, str]:
    await notif_crud.mark_all_as_read(session=db, user_id=current_user.id)
    return {"status": "all read"}
