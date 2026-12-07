from django.core.management.base import BaseCommand
from flashsale.models import Product


class Command(BaseCommand):
    help = "Seed flash sale product"

    def handle(self, *args, **options):
        if Product.objects.filter(id=1).exists():
            self.stdout.write(self.style.WARNING("Product already exists."))
            return
        Product.objects.create(id=1, name="iPhone 15 Pro", stock=100, price=999.99)
        self.stdout.write(self.style.SUCCESS("Created iPhone 15 Pro with 100 units."))
