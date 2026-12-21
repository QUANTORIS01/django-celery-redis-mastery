[🇮🇷 فارسی](/fa/20-video-transcode-chunked-upload/README.md)

# Lesson 20 — Video Transcode Queue + Chunked Upload

## 🎯 Goal of This Lesson

By the end of this lesson:

- You'll understand **Chunked Upload** (splitting a large file into pieces) and why it's required for videos.
- You'll learn how to transcode a video into **multiple quality variants** (1080p, 720p, 480p) **in parallel**.
- You'll learn **every line of every file**, word by word, with the **purpose** of each part.
- You'll learn every Celery and Redis concept **right there** with everyday examples, from scratch.
- You'll learn the **`imageio-ffmpeg`** package from scratch (what it is, how it works, why we need it).
- You'll learn how to invoke **`subprocess`** from Python (to run FFmpeg).

---

## 🧠 Part 1: What Is This Project?

### Imagine...

You own a **video sharing platform** (like YouTube, Vimeo, or a local platform). A user uploads a 500 MB video. What has to happen now?

**Three things are needed:**
1. **Upload the video** — store the file on the server.
2. **Transcode to multiple qualities** — 1080p, 720p, 480p.
3. **Publish** — after everything, the video should be viewable by users.

### What's the problem? (And why Celery/Redis)

**1. Uploading 500MB in one request → timeout:** If you send it all at once, the request times out after 30 seconds and the upload stays incomplete. → **Chunked Upload** (piece by piece).

**2. Transcoding takes 1–5 minutes:** FFmpeg is a **CPU-bound** program. It can't run inside a request. → **Celery**.

**3. Three qualities must run in parallel:** Sequential takes 5 minutes. Parallel takes 2 minutes. → **Chord**.

**4. Progress must be live:** The user must see "what percent uploaded?" and "what percent transcoded?". → **Redis Hash + polling**.

**5. If the upload gets interrupted:** The user should resume from that chunk, not start over. → **`unique_together` + `get_or_create`** (resume).

**6. If a chunk arrives twice:** It must not be stored twice. → **`unique_together(video, chunk_index)`**.

**7. If two workers transcode the same video at once:** Only one should win. → **Distributed Lock**.

### Everyday Story

Imagine a **video platform**. A user uploads a 500 MB video. If you send it all at once, timeout. So the **browser** sends the file **piece by piece** (512 KB per chunk). Each chunk is a separate request. After all chunks arrive, the server **combines the chunks** and builds one full file. Then **FFmpeg** builds three qualities. Then the video is **published**.

**Like what?** Like a **puzzle**. You send it piece by piece, then the server assembles the puzzle. **Exactly like that.**

### Job-Market Use

Any platform that handles **large file uploads + processing** uses this pattern:

- **Video sharing platforms** — YouTube, Vimeo, Aparat
- **Online learning platforms** — lesson videos
- **Screen recording tools** — Zoom-like
- **Podcast platforms** — audio transcode (same pattern)
- **CMS / DAM** — media management

**All share one pattern:** "chunked upload → parallel transcode → live progress → publish".

---

## 🧰 Part 2: Prerequisites

### 1. Python 3.10 or higher

```powershell
python --version
```

**Expected:** something like `Python 3.14.0`.

### 2. Redis running

```bash
memurai-cli ping
```

**Expected:** `PONG`. If you see `PONG`, Redis is up. Otherwise, run `Start-Service Memurai`.

### 3. Django 5.2.8 or higher

⚠️ If you're using **Python 3.14**, Django **5.0.x crashes** (`AttributeError: 'super' object has no attribute 'dicts'`). Django must be `>=5.2.8`.

### 4. Windows: Celery Worker with `--pool=threads`

⚠️ On Windows, the default worker (`prefork`) doesn't work. You must use either `--pool=solo` (sequential, slow) or `--pool=threads --concurrency=3` (parallel, fast). **For this project, `--pool=threads` is better** because three transcodes run in parallel.

---

## 📦 Required Packages (and Their Purpose)

| Package | Purpose |
|---------|---------|
| `Django>=5.2.8,<5.3` | Web framework. Ready-made tools for models, views, templates, admin. |
| `celery==5.4.0` | **Task queue** library. Sends work to the background. |
| `redis>=6.1.0` | **Redis client** for Python. The interface Python uses to talk to Redis. |
| `packaging==24.2` | Small library for **version comparison** (Celery needs it). |
| `imageio-ffmpeg>=0.5.0` | **Bundled FFmpeg** — no manual install. For transcoding video. |

---

## 🎬 Package Lesson: `imageio-ffmpeg` (from scratch)

### What is FFmpeg?

**FFmpeg** is a very popular command-line program (CLI) for **converting video and audio formats**. Almost every video platform (YouTube, Netflix, Aparat) uses FFmpeg.

**Things it can do:**
- Convert a video into different qualities (1080p, 720p, 480p).
- Change format (MP4 → WebM).
- Separate audio.
- Trim a video.
- Capture frames as thumbnails.

### What is `imageio-ffmpeg`? Why do we need it?

**The problem:** FFmpeg is a **separate** program from Python. To use it, you have to **manually install** FFmpeg (download from its site, put it in the OS `PATH`). On Windows this is **painful** — and in many environments (like Docker, CI/CD) you can't install it manually.

**The fix:** The **`imageio-ffmpeg`** package ships a **bundled copy** of FFmpeg **inside itself**. When you run `pip install imageio-ffmpeg`, it **automatically downloads** an FFmpeg binary for your OS (Windows / Linux / macOS). Then you just call `get_ffmpeg_exe()` and it gives you the **path** to the binary. **No manual install.**

### How to use it (very simple)

```python
import imageio_ffmpeg

# Get the FFmpeg binary path
ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()
# e.g. C:\Users\...\imageio_ffmpeg\binaries\ffmpeg-win64-v4.2.2.exe

# Then run it with subprocess (explained below)
import subprocess
subprocess.run([ffmpeg_path, "-i", "input.mp4", "output.mp4"])
```

### Why `subprocess`?

`imageio-ffmpeg` only **downloads the FFmpeg binary**. It has **no Python API** for full transcoding. For full transcoding, **you must call `subprocess.run`** yourself and run FFmpeg as a command-line program.

**`subprocess`** is a Python standard module that lets you **run external programs** (like FFmpeg) from inside Python. It's like typing `ffmpeg -i input.mp4 output.mp4` in a terminal, but from Python.

> 🔍 **Concept: `subprocess.run`**
>
> **`subprocess.run(cmd, ...)`** = "run this command like in a terminal and wait until it finishes".
>
> **Everyday example:** like telling an employee "go do this task, don't come back until you're done".
>
> **Parameters:**
> - `cmd` — list of arguments. E.g. `["ffmpeg", "-i", "in.mp4", "out.mp4"]`.
> - `capture_output=True` — capture stdout and stderr (instead of printing to the terminal).
> - `text=True` — return output as **text** (not bytes).
> - `check=True` — if exit code is non-zero, raise an exception.
>
> **Return value:** a `CompletedProcess` object with `returncode` (0 = success), `stdout`, `stderr`.

---

## 📁 Project Structure (and Purpose of Each File)

### Overall structure

```
20-video-transcode-chunked-upload/
├── requirements.txt
├── manage.py
├── config/
│   ├── __init__.py
│   ├── celery.py
│   ├── settings.py
│   └── urls.py
└── videos/
    ├── models.py
    ├── admin.py
    ├── tasks.py
    ├── signals.py
    ├── apps.py
    ├── views.py
    ├── api.py
    ├── urls.py
    ├── services/
    │   ├── redis_client.py
    │   ├── lock.py
    │   ├── progress.py
    │   └── ffmpeg_runner.py
    ├── management/commands/
    │   └── create_test_video.py
    ├── templates/videos/
    │   ├── base.html
    │   ├── dashboard.html
    │   ├── upload.html
    │   └── video_detail.html
    ├── templates/registration/
    │   └── login.html
    └── static/videos/
        └── videos.css
```

### 🎯 Purpose of each file

| File / Folder | Purpose |
|---------------|---------|
| **`config/`** | Project settings. Where Django and Celery read from. |
| `config/__init__.py` | Ensures **Celery loads the moment Django starts**. |
| `config/celery.py` | **Celery's brain**. Settings, Redis connection, task autodiscovery. |
| `config/settings.py` | Full settings: queues, routing, `MEDIA_ROOT`, `VIDEO_QUALITIES`, `VIDEO_CHUNK_SIZE`. |
| `config/urls.py` | **Main URL map** + serve media files in dev. |
| **`videos/`** | Main domain app: videos, chunks, qualities. |
| `videos/models.py` | Three models: `Video`, `VideoChunk`, `VideoQuality`. |
| `videos/admin.py` | Register models in admin panel (debug). |
| `videos/tasks.py` | **Project heart**: four Celery tasks. |
| `videos/signals.py` | Clean chunk files on delete + DLQ for failures. |
| `videos/apps.py` | `ready()` → import signals. |
| `videos/views.py` | UI views (`dashboard`, `upload_page`, `video_detail`). |
| `videos/api.py` | **API endpoints**: `init`, `chunk`, `status`. |
| `videos/urls.py` | URLs of `videos` app. |
| **`videos/services/`** | **Redis + FFmpeg services**. |
| `videos/services/redis_client.py` | **Shared Redis client**. |
| `videos/services/lock.py` | **Distributed Lock** per video. |
| `videos/services/progress.py` | **Redis Hash** for transcode progress. |
| `videos/services/ffmpeg_runner.py` | **FFmpeg wrapper** — transcodes video. |
| **`videos/management/commands/`** | Management commands. |
| `create_test_video.py` | Build a test video for experiments. |
| **`videos/templates/`** | **HTML templates**. |
| `base.html` | Base template. |
| `dashboard.html` | User dashboard. |
| `upload.html` | Upload form + chunking JS. |
| `video_detail.html` | Video detail + quality downloads. |
| `registration/login.html` | Login form. |
| **`videos/static/`** | **Raw CSS**. |

---

## 🛠️ Part 3: Building the Project, Step by Step

### Step 1: Folder and venv

```powershell
cd projects
mkdir 20-video-transcode-chunked-upload
cd 20-video-transcode-chunked-upload
python -m venv .venv
.venv\Scripts\Activate.ps1
```

| Command | Explanation |
|---------|-------------|
| `cd projects` | "go inside `projects`". `cd` = Change Directory = "change folder". |
| `mkdir 20-video-transcode-chunked-upload` | "create a new folder". `mkdir` = Make Directory = "make folder". |
| `cd 20-video-transcode-chunked-upload` | "go inside the new folder". |
| `python -m venv .venv` | "create a virtual environment". `python` = Python. `-m` = module. `venv` = virtual environment. `.venv` = folder name. |
| `.venv\Scripts\Activate.ps1` | "activate it". From now on, every `pip install` goes into `.venv`. |

### Step 2: Create the project and app

```powershell
django-admin startproject config .
python manage.py startapp videos
```

| Command | Explanation |
|---------|-------------|
| `django-admin startproject config .` | "create a Django project named `config` in this folder". The dot (`.`) = "right here". |
| `python manage.py startapp videos` | "create a `videos` app". |

### Step 3: Extra folders

```powershell
mkdir videos\services
mkdir videos\management
mkdir videos\management\commands
mkdir videos\templates\videos
mkdir videos\templates\registration
mkdir videos\static\videos

type nul > videos\services\__init__.py
type nul > videos\management\__init__.py
type nul > videos\management\commands\__init__.py
type nul > videos\urls.py
type nul > videos\views.py
type nul > videos\api.py
type nul > videos\tasks.py
type nul > videos\signals.py
```

| Command | Explanation |
|---------|-------------|
| `mkdir videos\services` | "services folder". Redis + FFmpeg logic. |
| `mkdir videos\management` | "management folder". For management commands. |
| `mkdir videos\management\commands` | "commands subfolder". Each file is a management command. |
| `mkdir videos\templates\videos` | "templates folder". Inside the app. |
| `mkdir videos\templates\registration` | "registration folder". Django looks here for the default login form. |
| `mkdir videos\static\videos` | "static folder". |
| `type nul > ...\__init__.py` | "create an empty file". Python needs every folder to have an `__init__.py` to recognize it as a "package". |
| `type nul > videos\urls.py` | "create an empty `urls.py`". |

