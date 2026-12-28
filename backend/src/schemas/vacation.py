from datetime import date, datetime
from typing import Self

from pydantic import BaseModel, ConfigDict, model_validator

from schemas.user import UserShort
from utils.enums import VacationStatus


class VacationCreate(BaseModel):
    user_id: int
    start_date: date
    end_date: date
    status: VacationStatus = VacationStatus.PLANNED
    deputy_user_id: int | None = None

    @model_validator(mode="after")
    def check_dates(self) -> Self:
        if self.end_date < self.start_date:
            raise ValueError(
                "Дата окончания отпуска не может быть раньше даты начала"
            )
        return self


class VacationUpdate(BaseModel):
    deputy_user_id: int | None = None
    start_date: date | None = None
    end_date: date | None = None
    status: VacationStatus | None = None


class VacationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    start_date: date
    end_date: date
    status: VacationStatus
    deputy_user_id: int | None = None
    deputy: UserShort | None = None
    user: UserShort
    created_at: datetime
    updated_at: datetime
