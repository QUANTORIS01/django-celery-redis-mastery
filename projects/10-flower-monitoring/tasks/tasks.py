import random
import time

from celery import shared_task


@shared_task(bind=True, autoretry_for=(Exception,), max_retries=2, retry_backoff=True)
def process_order(self, order_id):
    print(f"[ORDER] Processing order #{order_id}...")
    time.sleep(2)
    if random.random() < 0.2:
        raise Exception(f"Order #{order_id} failed: payment gateway timeout")
    print(f"[ORDER] Order #{order_id} completed.")
    return {"order_id": order_id, "status": "completed"}


@shared_task(bind=True, autoretry_for=(Exception,), max_retries=2, retry_backoff=True)
def send_email(self, email):
    print(f"[EMAIL] Sending email to {email}...")
    time.sleep(1)
    print(f"[EMAIL] Email sent to {email}.")
    return {"email": email, "status": "sent"}


@shared_task(bind=True, autoretry_for=(Exception,), max_retries=2, retry_backoff=True)
def generate_report(self, report_type):
    print(f"[REPORT] Generating {report_type} report...")
    time.sleep(3)
    print(f"[REPORT] {report_type} report generated.")
    return {"report_type": report_type, "status": "generated"}
