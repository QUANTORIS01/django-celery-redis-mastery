[🇮🇷 فارسی](/fa/19-email-campaign-scheduler/README.md)

# Lesson 19 — LMS Email Scheduler (Lesson Reminders)

## 🎯 Goal of This Lesson

By the end of this lesson:

- You'll understand **Dynamic Scheduling** and why bulk emails need it.
- You'll learn how to build **role-based custom dashboards** — not Django's default admin.
- You'll learn **every line of every file**, word by word, with the **purpose** of each part.
- You'll learn every Celery and Redis concept **right there** with everyday examples, from scratch.
- You'll learn how to implement **Rate Limit**, **Distributed Lock**, **Chord**, **Dynamic Beat**, and **Live Stats** in a real project.
- You'll learn external packages (`celery`, `redis`, `kombu`) **from scratch**.

---

## 🧠 Part 1: What Is This Project?

### Imagine...

You own an **online learning platform** (like Coursera, Udemy, or a local LMS). **LMS** stands for **Learning Management System**.

**Three roles** exist on this platform:

- **Admin** — sees everything, full access.
- **Teacher** — creates courses, defines lessons, schedules reminders.
- **Student** — enrolls in courses, studies.

### Everyday Story

A teacher creates a course "Python Basics". "Lesson 1: Variables" has a **deadline** — for example, 7 days from now.

The teacher wants to send a **Reminder** to every student:

- **7 days before:** "Enrollment is still open"
- **24 hours before:** "Tomorrow the lesson starts"
- **1 hour before:** "It starts in an hour"

**Without this system:** the teacher has to email each student manually (impossible with 1000 students). Or write a simple script that sends them all at once — the SMTP server blocks it because of **rate limit**.

**With this system:** the teacher schedules a reminder **once** from their **own dashboard**. The system **automatically** sends emails at the right time — respecting **rate limit**, no duplicates, with live stats.

### What's the problem? (And why Celery/Redis)

**1. Dynamic Scheduling:**
Each reminder has its own different `send_at`. Something must constantly check "which reminder is due now?". → **Celery Beat** (automatic scheduler).

**2. Fan-out at high volume:**
Each reminder can have 100 to 10,000 students. It must run in parallel. → **Celery Canvas: Chord** (combination of `group` + `callback`).

**3. Rate Limit:**
SMTP providers (email service providers) have limits. E.g., SendGrid: 100 emails/second. Gmail: 500 emails/day. We must respect them, or we get banned. → **Redis Token Bucket with Lua** (token bucket — a rate-limiting algorithm).

**4. Idempotency (no duplicate sends):**
If the task retries, or Beat runs again, an email must **never** go twice. → **`unique_together`** + **`get_or_create`** (unique constraint in DB).

**5. Lock (distributed):**
If two Beats both see "this reminder is due", both try to dispatch. Only one should win. → **Redis SET NX EX** (atomic Redis command).

**6. Chord callback:**
When all emails are done, we must mark the reminder as "finished". → **Celery Chord** (group + callback).

**7. DLQ (Dead-Letter Queue):**
Reminders that permanently fail must be separated for manual review. → **Celery Signals**.

**8. Live stats:**
The teacher wants to see "20 emails sent, 2 failed" **live** during execution. → **Redis Hash** (a dictionary in Redis).

### Job-Market Use

Any platform that sends **bulk scheduled emails** uses this exact pattern:

- **LMS platforms** — deadline reminders, course notifications
- **Event platforms** — pre-event reminders, post-event surveys
- **SaaS products** — onboarding emails, renewal warnings
- **E-commerce** — abandoned cart, back-in-stock alerts
- **Content platforms** — weekly newsletters

**All share one pattern:** "scheduled batch → fan-out to recipients → rate limit → live stats".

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

### 4. Windows: Celery Worker with `--pool=solo`

⚠️ On Windows, Celery's default worker (`prefork`) doesn't work (Windows only has `spawn`, not `fork`). You must use `--pool=solo`.

---

## 📦 Required Packages (and Their Purpose)

| Package | Purpose |
|---------|---------|
| `Django>=5.2.8,<5.3` | Web framework. Ready-made tools for models, views, templates, admin. |
| `celery==5.4.0` | **Task queue** library. Sends work to the background. |
| `redis>=6.1.0` | **Redis client** for Python. The interface Python uses to talk to Redis. |
| `packaging==24.2` | A small library Celery needs for **version comparison**. |

---

## 📁 Project Structure (and Purpose of Each File)

### Overall structure

```
19-lms-email-scheduler/
├── requirements.txt
├── manage.py
├── config/
│   ├── __init__.py
│   ├── celery.py
│   ├── settings.py
│   └── urls.py
├── accounts/
│   ├── models.py
│   ├── decorators.py
│   ├── admin.py
│   └── migrations/
└── lms/
    ├── models.py
    ├── admin.py
    ├── tasks.py
    ├── signals.py
    ├── apps.py
    ├── forms.py
    ├── views.py
    ├── urls.py
    ├── services/
    │   ├── redis_client.py
    │   ├── rate_limit.py
    │   ├── lock.py
    │   └── stats.py
    ├── management/commands/
    │   └── seed_data.py
    ├── templates/lms/
    │   ├── base.html
    │   ├── student_dashboard.html
    │   ├── teacher_dashboard.html
    │   ├── reminder_form.html
    │   └── course_list.html
    ├── templates/registration/
    │   └── login.html
    └── static/lms/css/lms.css
```

### 🎯 Purpose of each file

| File / Folder | Purpose |
|---------------|---------|
| **`config/`** | Project settings. Where Django and Celery read from. |
| `config/__init__.py` | Ensures **Celery loads the moment Django starts**. |
| `config/celery.py` | **Celery's brain**. Settings, Redis connection, task autodiscovery. |
| `config/settings.py` | Full project settings: queues, routing, Beat, Rate Limit, Email. |
| `config/urls.py` | **Main URL map**. |
| **`accounts/`** | **Auth and role** app (Authentication & Role). |
| `accounts/models.py` | `UserProfile` — each user has a **role** (admin/teacher/student). |
| `accounts/decorators.py` | `@role_required` — **access control** based on role. |
| `accounts/admin.py` | Register `UserProfile` in admin panel (debug only). |
| **`lms/`** | **Main domain** app: courses, lessons, enrollments, reminders, emails. |
| `lms/models.py` | Five domain models: `Course`, `Lesson`, `Enrollment`, `EmailReminder`, `SentEmail`. |
| `lms/admin.py` | Admin panel + **"Dispatch reminder now"** action (manual trigger). |
| `lms/tasks.py` | **Project heart**: four main Celery tasks. |
| `lms/signals.py` | Connect to `task_failure` signal → DLQ. |
| `lms/apps.py` | `ready()` → import signals so they connect. |
| `lms/forms.py` | `ReminderForm` — reminder scheduling form in teacher dashboard. |
| `lms/views.py` | **Role-based dashboards** (role student/teacher). |
| `lms/urls.py` | URLs of `lms` app with `lms` namespace. |
| **`lms/services/`** | **Redis services**. Pure Redis logic, separated from tasks. |
| `lms/services/redis_client.py` | **Shared Redis client**. All services use this. |
| `lms/services/rate_limit.py` | **Token Bucket with Lua** — limit email send rate. |
| `lms/services/lock.py` | **Distributed Lock** — prevent double-dispatch. |
| `lms/services/stats.py` | **Redis Hash** — live counters (sent/failed/total). |
| **`lms/management/commands/`** | **Management commands**. |
| `seed_data.py` | **Demo data**: 3 users, 1 course, 1 lesson, 1 reminder. |
| **`lms/templates/`** | **HTML templates** (inside the app itself). |
| `base.html` | Base template (header + nav + footer). |
| `student_dashboard.html` | Student dashboard. |
| `teacher_dashboard.html` | Teacher dashboard. |
| `reminder_form.html` | Schedule form + reminder table + live stats. |
| `course_list.html` | Course list + Enroll button. |
| `registration/login.html` | Django login form. |
| **`lms/static/`** | **Raw CSS**. |

---

## 🛠️ Part 3: Building the Project, Step by Step

### Step 1: Folder and venv

```powershell
cd projects
mkdir 19-lms-email-scheduler
cd 19-lms-email-scheduler
python -m venv .venv
.venv\Scripts\Activate.ps1
```

| Command | Explanation |
|---------|-------------|
| `cd projects` | "go inside `projects`". `cd` = Change Directory = "change folder". |
| `mkdir 19-lms-email-scheduler` | "create a new folder". `mkdir` = Make Directory = "make folder". `lms` = Learning Management System. |
| `cd 19-lms-email-scheduler` | "go inside the new folder". |
| `python -m venv .venv` | "create a virtual environment". `python` = Python. `-m` = module. `venv` = virtual environment. `.venv` = folder name. A virtual environment = "a separate box where packages install, without mixing with the system". |
| `.venv\Scripts\Activate.ps1` | "activate it". From now on, every `pip install` goes into `.venv`. |

### Step 2: Create the project and apps

```powershell
django-admin startproject config .
python manage.py startapp accounts
python manage.py startapp lms
```

| Command | Explanation |
|---------|-------------|
| `django-admin startproject config .` | "create a Django project named `config` in this folder". The dot (`.`) = "right here". |
| `python manage.py startapp accounts` | "create a new app named `accounts`". `accounts` = "the accounts" = app for roles and access. |
| `python manage.py startapp lms` | "create a new app named `lms`". |

### Step 3: Extra folders

```powershell
mkdir lms\services
mkdir lms\management
mkdir lms\management\commands
mkdir lms\templates\lms
mkdir lms\templates\registration
mkdir lms\static\lms\css
type nul > lms\services\__init__.py
type nul > lms\management\__init__.py
type nul > lms\management\commands\__init__.py
type nul > lms\urls.py
type nul > lms\views.py
type nul > lms\tasks.py
type nul > lms\signals.py
type nul > lms\forms.py
type nul > accounts\decorators.py
```

| Command | Explanation |
|---------|-------------|
| `mkdir lms\services` | "services folder". Pure Redis logic. |
| `mkdir lms\management` | "management folder". For management commands. |
| `mkdir lms\management\commands` | "commands subfolder". Each file inside is a management command. |
| `mkdir lms\templates\lms` | "templates folder". Inside the app. |
| `mkdir lms\templates\registration` | "registration folder". Django itself looks here for the default login form. |
| `mkdir lms\static\lms\css` | "CSS folder". |
| `type nul > ...\__init__.py` | "create an empty file". `type nul` = "empty content", `>` = "write to file". Python needs every folder to have an `__init__.py` to recognize it as a "package". |
| `type nul > lms\urls.py` | "create an empty `urls.py`". |

---

## 💻 Part 4: Code, Line by Line

### 🔹 File 1: `requirements.txt`

**🎯 File purpose:** List of packages the project needs. `pip install -r requirements.txt` installs them all.

**🎯 Purpose of each package:**
- `Django` — web framework (building site tools).
- `celery` — task queue library (background work).
- `redis` — Redis client (Python interface to Redis).
- `packaging` — version comparison library (Celery needs it).

```text
Django>=5.2.8,<5.3
celery==5.4.0
redis>=6.1.0
packaging==24.2
```

| Line | Explanation |
|------|-------------|
| `Django>=5.2.8,<5.3` | • `Django` = framework name.<br> • `>=` = "greater than or equal".<br> • `5.2.8` = minimum version.<br> • `,` = "and".<br> • `<5.3` = "less than 5.3".<br> • **Why a range?** Because 5.2.8 works with Python 3.14, but 5.3 might change behavior.<br> |
| `celery==5.4.0` | • `celery` = task queue library.<br> • `==` = "exactly equal".<br> • `5.4.0` = version number.<br> |
| `redis>=6.1.0` | • `redis` = Redis client.<br> • `>=` = "this or higher".<br> • **Why?** Celery (via `kombu`) requires Redis ≥ 6.1.0.<br> |
| `packaging==24.2` | • `packaging` = small library Celery uses for version comparison. |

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
"""Celery app for the LMS Email Scheduler."""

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
| `"""Celery app for..."""` | • Docstring. An explanatory text Python ignores but useful for documentation. |
| `import os` | • `import` = "import".<br> • `os` = Operating System.<br> • **Purpose:** access to **environment variables**. An environment variable = "a note all programs can read".<br> |
| `from celery import Celery` | • `from` = "from". `celery` = package name.<br> • `import` = "import". `Celery` = a **class**. A class = "a template or map we build instances from".<br> • **Purpose:** imports only the `Celery` class (not everything).<br> |
| `os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")` | • `os.environ` = "the OS environment variables". A dictionary (box) that keeps key-value pairs.<br> • `.setdefault(...)` = "set it, but don't touch it if already set". `set` = "set", `default` = "default".<br> • `"DJANGO_SETTINGS_MODULE"` = key name. Means "Django settings module".<br> • `"config.settings"` = value. Means "the file `config/settings.py`".<br> • **Why critical?** Celery starts **before** Django. Django isn't there yet to tell it where settings are.<br> |
| `app = Celery("config")` | • `app` = variable name we create.<br> • `Celery("config")` = "build a `Celery` instance, name it `"config"`".<br> |
| `app.config_from_object("django.conf:settings", namespace="CELERY")` | • `app.config_from_object(...)` = "read your settings from this source".<br> • `"django.conf:settings"` = "from Django's `settings.py`".<br> • `namespace="CELERY"` = "only keys starting with `CELERY_`".<br> • **Why only `CELERY_`?** Because `settings.py` has many other settings (`SECRET_KEY`, `DEBUG`). We don't want Celery reading all of them.<br> |
| `app.autodiscover_tasks()` | • "go find the tasks yourself". Celery looks in every installed app for `tasks.py`.<br> • **Without this line:** Celery doesn't recognize tasks. Worker can't run them.<br> |
| `app.conf.broker_connection_retry_on_startup = True` | • `app.conf` = "Celery settings".<br> • `broker_connection_retry_on_startup` = "retry connecting to the broker on startup".<br> • `= True` = "enable".<br> • **What it does:** if the Worker can't connect to Redis at startup, instead of crashing, it retries.<br> |

