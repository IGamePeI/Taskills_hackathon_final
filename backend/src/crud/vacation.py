from datetime import date

from sqlalchemy import select
from sqlalchemy.engine.result import Result
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlalchemy.sql.selectable import Select

from models import user as user_model
from models import vacation as vac_model
from schemas import vacation as vac_schema
from utils.enums import VacationStatus


async def get_vacation(
    session: AsyncSession, vacation_id: int
) -> vac_model.Vacation | None:
    result: Result[tuple[vac_model.Vacation]] = await session.execute(
        select(vac_model.Vacation)
        .options(selectinload(vac_model.Vacation.user), selectinload(vac_model.Vacation.deputy))
        .filter(vac_model.Vacation.id == vacation_id)
    )
    return result.scalar_one_or_none()


async def get_vacations(
    session: AsyncSession,
    subdivision: str | None = None,
    user_id: int | None = None,
    status: VacationStatus | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
) -> list[vac_model.Vacation]:
    query: Select[tuple[vac_model.Vacation]] = (
        select(vac_model.Vacation)
        .join(vac_model.Vacation.user)
        .options(selectinload(vac_model.Vacation.user), selectinload(vac_model.Vacation.deputy))
        .order_by(vac_model.Vacation.start_date.asc())
    )

    if subdivision:
        query = query.filter(user_model.User.subdivision == subdivision)
    if user_id:
        query = query.filter(vac_model.Vacation.user_id == user_id)
    if status:
        query = query.filter(vac_model.Vacation.status == status)
    if date_from:
        query = query.filter(vac_model.Vacation.end_date >= date_from)
    if date_to:
        query = query.filter(vac_model.Vacation.start_date <= date_to)

    result: Result[tuple[vac_model.Vacation]] = await session.execute(query)
    return list(result.scalars().unique().all())


async def create_vacation(
    session: AsyncSession, vacation: vac_schema.VacationCreate
) -> vac_model.Vacation:
    db_vac = vac_model.Vacation(**vacation.model_dump())
    session.add(db_vac)
    await session.flush()
    created = await get_vacation(session=session, vacation_id=db_vac.id)
    if created is None:
        raise RuntimeError("Failed to fetch newly created vacation")
    return created


async def update_vacation(
    session: AsyncSession, vacation_id: int, vacation: vac_schema.VacationUpdate
) -> vac_model.Vacation | None:
    db_vac: vac_model.Vacation | None = await get_vacation(
        session=session, vacation_id=vacation_id
    )
    if db_vac:
        for key, value in vacation.model_dump(exclude_unset=True).items():
            setattr(db_vac, key, value)
        session.add(db_vac)
        await session.flush()
        return await get_vacation(session=session, vacation_id=vacation_id)
    return None


async def delete_vacation(session: AsyncSession, vacation_id: int) -> bool:
    db_vac: vac_model.Vacation | None = await get_vacation(
        session=session, vacation_id=vacation_id
    )
    if db_vac:
        await session.delete(db_vac)
        await session.flush()
        return True
    return False
