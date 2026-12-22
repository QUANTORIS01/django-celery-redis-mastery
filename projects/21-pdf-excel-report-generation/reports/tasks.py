"""Celery tasks for the report pipeline."""

import logging
import os
from datetime import timedelta

from celery import shared_task
from django.conf import settings
from django.core.files.base import ContentFile
from django.utils import timezone

from .models import GeneratedReport, ReportRequest
from .services import lock, progress, renderer

logger = logging.getLogger(__name__)


@shared_task(bind=True, acks_late=True)
def process_report_request(self, request_id: int) -> str:
    """Collect data, render file, save, mark ready."""
    if not lock.acquire(request_id):
        return f"Report {request_id}: already processing"

    try:
        updated = ReportRequest.objects.filter(
            pk=request_id, status=ReportRequest.Status.PENDING
        ).update(status=ReportRequest.Status.PROCESSING)
        if not updated:
            return f"Report {request_id}: not pending"

        request = ReportRequest.objects.get(pk=request_id)
        progress.start(request_id)

        progress.update(request_id, 20, "Collecting data...")
        data = renderer.collect(request)

        progress.update(request_id, 60, "Rendering file...")
        output_path, filename = renderer.render(request, data)

        progress.update(request_id, 90, "Saving file...")
        with open(output_path, "rb") as f:
            content = ContentFile(f.read())

        try:
            os.remove(output_path)
        except OSError:
            pass

        generated = GeneratedReport(
            request=request,
            filename=filename,
            file_size=len(content),
        )
        generated.file.save(filename, content, save=True)

        request.status = ReportRequest.Status.READY
        request.finished_at = timezone.now()
        request.save(update_fields=["status", "finished_at"])

        progress.finish(request_id)
        return f"Report {request_id} ready: {filename}"

    except Exception as exc:
        ReportRequest.objects.filter(pk=request_id).update(
            status=ReportRequest.Status.FAILED,
            error=str(exc)[:500],
        )
        raise
    finally:
        lock.release(request_id)


@shared_task
def cleanup_old_reports() -> str:
    """Delete report files older than REPORT_CLEANUP_DAYS."""
    cutoff = timezone.now() - timedelta(days=settings.REPORT_CLEANUP_DAYS)
    old = GeneratedReport.objects.filter(created_at__lt=cutoff)
    count = old.count()
    for report in old:
        if report.file:
            try:
                report.file.delete(save=False)
            except Exception:
                pass
    old.delete()
    return f"Cleaned up {count} old reports"


def push_failure_to_dlq(task_name: str, task_id: str, exc: Exception) -> None:
    """Push failed tasks to the DLQ."""
    from .services.redis_client import get_redis

    try:
        client = get_redis()
        client.lpush(
            "reports:dlq",
            f"{task_name}|{task_id}|{type(exc).__name__}: {exc}",
        )
        client.ltrim("reports:dlq", 0, 499)
    except Exception:
        logger.exception("Failed to push to DLQ")
