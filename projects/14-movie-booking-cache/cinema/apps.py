from django.apps import AppConfig


class CinemaConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "cinema"

    def ready(self):
        from . import listeners
        listeners.start_in_thread()
