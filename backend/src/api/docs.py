import json
import uuid
from typing import Annotated, Sequence

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    Request,
    UploadFile,
)
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from config import settings
from crud import document as doc_crud
from database.db import get_db_session
from models import document as doc_model
from models import user as user_model
from schemas import document as doc_schema
from schemas.notification import NotificationEvent
from utils.auth import get_current_user, require_permission
from utils.enums import Permission
from utils.metrics import BUSINESS_ACTIONS, CACHE_OPS, DOC_UPLOAD_SIZE
from utils.modules.limiter import limiter
from utils.modules.rabbitmq import rabbitmq_client
from utils.modules.redis import get_redis
from utils.modules.s3 import s3_client

router = APIRouter(prefix="/v1/docs", tags=["Documents"])

ALLOWED_MIME_TYPES: set[str] = {
    "application/pdf",
    "application/msword",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "application/vnd.ms-excel",
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "application/vnd.ms-powerpoint",
    "application/vnd.openxmlformats-officedocument.presentationml.presentation",
    "text/plain",
    "text/csv",
    "image/jpeg",
    "image/png",
    "image/webp",
    "application/zip",
}


@router.post("/", response_model=doc_schema.DocumentResponse, status_code=201)
@limiter.limit("5/second")
async def upload_document(
    request: Request,
    title: Annotated[str, Form(...)],
    category: Annotated[str, Form(...)],
    file: Annotated[UploadFile, File(...)],
    db: Annotated[AsyncSession, Depends(get_db_session)],
    current_user: Annotated[user_model.User, Depends(require_permission(Permission.DOCS_CREATE))],
    description: Annotated[str | None, Form()] = None,
) -> doc_model.Document:
    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if file.size is not None and file.size > max_bytes:
        raise HTTPException(
            status_code=413,
            detail=f"Размер файла превышает {settings.MAX_UPLOAD_SIZE_MB} МБ",
        )

    raw_content_type: str = file.content_type or "application/octet-stream"
    if raw_content_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(
            status_code=415,
            detail=f"Неподдерживаемый тип файла: {raw_content_type}",
        )

    ext: str = (
        file.filename.split(".")[-1].lower()
        if file.filename and "." in file.filename
        else ""
    )
    s3_key: str = f"{uuid.uuid4()}.{ext}" if ext else str(uuid.uuid4())
    content_type: str = (
        "text/plain; charset=utf-8"
        if raw_content_type == "text/plain"
        else raw_content_type
    )

    await s3_client.upload_file(file.file, s3_key, content_type)
    try:
        DOC_UPLOAD_SIZE.labels(category=category).observe(file.size or 0)
        BUSINESS_ACTIONS.labels(action="document_uploaded").inc()

        doc_in = doc_schema.DocumentCreate(
            title=title,
            category=category,
            description=description,
            s3_key=s3_key,
            file_name=file.filename or s3_key,
            content_type=content_type,
        )
        new_doc: doc_model.Document = await doc_crud.create_document(
            session=db, doc=doc_in
        )
    except Exception:
        await s3_client.delete_file(s3_key)
        raise

    await rabbitmq_client.publish_notification(
        NotificationEvent(
            user_id=None,
            title="Новый документ",
            message=f"Добавлен документ «{title}» в раздел {category}.",
        )
    )
    return new_doc


@router.get("/", response_model=list[doc_schema.DocumentResponse])
@limiter.limit("5/second")
async def list_documents(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    current_user: Annotated[user_model.User, Depends(get_current_user)],
    category: str | None = None,
    search: str | None = None,
) -> Sequence[doc_model.Document]:
    return await doc_crud.get_documents(
        session=db, category=category, search=search
    )


@router.get("/{doc_id}", response_model=doc_schema.DocumentCard)
@limiter.limit("5/second")
async def read_document(
    request: Request,
    doc_id: int,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    redis: Annotated[Redis, Depends(get_redis)],
    current_user: Annotated[user_model.User, Depends(get_current_user)],
) -> doc_schema.DocumentCard:
    cache_key: str = f"doc:{doc_id}"
    cached_doc = await redis.get(cache_key)
    if cached_doc:
        CACHE_OPS.labels(entity="doc", result="hit").inc()
        return doc_schema.DocumentCard(**json.loads(cached_doc))
    CACHE_OPS.labels(entity="doc", result="miss").inc()

    db_doc: doc_model.Document | None = await doc_crud.get_document(
        session=db, doc_id=doc_id
    )
    if db_doc is None:
        raise HTTPException(status_code=404, detail="Document not found")

    file_url: str = await s3_client.get_presigned_url(
        db_doc.s3_key, expires_in=3600, download_filename=db_doc.file_name
    )
    card_data = doc_schema.DocumentCard(
        id=db_doc.id,
        title=db_doc.title,
        category=db_doc.category,
        description=db_doc.description,
        file_name=db_doc.file_name,
        content_type=db_doc.content_type,
        created_at=db_doc.created_at,
        updated_at=db_doc.updated_at,
        file_url=file_url,
    )
    await redis.setex(
        cache_key, 3000, json.dumps(card_data.model_dump(mode="json"))
    )
    return card_data


@router.patch("/{doc_id}", response_model=doc_schema.DocumentResponse)
@limiter.limit("5/second")
async def update_document(
    request: Request,
    doc_id: int,
    doc: doc_schema.DocumentUpdate,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    redis: Annotated[Redis, Depends(get_redis)],
    current_user: Annotated[user_model.User, Depends(require_permission(Permission.DOCS_UPDATE))],
) -> doc_model.Document:
    updated_doc: doc_model.Document | None = await doc_crud.update_document(
        session=db, doc_id=doc_id, doc=doc
    )
    if updated_doc is None:
        raise HTTPException(status_code=404, detail="Document not found")
    await redis.delete(f"doc:{doc_id}")
    return updated_doc


@router.delete("/{doc_id}", status_code=204)
@limiter.limit("5/second")
async def delete_document(
    request: Request,
    doc_id: int,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    redis: Annotated[Redis, Depends(get_redis)],
    current_user: Annotated[user_model.User, Depends(require_permission(Permission.DOCS_DELETE))],
) -> None:
    deleted_doc: doc_model.Document | None = await doc_crud.delete_document(
        session=db, doc_id=doc_id
    )
    if deleted_doc:
        await s3_client.delete_file(deleted_doc.s3_key)
        await redis.delete(f"doc:{doc_id}")
        return None
    raise HTTPException(status_code=404, detail="Document not found")
