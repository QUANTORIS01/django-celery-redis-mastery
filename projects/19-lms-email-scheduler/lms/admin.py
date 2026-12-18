from django.contrib import admin, messages
from django.utils import timezone

from .models import Course, EmailReminder, Enrollment, Lesson, SentEmail


@admin.action(description="Dispatch reminder now")
def dispatch_reminder_now(modeladmin, request, queryset):
    """Mark selected pending reminders as DISPATCHED and enqueue their tasks."""
    from .tasks import dispatch_reminder

    count = 0
    for reminder in queryset.filter(status=EmailReminder.Status.PENDING):
        reminder.status = EmailReminder.Status.DISPATCHED
        reminder.dispatched_at = timezone.now()
        reminder.save(update_fields=["status", "dispatched_at"])
        dispatch_reminder.delay(reminder.id)
        count += 1
    messages.success(request, f"Dispatched {count} reminder(s).")


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("title", "instructor", "is_published", "created_at")
    list_filter = ("is_published",)
    search_fields = ("title", "instructor__username")
    prepopulated_fields = {"slug": ("title",)}


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ("student", "course", "enrolled_at")
    list_filter = ("course",)
    search_fields = ("student__username", "course__title")


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ("title", "course", "deadline_at", "is_published")
    list_filter = ("is_published", "course")
    search_fields = ("title",)


@admin.register(EmailReminder)
class EmailReminderAdmin(admin.ModelAdmin):
    list_display = ("name", "lesson", "send_at", "status", "dispatched_at")
    list_filter = ("status",)
    search_fields = ("name", "lesson__title")
    actions = [dispatch_reminder_now]


@admin.register(SentEmail)
class SentEmailAdmin(admin.ModelAdmin):
    list_display = ("reminder", "student", "status", "sent_at")
    list_filter = ("status", "reminder")
    search_fields = ("student__username",)
