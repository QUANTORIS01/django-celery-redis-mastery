import uuid

from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.views.decorators.csrf import ensure_csrf_cookie

from .models import Payment, FailedTask
from .tasks import process_payment, retry_failed_payment


def create_payment(request):
    if request.method == "POST":
        amount = request.POST.get("amount", "").strip()
        if not amount:
            return render(request, "payments/form.html", {
                "error": "Amount is required."
            })

        order_number = f"ORD-{uuid.uuid4().hex[:8].upper()}"
        payment = Payment.objects.create(order_number=order_number, amount=amount)
        process_payment.delay(payment.id)
        return redirect("payment_list")

    return render(request, "payments/form.html")


@ensure_csrf_cookie
def payment_list(request):
    payments = Payment.objects.all().order_by("-created_at")[:20]
    failed_tasks = FailedTask.objects.filter(resolved=False)
    return render(request, "payments/dlq_dashboard.html", {
        "payments": payments,
        "failed_tasks": failed_tasks,
    })


def payments_json(request):
    payments = list(
        Payment.objects.all().order_by("-created_at")[:20].values("id", "order_number", "amount", "status")
    )
    failed_tasks = list(
        FailedTask.objects.filter(resolved=False).values("id", "task_name", "payment_id", "exception_type", "exception_message")
    )
    return JsonResponse({"payments": payments, "failed_tasks": failed_tasks})


def retry_task(request, failed_task_id):
    if request.method == "POST":
        retry_failed_payment.delay(failed_task_id)
    return redirect("payment_list")
