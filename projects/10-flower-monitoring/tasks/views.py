from django.http import JsonResponse
from django.shortcuts import render, redirect

from .tasks import process_order, send_email, generate_report


def dashboard(request):
    if request.method == "POST":
        action = request.POST.get("action")

        if action == "order":
            order_id = random_order_id()
            process_order.delay(order_id)
        elif action == "email":
            send_email.delay("customer@example.com")
        elif action == "report":
            generate_report.delay("daily")
        elif action == "bulk":
            for i in range(10):
                process_order.delay(random_order_id())

        return redirect("dashboard")

    return render(request, "tasks/dashboard.html")


def random_order_id():
    import random
    return random.randint(1000, 9999)


def health(request):
    """Simple JSON endpoint for Flower to hit (optional)."""
    return JsonResponse({"status": "ok"})
