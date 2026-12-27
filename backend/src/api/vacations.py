from datetime import date
from typing import Annotated, Sequence

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession

from crud import user as user_crud
from crud import vacation as vac_crud
from database.db import get_db_session
from models import user as user_model
from models import vacation as vac_model
from schemas import vacation as vac_schema
from schemas.notification import NotificationEvent
from utils.auth import get_current_user
from utils.enums import VacationStatus
from utils.metrics import BUSINESS_ACTIONS
from utils.modules.limiter import limiter
from utils.modules.rabbitmq import rabbitmq_client

router = APIRouter(prefix="/v1/vacations", tags=["Vacations"])


@router.post("/", response_model=vac_schema.VacationResponse, status_code=201)
@limiter.limit("5/second")
async def create_vacation(
    request: Request,
    vacation: vac_schema.VacationCreate,
    db: Annotated[AsyncSession, Depends(get_db_session)],
) -> vac_model.Vacation:
    target_user: user_model.User | None = await user_crud.get_user(
        session=db, user_id=vacation.user_id
    )
    if not target_user:
        raise HTTPException(status_code=404, detail="Worker not found")

    new_vac: vac_model.Vacation = await vac_crud.create_vacation(session=db, vacation=vacation)
    BUSINESS_ACTIONS.labels(action="vacation_created").inc()
    await rabbitmq_client.publish_notification(
        NotificationEvent(
            user_id=vacation.user_id,
            title="График отпусков",
            message=f"Вам добавлен отпуск с {vacation.start_date} по {vacation.end_date}.",  # noqa: RUF001
        )
    )
    return new_vac


@router.get("/", response_model=list[vac_schema.VacationResponse])
@limiter.limit("5/second")
async def list_vacations(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    subdivision: str | None = None,
    user_id: int | None = None,
    status: VacationStatus | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
) -> Sequence[vac_model.Vacation]:
    return await vac_crud.get_vacations(
        session=db,
        subdivision=subdivision,
        user_id=user_id,
        status=status,
        date_from=date_from,
        date_to=date_to,
    )


@router.get("/my", response_model=list[vac_schema.VacationResponse])
@limiter.limit("5/second")
async def my_vacations(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    current_user: Annotated[user_model.User, Depends(get_current_user)],
) -> Sequence[vac_model.Vacation]:
    return await vac_crud.get_vacations(session=db, user_id=current_user.id)


@router.patch("/{vacation_id}", response_model=vac_schema.VacationResponse)
@limiter.limit("5/second")
async def update_vacation(
    request: Request,
    vacation_id: int,
    vacation: vac_schema.VacationUpdate,
    db: Annotated[AsyncSession, Depends(get_db_session)],
) -> vac_model.Vacation:
    updated_vac: vac_model.Vacation | None = await vac_crud.update_vacation(
        session=db, vacation_id=vacation_id, vacation=vacation
    )
    if updated_vac is None:
        raise HTTPException(status_code=404, detail="Not found")

    await rabbitmq_client.publish_notification(
        NotificationEvent(
            user_id=updated_vac.user_id,
            title="Изменение статуса отпуска",
            message=f"Ваш отпуск ({updated_vac.start_date} - {updated_vac.end_date}) обновлён. Статус: {updated_vac.status.value}.",
        )
    )
    return updated_vac


@router.delete("/{vacation_id}", status_code=204)
@limiter.limit("5/second")
async def delete_vacation(
    request: Request,
    vacation_id: int,
    db: Annotated[AsyncSession, Depends(get_db_session)],
) -> None:
    deleted: bool = await vac_crud.delete_vacation(
        session=db, vacation_id=vacation_id
    )
    if not deleted:
        raise HTTPException(status_code=404, detail="Not found")
    return None
