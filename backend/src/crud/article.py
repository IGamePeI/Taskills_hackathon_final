from sqlalchemy import select
from sqlalchemy.engine.result import Result
from sqlalchemy.ext.asyncio import AsyncSession

from models import article as article_model
from schemas import article as article_schema


async def get_article(
    session: AsyncSession, article_id: int
) -> article_model.Articles | None:
    result: Result[tuple[article_model.Articles]] = await session.execute(
        select(article_model.Articles).filter(
            article_model.Articles.id == article_id
        )
    )
    article: article_model.Articles | None = result.scalar_one_or_none()
    return article


async def create_article(
    session: AsyncSession, article: article_schema.articleCreate
) -> article_model.Articles:
    db_article = article_model.Articles(**article.model_dump())
    session.add(db_article)
    await session.flush()
    return db_article


async def update_article(
    session: AsyncSession,
    article_id: int,
    article: article_schema.articleUpdate,
) -> article_model.Articles | None:
    db_article: article_model.Articles | None = await get_article(
        session=session, article_id=article_id
    )
    if db_article:
        for key, value in article.model_dump(exclude_unset=True).items():
            setattr(db_article, key, value)
        session.add(db_article)
        await session.flush()
        await session.refresh(db_article)
        return db_article
    return None


async def delete_article(session: AsyncSession, article_id: int) -> bool:
    db_article: article_model.Articles | None = await get_article(
        session=session, article_id=article_id
    )
    if db_article:
        await session.delete(db_article)
        await session.flush()
        return True
    return False
