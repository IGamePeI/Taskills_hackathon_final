from contextlib import asynccontextmanager
from typing import AsyncGenerator

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from prometheus_fastapi_instrumentator import Instrumentator
from slowapi.middleware import SlowAPIMiddleware

from api import main_router
from config import settings
from crud import init_db
from utils.modules.limiter import limiter
from utils.modules.rabbitmq import rabbitmq_client
from utils.modules.redis import close_redis, init_redis
from utils.modules.s3 import s3_client


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    await init_db()
    await init_redis()
    await s3_client.ensure_bucket()
    await rabbitmq_client.connect()
    yield
    await rabbitmq_client.close()
    await close_redis()


app: FastAPI = FastAPI(lifespan=lifespan, title="MyAPI")
app.include_router(main_router)
app.state.limiter = limiter
app.add_middleware(SlowAPIMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


instrumentator: Instrumentator = Instrumentator(
    should_group_status_codes=True,
    should_ignore_untemplated=True,
    should_respect_env_var=False,
)
instrumentator.instrument(
    app,
    metric_namespace="fastapi",
    metric_subsystem="",
).expose(app, endpoint="/metrics", tags=["Metrics"])


if __name__ == "__main__":
    uvicorn.run(
        "main:app", reload=False, use_colors=False, host="0.0.0.0", port=8090
    )
