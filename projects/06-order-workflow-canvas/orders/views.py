import uuid

from celery.result import AsyncResult
from django.http import JsonResponse
from django.shortcuts import render, redirect

from .models import Order, WorkflowLog
from .tasks import build_order_workflow


def create_order(request):
    if request.method == "POST":
        email = request.POST.get("email", "").strip()
        amount = request.POST.get("amount", "0").strip()

        if not email:
            return render(request, "orders/form.html", {"error": "Email is required."})

        order_number = f"ORD-{uuid.uuid4().hex[:8].upper()}"
        order = Order.objects.create(
            order_number=order_number,
            customer_email=email,
            amount=amount,
            status=Order.Status.PROCESSING,
        )

        product_ids = [101, 102, 103]
        workflow = build_order_workflow(order.id, product_ids)
        result = workflow.apply_async()

        Order.objects.filter(id=order.id).update(workflow_id=result.id)
        return redirect("order_status", order_id=order.id)

    return render(request, "orders/form.html")


def order_status(request, order_id):
    return render(request, "orders/status.html", {"order_id": order_id})


def order_status_json(request, order_id):
    try:
        order = Order.objects.get(id=order_id)
    except Order.DoesNotExist:
        return JsonResponse({"error": "Order not found"}, status=404)

    logs = list(order.logs.values("step", "status", "message", "created_at"))
    payload = {
        "status": order.status,
        "workflow_id": order.workflow_id,
        "logs": logs,
    }
    return JsonResponse(payload)
