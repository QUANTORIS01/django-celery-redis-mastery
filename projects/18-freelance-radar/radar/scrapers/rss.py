"""Generic RSS/Atom scraper using feedparser."""

import datetime as dt

import feedparser

from .base import BaseScraper, ScrapedPost


class GenericRSScraper(BaseScraper):
    """Parses a generic RSS/Atom feed referenced by the source base_url."""

    def fetch(self) -> list[ScrapedPost]:
        if not self.source.base_url:
            return []

        feed = feedparser.parse(self.source.base_url)
        posts: list[ScrapedPost] = []

        for entry in feed.entries:
            posted_at = None
            if getattr(entry, "published_parsed", None):
                posted_at = dt.datetime(*entry.published_parsed[:6], tzinfo=dt.timezone.utc)

            posts.append(
                ScrapedPost(
                    external_id=getattr(entry, "id", "") or entry.get("link", ""),
                    title=(entry.get("title") or "")[:256],
                    description=(entry.get("summary") or "")[:5000],
                    url=entry.get("link", ""),
                    posted_at=posted_at,
                    raw={"title": entry.get("title"), "link": entry.get("link")},
                )
            )

        return posts
