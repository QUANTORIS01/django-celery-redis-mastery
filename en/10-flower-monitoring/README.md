[🇮🇷 فارسی](/fa/10-flower-monitoring/README.md)

# Lesson 10 — Monitoring Tasks with Flower

## 🎯 Goal

By the end of this lesson:

- You'll understand what **monitoring** is and why it's critical.
- You'll meet **Flower** — a web dashboard for live viewing of queues, Workers, and tasks.
- You'll learn how to launch Flower with **basic auth**.
- You'll meet **`celery inspect`** and **`celery control`** — CLI tools.
- You'll fully understand the code of Project 10 **line by line**.

**Prerequisite:** Read this lesson after Lesson 9.

---

## 📖 Part 1: What Is Monitoring? (with an everyday example)

### The Hospital Story

Imagine a large hospital. Hundreds of patients, dozens of doctors, several operating rooms. Now imagine **no one knows** what's going on:

- Which doctor is in surgery?
- How many patients are waiting in the ER?
- Which OR is free?
- How is yesterday's patient doing?

**This hospital would collapse in hours without monitoring.**

**A professional hospital's solution:** a **central control room** with large screens:

- Screen 1: list of doctors and their status (free, in surgery, on break)
- Screen 2: ER patients and their waiting times
- Screen 3: OR status (free, occupied, cleaning)
- Screen 4: daily stats (surgeries, average time, errors)

One glance at this room tells the hospital manager **whether everything is OK**.

### The Same Problem in Celery

Up to Lesson 9, you had only two ways to see system status:

**Way 1 — Terminal logs:** look at each Worker terminal to see what's executing. **Problem:** if you have 10 Workers, you'd look at 10 terminals. Impossible.

**Way 2 — Database:** check the `Payment`, `FailedTask`, etc. tables. **Problem:** you only see persisted data, not live system state.

### Flower — Celery's Control Room

**Flower** is that control room. A **web dashboard** showing in one page:

- **Which Workers are online?**
- **Which queues exist and how busy are they?**
- **Which tasks are running right now?**
- **Which tasks succeeded or failed?**
- **How long did each task take?**

### Why Is This Critical?

**Real scenario:** 3 AM, support calls: "Last night's reports were not generated!"

- **Without Flower:** the engineer must SSH into the server, open logs of 10 files, grep manually — could take hours.
- **With Flower:** the engineer opens Flower, sees the `reports` queue is clogged, the corresponding Worker is `offline`, and 50 tasks are stuck in `RETRY`. **Problem understood in 30 seconds.**

**This difference separates a professional team from an amateur one.**

---

## 📖 Part 2: Installing Flower

### What Is Flower?

**Flower** is a Python package separate from Celery. Its code isn't inside Celery; it's an independent package that communicates with Celery.

**Why separate?** Because the web dashboard needs a web server (Tornado) that Celery doesn't have. By separating, Celery stays lightweight and those who don't want Flower aren't forced to install it.

### Installing with pip

```bash
pip install flower
```

**Line by line:**


| Part | Meaning |
|------|---------|
| `pip` | Python package installer. |
| `install` | "Install." |
| `flower` | The package name. |


### Installing via requirements.txt

Better to add Flower to `requirements.txt` so it installs in all environments:

```text
flower==2.0.1
```

**Line by line:**


| Part | Meaning |
|------|---------|
| `flower==2.0.1` | "Flower, exactly version 2.0.1." The double equals means "this version, no other." |


**Note:** If 2.0.1 doesn't install (e.g., Python compatibility issue), use `flower>=2.0` instead — "2.0 or higher."

---

## 📖 Part 3: Launching Flower

### Simple command

```bash
celery -A config flower
```

**Line by line:**


| Part | Meaning |
|------|---------|
| `celery` | The Celery CLI. |
| `-A config` | "Find `app` in the `config` module." |
| `flower` | Sub-command: start Flower. |


Flower runs on port `5555`. Open `http://localhost:5555` in the browser.

### Custom port

```bash
celery -A config flower --port=8080
```

**Line by line:**


| Part | Meaning |
|------|---------|
| `--port=8080` | "Run on port 8080." |


### Basic auth

**Security problem:** without auth, anyone with server access can open Flower and see sensitive data.

**Solution:** Basic Auth — a simple username/password.

```bash
celery -A config flower --port=5555 --basic_auth=admin:admin123
```

**Line by line:**


