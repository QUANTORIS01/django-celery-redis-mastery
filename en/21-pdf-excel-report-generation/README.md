[🇮🇷 فارسی](/fa/21-pdf-excel-report-generation/README.md)

# Lesson 21 — PDF/Excel Report Generation

## 🎯 Goal of This Lesson

By the end of this lesson:

- You'll understand **Async File Generation** and why report generation needs it.
- You'll learn how to build **PDF with `reportlab`**, **Excel with `openpyxl`**, and **ZIP with `zipfile`**.
- You'll learn **every line of every file**, word by word, with the **purpose** of each part.
- You'll learn every Celery and Redis concept **right there** with everyday examples, from scratch.
- You'll learn all three new packages (`reportlab`, `openpyxl`, `zipfile`) **from scratch** (what? why? how?).
- You'll learn how to use **`FileResponse`** (download response) and **`ContentFile`** (in-memory file) in Django.

---

## 🧠 Part 1: What Is This Project?

### Imagine...

You own a **SaaS Analytics dashboard** (a sales data analytics platform). A sales manager at a client company wants a **weekly report**. Three things are needed:

1. **Sales report** — list of this week's orders as PDF
2. **Customers report** — list of customers and their total spend as Excel
3. **Inventory report** — list of top-selling products as PDF + Excel (one ZIP)

### What's the Problem? (And why Celery/Redis)

**1. It's slow:** Collecting 10,000 rows from the DB + rendering a PDF takes 5–15 seconds. If done inside the user's request, the browser hangs for 15 seconds. → **Celery** (background work).

**2. Live progress:** The user should see "20% (collecting data)" → "60% (rendering file)" → "90% (saving)" → "100% (ready)". → **Redis Hash + polling**.

**3. Prevent double-processing:** If the user clicks "Generate" twice, or two Workers grab the same task simultaneously, it must not be processed twice. → **Distributed Lock** (`SET NX EX`) + **atomic transition** (`filter().update()`).

**4. Cleanup:** Old reports must be auto-deleted (disk fills up). → **Beat** every hour.

**5. Idempotency:** If the task retries, no duplicate file or duplicate row. → **`unique_together` + `OneToOneField`**.

### Everyday Story

Imagine a **sales dashboard**. A sales manager wants a weekly report. **Without this system:** they wait for the server to build the PDF (15 seconds). **With this system:** they click, a new page opens, a progress bar fills, a "Download" button appears. **Like what?** Like when you send a large file on Telegram: you see a progress bar, then the file is ready.

### Job-Market Use

Any **SaaS / fintech / CRM** platform that offers **downloadable reports** uses this pattern:

- **SaaS Analytics** — weekly/monthly reports (PDF + Excel)
- **Fintech** — transaction reports, VAT, statements
- **CRM** — customer reports, pipeline summaries
- **E-commerce** — sales, inventory, refund reports
- **HR** — payroll reports, attendance summaries

**All share one pattern:** "request → async generation → file storage → download".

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

**Expected:** `PONG`. Otherwise, `Start-Service Memurai`.

### 3. Django 5.2.8 or higher

⚠️ If you're using **Python 3.14**, Django **5.0.x crashes** (`AttributeError: 'super' object has no attribute 'dicts'`). Django must be `>=5.2.8`.

### 4. Windows: Celery Worker with `--pool=solo`

⚠️ On Windows, the default worker (`prefork`) doesn't work. Use `--pool=solo`.

---

## 📦 Required Packages (and Their Purpose)

| Package | Purpose |
|---------|---------|
| `Django>=5.2.8,<5.3` | Web framework. Ready-made tools for models, views, templates, admin. |
| `celery==5.4.0` | **Task queue** library. Sends work to the background. |
| `redis>=6.1.0` | **Redis client** for Python. The interface Python uses to talk to Redis. |
| `packaging==24.2` | Small library for **version comparison** (Celery needs it). |
| `reportlab>=4.0.0` | **PDF generation**. Pure Python, no system libs. |
| `openpyxl>=3.1.2` | **Excel generation** (XLSX). With styled headers. |

---

## 📚 Package Lessons (from scratch)

### 1. `reportlab` — PDF generation

**`reportlab`** is a Python library that builds **PDF files** — with **no system libraries** (unlike `WeasyPrint`, which needs `cairo`, `pango`, etc.). That's why `reportlab` installs on **every OS** without pain.

**Main concept:** `reportlab` has two modes:
- **`canvas` (low-level):** you give `x, y` coordinates, draw text and lines. Like painting on a canvas.
- **`platypus` (high-level):** you give meaningful elements (`Paragraph`, `Table`, `Spacer`) and `reportlab` does the pagination. **For reports, this is better.**

**`platypus` components we use:**
- **`SimpleDocTemplate`** — "simple doc". Builds a PDF with standard margins.
- **`Paragraph`** — "paragraph". Text with a style.
- **`Table`** — "table". Draws data as a table.
- **`TableStyle`** — "table style". Background color, font, borders.
- **`Spacer`** — "spacer". Empty space between elements.
- **`getSampleStyleSheet()`** — "sample styles". `Title`, `Heading1`, `Normal`, etc.

```python
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer
from reportlab.lib import colors

doc = SimpleDocTemplate("output.pdf", pagesize=A4)
styles = getSampleStyleSheet()
elements = [
    Paragraph("My Report", styles["Title"]),
    Spacer(1, 12),
    Table([["A", "B"], ["1", "2"]]),
]
doc.build(elements)
```

### 2. `openpyxl` — Excel generation

**`openpyxl`** is a Python library for **reading and writing Excel files (XLSX)**. Pure Python, no need for Excel or LibreOffice.

**Main components:**
- **`Workbook`** — "workbook". An Excel file with one or more sheets.
- **`wb.active`** — "active sheet". The first sheet.
- **`ws.append(row)`** — "append row". Give it a list, adds a row.
- **`PatternFill`** — "pattern fill". Cell background.
- **`Font`** — "font". Bold, color, size.
- **`Alignment`** — "alignment". Left/center/right.
- **`wb.save(path)`** — "save". Writes the file to disk.

```python
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

wb = Workbook()
ws = wb.active
ws.append(["Name", "Age"])
ws.append(["Alice", 30])
ws["A1"].font = Font(bold=True)
ws["A1"].fill = PatternFill("solid", fgColor="000000")
wb.save("output.xlsx")
```

### 3. `zipfile` — build ZIP (Python standard library)

**`zipfile`** is a **Python standard library** (no install needed) for **ZIP files**. Bundles multiple files into one archive.

```python
import zipfile

with zipfile.ZipFile("output.zip", "w", zipfile.ZIP_DEFLATED) as zf:
    zf.write("file1.pdf", arcname="report.pdf")
    zf.write("file2.xlsx", arcname="report.xlsx")
```

**Parameters:**
- **`"w"`** — "write" mode (overwrite if exists).
- **`zipfile.ZIP_DEFLATED`** — compression algorithm (like `gzip`). `ZIP_STORED` = no compression (faster, larger).
- **`zf.write(path, arcname=...)`** — "add file". `arcname` = "name inside the ZIP".
- **`with`** — "auto-close". `zipfile` closes the file with `with`.

---

## 📁 Project Structure (and Purpose of Each File)

### Overall structure

```
21-pdf-excel-report-generation/
├── requirements.txt
├── manage.py
├── config/
│   ├── __init__.py
│   ├── celery.py
│   ├── settings.py
│   └── urls.py
├── sales/
│   ├── models.py
│   ├── admin.py
│   ├── apps.py
│   ├── management/commands/seed_sales.py
│   └── migrations/
└── reports/
    ├── models.py
    ├── admin.py
    ├── tasks.py
    ├── signals.py
    ├── apps.py
    ├── forms.py
    ├── views.py
    ├── api.py
    ├── urls.py
    ├── services/
    │   ├── redis_client.py
    │   ├── lock.py
    │   ├── progress.py
    │   └── renderer.py
    ├── templates/reports/
    │   ├── base.html
    │   ├── dashboard.html
    │   ├── create.html
    │   └── detail.html
    ├── templates/registration/
    │   └── login.html
    └── static/reports/
        └── reports.css
```

### 🎯 Purpose of each file

| File / Folder | Purpose |
|---------------|---------|
| `config/` | Project settings. Where Django and Celery read from. |
| `config/__init__.py` | Ensures **Celery loads the moment Django starts**. |
| `config/celery.py` | **Celery's brain**. Settings, Redis connection, task autodiscovery. |
| `config/settings.py` | Full settings: queues, routing, `MEDIA_ROOT`, `REPORT_CLEANUP_DAYS`, Beat. |
| `config/urls.py` | **Main URL map** + serve media. |
| **`sales/`** | **Source data** app (orders). |
| `sales/models.py` | `Order` model — the data source for reports. |
| `sales/admin.py` | Register `Order` in admin. |
| `sales/apps.py` | App settings. |
| `sales/management/commands/seed_sales.py` | **Demo data**: 200 random orders. |
| **`reports/`** | **Main app**: report request, generation, download. |
| `reports/models.py` | Two models: `ReportRequest`, `GeneratedReport`. |
| `reports/admin.py` | Register models in admin. |
| `reports/tasks.py` | **The heart of the project**: `process_report_request` + `cleanup_old_reports`. |
| `reports/signals.py` | File cleanup on delete + DLQ for errors. |
| `reports/apps.py` | `ready()` → import signals. |
| `reports/forms.py` | `ReportRequestForm` — the report request form. |
| `reports/views.py` | UI views: `dashboard`, `create`, `detail`, `download`. |
| `reports/api.py` | **API endpoint**: `api_status` for polling. |
| `reports/urls.py` | URLs of the `reports` app. |
| **`reports/services/`** | **Redis + renderer services**. |
| `reports/services/redis_client.py` | Shared Redis client. |
| `reports/services/lock.py` | **Distributed Lock** per request. |
| `reports/services/progress.py` | **Redis Hash** for live progress. |
| `reports/services/renderer.py` | **`collect` + `render` + `_render_pdf` + `_render_excel`**. |
| **`reports/templates/`** | **HTML templates**. |
| `base.html` | Base template. |
| `dashboard.html` | Request list. |
| `create.html` | Create request form. |
| `detail.html` | Progress bar + polling + download. |
| `registration/login.html` | Login form. |
| **`reports/static/`** | **Raw CSS**. |

---

## 🛠️ Part 3: Building the Project, Step by Step

### Step 1: Folder and venv

```powershell
cd projects
mkdir 21-pdf-excel-report-generation
cd 21-pdf-excel-report-generation
python -m venv .venv
.venv\Scripts\Activate.ps1
```

| Command | Explanation |
|---------|-------------|
| `cd projects` | "go inside `projects`". `cd` = Change Directory = "change folder". |
| `mkdir 21-pdf-excel-report-generation` | "create a new folder". `mkdir` = Make Directory = "make folder". |
| `cd 21-pdf-excel-report-generation` | "go inside the new folder". |
| `python -m venv .venv` | "create a virtual environment". `python` = Python. `-m` = module. `venv` = virtual environment. `.venv` = folder name. |
| `.venv\Scripts\Activate.ps1` | "activate it". From now on, every `pip install` goes into `.venv`. |

### Step 2: Create the project and apps

```powershell
django-admin startproject config .
python manage.py startapp sales
python manage.py startapp reports
```

