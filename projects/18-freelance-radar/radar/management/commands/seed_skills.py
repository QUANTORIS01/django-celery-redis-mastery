"""Seed the Skill table with common freelancing skills."""

from django.core.management.base import BaseCommand

from accounts.models import Skill

SKILLS = [
    ("python", "Python"), ("django", "Django"), ("flask", "Flask"),
    ("fastapi", "FastAPI"), ("javascript", "JavaScript"), ("react", "React"),
    ("vue", "Vue"), ("node", "Node.js"), ("css", "CSS"), ("html", "HTML"),
    ("postgresql", "PostgreSQL"), ("mysql", "MySQL"), ("redis", "Redis"),
    ("celery", "Celery"), ("docker", "Docker"), ("kubernetes", "Kubernetes"),
    ("aws", "AWS"), ("linux", "Linux"), ("rest", "REST"), ("graphql", "GraphQL"),
    ("scraping", "Web Scraping"), ("beautifulsoup", "BeautifulSoup"),
    ("devops", "DevOps"), ("flutter", "Flutter"), ("android", "Android"),
    ("ios", "iOS"),
]


class Command(BaseCommand):
    help = "Seed the Skill table with common freelancing skills."

    def handle(self, *args, **options):
        created = 0
        for slug, name in SKILLS:
            _, was_created = Skill.objects.get_or_create(slug=slug, defaults={"name": name})
            if was_created:
                created += 1
        self.stdout.write(self.style.SUCCESS(f"Seeded {created} new skills (total: {Skill.objects.count()})."))
