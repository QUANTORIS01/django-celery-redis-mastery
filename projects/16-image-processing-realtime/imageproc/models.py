from django.db import models


class ImageUpload(models.Model):
    original = models.ImageField(upload_to="uploads/")
    thumbnail = models.ImageField(upload_to="processed/", blank=True, null=True)
    medium = models.ImageField(upload_to="processed/", blank=True, null=True)
    large = models.ImageField(upload_to="processed/", blank=True, null=True)
    task_id = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Image #{self.id}"
