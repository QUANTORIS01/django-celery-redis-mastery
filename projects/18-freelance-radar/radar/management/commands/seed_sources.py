"""Seed the Source table with default sources for demo."""

from django.core.management.base import BaseCommand

from radar.models import Source

SOURCES = [
    {
        "name": "Mock Feed",
        "slug": "mock",
        "kind": "mock",
        "base_url": "",
        "schedule_minutes": 5,
    },
    {
        "name": "Remotive",
        "slug": "remotive",
        "kind": "remotive",
        "base_url": "https://remotive.com/api/remote-jobs",
        "schedule_minutes": 60,
    },
    {
        "name": "Jobicy",
        "slug": "jobicy",
        "kind": "jobicy",
        "base_url": "https://jobicy.com/api/v2/remote-jobs?count=20",
        "schedule_minutes": 60,
    },
]


class Command(BaseCommand):
    help = "Seed the Source table with default demo sources."

    def handle(self, *args, **options):
        for spec in SOURCES:
            Source.objects.update_or_create(slug=spec["slug"], defaults=spec)
        self.stdout.write(self.style.SUCCESS(f"Seeded {len(SOURCES)} sources."))
