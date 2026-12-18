"""Role-based user profile."""

from django.contrib.auth.models import User
from django.db import models


class UserProfile(models.Model):
    """Attach a role to every Django user."""

    class Role(models.TextChoices):
        ADMIN = "admin", "Admin"
        TEACHER = "teacher", "Teacher"
        STUDENT = "student", "Student"

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(max_length=16, choices=Role.choices, default=Role.STUDENT)

    def __str__(self):
        return f"{self.user.username} ({self.role})"
