from fastapi import Request
from slowapi import Limiter
from slowapi.util import get_remote_address

from config import settings


def get_real_ip(request: Request) -> str:
    forwarded: str | None = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    real_ip: str | None = request.headers.get("X-Real-IP")
    if real_ip:
        return real_ip.strip()
    return get_remote_address(request)


limiter = Limiter(
    key_func=get_real_ip,
    storage_uri=getattr(settings, "REDIS_URL", "redis://redis:6379/1"),
)
