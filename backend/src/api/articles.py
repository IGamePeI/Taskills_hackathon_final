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
from utils.auth import get_current_user, require_permission
from utils.enums import Permission
from utils.metrics import BUSINESS_ACTIONS, CACHE_OPS
from utils.modules.limiter import limiter
from utils.modules.redis import get_redis

router = APIRouter(prefix="/v1/articles", tags=["articles"])


@router.post("/", response_model=article_schema.ArticleResponse, status_code=201)
@limiter.limit("5/second")
async def create_article(
    request: Request,
    article: article_schema.ArticleCreate,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    current_user: Annotated[user_model.User, Depends(get_current_user)],
) -> article_model.Articles:
    new_article: article_model.Articles = await article_crud.create_article(
        session=db, article=article
    )
    BUSINESS_ACTIONS.labels(action="article_created").inc()
    return new_article


@router.get("/", response_model=list[article_schema.ArticleResponse])
@limiter.limit("5/second")
async def list_articles(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    current_user: Annotated[user_model.User, Depends(get_current_user)],
    category: str | None = None,
    search: str | None = None,
) -> Sequence[article_model.Articles]:
    return await article_crud.get_articles(
        session=db, category=category, search=search
    )


@router.get("/{article_id}", response_model=article_schema.ArticleResponse)
@limiter.limit("5/second")
async def read_article(
    request: Request,
    article_id: int,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    redis: Annotated[Redis, Depends(get_redis)],
    current_user: Annotated[user_model.User, Depends(get_current_user)],
) -> Any:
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
    article_data: dict[str, Any] = article_schema.ArticleResponse.model_validate(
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
    current_user: Annotated[user_model.User, Depends(get_current_user)],
) -> Sequence[article_model.ArticleHistory]:
    return await article_crud.get_article_history(
        session=db, article_id=article_id
    )


@router.post(
    "/{article_id}/history/{history_id}/restore",
    response_model=article_schema.ArticleResponse,
)
@limiter.limit("5/second")
async def restore_article(
    request: Request,
    article_id: int,
    history_id: int,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    redis: Annotated[Redis, Depends(get_redis)],
    current_user: Annotated[user_model.User, Depends(require_permission(Permission.ARTICLES_RESTORE))],
) -> article_model.Articles:
    restored = await article_crud.restore_article_version(
        session=db,
        article_id=article_id,
        history_id=history_id,
        editor_id=current_user.id,
    )
    if restored is None:
        raise HTTPException(status_code=404, detail="Article or history record not found")
    await redis.delete(f"article:{article_id}")
    return restored


@router.patch("/{article_id}", response_model=article_schema.ArticleResponse)
@limiter.limit("5/second")
async def update_article(
    request: Request,
    article_id: int,
    article: article_schema.ArticleUpdate,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    redis: Annotated[Redis, Depends(get_redis)],
    current_user: Annotated[user_model.User, Depends(get_current_user)],
) -> article_model.Articles:
    updated_article: article_model.Articles | None = (
        await article_crud.update_article(
            session=db,
            article_id=article_id,
            article=article,
            editor_id=current_user.id,
        )
    )
    if updated_article is None:
        raise HTTPException(status_code=404, detail="article not found")
    await redis.delete(f"article:{article_id}")
    return updated_article


@router.delete("/{article_id}", status_code=204)
@limiter.limit("5/second")
async def delete_article(
    request: Request,
    article_id: int,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    redis: Annotated[Redis, Depends(get_redis)],
    current_user: Annotated[user_model.User, Depends(require_permission(Permission.ARTICLES_DELETE))],
) -> None:
    deleted: bool = await article_crud.delete_article(
        session=db, article_id=article_id
    )
    if deleted:
        await redis.delete(f"article:{article_id}")
        return None
    raise HTTPException(status_code=404, detail="article not found")
