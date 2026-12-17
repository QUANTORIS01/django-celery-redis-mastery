[🇮🇷 فارسی](/fa/18-web-scraping-pipeline/README.md)

# Lesson 18 — Web Scraping Pipeline (Freelance Radar)

## 🎯 Goal of This Lesson

By the end of this lesson:

- You'll understand what **web scraping** is and why a data pipeline needs it.
- You'll learn **every line of every file**, word by word, with nothing skipped.
- You'll review every Celery and Redis concept **right where it's used**, with everyday examples.
- You'll learn external packages (`requests`, `feedparser`, `redis`) **from scratch**.
- You'll learn how to implement `Chord`, `Beat`, `Rate Limit`, `Distributed Lock`, `Retry`, `Idempotency`, and `DLQ` in a real project.

---

## 🧠 Part 1: What Is This Project? (Everyday Story)

### Imagine...

You own a **freelance platform** (like Upwork, Freelancer, or a local one). Your users are **freelancers**.

Every morning, freelancers wake up and have to browse several sites looking for projects matching their skills. **This takes hours.**

**The solution?** A system that **automatically** browses all the sites, collects the projects, matches them against each user's skills, and shows **only relevant** projects.

### What's the problem?

Three core problems:

- **1. It's slow:** Scraping each site takes 5–15 seconds. If it runs inside the user's request, the page hangs for 10 seconds.
- **2. It's error-prone:** The network drops, the target site returns 503, the IP gets blocked. We need **Retry**.
- **3. It's repetitive:** If we scrape every 5 minutes, the same projects get stored 100 times. We need **Dedup**.

**The solution?** Celery + Redis.

---

## ⚠️ Legal Note (Very Important!)

Before writing any code:

- **Many sites** (Upwork, Fiverr, Freelancer, etc.) **forbid scraping** in their **Terms of Service**.
- Scraping these sites can lead to **IP blocking**, **account ban**, or even **legal action**.
- **The right approach in production:** First check for an **official API**, then **RSS** or **Sitemap**, and if none exist, read **robots.txt** and respect **Rate Limit**.
- In this lesson, for an **ethical demo**, we use sites with **public APIs**: `Remotive` and `Jobicy`, plus a `MockScraper` for offline testing.

---

## 🛠️ What Do We Build?

1. `Skill` model — skills
2. `UserProfile` model — user profile
3. `Source` model — sources
4. `RawPost` model — scraped posts
5. `Match` model — matches
6. Scrapers (Mock, Remotive, Jobicy, RSS)
7. Redis services (Dedup, Rate Limit, Lock, Progress)
8. Matching engine (Skill Extractor + Matcher)
9. Celery tasks (Chord, Beat, DLQ)
10. User dashboard + admin action

---

## 🧰 Prerequisites

### 1. Python 3.10 or higher

```powershell
python --version
```

**Expected:** something like `Python 3.14.0`.

### 2. Redis running

```bash
memurai-cli ping
```

**Expected:** `PONG`.

### 3. Django 5.2.8 or higher (important!)

⚠️ **Warning:** If you're using **Python 3.14**, Django 5.0.x **crashes** with `AttributeError: 'super' object has no attribute 'dicts'`. Django must be `>=5.2.8`.

### 4. Windows: Celery Worker needs `--pool=solo`

⚠️ **Second warning:** On Windows, Celery's default worker (`prefork`) does not work. You must use `--pool=solo`.

---

## 📁 Project Structure

```
18-freelance-radar/
├── requirements.txt
├── manage.py
├── config/
│   ├── __init__.py
│   ├── celery.py
│   ├── settings.py
│   └── urls.py
├── accounts/
│   ├── models.py
│   ├── admin.py
│   └── migrations/
└── radar/
    ├── models.py
    ├── admin.py
    ├── tasks.py
    ├── signals.py
    ├── apps.py
    ├── scrapers/
    │   ├── base.py
    │   ├── mock.py
    │   ├── remotive.py
    │   ├── jobicy.py
    │   ├── rss.py
    │   └── registry.py
    ├── services/
    │   ├── redis_client.py
    │   ├── dedup.py
    │   ├── rate_limit.py
    │   ├── lock.py
    │   ├── progress.py
    │   ├── skill_extractor.py
    │   └── matcher.py
    ├── management/commands/
    │   ├── seed_skills.py
    │   └── seed_sources.py
    ├── templates/radar/
    │   ├── base.html
    │   ├── dashboard.html
    │   └── registration/login.html
    ├── static/radar/css/radar.css
    ├── views.py
    └── urls.py
```

---

## 🛠️ Part 2: Build the Project, Step by Step

### Step 1: Folder and venv

```powershell
cd projects
mkdir 18-freelance-radar
cd 18-freelance-radar
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**Word-by-word:**

- `cd projects` = "go into the `projects` folder". `cd` = Change Directory.
- `mkdir 18-freelance-radar` = "create a new folder". `mkdir` = Make Directory.
- `python -m venv .venv` = "create a virtual environment". `python` = Python, `-m` = module, `venv` = virtual environment, `.venv` = folder name.
- `.venv\Scripts\Activate.ps1` = "activate it". From now on, every `pip install` goes into `.venv`.

### Step 2: Create the project and apps

```powershell
django-admin startproject config .
python manage.py startapp accounts
python manage.py startapp radar
```

**Explanation:**

- `django-admin startproject config .` = "create a Django project named `config` in this folder". The dot (`.`) = "right here".
- `python manage.py startapp accounts` = "create the `accounts` app". An app = "a specific part of the project".
- `python manage.py startapp radar` = "create the `radar` app".

### Step 3: Additional folders

```powershell
mkdir radar\scrapers
mkdir radar\services
mkdir radar\templates\radar
mkdir radar\templates\registration
mkdir radar\static\radar\css
mkdir radar\management
mkdir radar\management\commands
type nul > radar\scrapers\__init__.py
type nul > radar\services\__init__.py
type nul > radar\management\__init__.py
type nul > radar\management\commands\__init__.py
type nul > radar\urls.py
type nul > radar\views.py
type nul > radar\tasks.py
```

**Explanation:**

- `mkdir radar\scrapers` = "scrapers folder".
- `mkdir radar\services` = "services folder".
- `mkdir radar\templates\radar` = "template folder". Per our convention, inside the app itself.
- `mkdir radar\templates\registration` = "login folder". Django **itself** looks here for its default login form.
- `type nul > ...\__init__.py` = "create an empty file". Python needs every folder to have an `__init__.py` to recognize it as a "package".

---

## 💻 Part 3: Code, **Line by Line, Word by Word**

### 🔹 File 1: `requirements.txt`

```text
Django>=5.2.8,<5.3
celery==5.4.0
redis>=6.1.0
packaging==24.2
requests==2.32.3
feedparser==6.0.11
```

**What is this file?** Like a **shopping list** for a supermarket. Before the project works, some packages must be installed. This file says which ones.

**Line by line:**

| Line | Explanation |
|------|-------------|
| `Django>=5.2.8,<5.3` | • `Django` = name of the web framework.<br> • `>=` = "greater than or equal".<br> • `5.2.8` = minimum version.<br> • `,` = "and".<br> • `<5.3` = "less than 5.3".<br> • **Why a range?** Because 5.2.8 works with Python 3.14, but 5.3 might change behavior.<br> |
| `celery==5.4.0` | • `celery` = task queue library.<br> • `==` = "exactly equal".<br> • `5.4.0` = version number.<br> • **Whole line:** "Celery, exactly 5.4.0".<br> |
| `redis>=6.1.0` | • `redis` = Redis client for Python.<br> • `>=` = "this or higher".<br> • **Why `>=`?** Because Celery (via `kombu`) requires Redis ≥ 6.1.0.<br> |
| `packaging==24.2` | • `packaging` = a small library Celery needs for version comparison. |
| `requests==2.32.3` | • `requests` = HTTP client library. For calling APIs and getting HTML. |
| `feedparser==6.0.11` | • `feedparser` = RSS/Atom parser. For sources that have an RSS feed. |

**Install:**

```powershell
pip install -r requirements.txt
```

- `pip` = Python package installer.
- `install` = "install".
- `-r` = "read from file".
- `requirements.txt` = file name.

---

### 🔹 File 2: `config/celery.py`

```python
"""Celery application configuration for the Freelance Radar project."""

import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

app = Celery("config")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

app.conf.broker_connection_retry_on_startup = True


@app.task(bind=True, ignore_result=True)
def debug_task(self):
    """Simple task used to verify the worker is running."""
    print(f"Request: {self.request!r}")
```

**What is this file?** The **brain of Celery**. Before doing anything, Celery needs to know where its settings are, where its tasks are, and how to connect to Redis.

**Line by line:**

| Line | Explanation |
|------|-------------|
| `"""..."""` | • Docstring. A text Python ignores but is useful for documentation. |
| `import os` | • "import". `os` = Operating System. For accessing environment variables. |
| `from celery import Celery` | • "from the `celery` package, import the `Celery` class". A class = "a template". |
| `os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")` | • `os.environ` = "the OS environment variables".<br> • `setdefault` = "set it, but don't touch it if already set".<br> • `"DJANGO_SETTINGS_MODULE"` = "the key".<br> • `"config.settings"` = "the value" = "the file `config/settings.py`".<br> • **Why critical?** Celery starts **before** Django. Django isn't there yet to tell it where settings are.<br> |
| `app = Celery("config")` | • `app` = variable name.<br> • `Celery("config")` = "create a `Celery` instance named `"config"`".<br> |
| `app.config_from_object("django.conf:settings", namespace="CELERY")` | • `config_from_object` = "read your settings from this source".<br> • `"django.conf:settings"` = "Django's `settings.py`".<br> • `namespace="CELERY"` = "only keys starting with `CELERY_`".<br> • **Why only `CELERY_`?** Because `settings.py` has many other settings (`SECRET_KEY`, etc.).<br> |
| `app.autodiscover_tasks()` | • "go find the tasks yourself". Celery looks in every installed app for `tasks.py`.<br> • **Without this, tasks aren't recognized.**<br> |
| `app.conf.broker_connection_retry_on_startup = True` | • `app.conf` = "Celery settings".<br> • `broker_connection_retry_on_startup` = "retry connecting to the broker on startup".<br> • `= True` = "enable it".<br> |
| `@app.task(bind=True, ignore_result=True)` | • `@app.task` = "task decorator".<br> • `bind=True` = "make the first parameter `self`".<br> • `ignore_result=True` = "don't store its result".<br> |
| `def debug_task(self):` | • "a simple function to test the Worker". `self` because of `bind=True`. |
| `print(f"Request: {self.request!r}")` | • `f"..."` = f-string (text with variables).<br> • `{self.request}` = "request info".<br> • `!r` = "show repr (exact representation, for debugging)".<br> |

> 🔍 **Concept review: Broker — plain English**
>
> **Broker** = "the queue". Where tasks **wait to be executed**.
>
> **Everyday example:** a mailbox. Letters sit inside until the postman comes.
>
> **In this project:** Redis DB 0 = Broker.

---

### 🔹 File 3: `config/__init__.py`

```python
from .celery import app as celery_app

__all__ = ("celery_app",)
```

**What is this file?** **Ensures Celery loads the moment Django starts.**

**Line by line:**

| Line | Explanation |
|------|-------------|
| `from .celery import app as celery_app` | • `from .celery` = "from `celery.py` in this folder". The dot (`.`) = "this folder".<br> • `import app` = "import the `app` object".<br> • `as celery_app` = "call it `celery_app` from now on".<br> |
| `__all__ = ("celery_app",)` | • `__all__` = "all" (a standard Python variable).<br> • `= (...)` = "equals a tuple".<br> • `("celery_app",)` = "a one-element tuple".<br> • **The comma is critical!** Without it, Python thinks it's just parentheses.<br> • **What it does:** "if someone does `import *` from this module, only export `celery_app`".<br> |

**Why here and not elsewhere?** When Django starts, **before anything else**, it runs the `__init__.py` file in the `config` folder. We use this moment to turn on Celery.

---

### 🔹 File 4: `config/settings.py`

```python
"""Django settings for the Freelance Radar project."""

from pathlib import Path

from kombu import Queue

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = "django-insecure-freelance-radar-dev-key-change-in-production"
DEBUG = True
ALLOWED_HOSTS = ["127.0.0.1", "localhost"]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "accounts",
    "radar",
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

# ===========================================================================
# Celery
# ===========================================================================
CELERY_BROKER_URL = "redis://localhost:6379/0"
CELERY_RESULT_BACKEND = "redis://localhost:6379/1"
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = TIME_ZONE
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True

CELERY_TASK_QUEUES = (
    Queue("scraping"),
    Queue("processing"),
    Queue("matching"),
    Queue("default"),
)
CELERY_TASK_DEFAULT_QUEUE = "default"

CELERY_TASK_ROUTES = {
    "radar.tasks.scrape_source": {"queue": "scraping"},
    "radar.tasks.scrape_all_sources": {"queue": "scraping"},
    "radar.tasks.process_raw_post": {"queue": "processing"},
    "radar.tasks.match_post_for_all_users": {"queue": "matching"},
    "radar.tasks.notify_high_matches": {"queue": "matching"},
}

CELERY_WORKER_PREFETCH_MULTIPLIER = 1
CELERY_TASK_TRACK_STARTED = True
CELERY_TASK_ACKS_LATE = True
CELERY_RESULT_EXPIRES = 3600

CELERY_BEAT_SCHEDULE = {
    "scrape-all-sources-every-5-min": {
        "task": "radar.tasks.scrape_all_sources",
        "schedule": 300.0,
    },
}

# ===========================================================================
# Scraper
# ===========================================================================
SCRAPER_USER_AGENT = "FreelanceRadar/1.0 (+https://example.com/bot)"
SCRAPER_TIMEOUT = 15
SCRAPER_MAX_RETRIES = 3

# ===========================================================================
# Radar
# ===========================================================================
RADAR_CACHE_TTL = 300
RADAR_LOCK_TTL = 60
RADAR_RATE_LIMIT_PER_MIN = 10
RADAR_DEDUP_KEY = "radar:dedup"
```

**Line by line (only new parts relative to Lesson 17):**

