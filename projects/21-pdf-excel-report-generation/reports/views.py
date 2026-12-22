"""UI views: dashboard, create, detail, download."""

from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ReportRequestForm
from .models import GeneratedReport, ReportRequest
from .tasks import process_report_request


@login_required
def dashboard(request):
    requests = ReportRequest.objects.filter(user=request.user).select_related("report")
    return render(request, "reports/dashboard.html", {"requests": requests})


@login_required
def create(request):
    if request.method == "POST":
        form = ReportRequestForm(request.POST)
        if form.is_valid():
            report_request = form.save(commit=False)
            report_request.user = request.user
            report_request.save()
            process_report_request.delay(report_request.id)
            return redirect("reports:detail", request_id=report_request.id)
    else:
        form = ReportRequestForm()
    return render(request, "reports/create.html", {"form": form})


@login_required
def detail(request, request_id):
    report_request = get_object_or_404(ReportRequest, pk=request_id, user=request.user)
    return render(
        request,
        "reports/detail.html",
        {"report_request": report_request},
    )


@login_required
def download(request, request_id):
    report = get_object_or_404(
        GeneratedReport,
        request_id=request_id,
        request__user=request.user,
    )
    try:
        file_handle = open(report.file.path, "rb")
    except FileNotFoundError:
        raise Http404("File not found on disk")
    return FileResponse(
        file_handle,
        as_attachment=True,
        filename=report.filename,
    )
