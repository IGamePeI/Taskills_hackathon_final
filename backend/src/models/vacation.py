from datetime import date, datetime

from sqlalchemy import Date, Enum, ForeignKey, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.db import Base
from models.user import User
from utils.enums import VacationStatus


class Vacation(Base):
    __tablename__ = "vacations"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    deputy_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[VacationStatus] = mapped_column(
        Enum(VacationStatus), default=VacationStatus.PLANNED, nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        server_default=text("TIMEZONE('utc', now())")
    )
    updated_at: Mapped[datetime] = mapped_column(
        server_default=text("TIMEZONE('utc', now())"),
        onupdate=text("TIMEZONE('utc', now())"),
    )

    user: Mapped["User"] = relationship(foreign_keys=[user_id], lazy="selectin")
    deputy: Mapped["User | None"] = relationship(foreign_keys=[deputy_user_id], lazy="selectin")