| Line | Explanation |
|------|-------------|
| `from kombu import Queue` | • `kombu` = "a sub-library of Celery that manages queues".<br> • `Queue` = "the Queue class".<br> • **This line is required to define priority queues.**<br> |
| `"accounts",` | • "tell Django about the `accounts` app". |
| `"radar",` | • "tell Django about the `radar` app". |
| `LOGIN_URL = "/accounts/login/"` | • "the login page URL". `@login_required` redirects here. |
| `LOGIN_REDIRECT_URL = "/"` | • "where to go after login". `/` = dashboard. |
| `LOGOUT_REDIRECT_URL = "/accounts/login/"` | • "where to go after logout". |
| `CELERY_BROKER_URL = "redis://localhost:6379/0"` | • `redis://` = "the protocol".<br> • `localhost` = "this machine".<br> • `6379` = "the port".<br> • `/0` = "database 0".<br> |
| `CELERY_RESULT_BACKEND = "redis://localhost:6379/1"` | • Same as above, but `/1` = "database 1" (separate from the queue). |
| `CELERY_ACCEPT_CONTENT = ["json"]` | • "accept only JSON". JSON is a safe text format. |
| `CELERY_TASK_SERIALIZER = "json"` | • "tasks are wrapped in JSON". |
| `CELERY_RESULT_SERIALIZER = "json"` | • "results are stored in JSON". |
| `CELERY_TIMEZONE = TIME_ZONE` | • "same timezone as Django" = "Asia/Tehran". |
| `CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True` | • "if the broker is unreachable at startup, retry". |
| `CELERY_TASK_QUEUES = (...)` | • "list of queues". Parentheses + commas = "a tuple". |
| `Queue("scraping"),` | • "the scraping queue". I/O-bound. |
| `Queue("processing"),` | • "the processing queue". |
| `Queue("matching"),` | • "the matching queue". |
| `Queue("default"),` | • "the default queue". |
| `CELERY_TASK_DEFAULT_QUEUE = "default"` | • "if a task doesn't specify a queue, send it to `default`". |
| `CELERY_TASK_ROUTES = {...}` | • "routing". A dict: key = task name, value = `{"queue": "..."}`. |
| `"radar.tasks.scrape_source": {"queue": "scraping"}` | • "task `scrape_source` → queue `scraping`". |
| `"radar.tasks.scrape_all_sources": {"queue": "scraping"}` | • "task `scrape_all_sources` → queue `scraping`". |
| `"radar.tasks.process_raw_post": {"queue": "processing"}` | • "task `process_raw_post` → queue `processing`". |
| `"radar.tasks.match_post_for_all_users": {"queue": "matching"}` | • "task `match_post_for_all_users` → queue `matching`". |
| `"radar.tasks.notify_high_matches": {"queue": "matching"}` | • "task `notify_high_matches` (optional, future lessons)". |
| `CELERY_WORKER_PREFETCH_MULTIPLIER = 1` | • "each worker prefetches only one task at a time". Prevents losing tasks on crash. |
| `CELERY_TASK_TRACK_STARTED = True` | • "also track the `STARTED` state". |
| `CELERY_TASK_ACKS_LATE = True` | • **"acknowledge tasks after execution".** If the Worker crashes, the task returns to the queue. |
| `CELERY_RESULT_EXPIRES = 3600` | • "results expire after 1 hour (3600 seconds)". |
| `CELERY_BEAT_SCHEDULE = {...}` | • "the Beat schedule". A dict: key = name, value = settings. |
| `"scrape-all-sources-every-5-min": {...}` | • "the name of this scheduled task". |
| `"task": "radar.tasks.scrape_all_sources"` | • "the task that runs each time". |
| `"schedule": 300.0` | • "every 300 seconds = 5 minutes". |
| `SCRAPER_USER_AGENT = "..."` | • "identify ourselves". A respectful UA. |
| `SCRAPER_TIMEOUT = 15` | • "if the site doesn't respond in 15s, abort". |
| `SCRAPER_MAX_RETRIES = 3` | • "at most 3 retries". |
| `RADAR_CACHE_TTL = 300` | • "cache for 5 minutes". (Future lessons.) |
| `RADAR_LOCK_TTL = 60` | • "each source's lock is 60 seconds". |
| `RADAR_RATE_LIMIT_PER_MIN = 10` | • "at most 10 requests per minute". |
| `RADAR_DEDUP_KEY = "radar:dedup"` | • "the Redis key prefix for dedup". |

> 🔍 **Concept review: Task Routing — plain English**
>
> **Task Routing** = "which queue each task goes to".
>
> **Everyday example:** a restaurant. "Pizza" → pizza kitchen, "drinks" → bar, "dessert" → dessert station.
>
> **In this project:** scraping → `scraping`, processing → `processing`, matching → `matching`. **Why separate?** Because slow scraping would block processing too.

> 🔍 **Concept review: `acks_late`**
>
> **`acks_late=True`** = "acknowledge the task after execution, not before".
>
> **Everyday example:** the postman marks "delivered" **after** delivery, not before. If the letter is lost on the way, it gets resent.
>
> **Why it matters:** if the Worker crashes, the task returns to the queue and runs again.

> 🔍 **Concept review: Beat**
>
> **Beat** = "scheduler". Like an alarm clock that fires a task every 5 minutes.
>
> **Everyday example:** "wake me every day at 7 AM".

---

### 🔹 File 5: `config/urls.py`

```python
"""Root URL configuration."""

from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("django.contrib.auth.urls")),
    path("", include("radar.urls")),
]
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `from django.contrib import admin` | • "Django admin panel". |
| `from django.urls import include, path` | • `path` = "define a route". • `include` = "include another app's URLs". |
| `urlpatterns = [` | • "list of URL patterns". |
| `path("admin/", admin.site.urls),` | • "`/admin/` → the admin panel". |
| `path("accounts/", include("django.contrib.auth.urls")),` | • **New!** "Django's ready-made auth URLs". Django **itself** builds these: `/accounts/login/`, `/accounts/logout/`, `/accounts/password_change/`, etc. **Without writing a single view!** |
| `path("", include("radar.urls")),` | • "the rest of the URLs → from `radar/urls.py`". `""` = "from root". |
| `]` | • "close the list". |

---

### 🔹 File 6: `accounts/models.py`

```python
"""User profiles and skills."""

from django.contrib.auth.models import User
from django.db import models


class Skill(models.Model):
    """A single skill (e.g. Python, Django, React)."""

    name = models.CharField(max_length=64, unique=True)
    slug = models.SlugField(max_length=64, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class UserProfile(models.Model):
    """Extra information attached to a Django user."""

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    skills = models.ManyToManyField(Skill, related_name="profiles", blank=True)
    min_score = models.PositiveSmallIntegerField(
        default=40,
        help_text="Minimum match score (0-100) to show a post to this user.",
    )

    def __str__(self):
        return f"Profile of {self.user.username}"
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `from django.contrib.auth.models import User` | • "the ready-made `User` model". A user (username, password, email). |
| `from django.db import models` | • "the tool for building tables". |
| `class Skill(models.Model):` | • "the skills table". `models.Model` = "this class is a database table". |
| `name = models.CharField(max_length=64, unique=True)` | • `name` = "the skill name".<br> • `CharField` = "text column".<br> • `max_length=64` = "at most 64 characters".<br> • `unique=True` = "unique" = "no two skills with the same name".<br> |
| `slug = models.SlugField(max_length=64, unique=True)` | • `slug` = "URL-friendly version of the name".<br> • `SlugField` = "only lowercase letters, numbers, hyphens".<br> • `unique=True` = "unique".<br> |
| `class Meta:` | • "table settings". A nested class. |
| `ordering = ["name"]` | • "list skills ordered by `name`, ascending". |
| `def __str__(self):` | • "display function". `__str__` = a special name (double underscore before and after). |
| `return self.name` | • "return the skill name". |
| `class UserProfile(models.Model):` | • "the user profile table". |
| `user = models.OneToOneField(User, ...)` | • **"each profile belongs to exactly one user".**<br> • `OneToOneField` = "one-to-one foreign key".<br> • `on_delete=models.CASCADE` = "if the user is deleted, delete the profile too".<br> • `related_name="profile"` = "from the user side, `user.profile`".<br> |
| `skills = models.ManyToManyField(Skill, ...)` | • **"many-to-many".**<br> • `ManyToManyField` = "many-to-many".<br> • `related_name="profiles"` = "from the skill side, `skill.profiles`".<br> • `blank=True` = "can be empty".<br> |
| `min_score = models.PositiveSmallIntegerField(...)` | • "minimum match score".<br> • `PositiveSmallIntegerField` = "non-negative small integer" (0 to 32767).<br> • `default=40` = "default 40".<br> • `help_text` = "help text in the admin panel".<br> |
| `def __str__(self):` | • "display function". |
| `return f"Profile of {self.user.username}"` | • "f-string". Result: e.g. `"Profile of alice"`. |

> 🔍 **Concept review: `ManyToManyField`**
>
> **ManyToMany** = "many-to-many". A user has many skills, a skill appears in many users.
>
> **Everyday example:** books and authors. A book has many authors, an author has many books.
>
> **How is it stored?** Django creates an **intermediate table**.

> 🔍 **Concept review: `OneToOneField`**
>
> **OneToOneField** = "one-to-one". Each profile belongs to exactly one user.
>
> **Why not `ForeignKey`?** Because `ForeignKey` allows multiple profiles per user. `OneToOne` prevents that.

---

### 🔹 File 7: `accounts/admin.py`

```python
from django.contrib import admin

from .models import Skill, UserProfile


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "slug")
    search_fields = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "min_score")
    filter_horizontal = ("skills",)
    search_fields = ("user__username",)
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `from django.contrib import admin` | • "the admin tool". |
| `from .models import Skill, UserProfile` | • "two models from `models.py` in this folder". |
| `@admin.register(Skill)` | • **"register this class with the admin panel".** The modern replacement for `admin.site.register(Skill, SkillAdmin)`. |
| `class SkillAdmin(admin.ModelAdmin):` | • "the admin settings for `Skill`". |
| `list_display = ("id", "name", "slug")` | • "table columns in the admin panel". |
| `search_fields = ("name", "slug")` | • "search fields". A search box above the table. |
| `prepopulated_fields = {"slug": ("name",)}` | • "while typing `name`, `slug` fills in automatically". Like typing "Python Django" → "python-django". |
| `@admin.register(UserProfile)` | • "register `UserProfile`". |
| `list_display = ("user", "min_score")` | • "two columns". |
| `filter_horizontal = ("skills",)` | • **"a two-list selector for the many-to-many field".** Far better than a raw `<select multiple>`. |
| `search_fields = ("user__username",)` | • "search by the user's `username`". `user__username` = "from the FK `user`, the `username` field". |

---

### 🔹 File 8: `radar/models.py`

```python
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
    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.NEW
    )
    skills_required = models.ManyToManyField(
        "accounts.Skill", related_name="posts", blank=True
    )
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
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `from django.contrib.auth.models import User` | • "the `User` model". |
| `from django.db import models` | • "the table tool". |
| `class Source(models.Model):` | • "the sources table". |
| `class Kind(models.TextChoices):` | • **"the source kind".** `TextChoices` = "a text enum". An enum = "a closed list of fixed values" (like a traffic light that has only three states). |
| `MOCK = "mock", "Mock"` | • **"the DB value is `"mock"`, the label is `"Mock"`".** Two values are needed: one to store, one to display. |
| `REMOTIVE = "remotive", "Remotive"` | • "same pattern". |
| `JOBICY = "jobicy", "Jobicy"` | • "same pattern". |
| `RSS = "rss", "RSS"` | • "same pattern". |
| `name = models.CharField(max_length=128)` | • "display name of the source". |
| `slug = models.SlugField(max_length=64, unique=True)` | • "URL-friendly ID, unique". |
| `kind = models.CharField(max_length=16, choices=Kind.choices)` | • "the source kind". `choices=Kind.choices` = "only enum values are allowed". |
| `base_url = models.URLField(blank=True)` | • "the base URL". `URLField` = "URL field". `blank=True` = "can be empty" (Mock has no URL). |
| `is_active = models.BooleanField(default=True)` | • "active?". `BooleanField` = "true/false". `default=True` = "active by default". |
| `schedule_minutes = models.PositiveIntegerField(default=30)` | • **"how often to scrape (in minutes)?"** `PositiveIntegerField` = "positive integer". `default=30` = "default 30 minutes". |
| `last_scraped_at = models.DateTimeField(null=True, blank=True)` | • "when was it last scraped?". `DateTimeField` = "date and time". `null=True` = "NULL allowed in the DB". `blank=True` = "empty allowed in the form". |
| `class Meta: ordering = ["name"]` | • "ordered by name". |
| `def __str__(self):` | • "display". |
| `return f"{self.name} ({self.kind})"` | • "e.g. `"Remotive (remotive)"`". |
| `class RawPost(models.Model):` | • "the raw posts table". |
| `class Status(models.TextChoices):` | • "the post status". |
| `NEW = "new", "New"` | • "new". |
| `PROCESSED = "processed", "Processed"` | • "processed". |
| `REJECTED = "rejected", "Rejected"` | • "rejected". |
| `source = models.ForeignKey(Source, ...)` | • "each post comes from one source".<br> • `ForeignKey` = "foreign key" (a link to another table).<br> • `on_delete=CASCADE` = "if the source is deleted, delete its posts too".<br> • `related_name="posts"` = "from the source side, `source.posts`".<br> |
| `external_id = models.CharField(max_length=128)` | • **"the post's ID at the source site".** This is the most important field for Idempotency. |
| `title = models.CharField(max_length=256)` | • "title". |
| `description = models.TextField(blank=True)` | • "description". `TextField` = "long text" (multi-line). `blank=True` = "can be empty". |
| `url = models.URLField()` | • "post URL". |
| `budget = models.CharField(max_length=64, blank=True)` | • "budget". Text, because it can be `"$800 - $1200"`. |
| `posted_at = models.DateTimeField(null=True, blank=True)` | • "publication time at the source". |
| `raw_json = models.JSONField(default=dict, blank=True)` | • **"raw JSON from the source response".** If the structure changes later, we can re-parse. `JSONField` = "JSON field". `default=dict` = "default empty dict". |
| `status = models.CharField(..., default=Status.NEW)` | • "status". `default=Status.NEW` = "default new". |
| `skills_required = models.ManyToManyField("accounts.Skill", ...)` | • **"required skills".**<br> • **Why the string `"accounts.Skill"` and not a direct import?** To prevent a **circular import**. If we imported directly, `accounts` might import `radar`, forming a loop.<br> • `related_name="posts"` = "from the skill side, `skill.posts`".<br> |
| `created_at = models.DateTimeField(auto_now_add=True)` | • "creation time, automatic". `auto_now_add=True` = "set current time when the row is created". |
| `class Meta: unique_together = ("source", "external_id")` | • **"composite uniqueness constraint".** **This is Idempotency at the database level.** |
| `ordering = ["-created_at"]` | • "newest first". The `-` sign = "descending". |
| `indexes = [models.Index(fields=["status", "-created_at"])]` | • **"composite index".** The query "new posts, sorted" becomes very fast. |
| `def __str__(self):` | • "display". |
| `return f"[{self.source.slug}] {self.title[:60]}"` | • "e.g. `"[mock] Build a Django REST API..."`". `[:60]` = "first 60 characters". |
| `class Match(models.Model):` | • "the matches table". |
| `user = models.ForeignKey(User, ...)` | • "which user this match belongs to". `related_name="matches"` = "from the user side, `user.matches`". |
| `post = models.ForeignKey(RawPost, ...)` | • "which post". `related_name="matches"` = "from the post side, `post.matches`". |
| `score = models.PositiveSmallIntegerField()` | • "match score (0 to 100)". |
| `reasons = models.JSONField(default=dict, blank=True)` | • "score reasons". E.g. `{"matched": ["python", "django"], "missing": ["aws"]}`. |
| `created_at = models.DateTimeField(auto_now_add=True)` | • "creation time". |
| `class Meta: unique_together = ("user", "post")` | • "each user, for each post, at most one Match". |
| `ordering = ["-score", "-created_at"]` | • "highest score first, then newest". |
| `indexes = [models.Index(fields=["user", "-score"])]` | • "composite index". The query "matches for a user, sorted by score" becomes very fast. |
| `def __str__(self):` | • "display". |
| `return f"{self.user.username} -> {self.post_id} ({self.score}%)"` | • "e.g. `"alice -> 42 (82%)"`". |