> 🔍 **Concept: Broker**
>
> **Broker** = "the queue". Where tasks **wait to be executed**. <br>
> **Everyday example:** a mailbox. Letters sit inside until the postman comes. <br>
> **In this project:** Redis database 0 = Broker.

---

### 🔹 File 4: `config/settings.py`

**🎯 File purpose:** Full project settings. Django and Celery read from here. Main sections: basic Django settings, apps, database, Email, Celery, queues, Routing, Beat, Rate Limit.

```python
"""Django settings for LMS Email Scheduler."""

from pathlib import Path

from kombu import Queue

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = "django-insecure-lms-email-scheduler-dev-key"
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
    "lms",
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

EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
DEFAULT_FROM_EMAIL = "noreply@lms.local"

CELERY_BROKER_URL = "redis://localhost:6379/0"
CELERY_RESULT_BACKEND = "redis://localhost:6379/1"
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = TIME_ZONE
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True

CELERY_TASK_QUEUES = (
    Queue("scheduling"),
    Queue("emailing"),
    Queue("default"),
)
CELERY_TASK_DEFAULT_QUEUE = "default"

CELERY_TASK_ROUTES = {
    "lms.tasks.dispatch_due_reminders": {"queue": "scheduling"},
    "lms.tasks.dispatch_reminder": {"queue": "scheduling"},
    "lms.tasks.send_email_to_student": {"queue": "emailing"},
    "lms.tasks.finalize_reminder": {"queue": "emailing"},
}

CELERY_WORKER_PREFETCH_MULTIPLIER = 1
CELERY_TASK_TRACK_STARTED = True
CELERY_TASK_ACKS_LATE = True
CELERY_RESULT_EXPIRES = 3600

CELERY_BEAT_SCHEDULE = {
    "dispatch-due-reminders-every-minute": {
        "task": "lms.tasks.dispatch_due_reminders",
        "schedule": 60.0,
    },
}

LMS_EMAIL_RATE_LIMIT_PER_SEC = 5
LMS_EMAIL_RATE_BUCKET_SIZE = 5
LMS_LOCK_TTL = 60
```

| Line | Explanation |
|------|-------------|
| `from pathlib import Path` | • `pathlib` = path-handling library. `Path` = Python's modern path replacement. |
| `from kombu import Queue` | • `kombu` = Celery's sub-library managing queues. `Queue` = the Queue class. |
| `BASE_DIR = Path(__file__).resolve().parent.parent` | • **"project root folder"**. `__file__` = "this settings file". `.resolve()` = "full path". `.parent.parent` = "go up two levels" (from `config/settings.py` → `config/` → root). |
| `SECRET_KEY = "..."` | • "security key". For signing session and CSRF. In production must be secret. |
| `DEBUG = True` | • "development mode". If True, errors show details. In production must be False. |
| `ALLOWED_HOSTS = ["127.0.0.1", "localhost"]` | • "allowed hosts". Can only connect to site from these addresses. |
| `INSTALLED_APPS = [...]` | • "installed apps". List of all apps Django must recognize. <br>• `django.contrib.admin` = "admin panel". <br>• `django.contrib.auth` = "auth" (users, login, passwords). <br>• `django.contrib.contenttypes` = "content type" (base of models). <br>• `django.contrib.sessions` = "sessions". <br>• `django.contrib.messages` = "messages" (flash messages). <br>• `django.contrib.staticfiles` = "static files" (CSS, JS, images). <br>• `accounts` = "our app" (roles). <br>• `lms` = "our app" (courses, lessons, reminders). <br>• **Without `accounts` and `lms`:** Django doesn't know our apps, models won't be built. |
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
| `EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"` | • "print emails to the Worker terminal instead of actually sending". For dev. Production → SMTP. |
| `DEFAULT_FROM_EMAIL = "noreply@lms.local"` | • "default sender address". When `from_email=None`, uses this. |
| `CELERY_BROKER_URL = "redis://localhost:6379/0"` | • "Broker address". `redis://` = protocol, `localhost` = this machine, `6379` = port, `/0` = database 0. |
| `CELERY_RESULT_BACKEND = "redis://localhost:6379/1"` | • "Result Backend address". `/1` = database 1 (separate from queue). |
| `CELERY_ACCEPT_CONTENT = ["json"]` | • "only accept JSON". JSON is a safe text format. |
| `CELERY_TASK_SERIALIZER = "json"` | • "tasks are wrapped in JSON". |
| `CELERY_RESULT_SERIALIZER = "json"` | • "results are stored in JSON". |
| `CELERY_TIMEZONE = TIME_ZONE` | • "same timezone as Django" = `"Asia/Tehran"`. |
| `CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True` | • "if broker unreachable at startup, retry". |
| `CELERY_TASK_QUEUES = (...)` | • "list of queues". Parentheses + commas = "a tuple". |
| `Queue("scheduling"),` | • "scheduling queue". For light tasks (only DB check). |
| `Queue("emailing"),` | • "emailing queue". For I/O-bound tasks (waiting on SMTP). |
| `Queue("default"),` | • "default queue". |
| `CELERY_TASK_DEFAULT_QUEUE = "default"` | • "if a task doesn't specify a queue, send to `default`". |
| `CELERY_TASK_ROUTES = {...}` | • **"routing"**. A dict: key = task name, value = `{"queue": "..."}`. |
| `"lms.tasks.dispatch_due_reminders": {"queue": "scheduling"}` | • "task `dispatch_due_reminders` → queue `scheduling`". |
| `"lms.tasks.dispatch_reminder": {"queue": "scheduling"}` | • "task `dispatch_reminder` → queue `scheduling`". |
| `"lms.tasks.send_email_to_student": {"queue": "emailing"}` | • "task `send_email_to_student` → queue `emailing`". |
| `"lms.tasks.finalize_reminder": {"queue": "emailing"}` | • "task `finalize_reminder` → queue `emailing`". |
| `CELERY_WORKER_PREFETCH_MULTIPLIER = 1` | • "each Worker prefetches only one task at a time". Prevents losing tasks on crash. |
| `CELERY_TASK_TRACK_STARTED = True` | • "also track the `STARTED` state". |
| `CELERY_TASK_ACKS_LATE = True` | • **"acknowledge tasks after execution"**. If the Worker crashes, the task returns to the queue and runs again. |
| `CELERY_RESULT_EXPIRES = 3600` | • "results expire after 1 hour (3600 seconds)". |
| `CELERY_BEAT_SCHEDULE = {...}` | • "Beat schedule". A dict: key = name, value = settings. |
| `"dispatch-due-reminders-every-minute": {...}` | • "the name of this scheduled task". |
| `"task": "lms.tasks.dispatch_due_reminders"` | • "the task that runs each time". |
| `"schedule": 60.0` | • "every 60 seconds = 1 minute". |
| `LMS_EMAIL_RATE_LIMIT_PER_SEC = 5` | • "5 emails per second". |
| `LMS_EMAIL_RATE_BUCKET_SIZE = 5` | • "bucket capacity: 5 tokens" (can send 5 emails back-to-back, then wait). |
| `LMS_LOCK_TTL = 60` | • "each reminder's lock is 60 seconds". |

> 🔍 **Concept: Task Routing**
>
> **Routing** = "which queue each task goes to". <br>
> **Everyday example:** in a restaurant, "pizza" orders go to the pizza kitchen, "drinks" to the bar, "desserts" to the dessert station. **Every order type has its own queue.** <br>
> **In this project:** `scheduling` (light) and `emailing` (heavy) are separate. **Why?** Because light tasks should never get stuck behind heavy tasks.

> 🔍 **Concept: `acks_late`**
>
> **`acks_late=True`** = "acknowledge the task after execution, not before". <br>
> **Everyday example:** the postman marks "delivered" **after** delivery, not before. If the letter is lost on the way, it's sent again. <br>
> **Why it matters:** if the Worker crashes mid-execution, the task returns to the queue and runs again.

> 🔍 **Concept: Beat (scheduler)**
>
> **Beat** = "scheduler". Like an alarm clock that fires a task every 60 seconds. <br>
> **Everyday example:** "wake me every morning at 7".

---

### 🔹 File 5: `config/urls.py`

**🎯 File purpose:** Main URL map. Tells which URL goes to which view.

```python
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("django.contrib.auth.urls")),
    path("", include("lms.urls")),
]
```

| Line | Explanation |
|------|-------------|
| `from django.contrib import admin` | • `admin` = "Django admin panel". |
| `from django.urls import include, path` | • `path` = "define a route". A function connecting a URL to a view. <br>• `include` = "include another app's URLs". |
| `urlpatterns = [` | • "list of URL patterns". |
| `path("admin/", admin.site.urls),` | • "`/admin/` → the admin panel". |
| `path("accounts/", include("django.contrib.auth.urls")),` | • **"ready-made auth URLs"**. Django **itself** builds these: `/accounts/login/`, `/accounts/logout/`, `/accounts/password_change/`, etc. **Without writing a single view!** |
| `path("", include("lms.urls")),` | • "rest of URLs → from `lms/urls.py`". `""` = "from root". |
| `]` | • "close the list". |

---

### 🔹 File 6: `accounts/models.py`

**🎯 File purpose:** Add a **role** to Django's user. Django's built-in user has no role. With `UserProfile` we give it a role. **This file is the backbone of the role-based system.**

**🎯 Purpose of `UserProfile` class:** Each Django user has a **profile** that stores its **role**. We use the role for access control.

**🎯 Purpose of `Role(TextChoices)`:** An **enum** (enumeration) of roles. Three roles: `admin`, `teacher`, `student`. An enum = "a closed list of fixed values" (like a traffic light with only three states).

```python
"""Role-based user profile."""

from django.contrib.auth.models import User
from django.db import models


class UserProfile(models.Model):
    """Attach a role to every Django user."""

    class Role(models.TextChoices):
        ADMIN = "admin", "Admin"
        TEACHER = "teacher", "Teacher"
        STUDENT = "student", "Student"

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(
        max_length=16, choices=Role.choices, default=Role.STUDENT
    )

    def __str__(self):
        return f"{self.user.username} ({self.role})"
```

| Line | Explanation |
|------|-------------|
| `from django.contrib.auth.models import User` | • "Django's ready-made `User` model". Django has its own user table with username, password, email, first_name, last_name. |
| `from django.db import models` | • "table-building tool". `models` = "models" (table tools). |
| `class UserProfile(models.Model):` | • "build a table named `UserProfile`". `models.Model` = "this class is a database table". |
| `class Role(models.TextChoices):` | • **"role enum"**. `TextChoices` = "text enum". A nested class (inside `UserProfile`). |
| `ADMIN = "admin", "Admin"` | • "DB value `"admin"`, display label `"Admin"`". <br>• **Why two values?** `"admin"` (lowercase) is stored in the DB, `"Admin"` (capitalized) shows in the UI. |
| `TEACHER = "teacher", "Teacher"` | • "same pattern". |
| `STUDENT = "student", "Student"` | • "same pattern". |
| `user = models.OneToOneField(User, ...)` | • **"each profile belongs to exactly one user"**. <br>• `OneToOneField` = "one-to-one foreign key". A link to another table but each row only links once. <br>• `on_delete=models.CASCADE` = "if the user is deleted, delete the profile too". `CASCADE` = "waterfall". <br>• `related_name="profile"` = "from the user side, access via `profile`". i.e. `user.profile`. |
| `role = models.CharField(max_length=16, choices=Role.choices, default=Role.STUDENT)` | • "role". <br>• `CharField` = "text column". <br>• `max_length=16` = "at most 16 characters". <br>• `choices=Role.choices` = "only enum values allowed". <br>• `default=Role.STUDENT` = "default: student". |
| `def __str__(self):` | • "display function". `__str__` = a special name (two underscores before and after). Django uses it to show this row. |
| `return f"{self.user.username} ({self.role})"` | • "f-string". Result: e.g. `"student1 (student)"`. |

> 🔍 **Concept: `OneToOneField`**
>
> **OneToOneField** = "one-to-one link between two tables". <br>
> **Everyday example:** each **passport** (passport table) belongs to one **person** (person table). Each person has one passport, each passport has one owner. <br>
> **Why `OneToOne` and not `ForeignKey`?** Because `ForeignKey` allows multiple profiles per user. `OneToOne` prevents that.

> 🔍 **Concept: `TextChoices` (text enum)**
>
> **enum** = "a closed list of fixed values". <br>
> **Everyday example:** a traffic light. Only three states: red, yellow, green. No fourth state allowed. <br>
> **Why it's good:** prevents typos. With only `CharField`, a user might type `"students"` (with s) or `"Teacher"` (capital T). With enum, only allowed values are accepted.

---

### 🔹 File 7: `accounts/decorators.py`

**🎯 File purpose:** **`@role_required` decorator** — access control by role. **This file is responsible for "who can access which view".**

**🎯 Purpose of `role_required(*roles)` function:** A "decorator factory". When `@role_required("teacher")` is called, it returns a decorator that only allows teachers.

```python
"""Role-based access decorators for custom dashboards."""

from functools import wraps

from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect


def role_required(*roles):
    """Allow access only to users with one of the given roles (superuser bypasses)."""

    def decorator(view_func):
        @wraps(view_func)
        def _wrapped(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect("login")

            if request.user.is_superuser:
                return view_func(request, *args, **kwargs)

            profile = getattr(request.user, "profile", None)
            role = profile.role if profile else None

            if role not in roles:
                raise PermissionDenied

            return view_func(request, *args, **kwargs)

        return _wrapped

    return decorator
```

