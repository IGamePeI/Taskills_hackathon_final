from datetime import datetime

from pydantic import BaseModel

from utils.enums import FavoriteTargetType


class FavoriteToggle(BaseModel):
    target_type: FavoriteTargetType
    target_id: int


class FavoriteItemResponse(BaseModel):
    id: int
    target_type: FavoriteTargetType
    target_id: int
    title: str
    category: str
    created_at: datetime