> 🔍 **Concept review: Idempotency — plain English**
>
> **Idempotency** = "if an operation runs multiple times, it produces the same result as running it once".
>
> **Everyday example:** "set my balance to 1000" = idempotent (run twice, still 1000). But "add 1000 to my balance" = non-idempotent (run twice, 2000).
>
> **In this project:** with `unique_together = ("source", "external_id")` + `get_or_create`, if the task runs twice, only **one** `RawPost` is created.

---

### 🔹 File 9: `radar/admin.py`

```python
from django.contrib import admin, messages

from .models import Match, RawPost, Source
from .tasks import scrape_source


@admin.action(description="Run scrape now")
def run_scrape_now(modeladmin, request, queryset):
    """Trigger a scrape for the selected sources via Celery."""
    for source in queryset:
        scrape_source.delay(source.id)
    messages.success(request, f"Queued {queryset.count()} scrape task(s).")


@admin.register(Source)
class SourceAdmin(admin.ModelAdmin):
    list_display = ("name", "kind", "is_active", "schedule_minutes", "last_scraped_at")
    list_filter = ("kind", "is_active")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name", "slug")
    actions = [run_scrape_now]


@admin.register(RawPost)
class RawPostAdmin(admin.ModelAdmin):
    list_display = ("title", "source", "status", "posted_at", "created_at")
    list_filter = ("status", "source")
    search_fields = ("title", "description", "external_id")
    filter_horizontal = ("skills_required",)


@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    list_display = ("user", "post", "score", "created_at")
    list_filter = ("score",)
    search_fields = ("user__username", "post__title")
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `from django.contrib import admin, messages` | • `admin` = "the admin tool".<br> • `messages` = "flash messages" (green/yellow banners at the top of the page).<br> |
| `from .models import Match, RawPost, Source` | • "three models from `models.py`". |
| `from .tasks import scrape_source` | • **"import the scrape task".** To call it from the admin. |
| `@admin.action(description="Run scrape now")` | • **"this function is an admin action".** `description` = "the name shown in the Action menu". |
| `def run_scrape_now(modeladmin, request, queryset):` | • "the three standard action parameters". `modeladmin` = "the ModelAdmin itself". `request` = "the HTTP request". `queryset` = "the ticked items". |
| `for source in queryset:` | • "loop over each ticked source". |
| `scrape_source.delay(source.id)` | • **"send the task to the queue".** `.delay()` = "send it and return, don't wait for execution". |
| `messages.success(request, f"...")` | • **"show a green message".** `queryset.count()` = "number of ticked sources". |
| `@admin.register(Source)` | • "register `Source`". |
| `class SourceAdmin(admin.ModelAdmin):` | • "the admin settings class". |
| `list_display = ("name", "kind", ...)` | • "table columns". |
| `list_filter = ("kind", "is_active")` | • "filters beside the table". |
| `prepopulated_fields = {"slug": ("name",)}` | • "while typing `name`, `slug` fills in automatically". |
| `search_fields = ("name", "slug")` | • "search fields". |
| `actions = [run_scrape_now]` | • **"attach the action to this `ModelAdmin`".** From now on, the Sources page shows an Action menu. |
| `@admin.register(RawPost)` | • "register `RawPost`". |
| `class RawPostAdmin(admin.ModelAdmin):` | • "the settings class". |
| `list_display = ("title", "source", "status", "posted_at", "created_at")` | • "table columns". |
| `list_filter = ("status", "source")` | • "filters". |
| `search_fields = ("title", "description", "external_id")` | • "search fields". |
| `filter_horizontal = ("skills_required",)` | • **"a two-list selector for the many-to-many field".** |
| `@admin.register(Match)` | • "register `Match`". |
| `class MatchAdmin(admin.ModelAdmin):` | • "the settings class". |
| `list_display = ("user", "post", "score", "created_at")` | • "table columns". |
| `list_filter = ("score",)` | • "filter by score". |
| `search_fields = ("user__username", "post__title")` | • "search by user's username and post's title". |

---

### 🔹 File 10: `radar/scrapers/base.py`

```python
"""Abstract base scraper and shared data shape."""

from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime

import requests
from django.conf import settings

logger = logging.getLogger(__name__)


@dataclass
class ScrapedPost:
    """Normalized shape for a scraped post, source-agnostic."""

    external_id: str
    title: str
    description: str
    url: str
    budget: str = ""
    posted_at: datetime | None = None
    raw: dict | None = None


class BaseScraper(ABC):
    """Base interface every scraper must implement."""

    def __init__(self, source):
        self.source = source
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": settings.SCRAPER_USER_AGENT})
        self.timeout = settings.SCRAPER_TIMEOUT

    @abstractmethod
    def fetch(self) -> list[ScrapedPost]:
        """Return a list of scraped posts. Must be implemented by subclasses."""
        raise NotImplementedError

    def _get_json(self, url: str) -> dict:
        """GET a URL and return parsed JSON. Raises on HTTP errors."""
        response = self.session.get(url, timeout=self.timeout)
        response.raise_for_status()
        return response.json()

    def _get_text(self, url: str) -> str:
        """GET a URL and return response text (used for RSS)."""
        response = self.session.get(url, timeout=self.timeout)
        response.raise_for_status()
        return response.text
```

**What is this file?** **The shared contract for all scrapers.** Every scraper must implement `fetch()`.

**Line by line:**

| Line | Explanation |
|------|-------------|
| `"""..."""` | • Docstring. An explanatory text. |
| `from __future__ import annotations` | • **"allow the new Python type hints"** (like `datetime \| None`). This line allows type hints to be stored as strings so older Pythons accept them too. |
| `import logging` | • **"the logging tool".** For recording debug messages. |
| `from abc import ABC, abstractmethod` | • `ABC` = Abstract Base Class = "a class that **cannot be instantiated**, only inherited from".<br> • `abstractmethod` = "a method that **must** be implemented in a subclass".<br> |
| `from dataclasses import dataclass` | • **"`@dataclass`" = "a data class".** Automatically generates `__init__`, `__repr__`, etc. |
| `from datetime import datetime` | • "the `datetime` class" = "date and time". |
| `import requests` | • **"the HTTP client library".** To send requests to sites. |
| `from django.conf import settings` | • "project settings". |
| `logger = logging.getLogger(__name__)` | • **"logger".** `__name__` = "this module's name". For recording messages. |
| `@dataclass` | • **"this class is a dataclass".** Auto-generates the constructor and representation. |
| `class ScrapedPost:` | • **"the normalized shape of a scraped post".** Every scraper must return this so the code above **knows what it's dealing with**. |
| `external_id: str` | • "the unique ID at the source". `str` = "string type". |
| `title: str` | • "title". |
| `description: str` | • "description". |
| `url: str` | • "URL". |
| `budget: str = ""` | • "budget". `= ""` = "default empty". If the source has no budget, no error. |
| `posted_at: datetime \| None = None` | • "publication time". `datetime \| None` = "either a datetime or None". `= None` = "default None". |
| `raw: dict \| None = None` | • "raw JSON". `dict \| None` = "either a dict or None". |
| `class BaseScraper(ABC):` | • **"the base class".** Inherits from `ABC` to become abstract. |
| `def __init__(self, source):` | • "constructor". `source` = "the source we're scraping". |
| `self.source = source` | • "save the source". |
| `self.session = requests.Session()` | • **"an HTTP session".** A session = "several requests over the **same connection**". Faster than plain `requests.get`. |
| `self.session.headers.update({"User-Agent": ...})` | • "set the User-Agent". `headers` = "HTTP headers". `User-Agent` = "identify ourselves". |
| `self.timeout = settings.SCRAPER_TIMEOUT` | • "timeout from settings". |
| `@abstractmethod` | • **"this method must be implemented in a subclass".** If not implemented, an error is raised. |
| `def fetch(self) -> list[ScrapedPost]:` | • "the method to implement". `-> list[ScrapedPost]` = "returns: a list of `ScrapedPost`". |
| `raise NotImplementedError` | • "if someone calls this method without implementing it, raise an error". |
| `def _get_json(self, url: str) -> dict:` | • "helper method to fetch JSON". `_` = "internal, don't call from outside". |
| `response = self.session.get(url, timeout=self.timeout)` | • "send a GET request". `timeout` = "if no response, abort". |
| `response.raise_for_status()` | • **"if HTTP error, raise an exception".** Like `404` or `500` → `requests.HTTPError`. |
| `return response.json()` | • "convert the response to a dict". |
| `def _get_text(self, url: str) -> str:` | • "helper method to fetch text (HTML or RSS)". |
| `response = self.session.get(url, timeout=self.timeout)` | • "GET request". |
| `response.raise_for_status()` | • "check for errors". |
| `return response.text` | • "return the response as text". |

> 🔍 **Package lesson: `requests` — from scratch**
>
> **`requests`** = an HTTP client library. For sending requests to servers.
>
> **Everyday example:** like a browser, but in Python code. `requests.get("https://example.com")` = "go to this URL, bring the page".
>
> **Important methods:**
> • `requests.get(url)` — GET request (fetch data).
> • `requests.post(url, data={...})` — POST request (send data).
> • `response.status_code` — status code (200 = OK, 404 = not found).
> • `response.json()` — parse JSON response into a dict.
> • `response.text` — return the response as text.
> • `response.raise_for_status()` — if status is 4xx or 5xx, raise an exception.
>
> **`requests.Session()`:** an **session**. When sending multiple requests to the **same server**, use a session — it's faster because it reuses the TCP connection.
>
> **`timeout`:** if the server doesn't respond, abort after N seconds. **Without a timeout, the program may hang forever.**

---

### 🔹 File 11: `radar/scrapers/mock.py`

```python
"""Mock scraper: deterministic data for offline development and tests."""

import uuid
from datetime import datetime, timezone

from .base import BaseScraper, ScrapedPost


MOCK_POSTS = [
    {
        "title": "Build a Django REST API for a small shop",
        "description": "Need a Django developer to build a REST API with "
                       "JWT auth, PostgreSQL, and Celery.",
        "url": "https://example.com/jobs/django-rest-shop",
        "budget": "$800 - $1200",
        "skills": ["python", "django", "rest", "postgresql", "celery"],
    },
    {
        "title": "React dashboard for an analytics product",
        "description": "Looking for a React developer to build a "
                       "responsive dashboard with charts and filters.",
        "url": "https://example.com/jobs/react-dashboard",
        "budget": "$500 - $900",
        "skills": ["javascript", "react", "css", "html"],
    },
    {
        "title": "Scrape product prices from an e-commerce site",
        "description": "Need a Python scraping script with proxy rotation, "
                       "rate limiting, and CSV output.",
        "url": "https://example.com/jobs/scrape-prices",
        "budget": "$200 - $400",
        "skills": ["python", "scraping", "requests", "beautifulsoup"],
    },
    {
        "title": "Celery + Redis task queue for an image pipeline",
        "description": "We have an image processing pipeline that needs a "
                       "task queue with retries and progress tracking.",
        "url": "https://example.com/jobs/celery-image-pipeline",
        "budget": "$600 - $1000",
        "skills": ["python", "celery", "redis", "django"],
    },
    {
        "title": "Dockerize a legacy Flask app and deploy to VPS",
        "description": "Migrate an old Flask app to Docker with CI/CD.",
        "url": "https://example.com/jobs/docker-flask",
        "budget": "$300 - $700",
        "skills": ["python", "flask", "docker", "devops", "linux"],
    },
]


class MockScraper(BaseScraper):
    """Returns a fixed set of posts. Stable, offline-friendly."""

    def fetch(self) -> list[ScrapedPost]:
        posts = []
        for item in MOCK_POSTS:
            posts.append(
                ScrapedPost(
                    external_id=f"mock-{uuid.uuid5(uuid.NAMESPACE_URL, item['url'])}",
                    title=item["title"],
                    description=item["description"],
                    url=item["url"],
                    budget=item["budget"],
                    posted_at=datetime.now(tz=timezone.utc),
                    raw={"skills": item["skills"], "source": "mock"},
                )
            )
        return posts
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `import uuid` | • "the UUID library" = "unique ID". |
| `from datetime import datetime, timezone` | • `datetime` = "date and time".<br> • `timezone` = "timezone".<br> |
| `from .base import BaseScraper, ScrapedPost` | • "the base class and dataclass". The dot (`.`) = "this folder". |
| `MOCK_POSTS = [...]` | • "list of fixed posts". Its shape is similar to real API JSON responses. |
| `class MockScraper(BaseScraper):` | • **"inherit from `BaseScraper`".** |
| `def fetch(self) -> list[ScrapedPost]:` | • "implement `fetch`" (mandatory because of `@abstractmethod`). |
| `posts = []` | • "empty list for the result". |
| `for item in MOCK_POSTS:` | • "loop over each post in `MOCK_POSTS`". |
| `posts.append(ScrapedPost(...))` | • "add to the list". `append` = "add to the end of the list". |
| `external_id=f"mock-{uuid.uuid5(uuid.NAMESPACE_URL, item['url'])}"` | • **"UUID version 5".** `uuid.uuid5(namespace, name)` = "build a deterministic UUID from a namespace and a name". **Same input → same UUID.**<br> • `uuid.NAMESPACE_URL` = "the namespace for URLs".<br> • **Why deterministic?** Because `external_id` must stay **fixed** so `get_or_create` remains idempotent.<br> |
| `title=item["title"]` | • "title from the dict". |
| `description=item["description"]` | • "description". |
| `url=item["url"]` | • "URL". |
| `budget=item["budget"]` | • "budget". |
| `posted_at=datetime.now(tz=timezone.utc)` | • **"now with timezone".** `tz=timezone.utc` = "in UTC". **Why it matters:** if it's naive, Django warns. |
| `raw={"skills": item["skills"], "source": "mock"}` | • "extra info". `raw` = "raw JSON". |
| `return posts` | • "return the list". |

> 🔍 **Concept review: UUID — plain English**
>
> **UUID** = Universally Unique Identifier.
>
> **Everyday example:** like a national ID number. It's never repeated.
>
> **`uuid.uuid5(namespace, name)`:** builds a **specific** UUID from a namespace and a name. "Same input → same output". This matters for **determinism** — two scrapes produce the same `external_id`, so `get_or_create` stays idempotent.

---

### 🔹 File 12: `radar/scrapers/remotive.py`

