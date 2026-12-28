from datetime import datetime

from pydantic import BaseModel, ConfigDict


class DocumentCreate(BaseModel):
    title: str
    category: str
    description: str | None = None
    s3_key: str
    file_name: str
    content_type: str


class DocumentUpdate(BaseModel):
    title: str | None = None
    category: str | None = None
    description: str | None = None


class DocumentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    category: str
    description: str | None
    file_name: str
    content_type: str
    created_at: datetime
    updated_at: datetime


class DocumentCard(DocumentResponse):
    file_url: str
