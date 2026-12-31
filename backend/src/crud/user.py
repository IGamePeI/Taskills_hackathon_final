from datetime import date, timedelta
from typing import Any, Sequence

from sqlalchemy import extract, or_, select
from sqlalchemy.engine.result import Result
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql.selectable import Select

from models import user as user_model
from schemas import user as user_schema
from utils.enums import ALL_PERMISSIONS, DEFAULT_WORKER_PERMISSIONS, UserRole
from utils.security import get_password_hash


async def get_user(
    session: AsyncSession, user_id: int
) -> user_model.User | None:
    result: Result[tuple[user_model.User]] = await session.execute(
        select(user_model.User).filter(user_model.User.id == user_id)
    )
    return result.scalar_one_or_none()


async def get_user_by_phone_number(
    session: AsyncSession, phone_number: str
) -> user_model.User | None:
    result: Result[tuple[user_model.User]] = await session.execute(
        select(user_model.User).filter(
            user_model.User.phone_number == phone_number
        )
    )
    return result.scalar_one_or_none()


async def get_user_by_email(
    session: AsyncSession, email: str
) -> user_model.User | None:
    result: Result[tuple[user_model.User]] = await session.execute(
        select(user_model.User).filter(user_model.User.email == email)
    )
    return result.scalar_one_or_none()


async def get_users(
    session: AsyncSession,
    name: str | None = None,
    last_name: str | None = None,
    subdivision: str | None = None,
    phone_number: str | None = None,
    search: str | None = None,
) -> list[user_model.User]:
    query: Select[tuple[user_model.User]] = (
        select(user_model.User)
        .filter(user_model.User.is_approved.is_(True))
        .order_by(user_model.User.last_name.asc())
    )

    if subdivision:
        query = query.filter(user_model.User.subdivision == subdivision)
    if name:
        query = query.filter(user_model.User.name.ilike(f"%{name}%"))
    if last_name:
        query = query.filter(user_model.User.last_name.ilike(f"%{last_name}%"))
    if phone_number:
        query = query.filter(user_model.User.phone_number == phone_number)
    if search:
        pattern: str = f"%{search}%"
        query = query.filter(
            or_(
                user_model.User.name.ilike(pattern),
                user_model.User.last_name.ilike(pattern),
                user_model.User.patronymic.ilike(pattern),
                user_model.User.position.ilike(pattern),
                user_model.User.subdivision.ilike(pattern),
            )
        )

    result: Result[tuple[user_model.User]] = await session.execute(query)
    return list(result.scalars().unique().all())


async def get_pending_users(
    session: AsyncSession,
) -> list[user_model.User]:
    result: Result[tuple[user_model.User]] = await session.execute(
        select(user_model.User)
        .filter(user_model.User.is_approved.is_(False))
        .order_by(user_model.User.created_at.asc())
    )
    return list(result.scalars().all())


async def approve_user(
    session: AsyncSession, user_id: int
) -> user_model.User | None:
    db_user: user_model.User | None = await get_user(
        session=session, user_id=user_id
    )
    if db_user:
        db_user.is_approved = True
        session.add(db_user)
        await session.flush()
        await session.refresh(db_user)
        return db_user
    return None


async def get_upcoming_birthdays(
    session: AsyncSession, days: int = 14
) -> list[user_model.User]:
    today: date = date.today()
    end_date: date = today + timedelta(days=days)
    months: set[int] = {today.month, end_date.month}

    result: Result[tuple[user_model.User]] = await session.execute(
        select(user_model.User).filter(
            user_model.User.is_approved.is_(True),
            user_model.User.birth_date.is_not(None),
            extract("month", user_model.User.birth_date).in_(months),
        )
    )
    users: Sequence[user_model.User] = result.scalars().all()

    upcoming: list[tuple[int, user_model.User]] = []

    for u in users:
        if not u.birth_date:
            continue
        try:
            next_bday: date = u.birth_date.replace(year=today.year)
        except ValueError:
            next_bday = u.birth_date.replace(year=today.year, day=28)

        if next_bday < today:
            try:
                next_bday = u.birth_date.replace(year=today.year + 1)
            except ValueError:
                next_bday = u.birth_date.replace(year=today.year + 1, day=28)

        delta = (next_bday - today).days
        if 0 <= delta <= days:
            upcoming.append((delta, u))

    upcoming.sort(key=lambda item: item[0])
    return [item[1] for item in upcoming]


async def create_user(
    session: AsyncSession,
    user: user_schema.UserCreate,
    is_approved: bool = False,
) -> user_model.User:
    hashed_password: str = get_password_hash(user.password)

    if user.role == UserRole.ADMIN:
        perms = list(ALL_PERMISSIONS)
    elif user.permissions is not None:
        perms = [p.value for p in user.permissions]
    else:
        perms = list(DEFAULT_WORKER_PERMISSIONS)

    db_user = user_model.User(
        name=user.name,
        last_name=user.last_name,
        patronymic=user.patronymic,
        phone_number=user.phone_number,
        email=user.email,
        password=hashed_password,
        position=user.position,
        role=user.role,
        permissions=perms,
        subdivision=user.subdivision,
        birth_date=user.birth_date,
        is_approved=is_approved,
    )
    session.add(db_user)
    await session.flush()
    await session.refresh(db_user)
    return db_user


async def update_user(
    session: AsyncSession, user_id: int, user: user_schema.UserUpdate
) -> user_model.User | None:
    db_user: user_model.User | None = await get_user(
        session=session, user_id=user_id
    )
    if db_user:
        update_data: dict[str, Any] = user.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            if key == "password":
                if value:
                    db_user.password = get_password_hash(value)
            elif key == "permissions":
                if value is not None:
                    db_user.permissions = [
                        p.value if hasattr(p, "value") else p for p in value
                    ]
            else:
                setattr(db_user, key, value)

        if update_data.get("role") == UserRole.ADMIN and "permissions" not in update_data:
            db_user.permissions = list(ALL_PERMISSIONS)

        session.add(db_user)
        await session.flush()
        await session.refresh(db_user)
        return db_user
    return None


async def delete_user(session: AsyncSession, user_id: int) -> bool:
    db_user: user_model.User | None = await get_user(
        session=session, user_id=user_id
    )
    if db_user:
        await session.delete(db_user)
        await session.flush()
        return True
    return False