```python
"""Remotive API scraper (https://remotive.com/api/remote-jobs)."""

from datetime import datetime, timezone

from .base import BaseScraper, ScrapedPost

REMOTIVE_URL = "https://remotive.com/api/remote-jobs"


class RemotiveScraper(BaseScraper):
    """Fetches remote jobs from the public Remotive API."""

    def fetch(self) -> list[ScrapedPost]:
        data = self._get_json(REMOTIVE_URL)
        posts: list[ScrapedPost] = []

        for job in data.get("jobs", []):
            posted_at = None
            date_str = job.get("publication_date", "")
            if date_str:
                try:
                    dt = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
                    if dt.tzinfo is None:
                        dt = dt.replace(tzinfo=timezone.utc)
                    posted_at = dt
                except ValueError:
                    posted_at = None

            posts.append(
                ScrapedPost(
                    external_id=str(job.get("id", "")),
                    title=job.get("title", "")[:256],
                    description=(job.get("description") or "")[:5000],
                    url=job.get("url", ""),
                    budget=job.get("salary", "") or "",
                    posted_at=posted_at,
                    raw=job,
                )
            )

        return posts
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `from datetime import datetime, timezone` | • "date and timezone tools". |
| `from .base import BaseScraper, ScrapedPost` | • "the base class and dataclass". |
| `REMOTIVE_URL = "https://..."` | • "the API URL". A constant. |
| `class RemotiveScraper(BaseScraper):` | • "inherit from `BaseScraper`". |
| `def fetch(self) -> list[ScrapedPost]:` | • "the `fetch` method". |
| `data = self._get_json(REMOTIVE_URL)` | • "get the JSON from the API". `self._get_json` = "helper method from `BaseScraper`". |
| `posts: list[ScrapedPost] = []` | • "empty list for the result". `: list[ScrapedPost]` = "type hint" = "what type this list holds". |
| `for job in data.get("jobs", []):` | • **"loop over the `jobs` list".** `data.get("jobs", [])` = "give the `jobs` key if present, otherwise an empty list". **Why `.get`?** If the API changes shape, the program doesn't crash. |
| `posted_at = None` | • "initial value". |
| `date_str = job.get("publication_date", "")` | • "publication date". If absent, empty string. |
| `if date_str:` | • "if it has a date...". |
| `try:` | • "try". |
| `dt = datetime.fromisoformat(date_str.replace("Z", "+00:00"))` | • **"convert the string to datetime".**<br> • `fromisoformat` = "from ISO format" (like `2024-01-15T10:30:00+00:00`).<br> • `replace("Z", "+00:00")` = "replace Z with `+00:00`". **Why?** Some APIs return `...Z`, which some Python versions of `fromisoformat` reject.<br> |
| `if dt.tzinfo is None:` | • **"if it has no timezone..."** |
| `dt = dt.replace(tzinfo=timezone.utc)` | • **"...attach UTC".** **Why?** Django with `USE_TZ=True` expects a timezone. A naive datetime causes a warning. |
| `posted_at = dt` | • "store it". |
| `except ValueError:` | • "if the conversion fails..." |
| `posted_at = None` | • "...ignore it". |
| `posts.append(ScrapedPost(...))` | • "add to the list". |
| `external_id=str(job.get("id", ""))` | • "the ID". `str()` = "convert to string". **Why?** Because `id` may be an int and we have a `CharField`. |
| `title=job.get("title", "")[:256]` | • "title, at most 256 characters". `[:256]` = **"slice"**. Because `max_length=256`. |
| `description=(job.get("description") or "")[:5000]` | • "description". `or ""` = "if None, empty string". **Defensive pattern.** `[:5000]` = "slice". |
| `url=job.get("url", "")` | • "URL". |
| `budget=job.get("salary", "") or ""` | • "budget". `or ""` = "if None, empty string". |
| `posted_at=posted_at` | • "time". |
| `raw=job` | • "keep the raw JSON". |
| `return posts` | • "return the list". |

---

### 🔹 File 13: `radar/scrapers/jobicy.py`

```python
"""Jobicy API scraper (https://jobicy.com/api/v2/remote-jobs)."""

from datetime import datetime, timezone

from .base import BaseScraper, ScrapedPost

JOBICY_URL = "https://jobicy.com/api/v2/remote-jobs?count=20"


class JobicyScraper(BaseScraper):
    """Fetches remote jobs from the public Jobicy API."""

    def fetch(self) -> list[ScrapedPost]:
        data = self._get_json(JOBICY_URL)
        posts: list[ScrapedPost] = []

        for job in data.get("jobs", []):
            posted_at = None
            date_str = job.get("pubDate", "")
            if date_str:
                try:
                    dt = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
                    if dt.tzinfo is None:
                        dt = dt.replace(tzinfo=timezone.utc)
                    posted_at = dt
                except ValueError:
                    posted_at = None

            posts.append(
                ScrapedPost(
                    external_id=str(job.get("id", "")),
                    title=job.get("jobTitle", "")[:256],
                    description=(job.get("jobExcerpt") or "")[:5000],
                    url=job.get("url", ""),
                    budget=job.get("annualSalaryMin", "") or "",
                    posted_at=posted_at,
                    raw=job,
                )
            )

        return posts
```

**Explanation:** The structure is exactly like `remotive.py`. The differences:

| Difference | Line |
|------------|------|
| API URL | `JOBICY_URL` |
| Title key name | `jobTitle` instead of `title` |
| Description key name | `jobExcerpt` instead of `description` |
| Date key name | `pubDate` instead of `publication_date` |
| Budget key name | `annualSalaryMin` instead of `salary` |

**Important:** this shows each API has its own shape. **The `BaseScraper` class hides these differences.** The code above (the tasks) only sees `ScrapedPost`, not the API differences.

---

### 🔹 File 14: `radar/scrapers/rss.py`

```python
"""Generic RSS/Atom scraper using feedparser."""

import datetime as dt

import feedparser

from .base import BaseScraper, ScrapedPost


class GenericRSScraper(BaseScraper):
    """Parses a generic RSS/Atom feed referenced by the source base_url."""

    def fetch(self) -> list[ScrapedPost]:
        if not self.source.base_url:
            return []

        feed = feedparser.parse(self.source.base_url)
        posts: list[ScrapedPost] = []

        for entry in feed.entries:
            posted_at = None
            if getattr(entry, "published_parsed", None):
                posted_at = dt.datetime(
                    *entry.published_parsed[:6], tzinfo=dt.timezone.utc
                )

            posts.append(
                ScrapedPost(
                    external_id=getattr(entry, "id", "") or entry.get("link", ""),
                    title=(entry.get("title") or "")[:256],
                    description=(entry.get("summary") or "")[:5000],
                    url=entry.get("link", ""),
                    posted_at=posted_at,
                    raw={"title": entry.get("title"), "link": entry.get("link")},
                )
            )

        return posts
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `import datetime as dt` | • "the datetime module, named `dt`". `as` = "call it this". |
| `import feedparser` | • **"the RSS/Atom parser library".** |
| `from .base import BaseScraper, ScrapedPost` | • "the base class and dataclass". |
| `class GenericRSScraper(BaseScraper):` | • "inherit from `BaseScraper`". |
| `def fetch(self) -> list[ScrapedPost]:` | • "the `fetch` method". |
| `if not self.source.base_url: return []` | • "if no URL, return empty". **Guard.** |
| `feed = feedparser.parse(self.source.base_url)` | • **"fetch the RSS and parse it".** It handles HTTP, parses XML, and returns an object. |
| `posts: list[ScrapedPost] = []` | • "empty list". |
| `for entry in feed.entries:` | • "loop over each news item". Each item = one `entry`. |
| `posted_at = None` | • "initial value". |
| `if getattr(entry, "published_parsed", None):` | • **"if `published_parsed` is present".** `getattr` = "get an attribute safely" (if absent, no error, return `None`). |
| `posted_at = dt.datetime(*entry.published_parsed[:6], tzinfo=dt.timezone.utc)` | • **"build datetime from the tuple".**<br> • `published_parsed` is a tuple: `(year, month, day, hour, minute, second, ...)`.<br> • `[:6]` = "the first 6".<br> • `*` = "unpack the tuple" (i.e. `datetime(2024, 1, 15, ...)`).<br> • `tzinfo=UTC` = "in UTC".<br> |
| `posts.append(ScrapedPost(...))` | • "add to the list". |
| `external_id=getattr(entry, "id", "") or entry.get("link", "")` | • **"the ID".** If `id` exists, use it; otherwise `link`. `or` = "if the first is empty, use the second". |
| `title=(entry.get("title") or "")[:256]` | • "title". `or ""` = "if None, empty string". `[:256]` = "slice". |
| `description=(entry.get("summary") or "")[:5000]` | • "description". `summary` = "the summary" in RSS. |
| `url=entry.get("link", "")` | • "URL". |
| `posted_at=posted_at` | • "time". |
| `raw={"title": ..., "link": ...}` | • "keep only the important bits". |
| `return posts` | • "return the list". |

> 🔍 **Package lesson: `feedparser` — from scratch**
>
> **`feedparser`** = a Python library for reading **RSS** and **Atom**.
>
> **What is RSS?** An XML format for publishing news content. News sites, blogs, podcasts have RSS feeds.
>
> **Example:** `https://blog.example.com/rss.xml` is an RSS feed.
>
> **Usage:**
> ```python
> import feedparser
> feed = feedparser.parse("https://blog.example.com/rss.xml")
> for entry in feed.entries:
>     print(entry.title)
>     print(entry.link)
> ```
>
> **Why RSS is great:** because it's **legal**, **faster**, and has a **defined structure**. If a site has an RSS feed, always **prefer RSS over scraping**.

---

### 🔹 File 15: `radar/scrapers/registry.py`

```python
"""Maps a Source.kind to the right scraper class."""

from .base import BaseScraper
from .jobicy import JobicyScraper
from .mock import MockScraper
from .remotive import RemotiveScraper
from .rss import GenericRSScraper


SCRAPER_REGISTRY = {
    "mock": MockScraper,
    "remotive": RemotiveScraper,
    "jobicy": JobicyScraper,
    "rss": GenericRSScraper,
}


def get_scraper(source) -> BaseScraper:
    """Return a scraper instance for the given Source."""
    try:
        scraper_cls = SCRAPER_REGISTRY[source.kind]
    except KeyError as exc:
        raise ValueError(f"Unknown source kind: {source.kind}") from exc
    return scraper_cls(source)
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `from .base import BaseScraper` | • "the base class". For the type hint. |
| `from .jobicy import JobicyScraper` | • "the Jobicy scraper". |
| `from .mock import MockScraper` | • "the Mock scraper". |
| `from .remotive import RemotiveScraper` | • "the Remotive scraper". |
| `from .rss import GenericRSScraper` | • "the RSS scraper". |
| `SCRAPER_REGISTRY = {...}` | • **"the scraper registry".** A dict: key = source kind, value = scraper class. `registry` = "a book of records". |
| `"mock": MockScraper,` | • "if `kind` is `"mock"`, then the class is `MockScraper`". |
| `"remotive": RemotiveScraper,` | • "same pattern". |
| `"jobicy": JobicyScraper,` | • "same pattern". |
| `"rss": GenericRSScraper,` | • "same pattern". |
| `def get_scraper(source) -> BaseScraper:` | • "the factory function". From `source.kind`, find the right class and instantiate it. |
| `try:` | • "try". |
| `scraper_cls = SCRAPER_REGISTRY[source.kind]` | • "look up the class". `[key]` = "access the value by key". |
| `except KeyError as exc:` | • **"if not found, raise an error".** `KeyError` = "key not in the dict". `as exc` = "keep it as `exc`". |
| `raise ValueError(f"Unknown source kind: {source.kind}") from exc` | • "raise a `ValueError` with a clear message". `from exc` = "keep the error chain". |
| `return scraper_cls(source)` | • **"build an instance".** `scraper_cls(source)` = "`MockScraper(source)`". |

**Why this pattern is nice?** Instead of `if source.kind == "mock": ... elif source.kind == "remotive": ...`, we use a **dict**. Adding a new source = one line in `SCRAPER_REGISTRY`. **Open/Closed Principle.**

---

### 🔹 File 16: `radar/services/redis_client.py`

```python
"""Shared Redis client (uses the same URL as Celery broker)."""

import redis
from django.conf import settings


def get_redis() -> redis.Redis:
    """Return a Redis client connected to the broker database."""
    return redis.Redis.from_url(settings.CELERY_BROKER_URL, decode_responses=True)
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `import redis` | • **"the Redis client for Python".** |
| `from django.conf import settings` | • "settings". |
| `def get_redis() -> redis.Redis:` | • "function that returns a client". `-> redis.Redis` = "returns: a Redis client". |
| `return redis.Redis.from_url(settings.CELERY_BROKER_URL, decode_responses=True)` | • **"build a client from the URL".**<br> • `from_url` = "from a URL string".<br> • `settings.CELERY_BROKER_URL` = "`redis://localhost:6379/0`".<br> • `decode_responses=True` = "auto-decode bytes to text". Without this, `r.get("key")` returns `b'hello'` instead of `'hello'`.<br> |

> 🔍 **Package lesson: `redis` — from scratch**
>
> **`redis`** = the official Redis client for Python. **Redis** is an in-memory key-value store.
>
> **Everyday example:** Redis = a **very fast fridge**. Whatever you put in, you get out instantly.
>
> **Connection:**
> ```python
> import redis
> r = redis.Redis(host="localhost", port=6379, db=0, decode_responses=True)
> ```
>
> **Important commands:**
> • `r.set("key", "value")` — store.
> • `r.get("key")` — read.
> • `r.delete("key")` — delete.
> • `r.exists("key")` — does it exist?
> • `r.expire("key", 60)` — TTL: delete after 60s.
> • `r.sadd("set", "a")` — add to a Set.
> • `r.sismember("set", "a")` — is "a" in the Set?
> • `r.hset("hash", mapping={"a": 1})` — store multiple fields.
> • `r.hgetall("hash")` — all fields.
> • `r.lpush("list", "item")` — add to the head of a list.
> • `r.set("lock", "1", nx=True, ex=60)` — "only if not exists" + 60s TTL = **a distributed lock**.

---

### 🔹 File 17: `radar/services/dedup.py`

