import uuid

from django.db import models


class Order(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        PAID = "paid", "Paid"
        FAILED = "failed", "Failed"

    order_number = models.CharField(max_length=32, unique=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.PENDING
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order {self.order_number} - {self.status}"


class PaymentAttempt(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="attempts")
    idempotency_key = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    success = models.BooleanField(default=False)
    error_message = models.TextField(blank=True)
    attempted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Attempt for {self.order.order_number} - success={self.success}"
