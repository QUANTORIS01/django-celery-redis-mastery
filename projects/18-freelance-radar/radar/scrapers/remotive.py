"""Remotive API scraper (https://remotive.com/api/remote-jobs)."""

from datetime import datetime, timezone

from .base import BaseScraper, ScrapedPost

REMOTIVE_URL = "https://remotive.com/api/remote-jobs"


class RemotiveScraper(BaseScraper):
    """Fetches remote jobs from the public Remotive API."""

    def fetch(self) -> list[ScrapedPost]:
        data = self._get_json(REMOTIVE_URL)
        posts: list[ScrapedPost] = []

        for job in data.get("jobs", []):
            posted_at = None
            date_str = job.get("publication_date", "")
            if date_str:
                try:
                    dt = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
                    if dt.tzinfo is None:
                        dt = dt.replace(tzinfo=timezone.utc)
                    posted_at = dt
                except ValueError:
                    posted_at = None

            posts.append(
                ScrapedPost(
                    external_id=str(job.get("id", "")),
                    title=job.get("title", "")[:256],
                    description=(job.get("description") or "")[:5000],
                    url=job.get("url", ""),
                    budget=job.get("salary", "") or "",
                    posted_at=posted_at,
                    raw=job,
                )
            )

        return posts
