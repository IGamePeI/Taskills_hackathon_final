from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models import article as article_model
from models import document as doc_model
from models import favorite as fav_model
from schemas import favorite as fav_schema
from utils.enums import FavoriteTargetType


async def toggle_favorite(
    session: AsyncSession, user_id: int, data: fav_schema.FavoriteToggle
) -> bool:
    result = await session.execute(
        select(fav_model.Favorite).filter(
            fav_model.Favorite.user_id == user_id,
            fav_model.Favorite.target_type == data.target_type,
            fav_model.Favorite.target_id == data.target_id,
        )
    )
    existing = result.scalar_one_or_none()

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
    result = await session.execute(
        select(fav_model.Favorite)
        .filter(fav_model.Favorite.user_id == user_id)
        .order_by(fav_model.Favorite.created_at.desc())
    )
    favorites = result.scalars().all()

    items: list[fav_schema.FavoriteItemResponse] = []
    for fav in favorites:
        if fav.target_type == FavoriteTargetType.ARTICLE:
            art_res = await session.execute(
                select(article_model.Articles).filter(
                    article_model.Articles.id == fav.target_id
                )
            )
            art = art_res.scalar_one_or_none()
            if art:
                items.append(
                    fav_schema.FavoriteItemResponse(
                        id=fav.id,
                        target_type=fav.target_type,
                        target_id=fav.target_id,
                        title=art.title,
                        category=art.category,
                        created_at=fav.created_at,
                    )
                )
        elif fav.target_type == FavoriteTargetType.DOCUMENT:
            doc_res = await session.execute(
                select(doc_model.Document).filter(
                    doc_model.Document.id == fav.target_id
                )
            )
            doc = doc_res.scalar_one_or_none()
            if doc:
                items.append(
                    fav_schema.FavoriteItemResponse(
                        id=fav.id,
                        target_type=fav.target_type,
                        target_id=fav.target_id,
                        title=doc.title,
                        category=doc.category,
                        created_at=fav.created_at,
                    )
                )

    return items
