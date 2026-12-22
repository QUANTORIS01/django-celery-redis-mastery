"""Report generation models."""

from django.contrib.auth.models import User
from django.db import models


class ReportRequest(models.Model):
    """A user's request for a report."""

    class ReportType(models.TextChoices):
        SALES = "sales", "Sales"
        CUSTOMERS = "customers", "Customers"
        INVENTORY = "inventory", "Inventory"

    class Format(models.TextChoices):
        PDF = "pdf", "PDF"
        EXCEL = "excel", "Excel"
        BOTH = "both", "PDF + Excel (ZIP)"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        PROCESSING = "processing", "Processing"
        READY = "ready", "Ready"
        FAILED = "failed", "Failed"

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="report_requests")
    report_type = models.CharField(max_length=16, choices=ReportType.choices)
    format = models.CharField(max_length=16, choices=Format.choices)
    date_from = models.DateField()
    date_to = models.DateField()
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.PENDING)
    error = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Request #{self.id} ({self.report_type}, {self.format})"


class GeneratedReport(models.Model):
    """A generated report file for a completed request."""

    request = models.OneToOneField(ReportRequest, on_delete=models.CASCADE, related_name="report")
    file = models.FileField(upload_to="reports/")
    filename = models.CharField(max_length=255)
    file_size = models.BigIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.filename} ({self.file_size} bytes)"
