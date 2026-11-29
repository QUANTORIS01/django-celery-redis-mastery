import time
from datetime import datetime

from celery import shared_task
from django.utils import timezone

from .models import Notification


def _log(prefix, notif):
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"\n>>> [{ts}] [{prefix}] Processing notification #{notif.id} (user {notif.user_id}): {notif.message}")


def _mark_sent(notif):
    notif.status = Notification.Status.SENT
    notif.sent_at = timezone.now()
    notif.save()
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"<<< [{ts}] [{notif.queue_name.upper()}] Notification #{notif.id} SENT\n")


@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3)
def send_security_alert(self, notification_id):
    notif = Notification.objects.get(id=notification_id)
    _log("HIGH", notif)
    time.sleep(2)
    _mark_sent(notif)
    return f"Security alert sent to user {notif.user_id}"


@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3)
def send_transactional(self, notification_id):
    notif = Notification.objects.get(id=notification_id)
    _log("DEFAULT", notif)
    time.sleep(2)
    _mark_sent(notif)
    return f"Transactional notification sent to user {notif.user_id}"


@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3)
def send_marketing(self, notification_id):
    notif = Notification.objects.get(id=notification_id)
    _log("LOW", notif)
    time.sleep(3)
    _mark_sent(notif)
    return f"Marketing notification sent to user {notif.user_id}"
