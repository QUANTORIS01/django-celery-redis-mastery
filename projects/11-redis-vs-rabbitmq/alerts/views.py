import time

from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import render, redirect

from .models import Alert
from .tasks import (
    deliver_critical_alert,
    deliver_warning_alert,
    deliver_info_alert,
)


def dashboard(request):
    if request.method == "POST":
        severity = request.POST.get("severity", "info")
        source = request.POST.get("source", "unknown")
        message = request.POST.get("message", "").strip()

        if message:
            alert = Alert.objects.create(
                severity=severity, source=source, message=message
            )
            if severity == Alert.Severity.CRITICAL:
                deliver_critical_alert.delay(alert.id)
            elif severity == Alert.Severity.WARNING:
                deliver_warning_alert.delay(alert.id)
            else:
                deliver_info_alert.delay(alert.id)

        return redirect("dashboard")

    alerts = Alert.objects.all()[:20]
    return render(request, "alerts/dashboard.html", {"alerts": alerts})


def benchmark(request):
    """Send 20 info alerts and measure the time it takes to enqueue them."""
    start = time.perf_counter()

    for i in range(20):
        alert = Alert.objects.create(
            severity=Alert.Severity.INFO,
            source="benchmark",
            message=f"Benchmark alert #{i+1}",
        )
        deliver_info_alert.delay(alert.id)

    elapsed = time.perf_counter() - start

    return JsonResponse({
        "alerts_sent": 20,
        "elapsed_seconds": round(elapsed, 4),
        "broker": settings.CELERY_BROKER_URL,
    })
