import time

from celery import shared_task
from django.core.mail import send_mail
from django.utils import timezone

from .models import Doctor, Event, Notification, NotificationPreference


EVENT_TO_QUEUE = {
    "emergency": "critical",
    "lab_result": "default",
    "appointment": "low",
}

CHANNEL_TO_TASK = {
    "sms": "send_sms",
    "telegram": "send_telegram",
    "email": "send_email",
    "in_app": "send_in_app",
}


@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3, retry_backoff=True)
def dispatch_event(self, event_id):
    event = Event.objects.get(id=event_id)
    queue = EVENT_TO_QUEUE[event.event_type]

    channels = NotificationPreference.objects.filter(
        doctor=event.doctor,
        event_type=event.event_type,
        enabled=True,
    ).values_list("channel", flat=True)

    for channel in channels:
        notification, _ = Notification.objects.get_or_create(
            event=event, channel=channel,
        )
        send_notification_for_channel(channel, notification.id, queue)

    event.dispatched = True
    event.save(update_fields=["dispatched"])
    return f"Dispatched event {event_id} to {len(channels)} channels on queue '{queue}'"


def send_notification_for_channel(channel, notification_id, queue):
    mapping = {
        "sms": send_sms,
        "telegram": send_telegram,
        "email": send_email,
        "in_app": send_in_app,
    }
    task = mapping[channel]
    task.apply_async(args=[notification_id], queue=queue)


@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3, retry_backoff=True)
def send_sms(self, notification_id):
    notif = Notification.objects.get(id=notification_id)
    doctor = notif.event.doctor

    print(f"[SMS] → {doctor.phone}: {notif.event.message}")
    time.sleep(1)

    notif.status = Notification.Status.SENT
    notif.sent_at = timezone.now()
    notif.save(update_fields=["status", "sent_at"])
    return f"SMS sent to {doctor.phone}"


@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3, retry_backoff=True)
def send_telegram(self, notification_id):
    notif = Notification.objects.get(id=notification_id)
    doctor = notif.event.doctor

    if not doctor.telegram_chat_id:
        raise Exception(f"Dr. {doctor.name} has no telegram_chat_id")

    print(f"[TELEGRAM] chat_id={doctor.telegram_chat_id}: {notif.event.message}")
    time.sleep(1)

    notif.status = Notification.Status.SENT
    notif.sent_at = timezone.now()
    notif.save(update_fields=["status", "sent_at"])
    return f"Telegram sent to chat {doctor.telegram_chat_id}"


@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3, retry_backoff=True)
def send_email(self, notification_id):
    notif = Notification.objects.get(id=notification_id)
    doctor = notif.event.doctor

    send_mail(
        subject=f"[Clinic] {notif.event.event_type.upper()}",
        message=notif.event.message,
        from_email="clinic@example.com",
        recipient_list=[doctor.email],
        fail_silently=False,
    )

    notif.status = Notification.Status.SENT
    notif.sent_at = timezone.now()
    notif.save(update_fields=["status", "sent_at"])
    return f"Email sent to {doctor.email}"


@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3, retry_backoff=True)
def send_in_app(self, notification_id):
    notif = Notification.objects.get(id=notification_id)
    time.sleep(0.5)

    notif.status = Notification.Status.SENT
    notif.sent_at = timezone.now()
    notif.save(update_fields=["status", "sent_at"])
    return "In-app notification stored"
