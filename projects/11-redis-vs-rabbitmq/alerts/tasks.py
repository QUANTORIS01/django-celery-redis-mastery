import time

from celery import shared_task
from django.utils import timezone

from .models import Alert


def _deliver(alert, channel):
    print(f"[{channel}] Delivering alert #{alert.id}: {alert.message}")
    time.sleep(1)
    print(f"[{channel}] Alert #{alert.id} delivered.")
    Alert.objects.filter(id=alert.id).update(delivered=True, delivered_at=timezone.now())


@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3, retry_backoff=True)
def deliver_critical_alert(self, alert_id):
    alert = Alert.objects.get(id=alert_id)
    _deliver(alert, "SMS+EMAIL")
    return f"Critical alert {alert_id} delivered"


@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3, retry_backoff=True)
def deliver_warning_alert(self, alert_id):
    alert = Alert.objects.get(id=alert_id)
    _deliver(alert, "EMAIL")
    return f"Warning alert {alert_id} delivered"


@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3, retry_backoff=True)
def deliver_info_alert(self, alert_id):
    alert = Alert.objects.get(id=alert_id)
    _deliver(alert, "LOG")
    return f"Info alert {alert_id} delivered"
