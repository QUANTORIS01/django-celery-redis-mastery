from django.contrib import admin

from .models import Video, VideoChunk, VideoQuality


@admin.register(Video)
class VideoAdmin(admin.ModelAdmin):
    list_display = ("title", "owner", "status", "file_size", "total_chunks", "created_at")
    list_filter = ("status",)
    search_fields = ("title", "owner__username")


@admin.register(VideoChunk)
class VideoChunkAdmin(admin.ModelAdmin):
    list_display = ("video", "chunk_index", "created_at")
    list_filter = ("video",)


@admin.register(VideoQuality)
class VideoQualityAdmin(admin.ModelAdmin):
    list_display = ("video", "quality_label", "status", "created_at")
    list_filter = ("status", "quality_label")