```python
"""Redis Set-based dedup to avoid re-processing the same post."""

from django.conf import settings

from .redis_client import get_redis


def _key(source_slug: str) -> str:
    return f"{settings.RADAR_DEDUP_KEY}:{source_slug}"


def is_duplicate(source_slug: str, external_id: str) -> bool:
    """Return True if we have seen this (source, external_id) before."""
    client = get_redis()
    return bool(client.sismember(_key(source_slug), external_id))


def mark_seen(source_slug: str, external_id: str) -> None:
    """Record a (source, external_id) pair as seen."""
    client = get_redis()
    client.sadd(_key(source_slug), external_id)


def mark_many_seen(source_slug: str, external_ids: list[str]) -> None:
    """Bulk-record seen IDs in a single roundtrip."""
    if not external_ids:
        return
    client = get_redis()
    client.sadd(_key(source_slug), *external_ids)


def is_duplicate_many(source_slug: str, external_ids: list[str]) -> list[bool]:
    """Bulk-check duplicates. Returns a bool list aligned with input."""
    if not external_ids:
        return []
    client = get_redis()
    pipeline = client.pipeline()
    for ext_id in external_ids:
        pipeline.sismember(_key(source_slug), ext_id)
    return [bool(v) for v in pipeline.execute()]
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `from .redis_client import get_redis` | • "the Redis connection function". |
| `def _key(source_slug: str) -> str:` | • **"the Redis key name".** `_` = "internal". |
| `return f"{settings.RADAR_DEDUP_KEY}:{source_slug}"` | • "e.g. `radar:dedup:mock`". `:` = "separator". |
| `def is_duplicate(source_slug, external_id):` | • "have we seen this before?". |
| `client = get_redis()` | • "connect". |
| `return bool(client.sismember(_key(source_slug), external_id))` | • **"`SISMEMBER` = 'is this member in the Set?'".** `bool()` = "convert to True/False". Redis returns 0 or 1. |
| `def mark_seen(source_slug, external_id):` | • "record as seen". |
| `client.sadd(_key(source_slug), external_id)` | • **"`SADD` = 'add to the Set'".** |
| `def mark_many_seen(source_slug, external_ids):` | • "bulk add". |
| `if not external_ids: return` | • "if the list is empty, return". |
| `client.sadd(_key(source_slug), *external_ids)` | • **"bulk add".** `*` = "unpack the list". `SADD key a b c` = "add a, b, c". **One network roundtrip, faster.** |
| `def is_duplicate_many(source_slug, external_ids):` | • "bulk check". |
| `if not external_ids: return []` | • "if empty, empty list". |
| `pipeline = client.pipeline()` | • **"`pipeline`" = "batched".** Sends multiple commands at once. **Like bulk shopping.** |
| `for ext_id in external_ids:` | • "loop". |
| `pipeline.sismember(...)` | • "queue the command". |
| `return [bool(v) for v in pipeline.execute()]` | • **"send them all at once".** `execute()` = "run". `[bool(v) for v in ...]` = "list comprehension" = "convert each result to bool". |

> 🔍 **Concept review: Redis Set — plain English**
>
> **Set** = "a collection with no duplicates". Adding an existing member does nothing.
>
> **Everyday example:** a guest list. If you add "Ali" twice, it still appears once.
>
> **Important commands:**
> • `SADD key member` — add.
> • `SISMEMBER key member` — is it there?
> • `SMEMBERS key` — get all.
> • `SCARD key` — count.
>
> **Why Set for dedup?** Because it **automatically** removes duplicates. And `SISMEMBER` is very fast — O(1) with a hash table.

> 🔍 **Concept review: Pipeline in Redis — plain English**
>
> **Pipeline** = "send multiple Redis commands together, get all results together".
>
> **Everyday example:** instead of going to the store 100 times, you bring **one shopping list** and go once. **100 network roundtrips = 1.**

---

### 🔹 File 18: `radar/services/rate_limit.py`

```python
"""Token bucket rate limiter backed by Redis (Lua script, atomic)."""

import time

from django.conf import settings

from .redis_client import get_redis

TOKEN_BUCKET_LUA = """
local key = KEYS[1]
local rate = tonumber(ARGV[1])
local capacity = tonumber(ARGV[2])
local now = tonumber(ARGV[3])

local bucket = redis.call('HMGET', key, 'tokens', 'last')
local tokens = tonumber(bucket[1]) or capacity
local last = tonumber(bucket[2]) or now

local elapsed = math.max(0, now - last)
tokens = math.min(capacity, tokens + elapsed * (rate / capacity))
last = now

local allowed = 0
if tokens >= 1 then
  tokens = tokens - 1
  allowed = 1
end

redis.call('HMSET', key, 'tokens', tokens, 'last', last)
redis.call('EXPIRE', key, 120)
return allowed
"""


def allow_request(source_slug: str) -> bool:
    """Return True if a request to this source is allowed right now."""
    client = get_redis()
    rate = settings.RADAR_RATE_LIMIT_PER_MIN / 60.0
    capacity = settings.RADAR_RATE_LIMIT_PER_MIN
    now = int(time.time())
    key = f"radar:rate:{source_slug}"
    allowed = client.eval(TOKEN_BUCKET_LUA, 1, key, rate, capacity, now)
    return bool(allowed)
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `import time` | • "the time module". `time.time()` = "seconds since epoch (1970)". |
| `from django.conf import settings` | • "settings". |
| `from .redis_client import get_redis` | • "the Redis connection". |
| `TOKEN_BUCKET_LUA = """..."""` | • **"the Lua code".** Lua is a small scripting language Redis understands. Triple `"""` = "multi-line string". |
| `local key = KEYS[1]` | • "the Redis key (argument 1)". `local` = "local variable". |
| `local rate = tonumber(ARGV[1])` | • "the rate (tokens per second)". `tonumber` = "convert to number". `ARGV` = "text arguments". |
| `local capacity = tonumber(ARGV[2])` | • "the bucket capacity". |
| `local now = tonumber(ARGV[3])` | • "the current time". |
| `local bucket = redis.call('HMGET', key, 'tokens', 'last')` | • **"read two Hash fields".** `HMGET` = "get multiple fields". `redis.call` = "call a Redis command". |
| `local tokens = tonumber(bucket[1]) or capacity` | • "current tokens". `or capacity` = "if absent, full". |
| `local last = tonumber(bucket[2]) or now` | • "the last time". |
| `local elapsed = math.max(0, now - last)` | • **"how much time has passed".** `math.max(0, ...)` = "at least 0". If time went backwards, don't go negative. |
| `tokens = math.min(capacity, tokens + elapsed * (rate / capacity))` | • **"the new tokens".** Tokens are added at the rate. `rate / capacity` = "tokens per second". `math.min(capacity, ...)` = "don't exceed capacity". |
| `last = now` | • "update the last time". |
| `local allowed = 0` | • "initial value". |
| `if tokens >= 1 then` | • "if at least 1 token is available...". |
| `tokens = tokens - 1` | • "...spend one". |
| `allowed = 1` | • "...allow it". |
| `end` | • "end of if". |
| `redis.call('HMSET', key, 'tokens', tokens, 'last', last)` | • "store the new tokens". |
| `redis.call('EXPIRE', key, 120)` | • "TTL 120 seconds". If it's no longer used, it gets cleaned up. |
| `return allowed` | • "1 = allow, 0 = deny". |
| `def allow_request(source_slug: str) -> bool:` | • "the main function". |
| `client = get_redis()` | • "connect". |
| `rate = settings.RADAR_RATE_LIMIT_PER_MIN / 60.0` | • "rate per second". E.g. "10 per minute → 0.167 per second". |
| `capacity = settings.RADAR_RATE_LIMIT_PER_MIN` | • "capacity = 10". |
| `now = int(time.time())` | • "current time as an integer". |
| `key = f"radar:rate:{source_slug}"` | • "the key name". |
| `allowed = client.eval(TOKEN_BUCKET_LUA, 1, key, rate, capacity, now)` | • **"run the Lua script".** `eval` = "run". `1` = "number of KEYS". `key` = "the key". `rate, capacity, now` = "ARGVs". **The whole operation is atomic.** |
| `return bool(allowed)` | • "convert to bool". |

> 🔍 **Concept review: Token Bucket — plain English**
>
> **Token Bucket** = "a bucket of tokens".
>
> **Everyday example:** imagine a bucket where **N tokens** drop every second. Each time you send a request, you take **1 token** from the bucket. If the bucket is empty, your request is **rejected**.
>
> **Why?** To avoid **inadvertently attacking** a site. E.g. "at most 10 requests per minute".

> 🔍 **Concept review: Lua Scripting in Redis — plain English**
>
> **Lua** = "a language Redis understands".
>
> **The problem:** if you want to do "check, and if allowed, set" in Python, you need **three network roundtrips**. Between those, another Worker could do the same → **race condition**.
>
> **The fix:** Lua runs **inside Redis itself**. **The whole operation is one atomic transaction.**

---

### 🔹 File 19: `radar/services/lock.py`

```python
"""Distributed lock per source using Redis SET NX EX."""

from django.conf import settings

from .redis_client import get_redis


def acquire(source_slug: str) -> bool:
    """Try to acquire the lock for a source. Returns True on success."""
    client = get_redis()
    key = f"radar:lock:{source_slug}"
    return bool(client.set(key, "1", nx=True, ex=settings.RADAR_LOCK_TTL))


def release(source_slug: str) -> None:
    """Release the lock for a source (safe no-op if not held)."""
    client = get_redis()
    client.delete(f"radar:lock:{source_slug}")
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `from .redis_client import get_redis` | • "the Redis connection". |
| `def acquire(source_slug: str) -> bool:` | • "acquire the lock". |
| `client = get_redis()` | • "connect". |
| `key = f"radar:lock:{source_slug}"` | • "the key name". |
| `return bool(client.set(key, "1", nx=True, ex=settings.RADAR_LOCK_TTL))` | • **"`SET` with `NX` and `EX`".**<br> • `nx=True` = **"`NX` = Only if Not eXists"** = "only if it doesn't exist".<br> • `ex=60` = "TTL 60 seconds".<br> • **This is an atomic command.** "Only if nobody holds it, take it."<br> • `bool()` = "convert to True/False".<br> |
| `def release(source_slug: str) -> None:` | • "release the lock". `-> None` = "no return value". |
| `client = get_redis()` | • "connect". |
| `client.delete(f"radar:lock:{source_slug}")` | • "delete the key". |

> 🔍 **Concept review: Distributed Lock — plain English**
>
> **Distributed Lock** = "a lock that all Workers can see".
>
> **The problem:** two Workers try to scrape the Mock source at the same time. Both call `get_or_create`. **Who wins?**
>
> **The fix:** before scraping, each Worker tries to acquire the lock. **Only one succeeds.**
>
> **Everyday example:** a conference room. Before the meeting, you check "is the door locked?". If not, you lock it.
>
> **Why TTL?** If a Worker crashes without releasing the lock, it stays locked **forever**. With `ex=60`, it auto-releases after 60s.

---

### 🔹 File 20: `radar/services/progress.py`

```python
"""Per-run progress tracked in a Redis Hash."""

from .redis_client import get_redis


def _key(run_id: str) -> str:
    return f"radar:progress:{run_id}"


def start(run_id: str, total: int) -> None:
    """Initialize progress for a scraping run."""
    client = get_redis()
    client.hset(
        _key(run_id),
        mapping={"total": total, "done": 0, "failed": 0, "status": "running"},
    )
    client.expire(_key(run_id), 3600)


def increment(run_id: str, field: str = "done") -> None:
    """Increment a field (`done` or `failed`)."""
    client = get_redis()
    client.hincrby(_key(run_id), field, 1)


def finish(run_id: str, status: str = "finished") -> None:
    """Mark the run as finished."""
    client = get_redis()
    client.hset(_key(run_id), "status", status)


def get(run_id: str) -> dict:
    """Return the progress dict (empty if unknown)."""
    client = get_redis()
    return client.hgetall(_key(run_id))
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `from .redis_client import get_redis` | • "the Redis connection". |
| `def _key(run_id: str) -> str:` | • "the key name". |
| `return f"radar:progress:{run_id}"` | • "e.g. `radar:progress:abc-123`". |
| `def start(run_id: str, total: int) -> None:` | • "start progress". |
| `client = get_redis()` | • "connect". |
| `client.hset(_key(run_id), mapping={...})` | • **"store multiple Hash fields".**<br> • `hset` = "store multiple fields".<br> • `mapping` = "a dict".<br> • `total` = "total sources".<br> • `done` = "done".<br> • `failed` = "failed".<br> • `status` = "running".<br> |
| `client.expire(_key(run_id), 3600)` | • "TTL 1 hour". |
| `def increment(run_id: str, field: str = "done") -> None:` | • "increment a field". `field: str = "done"` = "default `done`". |
| `client.hincrby(_key(run_id), field, 1)` | • **"`HINCRBY` = increment a field".** `+1` on `done` or `failed`. **Atomic** — two Workers at once don't collide. |
| `def finish(run_id: str, status: str = "finished") -> None:` | • "finish". |
| `client.hset(_key(run_id), "status", status)` | • "set the status". |
| `def get(run_id: str) -> dict:` | • "get progress". |
| `return client.hgetall(_key(run_id))` | • **"all fields".** Returns a dict. |

---

### 🔹 File 21: `radar/services/skill_extractor.py`

```python
"""Extract skill slugs from free-form text using a keyword map."""

SKILL_KEYWORDS = {
    "python": ["python"],
    "django": ["django"],
    "flask": ["flask"],
    "fastapi": ["fastapi"],
    "javascript": ["javascript", " js ", "js,", "js."],
    "react": ["react", "react.js", "reactjs"],
    "vue": ["vue", "vue.js"],
    "node": ["node", "nodejs", "node.js"],
    "css": ["css", "stylesheet"],
    "html": ["html"],
    "postgresql": ["postgres", "postgresql"],
    "mysql": ["mysql"],
    "redis": ["redis"],
    "celery": ["celery"],
    "docker": ["docker"],
    "kubernetes": ["kubernetes", "k8s"],
    "aws": ["aws", "amazon web services"],
    "linux": ["linux", "ubuntu", "debian"],
    "rest": ["rest", "rest api", "restful"],
    "graphql": ["graphql"],
    "scraping": ["scraping", "scraper", "crawler"],
    "beautifulsoup": ["beautifulsoup", "bs4"],
    "devops": ["devops"],
    "flutter": ["flutter", "dart"],
    "android": ["android", "kotlin"],
    "ios": ["ios", "swift"],
}


def extract_skills(text: str) -> list[str]:
    """Return the list of skill slugs found in the text."""
    if not text:
        return []
    haystack = f" {text.lower()} "
    found: list[str] = []
    for slug, keywords in SKILL_KEYWORDS.items():
        if any(kw in haystack for kw in keywords):
            found.append(slug)
    return found
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `SKILL_KEYWORDS = {...}` | • **"skill → keywords map".** A dict: key = skill slug, value = list of keywords. |
| `"python": ["python"],` | • "if `python` is in the text, then skill `python`". |
| `"javascript": ["javascript", " js ", "js,", "js."],` | • "multiple patterns". ` js ` with spaces on both sides so it matches mid-sentence but not `json`. |
| `"react": ["react", "react.js", "reactjs"],` | • "same pattern". |
| `"postgresql": ["postgres", "postgresql"],` | • "same pattern". |
| `"kubernetes": ["kubernetes", "k8s"],` | • "same pattern". `k8s` = "short for Kubernetes". |
| `"aws": ["aws", "amazon web services"],` | • "same pattern". |
| `def extract_skills(text: str) -> list[str]:` | • "the extraction function". |
| `if not text: return []` | • "if the text is empty, return empty". |
| `haystack = f" {text.lower()} "` | • **"the search text".**<br> • `text.lower()` = "all lowercase".<br> • `f" {..} "` = "spaces at both ends".<br> • **Why spaces?** So ` js ` matches mid-sentence but `js` in `json` doesn't. **A boundary trick.**<br> |
| `found: list[str] = []` | • "empty list for the result". |
| `for slug, keywords in SKILL_KEYWORDS.items():` | • "loop over all skills". `items()` = "each (key, value)". |
| `if any(kw in haystack for kw in keywords):` | • **"if at least one keyword is in the text".** `any()` = "at least one". |
| `found.append(slug)` | • "add". |
| `return found` | • "return the list of found skills". |

---

### 🔹 File 22: `radar/services/matcher.py`

```python
"""Score a post against a user profile."""

