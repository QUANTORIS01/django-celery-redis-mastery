[🇮🇷 فارسی](/fa/16-image-processing-realtime/README.md)

# Lesson 16 — Image Processing with Real-time Progress

## 🎯 Goal

By the end of this lesson:

- You'll understand **background processing** and why it's needed for images.
- You'll learn the project code **line by line** — without any references elsewhere.
- Whenever you see a Celery or Redis concept, we'll **review it right there with an example**.
- You'll learn how to store **progress percentage** in Redis and show it in the browser.

---

## 🧠 What Is This Project? (everyday story)

### Imagine...

You run a social network. A user uploads a photo. Now **what should happen?**

Three things:
1. The **original photo** is saved
2. **Three smaller versions** are created (for list view, profile, big page)
3. A **watermark** (small signature) is added

**What's the problem?** These three tasks take **several seconds**. If done on the same page, the user must wait **10 seconds** — a terrible experience.

**The solution?** Do these tasks **in the background**. The user immediately sees a progress page and watches the **live progress**.

**Like what?** Like when you send a large file on Telegram: you see a progress bar (0% → 50% → 100%). **Exactly this.**

### What's the job-market use?

Every site that has **file uploads** needs this pattern:

- **Social networks** (profile pictures, posts)
- **Marketplaces** (product images)
- **Blogs** (article images)
- **Video platforms** (video thumbnails)
- **CRM systems** (user avatars)

**This pattern is industry standard.** Wherever the user uploads a file, this architecture exists.

---

## 🛠️ What Do We Build?

1. **Upload form** — user picks an image.
2. **Image storage** — saved to `media/`.
3. **Background task (Celery)** — creates three sizes + adds a watermark.
4. **Progress in Redis** — updates the percentage at each step.
5. **Browser** — every 500ms asks "how far?" and updates the bar.

---

## 🧰 Prerequisites

### 1. Python 3.10+

Run `python --version`, you should see something like `Python 3.14.0`.

### 2. Redis running

Redis is a program that runs on your computer and keeps temporary data. For this project, Redis must be running.

**Check:**

```bash
memurai-cli ping
```

**What you should see?** `PONG`. If `PONG`, Redis is running.

**If it errors:**

```powershell
Start-Service Memurai
```

Then `memurai-cli ping` again.

### 3. Pillow version 12+

Pillow is a Python library for working with images. If you use Python 3.14, you **must** use version 12+ or it won't install.

In `requirements.txt`, write `Pillow>=12.0.0` (not `Pillow==10.4.0`).

---

## 📁 Project Structure

```
16-image-processing-realtime/
├── .venv/                    ← virtual environment (packages)
├── requirements.txt          ← package list
├── manage.py                 ← Django CLI
├── config/                   ← project settings
│   ├── __init__.py           ← loads Celery
│   ├── celery.py             ← Celery's brain
│   ├── settings.py           ← Django + Celery settings
│   └── urls.py               ← main URLs
├── imageproc/                ← image-processing app
│   ├── models.py             ← database table
│   ├── forms.py              ← upload form
│   ├── tasks.py              ← Celery task
│   ├── views.py              ← views (logic)
│   ├── urls.py               ← app URLs
│   ├── templates/imageproc/  ← HTML templates (inside app)
│   │   ├── base.html         ← base template
│   │   ├── upload.html       ← upload form
│   │   └── progress.html     ← progress page
│   └── static/imageproc/     ← CSS (inside app)
│       └── style.css
└── media/                    ← uploaded and processed files
    ├── uploads/
    └── processed/
```

**Important:** `templates` and `static` folders are **inside `imageproc` app**, not at project root. This is industry standard — if you later extract the app, everything comes with it.

---

## 🛠️ Code, Line by Line

Before we start: **we assume nothing**. Every line is like a story. Any technical term is explained with an example right there.

---

### 🔹 `requirements.txt` — shopping list

```text
Django==5.0.6
celery==5.4.0
redis>=6.1.0
packaging==24.2
Pillow>=12.0.0
```

**What's this file?** Like a **supermarket shopping list**. Before the project runs, some packages must be installed. This file says which.

**Line by line:**


| Line | Simple explanation |
|------|---------------------|
| `Django==5.0.6` | "Django, **exactly** version 5.0.6." `==` = "this version, no other." Why exact? A newer version might behave differently and break the project. |
| `celery==5.4.0` | "Celery, exactly 5.4.0." Celery is the library that lets us send work to the **background**. |
| `redis>=6.1.0` | "Redis client, at least 6.1.0." `>=` = "this or higher." The client is the **interface** Python uses to talk to Redis. |
| `packaging==24.2` | "A small library Celery needs to compare versions." |
| `Pillow>=12.0.0` | "Pillow, at least version 12." Pillow is the **image-processing library**. We use it to resize photos. |


