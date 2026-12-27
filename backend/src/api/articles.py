import json
from typing import Annotated, Any, Sequence

from fastapi import APIRouter, Depends, HTTPException, Request
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from crud import article as article_crud
from database.db import get_db_session
from models import article as article_model
from models import user as user_model
from schemas import article as article_schema
from schemas.notification import NotificationEvent
from utils.auth import get_current_admin
from utils.metrics import BUSINESS_ACTIONS, CACHE_OPS
from utils.modules.limiter import limiter
from utils.modules.rabbitmq import rabbitmq_client
from utils.modules.redis import get_redis

router = APIRouter(prefix="/v1/articles", tags=["articles"])


@router.post("/", response_model=article_schema.article, status_code=201)
@limiter.limit("5/second")
async def create_article(
    request: Request,
    article: article_schema.articleCreate,
    db: Annotated[AsyncSession, Depends(get_db_session)],
) -> Sequence[article_model.Articles] | Any:
    new_article: article_model.Articles = await article_crud.create_article(session=db, article=article)
    BUSINESS_ACTIONS.labels(action="article_created").inc()
    await rabbitmq_client.publish_notification(
        NotificationEvent(
            user_id=None,
            title="Новая статья в Wiki",
            message=f"Опубликована статья '{article.title}' в разделе {article.category}.",
        )
    )
    return new_article


@router.get("/", response_model=list[article_schema.article])
@limiter.limit("5/second")
async def list_articles(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    category: str | None = None,
    search: str | None = None,
) -> Sequence[article_model.Articles]:
    return await article_crud.get_articles(
        session=db, category=category, search=search
    )


@router.get("/{article_id}", response_model=article_schema.article)
@limiter.limit("5/second")
async def read_article(
    request: Request,
    article_id: int,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    redis: Annotated[Redis, Depends(get_redis)],
) -> Sequence[article_model.Articles] | Any:
    cache_key: str = f"article:{article_id}"
    cached_article = await redis.get(cache_key)
    if cached_article:
        CACHE_OPS.labels(entity="article", result="hit").inc()
        return json.loads(cached_article)
    CACHE_OPS.labels(entity="article", result="miss").inc()
    db_article: article_model.Articles | None = await article_crud.get_article(
        session=db, article_id=article_id
    )
    if db_article is None:
        raise HTTPException(status_code=404, detail="article not found")
    article_data: dict[str, Any] = article_schema.article.model_validate(
        db_article
    ).model_dump(mode="json")
    await redis.setex(cache_key, 600, json.dumps(article_data))
    return db_article


@router.get(
    "/{article_id}/history",
    response_model=list[article_schema.ArticleHistoryResponse],
)
@limiter.limit("5/second")
async def read_article_history(
    request: Request,
    article_id: int,
    db: Annotated[AsyncSession, Depends(get_db_session)],
) -> Sequence[article_model.ArticleHistory]:
    return await article_crud.get_article_history(
        session=db, article_id=article_id
    )


@router.patch("/{article_id}", response_model=article_schema.article)
@limiter.limit("5/second")
async def update_article(
    request: Request,
    article_id: int,
    article: article_schema.articleUpdate,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    redis: Annotated[Redis, Depends(get_redis)],
    admin: Annotated[user_model.User, Depends(get_current_admin)],
) -> Sequence[article_model.Articles] | Any:
    updated_article: article_model.Articles | None = (
        await article_crud.update_article(
            session=db,
            article_id=article_id,
            article=article,
            editor_id=admin.id,
        )
    )
    if updated_article is None:
        raise HTTPException(status_code=404, detail="article not found")
    await db.refresh(updated_article)
    await redis.delete(f"article:{article_id}")
    return updated_article


@router.delete("/{article_id}", status_code=204)
@limiter.limit("5/second")
async def delete_article(
    request: Request,
    article_id: int,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    redis: Annotated[Redis, Depends(get_redis)],
) -> None:
    deleted: bool = await article_crud.delete_article(
        session=db, article_id=article_id
    )
    if deleted:
        await redis.delete(f"article:{article_id}")
        return None
    else:
        raise HTTPException(status_code=404, detail="article not found")
