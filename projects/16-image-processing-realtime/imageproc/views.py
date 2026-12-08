import json

import redis
from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404

from .forms import ImageUploadForm
from .models import ImageUpload
from .tasks import process_image


def _redis():
    return redis.Redis(
        host="localhost",
        port=6379,
        db=settings.PROGRESS_REDIS_DB,
        decode_responses=True,
    )


def upload(request):
    if request.method == "POST":
        form = ImageUploadForm(request.POST, request.FILES)
        if form.is_valid():
            obj = form.save()
            task = process_image.delay(obj.id)
            obj.task_id = task.id
            obj.save(update_fields=["task_id"])
            return redirect("progress", image_id=obj.id)
    else:
        form = ImageUploadForm()

    return render(request, "imageproc/upload.html", {"form": form})


def progress(request, image_id):
    image_obj = get_object_or_404(ImageUpload, id=image_id)
    return render(request, "imageproc/progress.html", {"image_obj": image_obj})


def progress_json(request, image_id):
    image_obj = get_object_or_404(ImageUpload, id=image_id)
    if not image_obj.task_id:
        return JsonResponse({"percent": 0, "message": "Not started"})

    r = _redis()
    data = r.hgetall(f"progress:{image_obj.task_id}")
    if not data:
        return JsonResponse({"percent": 0, "message": "Queued"})

    return JsonResponse({
        "percent": int(data.get("percent", 0)),
        "message": data.get("message", ""),
        "done": int(data.get("percent", 0)) >= 100,
    })
