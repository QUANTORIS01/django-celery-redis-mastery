"""JSON API for polling report status."""

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_GET

from .models import ReportRequest
from .services import progress


@login_required
@require_GET
def api_status(request, request_id: int):
    report_request = get_object_or_404(ReportRequest, pk=request_id, user=request.user)

    download_url = None
    if report_request.status == ReportRequest.Status.READY:
        download_url = f"/requests/{report_request.id}/download/"

    return JsonResponse(
        {
            "status": report_request.status,
            "progress": progress.get(report_request.id),
            "download_url": download_url,
            "error": report_request.error if report_request.status == "failed" else None,
        }
    )
