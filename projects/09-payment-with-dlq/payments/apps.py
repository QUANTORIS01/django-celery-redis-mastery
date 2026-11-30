from django.apps import AppConfig


class PaymentsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "payments"

    def ready(self):
        # Importing tasks registers the `task_failure` signal handler.
        from . import tasks  # noqa: F401