| Part | Meaning |
|------|---------|
| `--basic_auth=admin:admin123` | "Enable basic auth with username `admin` and password `admin123`." The `:` separates username and password. |


### Logging into Flower with basic auth

When basic auth is on, the browser should show a **login popup** when opening `http://localhost:5555`. If it doesn't (which happens on some browsers or with some extensions), use this URL:

```text
http://admin:admin123@localhost:5555/
```

**Line by line:**


| Part | Meaning |
|------|---------|
| `admin:admin123@` | "Put username and password in the URL." The browser reads them and automatically sends the `Authorization` header. |


**Note:** In production, **never** use this — the URL is saved in browser history and server logs. This is only for dev/testing.

---

## 📖 Part 4: Flower Dashboard — What You See

### Workers Tab

First important tab. Shows a list of all Workers. For each:

- **Name:** e.g., `worker_default@DESKTOP-ABC`
- **Status:** `Online` or `Offline`
- **Concurrency:** how many tasks it can run at once
- **Active Queues:** which queues it listens to
- **Stats:** total tasks run, success, failure

**Important:** In Flower 2.x, there's **no separate "Queues" tab**. Queues are inside each Worker's details (under `Active Queues`). Click the Worker name to expand.

### Tasks Tab

Second important tab. Lists all recent executed tasks. For each:

- **Name:** full task name (e.g., `tasks.tasks.process_order`)
- **UUID:** unique task identifier
- **State:** status (`PENDING`, `STARTED`, `SUCCESS`, `FAILURE`, `RETRY`)
- **args:** arguments passed to the task
- **Worker:** which Worker executed it
- **Runtime:** how long it took

**Magical detail:** clicking a task opens full details: receive time, start time, end time, result, error (if failed), and the full execution trace.

### Broker Tab

Third tab. Shows info about the Broker connection (Redis or another):

- Broker URL
- Number of queues
- Overall stats

### Monitor Tab

Live monitoring tab. Charts updated in real time:

- Tasks per second
- Success/failure counts
- Worker load

**Use:** when something is wrong, these charts show it instantly.

---

## 📖 Part 5: `celery inspect` — Asking Workers from the CLI

### What Is inspect?

Sometimes you don't want to open a web dashboard — e.g., in an automated script, or over SSH. **`celery inspect`** is a CLI that directly asks Workers.

### `inspect active` — Running tasks

```bash
celery -A config inspect active
```

**Line by line:**


| Part | Meaning |
|------|---------|
| `inspect` | "Ask." |
| `active` | "Ask about currently running tasks." |


**Output:**

```
-> worker_default@DESKTOP: OK
    - empty -
-> worker_reports@DESKTOP: OK
    - empty -

2 nodes online.
```

Both Workers responded; no tasks running.

### `inspect stats` — Full stats

```bash
celery -A config inspect stats
```

**Line by line:**


| Part | Meaning |
|------|---------|
| `stats` | "Give me full stats." |


**Output:** a big dictionary with:

- Broker configuration
- Concurrency
- Prefetch count
- Task counts by name
- Uptime

### `inspect registered` — Registered tasks

```bash
celery -A config inspect registered
```

**Line by line:**


| Part | Meaning |
|------|---------|
| `registered` | "What tasks are registered?" |


**Output:**

```
-> worker_default@DESKTOP: OK
    * tasks.tasks.generate_report
    * tasks.tasks.process_order
    * tasks.tasks.send_email
-> worker_reports@DESKTOP: OK
    * tasks.tasks.generate_report
    * tasks.tasks.process_order
    * tasks.tasks.send_email
```

**Important:** each Worker knows **all** tasks but only executes those routed to its queue.

---

## 📖 Part 6: `celery control` — Sending Commands to Workers

### What Is control?

`celery inspect` **asks**. `celery control` **commands**.

### `control shutdown` — Shut down all

```bash
celery -A config control shutdown
```

**Line by line:**


| Part | Meaning |
|------|---------|
| `control` | "Send a command." |
| `shutdown` | "Shut down all Workers." |


**Note on Windows:** you may get `No nodes replied within time constraint`. **This is normal** — on Windows with `solo` pool, the broadcast reply doesn't come back in time. **But the command does reach** — in Worker logs:

```
Got shutdown from remote
```

### `control rate_limit` — Rate limit

```bash
celery -A config control rate_limit tasks.tasks.process_order 10/m
```

**Line by line:**


