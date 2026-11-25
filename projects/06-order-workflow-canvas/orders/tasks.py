import time
import random

from celery import shared_task, chain, group, chord
from celery.utils.log import get_task_logger

from .models import Order, WorkflowLog

logger = get_task_logger(__name__)


def log_step(order_id, step, status, message=""):
    WorkflowLog.objects.create(order_id=order_id, step=step, status=status, message=message)


@shared_task(bind=True, max_retries=3, retry_backoff=True)
def check_stock(self, order_id, product_id):
    log_step(order_id, "check_stock", "started")
    time.sleep(1)
    in_stock = random.random() > 0.1
    if not in_stock:
        log_step(order_id, "check_stock", "failed", "Out of stock")
        raise Exception(f"Product {product_id} out of stock")
    log_step(order_id, "check_stock", "done", f"Product {product_id} in stock")
    return {"product_id": product_id, "in_stock": True}


@shared_task(bind=True, max_retries=3, retry_backoff=True)
def calculate_tax(self, order_id):
    log_step(order_id, "calculate_tax", "started")
    time.sleep(1)
    tax = 9.99
    log_step(order_id, "calculate_tax", "done", f"Tax: {tax}")
    return {"tax": tax}


@shared_task(bind=True, max_retries=3, retry_backoff=True)
def apply_discount(self, order_id):
    log_step(order_id, "apply_discount", "started")
    time.sleep(1)
    discount = 5.00
    log_step(order_id, "apply_discount", "done", f"Discount: {discount}")
    return {"discount": discount}


@shared_task
def aggregate_pricing(results, order_id):
    log_step(order_id, "aggregate_pricing", "started")
    tax = next((r["tax"] for r in results if "tax" in r), 0)
    discount = next((r["discount"] for r in results if "discount" in r), 0)
    total = 100.00 + tax - discount
    log_step(order_id, "aggregate_pricing", "done", f"Total: {total}")
    return {"total": total}


@shared_task(bind=True, max_retries=3, retry_backoff=True)
def reserve_stock(self, pricing_result, order_id):
    log_step(order_id, "reserve_stock", "started")
    time.sleep(1)
    log_step(order_id, "reserve_stock", "done", "Stock reserved")
    return {"reserved": True, "total": pricing_result["total"]}


@shared_task(bind=True, max_retries=3, retry_backoff=True)
def charge_payment(self, reservation_result, order_id):
    log_step(order_id, "charge_payment", "started")
    time.sleep(1)
    if random.random() < 0.05:
        log_step(order_id, "charge_payment", "failed", "Payment gateway timeout")
        raise Exception("Payment gateway timeout")
    log_step(order_id, "charge_payment", "done", "Payment charged")
    return {"paid": True}


@shared_task
def send_confirmation(payment_result, order_id):
    log_step(order_id, "send_confirmation", "started")
    order = Order.objects.get(id=order_id)
    logger.info(f"Confirmation email sent to {order.customer_email}")
    log_step(order_id, "send_confirmation", "done", "Email sent")
    Order.objects.filter(id=order_id).update(status=Order.Status.COMPLETED)
    return {"email_sent": True}


@shared_task
def handle_workflow_error(request, exc, traceback, order_id=None):
    logger.error(f"Workflow failed for order {order_id}: {exc}")
    log_step(order_id, "workflow", "failed", str(exc))
    Order.objects.filter(id=order_id).update(status=Order.Status.FAILED)


def build_order_workflow(order_id, product_ids):
    stock_checks = group(
        check_stock.s(order_id, pid).set(
            link_error=handle_workflow_error.s(order_id=order_id)
        )
        for pid in product_ids
    )

    pricing = chord(
        group(
            calculate_tax.si(order_id),       # ← si
            apply_discount.si(order_id),      # ← si
        ),
        aggregate_pricing.s(order_id),        # ← s (The body chord must take the result from the header.)
    )

    pipeline = chain(
        stock_checks,
        pricing,
        reserve_stock.s(order_id),
        charge_payment.s(order_id),
        send_confirmation.s(order_id),
    )
    return pipeline
