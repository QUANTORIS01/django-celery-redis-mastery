"""Celery tasks for the video pipeline."""

import logging
from pathlib import Path

from celery import chord, shared_task
from django.conf import settings
from django.utils import timezone

from .models import Video, VideoQuality
from .services import ffmpeg_runner, lock, progress

logger = logging.getLogger(__name__)


@shared_task
def finalize_upload(video_id: int) -> str:
    """Combine chunks into the original file, then dispatch transcode."""
    # Atomic transition — only one worker wins
    updated = Video.objects.filter(pk=video_id, status=Video.Status.UPLOADING).update(status=Video.Status.TRANSCODING)
    if not updated:
        return f"Video {video_id} not in uploading state"

    try:
        video = Video.objects.get(pk=video_id)
        chunks = video.chunks.order_by("chunk_index")
        if chunks.count() != video.total_chunks:
            raise ValueError(f"Incomplete: {chunks.count()}/{video.total_chunks} chunks")

        originals_dir = Path(settings.MEDIA_ROOT) / "videos" / "originals"
        originals_dir.mkdir(parents=True, exist_ok=True)
        original_path = originals_dir / f"video_{video_id}.mp4"

        with open(original_path, "wb") as out:
            for chunk in chunks:
                with open(chunk.file.path, "rb") as cf:
                    out.write(cf.read())

        video.original_file.name = f"videos/originals/video_{video_id}.mp4"
        video.save(update_fields=["original_file"])

        # Cleanup chunks (deleting rows also deletes files via signal)
        chunks.delete()

        transcode_video.delay(video_id)
        return f"Video {video_id} finalized"
    except Exception:
        # Revert status so user can retry
        Video.objects.filter(pk=video_id).update(status=Video.Status.UPLOADING)
        logger.exception("finalize_upload failed for %s", video_id)
        raise


@shared_task(bind=True)
def transcode_video(self, video_id: int) -> str:
    """Chord: fan out to all qualities, then finalize."""
    try:
        video = Video.objects.get(pk=video_id)
    except Video.DoesNotExist:
        return f"Video {video_id} not found"

    if not lock.acquire(video_id):
        return f"Video {video_id}: transcode already in progress"

    qualities = list(settings.VIDEO_QUALITIES.keys())
    for q in qualities:
        VideoQuality.objects.get_or_create(video=video, quality_label=q)

    progress.start(video_id, total=len(qualities))

    header = [transcode_quality.s(video_id, q) for q in qualities]
    chord(header)(finalize_transcode.s(video_id))

    return f"Dispatched {len(qualities)} qualities for {video_id}"


@shared_task(bind=True, autoretry_for=(Exception,), max_retries=2, retry_backoff=True, acks_late=True)
def transcode_quality(self, video_id: int, quality_label: str) -> str:
    """Transcode one quality."""
    try:
        video = Video.objects.get(pk=video_id)
        quality = VideoQuality.objects.get(video=video, quality_label=quality_label)
    except (Video.DoesNotExist, VideoQuality.DoesNotExist):
        return f"Missing video={video_id} or quality={quality_label}"

    if quality.status == VideoQuality.Status.READY:
        return f"Already transcoded: {quality_label}"

    quality.status = VideoQuality.Status.PROCESSING
    quality.save(update_fields=["status"])

    height = settings.VIDEO_QUALITIES[quality_label]
    input_path = video.original_file.path
    output_dir = Path(settings.MEDIA_ROOT) / "videos" / "qualities"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"video_{video_id}_{quality_label}.mp4"

    try:
        ffmpeg_runner.transcode(input_path, str(output_path), height)
        quality.file.name = f"videos/qualities/video_{video_id}_{quality_label}.mp4"
        quality.status = VideoQuality.Status.READY
        quality.save(update_fields=["file", "status"])
        progress.increment(video_id)
        return f"Transcoded {video_id} to {quality_label}"
    except Exception:
        quality.status = VideoQuality.Status.FAILED
        quality.save(update_fields=["status"])
        raise


@shared_task
def finalize_transcode(results, video_id: int) -> str:
    """Chord callback: mark video as published."""
    try:
        video = Video.objects.get(pk=video_id)
    except Video.DoesNotExist:
        return f"Video {video_id} not found"

    video.status = Video.Status.PUBLISHED
    video.published_at = timezone.now()
    video.save(update_fields=["status", "published_at"])
    progress.finish(video_id)
    lock.release(video_id)

    return f"Video {video_id} published"


def push_failure_to_dlq(task_name: str, task_id: str, exc: Exception) -> None:
    """Append a failed task to the DLQ list."""
    from .services.redis_client import get_redis

    try:
        client = get_redis()
        client.lpush(
            "videos:dlq",
            f"{task_name}|{task_id}|{type(exc).__name__}: {exc}",
        )
        client.ltrim("videos:dlq", 0, 499)
    except Exception:
        logger.exception("Failed to push to DLQ")
