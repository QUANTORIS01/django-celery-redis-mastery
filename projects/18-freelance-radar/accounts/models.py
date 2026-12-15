"""User profiles and skills."""

from django.contrib.auth.models import User
from django.db import models


class Skill(models.Model):
    """A single skill (e.g. Python, Django, React)."""

    name = models.CharField(max_length=64, unique=True)
    slug = models.SlugField(max_length=64, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class UserProfile(models.Model):
    """Extra information attached to a Django user."""

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    skills = models.ManyToManyField(Skill, related_name="profiles", blank=True)
    min_score = models.PositiveSmallIntegerField(default=40, help_text="Minimum match score (0-100) to show a post to this user.")

    def __str__(self):
        return f"Profile of {self.user.username}"
