from datetime import datetime

from pydantic import BaseModel


class articleCreate(BaseModel):
    category: str
    title: str
    content: str


class articleUpdate(BaseModel):
    category: str | None = None
    title: str | None = None
    content: str | None = None


class article(BaseModel):
    id: int
    category: str
    title: str
    content: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ArticleHistoryResponse(BaseModel):
    id: int
    article_id: int
    editor_id: int | None
    category: str
    title: str
    content: str
    changed_at: datetime

    class Config:
        from_attributes = True
