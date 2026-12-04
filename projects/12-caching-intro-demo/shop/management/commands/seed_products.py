import random

from django.core.management.base import BaseCommand

from shop.models import Product


class Command(BaseCommand):
    help = "Seed 10,000 products for caching demo"

    def handle(self, *args, **options):
        if Product.objects.count() >= 10000:
            self.stdout.write(self.style.WARNING(f"Already {Product.objects.count()} products. Skipping."))
            return

        categories = ["Electronics", "Books", "Fashion", "Home", "Sports", "Toys"]
        products = [
            Product(
                name=f"Product {i + 1}",
                price=round(random.uniform(5, 500), 2),
                category=random.choice(categories),
            )
            for i in range(10000)
        ]

        Product.objects.bulk_create(products, batch_size=1000)
        self.stdout.write(self.style.SUCCESS(f"Created {Product.objects.count()} products"))
