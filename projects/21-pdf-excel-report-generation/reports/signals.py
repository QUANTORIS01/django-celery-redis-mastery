"""Cleanup files on delete + DLQ for failed tasks."""

from celery.signals import task_failure
from django.db.models.signals import post_delete
from django.dispatch import receiver

from .models import GeneratedReport


@receiver(post_delete, sender=GeneratedReport)
def delete_report_file(sender, instance, **kwargs):
    if instance.file:
        try:
            instance.file.delete(save=False)
        except Exception:
            pass


@task_failure.connect
def on_task_failure(sender=None, task_id=None, exception=None, **kwargs):
    if sender is None or exception is None:
        return
    from .tasks import push_failure_to_dlq
    push_failure_to_dlq(sender.name, task_id or "", exception)