| Part | Meaning |
|------|---------|
| `rate_limit` | "Limit the rate." |
| `tasks.tasks.process_order` | "For this task." |
| `10/m` | "At most 10 per minute." |


---

## 🧪 Part 7: Project 10 Code, Line by Line

### Before Starting

> **This is the heart of the lesson.** Every line explained in detail. Even if you've never written Python, you should understand why each line is there.

---

### 🔹 `requirements.txt` — Package list

```text
Django==5.0.6
celery==5.4.0
redis>=6.1.0
packaging==24.2
flower==2.0.1
```

**Line by line:**


| Line | Meaning |
|------|---------|
| `Django==5.0.6` | "Django, exactly 5.0.6." |
| `celery==5.4.0` | "Celery, exactly 5.4.0." |
| `redis>=6.1.0` | "Redis client, at least 6.1.0." |
| `packaging==24.2` | "Helper for version comparison." |
| **`flower==2.0.1`** | **"Flower, exactly 2.0.1."** The dashboard package. **This is the new line in this project.** |


**Reminder from earlier lessons:** this file is a **shopping list**. `pip install -r requirements.txt` reads it and installs everything. Intentional repetition — this appeared in Lessons 3–9.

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

**What does this file do?**
**Celery's brain.** Without it, Celery doesn't know where settings are, where tasks are, or how to connect to the Broker.

**Line by line:**


| Line | Meaning |
|------|---------|
| `import os` | "Bring the `os` module." `os` = Operating System. Its job: access **environment variables**. **Analogy:** a notebook any program can read. |
| `from celery import Celery` | "From `celery`, bring only `Celery`." This class is our system's template. |
| `os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")` | **The most critical line.** Tells Python: "If nobody said where Django settings are, use `config.settings`." **Why?** Celery starts **before** Django and doesn't know where settings are. `setdefault` = "if already set, don't touch." **Analogy:** giving the driver the address before going to the party. |
| `app = Celery("config")` | "Create a Celery instance, name it `app`." `"config"` is just a name. |
| `app.config_from_object("django.conf:settings", namespace="CELERY")` | "Read settings from Django, only keys starting with `CELERY_`." **Analogy:** an employee who only opens letters with a specific stamp. |
| `app.autodiscover_tasks()` | "Scan all installed apps, find `tasks.py`, register." **Without this, Celery doesn't know your tasks.** |
| `app.conf.broker_connection_retry_on_startup = True` | "If Worker can't reach Redis at startup, retry." |


**Intentional repetition from Lessons 3–9:** this file is identical in all projects.

---

### 🔹 `config/__init__.py` — The switch that turns Celery on

```python
from .celery import app as celery_app

__all__ = ("celery_app",)
```

**What does this file do?**
**Guarantees Celery loads the moment Django starts.** Without it, Celery never loads.

**Line by line:**


| Line | Meaning |
|------|---------|
| `from .celery import app as celery_app` | "From `celery.py` in this package, import `app`, rename to `celery_app`." The dot (`.`) = "this package." `as` = "rename." |
| `__all__ = ("celery_app",)` | Standard Python variable. **"Django runs this at startup so Celery loads."** Without it, Celery never loads. |


**Why here?** Django is a building. When it lights up, `__init__.py` in `config/` runs **before anything else**. We use this moment to load Celery.

---

### 🔹 `config/settings.py` — Celery and queue settings

**Change 1:** add `"tasks",` to `INSTALLED_APPS`.


| Line | Meaning |
|------|---------|
| `"tasks",` | "Django, we have a new app `tasks`. Activate it." Without it, Django doesn't know the app and Celery can't find `tasks.py`. |


**Change 2:** at the end:

```python
# ===== Celery Base =====
CELERY_BROKER_URL = "redis://localhost:6379/0"
CELERY_RESULT_BACKEND = "redis://localhost:6379/1"
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = "Asia/Tehran"
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True

# ===== Queues =====
from kombu import Queue

CELERY_TASK_QUEUES = (
    Queue("default"),
    Queue("reports"),
)
CELERY_TASK_DEFAULT_QUEUE = "default"

# ===== Task Routing =====
CELERY_TASK_ROUTES = {
    "tasks.tasks.process_order": {"queue": "default"},
    "tasks.tasks.send_email": {"queue": "default"},
    "tasks.tasks.generate_report": {"queue": "reports"},
}

# ===== Reliability =====
CELERY_WORKER_PREFETCH_MULTIPLIER = 1
CELERY_TASK_TRACK_STARTED = True
CELERY_RESULT_EXPIRES = 3600

# ===== Flower =====
FLOWER_BASIC_AUTH = "admin:admin123"
```