| Line | Explanation |
|------|-------------|
| `from functools import wraps` | • `functools` = function-tool library. `wraps` = a decorator that **preserves the original function's info** (`__name__`, `__doc__`). Required for decorators. |
| `from django.core.exceptions import PermissionDenied` | • `PermissionDenied` = an exception Django turns into **403**. |
| `from django.shortcuts import redirect` | • `redirect` = a function that sends the user to another URL. |
| `def role_required(*roles):` | • "decorator factory". `*roles` = "any number of roles". E.g. `role_required("teacher")` or `role_required("teacher", "admin")`. |
| `def decorator(view_func):` | • "the actual decorator". `view_func` = "the view we want to restrict". |
| `@wraps(view_func)` | • "preserve the original function's info". Without this, the view's `__name__` changes. |
| `def _wrapped(request, *args, **kwargs):` | • "the replacement function". `_` = "internal". `request` = "the HTTP request". `*args` = "extra arguments". `**kwargs` = "keyword arguments". |
| `if not request.user.is_authenticated:` | • "if the user is not logged in...". `is_authenticated` = "is logged in?". |
| `return redirect("login")` | • "...go to the login page". `"login"` = name of Django's ready-made URL. |
| `if request.user.is_superuser:` | • "if the user is superuser...". `is_superuser` = "is a super admin?". |
| `return view_func(request, *args, **kwargs)` | • "...call the view". Superuser is always allowed. |
| `profile = getattr(request.user, "profile", None)` | • "the user's profile". `getattr` = "get an attribute safely" (if absent, return None, no error). |
| `role = profile.role if profile else None` | • "the role". If no profile, None. |
| `if role not in roles:` | • "if the role is not in the list...". `in` = "member". |
| `raise PermissionDenied` | • "...raise 403". |
| `return view_func(request, *args, **kwargs)` | • "if you have permission, call the view". |
| `return _wrapped` | • "return the decorator". |
| `return decorator` | • "return the factory function". |

> 🔍 **Concept: Decorator**
>
> **Decorator** = "a function that takes another function and returns a new function". <br>
> **Everyday example:** "gift wrap". You take an object, wrap it, and give it back. The shape changes but the content is the same. <br>
> **In this project:** `@role_required("teacher")` = "wrap the view with a role check". <br>
> **Equivalent without decorator:** <br>
> ```python
> def teacher_dashboard(request):
>     if not user_is_teacher(request.user):
>         raise PermissionDenied
>     ...
> ```
> Decorators are cleaner and remove **code duplication**.

---

### 🔹 File 8: `accounts/admin.py`

**🎯 File purpose:** Register `UserProfile` in **Django's admin panel** (for debugging). The end-user doesn't use this panel — they use the custom dashboards.

```python
from django.contrib import admin

from .models import UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "role")
    list_filter = ("role",)
    search_fields = ("user__username",)
```

| Line | Explanation |
|------|-------------|
| `from django.contrib import admin` | • "the admin tool". |
| `from .models import UserProfile` | • "the `UserProfile` model from `models.py` in this folder". The dot (`.`) = "this folder". |
| `@admin.register(UserProfile)` | • **"register this class in the admin panel"**. Modern replacement for `admin.site.register(UserProfile, UserProfileAdmin)`. |
| `class UserProfileAdmin(admin.ModelAdmin):` | • "admin settings class for `UserProfile`". |
| `list_display = ("user", "role")` | • "table columns in the admin panel". |
| `list_filter = ("role",)` | • "filters beside the table". |
| `search_fields = ("user__username",)` | • "search fields". `user__username` = "from FK `user`, the `username` field". |

---

### 🔹 File 9: `lms/models.py`

**🎯 File purpose:** **The heart of data**. Five models for the LMS domain.

**🎯 Purpose of each model:**
- **`Course`** — course. Each course has an instructor.
- **`Enrollment`** — student enrollment in a course. `unique_together` prevents duplicate enrollment.
- **`Lesson`** — a lesson inside a course, with `deadline_at` (which reminders depend on).
- **`EmailReminder`** — a scheduled reminder for a lesson. **Main pipeline input.**
- **`SentEmail`** — delivery record per student. `unique_together(reminder, student)` = **Idempotency at DB level**.

```python
"""LMS domain models: courses, enrollments, lessons, reminders."""

from django.contrib.auth.models import User
from django.db import models


class Course(models.Model):
    """A course taught by a teacher."""

    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    description = models.TextField(blank=True)
    instructor = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="courses"
    )
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class Enrollment(models.Model):
    """A student enrolled in a course."""

    student = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="enrollments"
    )
    course = models.ForeignKey(
        Course, on_delete=models.CASCADE, related_name="enrollments"
    )
    enrolled_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("student", "course")

    def __str__(self):
        return f"{self.student.username} → {self.course.title}"


class Lesson(models.Model):
    """A lesson inside a course, with a deadline (used for reminders)."""

    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="lessons")
    title = models.CharField(max_length=200)
    deadline_at = models.DateTimeField()
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ["deadline_at"]

    def __str__(self):
        return f"{self.course.title} — {self.title}"


class EmailReminder(models.Model):
    """A scheduled reminder email for a lesson (one per timing)."""

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        DISPATCHED = "dispatched", "Dispatched"
        FINISHED = "finished", "Finished"
        FAILED = "failed", "Failed"

    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="reminders")
    name = models.CharField(max_length=128)
    send_at = models.DateTimeField()
    subject = models.CharField(max_length=200)
    body_template = models.TextField(
        help_text="Supports: {{student_name}}, {{lesson_title}}, "
                  "{{course_title}}, {{deadline}}"
    )
    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.PENDING
    )
    dispatched_at = models.DateTimeField(null=True, blank=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["send_at"]

    def __str__(self):
        return f"{self.name} ({self.lesson.title})"


class SentEmail(models.Model):
    """Per-student delivery record (idempotent via unique_together)."""

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        SENT = "sent", "Sent"
        FAILED = "failed", "Failed"

    reminder = models.ForeignKey(
        EmailReminder, on_delete=models.CASCADE, related_name="sent_emails"
    )
    student = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="received_emails"
    )
    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.PENDING
    )
    sent_at = models.DateTimeField(null=True, blank=True)
    error = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("reminder", "student")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.reminder_id} → {self.student.username} [{self.status}]"
```

| Line / Model | Explanation |
|--------------|-------------|
| `from django.contrib.auth.models import User` | • "the `User` model". |
| `from django.db import models` | • "table tool". |
| **`class Course(models.Model):`** | **"courses table"**. |
| `title = models.CharField(max_length=200)` | • "course title". `CharField` = "text column". `max_length=200` = "at most 200 characters". |
| `slug = models.SlugField(max_length=200, unique=True)` | • "URL-friendly ID". `SlugField` = "only lowercase letters, numbers, hyphens". `unique=True` = "unique" = "no two courses with the same slug". |
| `description = models.TextField(blank=True)` | • "description". `TextField` = "long multi-line text". `blank=True` = "can be empty". |
| `instructor = models.ForeignKey(User, on_delete=models.CASCADE, related_name="courses")` | • **"instructor"**. `ForeignKey` = "foreign key" (link to another table). `on_delete=CASCADE` = "if the instructor is deleted, delete their courses". `related_name="courses"` = "from the instructor side, `user.courses`". |
| `is_published = models.BooleanField(default=False)` | • "published?". `BooleanField` = "true/false". `default=False` = "default: draft". The teacher creates a draft first, then publishes. |
| `created_at = models.DateTimeField(auto_now_add=True)` | • "creation time". `auto_now_add=True` = "set current time when row is created". |
| `class Meta: ordering = ["-created_at"]` | • "newest first". `-` = "descending". |
| `def __str__(self): return self.title` | • "display: title". |
| **`class Enrollment(models.Model):`** | **"enrollments table"**. |
| `student = models.ForeignKey(User, ...)` | • "student". `related_name="enrollments"` = "from the student side, `user.enrollments`". |
| `course = models.ForeignKey(Course, ...)` | • "course". `related_name="enrollments"` = "from the course side, `course.enrollments`". |
| `enrolled_at = models.DateTimeField(auto_now_add=True)` | • "enrollment time". |
| `class Meta: unique_together = ("student", "course")` | • **"composite unique constraint"**. "A student cannot enroll in the same course twice". |
| `def __str__(self): return f"{self.student.username} → {self.course.title}"` | • "display: e.g. `"student1 → Python Basics"`". `→` = Unicode arrow. |
| **`class Lesson(models.Model):`** | **"lessons table"**. |
| `course = models.ForeignKey(Course, ...)` | • "the course this lesson belongs to". `related_name="lessons"` = "from the course side, `course.lessons`". |
| `title = models.CharField(max_length=200)` | • "lesson title". |
| `deadline_at = models.DateTimeField()` | • **"deadline time"**. `null=False` implicit → must have a value. |
| `is_published = models.BooleanField(default=True)` | • "published?". `default=True` = "default: published". |
| `class Meta: ordering = ["deadline_at"]` | • "ordered by deadline". |
| `def __str__(self): return f"{self.course.title} — {self.title}"` | • "display". |
| **`class EmailReminder(models.Model):`** | **"reminders table"** — main pipeline input. |
| `class Status(models.TextChoices):` | • "status enum". Four states: `pending`, `dispatched`, `finished`, `failed`. |
| `PENDING = "pending", "Pending"` | • "waiting". |
| `DISPATCHED = "dispatched", "Dispatched"` | • "dispatched" (sent to queue). |
| `FINISHED = "finished", "Finished"` | • "finished". |
| `FAILED = "failed", "Failed"` | • "failed". |
| `lesson = models.ForeignKey(Lesson, ...)` | • "the lesson this reminder is for". `related_name="reminders"` = "from the lesson side, `lesson.reminders`". |
| `name = models.CharField(max_length=128)` | • "reminder name" (e.g. "7 days before"). |
| `send_at = models.DateTimeField()` | • **"send time"**. Beat compares this with `now`. |
| `subject = models.CharField(max_length=200)` | • "email subject". |
| `body_template = models.TextField(...)` | • "email body template". With `{{...}}` placeholders. `help_text` = help text in the form. |
| `status = models.CharField(..., default=Status.PENDING)` | • "status". `default=Status.PENDING` = "default: waiting". |
| `dispatched_at = models.DateTimeField(null=True, blank=True)` | • "dispatch time". `null=True` = "NULL allowed in DB". `blank=True` = "empty allowed in form". Initially empty. |
| `finished_at = models.DateTimeField(null=True, blank=True)` | • "finish time". |
| `created_at = models.DateTimeField(auto_now_add=True)` | • "creation time". |
| `class Meta: ordering = ["send_at"]` | • "ordered by `send_at`". |
| `def __str__(self): return f"{self.name} ({self.lesson.title})"` | • "display: e.g. `"7 days before (Lesson 1: Variables)"`". |
| **`class SentEmail(models.Model):`** | **"sent emails table"**. |
| `class Status(models.TextChoices):` | • "status enum". `pending`, `sent`, `failed`. |
| `PENDING = "pending", "Pending"` | • "waiting". |
| `SENT = "sent", "Sent"` | • "sent". |
| `FAILED = "failed", "Failed"` | • "failed". |
| `reminder = models.ForeignKey(EmailReminder, ...)` | • "the related reminder". `related_name="sent_emails"` = "from the reminder side, `reminder.sent_emails`". |
| `student = models.ForeignKey(User, ...)` | • "the student". `related_name="received_emails"` = "from the student side, `user.received_emails`". |
| `status = models.CharField(..., default=Status.PENDING)` | • "status". |
| `sent_at = models.DateTimeField(null=True, blank=True)` | • "successful send time". |
| `error = models.TextField(blank=True)` | • "error text if failed". `blank=True` = "can be empty". |
| `created_at = models.DateTimeField(auto_now_add=True)` | • "creation time". |
| `class Meta: unique_together = ("reminder", "student")` | • **"Idempotency at DB level"**. "Each reminder, per student, has only one `SentEmail`". If the task runs twice, only one row is created. |
| `ordering = ["-created_at"]` | • "newest first". |
| `def __str__(self): return f"{self.reminder_id} → {self.student.username} [{self.status}]"` | • "display: e.g. `"1 → student1 [sent]"`". |

> 🔍 **Concept: Idempotency**
>
> **Idempotency** = "if an operation runs multiple times, it produces the same result as running it once". <br>
> **Everyday example:** "set my balance to 1000" = idempotent (run twice, still 1000). But "add 1000 to my balance" = non-idempotent (run twice, 2000). <br>
> **In this project:** with `unique_together = ("reminder", "student")` + `get_or_create`, if `send_email_to_student` runs twice, only **one** `SentEmail` is created → email doesn't go again.

---

### 🔹 File 10: `lms/admin.py`

**🎯 File purpose:** Register models in admin panel + **"Dispatch reminder now"** action. This action lets the admin **manually** trigger a `pending` reminder (without waiting for Beat). **For testing and debugging.**

