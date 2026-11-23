import uuid

from celery.result import AsyncResult
from django.http import JsonResponse
from django.shortcuts import render, redirect

from .models import Order
from .tasks import process_payment


def create_order(request):
    if request.method == "POST":
        amount = request.POST.get("amount", "").strip()
        if not amount:
            return render(request, "orders/form.html", {"error": "Amount is required."})

        order_number = f"ORD-{uuid.uuid4().hex[:8].upper()}"
        order = Order.objects.create(order_number=order_number, amount=amount)

        idempotency_key = str(uuid.uuid4())

        task = process_payment.delay(order.order_number, idempotency_key)
        return redirect("order_status", task_id=task.id)

    return render(request, "orders/form.html")


def order_status(request, task_id):
    return render(request, "orders/status.html", {"task_id": task_id})


def task_status_json(request, task_id):
    result = AsyncResult(task_id)
    state = result.state

    payload = {"state": state, "ready": result.ready()}

    if state == "PENDING":
        payload["message"] = "Payment task queued..."
    elif state == "STARTED":
        payload["message"] = "Processing payment..."
    elif state == "RETRY":
        payload["message"] = "Gateway unavailable, retrying..."
    elif state == "SUCCESS":
        payload["message"] = result.result
    elif state == "FAILURE":
        payload["message"] = "Payment failed."
        payload["error"] = str(result.info)
    else:
        payload["message"] = f"State: {state}"

    return JsonResponse(payload)
