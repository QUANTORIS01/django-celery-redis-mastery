from django.http import JsonResponse
from django.shortcuts import render, redirect

from .models import Doctor, Event, Notification
from .tasks import dispatch_event


def dashboard(request):
    doctors = Doctor.objects.prefetch_related("preferences").all()
    events = Event.objects.select_related("doctor").all()[:20]
    notifications = (Notification.objects.select_related("event", "event__doctor").all()[:30])

    return render(request, "notify/dashboard.html", {
        "doctors": doctors,
        "events": events,
        "notifications": notifications,
    })


def create_event(request):
    if request.method != "POST":
        return redirect("dashboard")

    event_type = request.POST.get("event_type")
    doctor_id = request.POST.get("doctor_id")
    patient_id = request.POST.get("patient_id", "").strip() or "unknown"
    message = request.POST.get("message", "").strip()

    if not (event_type and doctor_id and message):
        return redirect("dashboard")

    event = Event.objects.create(
        event_type=event_type,
        doctor_id=doctor_id,
        patient_id=patient_id,
        message=message,
    )
    dispatch_event.delay(event.id)
    return redirect("dashboard")


def events_json(request):
    events = list(Event.objects.values(
        "id", "event_type", "doctor__name", "patient_id",
        "message", "dispatched", "created_at",
    )[:20])
    notifications = list(
        Notification.objects.select_related("event").values(
            "id", "event_id", "event__event_type", "channel",
            "status", "sent_at", "error",
        )[:30]
    )
    return JsonResponse({"events": events, "notifications": notifications})