```python
from django.contrib import admin, messages
from django.utils import timezone

from .models import Course, EmailReminder, Enrollment, Lesson, SentEmail


@admin.action(description="Dispatch reminder now")
def dispatch_reminder_now(modeladmin, request, queryset):
    """Mark selected pending reminders as DISPATCHED and enqueue their tasks."""
    from .tasks import dispatch_reminder

    count = 0
    for reminder in queryset.filter(status=EmailReminder.Status.PENDING):
        reminder.status = EmailReminder.Status.DISPATCHED
        reminder.dispatched_at = timezone.now()
        reminder.save(update_fields=["status", "dispatched_at"])
        dispatch_reminder.delay(reminder.id)
        count += 1
    messages.success(request, f"Dispatched {count} reminder(s).")


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("title", "instructor", "is_published", "created_at")
    list_filter = ("is_published",)
    search_fields = ("title", "instructor__username")
    prepopulated_fields = {"slug": ("title",)}


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ("student", "course", "enrolled_at")
    list_filter = ("course",)
    search_fields = ("student__username", "course__title")


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ("title", "course", "deadline_at", "is_published")
    list_filter = ("is_published", "course")
    search_fields = ("title",)


@admin.register(EmailReminder)
class EmailReminderAdmin(admin.ModelAdmin):
    list_display = ("name", "lesson", "send_at", "status", "dispatched_at")
    list_filter = ("status",)
    search_fields = ("name", "lesson__title")
    actions = [dispatch_reminder_now]


@admin.register(SentEmail)
class SentEmailAdmin(admin.ModelAdmin):
    list_display = ("reminder", "student", "status", "sent_at")
    list_filter = ("status", "reminder")
    search_fields = ("student__username",)
```

| Line | Explanation |
|------|-------------|
| `from django.contrib import admin, messages` | • `admin` = "the admin tool". <br>• `messages` = "flash messages" (green/yellow banners at the top of the page). |
| `from django.utils import timezone` | • `timezone` = "timezone module". `timezone.now()` = "current time with timezone". |
| `from .models import Course, EmailReminder, Enrollment, Lesson, SentEmail` | • "five models from `models.py`". |
| `@admin.action(description="Dispatch reminder now")` | • **"this function is an admin action"**. `description` = "name shown in the Action menu". |
| `def dispatch_reminder_now(modeladmin, request, queryset):` | • "the three standard action parameters". <br>• `modeladmin` = "the `ModelAdmin` itself". <br>• `request` = "the HTTP request". <br>• `queryset` = "the items the user ticked". |
| `from .tasks import dispatch_reminder` | • "import inside the function" — prevents circular import (when two files import each other). |
| `count = 0` | • "counter". |
| `for reminder in queryset.filter(status=EmailReminder.Status.PENDING):` | • **"only `pending` ones"**. `filter` = "filter". If the reminder is `finished`, this does nothing. |
| `reminder.status = EmailReminder.Status.DISPATCHED` | • "mark as `dispatched`". |
| `reminder.dispatched_at = timezone.now()` | • "dispatch time". |
| `reminder.save(update_fields=["status", "dispatched_at"])` | • "save. Only these two fields". `update_fields` = "only these fields". **Faster.** |
| `dispatch_reminder.delay(reminder.id)` | • **"send the task to the queue"**. `.delay()` = "send and return, don't wait for execution". |
| `count += 1` | • "counter +1". |
| `messages.success(request, f"Dispatched {count} reminder(s).")` | • "green message". |
| `@admin.register(Course)` | • "register `Course`". |
| `list_display = ("title", "instructor", "is_published", "created_at")` | • "table columns". |
| `list_filter = ("is_published",)` | • "filter". |
| `search_fields = ("title", "instructor__username")` | • "search by title and instructor username". `instructor__username` = "from FK `instructor` to field `username`". |
| `prepopulated_fields = {"slug": ("title",)}` | • "while typing `title`, auto-fill `slug`". |
| `actions = [dispatch_reminder_now]` | • **"attach action to this `ModelAdmin`"**. From now on, the `EmailReminder` page shows an Action menu. |

---

### 🔹 File 11: `lms/apps.py`

**🎯 File purpose:** **Connect signals**. When Django is ready (`ready()`), import signals so they connect.

```python
from django.apps import AppConfig


class LmsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "lms"

    def ready(self):
        from . import signals  # noqa: F401
```

| Line | Explanation |
|------|-------------|
| `from django.apps import AppConfig` | • `AppConfig` = "the app settings class". |
| `class LmsConfig(AppConfig):` | • "the settings class for the `lms` app". |
| `default_auto_field = "django.db.models.BigAutoField"` | • "default primary-key type". `BigAutoField` = "large auto-incrementing integer". |
| `name = "lms"` | • "app name". Must match the folder name. |
| `def ready(self):` | • **"when Django is ready, this function runs"**. `ready` = "ready". |
| `from . import signals  # noqa: F401` | • **"import the signals"**. This line runs `@task_failure.connect`. <br>• `# noqa: F401` = "linter, ignore this unused import". |

---

### 🔹 File 12: `lms/signals.py`

**🎯 File purpose:** **DLQ (Dead-Letter Queue)**. Whenever a Celery task fails, we push its error to a Redis list for manual review.

```python
"""Celery signal handlers → DLQ."""

from celery.signals import task_failure

from .tasks import push_failure_to_dlq


@task_failure.connect
def on_task_failure(sender=None, task_id=None, exception=None, **kwargs):
    if sender is None or exception is None:
        return
    push_failure_to_dlq(sender.name, task_id or "", exception)
```

| Line | Explanation |
|------|-------------|
| `from celery.signals import task_failure` | • **"the `task_failure` signal"**. Whenever a task fails, this signal fires. |
| `from .tasks import push_failure_to_dlq` | • "the DLQ function". |
| `@task_failure.connect` | • **"subscribe to the signal"**. Whenever a task fails, this function is called. |
| `def on_task_failure(sender=None, task_id=None, exception=None, **kwargs):` | • "the signal parameters". <br>• `sender` = "the task". <br>• `task_id` = "the ID". <br>• `exception` = "the error". <br>• `**kwargs` = "the rest". |
| `if sender is None or exception is None: return` | • "if not enough info, return". **Guard.** |
| `push_failure_to_dlq(sender.name, task_id or "", exception)` | • "go to DLQ". `task_id or ""` = "if None, empty string". |

---

### 🔹 File 13: `lms/services/redis_client.py`

**🎯 File purpose:** **Shared Redis client**. All services (`rate_limit`, `lock`, `stats`) use this so they don't create duplicate clients.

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

> 🔍 **Concept: Redis (from scratch)**
>
> **Redis** = an in-memory key-value database. Blazingly fast. <br>
> **Everyday example:** Redis = a **very fast fridge**. Whatever you put in, you get out instantly. <br>
> **Important commands:** <br>
> • `r.set("key", "value")` — store. <br>
> • `r.get("key")` — read. <br>
> • `r.delete("key")` — delete. <br>
> • `r.expire("key", 60)` — TTL: delete after 60s. <br>
> • `r.sadd("set", "a")` — add to Set (a collection with no duplicates). <br>
> • `r.sismember("set", "a")` — is "a" in the Set? <br>
> • `r.hset("hash", mapping={"a": 1})` — store multiple fields. <br>
> • `r.hgetall("hash")` — all fields. <br>
> • `r.lpush("list", "item")` — add to the head of a list. <br>
> • `r.set("lock", "1", nx=True, ex=60)` — "only if not exists" + 60s TTL = **a distributed lock**.

---

### 🔹 File 14: `lms/services/rate_limit.py`

**🎯 File purpose:** **Rate Limiter with Lua (Token Bucket)**. Protects SMTP providers from inadvertent hammering.

**🎯 Why Lua?** For **atomicity**. If we did it in Python, there'd be a window between "check" and "decrement" where another Worker could enter (race condition). Lua makes the whole operation an atomic transaction.

```python
"""Token bucket rate limiter (Lua, atomic) — protects SMTP providers."""

import time

from django.conf import settings

from .redis_client import get_redis

TOKEN_BUCKET_LUA = """
local key = KEYS[1]
local refill_rate = tonumber(ARGV[1])
local capacity = tonumber(ARGV[2])
local now = tonumber(ARGV[3])

local bucket = redis.call('HMGET', key, 'tokens', 'last')
local tokens = tonumber(bucket[1]) or capacity
local last = tonumber(bucket[2]) or now

local elapsed = math.max(0, now - last)
tokens = math.min(capacity, tokens + elapsed * refill_rate)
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


def allow_request(bucket_name: str = "email") -> bool:
    """Return True if one email send is allowed right now."""
    client = get_redis()
    refill_rate = settings.LMS_EMAIL_RATE_LIMIT_PER_SEC
    capacity = settings.LMS_EMAIL_RATE_BUCKET_SIZE
    now = int(time.time())
    key = f"lms:rate:{bucket_name}"
    allowed = client.eval(TOKEN_BUCKET_LUA, 1, key, refill_rate, capacity, now)
    return bool(allowed)
```

