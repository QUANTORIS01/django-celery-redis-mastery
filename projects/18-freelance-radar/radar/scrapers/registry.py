"""Maps a Source.kind to the right scraper class."""

from .base import BaseScraper
from .jobicy import JobicyScraper
from .mock import MockScraper
from .remotive import RemotiveScraper
from .rss import GenericRSScraper


SCRAPER_REGISTRY = {
    "mock": MockScraper,
    "remotive": RemotiveScraper,
    "jobicy": JobicyScraper,
    "rss": GenericRSScraper,
}


def get_scraper(source) -> BaseScraper:
    """Return a scraper instance for the given Source."""
    try:
        scraper_cls = SCRAPER_REGISTRY[source.kind]
    except KeyError as exc:
        raise ValueError(f"Unknown source kind: {source.kind}") from exc
    return scraper_cls(source)
