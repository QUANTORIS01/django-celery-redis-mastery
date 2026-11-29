[🇮🇷 فارسی](/fa/08-priority-queues/README.md)

# Lesson 8 — Priority Queues and Task Routing

## 🎯 Goal

By the end of this lesson:

- You'll understand what a **Priority Queue** is and why it's critical in real systems.
- You'll meet `CELERY_TASK_QUEUES` and `CELERY_TASK_ROUTES` and learn how to route tasks to different queues.
- You'll learn how to give each queue a **dedicated Worker**.
- You'll meet the `priority` and `expires` parameters in `apply_async`.
- You'll fully understand the code of Project 08 **line by line**.

**Prerequisite:** Read this lesson after Lesson 7.

---

## 📖 Part 1: What Is a Priority Queue? (with an everyday example)

### The Hospital Story

Imagine you're in a hospital emergency room. Three types of patients:

- **Heart attack:** Every second matters. Must be seen **immediately**.
- **Broken bone:** Painful, but not life-threatening.
- **Common cold:** Can wait a bit.

Now imagine **one doctor** and all patients **in one queue**. If 50 cold patients are ahead, the heart attack patient waits behind all of them. **That's death.**

**Hospital solution:** three separate queues.
- **Urgent** queue (ER) → dedicated doctor
- **Semi-urgent** queue → general doctor
- **Normal** queue → general doctor

Each queue has its own doctor. The heart attack patient **never** waits behind a cold.

### The Same Problem in Software

Consider a notification system in an online store. Three notification types:

| Notification type | Example | Importance |
|-------------------|---------|------------|
| **Security** | "Suspicious login to your account" | **Urgent** — must arrive in seconds |
| **Transactional** | "Your order is confirmed" | **Medium** — must arrive in minutes |
| **Marketing** | "Weekend special offer" | **Low** — fine if it arrives an hour late |

If **all** go to one queue and 10,000 marketing emails are in the queue, the security alert waits behind all of them. **That's a security disaster.**

**Solution:** three separate queues + dedicated Worker for the urgent queue.

---

## 📖 Part 2: The Concept of a Queue in Celery

### What Is a Queue?

Remember from Lesson 2 that Redis has a list you can push to one end and pop from the other? That's a **queue**.

In Celery, each queue has a **name**. Up to now we had only one queue, called **`celery`** (the default). Now we want **multiple queues**:

- `high` — urgent notifications
- `default` — normal notifications
- `low` — low-priority notifications

### How Does a Task Know Which Queue to Use?

Two ways:

**Way 1: `task_routes`** — a map saying which task goes to which queue. **Automatic.**

**Way 2: `apply_async(queue="...")`** — specify the queue when sending the task. **Manual.**

We use **both**.

---

## 📖 Part 3: Configuring Queues in `settings.py`

### `CELERY_TASK_QUEUES` — Define Queues

First we must declare **which queues exist**. This is done with `CELERY_TASK_QUEUES`.

```python
from kombu import Queue

CELERY_TASK_QUEUES = (
    Queue("high"),
    Queue("default"),
    Queue("low"),
)
CELERY_TASK_DEFAULT_QUEUE = "default"
```

**Line by line:**

| Line | Meaning |
|------|---------|
| `from kombu import Queue` | "Bring the `Queue` helper from `kombu`." `kombu` is a library under Celery that manages queues. |
| `CELERY_TASK_QUEUES = (` | "Define a list (tuple) of queues." The name must be exactly this. |
| `Queue("high"),` | "First queue: named `high`." |
| `Queue("default"),` | "Second queue: named `default`." |
| `Queue("low"),` | "Third queue: named `low`." |
| `)` | End list. |
| `CELERY_TASK_DEFAULT_QUEUE = "default"` | "If a task doesn't specify a queue, send to `default`." This prevents "unknown queue" errors. |

**Important:** if you don't set `CELERY_TASK_DEFAULT_QUEUE`, the default remains `celery`. But since we didn't declare a `celery` queue, Workers may not see it and tasks get lost. So **always** set it.

---

### `CELERY_TASK_ROUTES` — Routing Map

