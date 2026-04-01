import asyncio

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.config import settings
from app.models import Base

engine = create_engine(settings.DATABASE_URL, pool_size=5, max_overflow=10)

SessionLocal = sessionmaker(bind=engine)


class Storage:
    """
    Handles persistence of RSS posts and deduplication checks.

    Uses database as source of truth for already processed items.
    """

    def __init__(self) -> None:
        Base.metadata.create_all(engine)

    async def save_post(self, post: dict) -> bool:
        """
        Returns True if post is new, False if duplicate.
        """
        post_id = post.get("content_hash") or self._generate_id(post)
        return await asyncio.to_thread(self._save_post_sync, post_id, post)

    def _save_post_sync(self, post_id: str, post: dict) -> bool:
        with engine.connect() as conn:
            exists = conn.execute(
                text("SELECT 1 FROM posts WHERE content_hash = :hash LIMIT 1"),
                {"hash": post_id},
            ).fetchone()

            if exists:
                return False

            conn.execute(
                text(
                    "INSERT INTO posts (title, link, published_at, content_hash) "
                    "VALUES (:title, :link, :published_at, :content_hash) "
                    "ON CONFLICT (content_hash) DO NOTHING"
                ),
                {
                    "title": post["title"],
                    "link": post["link"],
                    "published_at": post.get("published_at"),
                    "content_hash": post_id,
                },
            )
            conn.commit()
            return True

    def _generate_id(self, post: dict) -> str:
        import hashlib

        raw = (post.get("title", "") + post.get("link", "")).encode()
        return hashlib.sha256(raw).hexdigest()

    def count_posts(self) -> int:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT COUNT(*) FROM posts"))
            return result.scalar() or 0
