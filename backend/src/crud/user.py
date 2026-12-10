from sqlalchemy import select
from sqlalchemy.engine.result import Result
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql.selectable import Select

from models import user as user_model
from schemas import user as user_schema
from utils.security import get_password_hash


async def get_user(
    session: AsyncSession, user_id: int
) -> user_model.User | None:
    result: Result[tuple[user_model.User]] = await session.execute(
        select(user_model.User).filter(user_model.User.id == user_id)
    )
    user: user_model.User | None = result.scalar_one_or_none()
    return user


async def get_user_by_phone_number(
    session: AsyncSession, phone_number: str
) -> user_model.User | None:
    result: Result[tuple[user_model.User]] = await session.execute(
        select(user_model.User).filter(
            user_model.User.phone_number == phone_number
        )
    )
    user: user_model.User | None = result.scalar_one_or_none()
    return user


async def get_users(
    session: AsyncSession,
    name: str | None = None,
    last_name: str | None = None,
    subdivision: int | None = None,
    phone_number: str | None = None,
) -> list[user_model.User]:
    query: Select[tuple[user_model.User]] = select(user_model.User)

    if subdivision:
        query = query.filter(user_model.User.subdivision == subdivision)
    if name:
        query = query.filter(user_model.User.name == name)
    if last_name:
        query = query.filter(user_model.User.last_name == last_name)
    if phone_number:
        query = query.filter(user_model.User.phone_number == phone_number)

    result = await session.execute(query)
    return list(result.scalars().unique().all())


async def create_user(
    session: AsyncSession, user: user_schema.UserCreate
) -> user_model.User:
    hashed_password: str = get_password_hash(user.password)
    db_user = user_model.User(
        name=user.name,
        last_name=user.last_name,
        patronymic=user.patronymic,
        phone_number=user.phone_number,
        email=user.email,
        password=hashed_password,
        position=user.position,
        role=user.role,
        subdivision=user.subdivision,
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
        for key, value in user.model_dump(exclude_unset=True).items():
            if key != "password":
                setattr(db_user, key, value)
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
