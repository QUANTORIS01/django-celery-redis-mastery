"""Jobicy API scraper (https://jobicy.com/api/v2/remote-jobs)."""

from datetime import datetime, timezone

from .base import BaseScraper, ScrapedPost

JOBICY_URL = "https://jobicy.com/api/v2/remote-jobs?count=20"


class JobicyScraper(BaseScraper):
    """Fetches remote jobs from the public Jobicy API."""

    def fetch(self) -> list[ScrapedPost]:
        data = self._get_json(JOBICY_URL)
        posts: list[ScrapedPost] = []

        for job in data.get("jobs", []):
            posted_at = None
            date_str = job.get("pubDate", "")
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
                    title=job.get("jobTitle", "")[:256],
                    description=(job.get("jobExcerpt") or "")[:5000],
                    url=job.get("url", ""),
                    budget=job.get("annualSalaryMin", "") or "",
                    posted_at=posted_at,
                    raw=job,
                )
            )

        return posts
