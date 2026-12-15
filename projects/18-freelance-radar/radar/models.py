"""Core data models for the Freelance Radar."""

from django.contrib.auth.models import User
from django.db import models


class Source(models.Model):
    """An external source to scrape posts from."""

    class Kind(models.TextChoices):
        MOCK = "mock", "Mock"
        REMOTIVE = "remotive", "Remotive"
        JOBICY = "jobicy", "Jobicy"
        RSS = "rss", "RSS"

    name = models.CharField(max_length=128)
    slug = models.SlugField(max_length=64, unique=True)
    kind = models.CharField(max_length=16, choices=Kind.choices)
    base_url = models.URLField(blank=True)
    is_active = models.BooleanField(default=True)
    schedule_minutes = models.PositiveIntegerField(default=30)
    last_scraped_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.kind})"


class RawPost(models.Model):
    """A post scraped from an external source."""

    class Status(models.TextChoices):
        NEW = "new", "New"
        PROCESSED = "processed", "Processed"
        REJECTED = "rejected", "Rejected"

    source = models.ForeignKey(Source, on_delete=models.CASCADE, related_name="posts")
    external_id = models.CharField(max_length=128)
    title = models.CharField(max_length=256)
    description = models.TextField(blank=True)
    url = models.URLField()
    budget = models.CharField(max_length=64, blank=True)
    posted_at = models.DateTimeField(null=True, blank=True)
    raw_json = models.JSONField(default=dict, blank=True)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.NEW)
    skills_required = models.ManyToManyField("accounts.Skill", related_name="posts", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("source", "external_id")
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["status", "-created_at"])]

    def __str__(self):
        return f"[{self.source.slug}] {self.title[:60]}"


class Match(models.Model):
    """A match between a user and a post, with a score 0-100."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="matches")
    post = models.ForeignKey(RawPost, on_delete=models.CASCADE, related_name="matches")
    score = models.PositiveSmallIntegerField()
    reasons = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "post")
        ordering = ["-score", "-created_at"]
        indexes = [models.Index(fields=["user", "-score"])]

    def __str__(self):
        return f"{self.user.username} -> {self.post_id} ({self.score}%)"