**Line by line:**


| Line | Meaning |
|------|---------|
| `CELERY_BROKER_URL = "redis://localhost:6379/0"` | "Queue: Redis, port 6379, DB 0." Redis has 16 DBs. DB 0 for queue. |
| `CELERY_RESULT_BACKEND = "redis://localhost:6379/1"` | "Results: same Redis, DB 1." Separate from queue. |
| `CELERY_ACCEPT_CONTENT = ["json"]` | "Accept only JSON." Safe, unlike pickle. **Security layer.** |
| `CELERY_TASK_SERIALIZER = "json"` | "Tasks as JSON." |
| `CELERY_RESULT_SERIALIZER = "json"` | "Results as JSON." |
| `CELERY_TIMEZONE = "Asia/Tehran"` | "Timezone: Tehran." |
| `CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True` | "Retry at startup." |
| `from kombu import Queue` | "Bring `Queue` from `kombu`." Needed for declaring queues. |
| **`CELERY_TASK_QUEUES = (`** | **"Declare queues."** |
| `Queue("default"),` | "`default` queue for regular tasks." |
| `Queue("reports"),` | "`reports` queue for reports." |
| `)` | End tuple. |
| `CELERY_TASK_DEFAULT_QUEUE = "default"` | "If no queue specified, use `default`." |
| **`CELERY_TASK_ROUTES = {`** | **"Routing notebook."** |
| `"tasks.tasks.process_order": {"queue": "default"},` | "`process_order` → `default`." |
| `"tasks.tasks.send_email": {"queue": "default"},` | "`send_email` → `default`." |
| `"tasks.tasks.generate_report": {"queue": "reports"},` | "`generate_report` → `reports`." **Slow task, gets its own queue.** |
| `}` | End dict. |
| `CELERY_WORKER_PREFETCH_MULTIPLIER = 1` | "One task at a time per Worker." |
| `CELERY_TASK_TRACK_STARTED = True` | "Enable `STARTED` state." |
| `CELERY_RESULT_EXPIRES = 3600` | "Results expire after 1 hour." |
| `FLOWER_BASIC_AUTH = "admin:admin123"` | "Flower credentials: `admin` / `admin123`." **In production: strong password + HTTPS.** |


**Intentional repetition from Lessons 8 and 9:** queues, routes, prefetch — all covered before. Repetition for retention.

---

### 🔹 `config/urls.py` — Main routes

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("tasks/", include("tasks.urls")),
]
```

**Line by line:**


| Line | Meaning |
|------|---------|
| `from django.contrib import admin` | "Admin panel." |
| `from django.urls import path, include` | "`path` for routes, `include` for another app's URLs." |
| `path("admin/", admin.site.urls)` | "`/admin/` → admin." |
| `path("tasks/", include("tasks.urls"))` | "`/tasks/` → `tasks/urls.py`." |


---

### 🔹 `tasks/apps.py`

```python
from django.apps import AppConfig


class TasksConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "tasks"
```

**Line by line:**


| Line | Meaning |
|------|---------|
| `from django.apps import AppConfig` | "Base app config." |
| `class TasksConfig(AppConfig):` | "Config class for `tasks`." `(AppConfig)` = "inherits from AppConfig." |
| `default_auto_field = "django.db.models.BigAutoField"` | "Default PK: auto big integer." |
| `name = "tasks"` | "App name." Must match folder name. |


**Note:** in this project, `apps.py` is simple — no `ready()` or signal handler (unlike Lesson 9's DLQ). **Each project only has what it needs.**

---

### 🔹 `tasks/tasks.py` — Three tasks

```python
import random
import time

from celery import shared_task


@shared_task(bind=True, autoretry_for=(Exception,), max_retries=2, retry_backoff=True)
def process_order(self, order_id):
    print(f"[ORDER] Processing order #{order_id}...")
    time.sleep(2)
    if random.random() < 0.2:
        raise Exception(f"Order #{order_id} failed: payment gateway timeout")
    print(f"[ORDER] Order #{order_id} completed.")
    return {"order_id": order_id, "status": "completed"}


