from sqlalchemy import delete, or_, select
from sqlalchemy.engine.result import Result
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql.selectable import Select

from models import document as doc_model
from models import favorite as fav_model
from schemas import document as doc_schema
from utils.enums import FavoriteTargetType


async def get_document(
    session: AsyncSession, doc_id: int
) -> doc_model.Document | None:
    result: Result[tuple[doc_model.Document]] = await session.execute(
        select(doc_model.Document).filter(doc_model.Document.id == doc_id)
    )
    return result.scalar_one_or_none()


async def get_documents(
    session: AsyncSession,
    category: str | None = None,
    search: str | None = None,
) -> list[doc_model.Document]:
    query: Select[tuple[doc_model.Document]] = select(
        doc_model.Document
    ).order_by(doc_model.Document.created_at.desc())
    if category:
        query = query.filter(doc_model.Document.category == category)
    if search:
        pattern: str = f"%{search}%"
        query = query.filter(
            or_(
                doc_model.Document.title.ilike(pattern),
                doc_model.Document.description.ilike(pattern),
            )
        )
    result: Result[tuple[doc_model.Document]] = await session.execute(query)
    return list(result.scalars().all())


async def create_document(
    session: AsyncSession, doc: doc_schema.DocumentCreate
) -> doc_model.Document:
    db_doc = doc_model.Document(**doc.model_dump())
    session.add(db_doc)
    await session.flush()
    await session.refresh(db_doc)
    return db_doc


async def update_document(
    session: AsyncSession, doc_id: int, doc: doc_schema.DocumentUpdate
) -> doc_model.Document | None:
    db_doc: doc_model.Document | None = await get_document(
        session=session, doc_id=doc_id
    )
    if db_doc:
        for key, value in doc.model_dump(exclude_unset=True).items():
            setattr(db_doc, key, value)
        session.add(db_doc)
        await session.flush()
        await session.refresh(db_doc)
        return db_doc
    return None


async def delete_document(
    session: AsyncSession, doc_id: int
) -> doc_model.Document | None:
    db_doc: doc_model.Document | None = await get_document(
        session=session, doc_id=doc_id
    )
    if db_doc:
        await session.execute(
            delete(fav_model.Favorite).where(
                fav_model.Favorite.target_type == FavoriteTargetType.DOCUMENT,
                fav_model.Favorite.target_id == doc_id,
            )
        )
        await session.delete(db_doc)
        await session.flush()
        return db_doc
    return None