**Install:**

```powershell
pip install -r requirements.txt
```

- `pip` = "Python package installer."
- `install` = "install."
- `-r` = "read from file."
- `requirements.txt` = the file name.

---

### 🔹 `config/celery.py` — Celery's brain

```python
import os
from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

app = Celery("config")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

app.conf.broker_connection_retry_on_startup = True
```

**What does this file do?** It's the **brain of Celery**. Before anything, Celery must know where its settings are, where tasks live, and how to connect to Redis. All here.

**Line by line:**


| Line | Simple explanation |
|------|---------------------|
| `import os` | "Bring the `os` tool." `os` = Operating System. Its job: access **environment variables**. |
| `from celery import Celery` | "From `celery`, bring only the `Celery` class." A class is a **template**. We make instances from it. |
| `os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")` | **Most critical line.** "If nobody said where Django's settings are, use `config.settings`." Why? Because Celery starts **before** Django and doesn't know where settings are. `setdefault` = "if already set, don't touch." |
| `app = Celery("config")` | "Create a Celery instance, name it `app`." `"config"` is any name. |
| `app.config_from_object("django.conf:settings", namespace="CELERY")` | "Read settings from `settings.py`, only keys starting with `CELERY_`." So `CELERY_BROKER_URL` is seen; `SECRET_KEY` is not. |
| `app.autodiscover_tasks()` | "Scan all installed apps, find `tasks.py`, register them." **Without this, Celery doesn't recognize tasks.** |
| `app.conf.broker_connection_retry_on_startup = True` | "If the Worker can't reach Redis at startup, retry instead of crashing." |


> 🔍 **Concept review: Broker and Result Backend**
>
> **Broker** = the "queue." Where tasks **wait to be executed**. Like a mailbox where letters sit until the postman picks them up.
>
> **Result Backend** = "result storage." When a task executes, its result (success/failure + output) is stored here. Like a notepad where the postman writes "delivered."
>
> In this project:
> - **Broker** = Redis database 0 (task queue)
> - **Result Backend** = Redis database 1 (task results)
> - **Redis database 2** = progress storage (this project)
>
> Why three databases? Because if all mixed, clearing one wipes all. **Separation = order.**

---

### 🔹 `config/__init__.py` — the switch that turns Celery on

```python
from .celery import app as celery_app

__all__ = ("celery_app",)
```

**What does this file do?** **Guarantees Celery loads the moment Django starts.** Without it, Celery never loads and the Worker can't find tasks.

**Line by line:**


| Line | Simple explanation |
|------|---------------------|
| `from .celery import app as celery_app` | "From `celery.py` (this folder), bring `app`, name it `celery_app`." The dot (`.`) = "this folder." `as` = "rename it." |
| `__all__ = ("celery_app",)` | "This line ensures Django executes this file at startup." `__all__` is a standard Python variable: "when someone does `import *`, only import these." |


**Why here and not elsewhere?** Imagine Django is a building. When the building lights up, **before anything else**, `__init__.py` in `config/` runs. We use this moment to load Celery.

---

### 🔹 `config/settings.py` — settings

**Change 1:** add `"imageproc",` to `INSTALLED_APPS`.

```python
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "imageproc",   # ← this line
]
```

**Explanation:** "Django, we have a new app `imageproc`. Activate it." Without it, Django doesn't know the app.

**Change 2:** at the end of the file:

```python
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

STATIC_URL = "/static/"

CELERY_BROKER_URL = "redis://localhost:6379/0"
CELERY_RESULT_BACKEND = "redis://localhost:6379/1"
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = "Asia/Tehran"
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True

CELERY_WORKER_PREFETCH_MULTIPLIER = 1
CELERY_TASK_TRACK_STARTED = True
CELERY_RESULT_EXPIRES = 3600

PROGRESS_REDIS_DB = 2
```

**Line by line:**


