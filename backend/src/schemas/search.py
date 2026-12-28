from pydantic import BaseModel

from schemas.article import ArticleResponse
from schemas.document import DocumentResponse
from schemas.user import UserShort


class GlobalSearchResponse(BaseModel):
    query: str
    users: list[UserShort]
    articles: list[ArticleResponse]
    documents: list[DocumentResponse]
