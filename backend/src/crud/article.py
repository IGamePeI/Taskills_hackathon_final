from sqlalchemy import delete, or_, select
from sqlalchemy.engine.result import Result
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql.selectable import Select

from models import article as article_model
from models import favorite as fav_model
from schemas import article as article_schema
from utils.enums import FavoriteTargetType


async def get_article(
    session: AsyncSession, article_id: int
) -> article_model.Articles | None:
    result: Result[tuple[article_model.Articles]] = await session.execute(
        select(article_model.Articles).filter(
            article_model.Articles.id == article_id
        )
    )
    return result.scalar_one_or_none()

async def get_articles(
    session: AsyncSession,
    category: str | None = None,
    search: str | None = None,
) -> list[article_model.Articles]:
    query: Select[tuple[article_model.Articles]] = select(
        article_model.Articles
    ).order_by(article_model.Articles.created_at.desc())
    if category:
        query = query.filter(article_model.Articles.category == category)
    if search:
        pattern: str = f"%{search}%"
        query = query.filter(
            or_(
                article_model.Articles.title.ilike(pattern),
                article_model.Articles.content.ilike(pattern),
            )
        )
    result: Result[tuple[article_model.Articles]] = await session.execute(query)
    return list(result.scalars().all())

async def create_article(
    session: AsyncSession, article: article_schema.ArticleCreate
) -> article_model.Articles:
    db_article = article_model.Articles(**article.model_dump())
    session.add(db_article)
    await session.flush()
    await session.refresh(db_article)
    return db_article

async def update_article(
    session: AsyncSession,
    article_id: int,
    article: article_schema.ArticleUpdate,
    editor_id: int | None = None,
) -> article_model.Articles | None:
    db_article: article_model.Articles | None = await get_article(
        session=session, article_id=article_id
    )
    if db_article:
        history_entry = article_model.ArticleHistory(
            article_id=db_article.id,
            editor_id=editor_id,
            category=db_article.category,
            title=db_article.title,
            content=db_article.content,
        )
        session.add(history_entry)

        for key, value in article.model_dump(exclude_unset=True).items():
            setattr(db_article, key, value)
        session.add(db_article)
        await session.flush()
        await session.refresh(db_article)
        return db_article
    return None

async def restore_article_version(
    session: AsyncSession,
    article_id: int,
    history_id: int,
    editor_id: int | None = None,
) -> article_model.Articles | None:
    db_article = await get_article(session=session, article_id=article_id)
    if db_article is None:
        return None
    res = await session.execute(
        select(article_model.ArticleHistory).filter(
            article_model.ArticleHistory.id == history_id,
            article_model.ArticleHistory.article_id == article_id,
        )
    )
    history_record = res.scalar_one_or_none()
    if history_record is None:
        return None

    backup_entry = article_model.ArticleHistory(
        article_id=db_article.id,
        editor_id=editor_id,
        category=db_article.category,
        title=db_article.title,
        content=db_article.content,
    )
    session.add(backup_entry)

    db_article.category = history_record.category
    db_article.title = history_record.title
    db_article.content = history_record.content
    session.add(db_article)
    await session.flush()
    await session.refresh(db_article)
    return db_article

async def delete_article(session: AsyncSession, article_id: int) -> bool:
    db_article: article_model.Articles | None = await get_article(
        session=session, article_id=article_id
    )
    if db_article:
        await session.execute(
            delete(fav_model.Favorite).where(
                fav_model.Favorite.target_type == FavoriteTargetType.ARTICLE,
                fav_model.Favorite.target_id == article_id,
            )
        )
        await session.delete(db_article)
        await session.flush()
        return True
    return False

async def get_article_history(
    session: AsyncSession, article_id: int
) -> list[article_model.ArticleHistory]:
    result: Result[tuple[article_model.ArticleHistory]] = await session.execute(
        select(article_model.ArticleHistory)
        .filter(article_model.ArticleHistory.article_id == article_id)
        .order_by(article_model.ArticleHistory.changed_at.desc())
    )
    return list(result.scalars().all())