---

## 💻 Part 4: Code, Line by Line

### 🔹 File 1: `requirements.txt`

**🎯 File purpose:** List of packages the project needs. `pip install -r requirements.txt` installs them all.

**🎯 Purpose of each package:**
- `Django` — web framework.
- `celery` — task queue library.
- `redis` — Redis client.
- `packaging` — version comparison.
- `imageio-ffmpeg` — bundled FFmpeg for transcoding.

```text
Django>=5.2.8,<5.3
celery==5.4.0
redis>=6.1.0
packaging==24.2
imageio-ffmpeg>=0.5.0
```

| Line | Explanation |
|------|-------------|
| `Django>=5.2.8,<5.3` | • `Django` = framework name.<br> • `>=` = "greater than or equal".<br> • `5.2.8` = minimum version.<br> • `,` = "and".<br> • `<5.3` = "less than 5.3".<br> • **Why a range?** Because 5.2.8 works with Python 3.14, but 5.3 might change behavior.<br> |
| `celery==5.4.0` | • `celery` = task queue library.<br> • `==` = "exactly equal".<br> • `5.4.0` = version number.<br> |
| `redis>=6.1.0` | • `redis` = Redis client.<br> • `>=` = "this or higher".<br> • **Why?** Celery (via `kombu`) requires Redis ≥ 6.1.0.<br> |
| `packaging==24.2` | • `packaging` = small library for version comparison. |
| `imageio-ffmpeg>=0.5.0` | • **`imageio-ffmpeg`** = package that installs a bundled FFmpeg.<br> • `>=` = "this or higher".<br> • **Why?** Newer FFmpeg versions are better.<br> |

---

### 🔹 File 2: `config/__init__.py`

**🎯 File purpose:** Ensures **Celery loads the moment Django starts**. Without this file, Celery doesn't know where the tasks are.

```python
from .celery import app as celery_app

__all__ = ("celery_app",)
```

| Line | Explanation |
|------|-------------|
| `from .celery import app as celery_app` | • `from .celery` = "from `celery.py` in this folder". The dot (`.`) = "this folder".<br> • `import app` = "import the `app` object".<br> • `as celery_app` = "call it `celery_app`". `as` = "as".<br> |
| `__all__ = ("celery_app",)` | • `__all__` = "all" (a standard Python variable with two underscores before and after).<br> • `= (...)` = "equals a tuple".<br> • `("celery_app",)` = "a one-element tuple".<br> • **The comma is critical!** Without it, Python thinks it's just parentheses.<br> • **What it does:** "if someone does `import *`, only import `celery_app`".<br> |

**Why here?** Django, when starting, **before anything else** runs the `__init__.py` file in the `config` folder. We use this moment to turn on Celery.

---

### 🔹 File 3: `config/celery.py`

**🎯 File purpose:** **Celery's brain**. Before doing anything, Celery must know where its settings are, where its tasks are, and how to connect to Redis.

```python
"""Celery app for the Video Transcode Pipeline."""

import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

app = Celery("config")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

app.conf.broker_connection_retry_on_startup = True
```

| Line | Explanation |
|------|-------------|
| `"""Celery app for..."""` | • Docstring (explanatory text). Python ignores it but it's useful for documentation. |
| `import os` | • `import` = "import".<br> • `os` = Operating System.<br> • **Purpose:** access to **environment variables**. An environment variable = "a note all programs can read".<br> |
| `from celery import Celery` | • `from` = "from". `celery` = package name.<br> • `import` = "import". `Celery` = a **class**. A class = "a template or map we build instances from".<br> • **Purpose:** imports only the `Celery` class.<br> |
| `os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")` | • `os.environ` = "the OS environment variables". A dictionary (box) that keeps key-value pairs.<br> • `.setdefault(...)` = "set it, but don't touch it if already set". `set` = "set", `default` = "default".<br> • `"DJANGO_SETTINGS_MODULE"` = key name. Means "Django settings module".<br> • `"config.settings"` = value. Means "the file `config/settings.py`".<br> • **Why critical?** Celery starts **before** Django. Django isn't there yet to tell it where settings are.<br> |
| `app = Celery("config")` | • `app` = variable name.<br> • `Celery("config")` = "build a `Celery` instance, name it `"config"`".<br> |
| `app.config_from_object("django.conf:settings", namespace="CELERY")` | • `app.config_from_object(...)` = "read your settings from this source".<br> • `"django.conf:settings"` = "from Django's `settings.py`".<br> • `namespace="CELERY"` = "only keys starting with `CELERY_`".<br> • **Why only `CELERY_`?** Because `settings.py` has many other settings (`SECRET_KEY`, `DEBUG`).<br> |
| `app.autodiscover_tasks()` | • "go find the tasks yourself". Celery looks in every installed app for `tasks.py`.<br> • **Without this line:** Celery doesn't recognize tasks. Worker can't run them.<br> |
| `app.conf.broker_connection_retry_on_startup = True` | • `app.conf` = "Celery settings".<br> • `broker_connection_retry_on_startup` = "retry connecting to the broker on startup".<br> • `= True` = "enable".<br> • **What it does:** if the Worker can't connect to Redis at startup, instead of crashing, it retries.<br> |

> 🔍 **Concept: Broker**
>
> **Broker** = "the queue". Where tasks **wait to be executed**.
>
> **Everyday example:** a mailbox. Letters sit inside until the postman comes.
>
> **In this project:** Redis database 0 = Broker.

---

### 🔹 File 4: `config/settings.py`

**🎯 File purpose:** Full project settings. Django and Celery read from here. New parts vs previous lessons: `MEDIA_URL` and `MEDIA_ROOT` (file storage), `VIDEO_QUALITIES` (transcode qualities), `VIDEO_CHUNK_SIZE` (chunk size), `uploads` and `transcoding` queues.

```python
"""Django settings for the Video Transcode Pipeline."""

from pathlib import Path

from kombu import Queue

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = "django-insecure-video-transcode-dev-key"
DEBUG = True
ALLOWED_HOSTS = ["127.0.0.1", "localhost"]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "videos",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Tehran"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

LOGIN_URL = "/accounts/login/"
LOGIN_REDIRECT_URL = "/"
LOGOUT_REDIRECT_URL = "/accounts/login/"

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

VIDEO_QUALITIES = {
    "1080p": 1080,
    "720p": 720,
    "480p": 480,
}
VIDEO_CHUNK_SIZE = 512 * 1024
VIDEO_LOCK_TTL = 600

CELERY_BROKER_URL = "redis://localhost:6379/0"
CELERY_RESULT_BACKEND = "redis://localhost:6379/1"
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = TIME_ZONE
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True

CELERY_TASK_QUEUES = (
    Queue("uploads"),
    Queue("transcoding"),
    Queue("default"),
)
CELERY_TASK_DEFAULT_QUEUE = "default"

CELERY_TASK_ROUTES = {
    "videos.tasks.finalize_upload": {"queue": "uploads"},
    "videos.tasks.transcode_video": {"queue": "transcoding"},
    "videos.tasks.transcode_quality": {"queue": "transcoding"},
    "videos.tasks.finalize_transcode": {"queue": "transcoding"},
}

CELERY_WORKER_PREFETCH_MULTIPLIER = 1
CELERY_TASK_TRACK_STARTED = True
CELERY_TASK_ACKS_LATE = True
CELERY_RESULT_EXPIRES = 3600
```

| Line | Explanation |
|------|-------------|
| `from pathlib import Path` | • `pathlib` = path-handling library. `Path` = Python's modern path replacement. |
| `from kombu import Queue` | • `kombu` = Celery's sub-library managing queues. `Queue` = the Queue class. |
| `BASE_DIR = Path(__file__).resolve().parent.parent` | • **"project root folder"**. `__file__` = "this settings file". `.resolve()` = "full path". `.parent.parent` = "go up two levels" (from `config/settings.py` → `config/` → root). |
| `SECRET_KEY = "..."` | • "security key". For signing session and CSRF. In production must be secret. |
| `DEBUG = True` | • "development mode". If True, errors show details. In production must be False. |
| `ALLOWED_HOSTS = ["127.0.0.1", "localhost"]` | • "allowed hosts". Can only connect to site from these addresses. |
| `INSTALLED_APPS = [...]` | • "installed apps". List of all apps Django must recognize. <br>• `django.contrib.admin` = "admin panel". <br>• `django.contrib.auth` = "auth" (users, login, passwords). <br>• `django.contrib.contenttypes` = "content type" (base of models). <br>• `django.contrib.sessions` = "sessions". <br>• `django.contrib.messages` = "messages" (flash messages). <br>• `django.contrib.staticfiles` = "static files" (CSS, JS, images). <br>• `videos` = "our app". |
| `MIDDLEWARE = [...]` | • "middlewares". Layers between request and response. Each middleware does a specific job (session, CSRF, auth, ...). |
| `ROOT_URLCONF = "config.urls"` | • "the main URL file". |
| `TEMPLATES = [...]` | • "HTML template settings". `APP_DIRS: True` = "look in each app's templates folder". |
| `WSGI_APPLICATION = "config.wsgi.application"` | • "the WSGI entry point" (server interface). |
| `DATABASES = {...}` | • "database settings". `sqlite3` = "file database". `db.sqlite3` = "file name". sqlite is fine for dev, production → PostgreSQL. |
| `AUTH_PASSWORD_VALIDATORS = [...]` | • "password validators". Four rules: not similar to username, minimum length, not common password, not only digits. |
| `LANGUAGE_CODE = "en-us"` | • "default language". |
| `TIME_ZONE = "Asia/Tehran"` | • "timezone". |
| `USE_I18N = True` | • "multi-language support". |
| `USE_TZ = True` | • "store time with timezone". |
| `STATIC_URL = "static/"` | • "URL for static files". |
| `STATIC_ROOT = BASE_DIR / "staticfiles"` | • "static collection path in production". |
| `DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"` | • "default primary-key type". `BigAutoField` = "large auto-incrementing integer". |
| `LOGIN_URL = "/accounts/login/"` | • "login page URL". `@login_required` redirects here. |
| `LOGIN_REDIRECT_URL = "/"` | • "where to go after login". `/` = dashboard. |
| `LOGOUT_REDIRECT_URL = "/accounts/login/"` | • "where to go after logout". |
| `MEDIA_URL = "/media/"` | • **"URL for media files"**. The browser accesses uploads via `/media/...`. |
| `MEDIA_ROOT = BASE_DIR / "media"` | • **"physical path on disk"**. Files are stored in the `media/` folder (next to `manage.py`). |
| `VIDEO_QUALITIES = {...}` | • **"transcode qualities"**. Dict: key = quality name, value = height (pixels). <br>• `1080p` → height 1080. <br>• `720p` → height 720. <br>• `480p` → height 480. |
| `VIDEO_CHUNK_SIZE = 512 * 1024` | • **"size of each upload chunk"**. 512 × 1024 = 524,288 bytes = 512 KB. |
| `VIDEO_LOCK_TTL = 600` | • **"lock duration per video"**. 600 seconds = 10 minutes. |
| `CELERY_BROKER_URL = "redis://localhost:6379/0"` | • "Broker address". `redis://` = protocol, `localhost` = this machine, `6379` = port, `/0` = database 0. |
| `CELERY_RESULT_BACKEND = "redis://localhost:6379/1"` | • "Result Backend address". `/1` = database 1. |
| `CELERY_ACCEPT_CONTENT = ["json"]` | • "only accept JSON". JSON is a safe text format. |
| `CELERY_TASK_SERIALIZER = "json"` | • "tasks are wrapped in JSON". |
| `CELERY_RESULT_SERIALIZER = "json"` | • "results are stored in JSON". |
| `CELERY_TIMEZONE = TIME_ZONE` | • "same timezone as Django" = `"Asia/Tehran"`. |
| `CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True` | • "if broker unreachable at startup, retry". |
| `CELERY_TASK_QUEUES = (...)` | • "list of queues". Parentheses + commas = "a tuple". |
| `Queue("uploads"),` | • **"uploads queue"**. For upload-related tasks (`finalize_upload`). |
| `Queue("transcoding"),` | • **"transcoding queue"**. For transcode tasks (`transcode_video`, `transcode_quality`, `finalize_transcode`). |
| `Queue("default"),` | • "default queue". |
| `CELERY_TASK_DEFAULT_QUEUE = "default"` | • "if a task doesn't specify a queue, send to `default`". |
| `CELERY_TASK_ROUTES = {...}` | • **"routing"**. A dict: key = task name, value = `{"queue": "..."}`. |
| `"videos.tasks.finalize_upload": {"queue": "uploads"}` | • "task `finalize_upload` → queue `uploads`". |
| `"videos.tasks.transcode_video": {"queue": "transcoding"}` | • "task `transcode_video` → queue `transcoding`". |
| `"videos.tasks.transcode_quality": {"queue": "transcoding"}` | • "task `transcode_quality` → queue `transcoding`". |
| `"videos.tasks.finalize_transcode": {"queue": "transcoding"}` | • "task `finalize_transcode` → queue `transcoding`". |
| `CELERY_WORKER_PREFETCH_MULTIPLIER = 1` | • "each Worker prefetches only one task at a time". Prevents losing tasks on crash. |
| `CELERY_TASK_TRACK_STARTED = True` | • "also track the `STARTED` state". |
| `CELERY_TASK_ACKS_LATE = True` | • **"acknowledge tasks after execution"**. If the Worker crashes, the task returns to the queue. |
| `CELERY_RESULT_EXPIRES = 3600` | • "results expire after 1 hour (3600 seconds)". |

