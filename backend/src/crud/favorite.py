from typing import Any, Sequence

from sqlalchemy import select
from sqlalchemy.engine.result import Result
from sqlalchemy.ext.asyncio import AsyncSession

from models import article as article_model
from models import document as doc_model
from models import favorite as fav_model
from schemas import favorite as fav_schema
from utils.enums import FavoriteTargetType


async def toggle_favorite(
    session: AsyncSession, user_id: int, data: fav_schema.FavoriteToggle
) -> bool:
    result: Result[tuple[fav_model.Favorite]] = await session.execute(
        select(fav_model.Favorite).filter(
            fav_model.Favorite.user_id == user_id,
            fav_model.Favorite.target_type == data.target_type,
            fav_model.Favorite.target_id == data.target_id,
        )
    )
    existing: fav_model.Favorite | None = result.scalar_one_or_none()

    if existing:
        await session.delete(existing)
        await session.flush()
        return False

    new_fav = fav_model.Favorite(
        user_id=user_id,
        target_type=data.target_type,
        target_id=data.target_id,
    )
    session.add(new_fav)
    await session.flush()
    return True


async def get_user_favorites(
    session: AsyncSession, user_id: int
) -> list[fav_schema.FavoriteItemResponse]:
    result: Result[tuple[fav_model.Favorite]] = await session.execute(
        select(fav_model.Favorite)
        .filter(fav_model.Favorite.user_id == user_id)
        .order_by(fav_model.Favorite.created_at.desc())
    )
    favorites: Sequence[fav_model.Favorite] = result.scalars().all()
    if not favorites:
        return []

    article_ids: list[int] = [
        f.target_id
        for f in favorites
        if f.target_type == FavoriteTargetType.ARTICLE
    ]
    doc_ids: list[int] = [
        f.target_id
        for f in favorites
        if f.target_type == FavoriteTargetType.DOCUMENT
    ]

    # pyrefly: ignore[implicit-any-empty-container]
    articles_map: dict[Any, Any] = {}
    if article_ids:
        art_res: Result[tuple[article_model.Articles]] = await session.execute(
            select(article_model.Articles).filter(
                article_model.Articles.id.in_(article_ids)
            )
        )
        articles_map = {a.id: a for a in art_res.scalars().all()}

    # pyrefly: ignore[implicit-any-empty-container]
    docs_map: dict[Any, Any] = {}
    if doc_ids:
        doc_res: Result[tuple[doc_model.Document]] = await session.execute(
            select(doc_model.Document).filter(
                doc_model.Document.id.in_(doc_ids)
            )
        )
        docs_map = {d.id: d for d in doc_res.scalars().all()}

    items: list[fav_schema.FavoriteItemResponse] = []
    for fav in favorites:
        target: Any | None = (
            articles_map.get(fav.target_id)
            if fav.target_type == FavoriteTargetType.ARTICLE
            else docs_map.get(fav.target_id)
        )
        if target:
            items.append(
                fav_schema.FavoriteItemResponse(
                    id=fav.id,
                    target_type=fav.target_type,
                    target_id=fav.target_id,
                    title=target.title,
                    category=target.category,
                    created_at=fav.created_at,
                )
            )

    return items
