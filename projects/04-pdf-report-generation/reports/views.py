import os

from celery.result import AsyncResult
from django.conf import settings
from django.http import JsonResponse, FileResponse, Http404
from django.shortcuts import render, redirect

from .tasks import generate_sales_report


def request_report(request):
    if request.method == "POST":
        start_date = request.POST.get("start_date", "").strip()
        end_date = request.POST.get("end_date", "").strip()
        simulate_failure = request.POST.get("simulate_failure") == "on"

        if not start_date or not end_date:
            return render(request, "reports/form.html", {
                "error": "Both dates are required."
            })

        task = generate_sales_report.delay(
            start_date, end_date, simulate_failure=simulate_failure
        )
        return redirect("report_status", task_id=task.id)

    return render(request, "reports/form.html")


def report_status(request, task_id):
    return render(request, "reports/status.html", {"task_id": task_id})


def task_status_json(request, task_id):
    result = AsyncResult(task_id)
    state = result.state

    payload = {"state": state, "ready": result.ready()}

    if state == "PENDING":
        payload["message"] = "Waiting in the queue..."
    elif state == "STARTED":
        payload["message"] = "Processing..."
    elif state == "RETRY":
        payload["message"] = "Failed once, retrying..."
    elif state == "SUCCESS":
        payload["message"] = "Done!"
        payload["result"] = result.result
    elif state == "FAILURE":
        payload["message"] = "Failed."
        payload["error"] = str(result.info)
    else:
        payload["message"] = f"State: {state}"

    return JsonResponse(payload)


def download_report(request, filename):
    filepath = os.path.join(settings.MEDIA_ROOT, "reports", filename)
    if not os.path.exists(filepath):
        raise Http404("Report not found")
    return FileResponse(open(filepath, "rb"), as_attachment=True, filename=filename)
