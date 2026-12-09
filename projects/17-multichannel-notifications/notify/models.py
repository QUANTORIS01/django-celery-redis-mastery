from django.db import models


class Doctor(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    telegram_chat_id = models.CharField(max_length=50, blank=True)

    def __str__(self):
        return self.name


class EventType(models.TextChoices):
    EMERGENCY = "emergency", "Emergency"
    LAB_RESULT = "lab_result", "Lab Result"
    APPOINTMENT = "appointment", "Appointment"


class Channel(models.TextChoices):
    SMS = "sms", "SMS"
    TELEGRAM = "telegram", "Telegram"
    EMAIL = "email", "Email"
    IN_APP = "in_app", "In-App"


class NotificationPreference(models.Model):
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name="preferences")
    event_type = models.CharField(max_length=20, choices=EventType.choices)
    channel = models.CharField(max_length=20, choices=Channel.choices)
    enabled = models.BooleanField(default=True)

    class Meta:
        unique_together = ("doctor", "event_type", "channel")

    def __str__(self):
        return f"{self.doctor.name} | {self.event_type} | {self.channel}"


class Event(models.Model):
    event_type = models.CharField(max_length=20, choices=EventType.choices)
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name="events")
    patient_id = models.CharField(max_length=50)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    dispatched = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"[{self.event_type}] {self.patient_id} → Dr. {self.doctor.name}"


class Notification(models.Model):
    class Status(models.TextChoices):
        QUEUED = "queued", "Queued"
        SENT = "sent", "Sent"
        FAILED = "failed", "Failed"

    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="notifications")
    channel = models.CharField(max_length=20, choices=Channel.choices)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.QUEUED)
    sent_at = models.DateTimeField(null=True, blank=True)
    error = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("event", "channel")
        ordering = ["-created_at"]

    def __str__(self):
        return f"Event #{self.event_id} | {self.channel} | {self.status}"
