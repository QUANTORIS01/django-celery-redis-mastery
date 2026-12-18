"""Celery signal handlers → DLQ."""

from celery.signals import task_failure

from .tasks import push_failure_to_dlq


@task_failure.connect
def on_task_failure(sender=None, task_id=None, exception=None, **kwargs):
    if sender is None or exception is None:
        return
    push_failure_to_dlq(sender.name, task_id or "", exception)
