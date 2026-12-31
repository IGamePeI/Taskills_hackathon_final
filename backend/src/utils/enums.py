import enum


class UserRole(enum.Enum):
    WORKER = "worker"
    ADMIN = "admin"


class VacationStatus(enum.Enum):
    PLANNED = "planned"
    APPROVED = "approved"
    REJECTED = "rejected"


class FavoriteTargetType(enum.Enum):
    ARTICLE = "article"
    DOCUMENT = "document"


class Permission(str, enum.Enum):
    DOCS_CREATE = "docs:create"
    DOCS_UPDATE = "docs:update"
    DOCS_DELETE = "docs:delete"
    ARTICLES_DELETE = "articles:delete"
    ARTICLES_RESTORE = "articles:restore"
    VACATIONS_MANAGE = "vacations:manage"
    VACATIONS_EXPORT = "vacations:export"
    USERS_MANAGE = "users:manage"


DEFAULT_WORKER_PERMISSIONS: list[str] = []
ALL_PERMISSIONS: list[str] = [p.value for p in Permission]