| Command | Explanation |
|---------|-------------|
| `django-admin startproject config .` | "create a Django project named `config` in this folder". The dot (`.`) = "right here". |
| `python manage.py startapp sales` | "create a `sales` app". Handles order data. |
| `python manage.py startapp reports` | "create a `reports` app". Handles report generation. |

### Step 3: Extra folders

```powershell
mkdir sales\management
mkdir sales\management\commands
mkdir reports\services
mkdir reports\templates\reports
mkdir reports\templates\registration
mkdir reports\static\reports

type nul > sales\management\__init__.py
type nul > sales\management\commands\__init__.py
type nul > reports\services\__init__.py
type nul > reports\urls.py
type nul > reports\views.py
type nul > reports\api.py
type nul > reports\tasks.py
type nul > reports\signals.py
type nul > reports\forms.py
```

| Command | Explanation |
|---------|-------------|
| `mkdir sales\management` | "management folder". For management commands. |
| `mkdir sales\management\commands` | "commands subfolder". Each file is a command. |
| `mkdir reports\services` | "services folder". Redis + renderer logic. |
| `mkdir reports\templates\reports` | "templates folder". Inside the app. |
| `mkdir reports\templates\registration` | "registration folder". Django looks here for the default login form. |
| `mkdir reports\static\reports` | "static folder". |
| `type nul > ...\__init__.py` | "create an empty file". Python needs every folder to have an `__init__.py` to recognize it as a "package". |
| `type nul > reports\urls.py` | "create an empty `urls.py`". |

---

## 💻 Part 4: Code, Line by Line

### 🔹 File 1: `requirements.txt`

**🎯 File purpose:** List of packages the project needs. `pip install -r requirements.txt` installs them all.

```text
Django>=5.2.8,<5.3
celery==5.4.0
redis>=6.1.0
packaging==24.2
reportlab>=4.0.0
openpyxl>=3.1.2
```

| Line | Explanation |
|------|-------------|
| `Django>=5.2.8,<5.3` | • `Django` = framework name.<br> • `>=` = "greater than or equal".<br> • `5.2.8` = minimum version.<br> • `,` = "and".<br> • `<5.3` = "less than 5.3".<br> • **Why a range?** Because 5.2.8 works with Python 3.14, but 5.3 might change behavior.<br> |
| `celery==5.4.0` | • `celery` = task queue library.<br> • `==` = "exactly equal".<br> • `5.4.0` = version.<br> |
| `redis>=6.1.0` | • `redis` = Redis client.<br> • `>=` = "this or higher".<br> • **Why?** Celery (via `kombu`) requires Redis ≥ 6.1.0.<br> |
| `packaging==24.2` | • `packaging` = version comparison (Celery needs it). |
| `reportlab>=4.0.0` | • **`reportlab`** = **PDF** library. Pure Python, no system libs. |
| `openpyxl>=3.1.2` | • **`openpyxl`** = **Excel (XLSX)** library. |

---

### 🔹 File 2: `config/__init__.py`

**🎯 File purpose:** Ensures **Celery loads the moment Django starts**. Without this, Celery doesn't know where the tasks are.

```python
from .celery import app as celery_app

__all__ = ("celery_app",)
```

| Line | Explanation |
|------|-------------|
| `from .celery import app as celery_app` | • `from .celery` = "from `celery.py` in this folder". The dot (`.`) = "this folder".<br> • `import app` = "import the `app` object".<br> • `as celery_app` = "call it `celery_app`". `as` = "as".<br> |
| `__all__ = ("celery_app",)` | • `__all__` = "all" (a standard Python variable with two underscores).<br> • `= (...)` = "equals a tuple".<br> • `("celery_app",)` = "a one-element tuple".<br> • **The comma is critical!** Without it, Python thinks it's just parentheses.<br> |

**Why here?** Django, when starting, **before anything else** runs the `__init__.py` file in the `config` folder. We use this moment to turn on Celery.

---

### 🔹 File 3: `config/celery.py`

**🎯 File purpose:** **Celery's brain**. Before doing anything, Celery must know where its settings are, where its tasks are, and how to connect to Redis.

```python
"""Celery app for the Report Generation pipeline."""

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
| `import os` | • `import` = "import".<br> • `os` = Operating System.<br> • **Purpose:** access to **environment variables**.<br> |
| `from celery import Celery` | • `from` = "from". `celery` = package name.<br> • `import` = "import". `Celery` = a **class**.<br> |
| `os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")` | • `os.environ` = "the OS environment variables".<br> • `.setdefault(...)` = "set it, but don't touch it if already set".<br> • `"DJANGO_SETTINGS_MODULE"` = key.<br> • `"config.settings"` = value = "the file `config/settings.py`".<br> • **Why critical?** Celery starts **before** Django. Django isn't there yet to tell it where settings are.<br> |
| `app = Celery("config")` | • `app` = variable name.<br> • `Celery("config")` = "build a `Celery` instance, name it `"config"`".<br> |
| `app.config_from_object("django.conf:settings", namespace="CELERY")` | • `config_from_object` = "read your settings from this source".<br> • `"django.conf:settings"` = "from Django's `settings.py`".<br> • `namespace="CELERY"` = "only keys starting with `CELERY_`".<br> • **Why only `CELERY_`?** Because `settings.py` has many other settings.<br> |
| `app.autodiscover_tasks()` | • "go find the tasks yourself". Celery looks in every installed app for `tasks.py`.<br> • **Without this line:** Celery doesn't recognize tasks.<br> |
| `app.conf.broker_connection_retry_on_startup = True` | • `app.conf` = "Celery settings".<br> • `broker_connection_retry_on_startup` = "retry connecting to the broker on startup".<br> • `= True` = "enable".<br> |

> 🔍 **Concept: Broker**
>
> **Broker** = "the queue". Where tasks **wait to be executed**.
>
> **Everyday example:** a mailbox. Letters sit inside until the postman comes.
>
> **In this project:** Redis database 0 = Broker.

---

### 🔹 File 4: `config/settings.py`

**🎯 File purpose:** Full project settings. Django and Celery read from here. New parts vs previous lessons: `MEDIA_URL` and `MEDIA_ROOT` (file storage), `REPORT_CLEANUP_DAYS` (retention), `reports` queue, and Beat for cleanup.

```python
"""Django settings for Report Generation."""

from pathlib import Path

from kombu import Queue

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = "django-insecure-report-generation-dev-key"
DEBUG = True
ALLOWED_HOSTS = ["127.0.0.1", "localhost"]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "sales",
    "reports",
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

REPORT_CLEANUP_DAYS = 7

CELERY_BROKER_URL = "redis://localhost:6379/0"
CELERY_RESULT_BACKEND = "redis://localhost:6379/1"
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = TIME_ZONE
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True

CELERY_TASK_QUEUES = (
    Queue("reports"),
    Queue("default"),
)
CELERY_TASK_DEFAULT_QUEUE = "default"

CELERY_TASK_ROUTES = {
    "reports.tasks.process_report_request": {"queue": "reports"},
    "reports.tasks.cleanup_old_reports": {"queue": "default"},
}

CELERY_WORKER_PREFETCH_MULTIPLIER = 1
CELERY_TASK_TRACK_STARTED = True
CELERY_TASK_ACKS_LATE = True
CELERY_RESULT_EXPIRES = 3600

CELERY_BEAT_SCHEDULE = {
    "cleanup-old-reports-every-hour": {
        "task": "reports.tasks.cleanup_old_reports",
        "schedule": 3600.0,
    },
}
```

| Line | Explanation |
|------|-------------|
| `from pathlib import Path` | • `pathlib` = path-handling library. `Path` = Python's modern path replacement. |
| `from kombu import Queue` | • `kombu` = Celery's sub-library managing queues. `Queue` = the Queue class. |
| `BASE_DIR = ...` | • **"project root folder"**. |
| `SECRET_KEY = "..."` | • "security key". For signing session and CSRF. |
| `DEBUG = True` | • "development mode". |
| `ALLOWED_HOSTS = [...]` | • "allowed hosts". |
| `INSTALLED_APPS = [...]` | • "installed apps". Includes `sales` and `reports` (our apps). |
| `MIDDLEWARE = [...]` | • "middlewares". Layers between request and response. |
| `ROOT_URLCONF` | • "the main URL file". |
| `TEMPLATES = [...]` | • "HTML template settings". `APP_DIRS: True` = "look in each app's templates folder". |
| `WSGI_APPLICATION` | • "the WSGI entry point". |
| `DATABASES = {...}` | • "database settings". `sqlite3` = "file database". |
| `AUTH_PASSWORD_VALIDATORS = [...]` | • "password validators". |
| `LANGUAGE_CODE = "en-us"` | • "default language". |
| `TIME_ZONE = "Asia/Tehran"` | • "timezone". |
| `USE_I18N = True` | • "multi-language support". |
| `USE_TZ = True` | • "store time with timezone". |
| `STATIC_URL = "static/"` | • "URL for static files". |
| `STATIC_ROOT` | • "static collection path in production". |
| `DEFAULT_AUTO_FIELD` | • "default primary-key type". |
| `LOGIN_URL = "/accounts/login/"` | • "login page URL". |
| `LOGIN_REDIRECT_URL = "/"` | • "where to go after login". |
| `LOGOUT_REDIRECT_URL = "/accounts/login/"` | • "where to go after logout". |
| `MEDIA_URL = "/media/"` | • **"URL for media files"**. |
| `MEDIA_ROOT = BASE_DIR / "media"` | • **"physical path on disk"**. Files are stored in `media/`. |
| `REPORT_CLEANUP_DAYS = 7` | • **"report retention"**. 7 days. After 7 days, Beat deletes them. |
| `CELERY_BROKER_URL = "redis://localhost:6379/0"` | • "Broker address". Database 0. |
| `CELERY_RESULT_BACKEND = "redis://localhost:6379/1"` | • "Result Backend address". Database 1. |
| `CELERY_ACCEPT_CONTENT = ["json"]` | • "only accept JSON". |
| `CELERY_TASK_SERIALIZER = "json"` | • "tasks are wrapped in JSON". |
| `CELERY_RESULT_SERIALIZER = "json"` | • "results are stored in JSON". |
| `CELERY_TIMEZONE = TIME_ZONE` | • "same timezone as Django". |
| `CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True` | • "retry if broker unreachable at startup". |
| `CELERY_TASK_QUEUES = (...)` | • "list of queues". |
| `Queue("reports"),` | • **"reports queue"**. For `process_report_request`. |
| `Queue("default"),` | • "default queue". For `cleanup_old_reports`. |
| `CELERY_TASK_DEFAULT_QUEUE = "default"` | • "default queue". |
| `CELERY_TASK_ROUTES = {...}` | • **"routing"**. |
| `"reports.tasks.process_report_request": {"queue": "reports"}` | • "task → reports queue". |
| `"reports.tasks.cleanup_old_reports": {"queue": "default"}` | • "task → default queue". |
| `CELERY_WORKER_PREFETCH_MULTIPLIER = 1` | • "each Worker prefetches one task". |
| `CELERY_TASK_TRACK_STARTED = True` | • "track the `STARTED` state". |
| `CELERY_TASK_ACKS_LATE = True` | • **"acknowledge after execution"**. If Worker crashes, task returns. |
| `CELERY_RESULT_EXPIRES = 3600` | • "results expire after 1 hour". |
| `CELERY_BEAT_SCHEDULE = {...}` | • "Beat schedule". |
| `"cleanup-old-reports-every-hour": {...}` | • "task name". |
| `"task": "reports.tasks.cleanup_old_reports"` | • "task to run". |
| `"schedule": 3600.0` | • "every 3600 seconds = 1 hour". |

