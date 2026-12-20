"""API endpoints for chunked upload + status polling."""

import json
import math

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_GET, require_POST

from .models import Video, VideoChunk, VideoQuality
from .services import progress
from .tasks import finalize_upload


@login_required
@require_POST
def api_init(request):
    """Start a new upload session. Returns video_id + chunk_size + total_chunks."""
    try:
        data = json.loads(request.body)
    except (ValueError, TypeError):
        return JsonResponse({"error": "invalid JSON"}, status=400)

    title = (data.get("title") or "").strip()
    description = (data.get("description") or "").strip()
    file_size = int(data.get("file_size") or 0)

    if not title or file_size <= 0:
        return JsonResponse(
            {"error": "title and positive file_size required"}, status=400
        )

    chunk_size = settings.VIDEO_CHUNK_SIZE
    total_chunks = math.ceil(file_size / chunk_size)

    video = Video.objects.create(
        owner=request.user,
        title=title,
        description=description,
        file_size=file_size,
        chunk_size=chunk_size,
        total_chunks=total_chunks,
        status=Video.Status.UPLOADING,
    )
    return JsonResponse(
        {
            "video_id": video.id,
            "chunk_size": chunk_size,
            "total_chunks": total_chunks,
        }
    )


@login_required
@require_POST
def api_chunk(request, video_id: int):
    """Receive one chunk. Idempotent via unique_together."""
    video = get_object_or_404(Video, pk=video_id, owner=request.user)

    if video.status != Video.Status.UPLOADING:
        return JsonResponse({"error": "video not uploading"}, status=400)

    try:
        chunk_index = int(request.POST.get("chunk_index", -1))
    except (TypeError, ValueError):
        return JsonResponse({"error": "invalid chunk_index"}, status=400)

    if chunk_index < 0 or chunk_index >= video.total_chunks:
        return JsonResponse({"error": "chunk_index out of range"}, status=400)

    file = request.FILES.get("file")
    if not file:
        return JsonResponse({"error": "file required"}, status=400)

    chunk, created = VideoChunk.objects.get_or_create(
        video=video,
        chunk_index=chunk_index,
        defaults={"file": file},
    )

    received = video.chunks.count()
    complete = received == video.total_chunks

    if complete:
        finalize_upload.delay(video.id)

    return JsonResponse(
        {
            "chunk_index": chunk_index,
            "received": received,
            "total": video.total_chunks,
            "complete": complete,
            "was_duplicate": not created,
        }
    )


@login_required
@require_GET
def api_status(request, video_id: int):
    """Get current upload/transcode status."""
    video = get_object_or_404(Video, pk=video_id, owner=request.user)

    uploaded = video.chunks.count()
    transcoded = video.qualities.filter(status=VideoQuality.Status.READY).count()
    total_qualities = video.qualities.count()

    return JsonResponse(
        {
            "video_id": video.id,
            "status": video.status,
            "uploaded_chunks": uploaded,
            "total_chunks": video.total_chunks,
            "transcoded_qualities": transcoded,
            "total_qualities": total_qualities,
            "redis_progress": progress.get(video.id),
        }
    )
