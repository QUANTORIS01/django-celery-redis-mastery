"""Abstract base scraper and shared data shape."""

from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime

import requests
from django.conf import settings

logger = logging.getLogger(__name__)


@dataclass
class ScrapedPost:
    """Normalized shape for a scraped post, source-agnostic."""

    external_id: str
    title: str
    description: str
    url: str
    budget: str = ""
    posted_at: datetime | None = None
    raw: dict | None = None


class BaseScraper(ABC):
    """Base interface every scraper must implement."""

    def __init__(self, source):
        self.source = source
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": settings.SCRAPER_USER_AGENT})
        self.timeout = settings.SCRAPER_TIMEOUT

    @abstractmethod
    def fetch(self) -> list[ScrapedPost]:
        """Return a list of scraped posts. Must be implemented by subclasses."""
        raise NotImplementedError

    def _get_json(self, url: str) -> dict:
        """GET a URL and return parsed JSON. Raises on HTTP errors."""
        response = self.session.get(url, timeout=self.timeout)
        response.raise_for_status()
        return response.json()

    def _get_text(self, url: str) -> str:
        """GET a URL and return response text (used for RSS)."""
        response = self.session.get(url, timeout=self.timeout)
        response.raise_for_status()
        return response.text