> 🔍 **Concept: `MEDIA_ROOT` and `MEDIA_URL`**
>
> **`MEDIA_ROOT`** = **physical** path on disk where uploaded/generated files are stored.
>
> **`MEDIA_URL`** = **URL** the browser uses to access them.
>
> **Everyday example:** `MEDIA_ROOT` = the warehouse (physical), `MEDIA_URL` = the address on the map.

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
    path("", include("reports.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

| Line | Explanation |
|------|-------------|
| `from django.conf import settings` | • "access to settings". |
| `from django.conf.urls.static import static` | • **"the `static` function"** for serving media in dev. |
| `from django.contrib import admin` | • "the admin panel". |
| `from django.urls import include, path` | • `path` = "define a route". `include` = "include another app's URLs". |
| `urlpatterns = [` | • "list of URL patterns". |
| `path("admin/", admin.site.urls),` | • "`/admin/` → admin panel". |
| `path("accounts/", include("django.contrib.auth.urls")),` | • "ready-made auth URLs" (login, logout). |
| `path("", include("reports.urls")),` | • "rest → from `reports/urls.py`". |
| `]` | • "close the list". |
| `if settings.DEBUG:` | • **"only in dev mode"**. |
| `urlpatterns += static(...)` | • **"add a route for media files"**. |

---

### 🔹 File 6: `sales/models.py`

**🎯 File purpose:** **Source data**. The `Order` model — sales orders that reports are built from.

```python
"""Sales domain models — used as source data for reports."""

from django.db import models
from django.utils import timezone


class Order(models.Model):
    """A customer order."""

    class Status(models.TextChoices):
        PAID = "paid", "Paid"
        PENDING = "pending", "Pending"
        REFUNDED = "refunded", "Refunded"

    customer_name = models.CharField(max_length=200)
    customer_email = models.EmailField()
    product_name = models.CharField(max_length=200)
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    total = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.PAID
    )
    created_at = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"#{self.id} {self.customer_name} — {self.product_name}"
```

| Line | Explanation |
|------|-------------|
| `from django.db import models` | • "the table tool". |
| `from django.utils import timezone` | • `timezone.now()` = "current time with timezone". |
| `class Order(models.Model):` | • "orders table". |
| `class Status(models.TextChoices):` | • "status enum". Three states: `paid`, `pending`, `refunded`. |
| `PAID = "paid", "Paid"` | • "paid". |
| `PENDING = "pending", "Pending"` | • "pending". |
| `REFUNDED = "refunded", "Refunded"` | • "refunded". |
| `customer_name = models.CharField(max_length=200)` | • "customer name". `CharField` = "text column". |
| `customer_email = models.EmailField()` | • "email". `EmailField` = "email field" (validated). |
| `product_name = models.CharField(max_length=200)` | • "product name". |
| `quantity = models.PositiveIntegerField(default=1)` | • "quantity". `PositiveIntegerField` = "positive integer". |
| `unit_price = models.DecimalField(max_digits=10, decimal_places=2)` | • "unit price". `DecimalField` = "exact decimal" (for money). `max_digits=10` = "max 10 digits". `decimal_places=2` = "2 decimals". |
| `total = models.DecimalField(max_digits=12, decimal_places=2)` | • "total". |
| `status = models.CharField(..., default=Status.PAID)` | • "status". |
| `created_at = models.DateTimeField(default=timezone.now, db_index=True)` | • "creation time". `default=timezone.now` = "default: now". `db_index=True` = **"index"** (fast range queries). |
| `class Meta: ordering = ["-created_at"]` | • "newest first". |
| `def __str__(self): return ...` | • "display". |

---

### 🔹 File 7: `sales/admin.py`

**🎯 File purpose:** Register `Order` in the admin panel (for debugging).

```python
from django.contrib import admin

from .models import Order


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "customer_name", "product_name", "quantity", "total", "status", "created_at")
    list_filter = ("status",)
    search_fields = ("customer_name", "customer_email", "product_name")
```

| Line | Explanation |
|------|-------------|
| `from django.contrib import admin` | • "the admin tool". |
| `from .models import Order` | • "the `Order` model". |
| `@admin.register(Order)` | • "register in admin". |
| `list_display = (...)` | • "table columns". |
| `list_filter = ("status",)` | • "filter". |
| `search_fields = (...)` | • "search fields". |

---

### 🔹 File 8: `sales/apps.py`

**🎯 File purpose:** Settings for the `sales` app.

```python
from django.apps import AppConfig


class SalesConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "sales"
```

| Line | Explanation |
|------|-------------|
| `from django.apps import AppConfig` | • `AppConfig` = "the app settings class". |
| `class SalesConfig(AppConfig):` | • "settings class for `sales`". |
| `default_auto_field = ...` | • "default primary-key type". |
| `name = "sales"` | • "app name". |

---

### 🔹 File 9: `sales/management/commands/seed_sales.py`

**🎯 File purpose:** **Build demo data**. 200 random orders for testing reports.

```python
"""Seed sample orders for report testing."""

import random
from datetime import timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils import timezone

from sales.models import Order

CUSTOMERS = [
    ("Alice Johnson", "alice@example.com"),
    ("Bob Smith", "bob@example.com"),
    ("Carol Davis", "carol@example.com"),
    ("David Wilson", "david@example.com"),
    ("Eva Martinez", "eva@example.com"),
    ("Frank Brown", "frank@example.com"),
    ("Grace Lee", "grace@example.com"),
    ("Henry Taylor", "henry@example.com"),
    ("Ivy Anderson", "ivy@example.com"),
    ("Jack Thomas", "jack@example.com"),
]

PRODUCTS = [
    ("Widget Pro", "49.99"),
    ("Gadget X", "99.99"),
    ("Super Tool", "149.99"),
    ("Basic Kit", "29.99"),
    ("Deluxe Bundle", "199.99"),
    ("Starter Pack", "19.99"),
    ("Pro Upgrade", "79.99"),
    ("Premium License", "299.99"),
    ("Enterprise Plan", "499.99"),
    ("Starter Plan", "9.99"),
]


class Command(BaseCommand):
    help = "Seed sample sales orders."

    def add_arguments(self, parser):
        parser.add_argument("--count", type=int, default=200)

    def handle(self, *args, **options):
        count = options["count"]
        now = timezone.now()
        created = 0

        for _ in range(count):
            customer = random.choice(CUSTOMERS)
            product = random.choice(PRODUCTS)
            qty = random.randint(1, 5)
            unit_price = Decimal(product[1])
            total = unit_price * qty
            days_ago = random.randint(0, 60)
            created_at = now - timedelta(
                days=days_ago, hours=random.randint(0, 23), minutes=random.randint(0, 59)
            )
            status = random.choices(
                ["paid", "pending", "refunded"], weights=[7, 2, 1], k=1
            )[0]

            Order.objects.create(
                customer_name=customer[0],
                customer_email=customer[1],
                product_name=product[0],
                quantity=qty,
                unit_price=unit_price,
                total=total,
                status=status,
                created_at=created_at,
            )
            created += 1

        self.stdout.write(self.style.SUCCESS(f"Seeded {created} orders."))
```

| Line | Explanation |
|------|-------------|
| `import random` | • "random". `random.choice`, `random.randint`, `random.choices`. |
| `from datetime import timedelta` | • `timedelta` = "time interval". |
| `from decimal import Decimal` | • `Decimal` = "exact decimal" (for money). |
| `from django.core.management.base import BaseCommand` | • **"the command base class"**. |
| `from django.utils import timezone` | • `timezone.now()`. |
| `from sales.models import Order` | • "the `Order` model". |
| `CUSTOMERS = [...]` | • "demo customers". |
| `PRODUCTS = [...]` | • "demo products". |
| `class Command(BaseCommand):` | • **"the command class"**. |
| `help = "..."` | • "command description". |
| `def add_arguments(self, parser):` | • "method to add CLI arguments". |
| `parser.add_argument("--count", type=int, default=200)` | • "`--count` argument". Default 200. |
| `def handle(self, *args, **options):` | • **"the main method"**. |
| `count = options["count"]` | • "value of `--count`". |
| `now = timezone.now()` | • "current time". |
| `created = 0` | • "counter". |
| `for _ in range(count):` | • "loop". `_` = "I don't need the loop variable". |
| `customer = random.choice(CUSTOMERS)` | • "a random customer". |
| `product = random.choice(PRODUCTS)` | • "a random product". |
| `qty = random.randint(1, 5)` | • "random quantity 1–5". |
| `unit_price = Decimal(product[1])` | • "unit price as `Decimal`". |
| `total = unit_price * qty` | • "total". |
| `days_ago = random.randint(0, 60)` | • "how many days ago". |
| `created_at = now - timedelta(days=..., hours=..., minutes=...)` | • "creation time". Random days/hours/minutes. |
| `status = random.choices(["paid", "pending", "refunded"], weights=[7, 2, 1], k=1)[0]` | • **"weighted choice"**. `weights=[7, 2, 1]` = "70% paid, 20% pending, 10% refunded". `k=1` = "one choice". `[0]` = "first". |
| `Order.objects.create(...)` | • "create row". |
| `created += 1` | • "counter". |
| `self.stdout.write(self.style.SUCCESS(...))` | • "print green message". |

---

### 🔹 File 10: `reports/models.py`

**🎯 File purpose:** **The heart of data**. Two models: `ReportRequest` (request) and `GeneratedReport` (generated file).

**🎯 Purpose of each model:**
- **`ReportRequest`** — the user's request: type, format, date range, status.
- **`GeneratedReport`** — the generated file: `OneToOneField` to `ReportRequest` (each request has at most one file).

```python
"""Report generation models."""

from django.contrib.auth.models import User
from django.db import models


class ReportRequest(models.Model):
    """A user's request for a report."""

    class ReportType(models.TextChoices):
        SALES = "sales", "Sales"
        CUSTOMERS = "customers", "Customers"
        INVENTORY = "inventory", "Inventory"

    class Format(models.TextChoices):
        PDF = "pdf", "PDF"
        EXCEL = "excel", "Excel"
        BOTH = "both", "PDF + Excel (ZIP)"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        PROCESSING = "processing", "Processing"
        READY = "ready", "Ready"
        FAILED = "failed", "Failed"

    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="report_requests"
    )
    report_type = models.CharField(max_length=16, choices=ReportType.choices)
    format = models.CharField(max_length=16, choices=Format.choices)
    date_from = models.DateField()
    date_to = models.DateField()
    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.PENDING
    )
    error = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Request #{self.id} ({self.report_type}, {self.format})"


class GeneratedReport(models.Model):
    """A generated report file for a completed request."""

    request = models.OneToOneField(
        ReportRequest, on_delete=models.CASCADE, related_name="report"
    )
    file = models.FileField(upload_to="reports/")
    filename = models.CharField(max_length=255)
    file_size = models.BigIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.filename} ({self.file_size} bytes)"
```

| Line / Model | Explanation |
|--------------|-------------|
| `from django.contrib.auth.models import User` | • "the `User` model". |
| `from django.db import models` | • "the table tool". |
| **`class ReportRequest(models.Model):`** | **"requests table"**. |
| `class ReportType(models.TextChoices):` | • "report type enum". Three: `sales`, `customers`, `inventory`. |
| `SALES = "sales", "Sales"` | • "sales report". |
| `CUSTOMERS = "customers", "Customers"` | • "customers report". |
| `INVENTORY = "inventory", "Inventory"` | • "inventory report". |
| `class Format(models.TextChoices):` | • "format enum". Three: `pdf`, `excel`, `both`. |
| `PDF = "pdf", "PDF"` | • "PDF". |
| `EXCEL = "excel", "Excel"` | • "Excel". |
| `BOTH = "both", "PDF + Excel (ZIP)"` | • "both, in one ZIP". |
| `class Status(models.TextChoices):` | • "status enum". Four: `pending`, `processing`, `ready`, `failed`. |
| `PENDING = "pending", "Pending"` | • "waiting". |
| `PROCESSING = "processing", "Processing"` | • "processing". |
| `READY = "ready", "Ready"` | • "ready". |
| `FAILED = "failed", "Failed"` | • "failed". |
| `user = models.ForeignKey(User, ...)` | • "owner". `ForeignKey` = "foreign key". `related_name="report_requests"` = "from the user side, `user.report_requests`". |
| `report_type = models.CharField(..., choices=ReportType.choices)` | • "report type". |
| `format = models.CharField(..., choices=Format.choices)` | • "format". |
| `date_from = models.DateField()` | • "from date". `DateField` = "date only" (no time). |
| `date_to = models.DateField()` | • "to date". |
| `status = models.CharField(..., default=Status.PENDING)` | • "status". |
| `error = models.TextField(blank=True)` | • "error text". |
| `created_at = models.DateTimeField(auto_now_add=True)` | • "creation time". |
| `finished_at = models.DateTimeField(null=True, blank=True)` | • "finish time". |
| `class Meta: ordering = ["-created_at"]` | • "newest first". |
| `def __str__(self): return ...` | • "display". |
| **`class GeneratedReport(models.Model):`** | **"generated files table"**. |
| `request = models.OneToOneField(ReportRequest, ...)` | • **"`OneToOneField`"** = "one-to-one". Each request has at most one file. `related_name="report"` = "from the request side, `request.report`". |
| `file = models.FileField(upload_to="reports/")` | • **"file"**. `FileField` = "relative path in DB, file on disk". `upload_to="reports/"` = "the `media/reports/` folder". |
| `filename = models.CharField(max_length=255)` | • "original filename". For download. |
| `file_size = models.BigIntegerField(default=0)` | • "file size (bytes)". |
| `created_at = models.DateTimeField(auto_now_add=True)` | • "creation time". |
| `def __str__(self): return ...` | • "display". |

> 🔍 **Concept: `OneToOneField`**
>
> **`OneToOneField`** = "one-to-one foreign key". Like `ForeignKey` but each row appears at most once.
>
> **Everyday example:** each **passport** belongs to one **person**. Each person has one passport.
>
> **In this project:** each `ReportRequest` has at most one `GeneratedReport`. If the task retries, the file is not built again (because `OneToOne` prevents it).

---

### 🔹 File 11: `reports/admin.py`

**🎯 File purpose:** Register models in admin.

```python
from django.contrib import admin

from .models import GeneratedReport, ReportRequest


@admin.register(ReportRequest)
class ReportRequestAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "report_type", "format", "status", "created_at", "finished_at")
    list_filter = ("status", "report_type", "format")
    search_fields = ("user__username",)


@admin.register(GeneratedReport)
class GeneratedReportAdmin(admin.ModelAdmin):
    list_display = ("id", "request", "filename", "file_size", "created_at")
    search_fields = ("filename",)
```

| Line | Explanation |
|------|-------------|
| `from django.contrib import admin` | • "the admin tool". |
| `from .models import GeneratedReport, ReportRequest` | • "two models". |
| `@admin.register(ReportRequest)` | • "register `ReportRequest`". |
| `list_display = (...)` | • "table columns". |
| `list_filter = (...)` | • "filters". |
| `search_fields = (...)` | • "search". `user__username` = "from `FK user` to `username`". |
| `@admin.register(GeneratedReport)` | • "register `GeneratedReport`". |

---

### 🔹 File 12: `reports/apps.py`

**🎯 File purpose:** **Connect signals**. When Django is ready (`ready()`), import signals so they connect.

```python
from django.apps import AppConfig


class ReportsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "reports"

    def ready(self):
        from . import signals  # noqa: F401
```

| Line | Explanation |
|------|-------------|
| `from django.apps import AppConfig` | • `AppConfig` = "the app settings class". |
| `class ReportsConfig(AppConfig):` | • "settings class for `reports`". |
| `name = "reports"` | • "app name". |
| `def ready(self):` | • **"when Django is ready, this function runs"**. |
| `from . import signals  # noqa: F401` | • **"import the signals"**. `# noqa: F401` = "linter, ignore unused import". |

---

### 🔹 File 13: `reports/signals.py`

**🎯 File purpose:** **Two signals**: (1) cleanup files on delete (2) DLQ for failed tasks.

```python
"""Cleanup files on delete + DLQ for failed tasks."""

from celery.signals import task_failure
from django.db.models.signals import post_delete
from django.dispatch import receiver

from .models import GeneratedReport


@receiver(post_delete, sender=GeneratedReport)
def delete_report_file(sender, instance, **kwargs):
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
| `from .models import GeneratedReport` | • "the `GeneratedReport` model". |
| `@receiver(post_delete, sender=GeneratedReport)` | • **"connect to the signal"**. `sender=GeneratedReport` = "for this model only". |
| `def delete_report_file(sender, instance, **kwargs):` | • "handler function". `instance` = "the deleted row". |
| `if instance.file:` | • "if it has a file". |
| `try: instance.file.delete(save=False)` | • "delete the file". `save=False` = "don't touch the row". |
| `except Exception: pass` | • "on error, ignore". |
| `@task_failure.connect` | • **"subscribe to the signal"**. |
| `def on_task_failure(...):` | • "signal parameters". `sender` = "task", `task_id` = "ID", `exception` = "error". |
| `if sender is None or exception is None: return` | • "if not enough info, return". **Guard**. |
| `from .tasks import push_failure_to_dlq` | • "import inside the function" — prevents circular import. |
| `push_failure_to_dlq(sender.name, task_id or "", exception)` | • "go to DLQ". `task_id or ""` = "if None, empty string". |

> 🔍 **Concept: Signal**
>
> **Signal** = "event". When something happens in Django, it fires a **signal**. Any code listening gets notified.
>
> **Everyday example:** a fire alarm. The alarm is a **signal**. Anyone who hears it reacts.
>
> **In this project:** with `post_delete` on `GeneratedReport`, when a row is deleted, the file is deleted too. With `task_failure`, errors go to DLQ.

---

### 🔹 File 14: `reports/forms.py`

**🎯 File purpose:** **Report request form**. The user picks report type, format, and date range from this form.

```python
"""Forms for creating report requests."""

from datetime import timedelta

from django import forms
from django.utils import timezone

from .models import ReportRequest


class ReportRequestForm(forms.ModelForm):
    class Meta:
        model = ReportRequest
        fields = ["report_type", "format", "date_from", "date_to"]
        widgets = {
            "date_from": forms.DateInput(attrs={"type": "date"}),
            "date_to": forms.DateInput(attrs={"type": "date"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        today = timezone.now().date()
        self.initial.setdefault("date_to", today)
        self.initial.setdefault("date_from", today - timedelta(days=30))

    def clean(self):
        cleaned = super().clean()
        date_from = cleaned.get("date_from")
        date_to = cleaned.get("date_to")
        if date_from and date_to and date_from > date_to:
            raise forms.ValidationError("date_from must be before date_to")
        return cleaned
```

| Line | Explanation |
|------|-------------|
| `from datetime import timedelta` | • "time interval". For "30 days ago". |
| `from django import forms` | • "the form tool". |
| `from django.utils import timezone` | • `timezone.now()`. |
| `from .models import ReportRequest` | • "the `ReportRequest` model". |
| `class ReportRequestForm(forms.ModelForm):` | • **"form from model"**. `ModelForm` = "auto-build fields from model". |
| `class Meta:` | • "form settings". |
| `model = ReportRequest` | • "which model". |
| `fields = ["report_type", "format", "date_from", "date_to"]` | • "which fields in the form". |
| `widgets = {...}` | • "field appearance". |
| `"date_from": forms.DateInput(attrs={"type": "date"})` | • "date field: `input type="date"`" (HTML5 calendar). |
| `def __init__(self, *args, **kwargs):` | • "constructor". For default values. |
| `super().__init__(*args, **kwargs)` | • "call parent constructor". |
| `today = timezone.now().date()` | • "today". `.date()` = "date only". |
| `self.initial.setdefault("date_to", today)` | • "default `date_to` = today". |
| `self.initial.setdefault("date_from", today - timedelta(days=30))` | • "default `date_from` = 30 days ago". |
| `def clean(self):` | • **"global validation"**. Runs after per-field validation. |
| `cleaned = super().clean()` | • "parent's cleaned data". |
| `date_from = cleaned.get("date_from")` | • "`date_from` value". |
| `date_to = cleaned.get("date_to")` | • "`date_to` value". |
| `if date_from and date_to and date_from > date_to:` | • "if both exist and `from` is after `to`...". |
| `raise forms.ValidationError(...)` | • "...error". |
| `return cleaned` | • "return". |

---

### 🔹 File 15: `reports/services/redis_client.py`

**🎯 File purpose:** **Shared Redis client**. All services (`lock`, `progress`) use this.

```python
"""Shared Redis client."""

import redis
from django.conf import settings


def get_redis() -> redis.Redis:
    return redis.Redis.from_url(settings.CELERY_BROKER_URL, decode_responses=True)
```

| Line | Explanation |
|------|-------------|
| `import redis` | • **"the Redis client"**. |
| `from django.conf import settings` | • "settings". |
| `def get_redis() -> redis.Redis:` | • "function returning a client". |
| `return redis.Redis.from_url(...)` | • `from_url` = "from a URL". `decode_responses=True` = "decode bytes to text". |

---

### 🔹 File 16: `reports/services/lock.py`

**🎯 File purpose:** **Distributed Lock** — prevents the same request being processed by two Workers.

```python
"""Distributed lock per report request."""

from .redis_client import get_redis


def acquire(request_id: int) -> bool:
    client = get_redis()
    return bool(
        client.set(
            f"reports:lock:{request_id}",
            "1",
            nx=True,
            ex=300,
        )
    )


def release(request_id: int) -> None:
    client = get_redis()
    client.delete(f"reports:lock:{request_id}")
```

| Line | Explanation |
|------|-------------|
| `from .redis_client import get_redis` | • "Redis connection". |
| `def acquire(request_id: int) -> bool:` | • "acquire the lock". |
| `client = get_redis()` | • "connect". |
| `return bool(client.set(...))` | • "`SET` with `NX` and `EX`" — atomic. `nx=True` = "only if not exists". `ex=300` = "TTL 300 seconds". `bool()` = "convert to `True/False`". |
| `f"reports:lock:{request_id}"` | • "key name". E.g. `reports:lock:1`. |
| `def release(request_id: int) -> None:` | • "release the lock". |
| `client.delete(...)` | • "delete the key". |

---

### 🔹 File 17: `reports/services/progress.py`

**🎯 File purpose:** **Redis Hash for live progress**. Each request has a `Hash`: `percent`, `message`, `status`.

```python
"""Redis Hash for report progress."""

from .redis_client import get_redis


def _key(request_id: int) -> str:
    return f"reports:progress:{request_id}"


def start(request_id: int) -> None:
    client = get_redis()
    client.hset(
        _key(request_id),
        mapping={"percent": 0, "message": "Starting...", "status": "processing"},
    )
    client.expire(_key(request_id), 3600)


def update(request_id: int, percent: int, message: str) -> None:
    client = get_redis()
    client.hset(
        _key(request_id),
        mapping={"percent": percent, "message": message},
    )


def finish(request_id: int) -> None:
    client = get_redis()
    client.hset(
        _key(request_id),
        mapping={"percent": 100, "message": "Done", "status": "finished"},
    )


def get(request_id: int) -> dict:
    client = get_redis()
    return client.hgetall(_key(request_id))
```

| Line | Explanation |
|------|-------------|
| `from .redis_client import get_redis` | • "Redis connection". |
| `def _key(request_id: int) -> str:` | • "key name". `_` = "internal". |
| `return f"reports:progress:{request_id}"` | • "e.g. `reports:progress:1`". |
| `def start(request_id: int) -> None:` | • "start". |
| `client.hset(_key(request_id), mapping={...})` | • **"store multiple Hash fields"**. `percent=0`, `message="Starting..."`, `status="processing"`. |
| `client.expire(_key(request_id), 3600)` | • "TTL 1 hour". |
| `def update(request_id, percent, message):` | • "update". |
| `client.hset(_key(request_id), mapping={"percent": percent, "message": message})` | • "store percent and message". |
| `def finish(request_id: int) -> None:` | • "finish". |
| `client.hset(..., mapping={"percent": 100, "message": "Done", "status": "finished"})` | • "100% and done". |
| `def get(request_id: int) -> dict:` | • "get". |
| `return client.hgetall(...)` | • **"all fields"**. Returns a dict. |

---

### 🔹 File 18: `reports/services/renderer.py`

**🎯 File purpose:** **Collect data + build the file**. Three main functions: `collect` (gather), `render` (dispatch), `_render_pdf` / `_render_excel` (implementations).

```python
"""Data collection + PDF/Excel/ZIP rendering."""

import zipfile
from datetime import datetime
from pathlib import Path

from django.conf import settings
from django.db.models import Count, Sum

from reports.models import ReportRequest
from sales.models import Order


def collect(request: ReportRequest) -> dict:
    """Collect data from the DB based on the request type."""
    orders = Order.objects.filter(
        created_at__date__gte=request.date_from,
        created_at__date__lte=request.date_to,
    )

    if request.report_type == ReportRequest.ReportType.SALES:
        return _collect_sales(orders, request)
    elif request.report_type == ReportRequest.ReportType.CUSTOMERS:
        return _collect_customers(orders, request)
    elif request.report_type == ReportRequest.ReportType.INVENTORY:
        return _collect_inventory(orders, request)
    else:
        raise ValueError(f"Unknown report type: {request.report_type}")


def _collect_sales(orders, request):
    columns = ["Date", "Customer", "Product", "Qty", "Unit Price", "Total", "Status"]
    rows = [
        [
            o.created_at.strftime("%Y-%m-%d"),
            o.customer_name,
            o.product_name,
            str(o.quantity),
            str(o.unit_price),
            str(o.total),
            o.status,
        ]
        for o in orders[:500]
    ]
    title = f"Sales Report ({request.date_from} to {request.date_to})"
    return {"title": title, "columns": columns, "rows": rows}


def _collect_customers(orders, request):
    columns = ["Customer", "Email", "Orders", "Total Spent"]
    agg = (
        orders.values("customer_name", "customer_email")
        .annotate(order_count=Count("id"), total_spent=Sum("total"))
        .order_by("-total_spent")
    )
    rows = [
        [a["customer_name"], a["customer_email"], str(a["order_count"]), str(a["total_spent"] or 0)]
        for a in agg
    ]
    title = f"Customers Report ({request.date_from} to {request.date_to})"
    return {"title": title, "columns": columns, "rows": rows}


def _collect_inventory(orders, request):
    columns = ["Product", "Units Sold", "Revenue"]
    agg = (
        orders.values("product_name")
        .annotate(units=Sum("quantity"), revenue=Sum("total"))
        .order_by("-units")
    )
    rows = [
        [a["product_name"], str(a["units"]), str(a["revenue"] or 0)]
        for a in agg
    ]
    title = f"Inventory Report ({request.date_from} to {request.date_to})"
    return {"title": title, "columns": columns, "rows": rows}


def render(request: ReportRequest, data: dict) -> tuple[str, str]:
    """Render to PDF, Excel, or ZIP (both). Returns (temp_path, filename)."""
    tmp_dir = Path(settings.MEDIA_ROOT) / "reports" / "tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    if request.format == ReportRequest.Format.PDF:
        path = tmp_dir / f"report_{request.id}.pdf"
        _render_pdf(data, str(path))
        return str(path), f"{request.report_type}_{request.id}.pdf"

    if request.format == ReportRequest.Format.EXCEL:
        path = tmp_dir / f"report_{request.id}.xlsx"
        _render_excel(data, str(path))
        return str(path), f"{request.report_type}_{request.id}.xlsx"

    if request.format == ReportRequest.Format.BOTH:
        pdf_path = tmp_dir / f"report_{request.id}.pdf"
        xlsx_path = tmp_dir / f"report_{request.id}.xlsx"
        zip_path = tmp_dir / f"report_{request.id}.zip"
        _render_pdf(data, str(pdf_path))
        _render_excel(data, str(xlsx_path))
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.write(pdf_path, arcname=f"{request.report_type}_{request.id}.pdf")
            zf.write(xlsx_path, arcname=f"{request.report_type}_{request.id}.xlsx")
        pdf_path.unlink()
        xlsx_path.unlink()
        return str(zip_path), f"{request.report_type}_{request.id}.zip"

    raise ValueError(f"Unknown format: {request.format}")


def _render_pdf(data: dict, output_path: str) -> None:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    doc = SimpleDocTemplate(output_path, pagesize=A4)
    styles = getSampleStyleSheet()
    elements = [
        Paragraph(data["title"], styles["Title"]),
        Spacer(1, 12),
    ]
    table_data = [data["columns"]] + data["rows"]
    table = Table(table_data)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f2330")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("ALIGN", (0, 0), (-1, -1), "LEFT"),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#cccccc")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ]
        )
    )
    elements.append(table)
    doc.build(elements)


def _render_excel(data: dict, output_path: str) -> None:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill

    wb = Workbook()
    ws = wb.active
    ws.title = data["title"][:31]

    ws.append(data["columns"])
    for row in data["rows"]:
        ws.append(row)

    header_fill = PatternFill("solid", fgColor="1F2330")
    header_font = Font(bold=True, color="FFFFFF")
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="left")

    for column in ws.columns:
        max_len = max(len(str(cell.value or "")) for cell in column)
        ws.column_dimensions[column[0].column_letter].width = min(max_len + 2, 50)

    wb.save(output_path)