Now we tell Celery **which task goes to which queue**. Done with `CELERY_TASK_ROUTES`.

```python
CELERY_TASK_ROUTES = {
    "notifications.tasks.send_security_alert": {"queue": "high"},
    "notifications.tasks.send_transactional": {"queue": "default"},
    "notifications.tasks.send_marketing": {"queue": "low"},
}
```

**Line by line:**

| Line | Meaning |
|------|---------|
| `CELERY_TASK_ROUTES = {` | "Open the routing notebook." This tells each task where to go. |
| `"notifications.tasks.send_security_alert": {"queue": "high"},` | "Task in `notifications/tasks.py` named `send_security_alert` → `high` queue." |
| `"notifications.tasks.send_transactional": {"queue": "default"},` | "Task `send_transactional` → `default`." |
| `"notifications.tasks.send_marketing": {"queue": "low"},` | "Task `send_marketing` → `low`." |
| `}` | End notebook. |

**How is the task name built?** Celery builds the full name from **file path + function name**:
- File: `notifications/tasks.py` → becomes `notifications.tasks`
- Function: `send_security_alert`
- Full name: `notifications.tasks.send_security_alert`

---

## 📖 Part 4: Worker with a Dedicated Queue

### `-Q` — Specify Queue

Now that queues exist, we start Workers that see **only specific queues**.

```bash
celery -A config worker -Q high --loglevel=info --pool=solo
```

**Line by line:**

| Part | Meaning |
|------|---------|
| `celery` | The Celery CLI. |
| `-A config` | "Find `app` in the `config` module." |
| `worker` | "Start a Worker." |
| `-Q high` | **"See only the `high` queue."** `-Q` = `--queues`. |
| `--loglevel=info` | "Show all important messages." |
| `--pool=solo` | "Use this mode on Windows (known bug)." |

### Worker for Multiple Queues

To see **multiple queues**:

```bash
celery -A config worker -Q default,low --loglevel=info --pool=solo
```

This Worker processes both `default` and `low`.

**Important:** with commas (`,`) between queue names, the Worker sees several queues. **Order doesn't matter**, but Celery doesn't prioritize between them internally — it takes tasks in arrival order. For real priority, the `high` queue needs a **dedicated Worker**.

---

## 📖 Part 5: `priority` Parameter in `apply_async`

### The `high` Queue with Multiple Workers

Imagine `high` has **two Workers**. If ten security alerts arrive at once, which runs first? **Nobody knows** — each Worker grabs one.

If one of these is **truly urgent** (e.g., account hacked), it should run first. Here `priority` helps.

```python
send_security_alert.apply_async(
    args=[notification.id],
    priority=9,
)
```

**Line by line:**

| Part | Meaning |
|------|---------|
| `apply_async(` | "Send the task to the queue." An alternative to `.delay()`. The difference: you can pass extra parameters. |
| `args=[notification.id],` | "Task arguments." Instead of `.delay(notification.id)`, we do this. |
| `priority=9,` | **"Priority 9 out of 10."** Higher number = higher priority. |
| `)` | End. |

**Range:** `0` (lowest) to `9` (highest). Default is `0`.

**Important:** `priority` works **at the Redis level**. Redis stores queues as lists and Celery uses `LPUSH`. So `priority` only matters when a **single queue** has **multiple tasks**. If `high` has only one Worker, `priority` is nearly meaningless.

**When to set `priority`?** When the `high` queue has **multiple Workers** and we want to prioritize between them.

---

## 📖 Part 6: `expires` — Task Expiration

### The Old Task Problem

Imagine sending a "Weekend special offer" marketing email. But the Worker, due to load, executes it 3 days later. The customer receives an email saying "special offer this weekend" — on a Monday. **The email is meaningless now.**

**Solution:** `expires` — says "if the task isn't run by this time, discard it."

```python
send_marketing.apply_async(
    args=[notification.id],
    expires=3600,   # if not run within an hour, expire
)
```

**Line by line:**

| Part | Meaning |
|------|---------|
| `expires=3600,` | "Task is valid for 3600 seconds (one hour). If not run by then, remove from the queue." |
| `)` | End. |