@shared_task(bind=True, autoretry_for=(Exception,), max_retries=2, retry_backoff=True)
def send_email(self, email):
    print(f"[EMAIL] Sending email to {email}...")
    time.sleep(1)
    print(f"[EMAIL] Email sent to {email}.")
    return {"email": email, "status": "sent"}


@shared_task(bind=True, autoretry_for=(Exception,), max_retries=2, retry_backoff=True)
def generate_report(self, report_type):
    print(f"[REPORT] Generating {report_type} report...")
    time.sleep(3)
    print(f"[REPORT] {report_type} report generated.")
    return {"report_type": report_type, "status": "generated"}
```

**What does this file do?**
Three **tasks**:

- **`process_order`:** process an order (2s, 20% failure)
- **`send_email`:** send an email (1s)
- **`generate_report`:** generate a report (3s)

**Line by line (imports):**


| Line | Meaning |
|------|---------|
| `import random` | "Random number generator." `random.random()` returns 0–1. |
| `import time` | "Time helper." `time.sleep(2)` = "wait 2s." |
| `from celery import shared_task` | "Bring `shared_task` from `celery`." Decorator that turns a function into a **Celery task**. |


**Task `process_order`:**


| Line | Meaning |
|------|---------|
| `@shared_task(bind=True, autoretry_for=(Exception,), max_retries=2, retry_backoff=True)` | **Task decorator.** Params: <br>• `bind=True` = "first param is `self`." <br>• `autoretry_for=(Exception,)` = "retry on any exception." The trailing comma is required. <br>• `max_retries=2` = "max 2 retries." <br>• `retry_backoff=True` = "delays between retries." |
| `def process_order(self, order_id):` | "Define `process_order`." `self` because of `bind=True`. |
| `print(f"[ORDER] Processing order #{order_id}...")` | "Print: `[ORDER] Processing order #1234...`." `f"..."` = f-string. |
| `time.sleep(2)` | "Wait 2s (simulate)." |
| `if random.random() < 0.2:` | "20% of the time." |
| `raise Exception(f"...")` | "Raise an error." Triggers retry. |
| `print(f"...completed.")` | "Print success." |
| `return {"order_id": ..., "status": "completed"}` | "Return result." |


**Tasks `send_email` and `generate_report`:** same pattern. `send_email` waits 1s, `generate_report` waits 3s (slowest).

**Intentional repetition from Lessons 4, 5, 9:** `@shared_task`, `bind=True`, `autoretry_for`, `max_retries`, `retry_backoff` — all covered before.

---

### 🔹 `tasks/views.py` — Views

```python
import random

from django.http import JsonResponse
from django.shortcuts import render, redirect

from .tasks import process_order, send_email, generate_report


def random_order_id():
    return random.randint(1000, 9999)


def dashboard(request):
    if request.method == "POST":
        action = request.POST.get("action")

        if action == "order":
            order_id = random_order_id()
            process_order.delay(order_id)
        elif action == "email":
            send_email.delay("customer@example.com")
        elif action == "report":
            generate_report.delay("daily")
        elif action == "bulk":
            for i in range(10):
                process_order.delay(random_order_id())

        return redirect("dashboard")

    return render(request, "tasks/dashboard.html")


def health(request):
    return JsonResponse({"status": "ok"})
```

**Line by line (imports):**


| Line | Meaning |
|------|---------|
| `import random` | "Random." `random.randint(1000, 9999)` = random int. |
| `from django.http import JsonResponse` | "`JsonResponse` for JSON responses." |
| `from django.shortcuts import render, redirect` | "`render` = show template; `redirect` = move to another page." |
| `from .tasks import process_order, send_email, generate_report` | "Three tasks from `tasks.py` in this folder." The dot (`.`) = "this folder." |


**Helper `random_order_id`:**


| Line | Meaning |
|------|---------|
| `def random_order_id():` | "Define a function `random_order_id` with no inputs." |
| `return random.randint(1000, 9999)` | "Return a random int between 1000 and 9999." |


**View `dashboard`:**