| Line | Simple explanation |
|------|---------------------|
| `import os` | "OS tool." |
| `from pathlib import Path` | "Path tool." `Path` is Python's modern replacement for paths. |
| `BASE_DIR = Path(__file__).resolve().parent.parent` | **"Project root folder."** `__file__` = "this settings file." `.resolve()` = "full path." `.parent.parent` = "go up two levels." |
| `MEDIA_URL = "/media/"` | **"URL for uploaded files."** Browser accesses them via `/media/...`. |
| `MEDIA_ROOT = BASE_DIR / "media"` | **"Physical path on disk."** Files stored in `media/` (next to `manage.py`). |
| `STATIC_URL = "/static/"` | "URL for CSS/JS files." |
| `CELERY_BROKER_URL = "redis://localhost:6379/0"` | **"Broker URL."** `redis://` protocol, `localhost` this computer, `6379` port, `/0` DB 0. |
| `CELERY_RESULT_BACKEND = "redis://localhost:6379/1"` | "Result Backend URL." `/1` = DB 1. Separate. |
| `CELERY_ACCEPT_CONTENT = ["json"]` | "Accept only JSON." JSON is a safe text format. |
| `CELERY_TASK_SERIALIZER = "json"` | "Tasks as JSON." |
| `CELERY_RESULT_SERIALIZER = "json"` | "Results as JSON." |
| `CELERY_TIMEZONE = "Asia/Tehran"` | "Timezone: Tehran." |
| `CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True` | "Retry connection at startup." |
| `CELERY_WORKER_PREFETCH_MULTIPLIER = 1` | "One task at a time per Worker." |
| `CELERY_TASK_TRACK_STARTED = True` | "Also record `STARTED` state." |
| `CELERY_RESULT_EXPIRES = 3600` | "Results expire after 1 hour." |
| `PROGRESS_REDIS_DB = 2` | **"Redis DB for progress."** `2` = DB 2. |


> 🔍 **Concept review: TTL (Time To Live)**
>
> **TTL** = "how long it lives." Like milk in the fridge labeled "use within 3 days." After 3 days, it spoils, you throw it away.
>
> In Redis, TTL = "this key lives N seconds, then auto-deletes."
>
> In this project: `CELERY_RESULT_EXPIRES = 3600` = "task results auto-delete after 1 hour (3600 seconds)." Why? Redis can't store infinite data. If it fills, it fails.

---

### 🔹 `config/urls.py` — main routes

```python
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("imageproc.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

**Line by line:**


| Line | Simple explanation |
|------|---------------------|
| `from django.contrib import admin` | "Admin panel." |
| `from django.urls import path, include` | "`path` for routes, `include` to import another app's URLs." |
| `from django.conf import settings` | "Access settings." |
| `from django.conf.urls.static import static` | "`static` to serve media files in dev." |
| `path("admin/", admin.site.urls)` | "`/admin/` → admin panel." |
| `path("", include("imageproc.urls"))` | "Rest → `imageproc/urls.py`." |
| `if settings.DEBUG:` | "Only in dev (`DEBUG=True`)." |
| `urlpatterns += static(...)` | "Add a route for media files." `document_root` = "physical path." |


**Why `static` only in `DEBUG`?** In production (`DEBUG=False`), Django doesn't serve these. Nginx or a CDN does — **faster and safer**.

---

### 🔹 `imageproc/models.py` — database table

```python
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
```

**What does this file do?** Defines a **database table**; each row holds an uploaded image.

**Line by line:**


| Line | Simple explanation |
|------|---------------------|
| `from django.db import models` | "Table tool." |
| `class ImageUpload(models.Model):` | "Create table `ImageUpload`." `models.Model` = "this class is a database table." |
| `original = models.ImageField(upload_to="uploads/")` | **"Original image column."** `ImageField` = "image column." `upload_to` = "where to store" (`media/uploads/`). |
| `thumbnail = models.ImageField(upload_to="processed/", blank=True, null=True)` | "Thumbnail column." `blank=True` = "can be empty" (filled after processing). `null=True` = "can be NULL in DB." |
| `medium = ...` | "Medium size." |
| `large = ...` | "Large size." |
| `task_id = models.CharField(max_length=255, blank=True)` | **"Celery task ID."** For progress tracking. |
| `created_at = models.DateTimeField(auto_now_add=True)` | "Upload time, auto-filled." |
| `def __str__(self): return f"Image #{self.id}"` | "Display as `Image #1`." |


**Why `blank=True, null=True`?** Because at upload, only `original` is filled. The other three are filled after processing.

---

### 🔹 `imageproc/forms.py` — upload form

```python
from django import forms
from .models import ImageUpload


class ImageUploadForm(forms.ModelForm):
    class Meta:
        model = ImageUpload
        fields = ["original"]
        widgets = {
            "original": forms.FileInput(attrs={"accept": "image/*"}),
        }
```

