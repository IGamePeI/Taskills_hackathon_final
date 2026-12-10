from pydantic import BaseModel

from schemas.article import article as ArticleSchema
from schemas.document import DocumentResponse
from schemas.user import User as UserSchema


class GlobalSearchResponse(BaseModel):
    query: str
    users: list[UserSchema]
    articles: list[ArticleSchema]
    documents: list[DocumentResponse]