| Line | Meaning |
|------|---------|
| `def dashboard(request):` | "Dashboard view." |
| `if request.method == "POST":` | "If user submitted form." |
| `action = request.POST.get("action")` | "Read `action` field: which button." |
| `if action == "order":` | "If `order` button..." |
| `order_id = random_order_id()` | "Get a random order number." |
| `process_order.delay(order_id)` | **"Enqueue `process_order`."** `.delay()` returns immediately. |
| `elif action == "email":` | "Else if `email`..." |
| `send_email.delay("customer@example.com")` | "Enqueue `send_email`." |
| `elif action == "report":` | "Else if `report`..." |
| `generate_report.delay("daily")` | "Enqueue `generate_report`." |
| `elif action == "bulk":` | "Else if `bulk`..." |
| `for i in range(10):` | "Loop 10 times." |
| `process_order.delay(random_order_id())` | "Enqueue `process_order` each time." |
| `return redirect("dashboard")` | "Redirect to dashboard." |
| `return render(request, "tasks/dashboard.html")` | "On GET, show dashboard." |


**View `health`:** returns `{"status": "ok"}` JSON — for health checks by Flower or any monitoring tool.

**Intentional repetition from Lessons 3–9:** `if request.method == "POST"`, `.delay()`, `redirect`, `render` — all covered before.

---

### 🔹 `tasks/urls.py`

```python
from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("health/", views.health, name="health"),
]
```

**Line by line:**


| Line | Meaning |
|------|---------|
| `from django.urls import path` | "`path` function." |
| `from . import views` | "Views module." |
| `urlpatterns = [` | "List of routes. The name matters." |
| `path("", views.dashboard, name="dashboard")` | "`/tasks/` → dashboard." |
| `path("health/", views.health, name="health")` | "`/tasks/health/` → health." |
| `]` | End list. |


---

### 🔹 `templates/tasks/dashboard.html`

```html
<!DOCTYPE html>
<html>
<head>
  <title>Task Dashboard</title>
  <style>
    body { font-family: sans-serif; max-width: 700px; margin: 50px auto; padding: 20px; }
    .card { background: #f5f5f5; padding: 20px; border-radius: 8px; margin: 15px 0; }
    button { padding: 12px 24px; background: #0066cc; color: white; border: none; border-radius: 4px; cursor: pointer; margin: 5px; font-size: 1em; }
    button:hover { background: #0055aa; }
    .info { background: #e7f3ff; padding: 15px; border-radius: 8px; margin-top: 30px; }
    code { background: #f0f0f0; padding: 2px 6px; border-radius: 3px; }
  </style>
</head>
<body>
  <h1>📋 Task Dashboard</h1>
  <p>Click a button to trigger a task. Then open Flower to see it live.</p>

  <div class="card">
    <h2>Trigger Tasks</h2>
    <form method="post">
      {% csrf_token %}
      <button name="action" value="order" type="submit">🛒 Process Order</button>
      <button name="action" value="email" type="submit">📧 Send Email</button>
      <button name="action" value="report" type="submit">📊 Generate Report</button>
      <button name="action" value="bulk" type="submit">🔥 Bulk 10 Orders</button>
    </form>
  </div>

  <div class="info">
    <h3>🔍 Open Flower</h3>
    <p>Flower dashboard: <a href="http://localhost:5555" target="_blank">http://localhost:5555</a></p>
    <p>Username: <code>admin</code> &nbsp; Password: <code>admin123</code></p>
    <p>In Flower, you can see queues, workers, and tasks in real time.</p>
  </div>
</body>
</html>
```

**Line by line:**


| Line | Meaning |
|------|---------|
| `<!DOCTYPE html>` | "HTML5 declaration." |
| `<html>` | "Root of the document." |
| `<head><title>Task Dashboard</title></head>` | "Head section. `<title>` sets the browser tab text." |
| `<style>...</style>` | "Internal CSS for appearance." |
| `body { font-family: sans-serif; max-width: 700px; margin: 50px auto; padding: 20px; }` | "Simple font, max 700px, centered, 20px padding." |
| `.card { background: #f5f5f5; padding: 20px; border-radius: 8px; }` | "Card style: light gray, rounded." |
| `button { ... }` | "Button: blue background, white text, rounded." |
| `button:hover { background: #0055aa; }` | "Hover: darker blue." |
| `<h1>📋 Task Dashboard</h1>` | "Large heading." |
| `<p>Click a button...</p>` | "Description paragraph." |
| `<div class="card">` | "A card div." |
| `<h2>Trigger Tasks</h2>` | "Subtitle." |
| `<form method="post">` | "POST form." |
| `{% csrf_token %}` | **"CSRF token."** Without it, Django rejects POST (403). |
| `<button name="action" value="order" type="submit">🛒 Process Order</button>` | "Click sends `action=order`." |
| `<button name="action" value="email" ...>` | "email button." |
| `<button name="action" value="report" ...>` | "report button." |
| `<button name="action" value="bulk" ...>` | "bulk button." |
| `</form>` | "End form." |
| `</div>` | "End card." |
| `<div class="info">` | "Info card." |
| `<h3>🔍 Open Flower</h3>` | "Subtitle." |
| `<a href="http://localhost:5555" target="_blank">...</a>` | "Link opens in new tab. `target="_blank"` = new tab." |
| `<p>Username: <code>admin</code> ...</p>` | "Show credentials. `<code>` = monospace. `&nbsp;` = non-breaking space." |
| `</div>`, `</body>`, `</html>` | "Close all." |