**Line by line:**


| Line | Simple explanation |
|------|---------------------|
| `from django import forms` | "Form tool." |
| `from .models import ImageUpload` | "`ImageUpload` model." |
| `class ImageUploadForm(forms.ModelForm):` | **"Form built from a model."** `ModelForm` = "auto-generate from model." |
| `class Meta:` | "Form settings." |
| `model = ImageUpload` | "From which model?" |
| `fields = ["original"]` | "Which fields? Only `original`." |
| `widgets = {...}` | "Field appearance." |
| `"original": forms.FileInput(attrs={"accept": "image/*"})` | "File picker that accepts only images." |


---

### 🔹 `imageproc/tasks.py` — heart of the project

```python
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
```

**Part 1 — imports:**


| Line | Simple explanation |
|------|---------------------|
| `import os` | "File and path tool." |
| `import redis` | "Redis client." |
| `from celery import shared_task` | "`shared_task` decorator to define a task." |
| `from django.conf import settings` | "Settings." |
| `from PIL import Image, ImageDraw, ImageFont` | **"Pillow"** = "image-processing library." `Image` = "open and resize." `ImageDraw` = "draw on image." `ImageFont` = "font for text." |


**Part 2 — `_redis` function:**


| Line | Simple explanation |
|------|---------------------|
| `def _redis():` | "Function to connect to Redis." `_` = "internal, don't call from outside." |
| `return redis.Redis(` | "Create a Redis instance and return." |
| `host="localhost"` | "Redis on this computer." |
| `port=6379` | "Port 6379." |
| `db=settings.PROGRESS_REDIS_DB` | "DB 2" (from settings). |
| `decode_responses=True` | "Auto-convert bytes to text." Without it, `get()` returns `b'hello'` not `'hello'`. |


**Part 3 — `_set_progress` function:**


| Line | Simple explanation |
|------|---------------------|
| `def _set_progress(task_id, percent, message):` | "Helper to save progress." |
| `r = _redis()` | "Connect to Redis." |
| `r.hset(` | **"`HSET` command."** `H` = Hash. A data structure with multiple **field-value** pairs under one key. |
| `f"progress:{task_id}",` | **"Key."** Like `progress:abc-123`. |
| `mapping={"percent": percent, "message": message},` | **"Values."** Dict. |
| `)` | End HSET. |
| `r.expire(f"progress:{task_id}", 3600)` | **"TTL: 1 hour."** `expire` = "after 3600s, delete this key." |


> 🔍 **Concept review: Redis Hash and `HSET`**
>
> **Hash** = a "drawer" with several "cells." Each cell has a name (field) and a value.
>
> **Everyday example:** like a medical folder. In one folder (key), several sheets: "name" (field) = "Ali", "age" = "30", "height" = "180".
>
> **`hset`** = "put several sheets in the folder at once."
>
> **`hgetall`** = "bring all sheets from the folder."
>
> In this project: key `progress:abc-123`, fields `percent` and `message`.
>
> **Why Hash and not two separate keys?** Hash stores **together**, reads **faster** and is more **atomic**.

> 🔍 **Concept review: TTL in Redis via `expire`**
>
> **`expire`** = "delete this key after N seconds."
>
> In this project: `r.expire(f"progress:{task_id}", 3600)` = "delete progress key after 1 hour."
>
> **Why?** After 1 hour, nobody cares about the progress of an old task. Redis must stay clean.

---

**Part 4 — `process_image` task:**

```python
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
```

**Line by line:**