from accounts.models import UserProfile


def score_post_for_user(post, profile: UserProfile) -> tuple[int, dict]:
    """Return (score 0-100, reasons dict) for a (post, profile) pair."""
    user_skills = set(profile.skills.values_list("slug", flat=True))
    if not user_skills:
        return 0, {"matched": [], "missing": [], "reason": "no user skills"}

    post_skills = set(post.skills_required.values_list("slug", flat=True))
    if not post_skills:
        return 0, {"matched": [], "missing": [], "reason": "post has no skills"}

    matched = user_skills & post_skills
    missing = post_skills - user_skills

    coverage = len(matched) / len(post_skills)
    relevance = len(matched) / len(user_skills)

    score = int(round((0.7 * coverage + 0.3 * relevance) * 100))

    return score, {
        "matched": sorted(matched),
        "missing": sorted(missing),
        "coverage": round(coverage, 2),
        "relevance": round(relevance, 2),
    }
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `from accounts.models import UserProfile` | • "the `UserProfile` model". For the type hint. |
| `def score_post_for_user(post, profile: UserProfile) -> tuple[int, dict]:` | • "the scoring function". `-> tuple[int, dict]` = "returns: tuple (number, dict)". |
| `user_skills = set(profile.skills.values_list("slug", flat=True))` | • **"user skills as a Set".**<br> • `values_list("slug", flat=True)` = "only the `slug` column, as a flat list".<br> • `set()` = "convert to Set" (no duplicates).<br> |
| `if not user_skills: return 0, {...}` | • "if the user has no skills, score 0". `reason` = "the reason". |
| `post_skills = set(post.skills_required.values_list("slug", flat=True))` | • "post skills as a Set". |
| `if not post_skills: return 0, {...}` | • "if the post has no skills, 0". |
| `matched = user_skills & post_skills` | • **"`&` = Set intersection".** Skills the user has **and** the post wants. |
| `missing = post_skills - user_skills` | • **"`-` = Set difference".** Skills the post wants but the user doesn't have. |
| `coverage = len(matched) / len(post_skills)` | • **"coverage".** "How much of the post's needs do you cover?" 0 to 1. |
| `relevance = len(matched) / len(user_skills)` | • **"relevance".** "How much of your skills are being used?" 0 to 1. |
| `score = int(round((0.7 * coverage + 0.3 * relevance) * 100))` | • **"the final score".** 70% weight on coverage, 30% on relevance. `round()` = "round". `int()` = "to integer". |
| `return score, {...}` | • "return". |
| `"matched": sorted(matched)` | • "matched skills, sorted". `sorted()` = "sort". |
| `"missing": sorted(missing)` | • "missing skills, sorted". |
| `"coverage": round(coverage, 2)` | • "coverage with 2 decimals". |
| `"relevance": round(relevance, 2)` | • "relevance with 2 decimals". |

**Why 70/30?** Because coverage matters more. If the user has everything the post wants, the post is relevant even if the user's other skills go unused.

---

### 🔹 File 23: `radar/tasks.py`

```python
"""Celery tasks for the Freelance Radar pipeline."""

import logging
import uuid

from celery import chord, shared_task
from django.utils import timezone

from accounts.models import Skill, UserProfile
from .models import Match, RawPost, Source
from .scrapers.registry import get_scraper
from .services import dedup, lock, progress, rate_limit
from .services.matcher import score_post_for_user
from .services.skill_extractor import extract_skills

logger = logging.getLogger(__name__)


@shared_task(
    bind=True,
    autoretry_for=(Exception,),
    max_retries=3,
    retry_backoff=True,
    acks_late=True,
)
def scrape_source(self, source_id: int, run_id: str | None = None) -> dict:
    """Scrape a single Source. Returns a result dict for the chord callback."""
    source = Source.objects.get(pk=source_id)

    if not lock.acquire(source.slug):
        return {"source_id": source_id, "new_posts": 0, "status": "locked"}

    try:
        if not rate_limit.allow_request(source.slug):
            return {"source_id": source_id, "new_posts": 0, "status": "rate_limited"}

        scraper = get_scraper(source)
        scraped = scraper.fetch()

        new_posts = []
        for sp in scraped:
            post, created = RawPost.objects.get_or_create(
                source=source,
                external_id=sp.external_id,
                defaults={
                    "title": sp.title,
                    "description": sp.description,
                    "url": sp.url,
                    "budget": sp.budget,
                    "posted_at": sp.posted_at,
                    "raw_json": sp.raw or {},
                },
            )
            if created:
                dedup.mark_seen(source.slug, sp.external_id)
                new_posts.append(post)

        source.last_scraped_at = timezone.now()
        source.save(update_fields=["last_scraped_at"])

        for post in new_posts:
            process_raw_post.delay(post.id)

        if run_id:
            progress.increment(run_id, "done")

        return {
            "source_id": source_id,
            "source_slug": source.slug,
            "new_posts": len(new_posts),
            "status": "ok",
        }
    except Exception:
        if run_id:
            progress.increment(run_id, "failed")
        raise
    finally:
        lock.release(source.slug)


@shared_task(bind=True)
def scrape_all_sources(self) -> str:
    """Fan-out: scrape every active source in parallel, then finalize via chord."""
    sources = list(Source.objects.filter(is_active=True))
    if not sources:
        return "No active sources."

    run_id = str(uuid.uuid4())
    progress.start(run_id, len(sources))

    header = [scrape_source.s(src.id, run_id) for src in sources]
    chord(header)(finalize_scrape_run.s(run_id))

    return f"Dispatched {len(sources)} scraping tasks (run_id={run_id})"


@shared_task
def finalize_scrape_run(results: list, run_id: str) -> str:
    """Chord callback: runs after every scrape_source completes."""
    progress.finish(run_id, "finished")
    total_new = sum((r or {}).get("new_posts", 0) for r in results)
    errors = sum(1 for r in results if not isinstance(r, dict))
    logger.info(
        "Scrape run %s finished: %s new posts, %s errors", run_id, total_new, errors
    )
    return f"Run {run_id} finished: {total_new} new posts, {errors} errors"


@shared_task(bind=True, acks_late=True)
def process_raw_post(self, post_id: int) -> str:
    """Extract skills from the post text and mark it as processed."""
    try:
        post = RawPost.objects.get(pk=post_id)
    except RawPost.DoesNotExist:
        logger.warning(
            "process_raw_post: post %s no longer exists; skipping.", post_id
        )
        return f"Post {post_id} not found"

    text = f"{post.title}\n{post.description}"
    skill_slugs = extract_skills(text)
    skill_objs = list(Skill.objects.filter(slug__in=skill_slugs))
    post.skills_required.set(skill_objs)

    post.status = RawPost.Status.PROCESSED
    post.save(update_fields=["status"])

    match_post_for_all_users.delay(post_id)
    return f"Processed post {post_id} with {len(skill_objs)} skills"


@shared_task(bind=True)
def match_post_for_all_users(self, post_id: int) -> str:
    """Score a post against every UserProfile and store Match rows."""
    try:
        post = RawPost.objects.get(pk=post_id)
    except RawPost.DoesNotExist:
        logger.warning(
            "match_post_for_all_users: post %s no longer exists; skipping.", post_id
        )
        return f"Post {post_id} not found"

    profiles = UserProfile.objects.select_related("user").prefetch_related("skills")

    new_matches = 0
    for profile in profiles:
        score, reasons = score_post_for_user(post, profile)
        if score < profile.min_score:
            continue
        _, created = Match.objects.update_or_create(
            user=profile.user,
            post=post,
            defaults={"score": score, "reasons": reasons},
        )
        if created:
            new_matches += 1

    return f"Post {post_id} matched {new_matches} new user(s)"


def push_failure_to_dlq(task_name: str, task_id: str, exc: Exception) -> None:
    """Append a failed-task descriptor to a Redis list (Dead-Letter Queue)."""
    from .services.redis_client import get_redis

    try:
        client = get_redis()
        client.lpush(
            "radar:dlq",
            f"{task_name}\|{task_id}\|{type(exc).__name__}: {exc}",
        )
        client.ltrim("radar:dlq", 0, 499)
    except Exception:
        logger.exception("Failed to push to DLQ")
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `import logging` | • "logging tool". |
| `import uuid` | • "UUID tool". |
| `from celery import chord, shared_task` | • `chord` = "a combination of group + callback".<br> • `shared_task` = "task decorator".<br> |
| `from django.utils import timezone` | • `timezone.now()` = "now with timezone". |
| `from accounts.models import Skill, UserProfile` | • "the accounts models". |
| `from .models import Match, RawPost, Source` | • "the radar models". |
| `from .scrapers.registry import get_scraper` | • "the scraper factory". |
| `from .services import dedup, lock, progress, rate_limit` | • "the four services". |
| `from .services.matcher import score_post_for_user` | • "the scoring function". |
| `from .services.skill_extractor import extract_skills` | • "the skill extraction function". |
| `logger = logging.getLogger(__name__)` | • "logger". |
| `@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3, retry_backoff=True, acks_late=True)` | • **"task decorator".**<br> • `bind=True` = "make the first parameter `self`".<br> • `autoretry_for=(Exception,)` = "if any error, auto retry".<br> • `max_retries=3` = "at most 3 times".<br> • `retry_backoff=True` = "space out attempts".<br> • `acks_late=True` = "ack after execution".<br> |
| `def scrape_source(self, source_id: int, run_id: str \| None = None) -> dict:` | • "the task to scrape one source". `run_id: str \| None = None` = "optional". |
| `source = Source.objects.get(pk=source_id)` | • "get the source". `pk` = "primary key". |
| `if not lock.acquire(source.slug): return {...}` | • **"if the lock is held, return".** `status: 'locked'`. |
| `try: ... finally: lock.release(source.slug)` | • **"always release the lock".** Even on exception. |
| `if not rate_limit.allow_request(source.slug): return {...}` | • "if the rate limit is hit, return". `status: 'rate_limited'`. |
| `scraper = get_scraper(source)` | • "get the right scraper". |
| `scraped = scraper.fetch()` | • **"scrape".** This line may raise (if the network drops). `autoretry` catches it. |
| `new_posts = []` | • "list of new posts". |
| `for sp in scraped:` | • "loop over each scraped post". |
| `post, created = RawPost.objects.get_or_create(...)` | • **"`get_or_create`" = "get it if it exists, otherwise create it".**<br> • `source=source` = "the key".<br> • `external_id=sp.external_id` = "the second key".<br> • `defaults` = "if created, use these values".<br> • **This is the Idempotency guarantee.**<br> |
| `if created: dedup.mark_seen(...); new_posts.append(post)` | • "if it was created, record it in Redis and add it to the list". |
| `source.last_scraped_at = timezone.now()` | • "the last scrape time". |
| `source.save(update_fields=["last_scraped_at"])` | • "save. Only the `last_scraped_at` field". `update_fields` = "only these fields". **Faster.** |
| `for post in new_posts: process_raw_post.delay(post.id)` | • **"Fan-out".** For each new post, send a processing task. |
| `if run_id: progress.increment(run_id, "done")` | • "if `run_id` is present, increment the `done` counter". |
| `return {"source_id": ..., "status": "ok"}` | • "the result for the chord". |
| `except Exception: progress.increment(run_id, "failed"); raise` | • "if error, increment the `failed` counter and re-raise". `raise` = "let autoretry catch it". |
| `finally: lock.release(source.slug)` | • "always release the lock". |
| `@shared_task(bind=True)` | • "decorator". `bind=True` = "`self` for accessing `request`". |
| `def scrape_all_sources(self) -> str:` | • "the main task". |
| `sources = list(Source.objects.filter(is_active=True))` | • "all active sources". `list()` = "convert to a list". |
| `if not sources: return "No active sources."` | • "if none, return". |
| `run_id = str(uuid.uuid4())` | • **"the run ID".** `uuid.uuid4()` = "a random UUID". `str()` = "convert to string". |
| `progress.start(run_id, len(sources))` | • "start the progress". |
| `header = [scrape_source.s(src.id, run_id) for src in sources]` | • **"`.s` = signature".** Builds a task **without running it**. `header` = "the task list". `[... for ...]` = "list comprehension". |
| `chord(header)(finalize_scrape_run.s(run_id))` | • **"`chord` = 'all header tasks, then the callback'".** `finalize_scrape_run` runs after all `scrape_source` tasks finish. **`results`** = list of outputs from all `scrape_source` tasks. |
| `return f"Dispatched ..."` | • "message". |
| `@shared_task def finalize_scrape_run(results, run_id):` | • "the chord callback". `results` = "the list of outputs from all `scrape_source` tasks". |
| `progress.finish(run_id, "finished")` | • "finish". |
| `total_new = sum((r or {}).get("new_posts", 0) for r in results)` | • **"total new posts".** `(r or {})` = "if None, empty dict". `sum(...)` = "sum". |
| `errors = sum(1 for r in results if not isinstance(r, dict))` | • **"error count".** `isinstance(r, dict)` = "is it a dict?". If not, that task failed. |
| `logger.info(...)` | • "info log". |
| `return f"Run {run_id} finished: ..."` | • "summary message". |
| `@shared_task(bind=True, acks_late=True)` | • "processing decorator". |
| `def process_raw_post(self, post_id: int) -> str:` | • "the processing task". |
| `try: post = RawPost.objects.get(pk=post_id)` | • "get the post". |
| `except RawPost.DoesNotExist: return ...` | • **"if the post doesn't exist, log a warning and return".** Why? Because queued tasks may run after the post is deleted. |
| `text = f"{post.title}\n{post.description}"` | • "the text to extract from". `\n` = "newline". |
| `skill_slugs = extract_skills(text)` | • "extract the skills". |
| `skill_objs = list(Skill.objects.filter(slug__in=skill_slugs))` | • "get them from the DB". `slug__in` = "if the slug is in this list". |
| `post.skills_required.set(skill_objs)` | • **"set the ManyToMany".** `.set()` = "replace". |
| `post.status = RawPost.Status.PROCESSED` | • "status: processed". |
| `post.save(update_fields=["status"])` | • "save. Only the status field". |
| `match_post_for_all_users.delay(post_id)` | • "next Fan-out". |
| `@shared_task def match_post_for_all_users(self, post_id):` | • "the matching task". |
| `try: post = RawPost.objects.get(pk=post_id)` | • "get the post". |
| `except RawPost.DoesNotExist: return ...` | • "if absent, return". |
| `profiles = UserProfile.objects.select_related("user").prefetch_related("skills")` | • **"query optimization".** `select_related` = "JOIN for FK". `prefetch_related` = "separate query for M2M". **Without this, N+1 queries happen.** |
| `new_matches = 0` | • "counter". |
| `for profile in profiles:` | • "loop". |
| `score, reasons = score_post_for_user(post, profile)` | • "score it". |
| `if score < profile.min_score: continue` | • "if below the minimum, skip". `continue` = "go to next". |
| `_, created = Match.objects.update_or_create(...)` | • **"update if exists, create if not".** `defaults` = "values". |
| `if created: new_matches += 1` | • "if newly created, count it". |
| `def push_failure_to_dlq(task_name, task_id, exc):` | • "the DLQ function". |
| `from .services.redis_client import get_redis` | • "import inside the function" — to avoid a circular import. |
| `client = get_redis()` | • "connect". |
| `client.lpush("radar:dlq", f"{task_name}\|{task_id}\|{...}")` | • **"`LPUSH` = add to the head of the list".** `dlq` = "dead-letter queue". `\|` = "separator". |
| `client.ltrim("radar:dlq", 0, 499)` | • **"keep only the last 500".** `LTRIM` = "trim". Prevents Redis from filling up. |
| `except Exception: logger.exception(...)` | • "if error, log". `logger.exception` = "log + traceback". |

> 🔍 **Concept review: Chord**
>
> **Chord** = "`group` + callback".
>
> **Everyday example:** turn on 3 washing machines at once; when all finish, dry the clothes.

> 🔍 **Concept review: `.s()` = signature**
>
> **`.s()`** = "build a signature" = "build a task **without running it**".
>
> **`.delay()`** = "build it and send it to the queue".
> **`.s()`** = "just build it" (for Canvas).

> 🔍 **Concept review: `select_related` and `prefetch_related`**
>
> **The N+1 problem:** if you have 100 profiles and for each you read `profile.user`, you're making **101 queries** to the DB.
>
> **Fix:** `select_related` for FK, `prefetch_related` for M2M. **1-2 queries instead of 101.**

---

### 🔹 File 24: `radar/apps.py` and `radar/signals.py`

```python
# radar/apps.py
from django.apps import AppConfig


class RadarConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "radar"

    def ready(self):
        from . import signals
```

```python
# radar/signals.py
"""Celery signal handlers."""

from celery.signals import task_failure

from .tasks import push_failure_to_dlq


@task_failure.connect
def on_task_failure(sender=None, task_id=None, exception=None, **kwargs):
    """Mirror every failed Celery task into a Redis Dead-Letter Queue."""
    if sender is None or exception is None:
        return
    push_failure_to_dlq(sender.name, task_id or "", exception)
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `from django.apps import AppConfig` | • "the app settings class". |
| `class RadarConfig(AppConfig):` | • "the settings class for the `radar` app". |
| `default_auto_field = "django.db.models.BigAutoField"` | • "the default primary-key type". `BigAutoField` = "a large auto-incrementing integer". |
| `name = "radar"` | • "the app name". Must match the folder name. |
| `def ready(self):` | • **"when Django is ready, this runs".** `ready` = "ready". |
| `from . import signals` | • **"import the signals".** This line runs `@task_failure.connect`. |
| `from celery.signals import task_failure` | • **"the `task_failure` signal".** Whenever a task fails, this signal fires. |
| `from .tasks import push_failure_to_dlq` | • "the DLQ function". |
| `@task_failure.connect` | • **"subscribe to the `task_failure` signal".** Whenever a task fails, this function is called. |
| `def on_task_failure(sender=None, task_id=None, exception=None, **kwargs):` | • "the signal parameters". `sender` = "the task". `task_id` = "the ID". `exception` = "the error". `**kwargs` = "the rest". |
| `if sender is None or exception is None: return` | • "if not enough info, return". **Guard.** |
| `push_failure_to_dlq(sender.name, task_id or "", exception)` | • "go to DLQ". `task_id or ""` = "if None, empty string". |

---

### 🔹 File 25: `radar/views.py`

```python
"""User-facing views: dashboard and post redirect."""

from django.contrib.auth.decorators import login_required
from django.http import HttpResponseBadRequest, HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_GET

from .models import Match, RawPost


@login_required
@require_GET
def dashboard(request):
    """List posts matched to the current user."""
    matches = (
        Match.objects.filter(user=request.user)
        .select_related("post", "post__source")
        .prefetch_related("post__skills_required")
        .order_by("-score", "-created_at")[:50]
    )
    return render(request, "radar/dashboard.html", {"matches": matches})


@login_required
@require_GET
def go(request, post_id: int):
    """Redirect to the original post URL on the source site."""
    post = get_object_or_404(RawPost, pk=post_id)
    if not post.url:
        return HttpResponseBadRequest("Post has no URL.")
    return HttpResponseRedirect(post.url)
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `from django.contrib.auth.decorators import login_required` | • "the `@login_required` decorator". |
| `from django.http import HttpResponseBadRequest, HttpResponseRedirect` | • `HttpResponseBadRequest` = "a 400 response".<br> • `HttpResponseRedirect` = "a redirect response".<br> |
| `from django.shortcuts import get_object_or_404, render` | • `get_object_or_404` = "get or 404".<br> • `render` = "render a template".<br> |
| `from django.views.decorators.http import require_GET` | • "the `@require_GET` decorator". |
| `from .models import Match, RawPost` | • "two models". |
| `@login_required` | • **"only logged-in users".** If not, redirect to `/accounts/login/`. |
| `@require_GET` | • "GET only". POST → 405. |
| `def dashboard(request):` | • "the dashboard view". |
| `Match.objects.filter(user=request.user)` | • "only this user's matches". `request.user` = "the logged-in user". |
| `.select_related("post", "post__source")` | • **"JOIN for FKs".** One query instead of N+1. |
| `.prefetch_related("post__skills_required")` | • "separate query for M2M". |
| `.order_by("-score", "-created_at")[:50]` | • "sort: highest score first, newest". `[:50]` = "only the first 50". |
| `return render(request, "radar/dashboard.html", {"matches": matches})` | • "render the template with context". |
| `@login_required @require_GET def go(request, post_id):` | • "the redirect view". |
| `post = get_object_or_404(RawPost, pk=post_id)` | • "get or 404". |
| `if not post.url: return HttpResponseBadRequest(...)` | • "if no URL, 400". |
| `return HttpResponseRedirect(post.url)` | • **"redirect to the original URL".** The user goes to the source site. |

---

### 🔹 File 26: `radar/urls.py`

```python
from django.urls import path

from . import views

app_name = "radar"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("go/<int:post_id>/", views.go, name="go"),
]
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `from django.urls import path` | • "the `path` function". |
| `from . import views` | • "the views". |
| `app_name = "radar"` | • **"namespace".** For `{% url 'radar:dashboard' %}`. |
| `path("", views.dashboard, name="dashboard")` | • "`/` → the dashboard view". |
| `path("go/<int:post_id>/", views.go, name="go")` | • "`/go/<id>/` → the redirect view". `<int:post_id>` = "an integer parameter". |

---

### 🔹 File 27: `radar/templates/radar/base.html`

```html
{% load static %}
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{% block title %}Freelance Radar{% endblock %}</title>
  <link rel="stylesheet" href="{% static 'radar/css/radar.css' %}">
</head>
<body>
  <header class="topbar">
    <a href="{% url 'radar:dashboard' %}" class="brand">Freelance Radar</a>
    <nav>
      {% if user.is_authenticated %}
        <span class="muted">Hi, {{ user.username }}</span>
        <form method="post" action="{% url 'logout' %}" class="inline-form">
          {% csrf_token %}
          <button type="submit" class="link-btn">Log out</button>
        </form>
      {% else %}
        <a href="{% url 'login' %}">Log in</a>
      {% endif %}
    </nav>
  </header>

  <main class="container">
    {% block content %}{% endblock %}
  </main>

  <footer class="footer">
    <small>Lesson 18 demo. Respect robots.txt and source APIs.</small>
  </footer>
</body>
</html>
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `{% load static %}` | • "load the static library". For `{% static %}`. |
| `<!doctype html>` | • "tell the browser this is HTML5". |
| `<html lang="en">` | • "the document root, language English". |
| `<head>...</head>` | • "the head section". |
| `<meta charset="utf-8">` | • "UTF-8 encoding" (supports Persian, etc.). |
| `<meta name="viewport" ...>` | • "mobile display settings". |
| `<title>{% block title %}...{% endblock %}</title>` | • "page title". `block` = "replaceable". |
| `<link rel="stylesheet" href="{% static 'radar/css/radar.css' %}">` | • "link the CSS". `{% static '...' %}` = "tell Django to look for this file in each app's static folder". |
| `<body>` | • "the body section". |
| `<header class="topbar">` | • "the header". |
| `<a href="{% url 'radar:dashboard' %}" class="brand">Freelance Radar</a>` | • "the link to the dashboard". `{% url 'radar:dashboard' %}` = "reverse URL". |
| `<nav>` | • "the navigation section". |
| `{% if user.is_authenticated %}` | • "if the user is logged in". |
| `<span class="muted">Hi, {{ user.username }}</span>` | • "hello to the user". `{{ user.username }}` = "username". |
| `<form method="post" action="{% url 'logout' %}">` | • **"a POST form for logout".** Django 5+ accepts only POST. `{% url 'logout' %}` = "the URL from `django.contrib.auth.urls`". |
| `{% csrf_token %}` | • "CSRF token". |
| `<button type="submit" class="link-btn">Log out</button>` | • "the button". |
| `{% else %}<a href="{% url 'login' %}">Log in</a>{% endif %}` | • "if not logged in, show the login link". |
| `<main class="container">` | • "the content section". |
| `{% block content %}{% endblock %}` | • "the content block". A child template fills this. |
| `<footer class="footer">` | • "the footer". |
| `<small>...</small>` | • "small text". |

> 🔍 **Concept review: CSRF Token**
>
> **CSRF** = Cross-Site Request Forgery.
>
> **Everyday example:** a malicious site tries to (from your browser, while you're logged in to your bank) send a money transfer. Without a token, the bank thinks you're doing it yourself.
>
> **Fix:** Django adds a **unique token** to every form. When the form is submitted, Django checks that the token matches your session. **Without a token, the request is rejected.**

---

### 🔹 File 28: `radar/templates/radar/dashboard.html`

```html
{% extends "radar/base.html" %}
{% block title %}Dashboard — Freelance Radar{% endblock %}

{% block content %}
<h1>Your Matches</h1>
<p class="muted">{{ matches|length }} match{{ matches|length|pluralize }} found.</p>

{% if matches %}
<table class="matches">
  <thead>
    <tr>
      <th>Score</th>
      <th>Title</th>
      <th>Source</th>
      <th>Budget</th>
      <th>Skills</th>
      <th></th>
    </tr>
  </thead>
  <tbody>
    {% for m in matches %}
    <tr>
      <td><span class="score">{{ m.score }}%</span></td>
      <td>{{ m.post.title }}</td>
      <td><code>{{ m.post.source.slug }}</code></td>
      <td>{{ m.post.budget|default:"—" }}</td>
      <td>
        {% for s in m.reasons.matched %}<span class="chip">{{ s }}</span>{% endfor %}
        {% for s in m.reasons.missing %}<span class="chip chip-missing">{{ s }}</span>{% endfor %}
      </td>
      <td><a class="btn" href="{% url 'radar:go' m.post.id %}" target="_blank" rel="noopener">Open ↗</a></td>
    </tr>
    {% endfor %}
  </tbody>
</table>
{% else %}
<p class="empty">No matches yet. Wait for the next scrape run, or add more skills to your profile in the admin.</p>
{% endif %}
{% endblock %}
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `{% extends "radar/base.html" %}` | • **"inherit from the base template".** |
| `{% block title %}...{% endblock %}` | • "the title". |
| `{% block content %}` | • "start the content block". |
| `<h1>Your Matches</h1>` | • "the main heading". |
| `{{ matches\|length }}` | • **"the `length` filter".** The number of items in the list. `\|` = "filter". |
| `{{ matches\|length\|pluralize }}` | • **"`pluralize` = 'if not 1, add s'".** "1 match" vs "5 matches". |
| `{% if matches %}` | • "if we have matches". |
| `<table class="matches">` | • "the table". |
| `<thead>` | • "the table head". |
| `<tr>` | • "row". |
| `<th>Score</th>` | • "column header". `th` = "table header". |
| `<tbody>` | • "the table body". |
| `{% for m in matches %}` | • "loop over the matches". |
| `<td><span class="score">{{ m.score }}%</span></td>` | • "the score". `td` = "table data". |
| `<td>{{ m.post.title }}</td>` | • "the title". |
| `<td><code>{{ m.post.source.slug }}</code></td>` | • "source slug". `<code>` = "monospace font". |
| `<td>{{ m.post.budget\|default:"—" }}</td>` | • **"`default` = 'if empty, use `—`'".** |
| `{% for s in m.reasons.matched %}` | • "loop over matched skills". |
| `<span class="chip">{{ s }}</span>` | • "a chip". |
| `{% for s in m.reasons.missing %}` | • "loop over missing skills". |
| `<span class="chip chip-missing">{{ s }}</span>` | • "a chip with a different class". |
| `<a class="btn" href="{% url 'radar:go' m.post.id %}" target="_blank" rel="noopener">Open ↗</a>` | • "the link". `target="_blank"` = "new tab". `rel="noopener"` = "security". |
| `{% else %}` | • "if no matches". |
| `<p class="empty">...</p>` | • "the empty message". |
| `{% endif %}` | • "end if". |

---

### 🔹 File 29: `radar/templates/registration/login.html`

