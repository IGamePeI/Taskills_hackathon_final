import asyncio
from typing import Annotated, AsyncGenerator, Sequence

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import StreamingResponse
from redis.asyncio.client import PubSub, Redis
from sqlalchemy.ext.asyncio import AsyncSession

from crud import notification as notif_crud
from database.db import get_db_session
from models import notification as notif_model
from models import user as user_model
from schemas import notification as notif_schema
from utils.auth import get_current_user
from utils.modules.limiter import limiter
from utils.modules.redis import get_redis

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


@router.get("/stream")
async def stream_notifications(
    request: Request,
    current_user: Annotated[user_model.User, Depends(get_current_user)],
) -> StreamingResponse:
    async def event_generator() -> AsyncGenerator[str, None]:
        redis: Redis = await get_redis()
        pubsub: PubSub = redis.pubsub()
        await pubsub.subscribe(
            f"notifications:{current_user.id}", "notifications:broadcast"
        )
        try:
            while True:
                if await request.is_disconnected():
                    break
                msg = await pubsub.get_message(
                    ignore_subscribe_messages=True, timeout=1.0
                )
                if msg and msg["type"] == "message":
                    yield f"data: {msg['data']}\n\n"
                else:
                    yield ": keep-alive\n\n"
                await asyncio.sleep(0.5)
        finally:
            await pubsub.unsubscribe(
                f"notifications:{current_user.id}", "notifications:broadcast"
            )
            await pubsub.aclose()

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@router.patch("/{notification_id}/read")
@limiter.limit("10/second")
async def read_notification(
    request: Request,
    notification_id: int,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    current_user: Annotated[user_model.User, Depends(get_current_user)],
) -> dict[str, str]:
    updated: bool = await notif_crud.mark_as_read(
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
