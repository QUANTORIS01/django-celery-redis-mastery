"""Celery tasks for the LMS reminder pipeline."""

import logging

from celery import chord, shared_task
from django.core.mail import send_mail
from django.utils import timezone

from .models import EmailReminder, SentEmail
from .services import lock, rate_limit, stats

logger = logging.getLogger(__name__)


def _render_template(text: str, student, reminder: EmailReminder) -> str:
    """Replace placeholders in a reminder text with per-student values."""
    return (
        text.replace("{{student_name}}", student.get_full_name() or student.username)
            .replace("{{lesson_title}}", reminder.lesson.title)
            .replace("{{course_title}}", reminder.lesson.course.title)
            .replace("{{deadline}}", reminder.lesson.deadline_at.strftime("%Y-%m-%d %H:%M"))
    )


@shared_task
def dispatch_due_reminders() -> str:
    """Beat calls this every minute. Finds due reminders and dispatches them."""
    now = timezone.now()
    due = EmailReminder.objects.filter(status=EmailReminder.Status.PENDING, send_at__lte=now)

    count = 0
    for reminder in due:
        if not lock.acquire(f"reminder:{reminder.id}"):
            continue
        reminder.status = EmailReminder.Status.DISPATCHED
        reminder.dispatched_at = now
        reminder.save(update_fields=["status", "dispatched_at"])
        dispatch_reminder.delay(reminder.id)
        count += 1

    return f"Dispatched {count} due reminder(s)"


@shared_task(bind=True)
def dispatch_reminder(self, reminder_id: int) -> str:
    """Chord: fan out to every enrolled student, then finalize."""
    from django.contrib.auth.models import User

    try:
        reminder = EmailReminder.objects.select_related("lesson__course").get(pk=reminder_id)
    except EmailReminder.DoesNotExist:
        return f"Reminder {reminder_id} not found"

    students = list(User.objects.filter(enrollments__course=reminder.lesson.course).distinct())

    if not students:
        reminder.status = EmailReminder.Status.FINISHED
        reminder.finished_at = timezone.now()
        reminder.save(update_fields=["status", "finished_at"])
        return f"No students for reminder {reminder_id}"

    stats.start(reminder_id, total=len(students))

    header = [send_email_to_student.s(reminder_id, s.id) for s in students]
    chord(header)(finalize_reminder.s(reminder_id))

    return f"Dispatched reminder {reminder_id} to {len(students)} students"


@shared_task
def finalize_reminder(results, reminder_id: int) -> str:
    """Chord callback. Mark reminder as FINISHED."""
    try:
        reminder = EmailReminder.objects.get(pk=reminder_id)
    except EmailReminder.DoesNotExist:
        return f"Reminder {reminder_id} not found"

    reminder.status = EmailReminder.Status.FINISHED
    reminder.finished_at = timezone.now()
    reminder.save(update_fields=["status", "finished_at"])
    stats.finish(reminder_id)

    return f"Reminder {reminder_id} finished"


@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3, retry_backoff=True, acks_late=True)
def send_email_to_student(self, reminder_id: int, student_id: int) -> str:
    """Send one email to one student (idempotent, rate-limited, personalized)."""
    from django.contrib.auth.models import User

    if not rate_limit.allow_request("email"):
        raise Exception("Rate limit hit — will retry")

    try:
        reminder = EmailReminder.objects.select_related("lesson__course").get(pk=reminder_id)
        student = User.objects.get(pk=student_id)
    except (EmailReminder.DoesNotExist, User.DoesNotExist):
        return f"Missing reminder={reminder_id} or student={student_id}"

    sent_email, _ = SentEmail.objects.get_or_create(
        reminder=reminder,
        student=student,
        defaults={"status": SentEmail.Status.PENDING},
    )

    if sent_email.status == SentEmail.Status.SENT:
        return f"Already sent to {student.email}"

    body = _render_template(reminder.body_template, student, reminder)
    subject = _render_template(reminder.subject, student, reminder)

    try:
        send_mail(
            subject=subject,
            message=body,
            from_email=None,
            recipient_list=[student.email],
            fail_silently=False,
        )
        sent_email.status = SentEmail.Status.SENT
        sent_email.sent_at = timezone.now()
        sent_email.save(update_fields=["status", "sent_at"])
        stats.increment(reminder_id, "sent")
        return f"Sent to {student.email}"
    except Exception as exc:
        sent_email.status = SentEmail.Status.FAILED
        sent_email.error = str(exc)[:500]
        sent_email.save(update_fields=["status", "error"])
        stats.increment(reminder_id, "failed")
        raise


def push_failure_to_dlq(task_name: str, task_id: str, exc: Exception) -> None:
    """Append a failed task to the DLQ list."""
    from .services.redis_client import get_redis

    try:
        client = get_redis()
        client.lpush("lms:dlq", f"{task_name}|{task_id}|{type(exc).__name__}: {exc}")
        client.ltrim("lms:dlq", 0, 499)
    except Exception:
        logger.exception("Failed to push to DLQ")