| Line | Simple explanation |
|------|---------------------|
| `@shared_task(bind=True)` | **"Task decorator."** `shared_task` turns a normal function into a **Celery task**. `bind=True` = "first param is `self`" so you can access `self.request`. |
| `def process_image(self, image_id):` | "The task." `image_id` input. |
| `from .models import ImageUpload` | "Import the model." **Why inside?** Avoids circular import (two files importing each other). |
| `task_id = self.request.id` | **"This task's ID."** Celery gives each task a unique ID. |
| `_set_progress(task_id, 5, "Starting...")` | "Progress 5%." |
| `image_obj = ImageUpload.objects.get(id=image_id)` | "Fetch the record." |
| `original_path = image_obj.original.path` | **"Physical file path."** `.path` = "path on disk." |
| `img = Image.open(original_path)` | "Open the image." |
| `_set_progress(task_id, 15, "Loading original image...")` | "Progress 15%." |
| `sizes = {...}` | "Three sizes." |
| `total_steps = len(sizes) + 1` | "Total steps = 3 + 1 (watermark) = 4." |
| `step = 0` | "Counter." |
| `for field_name, size in sizes.items():` | **"Loop each size."** `.items()` = "(key, value)". |
| `step += 1` | "Increment." |
| `_set_progress(task_id, int(15 + (step / total_steps) * 70), ...)` | **"Compute percent."** step=1: 32. step=2: 50. step=3: 67. |
| `resized = img.copy()` | "Copy the image." |
| `resized.thumbnail(size, Image.LANCZOS)` | **"Resize, high quality."** `LANCZOS` = "high-quality algorithm." |
| `out_name = f"{field_name}_{image_id}.jpg"` | "Output name." E.g., `thumbnail_1.jpg`. |
| `out_path = os.path.join(settings.MEDIA_ROOT, "processed", out_name)` | "Full path." |
| `os.makedirs(os.path.dirname(out_path), exist_ok=True)` | "Create folder if missing." |
| `resized.convert("RGB").save(out_path, "JPEG", quality=85)` | **"Save as JPEG."** `quality=85` = "85% quality." |
| `setattr(image_obj, field_name, f"processed/{out_name}")` | **"Set the field value."** |
| `image_obj.save(update_fields=[field_name])` | "Save. Only that field." |
| `_set_progress(task_id, 90, "Adding watermark...")` | "Progress 90%." |
| `watermarked = img.copy()` | "Copy." |
| `draw = ImageDraw.Draw(watermarked)` | "Drawing tool." |
| `text = "© MyApp"` | "Watermark text." |
| `draw.text((20, 20), text, fill=(255, 255, 255, 128))` | **"Write text on image."** `fill` = "white, 50% transparent." |
| `wm_path = ...` | "Watermark file path." |
| `watermarked.convert("RGB").save(wm_path, "JPEG", quality=85)` | "Save." |
| `_set_progress(task_id, 100, "Done!")` | "Progress 100%." |
| `return {...}` | "Result." Stored in Result Backend. |


> 🔍 **Concept review: `@shared_task` and `bind=True`**
>
> **`@shared_task`** = "a decorator that turns a normal function into a **Celery task**." Without it, the function is plain and Celery doesn't know it.
>
> **Everyday example:** like telling an employee "from now on, log assigned tasks in a special notebook." Without this, they do the work but don't log it.
>
> **`bind=True`** = "first param is `self`." Why? So `self.request` gives access to task info (like `id`, `retries`).
>
> **`self.request.id`** = **task ID**. Celery gives each task a unique UUID. We use this ID as the Redis key.

> 🔍 **Concept review: `.delay()` and `apply_async`**
>
> In this task, we didn't use `.delay()`. But in `views.py` (below), we call `process_image.delay(obj.id)`.
>
> **`.delay()`** = "send this task to the queue and return immediately." **Doesn't wait for execution**. Worker picks it up in the background.

---

### 🔹 `imageproc/views.py` — views

```python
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
```

**Line by line:**

| Line | Simple explanation |
|------|---------------------|
| `import json` | "JSON tool." |
| `import redis` | "Redis client." |
| `from django.conf import settings` | "Settings." |
| `from django.http import JsonResponse` | "JSON response." |
| `from django.shortcuts import render, redirect, get_object_or_404` | "`render` display, `redirect` move, `get_object_or_404` fetch or 404." |
| `from .forms import ImageUploadForm` | "Form." |
| `from .models import ImageUpload` | "Model." |
| `from .tasks import process_image` | "Task." |
| `def _redis():` | "Connect to Redis." (same as before) |
| `def upload(request):` | "Upload view." |
| `if request.method == "POST":` | "User submitted the form." |
| `form = ImageUploadForm(request.POST, request.FILES)` | "Build the form." `request.FILES` = "uploaded files." |
| `if form.is_valid():` | "If data is valid." |
| `obj = form.save()` | "Save the record." |
| `task = process_image.delay(obj.id)` | **"Send the task to the queue."** `.delay()` returns immediately. `task.id` = task ID. |
| `obj.task_id = task.id` | "Save the task ID." |
| `obj.save(update_fields=["task_id"])` | "Save." |
| `return redirect("progress", image_id=obj.id)` | "Go to progress page." |
| `else: form = ImageUploadForm()` | "On GET, empty form." |
| `return render(...)` | "Render template." |
| `def progress(request, image_id):` | "Progress page view." |
| `image_obj = get_object_or_404(...)` | "Fetch or 404." |
| `return render(...)` | "Render." |
| `def progress_json(request, image_id):` | **"JSON view the browser polls every 500ms."** |
| `if not image_obj.task_id:` | "If no task started..." |
| `return JsonResponse({"percent": 0, "message": "Not started"})` | "...response." |
| `r = _redis()` | "Connect." |
| `data = r.hgetall(f"progress:{image_obj.task_id}")` | **"Fetch all Hash fields."** |
| `if not data:` | "If empty..." |
| `return JsonResponse({"percent": 0, "message": "Queued"})` | "...response." |
| `return JsonResponse({...})` | "Full response." |
| `"percent": int(data.get("percent", 0))` | "Percent." |
| `"done": int(data.get("percent", 0)) >= 100` | **"Is it done?"** |