```

| Line | Explanation |
|------|-------------|
| `import zipfile` | • "the `ZIP` library" (Python stdlib). |
| `from datetime import datetime` | • "the `datetime` class". For `strftime`. |
| `from pathlib import Path` | • "path handling". |
| `from django.conf import settings` | • "settings". |
| `from django.db.models import Count, Sum` | • **"Django aggregation functions"**. `Count` = "count", `Sum` = "sum". |
| `from reports.models import ReportRequest` | • "the `ReportRequest` model". |
| `from sales.models import Order` | • "the `Order` model". |
| **`collect`** | • "collect data". |
| `def collect(request: ReportRequest) -> dict:` | • "the collect function". |
| `orders = Order.objects.filter(created_at__date__gte=request.date_from, created_at__date__lte=request.date_to)` | • **"date range filter"**. `__date__gte` = "date part `>=`". `__lte` = "`<=`". |
| `if request.report_type == ReportRequest.ReportType.SALES:` | • "if type is `Sales`...". |
| `return _collect_sales(orders, request)` | • "...call the sales helper". |
| `elif ... CUSTOMERS:` | • "if `Customers`...". |
| `elif ... INVENTORY:` | • "if `Inventory`...". |
| `else: raise ValueError(...)` | • "if unknown, error". |
| **`_collect_sales`** | • "collect sales report". |
| `columns = [...]` | • "column names". |
| `rows = [...]` | • "rows". `for o in orders[:500]` = "first 500 only" (prevent huge PDF). |
| `o.created_at.strftime("%Y-%m-%d")` | • "date to string". `strftime` = "format time". `%Y-%m-%d` = "e.g. `2026-12-21`". |
| `title = f"..."` | • "report title". |
| `return {"title": ..., "columns": ..., "rows": ...}` | • "normalized dict". |
| **`_collect_customers`** | • "collect customers report". |
| `orders.values("customer_name", "customer_email")` | • **"`values`"** = "only these columns". |
| `.annotate(order_count=Count("id"), total_spent=Sum("total"))` | • **"`annotate`"** = "add computed columns". `Count("id")` = "order count". `Sum("total")` = "total spend". |
| `.order_by("-total_spent")` | • "sort by `total_spent` descending". |
| **`_collect_inventory`** | • "collect inventory report". |
| `orders.values("product_name")` | • "only `product_name`". |
| `.annotate(units=Sum("quantity"), revenue=Sum("total"))` | • "units sold + revenue". |
| **`render`** | • "render file". |
| `def render(request, data) -> tuple[str, str]:` | • "the render function". Returns `(temp_path, filename)`. |
| `tmp_dir = Path(settings.MEDIA_ROOT) / "reports" / "tmp"` | • "temp folder". |
| `tmp_dir.mkdir(parents=True, exist_ok=True)` | • "create if missing". |
| `if request.format == ...PDF:` | • "if PDF...". |
| `path = tmp_dir / f"report_{request.id}.pdf"` | • "output path". |
| `_render_pdf(data, str(path))` | • "render". `str(path)` = "convert to string". |
| `return str(path), f"{request.report_type}_{request.id}.pdf"` | • "return: temp path + final name". |
| `if request.format == ...EXCEL:` | • "if Excel...". |
| `_render_excel(data, str(path))` | • "render". |
| `if request.format == ...BOTH:` | • "if both...". |
| `pdf_path = ...; xlsx_path = ...; zip_path = ...` | • "three paths". |
| `_render_pdf(data, str(pdf_path))` | • "build PDF". |
| `_render_excel(data, str(xlsx_path))` | • "build Excel". |
| `with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:` | • **"build ZIP"**. `"w"` = "write". `ZIP_DEFLATED` = "compressed". `with` = "auto-close". |
| `zf.write(pdf_path, arcname=f"...")` | • "add PDF". `arcname` = "name inside ZIP". |
| `zf.write(xlsx_path, arcname=f"...")` | • "add Excel". |
| `pdf_path.unlink(); xlsx_path.unlink()` | • "delete temp files". `unlink` = "delete file". |
| `return str(zip_path), f"{request.report_type}_{request.id}.zip"` | • "return". |
| `raise ValueError(...)` | • "if unknown format, error". |
| **`_render_pdf`** | • "render PDF". |
| `from reportlab.lib import colors` | • **"import inside the function"** — prevents circular. `colors` = "colors". |
| `from reportlab.lib.pagesizes import A4` | • `A4` = "A4 paper size". |
| `from reportlab.lib.styles import getSampleStyleSheet` | • **"sample styles"**. |
| `from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle` | • **"platypus components"**: `Paragraph`, `SimpleDocTemplate`, `Spacer`, `Table`, `TableStyle`. |
| `doc = SimpleDocTemplate(output_path, pagesize=A4)` | • **"the PDF doc"**. `output_path` = "output path". |
| `styles = getSampleStyleSheet()` | • "sample styles". |
| `elements = [Paragraph(...), Spacer(1, 12)]` | • "title + spacer". `Spacer(1, 12)` = "12 units of space". |
| `table_data = [data["columns"]] + data["rows"]` | • "table data". First row = header. |
| `table = Table(table_data)` | • "build the table". |
| `table.setStyle(TableStyle([...]))` | • **"set table style"**. |
| `("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f2330"))` | • "header background". `(0, 0)` = "first cell". `(-1, 0)` = "last cell of the first row". `-1` = "last". |
| `("TEXTCOLOR", (0, 0), (-1, 0), colors.white)` | • "header text color: white". |
| `("ALIGN", (0, 0), (-1, -1), "LEFT")` | • "align: left". `(-1, -1)` = "last cell". |
| `("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold")` | • "header font: Helvetica-Bold". |
| `("FONTSIZE", (0, 0), (-1, -1), 8)` | • "font size: 8". |
| `("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#cccccc"))` | • "grid lines: 0.25 thickness, light gray". |
| `("VALIGN", (0, 0), (-1, -1), "MIDDLE")` | • "vertical align: middle". |
| `elements.append(table)` | • "add the table". |
| `doc.build(elements)` | • **"build the PDF"**. `elements` → file. |
| **`_render_excel`** | • "render Excel". |
| `from openpyxl import Workbook` | • **"the Excel workbook"**. |
| `from openpyxl.styles import Alignment, Font, PatternFill` | • **"styles"**. |
| `wb = Workbook()` | • "new workbook". |
| `ws = wb.active` | • "active sheet". |
| `ws.title = data["title"][:31]` | • "sheet name". `[:31]` = "slice to 31 chars" (Excel limit). |
| `ws.append(data["columns"])` | • "header row". `append` = "add row". |
| `for row in data["rows"]: ws.append(row)` | • "loop over rows". |
| `header_fill = PatternFill("solid", fgColor="1F2330")` | • **"pattern fill"**. `"solid"` = "solid fill". `fgColor` = "foreground color". |
| `header_font = Font(bold=True, color="FFFFFF")` | • **"font"**. `bold=True` = "bold". `color` = "white". |
| `for cell in ws[1]:` | • "for cells in row 1". `ws[1]` = "row 1". |
| `cell.fill = header_fill` | • "background color". |
| `cell.font = header_font` | • "font". |
| `cell.alignment = Alignment(horizontal="left")` | • **"alignment"**. `horizontal="left"` = "left". |
| `for column in ws.columns:` | • "loop over columns". |
| `max_len = max(len(str(cell.value or "")) for cell in column)` | • "longest cell in column". |
| `ws.column_dimensions[column[0].column_letter].width = min(max_len + 2, 50)` | • **"column width"**. `column_letter` = "column letter" (`A`, `B`, ...). `min(max_len + 2, 50)` = "capped at 50". |
| `wb.save(output_path)` | • "save". |

---

### 🔹 File 19: `reports/tasks.py`

**🎯 File purpose:** **The heart of the project**. Two tasks: `process_report_request` (generate) and `cleanup_old_reports` (cleanup).

```python
"""Celery tasks for the report pipeline."""