```html
{% extends "radar/base.html" %}
{% block title %}Log in — Freelance Radar{% endblock %}

{% block content %}
<h1>Log in</h1>
<form method="post" class="form">
  {% csrf_token %}
  {{ form.as_p }}
  <button type="submit" class="btn">Log in</button>
</form>
{% endblock %}
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `{% extends "radar/base.html" %}` | • "inherit from the base template". |
| `{% block title %}...{% endblock %}` | • "the title". |
| `{% block content %}` | • "start the content block". |
| `<h1>Log in</h1>` | • "the heading". |
| `<form method="post" class="form">` | • "POST form". |
| `{% csrf_token %}` | • "CSRF token". |
| `{{ form.as_p }}` | • **"the form rendered with paragraphs".** Django itself builds the login form from `django.contrib.auth.urls`. |
| `<button type="submit" class="btn">Log in</button>` | • "the button". |
| `{% endblock %}` | • "end". |

---

### 🔹 File 30: `radar/static/radar/css/radar.css`

```css
* { box-sizing: border-box; }
body {
  margin: 0;
  font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
  background: #f6f7fb;
  color: #1f2330;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 24px;
  background: #1f2330;
  color: #fff;
}
.topbar .brand { color: #ffb648; font-weight: 700; text-decoration: none; font-size: 1.1rem; }
.topbar nav { display: flex; align-items: center; gap: 12px; }
.topbar nav a { color: #ffb648; text-decoration: none; }
.inline-form { display: inline; margin: 0; }
.link-btn {
  background: none; border: none; color: #ffb648; cursor: pointer;
  font: inherit; padding: 0; text-decoration: underline;
}

.container { flex: 1; max-width: 1100px; margin: 0 auto; padding: 32px 24px; width: 100%; }

h1 { margin-top: 0; }
.muted { color: #6b7280; }

.matches { width: 100%; border-collapse: collapse; background: #fff; border-radius: 8px; overflow: hidden; box-shadow: 0 1px 3px rgba(0,0,0,0.06); }
.matches th, .matches td { padding: 12px 14px; text-align: left; border-bottom: 1px solid #eef0f4; vertical-align: top; }
.matches th { background: #f1f3f9; font-size: 0.85rem; text-transform: uppercase; letter-spacing: 0.04em; color: #4a5060; }
.matches tr:last-child td { border-bottom: none; }

.score { display: inline-block; padding: 2px 8px; border-radius: 6px; background: #d4f5d5; color: #146b2c; font-weight: 700; }
.chip { display: inline-block; padding: 2px 8px; margin: 2px 4px 2px 0; border-radius: 999px; background: #e6f0ff; color: #1e40af; font-size: 0.8rem; }
.chip-missing { background: #fff2cc; color: #8a6100; }

.btn { display: inline-block; padding: 6px 12px; border-radius: 6px; background: #1f2330; color: #fff; text-decoration: none; font-size: 0.9rem; }
.btn:hover { background: #363c52; }

.form { background: #fff; padding: 20px; border-radius: 8px; max-width: 420px; box-shadow: 0 1px 3px rgba(0,0,0,0.06); }
.form p { margin: 0 0 12px; }
.form input[type="text"], .form input[type="password"] {
  width: 100%; padding: 8px 10px; border: 1px solid #ccd2dd; border-radius: 6px; font: inherit;
}

.empty { padding: 24px; background: #fff; border-radius: 8px; text-align: center; color: #6b7280; }
.footer { padding: 16px 24px; text-align: center; color: #6b7280; }
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `* { box-sizing: border-box; }` | • "all elements calculate border and padding inside the width". |
| `body { ... }` | • "the page style". |
| `margin: 0;` | • "no default margin". |
| `font-family: system-ui, ...;` | • "system font". |
| `background: #f6f7fb;` | • "background". |
| `color: #1f2330;` | • "text color". |
| `min-height: 100vh;` | • "minimum height: 100% of the viewport". |
| `display: flex; flex-direction: column;` | • "column flex". To keep the footer at the bottom. |
| `.topbar { ... }` | • "the header". |
| `display: flex; justify-content: space-between;` | • "left and right". |
| `.topbar .brand { ... }` | • "the brand link". |
| `.container { flex: 1; ... }` | • "the container fills the remaining space". |
| `.matches { ... }` | • "the table". |
| `border-collapse: collapse;` | • "no gap between cells". |
| `.matches th, .matches td { ... }` | • "the header and body cells". |
| `.matches tr:last-child td { border-bottom: none; }` | • "last row, no bottom line". `:last-child` = "the last child". |
| `.score { ... }` | • "the score". Green. |
| `.chip { ... }` | • "the chip". `border-radius: 999px` = "fully rounded corners". |
| `.chip-missing { background: #fff2cc; color: #8a6100; }` | • "yellow for missing". |
| `.btn { ... }` | • "the button". |
| `.btn:hover { ... }` | • "the button color on hover". `:hover` = "on hover". |
| `.form { ... }` | • "the form". |
| `.form input[type="text"], ...` | • "the text and password inputs". |
| `.empty { ... }` | • "the empty message". |
| `.footer { ... }` | • "the footer". |

---

### 🔹 File 31: `radar/management/commands/seed_skills.py`

```python
"""Seed the Skill table with common freelancing skills."""

from django.core.management.base import BaseCommand

from accounts.models import Skill

SKILLS = [
    ("python", "Python"), ("django", "Django"), ("flask", "Flask"),
    ("fastapi", "FastAPI"), ("javascript", "JavaScript"), ("react", "React"),
    ("vue", "Vue"), ("node", "Node.js"), ("css", "CSS"), ("html", "HTML"),
    ("postgresql", "PostgreSQL"), ("mysql", "MySQL"), ("redis", "Redis"),
    ("celery", "Celery"), ("docker", "Docker"), ("kubernetes", "Kubernetes"),
    ("aws", "AWS"), ("linux", "Linux"), ("rest", "REST"), ("graphql", "GraphQL"),
    ("scraping", "Web Scraping"), ("beautifulsoup", "BeautifulSoup"),
    ("devops", "DevOps"), ("flutter", "Flutter"), ("android", "Android"),
    ("ios", "iOS"),
]


class Command(BaseCommand):
    help = "Seed the Skill table with common freelancing skills."

    def handle(self, *args, **options):
        created = 0
        for slug, name in SKILLS:
            _, was_created = Skill.objects.get_or_create(
                slug=slug, defaults={"name": name}
            )
            if was_created:
                created += 1
        self.stdout.write(
            self.style.SUCCESS(f"Seeded {created} new skills (total: {Skill.objects.count()}).")
        )
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `from django.core.management.base import BaseCommand` | • **"the base class for commands".** Django itself finds files in `commands/*.py`. |
| `from accounts.models import Skill` | • "the `Skill` model". |
| `SKILLS = [...]` | • "the skills list". Each item: `(slug, name)`. |
| `class Command(BaseCommand):` | • **"the command class".** `BaseCommand` = "the base class". |
| `help = "..."` | • "command description". Shown with `python manage.py help seed_skills`. |
| `def handle(self, *args, **options):` | • "the main method". Django calls this when you run `python manage.py seed_skills`. |
| `created = 0` | • "counter". |
| `for slug, name in SKILLS:` | • "loop". |
| `_, was_created = Skill.objects.get_or_create(...)` | • **"`get_or_create`" = "get it if it exists, otherwise create it".** `_` = "I don't need the object". `defaults={"name": name}` = "values". |
| `if was_created: created += 1` | • "if newly created, count it". |
| `self.stdout.write(self.style.SUCCESS(f"..."))` | • **"print in green".** `self.stdout.write` = "print". `self.style.SUCCESS` = "green". `Skill.objects.count()` = "total count". |

---

### 🔹 File 32: `radar/management/commands/seed_sources.py`

```python
"""Seed the Source table with default sources for demo."""

from django.core.management.base import BaseCommand

from radar.models import Source

SOURCES = [
    {
        "name": "Mock Feed",
        "slug": "mock",
        "kind": "mock",
        "base_url": "",
        "schedule_minutes": 5,
    },
    {
        "name": "Remotive",
        "slug": "remotive",
        "kind": "remotive",
        "base_url": "https://remotive.com/api/remote-jobs",
        "schedule_minutes": 60,
    },
    {
        "name": "Jobicy",
        "slug": "jobicy",
        "kind": "jobicy",
        "base_url": "https://jobicy.com/api/v2/remote-jobs?count=20",
        "schedule_minutes": 60,
    },
]


class Command(BaseCommand):
    help = "Seed the Source table with default demo sources."

    def handle(self, *args, **options):
        for spec in SOURCES:
            Source.objects.update_or_create(
                slug=spec["slug"], defaults=spec
            )
        self.stdout.write(
            self.style.SUCCESS(f"Seeded {len(SOURCES)} sources.")
        )
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `from django.core.management.base import BaseCommand` | • "the base class for commands". |
| `from radar.models import Source` | • "the `Source` model". |
| `SOURCES = [...]` | • "the sources list". Each item: a dict with fields. |
| `"name": "Mock Feed", ...` | • "the field values". |
| `"base_url": "https://...", ...` | • "the API URL". |
| `class Command(BaseCommand):` | • "the command class". |
| `def handle(self, *args, **options):` | • "the main method". |
| `for spec in SOURCES:` | • "loop". |
| `Source.objects.update_or_create(slug=spec["slug"], defaults=spec)` | • **"`update_or_create` = 'update if exists, create if not'".**<br> • `slug=spec["slug"]` = "the lookup key".<br> • `defaults=spec` = "the values".<br> • **Why `update_or_create`?** So if it already exists, its values get refreshed.<br> |
| `self.stdout.write(self.style.SUCCESS(f"..."))` | • "print a green message". `len(SOURCES)` = "the count". |

---

## 🚀 Part 4: Run and Test

### Terminal 1 — Setup

```powershell
cd projects/18-freelance-radar
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_skills
python manage.py seed_sources
python manage.py createsuperuser
```

### Terminal 2 — Django

```powershell
python manage.py runserver
```

### Terminal 3 — Worker (⚠️ Windows: `--pool=solo`)

```powershell
celery -A config worker -l info -Q scraping,processing,matching,default --pool=solo
```

### Terminal 4 — Beat (optional)

```powershell
celery -A config beat -l info
```

### Test 1 — Create a test user

1. Go to `http://127.0.0.1:8000/admin/`
2. **Auth → Users → Add user** → `alice` / `test1234`
3. **Accounts → User profiles → Add** → `user=alice`, `min_score=30`, `skills`: use the right arrow to pick: `python`, `django`, `celery`, `redis`, `docker`.

### Test 2 — Trigger a scrape

1. **Radar → Sources** ← tick **Mock Feed** ← Action ← **"Run scrape now"** ← Go
2. Wait 10 seconds.

**Expected in the Worker terminal:**
```
Task radar.tasks.scrape_source[...] succeeded: {'source_id': 1, 'source_slug': 'mock', 'new_posts': 5, 'status': 'ok'}
Task radar.tasks.process_raw_post[...] succeeded: 'Processed post X with N skills'
Task radar.tasks.match_post_for_all_users[...] succeeded: 'Post X matched N new user(s)'
```

### Test 3 — Check results in admin

- **Radar → Raw posts:** 5 posts from `mock`, all `Processed`.
- **Radar → Matches:** ~3-4 matches for `alice`.

### Test 4 — The dashboard

1. Log out (from the Log out button).
2. Log in as `alice` / `test1234`.
3. **Expected:** a table of matches with score, title, source, budget, green/yellow chips, and an **Open ↗** button.

### Test 5 — Dedup

1. Admin ← **Mock Feed** ← **"Run scrape now"** again.
2. **Radar → Raw posts:** still **5** (not 10).

**Expected in the Worker:**
```
new_posts: 0, status: 'ok'
```

### Test 6 — Beat (optional)

Wait 5 minutes. Beat logs:
```
Scheduler: Sending due task scrape-all-sources-every-5-min
```
Worker runs the chord again. Still **5 posts** (dedup).

---

## ✅ Success Checklist

- [ ] `memurai-cli ping` → `PONG`
- [ ] `python manage.py migrate` without errors
- [ ] `seed_skills` → 26 skills
- [ ] `seed_sources` → 3 sources
- [ ] Worker with `--pool=solo` (Windows)
- [ ] Test 2: Mock scrape → 5 `new_posts`, 5 `RawPost`s
- [ ] Test 4: `alice` dashboard → 3-4 matches
- [ ] Test 5: second scrape → `new_posts: 0` (dedup)
- [ ] Test 6: Beat every 5 min (optional)
- [ ] `radar:dlq` in Redis (if any source failed)

---

## ⚠️ Important Notes

### 1. Windows: Worker needs `--pool=solo`

Celery's default worker (`prefork`) does not work on Windows (Windows only has `spawn`, not `fork`). You'll see scrambled output and the worker won't shut down cleanly.

**Fix:** add `--pool=solo` to the worker command. To stop it, use `Ctrl+Break` or `taskkill /F /IM celery.exe`.

### 2. Django 5.0.x + Python 3.14 = admin crash

Python 3.14 changed `super()` behavior, and Django < 5.2.8 breaks with:
```
AttributeError: 'super' object has no attribute 'dicts'
```
**Fix:** upgrade Django to `>=5.2.8`.

### 3. The DB is the source of truth, not Redis

**Lesson learned the hard way:** never gate database writes on a Redis "seen" check. Redis can go out of sync with the DB (DB reset, partial loss, backup restore), and you'll silently lose data forever.

**Right pattern:** always use `get_or_create`. The DB's `unique_together` is the real Idempotency guarantee. Redis is only for observability and optimization.

### 4. Legal note

Many freelance sites **forbid scraping** in their **Terms of Service**. In production:
1. First check for an **official API**.
2. If not, **RSS** or **sitemap**.
3. Always read **robots.txt**.
4. Always respect **rate limit** and send a clear **User-Agent**.

---

## 🧪 Troubleshooting

### Problem 1: Worker doesn't start (Windows)

**Cause:** `prefork` doesn't work on Windows.

**Fix:** `--pool=solo`.

### Problem 2: `AttributeError: 'super' object has no attribute 'dicts'`

**Cause:** Django 5.0.x + Python 3.14.

**Fix:** `pip install -U "Django>=5.2.8,<5.3"`.

### Problem 3: Duplicate posts are being created

**Cause:** The `unique_together` constraint isn't applied in the migration.

**Fix:** `python manage.py makemigrations` and `migrate`.

### Problem 4: Dashboard is empty

**Cause:** The user has no skills, or `min_score` is too high.

**Fix:** In admin, edit the user profile, add skills, lower `min_score`.

### Problem 5: `Processed post X with 0 skills`

**Cause:** The post text has no keywords in `SKILL_KEYWORDS`.

**Fix:** Either expand `SKILL_KEYWORDS` or edit the Mock posts.

### Problem 6: `radar:dlq` is full

**Cause:** Failed tasks.

**Fix:** `memurai-cli` → `LRANGE radar:dlq 0 10`. Check the errors.

---

## 🧠 Summary

### What did this project teach us?

1. **Web scraping with Celery** — separate from request/response.
2. **BaseScraper + Registry** — an extensible pattern for new sources.
3. **`requests.Session`** — a shared connection for multiple requests.
4. **`feedparser`** — RSS/Atom parsing.
5. **Canvas: `chord`** — fan-out + callback.
6. **Dynamic Beat** — automatic scheduling.
7. **Rate Limit with Lua** — atomic token bucket.
8. **Distributed Lock** — `SET NX EX`.
9. **Dedup in Redis** — `SISMEMBER` + `SADD`.
10. **Progress in Redis Hash** — `HSET` + `HINCRBY`.
11. **DLQ with Signals** — `task_failure.connect`.
12. **Real Idempotency** — `unique_together` + `get_or_create`.
13. **`acks_late`** — acknowledge after execution.
14. **Routing** — each task to its own queue.
15. **`select_related` / `prefetch_related`** — query optimization.

---

## ⚠️ Security Note

This project uses **development** defaults. For production:

| Setting | Current (dev) | Production requirement |
|---------|---------------|------------------------|
| `SECRET_KEY` | Default | Random secret in `.env` |
| `DEBUG` | `True` | `False` |
| Redis auth | None | Password + `bind 127.0.0.1` |
| `SCRAPER_USER_AGENT` | Hard-coded | Configurable via env |
| Django version | 5.2.8+ | 5.2.8+ (Python 3.14) |

**Covered in Lessons 28–32 (Deployment).**

---

## ⏭ Next Lesson

**Lesson 19 — Email Campaign Scheduler**

File: `en/19-email-campaign-scheduler/README.md`

**Before the next lesson:** build Project 18 once more from scratch and **type the code yourself** (don't copy). Repetition lodges the material deeply in your mind.
