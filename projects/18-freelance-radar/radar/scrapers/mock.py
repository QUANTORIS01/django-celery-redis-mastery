"""Mock scraper: deterministic data for offline development and tests."""

import uuid
from datetime import datetime, timezone

from .base import BaseScraper, ScrapedPost


MOCK_POSTS = [
    {
        "title": "Build a Django REST API for a small shop",
        "description": "Need a Django developer to build a REST API with "
                       "JWT auth, PostgreSQL, and Celery.",
        "url": "https://example.com/jobs/django-rest-shop",
        "budget": "$800 - $1200",
        "skills": ["python", "django", "rest", "postgresql", "celery"],
    },
    {
        "title": "React dashboard for an analytics product",
        "description": "Looking for a React developer to build a "
                       "responsive dashboard with charts and filters.",
        "url": "https://example.com/jobs/react-dashboard",
        "budget": "$500 - $900",
        "skills": ["javascript", "react", "css", "html"],
    },
    {
        "title": "Scrape product prices from an e-commerce site",
        "description": "Need a Python scraping script with proxy rotation, "
                       "rate limiting, and CSV output.",
        "url": "https://example.com/jobs/scrape-prices",
        "budget": "$200 - $400",
        "skills": ["python", "scraping", "requests", "beautifulsoup"],
    },
    {
        "title": "Celery + Redis task queue for an image pipeline",
        "description": "We have an image processing pipeline that needs a "
                       "task queue with retries and progress tracking.",
        "url": "https://example.com/jobs/celery-image-pipeline",
        "budget": "$600 - $1000",
        "skills": ["python", "celery", "redis", "django"],
    },
    {
        "title": "Dockerize a legacy Flask app and deploy to VPS",
        "description": "Migrate an old Flask app to Docker with CI/CD.",
        "url": "https://example.com/jobs/docker-flask",
        "budget": "$300 - $700",
        "skills": ["python", "flask", "docker", "devops", "linux"],
    },
]


class MockScraper(BaseScraper):
    """Returns a fixed set of posts. Stable, offline-friendly."""

    def fetch(self) -> list[ScrapedPost]:
        posts = []
        for item in MOCK_POSTS:
            posts.append(
                ScrapedPost(
                    external_id=f"mock-{uuid.uuid5(uuid.NAMESPACE_URL, item['url'])}",
                    title=item["title"],
                    description=item["description"],
                    url=item["url"],
                    budget=item["budget"],
                    posted_at=datetime.now(tz=timezone.utc),
                    raw={"skills": item["skills"], "source": "mock"},
                )
            )
        return posts