| Line | Explanation |
|------|-------------|
| `import time` | • "time module". `time.time()` = "seconds since epoch (1970)". |
| `from django.conf import settings` | • "settings". |
| `from .redis_client import get_redis` | • "Redis connection". |
| `TOKEN_BUCKET_LUA = """..."""` | • **"the Lua code"**. Lua is a small scripting language Redis understands. Triple `"""` = "multi-line string". |
| `local key = KEYS[1]` | • "the Redis key (argument 1)". `local` = "local variable". `KEYS` = "key arguments". |
| `local refill_rate = tonumber(ARGV[1])` | • "refill rate" (tokens per second). `tonumber` = "convert to number". `ARGV` = "text arguments". |
| `local capacity = tonumber(ARGV[2])` | • "bucket capacity". |
| `local now = tonumber(ARGV[3])` | • "current time". |
| `local bucket = redis.call('HMGET', key, 'tokens', 'last')` | • **"read two Hash fields"**. `HMGET` = "get multiple fields". `redis.call` = "call a Redis command". |
| `local tokens = tonumber(bucket[1]) or capacity` | • "current tokens". `or capacity` = "if absent, full". |
| `local last = tonumber(bucket[2]) or now` | • "last time". |
| `local elapsed = math.max(0, now - last)` | • "how much time has passed". `math.max(0, ...)` = "at least 0" (if time went backwards, don't go negative). |
| `tokens = math.min(capacity, tokens + elapsed * refill_rate)` | • **"the new tokens"**. `elapsed * refill_rate` = "tokens added". `math.min(capacity, ...)` = "don't exceed capacity". |
| `last = now` | • "update time". |
| `local allowed = 0` | • "initial value". |
| `if tokens >= 1 then tokens = tokens - 1; allowed = 1 end` | • "if at least 1 token is available, spend one". |
| `redis.call('HMSET', key, 'tokens', tokens, 'last', last)` | • "store the new state". `HMSET` = "store multiple fields". |
| `redis.call('EXPIRE', key, 120)` | • "TTL 120 seconds". If no longer used, it gets cleaned up. |
| `return allowed` | • "1 = allow, 0 = deny". |
| `def allow_request(bucket_name: str = "email") -> bool:` | • "the main function". `bucket_name` = "bucket name" (default `"email"`). |
| `client = get_redis()` | • "connect". |
| `refill_rate = settings.LMS_EMAIL_RATE_LIMIT_PER_SEC` | • "rate = 5". |
| `capacity = settings.LMS_EMAIL_RATE_BUCKET_SIZE` | • "capacity = 5". |
| `now = int(time.time())` | • "current time as integer". |
| `key = f"lms:rate:{bucket_name}"` | • "key name". |
| `allowed = client.eval(TOKEN_BUCKET_LUA, 1, key, refill_rate, capacity, now)` | • **"run the Lua script"**. `eval` = "run". `1` = "number of KEYS". `key` = "the key". `refill_rate, capacity, now` = "ARGVs". **The whole operation is atomic.** |
| `return bool(allowed)` | • "convert to bool". |

> 🔍 **Concept: Token Bucket**
>
> **Token Bucket** = "a bucket of tokens". <br>
> **Everyday example:** imagine a bucket where N tokens drop every second. Each time you send a request, you take 1 token from the bucket. If the bucket is empty, the request is rejected. <br>
> **In this project:** `refill_rate = 5`, `capacity = 5`. So at most 5 emails per second. If you try to send 10 back-to-back, 5 go, 5 are rejected → retry → after 1 second, the other 5. <br>
> **Why?** SMTP providers rate limit. Hammering them gets us banned.

> 🔍 **Concept: Lua Scripting in Redis**
>
> **Lua** = a language Redis understands. Why? <br>
> **The problem:** if you want to "check, and if allowed, set" in Python, you need three network roundtrips. Between them, another Worker could do the same → **race condition**. <br>
> **The fix:** Lua runs **inside Redis itself**. The whole operation is one atomic transaction. <br>
> **Everyday example:** instead of you and your friend separately going to the store to grab the last ticket, one person is responsible for the tickets and sees everything.

---

### 🔹 File 15: `lms/services/lock.py`

**🎯 File purpose:** **Distributed Lock** — prevent double-dispatch. If two Beats both see "this reminder is due", only one should win.

```python
"""Distributed lock per reminder (prevents double-dispatch)."""

from django.conf import settings

from .redis_client import get_redis


def acquire(name: str) -> bool:
    client = get_redis()
    key = f"lms:lock:{name}"
    return bool(client.set(key, "1", nx=True, ex=settings.LMS_LOCK_TTL))


def release(name: str) -> None:
    client = get_redis()
    client.delete(f"lms:lock:{name}")
```

| Line | Explanation |
|------|-------------|
| `from django.conf import settings` | • "settings". |
| `from .redis_client import get_redis` | • "Redis connection". |
| `def acquire(name: str) -> bool:` | • "acquire the lock". `name` = "lock name" (e.g. `"reminder:1"`). |
| `client = get_redis()` | • "connect". |
| `key = f"lms:lock:{name}"` | • "key name". |
| `client.set(key, "1", nx=True, ex=settings.LMS_LOCK_TTL)` | • **"`SET` with `NX` and `EX`"**. <br>• `nx=True` = **"`NX` = Only if Not eXists"** = "only if it doesn't exist". <br>• `ex=60` = "TTL 60 seconds". <br>• **This is an atomic command.** "Only if nobody holds it, take it." <br>• `bool()` = "convert to True/False". |
| `def release(name: str) -> None:` | • "release the lock". `-> None` = "no return value". |
| `client.delete(f"lms:lock:{name}")` | • "delete the key". |

> 🔍 **Concept: Distributed Lock**
>
> **Distributed Lock** = "a lock all Workers can see". <br>
> **The problem:** two Workers try to dispatch the same reminder. Both call `send_email_to_student`. **Who wins?** <br>
> **The fix:** before dispatch, each Worker tries to acquire the lock. **Only one succeeds.** <br>
> **Everyday example:** a conference room. Before the meeting, you check "is the door locked?". If not, you lock it. Others have to wait. <br>
> **Why TTL?** If a Worker crashes without releasing the lock, it stays locked **forever**. With `ex=60`, it auto-releases after 60s.

---

### 🔹 File 16: `lms/services/stats.py`

**🎯 File purpose:** **Redis Hash for live stats**. Each reminder has a Hash: `total`, `sent`, `failed`, `status`. The teacher sees these in the dashboard.

**🎯 Purpose of each function:**
- **`start`** — start: initialize the Hash with `total`, `sent=0`, `failed=0`, `status="running"`.
- **`increment`** — increment a field (`sent` or `failed`). **Atomic** with `HINCRBY`.
- **`finish`** — mark end: `status="finished"`.
- **`get`** — read all fields. For the dashboard.

```python
"""Live counters per reminder (Redis Hash)."""

from .redis_client import get_redis


def _key(reminder_id: int) -> str:
    return f"lms:stats:{reminder_id}"


def start(reminder_id: int, total: int) -> None:
    client = get_redis()
    client.hset(
        _key(reminder_id),
        mapping={"total": total, "sent": 0, "failed": 0, "status": "running"},
    )
    client.expire(_key(reminder_id), 86400)


def increment(reminder_id: int, field: str) -> None:
    client = get_redis()
    client.hincrby(_key(reminder_id), field, 1)


def finish(reminder_id: int) -> None:
    client = get_redis()
    client.hset(_key(reminder_id), "status", "finished")


def get(reminder_id: int) -> dict:
    client = get_redis()
    return client.hgetall(_key(reminder_id))
```

| Line | Explanation |
|------|-------------|
| `from .redis_client import get_redis` | • "Redis connection". |
| `def _key(reminder_id: int) -> str:` | • "key name". `_` = "internal, don't call from outside". |
| `return f"lms:stats:{reminder_id}"` | • "e.g. `lms:stats:1`". |
| `def start(reminder_id: int, total: int) -> None:` | • "start stats". |
| `client = get_redis()` | • "connect". |
| `client.hset(_key(reminder_id), mapping={...})` | • **"store multiple Hash fields"**. <br>• `hset` = "store multiple fields". <br>• `mapping` = "a dict". <br>• `total` = "total students". <br>• `sent` = "sent: 0". <br>• `failed` = "failed: 0". <br>• `status` = "running". |
| `client.expire(_key(reminder_id), 86400)` | • "TTL 24 hours". `86400` seconds = 1 day. |
| `def increment(reminder_id: int, field: str) -> None:` | • "increment a field". `field` = "field name" (`sent` or `failed`). |
| `client.hincrby(_key(reminder_id), field, 1)` | • **"`HINCRBY` = increment a field"**. `+1` on `sent` or `failed`. **Atomic** — two Workers at once don't collide. |
| `def finish(reminder_id: int) -> None:` | • "finish". |
| `client.hset(_key(reminder_id), "status", "finished")` | • "set status". |
| `def get(reminder_id: int) -> dict:` | • "get stats". |
| `return client.hgetall(_key(reminder_id))` | • **"all fields"**. Returns a dict. |

---

### 🔹 File 17: `lms/tasks.py`

**🎯 File purpose:** **The heart of the project**. Four main tasks that form the whole pipeline.

**🎯 Purpose of each task:**
- **`dispatch_due_reminders`** — Beat calls it every minute. Finds `pending` reminders with `send_at <= now`, acquires Lock, marks `dispatched`, and calls `dispatch_reminder`.
- **`dispatch_reminder`** — Chord: fan-out to all enrolled students + `finalize_reminder` callback. Also `start`s Stats.
- **`send_email_to_student`** — The main send task: checks Rate Limit, Idempotency via `get_or_create`, personalization, `send_mail`, retry on error.
- **`finalize_reminder`** — Chord callback: marks `finished` + Stats `finish`.

**Helper `_render_template`:** replaces placeholders (`{{student_name}}`, etc.) with actual values.

```python
"""Celery tasks for the LMS reminder pipeline."""

import logging

from celery import chord, shared_task
from django.core.mail import send_mail
from django.utils import timezone

from .models import EmailReminder, SentEmail
from .services import lock, rate_limit, stats

logger = logging.getLogger(__name__)


def _render_template(text: str, student, reminder: EmailReminder) -> str:
    """Replace placeholders in a reminder text with per-student values."""
    return (
        text.replace("{{student_name}}", student.get_full_name() or student.username)
            .replace("{{lesson_title}}", reminder.lesson.title)
            .replace("{{course_title}}", reminder.lesson.course.title)
            .replace("{{deadline}}", reminder.lesson.deadline_at.strftime("%Y-%m-%d %H:%M"))
    )


@shared_task
def dispatch_due_reminders() -> str:
    """Beat calls this every minute. Finds due reminders and dispatches them."""
    now = timezone.now()
    due = EmailReminder.objects.filter(
        status=EmailReminder.Status.PENDING, send_at__lte=now
    )

    count = 0
    for reminder in due:
        if not lock.acquire(f"reminder:{reminder.id}"):
            continue
        reminder.status = EmailReminder.Status.DISPATCHED
        reminder.dispatched_at = now
        reminder.save(update_fields=["status", "dispatched_at"])
        dispatch_reminder.delay(reminder.id)
        count += 1

    return f"Dispatched {count} due reminder(s)"


@shared_task(bind=True)
def dispatch_reminder(self, reminder_id: int) -> str:
    """Chord: fan out to every enrolled student, then finalize."""
    from django.contrib.auth.models import User

    try:
        reminder = EmailReminder.objects.select_related("lesson__course").get(
            pk=reminder_id
        )
    except EmailReminder.DoesNotExist:
        return f"Reminder {reminder_id} not found"

    students = list(
        User.objects.filter(enrollments__course=reminder.lesson.course).distinct()
    )

    if not students:
        reminder.status = EmailReminder.Status.FINISHED
        reminder.finished_at = timezone.now()
        reminder.save(update_fields=["status", "finished_at"])
        return f"No students for reminder {reminder_id}"

    stats.start(reminder_id, total=len(students))

    header = [send_email_to_student.s(reminder_id, s.id) for s in students]
    chord(header)(finalize_reminder.s(reminder_id))

    return f"Dispatched reminder {reminder_id} to {len(students)} students"


@shared_task
def finalize_reminder(results, reminder_id: int) -> str:
    """Chord callback. Mark reminder as FINISHED."""
    try:
        reminder = EmailReminder.objects.get(pk=reminder_id)
    except EmailReminder.DoesNotExist:
        return f"Reminder {reminder_id} not found"

    reminder.status = EmailReminder.Status.FINISHED
    reminder.finished_at = timezone.now()
    reminder.save(update_fields=["status", "finished_at"])
    stats.finish(reminder_id)

    return f"Reminder {reminder_id} finished"


@shared_task(
    bind=True,
    autoretry_for=(Exception,),
    max_retries=3,
    retry_backoff=True,
    acks_late=True,
)
def send_email_to_student(self, reminder_id: int, student_id: int) -> str:
    """Send one email to one student (idempotent, rate-limited, personalized)."""
    from django.contrib.auth.models import User

    if not rate_limit.allow_request("email"):
        raise Exception("Rate limit hit — will retry")

    try:
        reminder = EmailReminder.objects.select_related("lesson__course").get(
            pk=reminder_id
        )
        student = User.objects.get(pk=student_id)
    except (EmailReminder.DoesNotExist, User.DoesNotExist):
        return f"Missing reminder={reminder_id} or student={student_id}"

    sent_email, _ = SentEmail.objects.get_or_create(
        reminder=reminder,
        student=student,
        defaults={"status": SentEmail.Status.PENDING},
    )

    if sent_email.status == SentEmail.Status.SENT:
        return f"Already sent to {student.email}"

    body = _render_template(reminder.body_template, student, reminder)
    subject = _render_template(reminder.subject, student, reminder)

    try:
        send_mail(
            subject=subject,
            message=body,
            from_email=None,
            recipient_list=[student.email],
            fail_silently=False,
        )
        sent_email.status = SentEmail.Status.SENT
        sent_email.sent_at = timezone.now()
        sent_email.save(update_fields=["status", "sent_at"])
        stats.increment(reminder_id, "sent")
        return f"Sent to {student.email}"
    except Exception as exc:
        sent_email.status = SentEmail.Status.FAILED
        sent_email.error = str(exc)[:500]
        sent_email.save(update_fields=["status", "error"])
        stats.increment(reminder_id, "failed")
        raise


def push_failure_to_dlq(task_name: str, task_id: str, exc: Exception) -> None:
    """Append a failed task to the DLQ list."""
    from .services.redis_client import get_redis

    try:
        client = get_redis()
        client.lpush(
            "lms:dlq",
            f"{task_name}\|{task_id}\|{type(exc).__name__}: {exc}",
        )
        client.ltrim("lms:dlq", 0, 499)
    except Exception:
        logger.exception("Failed to push to DLQ")
```

| Line | Explanation |
|------|-------------|
| `import logging` | • "logging tool". For recording debug messages. |
| `from celery import chord, shared_task` | • `chord` = "combination of `group` + `callback`". <br>• `shared_task` = "task decorator". |
| `from django.core.mail import send_mail` | • `send_mail` = "the email-sending function". |
| `from django.utils import timezone` | • `timezone.now()` = "current time with timezone". |
| `from .models import EmailReminder, SentEmail` | • "two models". |
| `from .services import lock, rate_limit, stats` | • "three services". |
| `logger = logging.getLogger(__name__)` | • "logger". `__name__` = "this module's name". |
| **`_render_template`** | • "helper function replacing placeholders". |
| `def _render_template(text: str, student, reminder: EmailReminder) -> str:` | • "replace placeholders". |
| `text.replace("{{student_name}}", student.get_full_name() or student.username)` | • "replace `{{student_name}}`". `get_full_name()` = "`first_name + last_name`". `or student.username` = "if empty, username". |
| `.replace("{{lesson_title}}", reminder.lesson.title)` | • "lesson title". |
| `.replace("{{course_title}}", reminder.lesson.course.title)` | • "course title". |
| `.replace("{{deadline}}", reminder.lesson.deadline_at.strftime("%Y-%m-%d %H:%M"))` | • "deadline formatted". `strftime` = "format time to string". `%Y-%m-%d %H:%M` = "e.g. `2026-12-24 18:37`". |
| **`dispatch_due_reminders`** | • "the main scheduling task". |
| `@shared_task` | • "task decorator". |
| `def dispatch_due_reminders() -> str:` | • "the main scheduling task". |
| `now = timezone.now()` | • "current time with timezone". |
| `due = EmailReminder.objects.filter(status=EmailReminder.Status.PENDING, send_at__lte=now)` | • **"filter: `pending` + `send_at <= now`"**. `send_at__lte` = "less than or equal". `lte` = Less Than or Equal. |
| `count = 0` | • "counter". |
| `for reminder in due:` | • "loop". |
| `if not lock.acquire(f"reminder:{reminder.id}"): continue` | • **"if the lock is held, skip"**. `continue` = "go to next". |
| `reminder.status = EmailReminder.Status.DISPATCHED` | • "mark as `dispatched`". |
| `reminder.dispatched_at = now` | • "dispatch time". |
| `reminder.save(update_fields=["status", "dispatched_at"])` | • "save. Only these two fields". |
| `dispatch_reminder.delay(reminder.id)` | • **"`Fan-out`: the next task"**. `.delay()` = "send and return". |
| `count += 1` | • "counter". |
| `return f"Dispatched {count} due reminder(s)"` | • "message". |
| **`dispatch_reminder`** | • "the `Fan-out` task". |
| `@shared_task(bind=True)` | • "decorator". `bind=True` = "`self` for accessing `request`". |
| `def dispatch_reminder(self, reminder_id: int) -> str:` | • "the `Fan-out` task". |
| `from django.contrib.auth.models import User` | • "import inside the function" — prevents circular import. |
| `try: reminder = EmailReminder.objects.select_related("lesson__course").get(pk=reminder_id)` | • "get the reminder". `select_related("lesson__course")` = "JOIN for FKs" (query optimization). |
| `except EmailReminder.DoesNotExist: return ...` | • "if absent, return". |
| `students = list(User.objects.filter(enrollments__course=reminder.lesson.course).distinct())` | • **"students enrolled in this course"**. `enrollments__course` = "via `Enrollment` to `Course`". `distinct()` = "remove duplicates". |
| `if not students:` | • "if no students...". |
| `reminder.status = EmailReminder.Status.FINISHED` | • "...straight to `finished`". |
| `stats.start(reminder_id, total=len(students))` | • **"start stats"**. Redis Hash. |
| `header = [send_email_to_student.s(reminder_id, s.id) for s in students]` | • **"`.s` = signature"**. List of tasks not yet run. |
| `chord(header)(finalize_reminder.s(reminder_id))` | • **"`Chord`: all header tasks, then callback"**. `finalize_reminder` runs after all. `results` = list of outputs. |
| `return f"Dispatched reminder {reminder_id} to {len(students)} students"` | • "message". |
| **`finalize_reminder`** | • "chord callback". `results` = "list of outputs from all `send_email_to_student` tasks". |
| `@shared_task def finalize_reminder(results, reminder_id: int) -> str:` | • "chord callback". |
| `try: reminder = EmailReminder.objects.get(pk=reminder_id)` | • "get the reminder". |
| `except EmailReminder.DoesNotExist: return ...` | • "if absent, return". |
| `reminder.status = EmailReminder.Status.FINISHED` | • "mark as `finished`". |
| `reminder.finished_at = timezone.now()` | • "finish time". |
| `reminder.save(update_fields=["status", "finished_at"])` | • "save". |
| `stats.finish(reminder_id)` | • "finish stats". |
| `return f"Reminder {reminder_id} finished"` | • "message". |
| **`send_email_to_student`** | • "the send task". |
| `@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3, retry_backoff=True, acks_late=True)` | • **"task decorator"**. <br>• `bind=True` = "`self` for accessing `request`". <br>• `autoretry_for=(Exception,)` = "auto retry on any error". <br>• `max_retries=3` = "at most 3 times". <br>• `retry_backoff=True` = "space out attempts". <br>• `acks_late=True` = "ack after execution". |
| `def send_email_to_student(self, reminder_id: int, student_id: int) -> str:` | • "the send task". |
| `from django.contrib.auth.models import User` | • "import inside the function". |
| `if not rate_limit.allow_request("email"): raise Exception("Rate limit hit — will retry")` | • **"if `Rate Limit` hit, raise"**. `autoretry_for` catches and retries. |
| `try: reminder = ...; student = ...` | • "get both". |
| `except (EmailReminder.DoesNotExist, User.DoesNotExist): return ...` | • "if either absent, return". |
| `sent_email, _ = SentEmail.objects.get_or_create(reminder=reminder, student=student, defaults={"status": SentEmail.Status.PENDING})` | • **"Idempotency"**. If exists, get. If not, create. `_` = "I don't need `created`". |
| `if sent_email.status == SentEmail.Status.SENT: return ...` | • **"if already sent, skip"**. Email doesn't go again. |
| `body = _render_template(reminder.body_template, student, reminder)` | • "rendered email body". |
| `subject = _render_template(reminder.subject, student, reminder)` | • "rendered subject". |
| `send_mail(subject=subject, message=body, from_email=None, recipient_list=[student.email], fail_silently=False)` | • **"send email"**. <br>• `from_email=None` = "from `DEFAULT_FROM_EMAIL`". <br>• `fail_silently=False` = "on error, raise". |
| `sent_email.status = SentEmail.Status.SENT` | • "success". |
| `sent_email.sent_at = timezone.now()` | • "time". |
| `sent_email.save(update_fields=["status", "sent_at"])` | • "save". |
| `stats.increment(reminder_id, "sent")` | • "`sent` counter +1". |
| `return f"Sent to {student.email}"` | • "message". |
| `except Exception as exc:` | • "on error...". |
| `sent_email.status = SentEmail.Status.FAILED` | • "...failed". |
| `sent_email.error = str(exc)[:500]` | • "...error text (500-char slice)". |
| `sent_email.save(update_fields=["status", "error"])` | • "save". |
| `stats.increment(reminder_id, "failed")` | • "`failed` counter +1". |
| `raise` | • "re-raise" — `autoretry` catches it. |
| **`push_failure_to_dlq`** | • "the DLQ function". |
| `def push_failure_to_dlq(task_name: str, task_id: str, exc: Exception) -> None:` | • "the DLQ function". |
| `from .services.redis_client import get_redis` | • "import inside the function" — prevents circular. |
| `client = get_redis()` | • "connect". |
| `client.lpush("lms:dlq", f"{task_name}\|{task_id}\|{type(exc).__name__}: {exc}")` | • **"`LPUSH` = add to the head of a list"**. `dlq` = "dead-letter queue". `\|` = "separator". `type(exc).__name__` = "exception class name". |
| `client.ltrim("lms:dlq", 0, 499)` | • **"only the last 500"**. Prevents Redis from filling up. |
| `except Exception: logger.exception(...)` | • "on error, log". `logger.exception` = "log + traceback". |

> 🔍 **Concept: Chord**
>
> **Chord** = "`group` + `callback`". <br>
> **Everyday example:** turn on 3 washing machines at once; when all finish, dry the clothes.

> 🔍 **Concept: `.s()` = signature**
>
> **`.s()`** = "build a signature" = "build a task **without** running it". <br>
> **`.delay()`** = "build it and send it to the queue". <br>
> **`.s()`** = "just build it" (for Canvas).

> 🔍 **Concept: `select_related` and `prefetch_related`**
>
> **The N+1 problem:** if you have 100 profiles and read `profile.user` for each, you make **101 queries** to the DB. <br>
> **Fix:** `select_related` for FK, `prefetch_related` for M2M. **1-2 queries instead of 101.**

---

### 🔹 File 18: `lms/forms.py`

**🎯 File purpose:** **Reminder scheduling form**. The teacher fills this from their own dashboard.

```python
"""Forms for the LMS dashboards."""

from django import forms

from .models import EmailReminder


class ReminderForm(forms.ModelForm):
    """Teacher form to schedule a reminder for one of their lessons."""

    class Meta:
        model = EmailReminder
        fields = ["name", "send_at", "subject", "body_template"]
        widgets = {
            "send_at": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "body_template": forms.Textarea(attrs={"rows": 6}),
        }
```

| Line | Explanation |
|------|-------------|
| `from django import forms` | • "the form tool". |
| `from .models import EmailReminder` | • "the `EmailReminder` model". |
| `class ReminderForm(forms.ModelForm):` | • **"form from model"**. `ModelForm` = "auto-build fields from model". |
| `class Meta:` | • "form settings". |
| `model = EmailReminder` | • "which model?". |
| `fields = ["name", "send_at", "subject", "body_template"]` | • "which fields in the form?". |
| `widgets = {"send_at": forms.DateTimeInput(attrs={"type": "datetime-local"})}` | • "date field appearance: `datetime-local`" (an HTML5 input). |
| `"body_template": forms.Textarea(attrs={"rows": 6})` | • "text field appearance: textarea with 6 rows". |

---

### 🔹 File 19: `lms/views.py`

**🎯 File purpose:** **Role-based custom dashboards**. This file is responsible for "what the end-user sees and can do".

**🎯 Purpose of each view:**
- **`dashboard`** — student dashboard: enrolled courses + upcoming deadlines.
- **`teacher_dashboard`** — teacher dashboard: own courses + all reminders.
- **`lesson_reminders`** — schedule form + lesson reminders list + live stats.
- **`course_list`** — published course list + Enroll button.
- **`enroll`** — POST: enroll in a course.

```python
"""Custom dashboards: student, teacher, course detail, enrollment."""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.decorators import role_required

from .forms import ReminderForm
from .models import Course, EmailReminder, Enrollment, Lesson
from .services import stats


@role_required("student", "teacher")
def dashboard(request):
    """Student dashboard: enrolled courses + upcoming deadlines."""
    enrollments = Enrollment.objects.filter(student=request.user).select_related("course")
    upcoming_lessons = Lesson.objects.filter(
        course__in=[e.course for e in enrollments],
        deadline_at__gte=timezone.now(),
        is_published=True,
    ).select_related("course").order_by("deadline_at")[:10]

    return render(
        request,
        "lms/student_dashboard.html",
        {"enrollments": enrollments, "upcoming_lessons": upcoming_lessons},
    )


@role_required("teacher")
def teacher_dashboard(request):
    """Teacher dashboard: own courses + all reminders across them."""
    courses = Course.objects.filter(instructor=request.user)
    reminders = EmailReminder.objects.filter(
        lesson__course__instructor=request.user
    ).select_related("lesson__course").order_by("send_at")

    return render(
        request,
        "lms/teacher_dashboard.html",
        {"courses": courses, "reminders": reminders},
    )


@role_required("teacher")
def lesson_reminders(request, lesson_id: int):
    """Create + list reminders for a specific lesson (only own lessons)."""
    lesson = get_object_or_404(Lesson, pk=lesson_id, course__instructor=request.user)

    if request.method == "POST":
        form = ReminderForm(request.POST)
        if form.is_valid():
            reminder = form.save(commit=False)
            reminder.lesson = lesson
            reminder.save()
            messages.success(request, "Reminder scheduled.")
            return redirect("lms:lesson_reminders", lesson_id=lesson.id)
    else:
        form = ReminderForm()

    reminders = lesson.reminders.select_related("lesson").all()
    live_stats = {r.id: stats.get(r.id) for r in reminders if r.status != "pending"}

    return render(
        request,
        "lms/reminder_form.html",
        {
            "lesson": lesson,
            "form": form,
            "reminders": reminders,
            "live_stats": live_stats,
        },
    )


@role_required("student", "teacher")
def course_list(request):
    """Public list of published courses."""
    courses = Course.objects.filter(is_published=True).select_related("instructor")
    enrolled_ids = set(
        Enrollment.objects.filter(student=request.user).values_list("course_id", flat=True)
    )
    return render(
        request,
        "lms/course_list.html",
        {"courses": courses, "enrolled_ids": enrolled_ids},
    )


@role_required("student", "teacher")
def enroll(request, course_id: int):
    """POST: enroll the current student in a course."""
    if request.method != "POST":
        return redirect("lms:course_list")

    course = get_object_or_404(Course, pk=course_id, is_published=True)
    _, created = Enrollment.objects.get_or_create(student=request.user, course=course)
    if created:
        messages.success(request, f"Enrolled in {course.title}")
    else:
        messages.info(request, "Already enrolled.")
    return redirect("lms:course_list")
```

| Line | Explanation |
|------|-------------|
| `from django.contrib import messages` | • "flash messages" (green/blue banners at the top of the page). |
| `from django.contrib.auth.decorators import login_required` | • "the `@login_required` decorator" (we use `@role_required` which also checks this). |
| `from django.shortcuts import get_object_or_404, redirect, render` | • `get_object_or_404` = "get or 404". <br>• `redirect` = "redirect". <br>• `render` = "render template". |
| `from django.utils import timezone` | • "`timezone.now()`". |
| `from accounts.decorators import role_required` | • "role-based decorator". |
| `from .forms import ReminderForm` | • "the schedule form". |
| `from .models import Course, EmailReminder, Enrollment, Lesson` | • "four models". |
| `from .services import stats` | • "Redis stats service". |
| **`dashboard`** | |
| `@role_required("student", "teacher")` | • "only student or teacher" (superuser bypasses). |
| `def dashboard(request):` | • "the dashboard view". |
| `enrollments = Enrollment.objects.filter(student=request.user).select_related("course")` | • **"this user's enrollments"**. `select_related("course")` = "JOIN for FK `course`". |
| `upcoming_lessons = Lesson.objects.filter(...)` | • "upcoming lessons". |
| `course__in=[e.course for e in enrollments]` | • "only lessons from courses the user is in". `__in` = "in this list". |
| `deadline_at__gte=timezone.now()` | • "only future". `gte` = "greater than or equal". |
| `is_published=True` | • "only published". |
| `.order_by("deadline_at")[:10]` | • "ordered by deadline, first 10 only". |
| `return render(request, "lms/student_dashboard.html", {...})` | • "render template with context". |
| **`teacher_dashboard`** | |
| `@role_required("teacher")` | • "only teacher". |
| `courses = Course.objects.filter(instructor=request.user)` | • "teacher's own courses". |
| `reminders = EmailReminder.objects.filter(lesson__course__instructor=request.user).select_related("lesson__course").order_by("send_at")` | • **"all reminders for this teacher's courses"**. `lesson__course__instructor` = "via `Lesson` → `Course` → `instructor`". |
| **`lesson_reminders`** | |
| `@role_required("teacher")` | • "only teacher". |
| `def lesson_reminders(request, lesson_id: int):` | • "the reminder form view". `lesson_id` = "lesson ID from URL". |
| `lesson = get_object_or_404(Lesson, pk=lesson_id, course__instructor=request.user)` | • **"get the lesson, but only if the teacher is the current user"**. Important guard — teacher A can't see teacher B's lesson reminders. |
| `if request.method == "POST":` | • "if the form was submitted". |
| `form = ReminderForm(request.POST)` | • "build the form from the data". |
| `if form.is_valid():` | • "if valid". |
| `reminder = form.save(commit=False)` | • **"don't save yet, just build the object"**. `commit=False` = "without saving". |
| `reminder.lesson = lesson` | • **"set the lesson"**. It wasn't in the form (must be set automatically). |
| `reminder.save()` | • "now save". |
| `messages.success(request, "Reminder scheduled.")` | • "green message". |
| `return redirect("lms:lesson_reminders", lesson_id=lesson.id)` | • "back to the same page". |
| `else: form = ReminderForm()` | • "GET: empty form". |
| `reminders = lesson.reminders.select_related("lesson").all()` | • "all reminders for this lesson". `lesson.reminders` = "`related_name`". |
| `live_stats = {r.id: stats.get(r.id) for r in reminders if r.status != "pending"}` | • **"live stats"**. For each started reminder, read from Redis Hash. |
| **`course_list`** | |
| `@role_required("student", "teacher")` | • "only student or teacher". |
| `courses = Course.objects.filter(is_published=True).select_related("instructor")` | • "published courses". |
| `enrolled_ids = set(Enrollment.objects.filter(student=request.user).values_list("course_id", flat=True))` | • **"IDs of courses the user is in"**. `values_list("course_id", flat=True)` = "only the `course_id` column". `set()` = "no duplicates". |
| **`enroll`** | |
| `@role_required("student", "teacher")` | • "only student or teacher". |
| `def enroll(request, course_id: int):` | • "the enroll view". |
| `if request.method != "POST": return redirect("lms:course_list")` | • "POST only". `!=` = "not equal". |
| `course = get_object_or_404(Course, pk=course_id, is_published=True)` | • "get the course". |
| `_, created = Enrollment.objects.get_or_create(student=request.user, course=course)` | • **"Idempotent enrollment"**. If exists, get. If not, create. `_` = "I don't need the object". |
| `if created: messages.success(request, f"Enrolled in {course.title}")` | • "if newly enrolled, green message". |
| `else: messages.info(request, "Already enrolled.")` | • "if already, blue message". |
| `return redirect("lms:course_list")` | • "back to list". |

---

### 🔹 File 20: `lms/urls.py`

**🎯 File purpose:** URL map for the `lms` app with **`lms` namespace**.

```python
from django.urls import path

from . import views

app_name = "lms"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("teacher/", views.teacher_dashboard, name="teacher_dashboard"),
    path("teacher/lessons/<int:lesson_id>/reminders/", views.lesson_reminders, name="lesson_reminders"),
    path("courses/", views.course_list, name="course_list"),
    path("courses/<int:course_id>/enroll/", views.enroll, name="enroll"),
]
```

| Line | Explanation |
|------|-------------|
| `from django.urls import path` | • "the `path` function". |
| `from . import views` | • "the views". |
| `app_name = "lms"` | • **"namespace"**. For `{% url 'lms:dashboard' %}`. |
| `path("", views.dashboard, name="dashboard")` | • "`/` → student dashboard". |
| `path("teacher/", views.teacher_dashboard, name="teacher_dashboard")` | • "`/teacher/` → teacher dashboard". |
| `path("teacher/lessons/<int:lesson_id>/reminders/", views.lesson_reminders, name="lesson_reminders")` | • "`/teacher/lessons/<id>/reminders/` → reminder form". `<int:lesson_id>` = "integer parameter". |
| `path("courses/", views.course_list, name="course_list")` | • "`/courses/` → course list". |
| `path("courses/<int:course_id>/enroll/", views.enroll, name="enroll")` | • "`/courses/<id>/enroll/` → enroll". |

---

### 🔹 File 21: `lms/templates/lms/base.html`

**🎯 File purpose:** **Base template**. Header + nav + footer. **Role-based links:** if the user is a teacher or superuser, the "Teacher" link shows.

```html
{% load static %}
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{% block title %}LMS{% endblock %}</title>
  <link rel="stylesheet" href="{% static 'lms/css/lms.css' %}">
</head>
<body>
  <header class="topbar">
    <a href="{% url 'lms:dashboard' %}" class="brand">LMS</a>
    <nav>
      {% if user.is_authenticated %}
        <a href="{% url 'lms:course_list' %}">Courses</a>
        {% if user.profile.role == "teacher" or user.is_superuser %}
          <a href="{% url 'lms:teacher_dashboard' %}">Teacher</a>
        {% endif %}
        <span class="muted">{{ user.username }} ({{ user.profile.role|default:"?" }})</span>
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
  <footer class="footer"><small>Lesson 19 — LMS Email Scheduler</small></footer>
</body>
</html>
```

| Line | Explanation |
|------|-------------|
| `{% load static %}` | • "load the static library". For `{% static %}`. |
| `<!doctype html>` | • "tell the browser this is HTML5". |
| `<html lang="en">` | • "the document root, language English". |
| `<meta charset="utf-8">` | • "UTF-8 encoding". |
| `<meta name="viewport" ...>` | • "mobile display settings". |
| `<title>{% block title %}LMS{% endblock %}</title>` | • "page title". `block` = "replaceable block". |
| `{% static 'lms/css/lms.css' %}` | • **"CSS file path"**. Django looks in each app's `static` folder. |
| `<header class="topbar">` | • "the header". |
| `{% url 'lms:dashboard' %}` | • **"reverse URL"**. `lms` namespace, `dashboard` name. |
| `{% if user.is_authenticated %}` | • "if the user is logged in". |
| `{% if user.profile.role == "teacher" or user.is_superuser %}` | • **"if the role is teacher or superuser"**. The Teacher link shows. |
| `{{ user.username }}` | • "username". |
| `{{ user.profile.role\|default:"?" }}` | • **"user role"**. `\|default:"?"` = "if no profile, `?`". |
| `<form method="post" action="{% url 'logout' %}" class="inline">` | • **"POST form for logout"**. Django 5+ accepts only POST. `{% url 'logout' %}` = "URL from `django.contrib.auth.urls`". |
| `{% csrf_token %}` | • "CSRF token". |
| `<main class="container">` | • "the content section". |
| `{% block content %}{% endblock %}` | • "the content block". The child template fills this. |
| `<footer class="footer">` | • "the footer". |

> 🔍 **Concept: CSRF Token**
>
> **CSRF** = Cross-Site Request Forgery. <br>
> **Everyday example:** a malicious site tries to send a money transfer from your browser (while you're logged into your bank). Without a token, the bank thinks you're doing it yourself. <br>
> **Fix:** Django adds a **unique token** to every form. When submitted, Django checks it matches your session. **Without a token, the request is rejected.**

---

### 🔹 File 22: `lms/templates/lms/student_dashboard.html`

**🎯 File purpose:** Show enrolled courses + upcoming deadlines.

```html
{% extends "lms/base.html" %}
{% block title %}Dashboard — LMS{% endblock %}
{% block content %}
<h1>My Courses</h1>
{% if enrollments %}
<ul class="list">
  {% for e in enrollments %}
    <li><strong>{{ e.course.title }}</strong> — by {{ e.course.instructor.username }}</li>
  {% endfor %}
</ul>
{% else %}
<p class="empty">No enrollments yet. <a href="{% url 'lms:course_list' %}">Browse courses</a>.</p>
{% endif %}

<h2>Upcoming Deadlines</h2>
{% if upcoming_lessons %}
<table class="table">
  <thead><tr><th>Lesson</th><th>Course</th><th>Deadline</th></tr></thead>
  <tbody>
    {% for l in upcoming_lessons %}
      <tr>
        <td>{{ l.title }}</td>
        <td>{{ l.course.title }}</td>
        <td>{{ l.deadline_at|date:"Y-m-d H:i" }}</td>
      </tr>
    {% endfor %}
  </tbody>
</table>
{% else %}
<p class="empty">No upcoming deadlines.</p>
{% endif %}
{% endblock %}
```

| Line | Explanation |
|------|-------------|
| `{% extends "lms/base.html" %}` | • "inherit from the base template". |
| `{% block title %}Dashboard — LMS{% endblock %}` | • "title". |
| `{% block content %}` | • "start content block". |
| `<h1>My Courses</h1>` | • "main heading". |
| `{% if enrollments %}` | • "if there are enrollments". |
| `{% for e in enrollments %}` | • "loop over enrollments". |
| `{{ e.course.title }}` | • "course title". |
| `{{ e.course.instructor.username }}` | • "instructor name". |
| `{% else %}` | • "if not". |
| `<p class="empty">...` | • "empty message". |
| `<a href="{% url 'lms:course_list' %}">Browse courses</a>` | • "link to course list". |
| `<h2>Upcoming Deadlines</h2>` | • "section heading". |
| `{% for l in upcoming_lessons %}` | • "loop over upcoming lessons". |
| `{{ l.deadline_at\|date:"Y-m-d H:i" }}` | • **"time format"**. `\|date` = Django filter. Output: e.g. `2026-12-24 18:37`. |

---

### 🔹 File 23: `lms/templates/lms/teacher_dashboard.html`

**🎯 File purpose:** Teacher's courses + all reminders.

```html
{% extends "lms/base.html" %}
{% block title %}Teacher — LMS{% endblock %}
{% block content %}
<h1>My Courses</h1>
{% if courses %}
<ul class="list">
  {% for c in courses %}
    <li>
      <strong>{{ c.title }}</strong> {% if not c.is_published %}<span class="badge">draft</span>{% endif %}
      — <a href="{% url 'lms:lesson_reminders' c.lessons.first.id %}">Reminders</a>
      {% if not c.lessons.first %} (no lessons yet){% endif %}
    </li>
  {% endfor %}
</ul>
{% else %}
<p class="empty">No courses yet. Create one in the admin.</p>
{% endif %}

<h2>All Reminders</h2>
{% if reminders %}
<table class="table">
  <thead><tr><th>Name</th><th>Lesson</th><th>Send at</th><th>Status</th></tr></thead>
  <tbody>
    {% for r in reminders %}
      <tr>
        <td>{{ r.name }}</td>
        <td>{{ r.lesson.title }}</td>
        <td>{{ r.send_at|date:"Y-m-d H:i" }}</td>
        <td><span class="badge badge-{{ r.status }}">{{ r.status }}</span></td>
      </tr>
    {% endfor %}
  </tbody>
</table>
{% else %}
<p class="empty">No reminders scheduled.</p>
{% endif %}
{% endblock %}
```

| Line | Explanation |
|------|-------------|
| `{% if not c.is_published %}` | • "if not published, show draft badge". |
| `{% url 'lms:lesson_reminders' c.lessons.first.id %}` | • **"link to reminders of the first lesson of this course"**. `c.lessons.first` = "first lesson". |
| `{% if not c.lessons.first %}` | • "if the course has no lessons, show message". |
| `badge badge-{{ r.status }}` | • **"dynamic CSS class"**. E.g. `badge-pending`, `badge-finished`. |

---

### 🔹 File 24: `lms/templates/lms/reminder_form.html`

**🎯 File purpose:** **Schedule form + reminders table + live stats**. The most important page of the teacher dashboard.

```html
{% extends "lms/base.html" %}
{% block title %}Reminders — {{ lesson.title }}{% endblock %}
{% block content %}
<h1>Reminders for “{{ lesson.title }}”</h1>
<p class="muted">Deadline: {{ lesson.deadline_at|date:"Y-m-d H:i" }}</p>

<h2>Schedule a new reminder</h2>
<form method="post" class="form">
  {% csrf_token %}
  {{ form.as_p }}
  <button type="submit" class="btn">Schedule</button>
</form>

<h2>Existing reminders</h2>
{% if reminders %}
<table class="table">
  <thead><tr><th>Name</th><th>Send at</th><th>Status</th><th>Stats</th></tr></thead>
  <tbody>
    {% for r in reminders %}
      <tr>
        <td>{{ r.name }}</td>
        <td>{{ r.send_at|date:"Y-m-d H:i" }}</td>
        <td><span class="badge badge-{{ r.status }}">{{ r.status }}</span></td>
        <td>
          {% with s=live_stats|default_if_none:"" %}
            {% for k, v in live_stats.items %}{% if k == r.id %}
              sent={{ v.sent|default:"0" }} / failed={{ v.failed|default:"0" }} / total={{ v.total|default:"?" }}
            {% endif %}{% endfor %}
          {% endwith %}
        </td>
      </tr>
    {% endfor %}
  </tbody>
</table>
{% else %}
<p class="empty">No reminders yet.</p>
{% endif %}
{% endblock %}
```

| Line | Explanation |
|------|-------------|
| `{% block title %}Reminders — {{ lesson.title }}{% endblock %}` | • "dynamic title". |
| `<p class="muted">Deadline: {{ lesson.deadline_at\|date:"Y-m-d H:i" }}</p>` | • "show deadline with format". |
| `<form method="post" class="form">` | • "POST form". |
| `{% csrf_token %}` | • "CSRF token". |
| `{{ form.as_p }}` | • **"form with paragraphs"**. Django builds the fields itself. |
| `{% with s=live_stats\|default_if_none:"" %}` | • **"temporary variable `s`"**. `with` = "define a variable in the template". `default_if_none` = "if None, empty string". |
| `{% for k, v in live_stats.items %}` | • "loop over dict". `k` = "key" (reminder ID), `v` = "value" (stats dict). |
| `{% if k == r.id %}` | • "if reminder ID matches the key". |
| `sent={{ v.sent\|default:"0" }}` | • **"sent value"**. `default` = "if empty, 0". |

---

### 🔹 File 25: `lms/templates/lms/course_list.html`

**🎯 File purpose:** Published course list + Enroll button.

```html
{% extends "lms/base.html" %}
{% block title %}Courses — LMS{% endblock %}
{% block content %}
<h1>Courses</h1>
{% if courses %}
<table class="table">
  <thead><tr><th>Title</th><th>Instructor</th><th></th></tr></thead>
  <tbody>
    {% for c in courses %}
      <tr>
        <td>{{ c.title }}</td>
        <td>{{ c.instructor.username }}</td>
        <td>
          {% if c.id in enrolled_ids %}
            <span class="badge badge-sent">enrolled</span>
          {% else %}
            <form method="post" action="{% url 'lms:enroll' c.id %}" class="inline">
              {% csrf_token %}
              <button type="submit" class="btn">Enroll</button>
            </form>
          {% endif %}
        </td>
      </tr>
    {% endfor %}
  </tbody>
</table>
{% else %}
<p class="empty">No published courses.</p>
{% endif %}
{% endblock %}
```

| Line | Explanation |
|------|-------------|
| `{% if c.id in enrolled_ids %}` | • **"if the user is enrolled in this course"**. `in` = "member" (in the set). |
| `{% else %}` | • "if not". |
| `<form method="post" action="{% url 'lms:enroll' c.id %}">` | • "POST form for enroll". `{% url 'lms:enroll' c.id %}` = "URL with parameter". |

---

### 🔹 File 26: `lms/templates/registration/login.html`

**🎯 File purpose:** Simple login template (Django builds the form itself).

```html
{% extends "lms/base.html" %}
{% block title %}Log in — LMS{% endblock %}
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

### 🔹 File 27: `lms/static/lms/css/lms.css`

**🎯 File purpose:** Raw CSS for styling. No Bootstrap, no Tailwind.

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
h1 { margin-top: 0; }
h2 { margin-top: 32px; }
.list { list-style: none; padding: 0; }
.list li { padding: 10px 14px; background: #fff; margin-bottom: 8px; border-radius: 6px; box-shadow: 0 1px 2px rgba(0,0,0,0.04); }
.table { width: 100%; border-collapse: collapse; background: #fff; border-radius: 8px; overflow: hidden; box-shadow: 0 1px 3px rgba(0,0,0,0.06); }
.table th, .table td { padding: 10px 14px; text-align: left; border-bottom: 1px solid #eef0f4; }
.table th { background: #f1f3f9; font-size: 0.85rem; text-transform: uppercase; color: #4a5060; }
.badge { display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 0.75rem; background: #e6f0ff; color: #1e40af; }
.badge-pending { background: #fff2cc; color: #8a6100; }
.badge-dispatched { background: #e0e7ff; color: #3730a3; }
.badge-finished, .badge-sent { background: #d4f5d5; color: #146b2c; }
.badge-failed { background: #fbd5d5; color: #7a1f1f; }
.btn { display: inline-block; padding: 6px 12px; border-radius: 6px; background: #1f2330; color: #fff; text-decoration: none; font-size: 0.9rem; border: none; cursor: pointer; }
.btn:hover { background: #363c52; }
.form { background: #fff; padding: 20px; border-radius: 8px; max-width: 560px; box-shadow: 0 1px 3px rgba(0,0,0,0.06); }
.form p { margin: 0 0 12px; }
.form input[type="text"], .form input[type="password"], .form input[type="datetime-local"], .form textarea { width: 100%; padding: 8px 10px; border: 1px solid #ccd2dd; border-radius: 6px; font: inherit; }
.empty { padding: 16px; background: #fff; border-radius: 8px; text-align: center; color: #6b7280; }
.footer { padding: 16px 24px; text-align: center; color: #6b7280; }
```

| Line | Explanation |
|------|-------------|
| `* { box-sizing: border-box; }` | • "border and padding inside width". |
| `body { display: flex; flex-direction: column; min-height: 100vh; }` | • "page stuck to the bottom". |
| `.container { flex: 1; ... }` | • "container fills remaining space". Footer sticks to bottom. |
| `.badge-pending { background: #fff2cc; ... }` | • "yellow for pending". |
| `.badge-finished { background: #d4f5d5; ... }` | • "green for finished". |
| `.badge-failed { background: #fbd5d5; ... }` | • "red for failed". |
| `.btn:hover { ... }` | • "button color on hover". |

---

### 🔹 File 28: `lms/management/commands/seed_data.py`

**🎯 File purpose:** **Demo data**. 3 users (`admin`, `teacher1`, `student1`) + 1 course + 1 lesson + 1 enrollment + 1 reminder due in 2 minutes.

**🎯 Why 2 minutes?** For testing Beat — the user waits 2 minutes for Beat to fire it automatically.

```python
"""Seed demo data: users, course, enrollment, lesson, a reminder due soon."""

from datetime import timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from accounts.models import UserProfile
from lms.models import Course, EmailReminder, Enrollment, Lesson


class Command(BaseCommand):
    help = "Seed LMS demo data."

    def handle(self, *args, **options):
        admin, _ = User.objects.get_or_create(
            username="admin", defaults={"email": "admin@lms.local", "is_superuser": True, "is_staff": True}
        )
        admin.set_password("admin1234")
        admin.save()
        UserProfile.objects.update_or_create(user=admin, defaults={"role": "admin"})

        teacher, _ = User.objects.get_or_create(
            username="teacher1", defaults={"email": "teacher1@lms.local"}
        )
        teacher.set_password("teacher1234")
        teacher.save()
        UserProfile.objects.update_or_create(user=teacher, defaults={"role": "teacher"})

        student, _ = User.objects.get_or_create(
            username="student1", defaults={"email": "student1@lms.local"}
        )
        student.set_password("student1234")
        student.save()
        UserProfile.objects.update_or_create(user=student, defaults={"role": "student"})

        course, _ = Course.objects.update_or_create(
            slug="python-basics",
            defaults={
                "title": "Python Basics",
                "description": "Intro to Python",
                "instructor": teacher,
                "is_published": True,
            },
        )

        deadline = timezone.now() + timedelta(days=7)
        lesson, _ = Lesson.objects.get_or_create(
            course=course,
            title="Lesson 1: Variables",
            defaults={"deadline_at": deadline, "is_published": True},
        )

        Enrollment.objects.get_or_create(student=student, course=course)

        EmailReminder.objects.get_or_create(
            lesson=lesson,
            name="7 days before",
            defaults={
                "send_at": timezone.now() + timedelta(minutes=2),
                "subject": "Reminder: {{lesson_title}}",
                "body_template": (
                    "Hi {{student_name}},\n\n"
                    "This is a reminder for '{{lesson_title}}' in '{{course_title}}'. "
                    "Deadline: {{deadline}}.\n\nGood luck!"
                ),
                "status": EmailReminder.Status.PENDING,
            },
        )

        self.stdout.write(
            self.style.SUCCESS(
                "Seeded. Logins: admin/admin1234, teacher1/teacher1234, student1/student1234"
            )
        )
```

| Line | Explanation |
|------|-------------|
| `from datetime import timedelta` | • `timedelta` = "time interval". For `now + 7 days`. |
| `from django.contrib.auth.models import User` | • "the `User` model". |
| `from django.core.management.base import BaseCommand` | • **"the command base class"**. Django finds files in `commands/*.py` itself. |
| `from django.utils import timezone` | • "`timezone.now()`". |
| `from accounts.models import UserProfile` | • "the `UserProfile` model". |
| `from lms.models import Course, EmailReminder, Enrollment, Lesson` | • "four models". |
| `class Command(BaseCommand):` | • **"the command class"**. `BaseCommand` = "base class". |
| `help = "Seed LMS demo data."` | • "command description". Shown via `python manage.py help seed_data`. |
| `def handle(self, *args, **options):` | • **"the main method"**. Django calls this when you run `python manage.py seed_data`. |
| `admin, _ = User.objects.get_or_create(username="admin", defaults={...})` | • "admin user". `get_or_create` = "get if exists, else create". `_` = "I don't need `created`". |
| `admin.set_password("admin1234")` | • **"set password"**. `create_user` hashes automatically, but `get_or_create` doesn't. So we `set_password` manually (which hashes). |
| `admin.save()` | • "save". |
| `UserProfile.objects.update_or_create(user=admin, defaults={"role": "admin"})` | • **"profile with role admin"**. `update_or_create` = "if exists, update; else create". |
| `teacher, _ = User.objects.get_or_create(...)` | • "teacher user". |
| `UserProfile.objects.update_or_create(user=teacher, defaults={"role": "teacher"})` | • "profile with role teacher". |
| `student, _ = User.objects.get_or_create(...)` | • "student user". |
| `UserProfile.objects.update_or_create(user=student, defaults={"role": "student"})` | • "profile with role student". |
| `course, _ = Course.objects.update_or_create(slug="python-basics", defaults={...})` | • "course Python Basics". |
| `deadline = timezone.now() + timedelta(days=7)` | • "now + 7 days". Deadline. |
| `lesson, _ = Lesson.objects.get_or_create(course=course, title="Lesson 1: Variables", defaults={"deadline_at": deadline, "is_published": True})` | • "lesson". |
| `Enrollment.objects.get_or_create(student=student, course=course)` | • "enroll the student in the course". |
| `EmailReminder.objects.get_or_create(lesson=lesson, name="7 days before", defaults={...})` | • "reminder". |
| `"send_at": timezone.now() + timedelta(minutes=2)` | • "now + 2 minutes". For testing Beat. |
| `"subject": "Reminder: {{lesson_title}}"` | • "subject with placeholder". |
| `"body_template": "Hi {{student_name}}, ..."` | • "body with placeholder". |
| `self.stdout.write(self.style.SUCCESS(...))` | • "print green message". |

---

## 🚀 Part 5: Run and Test

### Terminal 1 — Setup

```powershell
cd projects/19-lms-email-scheduler
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py makemigrations accounts lms
python manage.py migrate
python manage.py seed_data
python manage.py runserver
```

### Terminal 2 — Worker (Windows: `--pool=solo`)

```powershell
celery -A config worker -l info -Q scheduling,emailing,default --pool=solo
```

### Terminal 3 — Beat

```powershell
celery -A config beat -l info
```

### Test 1 — Role-based dashboards

**As student1** (`student1` / `student1234`):
1. Log in at `http://127.0.0.1:8000/accounts/login/`
2. **Expected:** personal dashboard with "My Courses" + "Upcoming Deadlines"
3. The **Teacher** link is **not** in the header
4. Go to `/teacher/` → **403 Forbidden**

**As teacher1** (`teacher1` / `teacher1234`):
1. Log in
2. **Expected:** dashboard + a **Teacher** link in the header
3. Go to `/teacher/` → own courses + reminders

### Test 2 — Schedule a new reminder

1. Log in as `teacher1`
2. Go to `/teacher/lessons/1/reminders/`
3. Fill the form:
   - **Name:** `1 day before`
   - **Send at:** a moment 2 minutes from now
   - **Subject:** `Soon: {{lesson_title}}`
   - **Body:** `Hi {{student_name}}, "{{lesson_title}}" starts soon.`
4. Click **Schedule**
5. **Expected:** reminder with `pending` badge

### Test 3 — Manual trigger from admin

1. Log in as `admin`
2. Go to `/admin/lms/emailreminder/`
3. Tick a **pending** reminder → Action → **"Dispatch reminder now"** → Go
4. **Expected in Worker:**

```
Task lms.tasks.dispatch_reminder[...] succeeded: 'Dispatched reminder X to 1 students'
Task lms.tasks.send_email_to_student[...] succeeded: 'Sent to student1@lms.local'
Task lms.tasks.finalize_reminder[...] succeeded: 'Reminder X finished'
```

5. The **rendered email text** is printed in the Worker terminal (with rendered subject).

### Test 4 — Check results in admin

- `/admin/lms/emailreminder/` → `status=finished`, `dispatched_at` set
- `/admin/lms/sentemail/` → one row `status=sent`

### Test 5 — Live Stats

1. Log in as `teacher1`
2. Go to `/teacher/lessons/1/reminders/`
3. Table: `sent=1 / failed=0 / total=1`

### Test 6 — Beat automatic

1. Watch the Beat terminal — every 60 seconds:

```
Scheduler: Sending due task dispatch-due-reminders-every-minute
```

### Test 7 — Idempotency

1. Manually trigger a reminder that's already finished
2. **Expected:** "Dispatched 0 reminder(s)." (only `pending` ones)

---

## ✅ Success Checklist

- [ ] `memurai-cli ping` → `PONG`
- [ ] `python manage.py migrate` without errors
- [ ] `seed_data` → 3 users, 1 course, 1 lesson, 1 reminder
- [ ] Worker with `--pool=solo`
- [ ] Beat logs every 60 seconds
- [ ] Test 1: `student1` → `/teacher/` → 403
- [ ] Test 2: `teacher1` → new reminder
- [ ] Test 3: admin action → rendered email + sent
- [ ] Test 4: `SentEmail` = sent, reminder = finished
- [ ] Test 5: live stats `sent=1 / total=1`
- [ ] Test 6: Beat automatic
- [ ] Test 7: idempotency

---

## ⚠️ Important Notes

### 1. Windows: Worker with `--pool=solo`

Default `prefork` doesn't work on Windows. Add `--pool=solo`. To stop: `Ctrl+Break` or `taskkill /F /IM celery.exe`.

### 2. Django 5.0.x + Python 3.14 = admin crash

`Django < 5.2.8` crashes on `Python 3.14`. Upgrade to `>=5.2.8`.

### 3. The DB is the source of truth, not Redis

Never gate DB writes on a Redis check. Always use `get_or_create`. `unique_together` in the DB is the real Idempotency guarantee.

### 4. Custom dashboards, not admin

Default admin is a developer tool. End-users need purpose-built dashboards with role-based access control.

### 5. EMAIL_BACKEND = console (for dev)

Email text is printed to the Worker terminal. Production → SMTP.

---

## 🧠 Summary

### What did this project teach us?

1. **Role-based dashboard** — `@role_required` + `UserProfile.role`
2. **Dynamic Scheduling** — variable `send_at`, dynamic Beat
3. **Chord** — fan-out + `finalize_reminder` callback
4. **Rate Limit (Lua)** — atomic Token Bucket
5. **Distributed Lock** — `SET NX EX`
6. **Live Stats (Redis Hash)** — `HSET` + `HINCRBY`
7. **Idempotency** — `unique_together` + `get_or_create`
8. **Personalization** — `str.replace` with placeholders
9. **DLQ with Signals** — `task_failure.connect`
10. **`acks_late`** — acknowledge after execution
11. **Routing** — `scheduling` vs `emailing` queues
12. **`select_related` / `prefetch_related`** — query optimization

---

## ⚠️ Security Note

| Setting | Current (dev) | Production requirement |
|---------|---------------|------------------------|
| `SECRET_KEY` | Hard-coded | Random secret in `.env` |
| `DEBUG` | `True` | `False` |
| Redis auth | None | Password + `bind 127.0.0.1` |
| `EMAIL_BACKEND` | `console` | SMTP (SendGrid/Mailgun) |
| Django version | 5.2.8+ | 5.2.8+ (Python 3.14) |

**Covered in Lessons 28–32 (Deployment).**

---

## ⏭ Next Lesson

**Lesson 20 — Video Transcode Queue + Chunked Upload**

File: `en/20-video-transcode-chunked-upload/README.md`

**Before the next lesson:** build Project 19 once more from scratch and **type the code yourself** (don't copy). Repetition lodges the material deeply in your mind.
