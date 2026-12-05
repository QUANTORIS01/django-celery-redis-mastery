from django.core.management.base import BaseCommand

from news.models import Article


class Command(BaseCommand):
    help = "Seed 10 news articles"

    def handle(self, *args, **options):
        if Article.objects.count() > 0:
            self.stdout.write(self.style.WARNING(f"Already {Article.objects.count()} articles. Skipping."))
            return

        categories = ["Tech", "Sports", "Business", "World", "Health"]
        for i in range(1, 11):
            Article.objects.create(
                title=f"News Article #{i}",
                body=f"This is the body of article #{i}. " * 5,
                category=categories[i % len(categories)],
            )

        self.stdout.write(self.style.SUCCESS(f"Created {Article.objects.count()} articles"))