> 🔍 **Concept: MEDIA_ROOT and MEDIA_URL**
>
> **MEDIA_ROOT** = **physical** path on disk where uploaded files are stored (like `C:\...\media\`).
>
> **MEDIA_URL** = **URL** the browser uses to access the files (like `/media/videos/originals/video_1.mp4`).
>
> **Everyday example:** `MEDIA_ROOT` = the warehouse (physical), `MEDIA_URL` = the address on the map (for the customer).
>
> **Difference from `STATIC`:** `STATIC` is for **fixed** project files (CSS, JS) — built by the developer. `MEDIA` is for **user-uploaded** files — built by the user.

---

### 🔹 File 5: `config/urls.py`

**🎯 File purpose:** Main URL map + **serving `media` files** in dev mode.

```python
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("django.contrib.auth.urls")),
    path("", include("videos.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

| Line | Explanation |
|------|-------------|
| `from django.conf import settings` | • "access to settings". |
| `from django.conf.urls.static import static` | • **"the `static` function"** for serving media files in dev. |
| `from django.contrib import admin` | • "Django admin panel". |
| `from django.urls import include, path` | • `path` = "define a route". `include` = "include another app's URLs". |
| `urlpatterns = [` | • "list of URL patterns". |
| `path("admin/", admin.site.urls),` | • "`/admin/` → the admin panel". |
| `path("accounts/", include("django.contrib.auth.urls")),` | • "ready-made auth URLs" (login, logout). |
| `path("", include("videos.urls")),` | • "rest of URLs → from `videos/urls.py`". `""` = "from root". |
| `]` | • "close the list". |
| `if settings.DEBUG:` | • **"only in dev mode (`DEBUG=True`)"**. |
| `urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)` | • **"add a route for media files"**. <br>• `+=` = "add". <br>• `static(...)` = "the static function that builds the routes". <br>• `settings.MEDIA_URL` = "`/media/`". <br>• `document_root=settings.MEDIA_ROOT` = "physical path". <br>• **Why only in `DEBUG`?** In production, Django doesn't serve these files. Nginx or CDN does — faster and more secure. |

---

### 🔹 File 6: `videos/apps.py`

**🎯 File purpose:** **Connect signals**. When Django is ready (`ready()`), import signals so they connect.

```python
from django.apps import AppConfig


class VideosConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "videos"

    def ready(self):
        from . import signals  # noqa: F401
```

| Line | Explanation |
|------|-------------|
| `from django.apps import AppConfig` | • `AppConfig` = "the app settings class". |
| `class VideosConfig(AppConfig):` | • "the settings class for the `videos` app". |
| `default_auto_field = "django.db.models.BigAutoField"` | • "default primary-key type". `BigAutoField` = "large auto-incrementing integer". |
| `name = "videos"` | • "app name". Must match the folder name. |
| `def ready(self):` | • **"when Django is ready, this function runs"**. `ready` = "ready". |
| `from . import signals  # noqa: F401` | • **"import the signals"**. This line runs the `@receiver`s. <br>• `# noqa: F401` = "linter, ignore this unused import". |

---

### 🔹 File 7: `videos/models.py`

**🎯 File purpose:** **The heart of data**. Three models for the video domain.

**🎯 Purpose of each model:**
- **`Video`** — video. Moves through `uploading` → `transcoding` → `published`.
- **`VideoChunk`** — one uploaded chunk. `unique_together(video, chunk_index)` = **Idempotency at DB level**.
- **`VideoQuality`** — one transcoded quality. `unique_together(video, quality_label)` = **Idempotency**.

```python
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
    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.UPLOADING
    )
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
    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.PENDING
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("video", "quality_label")
        ordering = ["quality_label"]

    def __str__(self):
        return f"{self.video_id} @ {self.quality_label} ({self.status})"
```

| Line / Model | Explanation |
|--------------|-------------|
| `from django.contrib.auth.models import User` | • "the `User` model". |
| `from django.db import models` | • "the table tool". |
| **`class Video(models.Model):`** | **"videos table"**. |
| `class Status(models.TextChoices):` | • "status enum". Four states: `uploading`, `transcoding`, `published`, `failed`. |
| `UPLOADING = "uploading", "Uploading"` | • "uploading". DB value = `"uploading"`, display label = `"Uploading"`. |
| `TRANSCODING = "transcoding", "Transcoding"` | • "transcoding". |
| `PUBLISHED = "published", "Published"` | • "published". |
| `FAILED = "failed", "Failed"` | • "failed". |
| `title = models.CharField(max_length=200)` | • "video title". `CharField` = "text column". `max_length=200` = "at most 200 characters". |
| `description = models.TextField(blank=True)` | • "description". `TextField` = "long multi-line text". `blank=True` = "can be empty". |
| `owner = models.ForeignKey(User, ...)` | • **"owner"**. `ForeignKey` = "foreign key". `on_delete=CASCADE` = "if the user is deleted, delete their videos". `related_name="videos"` = "from the user side, `user.videos`". |
| `status = models.CharField(..., default=Status.UPLOADING)` | • "status". `default=Status.UPLOADING` = "default: uploading". |
| `file_size = models.BigIntegerField(default=0)` | • **"file size (bytes)"**. `BigIntegerField` = "large integer" (for big files). `default=0` = "default zero". |
| `chunk_size = models.PositiveIntegerField(default=0)` | • **"size per chunk (bytes)"**. `PositiveIntegerField` = "positive integer". |
| `total_chunks = models.PositiveIntegerField(default=0)` | • **"total number of chunks"**. |
| `original_file = models.FileField(upload_to="videos/originals/", blank=True)` | • **"the combined original file"**. `FileField` = "file field". `upload_to="videos/originals/"` = "where to store". `blank=True` = "initially empty". |
| `published_at = models.DateTimeField(null=True, blank=True)` | • "publish time". Initially empty. |
| `created_at = models.DateTimeField(auto_now_add=True)` | • "creation time". `auto_now_add=True` = "set current time when row is created". |
| `class Meta: ordering = ["-created_at"]` | • "newest first". `-` = "descending". |
| `def __str__(self): return f"{self.title} ({self.status})"` | • "display: e.g. `"My Video (uploading)"`". |
| **`class VideoChunk(models.Model):`** | **"chunks table"**. |
| `video = models.ForeignKey(Video, ...)` | • "the related video". `related_name="chunks"` = "from the video side, `video.chunks`". |
| `chunk_index = models.PositiveIntegerField()` | • **"chunk index"**. Starts at 0. |
| `file = models.FileField(upload_to="videos/chunks/")` | • **"chunk file"**. |
| `created_at = models.DateTimeField(auto_now_add=True)` | • "creation time". |
| `class Meta: unique_together = ("video", "chunk_index")` | • **"composite unique constraint"**. "Each video, per chunk index, has only one row". If a chunk is re-uploaded, it's not created again → **Idempotency**. |
| `ordering = ["chunk_index"]` | • "ordered by chunk index". |
| `def __str__(self): return f"Chunk {self.chunk_index} of video {self.video_id}"` | • "display". |
| **`class VideoQuality(models.Model):`** | **"quality variants table"**. |
| `class Status(models.TextChoices):` | • "status enum". Four states: `pending`, `processing`, `ready`, `failed`. |
| `PENDING = "pending", "Pending"` | • "waiting". |
| `PROCESSING = "processing", "Processing"` | • "processing". |
| `READY = "ready", "Ready"` | • "ready". |
| `FAILED = "failed", "Failed"` | • "failed". |
| `video = models.ForeignKey(Video, ...)` | • "the related video". `related_name="qualities"` = "from the video side, `video.qualities`". |
| `quality_label = models.CharField(max_length=16)` | • **"quality name"** (e.g. `"1080p"`, `"720p"`, `"480p"`). |
| `file = models.FileField(upload_to="videos/qualities/", blank=True)` | • **"the transcoded file"**. Initially empty. |
| `status = models.CharField(..., default=Status.PENDING)` | • "status". `default=Status.PENDING` = "default: waiting". |
| `created_at = models.DateTimeField(auto_now_add=True)` | • "creation time". |
| `class Meta: unique_together = ("video", "quality_label")` | • **"composite unique constraint"**. "Each video, per quality, has only one `VideoQuality`". Prevents duplicate transcode. |
| `ordering = ["quality_label"]` | • "ordered by quality name". |
| `def __str__(self): return f"{self.video_id} @ {self.quality_label} ({self.status})"` | • "display: e.g. `"1 @ 1080p (ready)"`". |

> 🔍 **Concept: `FileField` and `upload_to`**
>
> **`FileField`** = a DB column that stores the **path** to a file, while the **file itself** is stored on **disk** (in `MEDIA_ROOT`).
>
> **`upload_to="videos/originals/"`** = files are stored in the `media/videos/originals/` folder.
>
> **Example:** `video.original_file.path` = physical path on disk. `video.original_file.url` = URL (like `/media/videos/originals/video_1.mp4`).

> 🔍 **Concept: Idempotency with `unique_together`**
>
> **Idempotency** = "if an operation runs multiple times, it produces the same result as running it once".
>
> **Everyday example:** "set my balance to 1000" = idempotent (run twice, still 1000). But "add 1000 to my balance" = non-idempotent (run twice, 2000).
>
> **In this project:** `unique_together = ("video", "chunk_index")` on `VideoChunk`. If a chunk is re-uploaded, `get_or_create` says "already exists" → no new row.

---

### 🔹 File 8: `videos/admin.py`

**🎯 File purpose:** Register models in the admin panel (for debugging).

```python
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
```

| Line | Explanation |
|------|-------------|
| `from django.contrib import admin` | • "the admin tool". |
| `from .models import Video, VideoChunk, VideoQuality` | • "three models from `models.py` in this folder". |
| `@admin.register(Video)` | • **"register this class in the admin panel"**. |
| `list_display = ("title", "owner", "status", "file_size", "total_chunks", "created_at")` | • "table columns in the admin panel". |
| `list_filter = ("status",)` | • "filters beside the table". |
| `search_fields = ("title", "owner__username")` | • "search fields". `owner__username` = "from FK `owner`, field `username`". |
| `@admin.register(VideoChunk)` | • "register `VideoChunk`". |
| `list_display = ("video", "chunk_index", "created_at")` | • "table columns". |
| `list_filter = ("video",)` | • "filter by video". |
| `@admin.register(VideoQuality)` | • "register `VideoQuality`". |
| `list_display = ("video", "quality_label", "status", "created_at")` | • "table columns". |
| `list_filter = ("status", "quality_label")` | • "filters". |

---

### 🔹 File 9: `videos/signals.py`

**🎯 File purpose:** **Two signals**: (1) cleanup chunk files on delete (2) DLQ for failed tasks.

```python
"""Signals: cleanup chunk files on delete + DLQ."""

from celery.signals import task_failure
from django.db.models.signals import post_delete
from django.dispatch import receiver

from .models import VideoChunk


@receiver(post_delete, sender=VideoChunk)
def delete_chunk_file(sender, instance, **kwargs):
    if instance.file:
        try:
            instance.file.delete(save=False)
        except Exception:
            pass


@task_failure.connect
def on_task_failure(sender=None, task_id=None, exception=None, **kwargs):
    if sender is None or exception is None:
        return
    from .tasks import push_failure_to_dlq
    push_failure_to_dlq(sender.name, task_id or "", exception)
```

| Line | Explanation |
|------|-------------|
| `from celery.signals import task_failure` | • **"the `task_failure` signal"**. Fires whenever a task fails. |
| `from django.db.models.signals import post_delete` | • **"the `post_delete` signal"**. Fires after a row is deleted from DB. |
| `from django.dispatch import receiver` | • **"`@receiver` decorator"**. For connecting to signals. |
| `from .models import VideoChunk` | • "the `VideoChunk` model". |
| `@receiver(post_delete, sender=VideoChunk)` | • **"connect this function to the `post_delete` signal on `VideoChunk`"**. `sender=VideoChunk` = "only when `VideoChunk` is deleted". |
| `def delete_chunk_file(sender, instance, **kwargs):` | • "handler function". `sender` = "the model". `instance` = "the deleted row". `**kwargs` = "the rest". |
| `if instance.file:` | • "if it has a file...". |
| `try: instance.file.delete(save=False)` | • "...delete the file". `save=False` = "don't touch the row, just the file". |
| `except Exception: pass` | • "on error, ignore". |
| `@task_failure.connect` | • **"subscribe to the `task_failure` signal"**. Fires whenever a task fails. |
| `def on_task_failure(sender=None, task_id=None, exception=None, **kwargs):` | • "signal parameters". `sender` = "the task". `task_id` = "the ID". `exception` = "the error". |
| `if sender is None or exception is None: return` | • "if not enough info, return". **Guard.** |
| `from .tasks import push_failure_to_dlq` | • "import inside the function" — prevents circular import. |
| `push_failure_to_dlq(sender.name, task_id or "", exception)` | • "go to DLQ". `task_id or ""` = "if None, empty string". |

> 🔍 **Concept: Signal**
>
> **Signal** = "event". When something happens in Django, it fires a **signal**. Any code listening gets notified.
>
> **Everyday example:** a fire alarm. The alarm is a **signal**. Anyone who hears it reacts.
>
> **In this project:** with `post_delete` on `VideoChunk`, when a row is deleted, the file is deleted too. With `task_failure`, errors go to DLQ.

---

### 🔹 File 10: `videos/services/redis_client.py`

**🎯 File purpose:** **Shared Redis client**. All services (`lock`, `progress`) use this so they don't create duplicate clients.

```python
"""Shared Redis client."""

import redis
from django.conf import settings


def get_redis() -> redis.Redis:
    return redis.Redis.from_url(settings.CELERY_BROKER_URL, decode_responses=True)
```

| Line | Explanation |
|------|-------------|
| `import redis` | • **"the Redis client for Python"**. |
| `from django.conf import settings` | • "project settings". |
| `def get_redis() -> redis.Redis:` | • "function returning a client". `-> redis.Redis` = "returns: a Redis client". |
| `return redis.Redis.from_url(settings.CELERY_BROKER_URL, decode_responses=True)` | • `from_url` = "from a URL". <br>• `settings.CELERY_BROKER_URL` = "`redis://localhost:6379/0`". <br>• `decode_responses=True` = "auto-decode bytes to text". Without this, `r.get("k")` returns `b"v"` not `"v"`. |

---

### 🔹 File 11: `videos/services/lock.py`

**🎯 File purpose:** **Distributed Lock** — prevents double-transcode. If two Workers try to transcode the same video at once, only one wins.

```python
"""Distributed lock per video (prevents double-transcode)."""

from django.conf import settings

from .redis_client import get_redis


def acquire(video_id: int) -> bool:
    client = get_redis()
    return bool(
        client.set(
            f"videos:lock:{video_id}",
            "1",
            nx=True,
            ex=settings.VIDEO_LOCK_TTL,
        )
    )


def release(video_id: int) -> None:
    client = get_redis()
    client.delete(f"videos:lock:{video_id}")
```

| Line | Explanation |
|------|-------------|
| `from django.conf import settings` | • "settings". |
| `from .redis_client import get_redis` | • "Redis connection". |
| `def acquire(video_id: int) -> bool:` | • "acquire the lock". `video_id` = "video ID". |
| `client = get_redis()` | • "connect". |
| `return bool(client.set(...))` | • "`SET` with `NX` and `EX`" — an atomic command. <br>• `nx=True` = "only if it doesn't exist". <br>• `ex=600` = "TTL 600 seconds (10 minutes)". <br>• `bool()` = "convert to `True/False`". |
| `f"videos:lock:{video_id}"` | • "key name". E.g. `videos:lock:1`. |
| `def release(video_id: int) -> None:` | • "release the lock". |
| `client.delete(f"videos:lock:{video_id}")` | • "delete the key". |

> 🔍 **Concept: Distributed Lock**
>
> **Distributed Lock** = "a lock all Workers can see".
>
> **The problem:** two Workers try to transcode the same video. Both call `transcode_quality`. **Who wins?**
>
> **The fix:** before transcoding, each Worker tries to acquire the lock. **Only one succeeds.**
>
> **Why TTL?** If a Worker crashes without releasing the lock, it stays locked **forever**. With `ex=600`, it auto-releases after 10 minutes.

---

### 🔹 File 12: `videos/services/progress.py`

**🎯 File purpose:** **Redis Hash for transcode progress**. Each video has a Hash: `transcoded`, `total`, `status`.

**🎯 Purpose of each function:**
- **`start`** — start: initialize Hash with `transcoded=0`, `total=N`, `status="transcoding"`.
- **`increment`** — increment `transcoded`. **Atomic** with `HINCRBY`.
- **`finish`** — mark end: `status="finished"`.
- **`get`** — read all fields. For status API.

```python
"""Redis Hash for transcode progress."""

from .redis_client import get_redis


def _key(video_id: int) -> str:
    return f"videos:progress:{video_id}"


def start(video_id: int, total: int) -> None:
    client = get_redis()
    client.hset(
        _key(video_id),
        mapping={"transcoded": 0, "total": total, "status": "transcoding"},
    )
    client.expire(_key(video_id), 3600)


def increment(video_id: int) -> None:
    client = get_redis()
    client.hincrby(_key(video_id), "transcoded", 1)


def finish(video_id: int) -> None:
    client = get_redis()
    client.hset(_key(video_id), "status", "finished")


def get(video_id: int) -> dict:
    client = get_redis()
    return client.hgetall(_key(video_id))
```

| Line | Explanation |
|------|-------------|
| `from .redis_client import get_redis` | • "Redis connection". |
| `def _key(video_id: int) -> str:` | • "key name". `_` = "internal, don't call from outside". |
| `return f"videos:progress:{video_id}"` | • "e.g. `videos:progress:1`". |
| `def start(video_id: int, total: int) -> None:` | • "start stats". `total` = "total qualities". |
| `client = get_redis()` | • "connect". |
| `client.hset(_key(video_id), mapping={...})` | • **"store multiple Hash fields"**. <br>• `hset` = "store multiple fields". <br>• `mapping` = "a dict". <br>• `transcoded=0` = "0 transcoded". <br>• `total=N` = "N total". <br>• `status="transcoding"` = "running". |
| `client.expire(_key(video_id), 3600)` | • "TTL 1 hour". If no longer used, gets cleaned up. |
| `def increment(video_id: int) -> None:` | • "increment counter". |
| `client.hincrby(_key(video_id), "transcoded", 1)` | • **"`HINCRBY` = increment a field"**. `+1` on `transcoded`. **Atomic** — two Workers at once don't collide. |
| `def finish(video_id: int) -> None:` | • "finish". |
| `client.hset(_key(video_id), "status", "finished")` | • "set status". |
| `def get(video_id: int) -> dict:` | • "get stats". |
| `return client.hgetall(_key(video_id))` | • **"all fields"**. Returns a dict. |

---

### 🔹 File 13: `videos/services/ffmpeg_runner.py`

**🎯 File purpose:** **FFmpeg wrapper** — transcode video with `imageio-ffmpeg`.

**🎯 Purpose of each function:**
- **`get_ffmpeg_exe()`** — return path to the FFmpeg binary.
- **`transcode(input_path, output_path, height)`** — transcode video to `height`.

```python
"""FFmpeg wrapper for transcoding via imageio-ffmpeg."""

import subprocess
from pathlib import Path

import imageio_ffmpeg


def get_ffmpeg_exe() -> str:
    """Return path to the bundled FFmpeg binary."""
    return imageio_ffmpeg.get_ffmpeg_exe()


def transcode(input_path: str, output_path: str, height: int) -> None:
    """Transcode input video to `height` using H.264 + AAC."""
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    ffmpeg = get_ffmpeg_exe()
    cmd = [
        ffmpeg,
        "-y",
        "-i", input_path,
        "-vf", f"scale=-2:{height}",
        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-c:a", "aac",
        output_path,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        tail = (result.stderr or "")[-500:]
        raise RuntimeError(f"FFmpeg failed: {tail}")
```

| Line | Explanation |
|------|-------------|
| `import subprocess` | • **"the `subprocess` module"**. For running external programs (like FFmpeg) from Python. |
| `from pathlib import Path` | • "`Path`" for working with paths. |
| `import imageio_ffmpeg` | • **"the `imageio-ffmpeg` package"**. Installs a bundled FFmpeg. |
| `def get_ffmpeg_exe() -> str:` | • "function returning the FFmpeg binary path". |
| `return imageio_ffmpeg.get_ffmpeg_exe()` | • **"get the binary path"**. E.g. `C:\Users\...\ffmpeg-win64.exe`. |
| `def transcode(input_path: str, output_path: str, height: int) -> None:` | • "the transcode function". `input_path` = "input path". `output_path` = "output path". `height` = "target height (e.g. 720)". |
| `Path(output_path).parent.mkdir(parents=True, exist_ok=True)` | • "create the output folder if missing". `parents=True` = "create parent folders too". `exist_ok=True` = "don't error if exists". |
| `ffmpeg = get_ffmpeg_exe()` | • "the FFmpeg binary path". |
| `cmd = [...]` | • **"list of FFmpeg arguments"**. |
| `ffmpeg,` | • "the program itself". |
| `"-y",` | • **"`-y` = Overwrite"**. If the output file exists, overwrite (without asking). |
| `"-i", input_path,` | • **"`-i` = Input"**. The input file. |
| `"-vf", f"scale=-2:{height}",` | • **"`-vf` = Video Filter"**. `scale=-2:{height}` = "resize to height `height`, width auto". `-2` = "width must be a multiple of 2" (required by libx264). |
| `"-c:v", "libx264",` | • **"`-c:v` = Codec Video"**. `libx264` = "H.264 codec" — industry standard. |
| `"-preset", "ultrafast",` | • **"`-preset` = Preset"**. `ultrafast` = "fastest mode" (lower quality, 3–5× faster). For dev. In production → `veryfast` or `medium`. |
| `"-c:a", "aac",` | • **"`-c:a` = Codec Audio"**. `aac` = "AAC codec" — standard audio. |
| `output_path,` | • "the output path". |
| `result = subprocess.run(cmd, capture_output=True, text=True)` | • **"run FFmpeg"**. <br>• `capture_output=True` = "capture output (instead of printing to terminal)". <br>• `text=True` = "as text". |
| `if result.returncode != 0:` | • "if exit code is non-zero (i.e. error)...". |
| `tail = (result.stderr or "")[-500:]` | • "last 500 chars of the error". `-500:` = "last 500". |
| `raise RuntimeError(f"FFmpeg failed: {tail}")` | • "raise `RuntimeError` with the error message". `autoretry_for` catches it. |

---

### 🔹 File 14: `videos/tasks.py`

**🎯 File purpose:** **The heart of the project**. Four main tasks that form the whole pipeline.

**🎯 Purpose of each task:**
- **`finalize_upload`** — after all chunks: atomic transition `uploading` → `transcoding`, combine chunks into `original_file`, delete chunks, then `transcode_video`.
- **`transcode_video`** — Chord: fan-out to all qualities + `finalize_transcode` callback. Also `start`s Progress.
- **`transcode_quality`** — transcode one quality with FFmpeg (idempotent, locked, retries).
- **`finalize_transcode`** — Chord callback: mark video `published`, release lock.

**Helper `push_failure_to_dlq`:** sends errors to `videos:dlq` list in Redis.

```python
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
    updated = Video.objects.filter(
        pk=video_id, status=Video.Status.UPLOADING
    ).update(status=Video.Status.TRANSCODING)
    if not updated:
        return f"Video {video_id} not in uploading state"

    try:
        video = Video.objects.get(pk=video_id)
        chunks = video.chunks.order_by("chunk_index")
        if chunks.count() != video.total_chunks:
            raise ValueError(
                f"Incomplete: {chunks.count()}/{video.total_chunks} chunks"
            )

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


@shared_task(
    bind=True,
    autoretry_for=(Exception,),
    max_retries=2,
    retry_backoff=True,
    acks_late=True,
)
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
```

| Line | Explanation |
|------|-------------|
| `import logging` | • "logging tool". For recording debug messages. |
| `from pathlib import Path` | • "`Path`" for working with paths. |
| `from celery import chord, shared_task` | • `chord` = "combination of `group` + `callback`". <br>• `shared_task` = "task decorator". |
| `from django.conf import settings` | • "settings". |
| `from django.utils import timezone` | • `timezone.now()` = "current time with timezone". |
| `from .models import Video, VideoQuality` | • "two models". |
| `from .services import ffmpeg_runner, lock, progress` | • "three services". |
| `logger = logging.getLogger(__name__)` | • "logger". `__name__` = "this module's name". |
| **`finalize_upload`** | • "the chunk-combine task". |
| `@shared_task` | • "task decorator". |
| `def finalize_upload(video_id: int) -> str:` | • "the task function". |
| `updated = Video.objects.filter(pk=video_id, status=Video.Status.UPLOADING).update(status=Video.Status.TRANSCODING)` | • **"atomic transition"**. Only if `status` is currently `UPLOADING`, change to `TRANSCODING`. `updated` = "number of updated rows". If `0`, someone else did it first. |
| `if not updated: return f"Video {video_id} not in uploading state"` | • **"if someone else won, return"**. Prevents double-transcode. |
| `try:` | • "try". |
| `video = Video.objects.get(pk=video_id)` | • "get the video". |
| `chunks = video.chunks.order_by("chunk_index")` | • "chunks, sorted by index". |
| `if chunks.count() != video.total_chunks: raise ValueError(...)` | • "if not all chunks arrived, raise". `total_chunks` = "expected total". |
| `originals_dir = Path(settings.MEDIA_ROOT) / "videos" / "originals"` | • "the `originals` folder". `/` = "path operator". |
| `originals_dir.mkdir(parents=True, exist_ok=True)` | • "create the folder if missing". |
| `original_path = originals_dir / f"video_{video_id}.mp4"` | • "the original file path". E.g. `media/videos/originals/video_1.mp4`. |
| `with open(original_path, "wb") as out:` | • "open the output file for writing". `"wb"` = "write binary". `with` = "auto-close the file". |
| `for chunk in chunks:` | • "loop over chunks". |
| `with open(chunk.file.path, "rb") as cf:` | • "open the chunk file". `"rb"` = "read binary". |
| `out.write(cf.read())` | • **"write the chunk content into the original"**. `cf.read()` = "read the whole content". |
| `video.original_file.name = f"videos/originals/video_{video_id}.mp4"` | • **"store the relative path in the DB"**. `FileField` stores only the relative path, not the file. |
| `video.save(update_fields=["original_file"])` | • "save. Only the `original_file` field". |
| `chunks.delete()` | • **"delete chunks from the DB"**. `post_delete` signal deletes the files too. |
| `transcode_video.delay(video_id)` | • **"Fan-out to the next task"**. `.delay()` = "send and return". |
| `return f"Video {video_id} finalized"` | • "message". |
| `except Exception:` | • "on error...". |
| `Video.objects.filter(pk=video_id).update(status=Video.Status.UPLOADING)` | • "...revert to `UPLOADING`". User can retry. |
| `logger.exception("finalize_upload failed for %s", video_id)` | • "log it". |
| `raise` | • "re-raise" — `autoretry` catches it. |
| **`transcode_video`** | • "the Fan-out task". |
| `@shared_task(bind=True)` | • "decorator". `bind=True` = "`self` for accessing `request`". |
| `try: video = Video.objects.get(pk=video_id)` | • "get the video". |
| `except Video.DoesNotExist: return ...` | • "if absent, return". |
| `if not lock.acquire(video_id): return ...` | • **"if the lock is held, return"**. |
| `qualities = list(settings.VIDEO_QUALITIES.keys())` | • "list of quality names". E.g. `["1080p", "720p", "480p"]`. |
| `for q in qualities: VideoQuality.objects.get_or_create(...)` | • "for each quality, create a `VideoQuality` row if missing". |
| `progress.start(video_id, total=len(qualities))` | • **"start stats"**. Redis Hash. |
| `header = [transcode_quality.s(video_id, q) for q in qualities]` | • **"`.s` = signature"**. List of tasks not yet run. |
| `chord(header)(finalize_transcode.s(video_id))` | • **"`Chord`: all header tasks, then callback"**. |
| `return f"Dispatched ..."` | • "message". |
| **`transcode_quality`** | • "transcode one quality". |
| `@shared_task(bind=True, autoretry_for=(Exception,), max_retries=2, retry_backoff=True, acks_late=True)` | • "decorator". `autoretry_for` = "auto retry on any error". `max_retries=2` = "at most 2 times". `retry_backoff=True` = "space out attempts". `acks_late=True` = "ack after execution". |
| `def transcode_quality(self, video_id: int, quality_label: str) -> str:` | • "the task function". |
| `try: video = ...; quality = ...` | • "get both". |
| `except (Video.DoesNotExist, VideoQuality.DoesNotExist): return ...` | • "if either absent, return". |
| `if quality.status == VideoQuality.Status.READY: return ...` | • **"if already transcoded, skip"**. Idempotency. |
| `quality.status = VideoQuality.Status.PROCESSING` | • "mark `processing`". |
| `quality.save(update_fields=["status"])` | • "save". |
| `height = settings.VIDEO_QUALITIES[quality_label]` | • "target height from settings". E.g. for `"720p"` → `720`. |
| `input_path = video.original_file.path` | • **"physical path of the original file"**. `.path` = "path on disk". |
| `output_dir = Path(settings.MEDIA_ROOT) / "videos" / "qualities"` | • "the output folder". |
| `output_dir.mkdir(parents=True, exist_ok=True)` | • "create if missing". |
| `output_path = output_dir / f"video_{video_id}_{quality_label}.mp4"` | • "the output file path". E.g. `video_1_1080p.mp4`. |
| `try:` | • "try". |
| `ffmpeg_runner.transcode(input_path, str(output_path), height)` | • **"transcode"**. `str(output_path)` = "convert to string" (since `Path` needs `str`). |
| `quality.file.name = f"videos/qualities/..."` | • "store the relative path in the DB". |
| `quality.status = VideoQuality.Status.READY` | • "mark `ready`". |
| `quality.save(update_fields=["file", "status"])` | • "save". |
| `progress.increment(video_id)` | • **"counter +1"**. Redis Hash. |
| `return f"Transcoded {video_id} to {quality_label}"` | • "message". |
| `except Exception:` | • "on error...". |
| `quality.status = VideoQuality.Status.FAILED` | • "...failed". |
| `quality.save(update_fields=["status"])` | • "save". |
| `raise` | • "re-raise". |
| **`finalize_transcode`** | • "Chord callback". |
| `@shared_task def finalize_transcode(results, video_id: int) -> str:` | • "callback". `results` = "list of outputs from all `transcode_quality` tasks". |
| `try: video = Video.objects.get(pk=video_id)` | • "get the video". |
| `except Video.DoesNotExist: return ...` | • "if absent, return". |
| `video.status = Video.Status.PUBLISHED` | • "mark `published`". |
| `video.published_at = timezone.now()` | • "publish time". |
| `video.save(update_fields=["status", "published_at"])` | • "save". |
| `progress.finish(video_id)` | • "finish stats". |
| `lock.release(video_id)` | • "release the lock". |
| `return f"Video {video_id} published"` | • "message". |
| **`push_failure_to_dlq`** | • "the DLQ function". |
| `def push_failure_to_dlq(task_name: str, task_id: str, exc: Exception) -> None:` | • "the DLQ function". |
| `from .services.redis_client import get_redis` | • "import inside the function" — prevents circular. |
| `client = get_redis()` | • "connect". |
| `client.lpush("videos:dlq", f"{task_name}\|{task_id}\|{...}")` | • **"`LPUSH` = add to the head of a list"**. `dlq` = "dead-letter queue". `\|` = "separator". `type(exc).__name__` = "exception class name". |
| `client.ltrim("videos:dlq", 0, 499)` | • **"only the last 500"**. Prevents Redis from filling up. |
| `except Exception: logger.exception(...)` | • "on error, log". |

> 🔍 **Concept: Chord**
>
> **Chord** = "`group` + `callback`".
>
> **Everyday example:** turn on 3 washing machines at once; when all finish, dry the clothes.
>
> **In this project:** `chord([transcode_quality.s(vid, q) for q in qualities])(finalize_transcode.s(vid))` — three `transcode_quality` tasks in parallel, then `finalize_transcode`.

> 🔍 **Concept: `.s()` = signature**
>
> **`.s()`** = "build a signature" = "build a task **without** running it".
>
> **`.delay()`** = "build it and send it to the queue".
>
> **`.s()`** = "just build it" (for Canvas).

> 🔍 **Concept: Atomic transition**
>
> **"Atomic transition"** = "only change if it's currently in the right state".
>
> **Code:** `Video.objects.filter(pk=video_id, status=UPLOADING).update(status=TRANSCODING)`.
>
> **Why?** If two Workers call `finalize_upload` at the same time, only the **first** wins the UPDATE (because `status` was still `UPLOADING`). The second gets `updated=0` and returns early. **No double-transcode.**

---

### 🔹 File 15: `videos/views.py`

**🎯 File purpose:** UI views (`dashboard`, `upload_page`, `video_detail`).

```python
"""UI views: dashboard, upload page, video detail."""

from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render

from .models import Video


@login_required
def dashboard(request):
    videos = Video.objects.filter(owner=request.user).order_by("-created_at")
    return render(request, "videos/dashboard.html", {"videos": videos})


@login_required
def upload_page(request):
    return render(request, "videos/upload.html")


@login_required
def video_detail(request, video_id):
    video = get_object_or_404(Video, pk=video_id, owner=request.user)
    qualities = video.qualities.all()
    return render(
        request,
        "videos/video_detail.html",
        {"video": video, "qualities": qualities},
    )
```

| Line | Explanation |
|------|-------------|
| `from django.contrib.auth.decorators import login_required` | • "the `@login_required` decorator". |
| `from django.shortcuts import get_object_or_404, render` | • `get_object_or_404` = "get or 404". <br>• `render` = "render template". |
| `from .models import Video` | • "the `Video` model". |
| `@login_required` | • "only logged-in users". |
| `def dashboard(request):` | • "the dashboard view". |
| `videos = Video.objects.filter(owner=request.user).order_by("-created_at")` | • **"this user's videos"**. `filter(owner=request.user)` = "only the user's own". `order_by("-created_at")` = "newest first". |
| `return render(request, "videos/dashboard.html", {"videos": videos})` | • "render template with context". |
| `@login_required def upload_page(request):` | • "the upload page view". |
| `return render(request, "videos/upload.html")` | • "render template". |
| `@login_required def video_detail(request, video_id):` | • "the video detail view". |
| `video = get_object_or_404(Video, pk=video_id, owner=request.user)` | • **"get the video, but only if it belongs to the user"**. Protection — user A can't see user B's video. |
| `qualities = video.qualities.all()` | • "all qualities". `video.qualities` = "`related_name`". |
| `return render(...)` | • "render template with context". |

---

### 🔹 File 16: `videos/api.py`

**🎯 File purpose:** **API endpoints** for upload and polling.

**🎯 Purpose of each endpoint:**
- **`api_init`** — start upload: create a `Video`, return `chunk_size` and `total_chunks`.
- **`api_chunk`** — receive one chunk (idempotent). If last chunk, `finalize_upload.delay()`.
- **`api_status`** — upload + transcode progress (JSON for polling).

```python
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
```

| Line | Explanation |
|------|-------------|
| `import json` | • "the `JSON` module" — for reading the request body. |
| `import math` | • "the math module" — for `math.ceil` (round up). |
| `from django.conf import settings` | • "settings". |
| `from django.contrib.auth.decorators import login_required` | • "the `@login_required` decorator". |
| `from django.http import JsonResponse` | • "JSON response". |
| `from django.shortcuts import get_object_or_404` | • "get or 404". |
| `from django.views.decorators.http import require_GET, require_POST` | • "the `require_GET` / `require_POST` decorators". |
| `from .models import Video, VideoChunk, VideoQuality` | • "three models". |
| `from .services import progress` | • "the Redis progress service". |
| `from .tasks import finalize_upload` | • "the `finalize_upload` task". |
| **`api_init`** | • "the upload-start endpoint". |
| `@login_required @require_POST` | • "only logged-in user" + "POST only". |
| `def api_init(request):` | • "the view function". |
| `try: data = json.loads(request.body)` | • "read the body as JSON". `request.body` = "the request content". |
| `except (ValueError, TypeError): return JsonResponse({"error": "invalid JSON"}, status=400)` | • "if JSON is invalid, 400". |
| `title = (data.get("title") or "").strip()` | • "title". `or ""` = "if None, empty string". `.strip()` = "trim whitespace". |
| `description = (data.get("description") or "").strip()` | • "description". |
| `file_size = int(data.get("file_size") or 0)` | • "file size as int". |
| `if not title or file_size <= 0: return JsonResponse(...)` | • "if title is empty or size invalid, 400". |
| `chunk_size = settings.VIDEO_CHUNK_SIZE` | • "chunk size from settings" (512 KB). |
| `total_chunks = math.ceil(file_size / chunk_size)` | • **"total chunks"**. `math.ceil` = "round up". E.g. 1.2 → 2. |
| `video = Video.objects.create(...)` | • "create a new `Video`". |
| `return JsonResponse({...})` | • "JSON response with `video_id`, `chunk_size`, `total_chunks`". |
| **`api_chunk`** | • "the chunk-receive endpoint". |
| `@login_required @require_POST` | • "only logged-in user" + "POST only". |
| `def api_chunk(request, video_id: int):` | • "the view function". `video_id` = "video ID from URL". |
| `video = get_object_or_404(Video, pk=video_id, owner=request.user)` | • "get the video, only if it belongs to the user". |
| `if video.status != Video.Status.UPLOADING: return ...` | • "if not uploading, 400". |
| `try: chunk_index = int(request.POST.get("chunk_index", -1))` | • "chunk index from POST". `-1` = "invalid default". |
| `except (TypeError, ValueError): return JsonResponse({"error": "invalid chunk_index"}, status=400)` | • "if not a number, 400". |
| `if chunk_index < 0 or chunk_index >= video.total_chunks: return ...` | • "if out of range, 400". |
| `file = request.FILES.get("file")` | • **"the chunk file"**. `request.FILES` = "uploaded files". |
| `if not file: return ...` | • "if no file, 400". |
| `chunk, created = VideoChunk.objects.get_or_create(video=video, chunk_index=chunk_index, defaults={"file": file})` | • **"`get_or_create`" = "get if exists, else create"**. `defaults` = "if created, use these values". **Idempotency**. |
| `received = video.chunks.count()` | • "number of chunks received so far". |
| `complete = received == video.total_chunks` | • "are all chunks in?". |
| `if complete: finalize_upload.delay(video.id)` | • **"if all chunks are in, send `finalize_upload` to the queue"**. |
| `return JsonResponse({...})` | • "response with `chunk_index`, `received`, `total`, `complete`, `was_duplicate`". `was_duplicate = not created` = "was it a duplicate?". |
| **`api_status`** | • "the status endpoint". |
| `@login_required @require_GET` | • "only logged-in user" + "GET only". |
| `video = get_object_or_404(...)` | • "get the video". |
| `uploaded = video.chunks.count()` | • "chunks received". |
| `transcoded = video.qualities.filter(status=VideoQuality.Status.READY).count()` | • "transcoded qualities". |
| `total_qualities = video.qualities.count()` | • "total qualities". |
| `return JsonResponse({...})` | • "JSON response". `redis_progress` = "stats from Redis Hash". |

---

### 🔹 File 17: `videos/urls.py`

**🎯 File purpose:** URL map for the `videos` app with **`videos` namespace**.

```python
from django.urls import path

from . import api, views

app_name = "videos"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("upload/", views.upload_page, name="upload"),
    path("videos/<int:video_id>/", views.video_detail, name="video_detail"),
    path("api/init/", api.api_init, name="api_init"),
    path("api/<int:video_id>/chunk/", api.api_chunk, name="api_chunk"),
    path("api/<int:video_id>/status/", api.api_status, name="api_status"),
]
```

| Line | Explanation |
|------|-------------|
| `from django.urls import path` | • "the `path` function". |
| `from . import api, views` | • "the `api` and `views` modules". |
| `app_name = "videos"` | • **"namespace"**. For `{% url 'videos:dashboard' %}`. |
| `path("", views.dashboard, name="dashboard")` | • "`/` → dashboard". |
| `path("upload/", views.upload_page, name="upload")` | • "`/upload/` → upload page". |
| `path("videos/<int:video_id>/", ...)` | • "`/videos/<id>/` → video detail". `<int:video_id>` = "integer parameter". |
| `path("api/init/", ...)` | • "`/api/init/` → start upload". |
| `path("api/<int:video_id>/chunk/", ...)` | • "`/api/<id>/chunk/` → receive chunk". |
| `path("api/<int:video_id>/status/", ...)` | • "`/api/<id>/status/` → status". |

---

### 🔹 File 18: `videos/management/commands/create_test_video.py`

**🎯 File purpose:** **Build a test video** with `imageio-ffmpeg` for experiments.

**🎯 Why?** So the user doesn't need a real video. It builds a synthetic video from `testsrc` (color pattern) + `sine` (sine wave audio).

```python
"""Generate a test video file using imageio-ffmpeg."""

import subprocess
from pathlib import Path

import imageio_ffmpeg
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Create a test video file for chunked upload testing."

    def add_arguments(self, parser):
        parser.add_argument("--output", default="test_video.mp4")
        parser.add_argument("--duration", type=int, default=5)
        parser.add_argument("--size", default="640x360")
        parser.add_argument("--bitrate", default="500k",
                            help="Higher bitrate = bigger file = more chunks.")

    def handle(self, *args, **options):
        output = options["output"]
        duration = options["duration"]
        size = options["size"]
        bitrate = options["bitrate"]

        ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
        cmd = [
            ffmpeg,
            "-y",
            "-f", "lavfi", "-i", f"testsrc=duration={duration}:size={size}:rate=24",
            "-f", "lavfi", "-i", f"sine=frequency=440:duration={duration}",
            "-c:v", "libx264",
            "-preset", "ultrafast",
            "-b:v", bitrate,
            "-c:a", "aac",
            "-b:a", "96k",
            "-t", str(duration),
            output,
        ]
        subprocess.run(cmd, check=True, capture_output=True)
        path = Path(output).resolve()
        size_mb = path.stat().st_size / (1024 * 1024)
        self.stdout.write(self.style.SUCCESS(f"Created {path} ({size_mb:.2f} MB)"))
```

| Line | Explanation |
|------|-------------|
| `import subprocess` | • "the `subprocess` module". |
| `from pathlib import Path` | • "`Path`" for paths. |
| `import imageio_ffmpeg` | • "the `imageio-ffmpeg` package". |
| `from django.core.management.base import BaseCommand` | • **"the command base class"**. Django finds files in `commands/*.py` itself. |
| `class Command(BaseCommand):` | • **"the command class"**. |
| `help = "Create a test video..."` | • "command description". Shown via `python manage.py help create_test_video`. |
| `def add_arguments(self, parser):` | • "method to add CLI arguments". `parser` = "the `argparse` parser". |
| `parser.add_argument("--output", default="test_video.mp4")` | • "`--output` argument". Default `test_video.mp4`. |
| `parser.add_argument("--duration", type=int, default=5)` | • "video duration (seconds)". Default 5. |
| `parser.add_argument("--size", default="640x360")` | • "video dimensions". Default `640x360`. |
| `parser.add_argument("--bitrate", default="500k", ...)` | • **"bitrate"**. `help` = "description". `500k` = "500 kbps". Higher = bigger file = more chunks. |
| `def handle(self, *args, **options):` | • **"the main method"**. Django calls this when you run `python manage.py create_test_video`. |
| `output = options["output"]` | • "value of `--output`". |
| `duration = options["duration"]` | • "value of `--duration`". |
| `size = options["size"]` | • "value of `--size`". |
| `bitrate = options["bitrate"]` | • "value of `--bitrate`". |
| `ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()` | • "the FFmpeg binary path". |
| `cmd = [...]` | • "list of FFmpeg arguments". |
| `ffmpeg,` | • "the program itself". |
| `"-y",` | • "overwrite". |
| `"-f", "lavfi", "-i", f"testsrc=duration={duration}:size={size}:rate=24",` | • **"`-f lavfi` = `libavfilter` input"**. A synthetic input. `testsrc` = "animated color pattern + text". `duration` = "duration". `size` = "dimensions". `rate=24` = "24 frames per second". |
| `"-f", "lavfi", "-i", f"sine=frequency=440:duration={duration}",` | • **"sine wave audio"**. `sine` = "sine wave". `frequency=440` = "440 Hz (A)". `duration` = "duration". |
| `"-c:v", "libx264",` | • "video codec: H.264". |
| `"-preset", "ultrafast",` | • "fastest mode". |
| `"-b:v", bitrate,` | • **"`-b:v` = Bitrate Video"**. "Video bitrate". |
| `"-c:a", "aac",` | • "audio codec: AAC". |
| `"-b:a", "96k",` | • "audio bitrate: 96 kbps". |
| `"-t", str(duration),` | • **"`-t` = Duration"**. "Output duration". |
| `output,` | • "output path". |
| `subprocess.run(cmd, check=True, capture_output=True)` | • **"run FFmpeg"**. `check=True` = "if exit code is non-zero, raise". |
| `path = Path(output).resolve()` | • "the full path". |
| `size_mb = path.stat().st_size / (1024 * 1024)` | • "size in MB". `st_size` = "file size". |
| `self.stdout.write(self.style.SUCCESS(...))` | • "print a green message". `:.2f` = "2 decimal places". |

---

### 🔹 File 19: `videos/templates/videos/base.html`

**🎯 File purpose:** **Base template**. Header + nav + footer.

```html
{% load static %}
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{% block title %}VideoHub{% endblock %}</title>
  <link rel="stylesheet" href="{% static 'videos/videos.css' %}">
</head>
<body>
  <header class="topbar">
    <a href="{% url 'videos:dashboard' %}" class="brand">VideoHub</a>
    <nav>
      {% if user.is_authenticated %}
        <a href="{% url 'videos:upload' %}">Upload</a>
        <span class="muted">{{ user.username }}</span>
        <form method="post" action="{% url 'logout' %}" class="inline">
          {% csrf_token %}
          <button type="submit" class="link-btn">Log out</button>
        </form>
      {% else %}
        <a href="{% url 'login' %}">Log in</a>
      {% endif %}
    </nav>
  </header>
  <main class="container">{% block content %}{% endblock %}</main>
  <footer class="footer"><small>Lesson 20 — Video Transcode Pipeline</small></footer>
</body>
</html>
```

| Line | Explanation |
|------|-------------|
| `{% load static %}` | • "load the static library". For `{% static %}`. |
| `<!doctype html>` | • "tell the browser this is HTML5". |
| `<html lang="en">` | • "the document root, language English". |
| `<meta charset="utf-8">` | • "UTF-8 encoding". |
| `<title>{% block title %}VideoHub{% endblock %}</title>` | • "page title". `block` = "replaceable block". |
| `{% static 'videos/videos.css' %}` | • **"CSS file path"**. |
| `<a href="{% url 'videos:dashboard' %}" class="brand">VideoHub</a>` | • "link to dashboard". `{% url 'videos:dashboard' %}` = "reverse URL". |
| `{% if user.is_authenticated %}` | • "if the user is logged in". |
| `<a href="{% url 'videos:upload' %}">Upload</a>` | • "upload link". |
| `{{ user.username }}` | • "username". |
| `<form method="post" action="{% url 'logout' %}">` | • "POST form for logout". |
| `{% csrf_token %}` | • "CSRF token". |
| `<button type="submit">Log out</button>` | • "button". |
| `{% else %}<a href="{% url 'login' %}">Log in</a>{% endif %}` | • "if not logged in, login link". |
| `{% block content %}{% endblock %}` | • "content block". Child template fills this. |
| `<footer class="footer">` | • "footer". |

---

### 🔹 File 20: `videos/templates/videos/dashboard.html`

**🎯 File purpose:** Show the user's video list.

```html
{% extends "videos/base.html" %}
{% block title %}My Videos — VideoHub{% endblock %}
{% block content %}
<h1>My Videos</h1>
<p><a href="{% url 'videos:upload' %}" class="btn">+ Upload new video</a></p>

{% if videos %}
<table class="table">
  <thead><tr><th>Title</th><th>Status</th><th>Created</th><th></th></tr></thead>
  <tbody>
    {% for v in videos %}
      <tr>
        <td>{{ v.title }}</td>
        <td><span class="badge badge-{{ v.status }}">{{ v.status }}</span></td>
        <td>{{ v.created_at|date:"Y-m-d H:i" }}</td>
        <td><a href="{% url 'videos:video_detail' v.id %}" class="btn">View</a></td>
      </tr>
    {% endfor %}
  </tbody>
</table>
{% else %}
<p class="empty">No videos yet. Upload your first one!</p>
{% endif %}
{% endblock %}
```

| Line | Explanation |
|------|-------------|
| `{% extends "videos/base.html" %}` | • "inherit from the base template". |
| `{% block content %}` | • "start content block". |
| `<h1>My Videos</h1>` | • "main heading". |
| `<a href="{% url 'videos:upload' %}" class="btn">+ Upload new video</a>` | • "upload link". |
| `{% if videos %}` | • "if there are videos". |
| `{% for v in videos %}` | • "loop over videos". |
| `{{ v.title }}` | • "title". |
| `<span class="badge badge-{{ v.status }}">{{ v.status }}</span>` | • **"badge with dynamic class"**. E.g. `badge-uploading`, `badge-published`. |
| `{{ v.created_at\|date:"Y-m-d H:i" }}` | • **"time format"**. `\|date` = Django filter. Output: e.g. `2026-12-19 22:15`. |
| `<a href="{% url 'videos:video_detail' v.id %}" class="btn">View</a>` | • "detail link". |
| `{% else %}<p class="empty">No videos yet. Upload your first one!</p>{% endif %}` | • "if no videos, message". |

---

### 🔹 File 21: `videos/templates/videos/upload.html`

**🎯 File purpose:** **Upload form + chunking JS**. This is the most important page — sends the file piece by piece + shows upload and transcode progress.

```html
{% extends "videos/base.html" %}
{% block title %}Upload — VideoHub{% endblock %}
{% block content %}
<h1>Upload a video</h1>

<form id="upload-form" class="form">
  <p>
    <label>Title<br><input type="text" id="title" required></label>
  </p>
  <p>
    <label>Description<br><textarea id="description" rows="3"></textarea></label>
  </p>
  <p>
    <label>Video file<br><input type="file" id="file" accept="video/*" required></label>
  </p>
  <button type="submit" class="btn" id="upload-btn">Upload</button>
</form>

<div id="upload-status" class="progress-block" style="display:none">
  <p id="upload-text">Starting...</p>
  <div class="progress-bar"><div class="progress-fill" id="upload-fill"></div></div>
</div>

<div id="transcode-status" class="progress-block" style="display:none">
  <p id="transcode-text">Transcoding...</p>
  <div class="progress-bar"><div class="progress-fill" id="transcode-fill"></div></div>
  <p><a href="#" id="video-link" class="btn">View video</a></p>
</div>

<script>
const csrftoken = (function() {
  const m = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/);
  return m ? decodeURIComponent(m[1]) : '';
})();

document.getElementById('upload-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const title = document.getElementById('title').value.trim();
  const description = document.getElementById('description').value.trim();
  const file = document.getElementById('file').files[0];
  if (!file) return;

  document.getElementById('upload-status').style.display = 'block';
  document.getElementById('upload-text').textContent = 'Initializing...';
  document.getElementById('upload-btn').disabled = true;

  const initRes = await fetch('/api/init/', {
    method: 'POST',
    headers: {'Content-Type': 'application/json', 'X-CSRFToken': csrftoken},
    body: JSON.stringify({title, description, file_size: file.size}),
  });
  const initData = await initRes.json();
  if (!initRes.ok) {
    document.getElementById('upload-text').textContent = 'Error: ' + (initData.error || 'unknown');
    return;
  }

  const {video_id, chunk_size, total_chunks} = initData;

  for (let i = 0; i < total_chunks; i++) {
    const start = i * chunk_size;
    const end = Math.min(start + chunk_size, file.size);
    const blob = file.slice(start, end);

    const fd = new FormData();
    fd.append('chunk_index', i);
    fd.append('file', blob, `chunk_${i}.part`);

    const res = await fetch(`/api/${video_id}/chunk/`, {
      method: 'POST',
      headers: {'X-CSRFToken': csrftoken},
      body: fd,
    });
    const data = await res.json();
    if (!res.ok) {
      document.getElementById('upload-text').textContent = 'Error: ' + (data.error || 'unknown');
      return;
    }
    const percent = (data.received / data.total) * 100;
    document.getElementById('upload-fill').style.width = percent + '%';
    document.getElementById('upload-text').textContent = `${percent.toFixed(0)}% (${data.received}/${data.total} chunks)`;
  }

  document.getElementById('upload-text').textContent = 'Upload complete. Transcode starting...';
  document.getElementById('transcode-status').style.display = 'block';
  document.getElementById('video-link').href = `/videos/${video_id}/`;

  async function pollStatus() {
    const res = await fetch(`/api/${video_id}/status/`, {headers: {'X-CSRFToken': csrftoken}});
    const data = await res.json();

    if (data.status === 'published') {
      document.getElementById('transcode-text').textContent = 'Done! Published.';
      document.getElementById('transcode-fill').style.width = '100%';
      return;
    }
    if (data.status === 'failed') {
      document.getElementById('transcode-text').textContent = 'Transcode failed.';
      return;
    }
    const total = data.total_qualities || 1;
    const percent = (data.transcoded_qualities / total) * 100;
    document.getElementById('transcode-fill').style.width = percent + '%';
    document.getElementById('transcode-text').textContent =
      `Transcoding: ${data.transcoded_qualities}/${total} qualities (${data.status})`;
    setTimeout(pollStatus, 2000);
  }
  pollStatus();
});
</script>
{% endblock %}
```

| Part | Explanation |
|------|-------------|
| `<form id="upload-form" class="form">` | • "form". `id` for JS. |
| `<input type="text" id="title" required>` | • "title field". `required` = "mandatory". |
| `<textarea id="description" rows="3">` | • "description, 3 lines". |
| `<input type="file" id="file" accept="video/*" required>` | • "file field". `accept="video/*"` = "videos only". |
| `<div id="upload-status" ... style="display:none">` | • "upload progress section". Hidden initially (`display:none`). |
| `<div class="progress-bar">` | • "progress bar". |
| `<div class="progress-fill" id="upload-fill">` | • "filled portion". `width` set by JS. |
| `const csrftoken = ...` | • **"read `csrftoken` from `cookie`"**. Django stores the token in a cookie. `match(...)` = "search with regex". `decodeURIComponent` = "decode". |
| `document.getElementById('upload-form').addEventListener('submit', async (e) => {...})` | • **"listen for form submit"**. `e.preventDefault()` = "prevent the default (submit the form)". `async` = "async function that can use `await`". |
| `const title = ...` | • "title value". `.trim()` = "trim whitespace". |
| `const file = document.getElementById('file').files[0]` | • "the selected file". `files[0]` = "first file". |
| `if (!file) return;` | • "if no file, return". |
| `document.getElementById('upload-status').style.display = 'block'` | • "show the progress section". |
| `document.getElementById('upload-btn').disabled = true` | • "disable the upload button". Prevents double click. |
| `const initRes = await fetch('/api/init/', {...})` | • **"POST to `/api/init/`"**. `await` = "wait for response". `fetch` = "HTTP request". `headers` = "`Content-Type: application/json`" + "`X-CSRFToken`". `body` = "JSON data". |
| `const initData = await initRes.json()` | • "parse the response as JSON". |
| `if (!initRes.ok) { ...; return; }` | • "if error, show message and return". |
| `const {video_id, chunk_size, total_chunks} = initData` | • **"destructuring"**. Extract values from `initData`. |
| `for (let i = 0; i < total_chunks; i++) { ... }` | • **"loop over chunks"**. |
| `const start = i * chunk_size;` | • "start byte". |
| `const end = Math.min(start + chunk_size, file.size);` | • "end byte". `Math.min` = "min". |
| `const blob = file.slice(start, end);` | • **"slice the file"**. `slice` = "a portion of the file". |
| `const fd = new FormData();` | • "`FormData`" = "form data structure". |
| `fd.append('chunk_index', i);` | • "add chunk index". |
| `fd.append('file', blob, 'chunk_i.part');` | • "add the file". Third arg = "file name". |
| `const res = await fetch('/api/${video_id}/chunk/', {...})` | • **"POST to `/api/<id>/chunk/`"**. `body: fd` = "FormData body". |
| `if (!res.ok) { ...; return; }` | • "if error, return". |
| `const percent = (data.received / data.total) * 100;` | • "progress percent". |
| `document.getElementById('upload-fill').style.width = percent + '%';` | • **"set the bar width"**. E.g. `50%`. |
| `document.getElementById('upload-text').textContent = ...` | • "progress text". `toFixed(0)` = "0 decimals". |
| `document.getElementById('transcode-status').style.display = 'block'` | • "show the transcode section". |
| `document.getElementById('video-link').href = '/videos/${video_id}/'` | • "link to the video page". |
| `async function pollStatus() { ... }` | • **"the polling function"**. Every 2 seconds, fetches status. |
| `const res = await fetch('/api/${video_id}/status/', ...)` | • "GET to `/api/<id>/status/`". |
| `if (data.status === 'published') { ...; return; }` | • "if published, show message and return". |
| `if (data.status === 'failed') { ...; return; }` | • "if failed, show message". |
| `const total = data.total_qualities \|\| 1;` | • "total qualities". `\|\| 1` = "if zero, 1". Prevents divide-by-zero. |
| `const percent = (data.transcoded_qualities / total) * 100;` | • "transcode progress percent". |
| `setTimeout(pollStatus, 2000);` | • **"wait 2 seconds, then `pollStatus` again"**. |

---

### 🔹 File 22: `videos/templates/videos/video_detail.html`

**🎯 File purpose:** Show the video + quality downloads.

```html
{% extends "videos/base.html" %}
{% block title %}{{ video.title }} — VideoHub{% endblock %}
{% block content %}
<h1>{{ video.title }}</h1>
<p class="muted">{{ video.description|default:"" }}</p>
<p><span class="badge badge-{{ video.status }}">{{ video.status }}</span></p>

{% if video.original_file %}
<h2>Original</h2>
<video controls width="640" src="{{ video.original_file.url }}"></video>
{% endif %}

<h2>Qualities</h2>
{% if qualities %}
<table class="table">
  <thead><tr><th>Quality</th><th>Status</th><th></th></tr></thead>
  <tbody>
    {% for q in qualities %}
      <tr>
        <td>{{ q.quality_label }}</td>
        <td><span class="badge badge-{{ q.status }}">{{ q.status }}</span></td>
        <td>
          {% if q.file %}
            <a href="{{ q.file.url }}" target="_blank" class="btn">Download</a>
          {% endif %}
        </td>
      </tr>
    {% endfor %}
  </tbody>
</table>
{% else %}
<p class="empty">No qualities yet.</p>
{% endif %}
{% endblock %}
```

| Line | Explanation |
|------|-------------|
| `{{ video.description\|default:"" }}` | • "description". `\|default:""` = "if empty, empty string". |
| `<span class="badge badge-{{ video.status }}">{{ video.status }}</span>` | • "badge with dynamic class". |
| `{% if video.original_file %}` | • "if it has an original file". |
| `<video controls width="640" src="{{ video.original_file.url }}"></video>` | • **"video player"**. `controls` = "play buttons". `src` = "file URL". `width="640"` = "width". |
| `{% for q in qualities %}` | • "loop over qualities". |
| `{{ q.quality_label }}` | • "quality name" (e.g. `1080p`). |
| `{% if q.file %}<a href="{{ q.file.url }}" target="_blank">Download</a>{% endif %}` | • "if it has a file, download link". `target="_blank"` = "new tab". |

---

### 🔹 File 23: `videos/templates/registration/login.html`

**🎯 File purpose:** Simple login template (Django builds the form itself).

```html
{% extends "videos/base.html" %}
{% block title %}Log in — VideoHub{% endblock %}
{% block content %}
<h1>Log in</h1>
<form method="post" class="form">
  {% csrf_token %}
  {{ form.as_p }}
  <button type="submit" class="btn">Log in</button>
</form>
{% endblock %}
```

| Line | Explanation |
|------|-------------|
| `{{ form.as_p }}` | • **"form with paragraphs"**. Django builds the login form from `django.contrib.auth.urls`. |
| `{% csrf_token %}` | • "CSRF token". |

---

### 🔹 File 24: `videos/static/videos/videos.css`

**🎯 File purpose:** Raw CSS. No Bootstrap, no Tailwind.

```css
* { box-sizing: border-box; }
body { margin: 0; font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; background: #f6f7fb; color: #1f2330; min-height: 100vh; display: flex; flex-direction: column; }
.topbar { display: flex; align-items: center; justify-content: space-between; padding: 12px 24px; background: #1f2330; color: #fff; }
.topbar .brand { color: #ffb648; font-weight: 700; text-decoration: none; font-size: 1.1rem; }
.topbar nav { display: flex; align-items: center; gap: 14px; }
.topbar nav a { color: #ffb648; text-decoration: none; }
.muted { color: #9aa0aa; }
.inline { display: inline; margin: 0; }
.link-btn { background: none; border: none; color: #ffb648; cursor: pointer; font: inherit; padding: 0; text-decoration: underline; }
.container { flex: 1; max-width: 1000px; margin: 0 auto; padding: 32px 24px; width: 100%; }
.table { width: 100%; border-collapse: collapse; background: #fff; border-radius: 8px; overflow: hidden; box-shadow: 0 1px 3px rgba(0,0,0,0.06); }
.table th, .table td { padding: 10px 14px; text-align: left; border-bottom: 1px solid #eef0f4; }
.table th { background: #f1f3f9; font-size: 0.85rem; text-transform: uppercase; color: #4a5060; }
.badge { display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 0.75rem; background: #e6f0ff; color: #1e40af; }
.badge-uploading, .badge-pending { background: #fff2cc; color: #8a6100; }
.badge-transcoding, .badge-processing { background: #e0e7ff; color: #3730a3; }
.badge-published, .badge-ready { background: #d4f5d5; color: #146b2c; }
.badge-failed { background: #fbd5d5; color: #7a1f1f; }
.btn { display: inline-block; padding: 6px 12px; border-radius: 6px; background: #1f2330; color: #fff; text-decoration: none; font-size: 0.9rem; border: none; cursor: pointer; }
.btn:hover { background: #363c52; }
.btn:disabled { opacity: 0.6; cursor: not-allowed; }
.form { background: #fff; padding: 20px; border-radius: 8px; max-width: 600px; box-shadow: 0 1px 3px rgba(0,0,0,0.06); }
.form p { margin: 0 0 12px; }
.form input[type="text"], .form textarea { width: 100%; padding: 8px 10px; border: 1px solid #ccd2dd; border-radius: 6px; font: inherit; }
.progress-block { background: #fff; padding: 16px; border-radius: 8px; margin-top: 16px; box-shadow: 0 1px 3px rgba(0,0,0,0.06); }
.progress-bar { width: 100%; height: 24px; background: #e5e7eb; border-radius: 12px; overflow: hidden; }
.progress-fill { height: 100%; background: linear-gradient(90deg, #0066cc, #00b4d8); width: 0%; transition: width 0.3s ease; }
.empty { padding: 16px; background: #fff; border-radius: 8px; text-align: center; color: #6b7280; }
.footer { padding: 16px 24px; text-align: center; color: #6b7280; }
```

| Line | Explanation |
|------|-------------|
| `* { box-sizing: border-box; }` | • "border and padding inside width". |
| `body { display: flex; flex-direction: column; min-height: 100vh; }` | • "page stuck to the bottom". |
| `.container { flex: 1; ... }` | • "container fills remaining space". Footer sticks to bottom. |
| `.badge-uploading { background: #fff2cc; ... }` | • "yellow for `uploading`". |
| `.badge-transcoding { background: #e0e7ff; ... }` | • "blue for `transcoding`". |
| `.badge-published { background: #d4f5d5; ... }` | • "green for `published`". |
| `.badge-failed { background: #fbd5d5; ... }` | • "red for `failed`". |
| `.progress-bar { width: 100%; height: 24px; ... }` | • "progress bar". |
| `.progress-fill { width: 0%; transition: width 0.3s ease; }` | • **"filled portion"**. `width: 0%` = "initially empty". `transition` = "smooth width change over 0.3s". |
| `.btn:disabled { opacity: 0.6; cursor: not-allowed; }` | • "disabled button". `opacity: 0.6` = "semi-transparent". `cursor: not-allowed` = "forbidden mouse cursor". |

---

## 🚀 Part 5: Run and Test

### Terminal 1 — Setup

```powershell
cd projects/20-video-transcode-chunked-upload
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py makemigrations videos
python manage.py migrate
python manage.py createsuperuser
```

**Generate a test video:**

```powershell
# Small (fast)
python manage.py create_test_video --duration 5 --size 640x360 --bitrate 500k

# Bigger (real chunked upload)
python manage.py create_test_video --duration 5 --size 1280x720 --bitrate 1500k
```

### Terminal 2 — Django

```powershell
python manage.py runserver
```

### Terminal 3 — Worker (Windows: `--pool=threads`)

```powershell
celery -A config worker -l info -Q uploads,transcoding,default --pool=threads --concurrency=3
```

> **Why `--pool=threads`?** Each `transcode_quality` task calls `subprocess.run(ffmpeg)`. Python releases the GIL during `subprocess`, so threads **really run in parallel**. `--pool=solo` is sequential (~3× slower).

### Test 1 — Upload a small video

1. Log in at `http://127.0.0.1:8000/accounts/login/`
2. Go to `/upload/`
3. Fill the form, pick `test_video.mp4`
4. Click **Upload**

**Expected:**
- Upload progress bar fills: `0% → 100%`
- Then transcode progress bar: `0/3 → 3/3`
- Then "Done! Published."

### Test 2 — Check the pipeline in Worker

**Expected in the Worker terminal:**

```
Task videos.tasks.finalize_upload[...] succeeded: 'Video 1 finalized'
Task videos.tasks.transcode_video[...] succeeded: 'Dispatched 3 qualities for 1'
Task videos.tasks.transcode_quality[...] succeeded: 'Transcoded 1 to 1080p'
Task videos.tasks.transcode_quality[...] succeeded: 'Transcoded 1 to 720p'
Task videos.tasks.transcode_quality[...] succeeded: 'Transcoded 1 to 480p'
Task videos.tasks.finalize_transcode[...] succeeded: 'Video 1 published'
```

### Test 3 — Check the filesystem

- `media/videos/originals/video_1.mp4` — combined original ✅
- `media/videos/qualities/video_1_1080p.mp4`, `video_1_720p.mp4`, `video_1_480p.mp4` — 3 qualities ✅
- `media/videos/chunks/` — **empty** (chunks deleted after combine) ✅

### Test 4 — Check the admin

- `/admin/videos/video/` → `status=published`
- `/admin/videos/videoquality/` → 3 rows with `status=ready`

### Test 5 — Verify chunked upload

If you used the bigger file (`--bitrate 1500k`), the browser sends **2 chunks**. Check `media/videos/chunks/` **during** upload (before `finalize_upload`): 2 files.

### Test 6 — Idempotency

Re-upload the same chunk → `get_or_create` says "already exists" → `was_duplicate: true`. No duplicate file.

---

## ✅ Success Checklist

- [ ] `memurai-cli ping` → `PONG`
- [ ] `python manage.py migrate` without errors
- [ ] `create_test_video` creates a file
- [ ] Worker with `--pool=threads --concurrency=3`
- [ ] Test 1: upload from `/upload/` → progress bars
- [ ] Test 2: Worker logs complete
- [ ] Test 3: files in place, `chunks/` empty
- [ ] Test 4: Admin: video `published`, 3 qualities `ready`
- [ ] Test 5: bigger file → 2+ chunks
- [ ] Test 6: Idempotency

---

## ⚠️ Important Notes

### 1. Windows: Worker with `--pool=threads --concurrency=3`

Default `prefork` doesn't work on Windows. Two options:

- `--pool=threads --concurrency=3` — **parallel** (3 qualities at once) ✅ recommended
- `--pool=solo` — sequential (~3× slower)

### 2. Why transcode is slow (expected, not a bug)

FFmpeg is **CPU-bound**. A 5-second 720p video on a laptop → 30–180 seconds per quality. 3 qualities in parallel → 2–3 minutes total. **Normal.**

### 3. `-preset ultrafast` vs `-preset veryfast`

- `veryfast` — good quality, slower
- `ultrafast` — lower quality, **3–5× faster**

In `dev`: `ultrafast`. In `production`: `veryfast` or `medium`.

### 4. Django 5.0.x + Python 3.14 = admin crash

`Django < 5.2.8` crashes on `Python 3.14`. Upgrade to `>=5.2.8`.

### 5. The DB is the source of truth, not Redis

- **Chunk idempotency**: `unique_together(video, chunk_index)` in the DB
- **Quality idempotency**: `unique_together(video, quality_label)`
- Redis is used only for **lock** and **progress**

### 6. Atomic transition in `finalize_upload`

`Video.objects.filter(pk=video_id, status=UPLOADING).update(status=TRANSCODING)`

**Why?** If two Workers call `finalize_upload` at the same time, only the first wins the UPDATE. The second gets `updated=0` and returns early. **No double-transcode.**

### 7. Cleanup chunks via signal

When `finalize_upload` calls `chunks.delete()`, the `post_delete` signal deletes each chunk file from disk. **Without the signal, files would linger forever.**

---

## 🧠 Summary

### What did this project teach us?

1. **Chunked Upload** — split the file client-side, send N requests, combine server-side.
2. **Resume capability** — `unique_together(video, chunk_index)` + `get_or_create`.
3. **Parallel transcode via Chord** — `chord([transcode_quality.s(...)])(finalize_transcode.s(...))`.
4. **Atomic transition** — `filter(...).update(...)` — only one Worker wins.
5. **Distributed Lock** — `SET NX EX` per video.
6. **Idempotency** — `unique_together(video, chunk_index)` and `(video, quality_label)`.
7. **Progress in Redis Hash** — `HSET` + `HINCRBY`.
8. **File cleanup via signal** — `post_delete` on `VideoChunk`.
9. **`subprocess` + threads** — `subprocess.run()` releases the GIL, `--pool=threads` is truly parallel.
10. **`imageio-ffmpeg`** — bundled FFmpeg.
11. **Retry + `acks_late`** — `autoretry_for`, `max_retries=2`.
12. **DLQ via signals** — `task_failure` → `videos:dlq`.

---

## ⚠️ Security Note

| Setting | Current (dev) | Production requirement |
|---------|---------------|------------------------|
| `SECRET_KEY` | Hard-coded | Random secret in `.env` |
| `DEBUG` | `True` | `False` |
| Redis auth | None | Password + `bind 127.0.0.1` |
| `MEDIA_ROOT` | Local disk | S3 / MinIO / GCS |
| Upload validation | None | MIME + size + virus scan |
| Chunk size | 512 KB | 5–10 MB |
| Transcode preset | `ultrafast` | `veryfast`/`medium` |

**Covered in Lessons 28–32 (Deployment).**

---

## ⏭ Next Lesson

**Lesson 21 — PDF/Excel Report Generation**

File: `en/21-pdf-excel-report-generation/README.md`

**Before the next lesson:** build Project 20 once more from scratch and **type the code yourself** (don't copy). Repetition lodges the material deeply in your mind.
