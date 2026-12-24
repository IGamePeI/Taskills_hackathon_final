from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession

from crud import article as article_crud
from crud import document as doc_crud
from crud import user as user_crud
from database.db import get_db_session
from schemas.search import GlobalSearchResponse
from utils.metrics import BUSINESS_ACTIONS
from utils.modules.limiter import limiter

router = APIRouter(prefix="/v1/search", tags=["Search"])


@router.get("/", response_model=GlobalSearchResponse)  # noqa: FAST001
@limiter.limit("10/second")
async def global_search(
    request: Request,
    q: Annotated[str, Query(min_length=2, description="Поисковый запрос")],
    db: Annotated[AsyncSession, Depends(get_db_session)],
) -> GlobalSearchResponse:
    BUSINESS_ACTIONS.labels(action="search").inc()
    users = await user_crud.get_users(session=db, search=q)
    articles = await article_crud.get_articles(session=db, search=q)
    documents = await doc_crud.get_documents(session=db, search=q)

    return GlobalSearchResponse(
        query=q,
        users=users,
        articles=articles,
        documents=documents,
    )
