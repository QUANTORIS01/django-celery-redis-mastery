"""Seed sample orders for report testing."""

import random
from datetime import timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils import timezone

from sales.models import Order

CUSTOMERS = [
    ("Alice Johnson", "alice@example.com"),
    ("Bob Smith", "bob@example.com"),
    ("Carol Davis", "carol@example.com"),
    ("David Wilson", "david@example.com"),
    ("Eva Martinez", "eva@example.com"),
    ("Frank Brown", "frank@example.com"),
    ("Grace Lee", "grace@example.com"),
    ("Henry Taylor", "henry@example.com"),
    ("Ivy Anderson", "ivy@example.com"),
    ("Jack Thomas", "jack@example.com"),
]

PRODUCTS = [
    ("Widget Pro", "49.99"),
    ("Gadget X", "99.99"),
    ("Super Tool", "149.99"),
    ("Basic Kit", "29.99"),
    ("Deluxe Bundle", "199.99"),
    ("Starter Pack", "19.99"),
    ("Pro Upgrade", "79.99"),
    ("Premium License", "299.99"),
    ("Enterprise Plan", "499.99"),
    ("Starter Plan", "9.99"),
]


class Command(BaseCommand):
    help = "Seed sample sales orders."

    def add_arguments(self, parser):
        parser.add_argument("--count", type=int, default=200)

    def handle(self, *args, **options):
        count = options["count"]
        now = timezone.now()
        created = 0

        for _ in range(count):
            customer = random.choice(CUSTOMERS)
            product = random.choice(PRODUCTS)
            qty = random.randint(1, 5)
            unit_price = Decimal(product[1])
            total = unit_price * qty
            days_ago = random.randint(0, 60)
            created_at = now - timedelta(days=days_ago, hours=random.randint(0, 23), minutes=random.randint(0, 59))
            status = random.choices(["paid", "pending", "refunded"], weights=[7, 2, 1], k=1)[0]

            Order.objects.create(
                customer_name=customer[0],
                customer_email=customer[1],
                product_name=product[0],
                quantity=qty,
                unit_price=unit_price,
                total=total,
                status=status,
                created_at=created_at,
            )
            created += 1

        self.stdout.write(self.style.SUCCESS(f"Seeded {created} orders."))