> 🔍 **Concept review: `.delay()`**
>
> `process_image.delay(obj.id)` = "send this task to the queue, **don't wait for execution**."
>
> **Why important?** Image processing takes 10–20 seconds. If the view waits, the user hangs for 20 seconds. With `.delay()`, the view **immediately** redirects to the progress page, and the user sees the progress bar.

> 🔍 **Concept review: `hgetall`**
>
> `r.hgetall(key)` = "fetch all field-values of a Hash."
>
> In this project: `r.hgetall("progress:abc-123")` = `{"percent": "100", "message": "Done!"}`.
>
> **Why string?** Redis stores everything as strings. We use `int()` to convert.

> 🔍 **Concept review: Polling with JavaScript**
>
> **Polling** = "asking repeatedly." Like a child in the car asking "are we there yet?" every 500ms.
>
> **Why?** HTTP is **one-way**. The server can't push "progress 50%" to the browser. The browser must **ask repeatedly**.
>
> **Alternative?** WebSocket (two-way). But for this project, polling is simpler and sufficient.

---

### 🔹 `imageproc/urls.py`

```python
from django.urls import path
from . import views

urlpatterns = [
    path("", views.upload, name="upload"),
    path("progress/<int:image_id>/", views.progress, name="progress"),
    path("progress/<int:image_id>/json/", views.progress_json, name="progress_json"),
]
```

**Line by line:**


| Line | Simple explanation |
|------|---------------------|
| `from django.urls import path` | "`path` function." |
| `from . import views` | "Views." |
| `path("", views.upload, name="upload")` | "`/` → upload view." |
| `path("progress/<int:image_id>/", views.progress, name="progress")` | "`/progress/<id>/` → progress page." |
| `path("progress/<int:image_id>/json/", views.progress_json, name="progress_json")` | "`/progress/<id>/json/` → JSON API." |


---

### 🔹 `imageproc/templates/imageproc/base.html` — base template

```html
<!DOCTYPE html>
<html>
<head>
  <title>{% block title %}Image Processing{% endblock %}</title>
  {% load static %}
  <link rel="stylesheet" href="{% static 'imageproc/style.css' %}">
</head>
<body>
  <div class="container">
    <h1>🖼️ Image Processing</h1>
    {% block content %}{% endblock %}
  </div>
</body>
</html>
```

**Line by line:**


| Line | Simple explanation |
|------|---------------------|
| `<!DOCTYPE html>` | "Tell browser: this is HTML5." |
| `<html>` | "Root." |
| `<head><title>...</title></head>` | "Head section." |
| `{% block title %}...{% endblock %}` | **"Django template tag."** "This section can be overridden by child templates." |
| `{% load static %}` | **"Load the `static` library."** Without it, `{% static %}` doesn't work. |
| `<link rel="stylesheet" href="{% static 'imageproc/style.css' %}">` | **"Link CSS."** `{% static %}` tells Django "find this file in each app's `static` folder." |
| `<div class="container">` | "Container box." |
| `<h1>🖼️ Image Processing</h1>` | "Title." |
| `{% block content %}{% endblock %}` | "Content block." Child fills it. |


---

### 🔹 `imageproc/templates/imageproc/upload.html` — upload form

```html
{% extends "imageproc/base.html" %}

{% block title %}Upload Image{% endblock %}

{% block content %}
<p>Choose an image. It will be processed in the background:</p>
<ul>
  <li>Resize to thumbnail (150px)</li>
  <li>Resize to medium (600px)</li>
  <li>Resize to large (1200px)</li>
  <li>Add watermark</li>
</ul>

<form method="post" enctype="multipart/form-data">
  {% csrf_token %}
  {{ form.as_p }}
  <button type="submit">Upload & Process</button>
</form>
{% endblock %}
```