**Important:** you can also pass a `datetime`:

```python
from datetime import datetime, timedelta

send_marketing.apply_async(
    args=[notification.id],
    expires=datetime.now() + timedelta(hours=1),
)
```

Both are fine. Seconds is simpler, `datetime` is more precise.

**When to use `expires`?** For any task whose **content is time-bound**:
- Marketing notifications ("Weekend offer")
- Event reminders ("Meeting tomorrow")
- Daily reports — if not run today, they're meaningless

---

## 📖 Part 7: Project 08 Code, Line by Line

Before we start, a reminder:

> **This section is the heart of the lesson.** Every line is explained as if you've never written Python before.

---

### `requirements.txt`

```text
Django==5.0.6
celery==5.4.0
redis>=6.1.0
packaging==24.2
```

**Line by line:** (intentional repeat from earlier lessons)

| Line | Meaning |
|------|---------|
| `Django==5.0.6` | "Django, exactly 5.0.6." |
| `celery==5.4.0` | "Celery, exactly 5.4.0." |
| `redis>=6.1.0` | "Redis client, at least 6.1.0." |
| `packaging==24.2` | "Small helper for version comparison." |

---

### `config/celery.py`

```python
import os
from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

app = Celery("config")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

app.conf.broker_connection_retry_on_startup = True
```

**Line by line:** (intentional repeat from Lesson 3)

| Line | Meaning |
|------|---------|
| `import os` | "Bring the OS module." |
| `from celery import Celery` | "Bring the `Celery` class." |
| `os.environ.setdefault(...)` | **"If nobody told Python where Django settings are, use `config.settings`."** Critical. |
| `app = Celery("config")` | "Create a Celery instance, call it `app`." |
| `app.config_from_object(...)` | "Read config from Django `settings.py`, only `CELERY_*` keys." |
| `app.autodiscover_tasks()` | "Scan all apps for `tasks.py`." |
| `app.conf.broker_connection_retry_on_startup = True` | "If you can't connect at startup, retry." |

---

### `config/__init__.py`

```python
from .celery import app as celery_app

__all__ = ("celery_app",)
```

**Line by line:** (intentional repeat from Lesson 3)

| Line | Meaning |
|------|---------|
| `from .celery import app as celery_app` | "From `celery.py`, bring `app` and name it `celery_app`." |
| `__all__ = ("celery_app",)` | "Django runs this file at startup so Celery loads." |

---

### `config/settings.py` — changes

**Change 1:** add `"notifications",` to `INSTALLED_APPS`.

**Change 2:** at the end:

```python
from kombu import Queue

# ===== Celery Base Config =====
CELERY_BROKER_URL = "redis://localhost:6379/0"
CELERY_RESULT_BACKEND = "redis://localhost:6379/1"
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = "Asia/Tehran"
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True

# ===== Queue Configuration =====
CELERY_TASK_QUEUES = (
    Queue("high"),
    Queue("default"),
    Queue("low"),
)
CELERY_TASK_DEFAULT_QUEUE = "default"

# ===== Task Routing =====
CELERY_TASK_ROUTES = {
    "notifications.tasks.send_security_alert": {"queue": "high"},
    "notifications.tasks.send_transactional": {"queue": "default"},
    "notifications.tasks.send_marketing": {"queue": "low"},
}

# ===== Reliability =====
CELERY_WORKER_PREFETCH_MULTIPLIER = 1
CELERY_TASK_TRACK_STARTED = True
CELERY_RESULT_EXPIRES = 3600
```

**Line by line:**

