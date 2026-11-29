from django.db import models


class Notification(models.Model):
    class Type(models.TextChoices):
        SECURITY = "security", "Security"
        TRANSACTIONAL = "transactional", "Transactional"
        MARKETING = "marketing", "Marketing"

    class Status(models.TextChoices):
        QUEUED = "queued", "Queued"
        SENT = "sent", "Sent"
        EXPIRED = "expired", "Expired"

    notification_type = models.CharField(max_length=20, choices=Type.choices)
    user_id = models.IntegerField()
    message = models.TextField()
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.QUEUED)
    created_at = models.DateTimeField(auto_now_add=True)
    sent_at = models.DateTimeField(null=True, blank=True)

    @property
    def queue_name(self):
        return {
            self.Type.SECURITY: "high",
            self.Type.TRANSACTIONAL: "default",
            self.Type.MARKETING: "low",
        }[self.notification_type]

    def __str__(self):
        return f"[{self.notification_type}] user {self.user_id} - {self.status}"
