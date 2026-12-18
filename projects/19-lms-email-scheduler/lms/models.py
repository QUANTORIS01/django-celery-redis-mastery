"""LMS domain models: courses, enrollments, lessons, reminders."""

from django.contrib.auth.models import User
from django.db import models


class Course(models.Model):
    """A course taught by a teacher."""

    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    description = models.TextField(blank=True)
    instructor = models.ForeignKey(User, on_delete=models.CASCADE, related_name="courses")
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class Enrollment(models.Model):
    """A student enrolled in a course."""

    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name="enrollments")
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="enrollments")
    enrolled_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("student", "course")

    def __str__(self):
        return f"{self.student.username} → {self.course.title}"


class Lesson(models.Model):
    """A lesson inside a course, with a deadline (used for reminders)."""

    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="lessons")
    title = models.CharField(max_length=200)
    deadline_at = models.DateTimeField()
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ["deadline_at"]

    def __str__(self):
        return f"{self.course.title} — {self.title}"


class EmailReminder(models.Model):
    """A scheduled reminder email for a lesson (one per timing)."""

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        DISPATCHED = "dispatched", "Dispatched"
        FINISHED = "finished", "Finished"
        FAILED = "failed", "Failed"

    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="reminders")
    name = models.CharField(max_length=128)
    send_at = models.DateTimeField()
    subject = models.CharField(max_length=200)
    body_template = models.TextField(help_text="Supports: {{student_name}}, {{lesson_title}}, {{course_title}}, {{deadline}}")
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.PENDING)
    dispatched_at = models.DateTimeField(null=True, blank=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["send_at"]

    def __str__(self):
        return f"{self.name} ({self.lesson.title})"


class SentEmail(models.Model):
    """Per-student delivery record (idempotent via unique_together)."""

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        SENT = "sent", "Sent"
        FAILED = "failed", "Failed"

    reminder = models.ForeignKey(EmailReminder, on_delete=models.CASCADE, related_name="sent_emails")
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name="received_emails")
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.PENDING)
    sent_at = models.DateTimeField(null=True, blank=True)
    error = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("reminder", "student")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.reminder_id} → {self.student.username} [{self.status}]"