import logging
import os
from datetime import timedelta

from celery import shared_task
from django.conf import settings
from django.core.files.base import ContentFile
from django.utils import timezone

from .models import GeneratedReport, ReportRequest
from .services import lock, progress, renderer

logger = logging.getLogger(__name__)


@shared_task(bind=True, acks_late=True)
def process_report_request(self, request_id: int) -> str:
    """Collect data, render file, save, mark ready."""
    if not lock.acquire(request_id):
        return f"Report {request_id}: already processing"

    try:
        updated = ReportRequest.objects.filter(
            pk=request_id, status=ReportRequest.Status.PENDING
        ).update(status=ReportRequest.Status.PROCESSING)
        if not updated:
            return f"Report {request_id}: not pending"

        request = ReportRequest.objects.get(pk=request_id)
        progress.start(request_id)

        progress.update(request_id, 20, "Collecting data...")
        data = renderer.collect(request)

        progress.update(request_id, 60, "Rendering file...")
        output_path, filename = renderer.render(request, data)

        progress.update(request_id, 90, "Saving file...")
        with open(output_path, "rb") as f:
            content = ContentFile(f.read())

        try:
            os.remove(output_path)
        except OSError:
            pass

        generated = GeneratedReport(
            request=request,
            filename=filename,
            file_size=len(content),
        )
        generated.file.save(filename, content, save=True)

        request.status = ReportRequest.Status.READY
        request.finished_at = timezone.now()
        request.save(update_fields=["status", "finished_at"])

        progress.finish(request_id)
        return f"Report {request_id} ready: {filename}"

    except Exception as exc:
        ReportRequest.objects.filter(pk=request_id).update(
            status=ReportRequest.Status.FAILED,
            error=str(exc)[:500],
        )
        raise
    finally:
        lock.release(request_id)


