from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ArticleCreate(BaseModel):
    category: str
    title: str
    content: str


class ArticleUpdate(BaseModel):
    category: str | None = None
    title: str | None = None
    content: str | None = None


class ArticleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    category: str
    title: str
    content: str
    created_at: datetime
    updated_at: datetime


class ArticleHistoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    article_id: int
    editor_id: int | None
    category: str
    title: str
    content: str
    changed_at: datetime
