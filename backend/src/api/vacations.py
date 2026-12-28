import csv
import io
from datetime import date
from typing import Annotated, Any, Sequence

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from crud import user as user_crud
from crud import vacation as vac_crud
from database.db import get_db_session
from models import user as user_model
from models import vacation as vac_model
from schemas import vacation as vac_schema
from schemas.notification import NotificationEvent
from utils.auth import get_current_admin, get_current_user
from utils.enums import UserRole, VacationStatus
from utils.metrics import BUSINESS_ACTIONS
from utils.modules.limiter import limiter
from utils.modules.rabbitmq import rabbitmq_client

router = APIRouter(prefix="/v1/vacations", tags=["Vacations"])

async def validate_deputy(
    db: AsyncSession,
    owner: user_model.User,
    deputy_user_id: int | None,
    start_date: date,
    end_date: date,
    exclude_vacation_id: int | None = None,
) -> None:
    if deputy_user_id is None:
        return
    if deputy_user_id == owner.id:
        raise HTTPException(status_code=400, detail="Сотрудник не может замещать сам себя")
    deputy = await user_crud.get_user(session=db, user_id=deputy_user_id)
    if deputy is None:
        raise HTTPException(status_code=404, detail="Замещающий сотрудник не найден")
    if deputy.subdivision != owner.subdivision:
        raise HTTPException(status_code=400, detail="Заместитель должен быть из того же подразделения")

    own_vac_query = select(vac_model.Vacation.id).where(
        vac_model.Vacation.user_id == deputy_user_id,
        vac_model.Vacation.status.in_([VacationStatus.PLANNED, VacationStatus.APPROVED]),
        vac_model.Vacation.start_date <= end_date,
        vac_model.Vacation.end_date >= start_date,
    )
    if exclude_vacation_id is not None:
        own_vac_query = own_vac_query.where(vac_model.Vacation.id != exclude_vacation_id)
    conflict = await db.execute(own_vac_query.limit(1))
    if conflict.scalar_one_or_none() is not None:
        raise HTTPException(
            status_code=409,
            detail="Заместитель недоступен: на выбранный период у него запланирован или утверждён отпуск",
        )

    deputy_query = select(vac_model.Vacation.id).where(
        vac_model.Vacation.deputy_user_id == deputy_user_id,
        vac_model.Vacation.status.in_([VacationStatus.PLANNED, VacationStatus.APPROVED]),
        vac_model.Vacation.start_date <= end_date,
        vac_model.Vacation.end_date >= start_date,
    )
    if exclude_vacation_id is not None:
        deputy_query = deputy_query.where(vac_model.Vacation.id != exclude_vacation_id)
    deputy_conflict = await db.execute(deputy_query.limit(1))
    if deputy_conflict.scalar_one_or_none() is not None:
        raise HTTPException(status_code=409, detail="Заместитель уже назначен на другой отпуск в этот период")

@router.post("/", response_model=vac_schema.VacationResponse, status_code=201)
@limiter.limit("5/second")
async def create_vacation(
    request: Request,
    vacation: vac_schema.VacationCreate,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    current_user: Annotated[user_model.User, Depends(get_current_user)],
) -> vac_model.Vacation:
    is_worker_request = current_user.role != UserRole.ADMIN
    if is_worker_request:
        if vacation.user_id != current_user.id:
            raise HTTPException(status_code=403, detail="Можно создавать отпуск только для себя")
        vacation = vacation.model_copy(update={"status": VacationStatus.PLANNED})

    target_user = await user_crud.get_user(session=db, user_id=vacation.user_id)
    if not target_user:
        raise HTTPException(status_code=404, detail="Worker not found")
    await validate_deputy(db, target_user, vacation.deputy_user_id, vacation.start_date, vacation.end_date)
    new_vac = await vac_crud.create_vacation(session=db, vacation=vacation)
    BUSINESS_ACTIONS.labels(action="vacation_created").inc()

    await rabbitmq_client.publish_notification(NotificationEvent(
        user_id=vacation.user_id,
        title="График отпусков",
        message=f"Вам добавлен отпуск с {vacation.start_date} по {vacation.end_date}.",
    ))
    if vacation.deputy_user_id:
        await rabbitmq_client.publish_notification(NotificationEvent(
            user_id=vacation.deputy_user_id,
            title="Назначено замещение",
            message=f"Вы назначены заместителем на период {vacation.start_date} — {vacation.end_date}.",
        ))
    if is_worker_request:
        admins_res = await db.execute(
            select(user_model.User.id).where(user_model.User.role == UserRole.ADMIN)
        )
        for admin_id in admins_res.scalars().all():
            await rabbitmq_client.publish_notification(NotificationEvent(
                user_id=admin_id,
                title="Новая заявка на отпуск",
                message=(
                    f"{target_user.last_name} {target_user.name} ({target_user.subdivision}) "
                    f"запросил(а) отпуск с {vacation.start_date} по {vacation.end_date}."
                ),
            ))
    return new_vac

