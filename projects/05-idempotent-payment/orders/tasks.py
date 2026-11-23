import random
import time

from celery import shared_task
from django.db import transaction

from .models import Order, PaymentAttempt


@shared_task(bind=True, autoretry_for=(Exception,), retry_backoff=True, retry_backoff_max=10, max_retries=5, acks_late=True)
def process_payment(self, order_number: str, idempotency_key: str) -> str:
    try:
        order = Order.objects.get(order_number=order_number)
    except Order.DoesNotExist:
        return f"Order {order_number} not found - skipping"

    if order.status == Order.Status.PAID:
        return f"Order {order_number} already paid - skipping (idempotent)"

    existing = PaymentAttempt.objects.filter(idempotency_key=idempotency_key).first()
    if existing and existing.success:
        return f"PaymentAttempt {idempotency_key} already successful - skipping (idempotent)"

    print(f"[Attempt {self.request.retries + 1}] Processing payment for {order_number}")

    time.sleep(2)

    if random.random() < 0.4:
        print(f"[Attempt {self.request.retries + 1}] Simulated gateway failure - will retry")
        raise Exception("Payment gateway temporarily unavailable")

    with transaction.atomic():
        attempt, created = PaymentAttempt.objects.get_or_create(
            idempotency_key=idempotency_key,
            defaults={"order": order, "success": True},
        )
        if not created and attempt.success:
            return f"PaymentAttempt {idempotency_key} already recorded - skipping"

        order.status = Order.Status.PAID
        order.save(update_fields=["status"])

    return f"Order {order_number} paid successfully"


@shared_task(bind=True, autoretry_for=(Exception,), retry_backoff=True, max_retries=3, acks_late=True)
def process_payment_without_acks_late_demo(self, order_number: str, idempotency_key: str) -> str:
    return process_payment(order_number, idempotency_key)
