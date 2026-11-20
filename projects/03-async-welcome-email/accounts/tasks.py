from celery import shared_task
from django.core.mail import send_mail


@shared_task
def send_welcome_email(user_email: str) -> str:
    """Send a welcome email to a newly registered user."""
    subject = "Welcome to Our Platform!"
    message = f"Hi {user_email}, thanks for joining us!"
    from_email = "noreply@example.com"

    send_mail(
        subject=subject,
        message=message,
        from_email=from_email,
        recipient_list=[user_email],
        fail_silently=False,
    )

    return f"Welcome email sent to {user_email}"
