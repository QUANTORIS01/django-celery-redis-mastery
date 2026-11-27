from datetime import timedelta

from celery import shared_task
from django.core.mail import send_mail
from django.utils import timezone
from django.db.models import Sum

from .models import Sale


@shared_task
def generate_daily_report():
    yesterday = timezone.now() - timedelta(days=1)

    sales = Sale.objects.filter(sold_at__gte=yesterday)
    count = sales.count()
    total = sales.aggregate(Sum("amount"))["amount__sum"] or 0

    lines = [
        "Yesterday's Sales Report",
        "=================",
        f"Number of sales: {count}",
        f"Total income: ${total}",
        "",
        "List of sales:",
    ]
    for sale in sales:
        lines.append(f"  - {sale.product_name}: ${sale.amount}")

    message = "\n".join(lines)

    print("\n" + "=" * 50)
    print(message)
    print("=" * 50 + "\n")

    send_mail(
        subject="Yesterday's Sales Report",
        message=message,
        from_email="noreply@shop.com",
        recipient_list=["manager@shop.com"],
        fail_silently=False,
    )

    return f"{count} Sales, Total ${total}"