@shared_task
def cleanup_old_reports() -> str:
    """Delete report files older than REPORT_CLEANUP_DAYS."""
    cutoff = timezone.now() - timedelta(days=settings.REPORT_CLEANUP_DAYS)
    old = GeneratedReport.objects.filter(created_at__lt=cutoff)
    count = old.count()
    for report in old:
        if report.file:
            try:
                report.file.delete(save=False)
            except Exception:
                pass
    old.delete()
    return f"Cleaned up {count} old reports"


def push_failure_to_dlq(task_name: str, task_id: str, exc: Exception) -> None:
    """Push failed tasks to the DLQ."""
    from .services.redis_client import get_redis

    try:
        client = get_redis()
        client.lpush(
            "reports:dlq",
            f"{task_name}|{task_id}|{type(exc).__name__}: {exc}",
        )
        client.ltrim("reports:dlq", 0, 499)
    except Exception:
        logger.exception("Failed to push to DLQ")
```

| Line | Explanation |
|------|-------------|
| `import logging` | • "logging tool". |
| `import os` | • "OS". `os.remove` = "delete file". |
| `from datetime import timedelta` | • "time interval". For `cleanup_old_reports`. |
| `from celery import shared_task` | • "task decorator". |
| `from django.conf import settings` | • "settings". |
| `from django.core.files.base import ContentFile` | • **"`ContentFile`"** = "in-memory file". For saving to `FileField` without disk. |
| `from django.utils import timezone` | • `timezone.now()`. |
| `from .models import GeneratedReport, ReportRequest` | • "two models". |
| `from .services import lock, progress, renderer` | • "three services". |
| `logger = logging.getLogger(__name__)` | • "logger". |
| **`process_report_request`** | • "report generation task". |
| `@shared_task(bind=True, acks_late=True)` | • "decorator". `bind=True` = "`self` for `request`". `acks_late=True` = "ack after execution". |
| `def process_report_request(self, request_id: int) -> str:` | • "the task function". |
| `if not lock.acquire(request_id): return ...` | • **"if the lock is held, return"**. Prevents double-processing. |
| `try:` | • "try". |
| `updated = ReportRequest.objects.filter(pk=request_id, status=ReportRequest.Status.PENDING).update(status=ReportRequest.Status.PROCESSING)` | • **"atomic transition"**. Only if `status` is currently `PENDING`, change to `PROCESSING`. `updated` = "rows updated". If `0`, someone else did it first. |
| `if not updated: return ...` | • **"if someone else won, return"**. |
| `request = ReportRequest.objects.get(pk=request_id)` | • "get the request". |
| `progress.start(request_id)` | • **"start progress"**. Redis Hash. |
| `progress.update(request_id, 20, "Collecting data...")` | • "20% — collecting". |
| `data = renderer.collect(request)` | • "collect data". |
| `progress.update(request_id, 60, "Rendering file...")` | • "60% — rendering". |
| `output_path, filename = renderer.render(request, data)` | • "render file". `output_path` = "temp path". `filename` = "final name". |
| `progress.update(request_id, 90, "Saving file...")` | • "90% — saving". |
| `with open(output_path, "rb") as f:` | • "open file". `"rb"` = "read binary". |
| `content = ContentFile(f.read())` | • **"in-memory file"**. `f.read()` = "full content". |
| `try: os.remove(output_path) except OSError: pass` | • "delete temp file". |
| `generated = GeneratedReport(...)` | • "build the row object". |
| `generated.file.save(filename, content, save=True)` | • **"save file to `FileField`"**. `FileField.save` writes the file + saves the row. |
| `request.status = ReportRequest.Status.READY` | • "status: ready". |
| `request.finished_at = timezone.now()` | • "finish time". |
| `request.save(update_fields=["status", "finished_at"])` | • "save. Only these two fields". |
| `progress.finish(request_id)` | • "finish progress". |
| `return f"Report {request_id} ready: {filename}"` | • "message". |
| `except Exception as exc:` | • "on error...". |
| `ReportRequest.objects.filter(pk=request_id).update(status=FAILED, error=...)` | • "...status `failed` + error text". `[:500]` = "slice to 500 chars". |
| `raise` | • "re-raise". |
| `finally: lock.release(request_id)` | • **"always release the lock"**. |
| **`cleanup_old_reports`** | • "cleanup task". |
| `@shared_task def cleanup_old_reports() -> str:` | • "the task". |
| `cutoff = timezone.now() - timedelta(days=settings.REPORT_CLEANUP_DAYS)` | • "time cutoff". Before this = old. |
| `old = GeneratedReport.objects.filter(created_at__lt=cutoff)` | • "old reports". `__lt` = "less than". |
| `count = old.count()` | • "count". |
| `for report in old:` | • "loop". |
| `if report.file: try: report.file.delete(save=False) except Exception: pass` | • "delete file". |
| `old.delete()` | • "delete rows". |
| `return f"Cleaned up {count} old reports"` | • "message". |
| **`push_failure_to_dlq`** | • "DLQ function". |
| `from .services.redis_client import get_redis` | • "import inside the function". |
| `client.lpush("reports:dlq", ...)` | • **"`LPUSH` = add to the head of a list"**. |
| `client.ltrim("reports:dlq", 0, 499)` | • "only the last 500". |

> 🔍 **Concept: `ContentFile`**
>
> **`ContentFile`** = "in-memory file". A wrapper for byte data you give to `FileField`.
>
> **Why?** When `renderer.render` builds a temp file on disk, we don't want to write it twice. We read its content into `ContentFile` (in memory), delete the temp file, and `FileField.save` writes it once.

> 🔍 **Concept: Atomic transition**
>
> **"Atomic transition"** = "only change if it's currently in the right state".
>
> **Code:** `filter(pk=..., status=PENDING).update(status=PROCESSING)`.
>
> **Why?** If two Workers call `process_report_request` at the same time, only the **first** wins the `UPDATE` (because `status` was still `PENDING`). The second gets `updated=0` and returns early. **No double-processing.**

---

### 🔹 File 20: `reports/views.py`

**🎯 File purpose:** **UI views**: `dashboard` (list), `create` (form), `detail` (progress), `download` (file).

```python
"""UI views: dashboard, create, detail, download."""

