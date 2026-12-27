from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession

from crud import article as article_crud
from crud import document as doc_crud
from crud import favorite as fav_crud
from database.db import get_db_session
from models import user as user_model
from schemas import favorite as fav_schema
from utils.auth import get_current_user
from utils.enums import FavoriteTargetType
from utils.metrics import BUSINESS_ACTIONS
from utils.modules.limiter import limiter

router = APIRouter(prefix="/v1/favorites", tags=["Favorites"])


@router.post("/toggle")
@limiter.limit("10/second")
async def toggle_favorite(
    request: Request,
    data: fav_schema.FavoriteToggle,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    current_user: Annotated[user_model.User, Depends(get_current_user)],
) -> dict[str, str | bool]:
    if data.target_type == FavoriteTargetType.ARTICLE:
        target = await article_crud.get_article(
            session=db, article_id=data.target_id
        )
    else:
        target = await doc_crud.get_document(session=db, doc_id=data.target_id)

    if not target:
        raise HTTPException(status_code=404, detail="Объект не найден")

    is_favorite: bool = await fav_crud.toggle_favorite(
        session=db, user_id=current_user.id, data=data
    )
    BUSINESS_ACTIONS.labels(action="favorite_toggled").inc()
    return {
        "status": "added" if is_favorite else "removed",
        "is_favorite": is_favorite,
    }


@router.get("/", response_model=list[fav_schema.FavoriteItemResponse])
@limiter.limit("10/second")
async def list_my_favorites(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    current_user: Annotated[user_model.User, Depends(get_current_user)],
) -> list[fav_schema.FavoriteItemResponse]:
    return await fav_crud.get_user_favorites(
        session=db, user_id=current_user.id
    )