| Line | Meaning |
|------|---------|
| `from kombu import Queue` | "Bring `Queue` from `kombu`." Needed to declare queues. |
| `CELERY_BROKER_URL = "..."` | "Queue address: Redis, DB 0." |
| `CELERY_RESULT_BACKEND = "..."` | "Result address: Redis, DB 1." |
| `CELERY_ACCEPT_CONTENT = ["json"]` | "JSON only." |
| `CELERY_TASK_SERIALIZER = "json"` | "Tasks as JSON." |
| `CELERY_RESULT_SERIALIZER = "json"` | "Results as JSON." |
| `CELERY_TIMEZONE = "Asia/Tehran"` | "Timezone." |
| `CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True` | "Retry connection." |
| **`CELERY_TASK_QUEUES = (`** | **"Declare queues."** |
| `Queue("high"),` | "Queue `high`." |
| `Queue("default"),` | "Queue `default`." |
| `Queue("low"),` | "Queue `low`." |
| `)` | End. |
| `CELERY_TASK_DEFAULT_QUEUE = "default"` | "If no queue specified, send to `default`." |
| **`CELERY_TASK_ROUTES = {`** | **"Open routing notebook."** |
| `"notifications.tasks.send_security_alert": {"queue": "high"},` | "Task `send_security_alert` → `high`." |
| `"notifications.tasks.send_transactional": {"queue": "default"},` | "Task `send_transactional` → `default`." |
| `"notifications.tasks.send_marketing": {"queue": "low"},` | "Task `send_marketing` → `low`." |
| `}` | End. |
| `CELERY_WORKER_PREFETCH_MULTIPLIER = 1` | "Each Worker grabs only one task at a time." |
| `CELERY_TASK_TRACK_STARTED = True` | "Enable `STARTED` state." |
| `CELERY_RESULT_EXPIRES = 3600` | "Results expire after 1 hour." |

---

### `config/urls.py`

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("notifications/", include("notifications.urls")),
]
```

**Line by line:** (intentional repeat)

| Line | Meaning |
|------|---------|
| `from django.contrib import admin` | "Bring Django admin." |
| `from django.urls import path, include` | "`path` for routes, `include` for another app's URLs." |
| `path("admin/", admin.site.urls)` | "`/admin/` → admin panel." |
| `path("notifications/", include("notifications.urls"))` | "`/notifications/` → notifications app." |

---

### `notifications/models.py`

```python
from django.db import models


class Notification(models.Model):
    class Type(models.TextChoices):
        SECURITY = "security", "Security"
        TRANSACTIONAL = "transactional", "Transactional"
        MARKETING = "marketing", "Marketing"

    class Status(models.TextChoices):
        QUEUED = "queued", "Queued"
        SENT = "sent", "Sent"
        EXPIRED = "expired", "Expired"

    notification_type = models.CharField(max_length=20, choices=Type.choices)
    user_id = models.IntegerField()
    message = models.TextField()
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.QUEUED
    )
    created_at = models.DateTimeField(auto_now_add=True)
    sent_at = models.DateTimeField(null=True, blank=True)

    @property
    def queue_name(self):
        return {
            self.Type.SECURITY: "high",
            self.Type.TRANSACTIONAL: "default",
            self.Type.MARKETING: "low",
        }[self.notification_type]

    def __str__(self):
        return f"[{self.notification_type}] user {self.user_id} - {self.status}"
```

**Line by line:**

| Line | Meaning |
|------|---------|
| `from django.db import models` | "Bring database model tool." |
| `class Notification(models.Model):` | "Create table `Notification`." |
| `class Type(models.TextChoices):` | "Enum for notification type." |
| `SECURITY = "security", "Security"` | "Security type. DB value: `security`, label: `Security`." |
| `TRANSACTIONAL = "transactional", "Transactional"` | "Transactional." |
| `MARKETING = "marketing", "Marketing"` | "Marketing." |
| `class Status(models.TextChoices):` | "Enum for status." |
| `QUEUED = "queued", "Queued"` | "In queue." |
| `SENT = "sent", "Sent"` | "Sent." |
| `EXPIRED = "expired", "Expired"` | "Expired." |
| `notification_type = models.CharField(max_length=20, choices=Type.choices)` | "Type column. Only enum values allowed." |
| `user_id = models.IntegerField()` | "User ID. Integer." |
| `message = models.TextField()` | "Message. `TextField` for long text." |
| `status = models.CharField(max_length=10, choices=Status.choices, default=Status.QUEUED)` | "Status. Default `queued`." |
| `created_at = models.DateTimeField(auto_now_add=True)` | "Auto-filled creation time." |
| `sent_at = models.DateTimeField(null=True, blank=True)` | "Sent time. Currently null; filled later." |
| **`@property`** | **Decorator.** "Call this method like an attribute." So `notification.queue_name` instead of `notification.queue_name()`. |
| `def queue_name(self):` | "Method returning queue name." |
| `return {` | "Return a dict." |
| `self.Type.SECURITY: "high",` | "If security → `high`." |
| `self.Type.TRANSACTIONAL: "default",` | "If transactional → `default`." |
| `self.Type.MARKETING: "low",` | "If marketing → `low`." |
| `}[self.notification_type]` | "Look up dict by `notification_type`." |
| `def __str__(self):` | "Display method." |
| `return f"[{self.notification_type}] user {self.user_id} - {self.status}"` | "E.g., `[security] user 1 - sent`." |

---

### `notifications/tasks.py`

```python
import time
from datetime import datetime