from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ReportRequestForm
from .models import GeneratedReport, ReportRequest
from .tasks import process_report_request


@login_required
def dashboard(request):
    requests = ReportRequest.objects.filter(user=request.user).select_related("report")
    return render(request, "reports/dashboard.html", {"requests": requests})


@login_required
def create(request):
    if request.method == "POST":
        form = ReportRequestForm(request.POST)
        if form.is_valid():
            report_request = form.save(commit=False)
            report_request.user = request.user
            report_request.save()
            process_report_request.delay(report_request.id)
            return redirect("reports:detail", request_id=report_request.id)
    else:
        form = ReportRequestForm()
    return render(request, "reports/create.html", {"form": form})


@login_required
def detail(request, request_id):
    report_request = get_object_or_404(
        ReportRequest, pk=request_id, user=request.user
    )
    return render(
        request,
        "reports/detail.html",
        {"report_request": report_request},
    )


@login_required
def download(request, request_id):
    report = get_object_or_404(
        GeneratedReport,
        request_id=request_id,
        request__user=request.user,
    )
    try:
        file_handle = open(report.file.path, "rb")
    except FileNotFoundError:
        raise Http404("File not found on disk")
    return FileResponse(
        file_handle,
        as_attachment=True,
        filename=report.filename,
    )
```

| Line | Explanation |
|------|-------------|
| `from django.contrib.auth.decorators import login_required` | • "the `@login_required` decorator". |
| `from django.http import FileResponse, Http404` | • **`FileResponse`** = "streaming file response". For download. • `Http404` = "404 exception". |
| `from django.shortcuts import get_object_or_404, redirect, render` | • `get_object_or_404`, `redirect`, `render`. |
| `from .forms import ReportRequestForm` | • "the form". |
| `from .models import GeneratedReport, ReportRequest` | • "two models". |
| `from .tasks import process_report_request` | • "the task". |
| **`dashboard`** | • "dashboard view". |
| `requests = ReportRequest.objects.filter(user=request.user).select_related("report")` | • "this user's requests". `select_related("report")` = "JOIN for `OneToOne`". Optimization. |
| `return render(request, "reports/dashboard.html", {"requests": requests})` | • "render". |
| **`create`** | • "create view". |
| `if request.method == "POST":` | • "if the form was submitted". |
| `form = ReportRequestForm(request.POST)` | • "build the form from the data". |
| `if form.is_valid():` | • "if valid". |
| `report_request = form.save(commit=False)` | • "don't save yet, just build the object". `commit=False` = "without saving". |
| `report_request.user = request.user` | • "set the user". Because it wasn't in the form. |
| `report_request.save()` | • "now save". |
| `process_report_request.delay(report_request.id)` | • **"send the task to the queue"**. `.delay()` = "send and return". |
| `return redirect("reports:detail", request_id=report_request.id)` | • "go to detail page". |
| `else: form = ReportRequestForm()` | • "`GET`: empty form". |
| `return render(request, "reports/create.html", {"form": form})` | • "render". |
| **`detail`** | • "detail view". |
| `report_request = get_object_or_404(ReportRequest, pk=request_id, user=request.user)` | • "get the request, only if owned". |
| `return render(...)` | • "render". |
| **`download`** | • "download view". |
| `report = get_object_or_404(GeneratedReport, request_id=request_id, request__user=request.user)` | • "get the report, only if owned". `request__user` = "from `request` to `user`". |
| `try: file_handle = open(report.file.path, "rb") except FileNotFoundError: raise Http404(...)` | • "open the file. If absent, 404". |
| `return FileResponse(file_handle, as_attachment=True, filename=report.filename)` | • **"download response"**. `as_attachment=True` = "download". `filename` = "file name". |

> 🔍 **Concept: `FileResponse`**
>
> **`FileResponse`** = "streaming file response". Django sends the file in chunks (instead of loading the whole thing into memory). Great for large files.
>
> **`as_attachment=True`** = "as attachment". The browser downloads it (not displays it).
>
> **`filename=...`** = "the filename the user sees".

---

### 🔹 File 21: `reports/api.py`

**🎯 File purpose:** **API endpoint for polling**. The browser calls this every 2 seconds to see the report status.

```python
"""JSON API for polling report status."""

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_GET

from .models import ReportRequest
from .services import progress


@login_required
@require_GET
def api_status(request, request_id: int):
    report_request = get_object_or_404(
        ReportRequest, pk=request_id, user=request.user
    )

    download_url = None
    if report_request.status == ReportRequest.Status.READY:
        download_url = f"/requests/{report_request.id}/download/"

    return JsonResponse(
        {
            "status": report_request.status,
            "progress": progress.get(report_request.id),
            "download_url": download_url,
            "error": report_request.error if report_request.status == "failed" else None,
        }
    )
```

| Line | Explanation |
|------|-------------|
| `from django.contrib.auth.decorators import login_required` | • "decorator". |
| `from django.http import JsonResponse` | • "JSON response". |
| `from django.shortcuts import get_object_or_404` | • "get or 404". |
| `from django.views.decorators.http import require_GET` | • "`require_GET` decorator". |
| `from .models import ReportRequest` | • "the model". |
| `from .services import progress` | • "the Redis progress service". |
| `@login_required @require_GET` | • "only logged-in user" + "GET only". |
| `def api_status(request, request_id: int):` | • "the view function". |
| `report_request = get_object_or_404(ReportRequest, pk=request_id, user=request.user)` | • "get the request". |
| `download_url = None` | • "default: no link". |
| `if report_request.status == ReportRequest.Status.READY:` | • "if `ready`...". |
| `download_url = f"/requests/{report_request.id}/download/"` | • "...download link". |
| `return JsonResponse({...})` | • "JSON response". `progress.get()` = "stats from Redis Hash". `error` = "if failed, error text". |

---

### 🔹 File 22: `reports/urls.py`

**🎯 File purpose:** URL map for the `reports` app with **`reports` namespace**.

```python
from django.urls import path

from . import api, views

app_name = "reports"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("requests/create/", views.create, name="create"),
    path("requests/<int:request_id>/", views.detail, name="detail"),
    path("requests/<int:request_id>/download/", views.download, name="download"),
    path("api/requests/<int:request_id>/status/", api.api_status, name="api_status"),
]
```

| Line | Explanation |
|------|-------------|
| `from django.urls import path` | • "the `path` function". |
| `from . import api, views` | • "the modules". |
| `app_name = "reports"` | • **"namespace"**. For `{% url 'reports:dashboard' %}`. |
| `path("", views.dashboard, name="dashboard")` | • "`/` → dashboard". |
| `path("requests/create/", views.create, name="create")` | • "`/requests/create/` → form". |
| `path("requests/<int:request_id>/", views.detail, name="detail")` | • "`/requests/<id>/` → detail". |
| `path("requests/<int:request_id>/download/", views.download, name="download")` | • "`/requests/<id>/download/` → download". |
| `path("api/requests/<int:request_id>/status/", api.api_status, name="api_status")` | • "`/api/requests/<id>/status/` → status API". |

---

### 🔹 File 23: `reports/templates/reports/base.html`

**🎯 File purpose:** **Base template**. Header + nav + footer.

```html
{% load static %}
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{% block title %}Reports{% endblock %}</title>
  <link rel="stylesheet" href="{% static 'reports/reports.css' %}">
</head>
<body>
  <header class="topbar">
    <a href="{% url 'reports:dashboard' %}" class="brand">Reports</a>
    <nav>
      {% if user.is_authenticated %}
        <a href="{% url 'reports:create' %}">New report</a>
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
  <footer class="footer"><small>Lesson 21 — Report Generation</small></footer>
</body>
</html>
```

| Line | Explanation |
|------|-------------|
| `{% load static %}` | • "load the static library". |
| `<!doctype html>` | • "HTML5". |
| `<html lang="en">` | • "document root". |
| `<meta charset="utf-8">` | • "UTF-8". |
| `<title>{% block title %}...{% endblock %}</title>` | • "title". `block` = "replaceable". |
| `{% static 'reports/reports.css' %}` | • "CSS path". |
| `{% url 'reports:dashboard' %}` | • "reverse URL". |
| `{% if user.is_authenticated %}` | • "if logged in". |
| `<a href="{% url 'reports:create' %}">New report</a>` | • "create link". |
| `<form method="post" action="{% url 'logout' %}">` | • "logout form". |
| `{% csrf_token %}` | • "CSRF token". |
| `{% block content %}{% endblock %}` | • "content block". |

---

### 🔹 File 24: `reports/templates/reports/dashboard.html`

**🎯 File purpose:** Show the user's request list.

```html
{% extends "reports/base.html" %}
{% block title %}My Reports{% endblock %}
{% block content %}
<h1>My Reports</h1>
<p><a href="{% url 'reports:create' %}" class="btn">+ New report</a></p>

{% if requests %}
<table class="table">
  <thead>
    <tr><th>Type</th><th>Format</th><th>Range</th><th>Status</th><th>Created</th><th></th></tr>
  </thead>
  <tbody>
    {% for r in requests %}
    <tr>
      <td>{{ r.get_report_type_display }}</td>
      <td>{{ r.get_format_display }}</td>
      <td>{{ r.date_from }} → {{ r.date_to }}</td>
      <td><span class="badge badge-{{ r.status }}">{{ r.status }}</span></td>
      <td>{{ r.created_at|date:"Y-m-d H:i" }}</td>
      <td><a href="{% url 'reports:detail' r.id %}" class="btn">View</a></td>
    </tr>
    {% endfor %}
  </tbody>
</table>
{% else %}
<p class="empty">No reports yet. Create your first one!</p>
{% endif %}
{% endblock %}
```

| Line | Explanation |
|------|-------------|
| `{% extends "reports/base.html" %}` | • "inherit". |
| `{% block content %}` | • "start content block". |
| `{% for r in requests %}` | • "loop". |
| `{{ r.get_report_type_display }}` | • **"enum display label"**. Django auto-builds `get_<field>_display`. E.g. `get_report_type_display` = `"Sales"`. |
| `{{ r.get_format_display }}` | • "format label". |
| `{{ r.date_from }} → {{ r.date_to }}` | • "date range". `→` = arrow. |
| `<span class="badge badge-{{ r.status }}">{{ r.status }}</span>` | • "badge with dynamic class". |
| `{{ r.created_at\|date:"Y-m-d H:i" }}` | • **"time format"**. `\|date` = Django filter. |
| `<a href="{% url 'reports:detail' r.id %}" class="btn">View</a>` | • "detail link". |
| `{% else %}<p class="empty">...{% endif %}` | • "if empty". |

---

### 🔹 File 25: `reports/templates/reports/create.html`

**🎯 File purpose:** Create request form.

```html
{% extends "reports/base.html" %}
{% block title %}New Report{% endblock %}
{% block content %}
<h1>Create a Report</h1>
<form method="post" class="form">
  {% csrf_token %}
  {{ form.as_p }}
  <button type="submit" class="btn">Generate</button>
