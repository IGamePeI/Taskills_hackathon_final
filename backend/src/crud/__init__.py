from sqlalchemy import text

from database.db import Base, engine
from models.article import ArticleHistory, Articles  # noqa: F401
from models.document import Document  # noqa: F401
from models.favorite import Favorite  # noqa: F401
from models.notification import Notification  # noqa: F401
from models.user import User  # noqa: F401
from models.vacation import Vacation  # noqa: F401


async def init_db() -> None:
    async with engine.begin() as conn:
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS pg_trgm;"))
        await conn.run_sync(Base.metadata.create_all)
        await conn.execute(
            text(
                "CREATE INDEX IF NOT EXISTS idx_articles_title_trgm ON articles USING gin (title gin_trgm_ops);"
            )
        )
        await conn.execute(
            text(
                "CREATE INDEX IF NOT EXISTS idx_documents_title_trgm ON documents USING gin (title gin_trgm_ops);"
            )
        )
        await conn.execute(
            text(
                "CREATE INDEX IF NOT EXISTS idx_users_last_name_trgm ON users USING gin (last_name gin_trgm_ops);"
            )
        )
