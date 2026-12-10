from datetime import date, datetime

from pydantic import BaseModel, model_validator

from schemas.user import UserShort
from utils.enums import VacationStatus


class VacationCreate(BaseModel):
    user_id: int
    start_date: date
    end_date: date
    status: VacationStatus = VacationStatus.APPROVED

    @model_validator(mode="after")
    # pyrefly: ignore[unannotated-return]
    def check_dates(self):
        if self.end_date < self.start_date:
            raise ValueError(
                "Дата окончания отпуска не может быть раньше даты начала"
            )
        return self


class VacationUpdate(BaseModel):
    start_date: date | None = None
    end_date: date | None = None
    status: VacationStatus | None = None


class VacationResponse(BaseModel):
    id: int
    user_id: int
    start_date: date
    end_date: date
    status: VacationStatus
    user: UserShort
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