@router.get("/", response_model=list[vac_schema.VacationResponse])
@limiter.limit("5/second")
async def list_vacations(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    current_user: Annotated[user_model.User, Depends(get_current_user)],
    subdivision: str | None = None,
    user_id: int | None = None,
    status: VacationStatus | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
) -> Sequence[vac_model.Vacation]:
    if current_user.role != UserRole.ADMIN:
        if user_id is not None and user_id != current_user.id:
            raise HTTPException(status_code=403, detail="Можно просматривать только собственные отпуска")
        user_id = current_user.id
        subdivision = None
    return await vac_crud.get_vacations(
        session=db, subdivision=subdivision, user_id=user_id, status=status,
        date_from=date_from, date_to=date_to,
    )

@router.get("/export")
@limiter.limit("5/minute")
async def export_vacations_csv(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    current_admin: Annotated[user_model.User, Depends(get_current_admin)],
    subdivision: str | None = None,
    status: VacationStatus | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
) -> StreamingResponse:
    vacations = await vac_crud.get_vacations(
        session=db,
        subdivision=subdivision,
        status=status,
        date_from=date_from,
        date_to=date_to,
    )
    output = io.StringIO()
    output.write("\ufeff")
    writer = csv.writer(output, delimiter=";")
    writer.writerow([
        "ID",
        "Сотрудник",
        "Подразделение",
        "Должность",
        "Дата начала",
        "Дата окончания",
        "Статус",
        "Заместитель",
    ])
    for v in vacations:
        emp_name = f"{v.user.last_name} {v.user.name} {v.user.patronymic}".strip()
        dep_name = (
            f"{v.deputy.last_name} {v.deputy.name} {v.deputy.patronymic}".strip()
            if v.deputy
            else ""
        )
        writer.writerow([
            v.id,
            emp_name,
            v.user.subdivision,
            v.user.position,
            v.start_date.isoformat(),
            v.end_date.isoformat(),
            v.status.value,
            dep_name,
        ])
    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=vacations_export.csv"},
    )

@router.get("/my", response_model=list[vac_schema.VacationResponse])
@limiter.limit("5/second")
async def my_vacations(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    current_user: Annotated[user_model.User, Depends(get_current_user)],
) -> Sequence[vac_model.Vacation]:
    return await vac_crud.get_vacations(session=db, user_id=current_user.id)

@router.get("/status/{user_id}")
@limiter.limit("10/second")
async def employee_absence_status(
    request: Request,
    user_id: int,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    current_user: Annotated[user_model.User, Depends(get_current_user)],
) -> dict[str, Any]:
    employee = await user_crud.get_user(session=db, user_id=user_id)
    if employee is None:
        raise HTTPException(status_code=404, detail="Сотрудник не найден")
    today = date.today()
    result = await db.execute(select(vac_model.Vacation).where(
        vac_model.Vacation.user_id == user_id,
        vac_model.Vacation.status == VacationStatus.APPROVED,
        vac_model.Vacation.start_date <= today,
        vac_model.Vacation.end_date >= today,
    ).order_by(vac_model.Vacation.start_date.asc()).limit(1))
    vacation = result.scalar_one_or_none()
    return {
        "user_id": user_id,
        "status": "on_vacation" if vacation else "active",
        "vacation_id": vacation.id if vacation else None,
        "start_date": vacation.start_date if vacation else None,
        "end_date": vacation.end_date if vacation else None,
        "deputy_user_id": vacation.deputy_user_id if vacation else None,
    }