**Intentional repetition:** `{% csrf_token %}`, `<form method="post">`, `<style>` — all covered in Lessons 3–9.

---

## 🚀 Part 8: Running and Testing

### Five terminals

**Terminal 1 — Setup:**
```powershell
cd projects/10-flower-monitoring
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
```

**Terminal 2 — Django:**
```powershell
python manage.py runserver
```

**Terminal 3 — Worker `default`:**
```powershell
celery -A config worker -Q default --loglevel=info --pool=solo -n worker_default@%h
```

**Terminal 4 — Worker `reports`:**
```powershell
celery -A config worker -Q reports --loglevel=info --pool=solo -n worker_reports@%h
```

**Terminal 5 — Flower:**
```powershell
celery -A config flower --port=5555 --basic_auth=admin:admin123
```

---

## ✅ Part 9: Success Checklist

- [ ] `memurai-cli ping` → `PONG`
- [ ] Five terminals running
- [ ] Flower up at `http://localhost:5555`
- [ ] Logged in via `http://admin:admin123@localhost:5555/`
- [ ] **Workers** tab shows both Workers online
- [ ] Each Worker's details show its **Active Queues**
- [ ] Clicking **Bulk 10 Orders** → 10 tasks appear in the **Tasks** tab
- [ ] Clicking a task → full details displayed
- [ ] `celery inspect stats` returns Worker stats
- [ ] `celery control shutdown` shuts down Workers (even if the message says `No nodes replied`)

---

## 🧪 Part 10: Troubleshooting

### Issue 1: `Access denied` in browser

**Cause:** browser doesn't show basic auth popup.

**Fix:** use `http://admin:admin123@localhost:5555/` (credentials in URL).

### Issue 2: No "Queues" tab

**Cause:** in Flower 2.x, there's no separate Queues tab.

**Fix:** see queues in **Workers** tab → click Worker name → `Active Queues`.

### Issue 3: `No nodes replied within time constraint` on shutdown

**Cause:** on Windows with `solo` pool, broadcast reply doesn't come back in time.

**Fix:** ignore the message. The command **does reach** — Worker logs show `Got shutdown from remote`.

### Issue 4: Flower won't start

**Cause:** port 5555 is taken.

**Fix:** use `--port=5556` or another port.

---

## 🧠 Part 11: Summary and Key Concepts

1. **Flower** is a web dashboard for live Celery monitoring.
2. **`--basic_auth`** enables auth. In production: strong password + HTTPS.
3. **In Flower 2.x**, there's no separate "Queues" tab — queues appear in Worker details.
4. **`celery inspect`** is the CLI for querying Worker status.
5. **`celery control`** is the CLI for sending commands (shutdown, rate_limit, ...).
6. **On Windows with solo pool**, `celery control shutdown` may print `No nodes replied`, but the command reaches Workers.
7. **Flower and Workers are independent.** You can start/stop Flower anytime without affecting Workers.
8. **This pattern is industry standard** — every Celery team in production uses Flower (or similar).

---

## ⚠️ Part 12: Security Note

Development defaults. For production:


| Setting | Current (dev) | Production requirement |
|---------|---------------|------------------------|
| Flower auth | `admin:admin123` | Strong password + HTTPS |
| `SECRET_KEY` | Django default | Random secret in `.env` |
| `DEBUG` | `True` | `False` |
| `ALLOWED_HOSTS` | Default | Your real domain |
| Redis auth | None | Password + `bind 127.0.0.1` |


**Covered in Lessons 28–32 (Deployment).**

---

## ⏭ Part 13: Next Lesson

**Lesson 11 — Redis vs RabbitMQ**

File: `en/11-redis-vs-rabbitmq/README.md`

**Before next lesson:** rebuild `projects/10-flower-monitoring` from scratch and type the code yourself.
