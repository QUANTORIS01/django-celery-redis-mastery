from django.shortcuts import render, redirect

from .models import Sale
from .tasks import generate_daily_report


def dashboard(request):
    if request.method == "POST":
        product = request.POST.get("product_name", "").strip()
        amount = request.POST.get("amount", "").strip()

        if product and amount:
            Sale.objects.create(product_name=product, amount=amount)
            return redirect("dashboard")

    sales = Sale.objects.all().order_by("-sold_at")
    return render(request, "sales/dashboard.html", {"sales": sales})


def trigger_report(request):
    """Generate the report manually (for testing)"""
    if request.method == "POST":
        generate_daily_report.delay()
        return redirect("dashboard")
    return redirect("dashboard")
