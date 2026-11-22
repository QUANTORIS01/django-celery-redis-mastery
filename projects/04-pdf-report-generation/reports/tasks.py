import os
import time
from datetime import datetime

from celery import shared_task
from django.conf import settings
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


@shared_task(bind=True, autoretry_for=(Exception,), retry_backoff=True, retry_backoff_max=10, max_retries=3)
def generate_sales_report(self, start_date_str, end_date_str, simulate_failure=False):
    attempt = self.request.retries + 1
    print(f"[Attempt {attempt}] Generating report: {start_date_str} to {end_date_str}")

    if simulate_failure and self.request.retries < 2:
        print(f"[Attempt {attempt}] Simulated failure - will retry")
        raise Exception(f"Simulated disk full on attempt {attempt}")

    time.sleep(3)

    reports_dir = os.path.join(settings.MEDIA_ROOT, "reports")
    os.makedirs(reports_dir, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"sales_report_{timestamp}.pdf"
    filepath = os.path.join(reports_dir, filename)

    c = canvas.Canvas(filepath, pagesize=A4)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, 800, "Sales Report")
    c.setFont("Helvetica", 12)
    c.drawString(50, 770, f"Period: {start_date_str} to {end_date_str}")
    c.drawString(50, 750, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    c.drawString(50, 700, "Product performance:")
    c.drawString(50, 680, "  - Product A: $1000")
    c.drawString(50, 660, "  - Product B: $2500")
    c.drawString(50, 640, "  - Product C: $750")
    c.drawString(50, 600, "Total sales: $4250")
    c.save()

    return {
        "filename": filename,
        "size_bytes": os.path.getsize(filepath),
    }
