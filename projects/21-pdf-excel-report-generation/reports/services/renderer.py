"""Data collection + PDF/Excel/ZIP rendering."""

import zipfile
from datetime import datetime
from pathlib import Path

from django.conf import settings
from django.db.models import Count, Sum

from reports.models import ReportRequest
from sales.models import Order


def collect(request: ReportRequest) -> dict:
    """Collect data from the DB based on the request type."""
    orders = Order.objects.filter(
        created_at__date__gte=request.date_from,
        created_at__date__lte=request.date_to,
    )

    if request.report_type == ReportRequest.ReportType.SALES:
        return _collect_sales(orders, request)
    elif request.report_type == ReportRequest.ReportType.CUSTOMERS:
        return _collect_customers(orders, request)
    elif request.report_type == ReportRequest.ReportType.INVENTORY:
        return _collect_inventory(orders, request)
    else:
        raise ValueError(f"Unknown report type: {request.report_type}")


def _collect_sales(orders, request):
    columns = ["Date", "Customer", "Product", "Qty", "Unit Price", "Total", "Status"]
    rows = [
        [
            o.created_at.strftime("%Y-%m-%d"),
            o.customer_name,
            o.product_name,
            str(o.quantity),
            str(o.unit_price),
            str(o.total),
            o.status,
        ]
        for o in orders[:500]
    ]
    title = f"Sales Report ({request.date_from} to {request.date_to})"
    return {"title": title, "columns": columns, "rows": rows}


def _collect_customers(orders, request):
    columns = ["Customer", "Email", "Orders", "Total Spent"]
    agg = (
        orders.values("customer_name", "customer_email")
        .annotate(order_count=Count("id"), total_spent=Sum("total"))
        .order_by("-total_spent")
    )
    rows = [
        [a["customer_name"], a["customer_email"], str(a["order_count"]), str(a["total_spent"] or 0)]
        for a in agg
    ]
    title = f"Customers Report ({request.date_from} to {request.date_to})"
    return {"title": title, "columns": columns, "rows": rows}


def _collect_inventory(orders, request):
    columns = ["Product", "Units Sold", "Revenue"]
    agg = (
        orders.values("product_name")
        .annotate(units=Sum("quantity"), revenue=Sum("total"))
        .order_by("-units")
    )
    rows = [
        [a["product_name"], str(a["units"]), str(a["revenue"] or 0)]
        for a in agg
    ]
    title = f"Inventory Report ({request.date_from} to {request.date_to})"
    return {"title": title, "columns": columns, "rows": rows}


def render(request: ReportRequest, data: dict) -> tuple[str, str]:
    """Render to PDF, Excel, or ZIP (both). Returns (temp_path, filename)."""
    tmp_dir = Path(settings.MEDIA_ROOT) / "reports" / "tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    if request.format == ReportRequest.Format.PDF:
        path = tmp_dir / f"report_{request.id}.pdf"
        _render_pdf(data, str(path))
        return str(path), f"{request.report_type}_{request.id}.pdf"

    if request.format == ReportRequest.Format.EXCEL:
        path = tmp_dir / f"report_{request.id}.xlsx"
        _render_excel(data, str(path))
        return str(path), f"{request.report_type}_{request.id}.xlsx"

    if request.format == ReportRequest.Format.BOTH:
        pdf_path = tmp_dir / f"report_{request.id}.pdf"
        xlsx_path = tmp_dir / f"report_{request.id}.xlsx"
        zip_path = tmp_dir / f"report_{request.id}.zip"
        _render_pdf(data, str(pdf_path))
        _render_excel(data, str(xlsx_path))
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.write(pdf_path, arcname=f"{request.report_type}_{request.id}.pdf")
            zf.write(xlsx_path, arcname=f"{request.report_type}_{request.id}.xlsx")
        pdf_path.unlink()
        xlsx_path.unlink()
        return str(zip_path), f"{request.report_type}_{request.id}.zip"

    raise ValueError(f"Unknown format: {request.format}")


def _render_pdf(data: dict, output_path: str) -> None:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    doc = SimpleDocTemplate(output_path, pagesize=A4)
    styles = getSampleStyleSheet()
    elements = [
        Paragraph(data["title"], styles["Title"]),
        Spacer(1, 12),
    ]
    table_data = [data["columns"]] + data["rows"]
    table = Table(table_data)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f2330")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("ALIGN", (0, 0), (-1, -1), "LEFT"),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#cccccc")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ]
        )
    )
    elements.append(table)
    doc.build(elements)


def _render_excel(data: dict, output_path: str) -> None:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill

    wb = Workbook()
    ws = wb.active
    ws.title = data["title"][:31]

    ws.append(data["columns"])
    for row in data["rows"]:
        ws.append(row)

    header_fill = PatternFill("solid", fgColor="1F2330")
    header_font = Font(bold=True, color="FFFFFF")
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="left")

    for column in ws.columns:
        max_len = max(len(str(cell.value or "")) for cell in column)
        ws.column_dimensions[column[0].column_letter].width = min(max_len + 2, 50)

    wb.save(output_path)
