import enum


class UserRole(enum.Enum):
    WORKER = "worker"
    ADMIN = "admin"


class VacationStatus(enum.Enum):
    PLANNED = "planned"
    APPROVED = "approved"
    REJECTED = "rejected"