from celery import shared_task
from django.utils import timezone

from .models import Notification


def _log(prefix, notif):
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"\n>>> [{ts}] [{prefix}] Processing notification #{notif.id} "
          f"(user {notif.user_id}): {notif.message}")


def _mark_sent(notif):
    notif.status = Notification.Status.SENT
    notif.sent_at = timezone.now()
    notif.save()
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"<<< [{ts}] [{notif.queue_name.upper()}] Notification #{notif.id} SENT\n")


@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3)
def send_security_alert(self, notification_id):
    notif = Notification.objects.get(id=notification_id)
    _log("HIGH", notif)
    time.sleep(2)
    _mark_sent(notif)
    return f"Security alert sent to user {notif.user_id}"


@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3)
def send_transactional(self, notification_id):
    notif = Notification.objects.get(id=notification_id)
    _log("DEFAULT", notif)
    time.sleep(2)
    _mark_sent(notif)
    return f"Transactional notification sent to user {notif.user_id}"


@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3)
def send_marketing(self, notification_id):
    notif = Notification.objects.get(id=notification_id)
    _log("LOW", notif)
    time.sleep(3)
    _mark_sent(notif)
    return f"Marketing notification sent to user {notif.user_id}"
```

**Line by line:**

**Imports:**

| Line | Meaning |
|------|---------|
| `import time` | "For `sleep`." |
| `from datetime import datetime` | "Current time." |
| `from celery import shared_task` | "Task decorator." |
| `from django.utils import timezone` | "Time with timezone." |
| `from .models import Notification` | "Notification model." |

**Helper `_log` (leading underscore = internal function):**

| Line | Meaning |
|------|---------|
| `def _log(prefix, notif):` | "Define `_log(prefix, notif)`." |
| `ts = datetime.now().strftime("%H:%M:%S")` | "Current time as `HH:MM:SS`." |
| `print(f"\n>>> [{ts}] [{prefix}] Processing notification #{notif.id} (user {notif.user_id}): {notif.message}")` | "Print a start line with timestamp." |

**Helper `_mark_sent`:**

| Line | Meaning |
|------|---------|
| `notif.status = Notification.Status.SENT` | "Mark as sent." |
| `notif.sent_at = timezone.now()` | "Set sent time." |
| `notif.save()` | "Save to DB." |
| `print(...)` | "Print a finished line." |

**Three tasks:**

| Line | Meaning |
|------|---------|
| `@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3)` | **Task decorator.** `bind=True` → `self`. `autoretry_for` → retry on any exception. `max_retries=3` → max 3 attempts. **(Intentional repeat from Lessons 4 and 5.)** |
| `def send_security_alert(self, notification_id):` | "Security task." |
| `notif = Notification.objects.get(id=notification_id)` | "Fetch the notification." |
| `_log("HIGH", notif)` | "Print `[HIGH] Processing...`." |
| `time.sleep(2)` | "Wait 2s (simulate real send)." |
| `_mark_sent(notif)` | "Mark as sent." |
| `return f"..."` | "Return result." |

**Why different times?**
- security: 2s (fast, urgent)
- transactional: 2s (normal)
- marketing: 3s (slower, low-priority)

This is **artificial** so the demo shows marketing is slower than security.

---

### `notifications/views.py`

```python
from celery.result import AsyncResult
from django.http import JsonResponse
from django.shortcuts import render, redirect

