from datetime import datetime, timedelta, timezone

from sqlalchemy import delete, insert, literal, select, update
from sqlalchemy.engine.result import Result
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql.dml import Insert
from sqlalchemy.sql.selectable import Select

from models import notification as notif_model
from models import user as user_model


async def get_user_notifications(
    session: AsyncSession, user_id: int, unread_only: bool = False
) -> list[notif_model.Notification]:
    query: Select[tuple[notif_model.Notification]] = (
        select(notif_model.Notification)
        .filter(notif_model.Notification.user_id == user_id)
        .order_by(notif_model.Notification.created_at.desc())
    )
    if unread_only:
        query = query.filter(notif_model.Notification.is_read.is_(False))
    result: Result[tuple[notif_model.Notification]] = await session.execute(query)
    return list(result.scalars().all())


async def create_notification(
    session: AsyncSession, user_id: int, title: str, message: str
) -> notif_model.Notification:
    db_notif = notif_model.Notification(
        user_id=user_id, title=title, message=message
    )
    session.add(db_notif)
    await session.flush()
    return db_notif


async def broadcast_notification(
    session: AsyncSession, title: str, message: str
) -> None:
    users_select: Select[tuple[int, str, str]] = select(
        user_model.User.id,
        select(literal(title)).scalar_subquery(),
        select(literal(message)).scalar_subquery(),
    )
    stmt: Insert = insert(notif_model.Notification).from_select(
        ["user_id", "title", "message"], users_select
    )
    await session.execute(stmt)
    await session.flush()


async def mark_as_read(
    session: AsyncSession, notification_id: int, user_id: int
) -> bool:
    result: Result[tuple[int]] = await session.execute(
        update(notif_model.Notification)
        .where(
            notif_model.Notification.id == notification_id,
            notif_model.Notification.user_id == user_id,
        )
        .values(is_read=True)
        .returning(notif_model.Notification.id)
    )
    await session.flush()
    return result.scalar_one_or_none() is not None


async def mark_all_as_read(session: AsyncSession, user_id: int) -> None:
    await session.execute(
        update(notif_model.Notification)
        .where(
            notif_model.Notification.user_id == user_id,
            notif_model.Notification.is_read.is_(False),
        )
        .values(is_read=True)
    )
    await session.flush()


async def cleanup_old_notifications(
    session: AsyncSession, days: int = 30
) -> None:
    cutoff: datetime = datetime.now(timezone.utc) - timedelta(days=days)
    await session.execute(
        delete(notif_model.Notification).where(
            notif_model.Notification.is_read.is_(True),
            notif_model.Notification.created_at < cutoff,
        )
    )
    await session.flush()
