import hashlib
from datetime import datetime

import feedparser
import httpx


class RSSParser:
    """
    Responsible for fetching and parsing RSS feed.

    Attributes:
        url: RSS feed URL.
    """

    def __init__(self, url):
        self.url = url

    async def fetch(self) -> list[dict]:
        """
        Fetch RSS feed and return normalized posts.

        Returns:
            List of posts with fields:
                - id (str)
                - title (str)
                - link (str)
                - published_at (datetime)
        """
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(self.url)
            response.raise_for_status()

        feed = feedparser.parse(response.text)
        posts = []

        for entry in feed.entries:
            title = entry.get("title", "")
            link = entry.get("link", "")
            published = entry.get("published", "")
            published_parsed = entry.get("published_parsed")

            raw = f"{title}{link}{published}"
            content_hash = hashlib.sha256(raw.encode()).hexdigest()

            posts.append(
                {
                    "title": title,
                    "link": link,
                    "published_at": self._parse_date(published_parsed),
                    "content_hash": content_hash,
                }
            )

        return posts

    def _parse_date(self, value):
        try:
            return datetime(*value[:6])
        except Exception:
            return None