from .models import Notification
from .tasks import send_security_alert, send_transactional, send_marketing


def dashboard(request):
    if request.method == "POST":
        action = request.POST.get("action")

        if action == "security":
            notif = Notification.objects.create(
                notification_type=Notification.Type.SECURITY,
                user_id=1,
                message="Suspicious login detected",
            )
            send_security_alert.delay(notif.id)

        elif action == "transactional":
            notif = Notification.objects.create(
                notification_type=Notification.Type.TRANSACTIONAL,
                user_id=1,
                message="Your order #1234 is confirmed",
            )
            send_transactional.delay(notif.id)

        elif action == "marketing":
            for i in range(5):
                notif = Notification.objects.create(
                    notification_type=Notification.Type.MARKETING,
                    user_id=i + 1,
                    message=f"Special offer #{i + 1}",
                )
                send_marketing.apply_async(args=[notif.id], expires=3600)

        return redirect("dashboard")

    notifications = Notification.objects.all().order_by("-created_at")[:20]
    return render(request, "notifications/dashboard.html", {
        "notifications": notifications
    })


def notifications_json(request):
    notifications = list(
        Notification.objects.all()
        .order_by("-created_at")[:20]
        .values("id", "notification_type", "user_id", "status", "created_at")
    )
    return JsonResponse({"notifications": notifications})
