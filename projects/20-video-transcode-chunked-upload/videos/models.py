"""Video pipeline models: Video, VideoChunk, VideoQuality."""

from django.contrib.auth.models import User
from django.db import models


class Video(models.Model):
    """A video being uploaded and transcoded."""

    class Status(models.TextChoices):
        UPLOADING = "uploading", "Uploading"
        TRANSCODING = "transcoding", "Transcoding"
        PUBLISHED = "published", "Published"
        FAILED = "failed", "Failed"

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name="videos")
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.UPLOADING)
    file_size = models.BigIntegerField(default=0)
    chunk_size = models.PositiveIntegerField(default=0)
    total_chunks = models.PositiveIntegerField(default=0)
    original_file = models.FileField(upload_to="videos/originals/", blank=True)
    published_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.title} ({self.status})"


class VideoChunk(models.Model):
    """A single uploaded chunk of a video."""

    video = models.ForeignKey(Video, on_delete=models.CASCADE, related_name="chunks")
    chunk_index = models.PositiveIntegerField()
    file = models.FileField(upload_to="videos/chunks/")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("video", "chunk_index")
        ordering = ["chunk_index"]

    def __str__(self):
        return f"Chunk {self.chunk_index} of video {self.video_id}"


class VideoQuality(models.Model):
    """One transcoded quality variant of a video."""

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        PROCESSING = "processing", "Processing"
        READY = "ready", "Ready"
        FAILED = "failed", "Failed"

    video = models.ForeignKey(Video, on_delete=models.CASCADE, related_name="qualities")
    quality_label = models.CharField(max_length=16)
    file = models.FileField(upload_to="videos/qualities/", blank=True)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("video", "quality_label")
        ordering = ["quality_label"]

    def __str__(self):
        return f"{self.video_id} @ {self.quality_label} ({self.status})"
