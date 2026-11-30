import random
import time

from celery import shared_task
from celery.signals import task_failure
from django.utils import timezone

from .models import Payment, FailedTask


@shared_task(bind=True, autoretry_for=(ConnectionError, TimeoutError), retry_backoff=True, max_retries=2)
def process_payment(self, payment_id):
    payment = Payment.objects.get(id=payment_id)
    payment.status = Payment.Status.PROCESSING
    payment.save(update_fields=["status"])

    time.sleep(2)

    # 30% permanent failure (gateway rejects)
    if random.random() < 0.3:
        raise ValueError("Payment gateway rejected: insufficient funds")

    # 10% transient failure (will be auto-retried)
    if random.random() < 0.1:
        raise ConnectionError("Payment gateway timeout")

    payment.status = Payment.Status.COMPLETED
    payment.completed_at = timezone.now()
    payment.save(update_fields=["status", "completed_at"])
    return f"Payment {payment.order_number} completed"


@task_failure.connect
def handle_failed_task(sender=None, task_id=None, exception=None, args=None, **kwargs):
    if sender.name != "payments.tasks.process_payment":
        return
    if not args:
        return

    payment_id = args[0]

    Payment.objects.filter(id=payment_id).update(status=Payment.Status.FAILED)

    FailedTask.objects.get_or_create(
        task_id=task_id,
        defaults={
            "task_name": sender.name,
            "payment_id": payment_id,
            "exception_type": type(exception).__name__,
            "exception_message": str(exception),
        },
    )


@shared_task
def retry_failed_payment(failed_task_id):
    failed = FailedTask.objects.get(id=failed_task_id)
    failed.resolved = True
    failed.resolved_at = timezone.now()
    failed.save(update_fields=["resolved", "resolved_at"])

    process_payment.delay(failed.payment_id)
    return f"Re-queued payment {failed.payment_id}"