```

**Line by line:**

| Line | Meaning |
|------|---------|
| `from celery.result import AsyncResult` | "Read task state (unused here, but kept for completeness)." |
| `from django.http import JsonResponse` | "JSON responses." |
| `from django.shortcuts import render, redirect` | "`render` = show template; `redirect` = move to another page." |
| `from .models import Notification` | "Model." |
| `from .tasks import ...` | "Three tasks." |
| `def dashboard(request):` | "Dashboard view." |
| `if request.method == "POST":` | "If form submitted." |
| `action = request.POST.get("action")` | "Read which button was clicked (`security`, `transactional`, `marketing`)." |
| `if action == "security":` | "If security button." |
| `notif = Notification.objects.create(...)` | "Create a notification in DB." |
| `send_security_alert.delay(notif.id)` | **"Send to queue."** Because of `task_routes`, automatically goes to `high`. |
| `elif action == "transactional":` | "If transactional." |
| `notif = Notification.objects.create(...)` | "Create." |
| `send_transactional.delay(notif.id)` | "Send → `default` queue." |
| `elif action == "marketing":` | "If marketing." |
| `for i in range(5):` | "Loop 5 times (5 marketing notifications)." |
| `notif = Notification.objects.create(...)` | "Create." |
| `send_marketing.apply_async(args=[notif.id], expires=3600)` | **"Send with `expires=3600`."** If not run within an hour, expire. **Why `apply_async` not `.delay()`?** Because we need to pass `expires`. |
| `return redirect("dashboard")` | "Reload dashboard." |
| `notifications = ...` | "Get last 20 notifications, newest first." |
| `return render(...)` | "Show dashboard with list." |
| `def notifications_json(request):` | "JSON view for auto-refresh (every 2s)." |
| `notifications = list(...)` | "Notifications as list of dicts." `.values(...)` returns only specific columns. |
| `return JsonResponse(...)` | "Convert to JSON and return." |

---

### `notifications/urls.py`

```python
from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("json/", views.notifications_json, name="notifications_json"),
]
```

**Line by line:** (intentional repeat)

| Line | Meaning |
|------|---------|
| `from django.urls import path` | "Bring `path`." |
| `from . import views` | "Views." |
| `path("", views.dashboard, name="dashboard")` | "`/notifications/` → dashboard." |
| `path("json/", views.notifications_json, name="notifications_json")` | "`/notifications/json/` → JSON API." |

---

### `templates/notifications/dashboard.html`

```html
<!DOCTYPE html>
<html>
<head>
  <title>Priority Notifications</title>
  <style>
    body { font-family: sans-serif; max-width: 900px; margin: 40px auto; padding: 20px; }
    .actions { display: flex; gap: 15px; margin-bottom: 30px; flex-wrap: wrap; }
    .action-card { flex: 1; min-width: 200px; padding: 20px; border-radius: 8px; }
    .security { background: #f8d7da; }
    .transactional { background: #fff3cd; }
    .marketing { background: #d4edda; }
    button { padding: 12px 24px; border: none; border-radius: 4px; cursor: pointer; font-size: 1em; margin-top: 10px; width: 100%; color: white; }
    .security button { background: #dc3545; }
    .transactional button { background: #f0ad4e; }
    .marketing button { background: #28a745; }
    table { width: 100%; border-collapse: collapse; margin-top: 20px; }
    th, td { padding: 10px; border-bottom: 1px solid #ddd; text-align: left; }
    th { background: #f5f5f5; }
    .badge { padding: 2px 8px; border-radius: 12px; font-size: 0.85em; }
    .badge.security { background: #dc3545; color: white; }
    .badge.transactional { background: #f0ad4e; color: white; }
    .badge.marketing { background: #28a745; color: white; }
    .badge.queued { background: #6c757d; color: white; }
    .badge.sent { background: #28a745; color: white; }
    code { background: #f0f0f0; padding: 2px 6px; border-radius: 3px; }
  </style>
</head>
<body>
  <h1>Priority Notification System</h1>
  <p>Each notification type goes to a different queue. Watch the terminals.</p>

  <div class="actions">
    <div class="action-card security">
      <strong>🚨 Security Alert</strong>
      <p>Queue: <code>high</code></p>
      <form method="post">
        {% csrf_token %}
        <input type="hidden" name="action" value="security">
        <button type="submit">Send Security Alert</button>
      </form>
    </div>

    <div class="action-card transactional">
      <strong>📦 Transactional</strong>
      <p>Queue: <code>default</code></p>
      <form method="post">
        {% csrf_token %}
        <input type="hidden" name="action" value="transactional">
        <button type="submit">Send Transactional</button>
      </form>
    </div>

    <div class="action-card marketing">
      <strong>📢 Marketing (×5)</strong>
      <p>Queue: <code>low</code></p>
      <form method="post">
        {% csrf_token %}
        <input type="hidden" name="action" value="marketing">
        <button type="submit">Send 5 Marketing</button>
      </form>
    </div>
  </div>

  <h2>Recent Notifications</h2>
  <table>
    <thead>
      <tr><th>ID</th><th>Type</th><th>Queue</th><th>User</th><th>Status</th><th>Created</th></tr>
    </thead>
    <tbody id="notif-body">
      {% for n in notifications %}
        <tr>
          <td>{{ n.id }}</td>
          <td><span class="badge {{ n.notification_type }}">{{ n.notification_type }}</span></td>
          <td><code>{{ n.queue_name }}</code></td>
          <td>{{ n.user_id }}</td>
          <td><span class="badge {{ n.status }}">{{ n.status }}</span></td>
          <td>{{ n.created_at|date:"H:i:s" }}</td>
        </tr>
      {% endfor %}
    </tbody>
  </table>

  <script>
    setInterval(async () => {
      const res = await fetch("/notifications/json/");
      const data = await res.json();
      const tbody = document.getElementById("notif-body");
      tbody.innerHTML = data.notifications.map(n => `
        <tr>
          <td>${n.id}</td>
          <td><span class="badge ${n.notification_type}">${n.notification_type}</span></td>
          <td><code>${n.notification_type === 'security' ? 'high' : n.notification_type === 'transactional' ? 'default' : 'low'}</code></td>
          <td>${n.user_id}</td>
          <td><span class="badge ${n.status}">${n.status}</span></td>
          <td>${new Date(n.created_at).toLocaleTimeString()}</td>
        </tr>
      `).join("");
    }, 2000);
  </script>
</body>
</html>
```

**Line by line (key parts):**

| Line | Meaning |
|------|---------|
| `<style>...</style>` | "CSS for styling." |
| `.security { background: #f8d7da; }` | "Security card: light red." |
| `.transactional { background: #fff3cd; }` | "Transactional: light yellow." |
| `.marketing { background: #d4edda; }` | "Marketing: light green." |
| `<div class="actions">` | "Container for three buttons." |
| `<form method="post">` | "POST form." |
| `{% csrf_token %}` | "Security token — required for POST." |
| `<input type="hidden" name="action" value="security">` | "Hidden field indicating which button was clicked." |
| `<button type="submit">...</button>` | "Submit button." |
| `{% for n in notifications %}` | "Loop over notifications." |
| `<span class="badge {{ n.notification_type }}">` | "Colored badge based on type." |
| `<code>{{ n.queue_name }}</code>` | "Queue name: uses `@property`, no parentheses." |
| `<script>` | "JavaScript for auto-refresh." |
| `setInterval(async () => { ... }, 2000)` | "Run the function every 2000 ms (2s)." |
| `fetch("/notifications/json/")` | "Request the JSON API." |
| `tbody.innerHTML = data.notifications.map(...).join("")` | "Rebuild table with new data." |
| `${n.notification_type === 'security' ? 'high' : ...}` | "If security → high, if transactional → default, else low." This is a **ternary operator**: `condition ? true_val : false_val`. |

---

## 🧪 Part 8: Troubleshooting

### Issue 1: Worker only shows `[queues] .> celery`

**Cause:** `CELERY_TASK_QUEUES` not set, or `-Q` not passed.

**Fix:** Make sure `CELERY_TASK_QUEUES` is in `settings.py`. Run Worker with `-Q high` (or any queue).

### Issue 2: Task goes to the wrong queue

**Cause:** `CELERY_TASK_ROUTES` wrong, or task name misspelled.

**Fix:** Verify task name is **exactly** `notifications.tasks.send_security_alert` etc.

### Issue 3: `Send Security Alert` also runs in worker_low

**Cause:** Worker started with `-Q high,default,low`, or `-Q` missing.

**Fix:** Start worker_low with `-Q default,low` (no `high`).

### Issue 4: `Error 10061 connecting to localhost:6379`

**Cause:** Redis off.

**Fix:** `memurai-cli ping` → if no `PONG`, start Redis.

---

## 🧠 Part 9: Summary and Key Concepts

1. **Priority queue** = separating urgent from normal, so urgent never waits behind normal.
2. **`CELERY_TASK_QUEUES`** declares queues.
3. **`CELERY_TASK_DEFAULT_QUEUE`** sets the fallback.
4. **`CELERY_TASK_ROUTES`** maps each task to its queue.
5. **`worker -Q high`** sees only `high`.
6. **`worker -Q default,low`** sees multiple.
7. **`priority` in `apply_async`** = internal priority within a queue (0–9). Only matters with multiple Workers.
8. **`expires` in `apply_async`** = "if not run by this time, discard". Critical for time-bound tasks.
9. **`@property`** lets us call a method as an attribute: `n.queue_name` (no parens).
10. **This pattern is industry standard** — every high-traffic notification system uses priority queues.

---

## ⚠️ Part 10: Security Note

Development defaults. For production:

| Setting | Current (dev) | Production requirement |
|---------|---------------|------------------------|
| `SECRET_KEY` | Default | In `.env` |
| `DEBUG` | `True` | `False` |
| `ALLOWED_HOSTS` | Default | Your real domain |
| Redis auth | None | Password + `bind 127.0.0.1` |
| User auth | None | `login_required` |

**Covered in Lessons 28–32 (Deployment).**

---

## ⏭ Part 11: Next Lesson

**Lesson 9 — Dead-Letter Queue and Failure Recovery**

File: `en/09-dead-letter-queue/README.md`

In the next lesson:

- Understand **Dead-Letter Queue (DLQ)** and why it's critical.
- Learn how to store failed tasks in a separate queue for later review/retry.
- Meet `task_revoke` and Task Signals.
- Build a real project: **payment system with DLQ** (failed tasks stored for admin review).

**Before next lesson:** rebuild `projects/08-priority-notification-system` from scratch and type the code yourself (do not copy-paste).
