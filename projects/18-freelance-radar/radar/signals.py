"""Celery signal handlers."""

from celery.signals import task_failure

from .tasks import push_failure_to_dlq


@task_failure.connect
def on_task_failure(sender=None, task_id=None, exception=None, **kwargs):
    """Mirror every failed Celery task into a Redis Dead-Letter Queue."""
    if sender is None or exception is None:
        return
    push_failure_to_dlq(sender.name, task_id or "", exception)