</form>
{% endblock %}
```

| Line | Explanation |
|------|-------------|
| `{% csrf_token %}` | • "CSRF token". |
| `{{ form.as_p }}` | • **"form with paragraphs"**. Django builds the fields itself. |
| `<button type="submit" class="btn">Generate</button>` | • "button". |

---

### 🔹 File 26: `reports/templates/reports/detail.html`

**🎯 File purpose:** **Detail page + progress bar + polling + download**. The most important page of the project.

```html
{% extends "reports/base.html" %}
{% block title %}Report #{{ report_request.id }}{% endblock %}
{% block content %}
<h1>Report #{{ report_request.id }}</h1>
<p class="muted">
  {{ report_request.get_report_type_display }} · {{ report_request.get_format_display }} · {{ report_request.date_from }} → {{ report_request.date_to }}
</p>

<p id="status-badge"><span class="badge badge-{{ report_request.status }}">{{ report_request.status }}</span></p>

<div id="progress-block" class="progress-block" {% if report_request.status != "processing" %}style="display:none"{% endif %}>
  <p id="progress-text">Starting...</p>
  <div class="progress-bar"><div class="progress-fill" id="progress-fill"></div></div>
</div>

<div id="result-block" {% if report_request.status != "ready" %}style="display:none"{% endif %}>
  <p>✅ Your report is ready!</p>
  <a id="download-link" href="{% url 'reports:download' report_request.id %}" class="btn">Download</a>
</div>

<div id="error-block" {% if report_request.status != "failed" %}style="display:none"{% endif %}>
  <p>❌ Report generation failed.</p>
  <p id="error-text" class="muted"></p>
</div>

<script>
  const requestId = {{ report_request.id }};

  function updateUI(data) {
    const statusBadge = document.getElementById("status-badge");
    statusBadge.innerHTML = '<span class="badge badge-' + data.status + '">' + data.status + '</span>';

    const progressBlock = document.getElementById("progress-block");
    const resultBlock = document.getElementById("result-block");
    const errorBlock = document.getElementById("error-block");

    if (data.status === "ready") {
      progressBlock.style.display = "none";
      resultBlock.style.display = "block";
      errorBlock.style.display = "none";
      if (data.download_url) {
        document.getElementById("download-link").href = data.download_url;
      }
      return true;
    }

    if (data.status === "failed") {
      progressBlock.style.display = "none";
      resultBlock.style.display = "none";
      errorBlock.style.display = "block";
      if (data.error) {
        document.getElementById("error-text").textContent = data.error;
      }
      return true;
    }

    progressBlock.style.display = "block";
    resultBlock.style.display = "none";
    errorBlock.style.display = "none";

    if (data.progress && data.progress.percent) {
      const percent = parseInt(data.progress.percent);
      document.getElementById("progress-fill").style.width = percent + "%";
      document.getElementById("progress-text").textContent =
        percent + "% — " + (data.progress.message || "");
    }
    return false;
  }

  async function poll() {
    try {
      const res = await fetch("/api/requests/" + requestId + "/status/");
      const data = await res.json();
      if (updateUI(data)) return;
    } catch (e) {
      console.error(e);
    }
    setTimeout(poll, 2000);
  }

  poll();
</script>
{% endblock %}
```

| Part | Explanation |
|------|-------------|
| `{{ report_request.get_report_type_display }}` | • "report type label". |
| `<div id="progress-block" ... {% if report_request.status != "processing" %}style="display:none"{% endif %}>` | • **"progress section"**. If `status` is not `processing`, hidden. |
| `<div class="progress-bar"><div class="progress-fill" id="progress-fill"></div></div>` | • "progress bar". |
| `<div id="result-block" ...>` | • "result section". If not `ready`, hidden. |
| `<div id="error-block" ...>` | • "error section". |
| `const requestId = {{ report_request.id }};` | • "request ID in JS". |
| `function updateUI(data) { ... }` | • "`updateUI` function". Updates the UI based on `data`. |
| `if (data.status === "ready") { ... return true; }` | • "if ready, show result". `return true` = "stop polling". |
| `if (data.status === "failed") { ... return true; }` | • "if failed, show error". |
| `progressBlock.style.display = "block"` | • "show progress section". |
| `if (data.progress && data.progress.percent)` | • "if there's a percent...". |
| `const percent = parseInt(data.progress.percent)` | • "to integer". |
| `document.getElementById("progress-fill").style.width = percent + "%"` | • **"set bar width"**. |
| `document.getElementById("progress-text").textContent = ...` | • "progress text". |
| `async function poll() { ... }` | • **"the polling function"**. Called every 2 seconds. |
| `const res = await fetch("/api/requests/" + requestId + "/status/")` | • "GET to status API". |
| `const data = await res.json()` | • "JSON response". |
| `if (updateUI(data)) return;` | • "if done, stop". |
| `setTimeout(poll, 2000)` | • **"wait 2 seconds, then `poll` again"**. |
| `poll();` | • "start". |

---

### 🔹 File 27: `reports/templates/registration/login.html`

**🎯 File purpose:** Simple login template (Django builds the form).

```html
{% extends "reports/base.html" %}
{% block title %}Log in{% endblock %}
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

### 🔹 File 28: `reports/static/reports/reports.css`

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
.badge-pending { background: #fff2cc; color: #8a6100; }
.badge-processing { background: #e0e7ff; color: #3730a3; }
.badge-ready { background: #d4f5d5; color: #146b2c; }
.badge-failed { background: #fbd5d5; color: #7a1f1f; }
.btn { display: inline-block; padding: 6px 12px; border-radius: 6px; background: #1f2330; color: #fff; text-decoration: none; font-size: 0.9rem; border: none; cursor: pointer; }
.btn:hover { background: #363c52; }
.form { background: #fff; padding: 20px; border-radius: 8px; max-width: 560px; box-shadow: 0 1px 3px rgba(0,0,0,0.06); }
.form p { margin: 0 0 12px; }
.form input[type="text"], .form input[type="date"], .form input[type="password"], .form select, .form textarea { width: 100%; padding: 8px 10px; border: 1px solid #ccd2dd; border-radius: 6px; font: inherit; }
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
| `.container { flex: 1; ... }` | • "container fills remaining space". |
| `.badge-pending { background: #fff2cc; ... }` | • "yellow". |
| `.badge-processing { background: #e0e7ff; ... }` | • "blue". |
| `.badge-ready { background: #d4f5d5; ... }` | • "green". |
| `.badge-failed { background: #fbd5d5; ... }` | • "red". |
| `.progress-bar { ... }` | • "progress bar". |
| `.progress-fill { width: 0%; transition: width 0.3s ease; }` | • **"filled portion"**. `transition` = "smooth change". |

---

## 🚀 Part 5: Run and Test

### Terminal 1 — Setup

```powershell
cd projects/21-pdf-excel-report-generation
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py makemigrations sales reports
python manage.py migrate
python manage.py seed_sales --count 200
python manage.py createsuperuser
python manage.py runserver
```

### Terminal 2 — Worker (Windows: `--pool=solo`)

```powershell
celery -A config worker -l info -Q reports,default --pool=solo
```

### Terminal 3 — Beat (optional, for cleanup)

```powershell
celery -A config beat -l info
```

### Test 1 — Sales report (PDF)

1. Log in, go to `/requests/create/`
2. Pick: `Report type=Sales`, `Format=PDF`, default range
3. Click `Generate`
4. **Expected:** detail page shows progress bar `20% → 60% → 90% → 100%`
5. Worker: `Task reports.tasks.process_report_request[...] succeeded: 'Report 1 ready: sales_1.pdf'`
6. **Download** button appears

### Test 2 — Customers report (Excel)

Same flow: `Customers` + `Excel`. Worker: `Report 2 ready: customers_2.xlsx`.
Download → Excel with columns: `Customer`, `Email`, `Orders`, `Total Spent`.

### Test 3 — Inventory report (ZIP)

`Inventory` + `PDF + Excel (ZIP)`. Worker: `Report 3 ready: inventory_3.zip`.
Download → ZIP with two files (PDF + Excel).

### Test 4 — Files on disk

Check `media/reports/`: `sales_1.pdf`, `customers_2.xlsx`, `inventory_3.zip`.

### Test 5 — Admin

- `/admin/reports/reportrequest/` → `status=ready`, `finished_at` filled.
- `/admin/reports/generatedreport/` → 3 rows with `filename`.

### Test 6 — Cleanup (Beat, optional)

Wait for the hourly Beat task: `Scheduler: Sending due task cleanup-old-reports-every-hour`.
Any report older than 7 days (`REPORT_CLEANUP_DAYS`) is deleted.

---

## ✅ Success Checklist

- [ ] `memurai-cli ping` → `PONG`
- [ ] `python manage.py migrate` without errors
- [ ] `seed_sales --count 200` → 200 orders
- [ ] Worker with `--pool=solo`
- [ ] Test 1: Sales PDF → download
- [ ] Test 2: Customers Excel → download
- [ ] Test 3: Inventory ZIP → download (2 files)
- [ ] Test 4: `media/reports/` populated
- [ ] Test 5: Admin: `ready` + files
- [ ] Test 6: Beat cleanup (optional)

---

## ⚠️ Important Notes

### 1. Windows: Worker with `--pool=solo`

Default `prefork` doesn't work on Windows. Add `--pool=solo`.

### 2. Django 5.0.x + Python 3.14 = admin crash

`Django < 5.2.8` crashes on `Python 3.14`. Upgrade to `>=5.2.8`.

### 3. The DB is the source of truth, not Redis

`unique_together` in the DB is the real Idempotency guarantee. Redis is only for `lock` and `progress`.

### 4. Atomic transition

`filter(pk=..., status=PENDING).update(status=PROCESSING)` — only one worker wins. Prevents double-processing.

### 5. `ContentFile` for saving the file

`renderer.render` builds a temp file on disk. We create `ContentFile`, delete the temp file, and `FileField.save` writes it once. **Prevents double-write.**

### 6. Signal to cleanup files

`post_delete` on `GeneratedReport` deletes the file from disk. **Without the signal, files linger forever.**

---

## 🧠 Summary

### What did this project teach us?

1. **Async file generation** — the user is not blocked.
2. **Progress in Redis Hash** — `HSET` + `HINCRBY`.
3. **Atomic transition** — `filter().update()`.
4. **Distributed Lock** — `SET NX EX`.
5. **DLQ via signals** — `task_failure` → `reports:dlq`.
6. **Beat cleanup** — auto-delete old reports.
7. **`FileResponse`** — streaming download response.
8. **`ContentFile`** — in-memory file.
9. **`reportlab`** — pure-Python PDF.
10. **`openpyxl`** — XLSX with styling.
11. **`zipfile`** — bundle files into ZIP.
12. **`post_delete` signal** — file cleanup.

---

## ⚠️ Security Note

| Setting | Current (dev) | Production requirement |
|---------|---------------|------------------------|
| `SECRET_KEY` | Hard-coded | Random secret in `.env` |
| `DEBUG` | `True` | `False` |
| Redis auth | None | Password + `bind 127.0.0.1` |
| `MEDIA_ROOT` | Local disk | S3 / MinIO |
| Report access | `owner`-scoped | Signed URLs + audit log |
| Cleanup | Beat 1h, 7 days | Configurable per tenant |

**Covered in Lessons 28–32 (Deployment).**

---

## ⏭ Next Lesson

**Lesson 22 — Rate Limiting + Locks + Ad Serving**

File: `en/22-rate-limiting-locks-ad-serving/README.md`

**Before the next lesson:** build Project 21 once more from scratch and **type the code yourself** (don't copy). Repetition lodges the material deeply in your mind.