**Line by line:**


| Line | Simple explanation |
|------|---------------------|
| `{% extends "imageproc/base.html" %}` | **"Inherit from base template."** |
| `{% block title %}Upload Image{% endblock %}` | "Set the title." |
| `{% block content %}` | "Start content." |
| `<p>...</p>` | "Paragraph." |
| `<ul><li>...</li></ul>` | "List." |
| `<form method="post" enctype="multipart/form-data">` | **"POST form with file upload."** `enctype="multipart/form-data"` is **mandatory** for file uploads. |
| `{% csrf_token %}` | **"CSRF token."** Without it, Django rejects POST. |
| `{{ form.as_p }}` | **"Display form with paragraphs."** |
| `<button type="submit">...` | "Submit button." |
| `{% endblock %}` | "End content." |


> 🔍 **Concept review: CSRF token**
>
> **CSRF** = Cross-Site Request Forgery = "forging a request from another site."
>
> **Everyday example:** imagine a malicious site, from your browser (while you're logged into your bank), triggers a money transfer. Without CSRF token, the bank thinks you did it.
>
> **Solution:** Django adds a **unique token** to each form. When submitted, Django checks that the token matches your session. **Without it, request is rejected.**
>
> `{% csrf_token %}` = "put the token here."

---

### 🔹 `imageproc/templates/imageproc/progress.html` — progress page

```html
{% extends "imageproc/base.html" %}

{% block title %}Processing...{% endblock %}

{% block content %}
<p>Processing image #{{ image_obj.id }}. Please wait...</p>

<div class="progress-bar">
  <div class="progress-fill" id="progress-fill"></div>
</div>

<p id="progress-text">Starting...</p>

<div id="result" class="result"></div>

<script>
  const imageId = {{ image_obj.id }};
  const fill = document.getElementById("progress-fill");
  const text = document.getElementById("progress-text");
  const result = document.getElementById("result");

  async function poll() {
    const res = await fetch(`/progress/${imageId}/json/`);
    const data = await res.json();

    fill.style.width = data.percent + "%";
    text.textContent = `${data.percent}% — ${data.message}`;

    if (data.done) {
      result.innerHTML = "<p>✅ Done! Image processed.</p>";
      return;
    }

    setTimeout(poll, 500);
  }

  poll();
</script>
{% endblock %}
```

**Line by line:**


| Line | Simple explanation |
|------|---------------------|
| `{% extends "imageproc/base.html" %}` | "Inherit." |
| `{{ image_obj.id }}` | "Image ID." |
| `<div class="progress-bar">` | "Progress bar container." |
| `<div class="progress-fill" id="progress-fill"></div>` | "Filled bar. `id` for JS." |
| `<div id="result" class="result"></div>` | "Result display." |
| `<script>` | "Start JavaScript." |
| `const imageId = {{ image_obj.id }};` | "Put image ID into JS." |
| `const fill = document.getElementById("progress-fill");` | "Get element by id." |
| `async function poll() {` | **"Async function."** `async` = "can have `await`." |
| `const res = await fetch(``/progress/${imageId}/json/``);` | **"Send HTTP request."** |
| `const data = await res.json();` | "Parse response." |
| `fill.style.width = data.percent + "%";` | **"Set bar width."** |
| `text.textContent = ``${data.percent}% — ${data.message}``;` | "Set text." |
| `if (data.done) {` | "If done..." |
| `result.innerHTML = "<p>✅ Done!...</p>";` | "...success message." |
| `return;` | "Exit (stop polling)." |
| `setTimeout(poll, 500);` | **"Wait 500ms, poll again."** |
| `poll();` | "Start." |


---

### 🔹 `imageproc/static/imageproc/style.css`

```css
body {
    font-family: sans-serif;
    max-width: 700px;
    margin: 40px auto;
    padding: 20px;
    background: #f9f9f9;
}

.container {
    background: white;
    padding: 30px;
    border-radius: 8px;
}

.progress-bar {
    width: 100%;
    height: 30px;
    background: #e0e0e0;
    border-radius: 15px;
    overflow: hidden;
}

.progress-fill {
    height: 100%;
    background: linear-gradient(90deg, #0066cc, #00b4d8);
    width: 0%;
    transition: width 0.3s ease;
}
```

**Line by line:**

| Line | Simple explanation |
|------|---------------------|
| `body { ... }` | "Whole-page style." |
| `font-family: sans-serif;` | "Simple font." |
| `max-width: 700px;` | "Max width 700px." |
| `margin: 40px auto;` | "40px from top, centered horizontally." |
| `padding: 20px;` | "Inner spacing 20px." |
| `background: #f9f9f9;` | "Light gray background." |
| `.container { ... }` | "Main box." |
| `background: white;` | "White background." |
| `border-radius: 8px;` | "Rounded corners." |
| `.progress-bar { ... }` | "Background bar." |
| `height: 30px;` | "Height 30px." |
| `overflow: hidden;` | "Hide overflow." |
| `.progress-fill { ... }` | "Filled bar." |
| `background: linear-gradient(...)` | "Blue gradient." |
| `width: 0%;` | "Initial width 0%." |
| `transition: width 0.3s ease;` | **"Smooth width change over 0.3s."** Without it, jumps abruptly. |


---

## 🚀 Running and Testing

### Terminal 1 — Setup

```powershell
cd projects/16-image-processing-realtime
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
```

### Terminal 2 — Django

```powershell
python manage.py runserver 8001
```

### Terminal 3 — Worker

```powershell
celery -A config worker --loglevel=info --pool=solo
```

### Test

1. Go to `http://127.0.0.1:8001/`
2. Pick an image, click **Upload & Process**
3. **Expected:** progress bar 0% → 5% → 32% → 50% → 67% → 90% → 100%
4. In `media/processed/` see `thumbnail_1.jpg`, `medium_1.jpg`, `large_1.jpg`, `watermarked_1.jpg`

---

## ✅ Success Checklist

- [ ] `memurai-cli ping` → `PONG`
- [ ] Django up on 8001
- [ ] Worker starts and discovers `imageproc.tasks.process_image`
- [ ] Upload → progress page
- [ ] Progress bar 0 to 100
- [ ] Processed files in `media/processed/`

---

## 🧪 Troubleshooting

### Issue 1: Pillow install error

**Cause:** Python 3.14 with Pillow 10.4.

**Fix:** `requirements.txt` → `Pillow>=12.0.0`.

### Issue 2: `You don't have permission to access that port`

**Cause:** Windows reserved port 8000.

**Fix:** `python manage.py runserver 8001`.

### Issue 3: Image doesn't upload

**Cause:** `enctype="multipart/form-data"` missing.

**Fix:** ensure it's in `upload.html`.

### Issue 4: Progress stuck at 0

**Cause:** Worker not running.

**Fix:** `celery -A config worker --loglevel=info --pool=solo`.

### Issue 5: `[Errno 2] No such file or directory`

**Cause:** `media/processed/` missing.

**Fix:** `os.makedirs(..., exist_ok=True)` handles it. If not, `mkdir media\processed`.

---

## 🧠 Concepts Summary

### What did this project teach us?

1. **Background processing with Celery** — user doesn't wait.
2. **Progress in Redis Hash** — `hset`, `hgetall`, `expire`.
3. **`self.request.id`** — task ID, for the progress key.
4. **Polling with JavaScript** — `fetch` every 500ms.
5. **Pillow** — `Image.open`, `thumbnail`, `ImageDraw`, `save`.
6. **`MEDIA_ROOT` and `MEDIA_URL`** — upload paths.
7. **`{% static %}`** — link to CSS.
8. **`{% csrf_token %}`** — form security.
9. **`enctype="multipart/form-data"`** — file upload.
10. **`transition: width 0.3s`** — smooth bar.

### Why is this important in the job market?

Every site with file uploads uses this pattern. **Even Telegram!** When you send a photo, you see a progress bar. That bar is exactly this polling with a percentage.

---

## ⚠️ Security Note

Development defaults. For production:

| Setting | Current (dev) | Production requirement |
|---------|---------------|------------------------|
| `SECRET_KEY` | Django default | Random secret in `.env` |
| `DEBUG` | `True` | `False` |
| `ALLOWED_HOSTS` | Default | Your real domain |
| File-type validation | None | jpg/png only, max 10MB |
| Redis auth | None | Password + `bind 127.0.0.1` |

**Covered in Lessons 28–32 (Deployment).**

---

## ⏭ Next Lesson

**Lesson 17 — Multi-channel Notification System (Email + SMS + Push)**

File: `en/17-multichannel-notifications/README.md`

**Before next lesson:** rebuild `projects/16-image-processing-realtime` from scratch and type the code yourself (do not copy-paste). Repetition makes concepts stick.
