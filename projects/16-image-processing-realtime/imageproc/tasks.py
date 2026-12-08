import os

import redis
from celery import shared_task
from django.conf import settings
from PIL import Image, ImageDraw, ImageFont


def _redis():
    return redis.Redis(
        host="localhost",
        port=6379,
        db=settings.PROGRESS_REDIS_DB,
        decode_responses=True,
    )


def _set_progress(task_id, percent, message):
    r = _redis()
    r.hset(
        f"progress:{task_id}",
        mapping={"percent": percent, "message": message},
    )
    r.expire(f"progress:{task_id}", 3600)


@shared_task(bind=True)
def process_image(self, image_id):
    from .models import ImageUpload

    task_id = self.request.id
    _set_progress(task_id, 5, "Starting...")

    image_obj = ImageUpload.objects.get(id=image_id)
    original_path = image_obj.original.path

    img = Image.open(original_path)
    _set_progress(task_id, 15, "Loading original image...")

    sizes = {
        "thumbnail": (150, 150),
        "medium": (600, 600),
        "large": (1200, 1200),
    }

    total_steps = len(sizes) + 1
    step = 0

    for field_name, size in sizes.items():
        step += 1
        _set_progress(
            task_id,
            int(15 + (step / total_steps) * 70),
            f"Resizing to {field_name}...",
        )

        resized = img.copy()
        resized.thumbnail(size, Image.LANCZOS)

        out_name = f"{field_name}_{image_id}.jpg"
        out_path = os.path.join(settings.MEDIA_ROOT, "processed", out_name)
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        resized.convert("RGB").save(out_path, "JPEG", quality=85)

        setattr(image_obj, field_name, f"processed/{out_name}")
        image_obj.save(update_fields=[field_name])

    _set_progress(task_id, 90, "Adding watermark...")

    watermarked = img.copy()
    draw = ImageDraw.Draw(watermarked)
    text = "© MyApp"
    draw.text((20, 20), text, fill=(255, 255, 255, 128))
    wm_path = os.path.join(settings.MEDIA_ROOT, "processed", f"watermarked_{image_id}.jpg")
    watermarked.convert("RGB").save(wm_path, "JPEG", quality=85)

    _set_progress(task_id, 100, "Done!")

    return {
        "image_id": image_id,
        "watermarked": f"processed/watermarked_{image_id}.jpg",
    }