@router.get("/deputy-availability")
@limiter.limit("10/second")
async def deputy_availability(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    current_user: Annotated[user_model.User, Depends(get_current_user)],
    deputy_user_id: int,
    start_date: date,
    end_date: date,
    owner_user_id: int | None = None,
) -> dict[str, Any]:
    if end_date < start_date:
        raise HTTPException(status_code=400, detail="Некорректный период")
    if current_user.role != UserRole.ADMIN:
        owner_user_id = current_user.id
    deputy = await user_crud.get_user(session=db, user_id=deputy_user_id)
    if deputy is None:
        raise HTTPException(status_code=404, detail="Заместитель не найден")
    if owner_user_id is not None:
        owner = await user_crud.get_user(session=db, user_id=owner_user_id)
        if owner is None:
            raise HTTPException(status_code=404, detail="Сотрудник не найден")
        if owner.id == deputy.id or owner.subdivision != deputy.subdivision:
            return {
                "user_id": deputy_user_id,
                "available": False,
                "reason": "Заместитель должен быть другим сотрудником того же подразделения",
            }
    conflict = await db.execute(select(vac_model.Vacation.id).where(
        vac_model.Vacation.user_id == deputy_user_id,
        vac_model.Vacation.status.in_([VacationStatus.PLANNED, VacationStatus.APPROVED]),
        vac_model.Vacation.start_date <= end_date,
        vac_model.Vacation.end_date >= start_date,
    ).limit(1))
    assigned = await db.execute(select(vac_model.Vacation.id).where(
        vac_model.Vacation.deputy_user_id == deputy_user_id,
        vac_model.Vacation.status.in_([VacationStatus.PLANNED, VacationStatus.APPROVED]),
        vac_model.Vacation.start_date <= end_date,
        vac_model.Vacation.end_date >= start_date,
    ).limit(1))
    available = conflict.scalar_one_or_none() is None and assigned.scalar_one_or_none() is None
    return {"user_id": deputy_user_id, "available": available, "period": {"start_date": start_date, "end_date": end_date}}


@router.patch("/{vacation_id}", response_model=vac_schema.VacationResponse)
@limiter.limit("5/second")
async def update_vacation(
    request: Request,
    vacation_id: int,
    vacation: vac_schema.VacationUpdate,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    current_admin: Annotated[user_model.User, Depends(get_current_admin)],
) -> vac_model.Vacation:
    existing = await vac_crud.get_vacation(session=db, vacation_id=vacation_id)
    if existing is None:
        raise HTTPException(status_code=404, detail="Not found")
    previous_deputy_id = existing.deputy_user_id
    changes = vacation.model_dump(exclude_unset=True)
    start_date = changes.get("start_date") or existing.start_date
    end_date = changes.get("end_date") or existing.end_date
    if end_date < start_date:
        raise HTTPException(status_code=400, detail="Дата окончания отпуска не может быть раньше даты начала")
    deputy_id = changes.get("deputy_user_id", existing.deputy_user_id)
    if deputy_id is not None:
        owner = await user_crud.get_user(session=db, user_id=existing.user_id)
        if owner is None:
            raise HTTPException(status_code=404, detail="Сотрудник не найден")
        await validate_deputy(db, owner, deputy_id, start_date, end_date, exclude_vacation_id=vacation_id)
    updated_vac = await vac_crud.update_vacation(session=db, vacation_id=vacation_id, vacation=vacation)
    if updated_vac is None:
        raise HTTPException(status_code=404, detail="Not found")
    await rabbitmq_client.publish_notification(NotificationEvent(
        user_id=updated_vac.user_id,
        title="Изменение статуса отпуска",
        message=f"Ваш отпуск ({updated_vac.start_date} - {updated_vac.end_date}) обновлён. Статус: {updated_vac.status.value}.",
    ))
    if updated_vac.deputy_user_id and updated_vac.deputy_user_id != previous_deputy_id:
        await rabbitmq_client.publish_notification(NotificationEvent(
            user_id=updated_vac.deputy_user_id,
            title="Назначено замещение",
            message=f"Вы назначены заместителем на период {updated_vac.start_date} — {updated_vac.end_date}.",
        ))
    return updated_vac


@router.delete("/{vacation_id}", status_code=204)
@limiter.limit("5/second")
async def delete_vacation(
    request: Request,
    vacation_id: int,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    current_user: Annotated[user_model.User, Depends(get_current_user)],
) -> None:
    existing = await vac_crud.get_vacation(session=db, vacation_id=vacation_id)
    if existing is None:
        raise HTTPException(status_code=404, detail="Not found")
    if current_user.role != UserRole.ADMIN:
        if existing.user_id != current_user.id:
            raise HTTPException(status_code=403, detail="Можно отменять только собственные заявки на отпуск")
        if existing.status != VacationStatus.PLANNED:
            raise HTTPException(status_code=400, detail="Можно отменить только заявку в статусе planned")
    await vac_crud.delete_vacation(session=db, vacation_id=vacation_id)
