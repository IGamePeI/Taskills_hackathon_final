from database.db import Base, engine
from models.article import ArticleHistory, Articles  # noqa: F401
from models.document import Document  # noqa: F401
from models.notification import Notification  # noqa: F401
from models.user import User  # noqa: F401
from models.vacation import Vacation  # noqa: F401


async def init_db() -> None:
    async with engine.begin() as conn:
        # await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
