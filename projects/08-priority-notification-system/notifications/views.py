from celery.result import AsyncResult
from django.http import JsonResponse
from django.shortcuts import render, redirect

from .models import Notification
from .tasks import send_security_alert, send_transactional, send_marketing


def dashboard(request):
    if request.method == "POST":
        action = request.POST.get("action")

        if action == "security":
            notif = Notification.objects.create(
                notification_type=Notification.Type.SECURITY,
                user_id=1,
                message="Suspicious login detected",
            )
            send_security_alert.delay(notif.id)

        elif action == "transactional":
            notif = Notification.objects.create(
                notification_type=Notification.Type.TRANSACTIONAL,
                user_id=1,
                message="Your order #1234 is confirmed",
            )
            send_transactional.delay(notif.id)

        elif action == "marketing":
            for i in range(5):
                notif = Notification.objects.create(
                    notification_type=Notification.Type.MARKETING,
                    user_id=i + 1,
                    message=f"Special offer #{i + 1}",
                )
                send_marketing.apply_async(args=[notif.id], expires=3600)

        return redirect("dashboard")

    notifications = Notification.objects.all().order_by("-created_at")[:20]
    return render(request, "notifications/dashboard.html", {"notifications": notifications})


def notifications_json(request):
    notifications = list(
        Notification.objects.all().order_by("-created_at")[:20].values("id", "notification_type", "user_id", "status", "created_at")
    )
    return JsonResponse({"notifications": notifications})
