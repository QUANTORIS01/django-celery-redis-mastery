[🇮🇷 فارسی](/fa/04-task-states-and-errors/README.md)

# Lesson 4 — Task States, Results, and Retry

## 🎯 Goal

By the end of this lesson:

- You'll understand what a **Task State** is and why it matters.
- You'll meet the six main task states: `PENDING`, `STARTED`, `RETRY`, `SUCCESS`, `FAILURE`, `REVOKED`.
- You'll learn how to read a task's state from the Result Backend (`AsyncResult`).
- You'll meet **automatic retry**: `autoretry_for`, `retry_backoff`, `max_retries`.
- You'll understand what `bind=True` and `self.request` do.
- **The most important part:** you'll understand **when to use Celery and when NOT to** — with 12 real-world examples.
- You'll understand the code of Project 04 **line by line**.

**Prerequisite:** Read this lesson after Lesson 3. If you skipped Project 03, go back and complete it first.

---

## 📖 Part 1: What Is a Task State?

### A Simple Definition

**A task state answers the question: "Where is this task right now?"**

Imagine sending a package. From the moment you order it to when it arrives, it goes through stages:

1. **Pending**: order placed, courier hasn't picked it up.
2. **In transit**: courier has it and is on the way.
3. **Delivered**: package reached the recipient.
4. **Failed**: courier couldn't find the address.

Celery works the same way. Every task, from the moment it enters the queue until it produces a result (or fails), has one of several **defined states**.

### Why Does State Matter?

Imagine a dashboard where a manager can download a monthly sales report. They click "Generate Report". Three questions arise:

1. **Is the report ready, or still being built?** → Without state, we don't know.
2. **If built, where is the file?** → Without a result, we don't know.
3. **If it failed, why?** → Without an error, we don't know.

**Task state answers all three.** Without it, Celery is a black box: you know you sent a task, but you don't know what happened.

---

## 📖 Part 2: The Six Main Task States

Celery has several states, but these six cover 99% of real projects:

| State | Meaning | When it occurs |
|-------|---------|----------------|
| `PENDING` | Waiting | Task is in the queue; Worker hasn't picked it up yet. **Also**, Celery returns this for unknown tasks. |
| `STARTED` | Running | Worker has picked it up and is executing. (Only if `CELERY_TASK_TRACK_STARTED=True`.) |
| `RETRY` | Retrying | Task failed, but Celery decided to try again. |
| `SUCCESS` | Done | Task completed successfully and has a result. |
| `FAILURE` | Failed | Task errored and no more retries remain. |
| `REVOKED` | Cancelled | Someone manually revoked the task (rare). |

### Additional States (for special cases)

You'll see these less often, but they exist:

| State | Meaning |
|-------|---------|
| `RECEIVED` | Worker received the task but hasn't started. |
| `REJECTED` | Task was rejected (e.g., memory limit). |
| `IGNORED` | Task was ignored (rare). |

### Why is `STARTED` not shown by default?

Celery by default records only start and end of a task (not the actual execution start). To see `STARTED`, you must add this in `settings.py`:

```python
CELERY_TASK_TRACK_STARTED = True
```

**Why is it off by default?** Every state change writes a message to Result Backend. With thousands of tasks, that's extra load on Redis. For small projects, turning it on is fine. For large ones, weigh the cost.

---

## 📖 Part 3: How to Read a Task's State

### `AsyncResult` — a Window into the Task

Suppose you sent a task and have its `task_id`. How do you check its state?

**Answer: `AsyncResult`.**

```python
from celery.result import AsyncResult

result = AsyncResult(task_id)
print(result.state)   # e.g., "SUCCESS" or "PENDING"
print(result.ready()) # True if the task is finished
print(result.result)  # the result (only if SUCCESS)
print(result.info)    # details (error if FAILURE, result if SUCCESS)
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `from celery.result import AsyncResult` | Import `AsyncResult`. Its job: read a task's state from Result Backend. |
| `result = AsyncResult(task_id)` | Create an `AsyncResult` with the given `task_id`. Celery uses it to look up the state in Redis DB 1. |
| `print(result.state)` | Print the current state. One of the six from Part 2. |
| `print(result.ready())` | `True` if the task is **finished** (success or failure), `False` if still in progress. |
| `print(result.result)` | The **return value** of the task (if `SUCCESS`). `None` if not done or failed. |
| `print(result.info)` | Fuller info: the result if `SUCCESS`; the exception if `FAILURE`. |

### Where does `task_id` come from?

When you call `.delay()`, Celery returns an `AsyncResult` whose `id` is the `task_id`:

```python
task = generate_sales_report.delay("2026-11-01", "2026-11-30")
print(task.id)  # e.g., "8bca8621-caa3-407e-a5aa-6952c487a192"
```

Store it in a database, or put it in a URL to check later. **That's exactly what we do in Project 04.**

---

## 📖 Part 4: Why Retry Matters

### A Real Story

Imagine an online store. Every night at 2 AM, a task generates the daily sales report. One night, the file server (S3) goes down for 5 minutes. The task starts, but hits an error when saving the PDF.

Without retry:

1. Task fails.
2. Report isn't generated.
3. The manager comes in and sees no report.
4. **No one knows why.** Just an obscure error in the log.

With retry:

1. Task fails.
2. Celery waits 2 seconds and retries.
3. Fails again, waits 4 seconds, retries again.
4. On the third try, S3 is back, and the **task succeeds**.
5. The manager sees the report and doesn't even know what happened.

**This is the magic of retry:** transient errors self-heal, and nobody notices.

### Transient vs Permanent Errors

| Error Type | Example | Retry useful? |
|------------|---------|---------------|
| **Transient** | Network blip, server temporarily down, rate limit | ✅ Yes, absolutely |
| **Permanent** | Invalid input, logic error, file deleted | ❌ No, retry just wastes time |

**Key point:** retry is for **transient** errors. For **permanent** errors, retry is useless. Configure it so only transient errors retry (Part 5).

---

## 📖 Part 5: Retry Mechanisms in Celery

Celery offers three retry approaches, from simplest to most control:

### Approach 1: `autoretry_for` — simplest and recommended

```python
@shared_task(autoretry_for=(Exception,), max_retries=3)
def my_task():
    ...
```

**Meaning:** "If any error (`Exception`) happens, auto-retry. At most 3 times."

### Approach 2: `retry_backoff` — with growing delay

```python
@shared_task(autoretry_for=(Exception,), retry_backoff=True, max_retries=3)
def my_task():
    ...
```

**Meaning:** "Same as above, but add a delay between retries." Delays: **0s → 2s → 4s → 8s → ...** (doubling each time).

**Why?** Imagine 1000 tasks fail simultaneously. If they all retry instantly, they slam the server again and fail again. With backoff, each waits, and pressure is spread out.

**Note:** Celery adds **random jitter** to prevent "thundering herd" (all retrying at once).

### Approach 3: `self.retry()` — full manual control

```python
@shared_task(bind=True, max_retries=3)
def my_task(self):
    try:
        do_something()
    except SomeError as exc:
        raise self.retry(exc=exc, countdown=5)
```

**Meaning:** "Manually retry after 5 seconds."

### Which to choose?

For 90% of cases, **Approach 1 or 2** is enough. Approach 3 is for complex cases (e.g., only retry on specific errors).

### What does `max_retries=3` mean?

**Maximum 3 attempts.** If the third attempt fails, the task enters `FAILURE` and no further retries.

**Important:** `max_retries=3` means **3 total attempts** (not 1 initial + 3 retries). It's 1 initial + 2 retries.

> 🎯 **Pro tip:** For critical tasks, use higher `max_retries` (5 or 10). For non-critical, keep it low (2 or 3) so the queue doesn't clog.

---

## 📖 Part 6: `bind=True` and `self.request`

### What is `bind=True`?

By default, a task has no access to its own object. With `bind=True`, the first parameter becomes `self` with access to task info.

**Without `bind=True`:**

```python
@shared_task
def my_task(x, y):
    # No way to know which attempt this is or other details
    pass
```

**With `bind=True`:**

```python
@shared_task(bind=True, max_retries=3)
def my_task(self, x, y):
    # self.request.retries = number of retries done
    # self.request.id = task_id
    # self.request.retries + 1 = current attempt number
    print(f"Attempt {self.request.retries + 1}")
```

### What is `self.request`?

An object holding info about the current task:

| Attribute | Meaning |
|-----------|---------|
| `self.request.id` | Task ID (same as `task_id`) |
| `self.request.retries` | Number of retries done (starts at 0) |
| `self.request.args` | Positional args (what you passed to `.delay()`) |
| `self.request.kwargs` | Keyword args |
| `self.request.hostname` | Name of the Worker running the task |

**Why is `bind=True` important?** Because it enables **conditional logic**:

```python
@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3)
def my_task(self):
    if self.request.retries == 0:
        # First attempt
        pass
    else:
        # This is a retry
        pass
```

---

## 📖 Part 7 (Most Important): When to Use Celery and When NOT To

So far we've learned **how** to use Celery. More important: **when** to use it.

This section separates great Celery courses from the rest. Most courses only teach how to set it up but never say **where it fits and where it doesn't**. The result: students start using Celery for everything — even where it's unnecessary.

### The Golden Rule

**Any task that takes more than 1 second and whose result isn't needed immediately → Celery.**

That's it. The rest is detail.

### 🟢 12 Real-World Celery Use Cases

**1. Sending transactional emails**
- Signup, password reset, invoices, order confirmation.
- Why Celery? Sending takes 2-5 seconds; if SMTP is down, retry is essential.
- **Market example:** every online store, SaaS, and mobile app.

**2. SMS and push notifications**
- Phone verification, order updates, security alerts.
- Why Celery? SMS and FCM APIs are slow and flaky.

**3. Image processing**
- Resize, watermark, format conversion, metadata extraction.
- Why Celery? Image processing is CPU-heavy and can take seconds.
- **Market example:** social media (profile uploads), marketplaces (product images).

**4. Video processing**
- Format conversion, thumbnails, online streaming (transcoding).
- Why Celery? Videos can take minutes or hours.
- **Market example:** YouTube, any LMS.

**5. Report generation**
- PDF, Excel, CSV from large datasets.
- Why Celery? A 100,000-row report can take minutes.
- **Market example:** admin dashboards, accounting systems, CRMs.
- **Project 04 is exactly this.**

**6. Web scraping and data collection**
- Scraping competitor prices, collecting news, monitoring social media.
- Why Celery? Scraping is slow (rate limits) and needs scheduling.
- **Market example:** price comparison, market analytics platforms.

**7. Data import/export**
- Upload an Excel with 50,000 rows, export database snapshots.
- Why Celery? Row-by-row processing is slow; users can't wait.
- **Market example:** any dashboard with "import from Excel".

**8. E-commerce order processing**
- Deduct stock, issue invoice, send notifications, update warehouse.
- Why Celery? These are multi-step transactions that must be durable.
- **Market example:** Amazon, any online store.

**9. Syncing with external services**
- Send data to CRM, receive from ERP, sync with Google Calendar.
- Why Celery? External APIs may be slow or down.

**10. Scheduled tasks (Cron-like)**
- Nightly reports, cleanup old data, weekly emails.
- Why Celery? **Celery Beat** handles scheduling (Lesson 7).
- **Market example:** any system with "every night at 2 AM" jobs.

**11. Rate limiting**
- Limiting a user's requests to an API.
- Why Redis? Redis is perfect for fast, atomic counting.
- **Market example:** any public API with rate limits.

**12. Distributed locks**
- Preventing two Workers from running the same task simultaneously.
- Why Redis? Redis has the atomic `SET NX` command.
- **Market example:** any system that prevents double-booking a seat.

---

### 🔴 6 Places Where You **Should NOT** Use Celery

This section matters more than the previous one. Many people make the mistake of Celery-ing everything.

**1. Immediate HTTP responses**
- If the user clicks and must see the result **immediately**, Celery is wrong.
- **Example:** product search, login, homepage.
- **Alternative:** run in the view, optimize (cache, indexes).

**2. Tasks under 100 milliseconds**
- If a task is fast, the overhead of Redis + Worker exceeds the benefit.
- **Example:** a simple calculation, a small database query.
- **Alternative:** run inline.

**3. Transactions that must be atomic**
- If an operation must be all-or-nothing and rollback on error, Celery is risky.
- **Example:** transferring money, booking a seat.
- **Alternative:** Django's `transaction.atomic()`.
- **Note:** if you must use Celery, implement the Saga pattern (Lesson 6).

**4. Tasks that need immediate feedback**
- If the user must know **right now** what happened, Celery hurts UX.
- **Example:** online payment (user awaits confirmation).
- **Alternative:** optimize; if still slow, use Celery with polling (like Project 04).

**5. High-throughput very short tasks**
- If you have 10,000 tasks per second at 10ms each, Redis becomes a bottleneck.
- **Alternative:** batch processing, or lighter tools (`huey`), or in-process queues.

**6. Tasks whose result is never used**
- If the result is never read, a queue may be unnecessary.
- **Example:** logging, simple analytics.
- **Alternative:** do it inline (if fast).

---

### 📋 Quick Decision Table

| Question | If "Yes" → Celery |
|----------|-------------------|
| Takes more than 1 second? | ✅ |
| User doesn't need the result immediately? | ✅ |
| Errors are possible and retry helps? | ✅ |
| Should run in the background so UI isn't blocked? | ✅ |
| Should be scheduled (nightly, hourly)? | ✅ |
| Should be distributed across servers? | ✅ |
| **If all "No" → Celery is unnecessary** | ❌ |

### 🎯 The Final Rule

**Celery is for "slow, non-urgent" tasks. For "fast, urgent" tasks, use plain Django.**

Whenever in doubt, ask: **"If this task takes 30 seconds, will the user be upset?"**

- If **yes** → Celery (user won't wait; runs in the background).
- If **no** → run inline (user can wait; no need for complexity).

---

## 🧪 Part 8: Project 04 Code, Line by Line

Now let's go through the code. Every file, fully explained.

### `requirements.txt`

```text
Django==5.0.6
celery==5.4.0
redis>=6.1.0
packaging==24.2
reportlab==4.2.2
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `Django==5.0.6` | Django web framework, exactly version 5.0.6. |
| `celery==5.4.0` | Celery task queue, exactly version 5.4.0. |
| `redis>=6.1.0` | Redis client for Python, at least 6.1.0. Why? `kombu` requires this version or higher. |
| `packaging==24.2` | Small library for version comparison. Required by `kombu`. |
| `reportlab==4.2.2` | PDF generation library. Version 4.2.2. |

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

**Line by line:**

| Line | Explanation |
|------|-------------|
| `import os` | Import the `os` module for environment variables. |
| `from celery import Celery` | Import the `Celery` class. |
| `os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")` | **Critical line.** Tells Python: "If Django's settings module isn't set, use `config.settings`." Needed because Celery starts before Django. |
| `app = Celery("config")` | Create the Celery instance named `app`. `"config"` is just a name. |
| `app.config_from_object("django.conf:settings", namespace="CELERY")` | Read config from Django settings, only keys starting with `CELERY_`. |
| `app.autodiscover_tasks()` | Scan installed apps for `tasks.py` and register tasks. **Without this, Celery doesn't recognize your tasks.** |
| `app.conf.broker_connection_retry_on_startup = True` | If the Worker can't reach Broker at startup, retry instead of crashing. |

---

### `config/__init__.py`

```python
from .celery import app as celery_app

__all__ = ("celery_app",)
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `from .celery import app as celery_app` | Import `app` from `celery.py` in this package, rename to `celery_app`. |
| `__all__ = ("celery_app",)` | Standard Python variable ensuring this module is loaded when Django starts. **Without it, Celery never loads.** |

---

### `config/settings.py` (changes)

**Change 1:** Add to `INSTALLED_APPS`:

```python
"reports",
```

**Explanation:** Register the `reports` app. Without this, Django doesn't know the app, and Celery can't find `tasks.py`.

**Change 2:** At the end of the file:

```python
# ===== Celery Configuration =====
CELERY_BROKER_URL = "redis://localhost:6379/0"
CELERY_RESULT_BACKEND = "redis://localhost:6379/1"
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = "Asia/Tehran"
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True

# Enable STARTED state so we can see tasks that are actively running
CELERY_TASK_TRACK_STARTED = True

# Media files (uploaded / generated files)
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `CELERY_BROKER_URL = "redis://localhost:6379/0"` | Broker URL: Redis, localhost, port 6379, DB 0. Task queue lives here. |
| `CELERY_RESULT_BACKEND = "redis://localhost:6379/1"` | Result Backend: DB 1. Separate from queue. |
| `CELERY_ACCEPT_CONTENT = ["json"]` | Only accept JSON (safe format). |
| `CELERY_TASK_SERIALIZER = "json"` | Serialize tasks as JSON. |
| `CELERY_RESULT_SERIALIZER = "json"` | Serialize results as JSON. |
| `CELERY_TIMEZONE = "Asia/Tehran"` | Celery's timezone. |
| `CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True` | Retry connection at startup. |
| `CELERY_TASK_TRACK_STARTED = True` | **Project 04 specific.** Enables the `STARTED` state (not just `PENDING` and `SUCCESS`). Without this, users never see "Processing". |
| `MEDIA_URL = "/media/"` | URL prefix for media files. |
| `MEDIA_ROOT = BASE_DIR / "media"` | Physical path for media files. |

---

### `config/urls.py`

```python
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("admin/", admin.site.urls),
    path("reports/", include("reports.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `from django.contrib import admin` | Django admin panel. |
| `from django.urls import path, include` | `path` for routes, `include` to pull in another app's URLs. |
| `from django.conf import settings` | Access to settings (`MEDIA_URL`). |
| `from django.conf.urls.static import static` | Helper to **serve media files in development**. In production, Nginx or a CDN does this. |
| `path("admin/", admin.site.urls),` | `/admin/` → admin panel. |
| `path("reports/", include("reports.urls")),` | Anything starting with `reports/` → `reports/urls.py`. |
| `if settings.DEBUG:` | Only in dev (`DEBUG=True`). |
| `urlpatterns += static(...)` | Add a URL pattern for media files. **Without this, PDFs aren't downloadable via browser.** |

---

### `reports/tasks.py`

```python
import os
import time
from datetime import datetime

from celery import shared_task
from django.conf import settings
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


@shared_task(
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_backoff_max=10,
    max_retries=3,
)
def generate_sales_report(self, start_date_str, end_date_str, simulate_failure=False):
    attempt = self.request.retries + 1
    print(f"[Attempt {attempt}] Generating report: {start_date_str} to {end_date_str}")

    if simulate_failure and self.request.retries < 2:
        print(f"[Attempt {attempt}] Simulated failure - will retry")
        raise Exception(f"Simulated disk full on attempt {attempt}")

    time.sleep(3)

    reports_dir = os.path.join(settings.MEDIA_ROOT, "reports")
    os.makedirs(reports_dir, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"sales_report_{timestamp}.pdf"
    filepath = os.path.join(reports_dir, filename)

    c = canvas.Canvas(filepath, pagesize=A4)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, 800, "Sales Report")
    c.setFont("Helvetica", 12)
    c.drawString(50, 770, f"Period: {start_date_str} to {end_date_str}")
    c.drawString(50, 750, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    c.drawString(50, 700, "Product performance:")
    c.drawString(50, 680, "  - Product A: $1000")
    c.drawString(50, 660, "  - Product B: $2500")
    c.drawString(50, 640, "  - Product C: $750")
    c.drawString(50, 600, "Total sales: $4250")
    c.save()

    return {
        "filename": filename,
        "size_bytes": os.path.getsize(filepath),
    }
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `import os` | For paths and files. |
| `import time` | For `sleep`. |
| `from datetime import datetime` | For timestamps. |
| `from celery import shared_task` | The task decorator. |
| `from django.conf import settings` | Access to `MEDIA_ROOT`. |
| `from reportlab.lib.pagesizes import A4` | A4 page size. |
| `from reportlab.pdfgen import canvas` | Canvas class for drawing. |
| `@shared_task(...)` | Task decorator with params: |
| `bind=True` | First param becomes `self`, grants `self.request` access. |
| `autoretry_for=(Exception,)` | Auto-retry on any exception. |
| `retry_backoff=True` | Exponential backoff. |
| `retry_backoff_max=10` | Max 10 seconds between retries. |
| `max_retries=3` | Up to 3 attempts. |
| `def generate_sales_report(self, start_date_str, end_date_str, simulate_failure=False):` | Task definition. `self` because of `bind=True`. Three params: start, end, and a test flag. |
| `attempt = self.request.retries + 1` | Current attempt number. `retries` starts at 0, so `+1` = 1 for the first attempt. |
| `print(f"[Attempt {attempt}] ...")` | Log to Worker. |
| `if simulate_failure and self.request.retries < 2:` | If the flag is on **and** fewer than 2 retries have occurred... |
| `raise Exception(f"Simulated disk full on attempt {attempt}")` | Raise an error. Celery catches it and (via `autoretry_for`) retries. **On attempt 3, `retries` = 2, so the condition is False, and the task succeeds.** |
| `time.sleep(3)` | Pause 3s (simulate work). |
| `reports_dir = os.path.join(settings.MEDIA_ROOT, "reports")` | Path to the reports dir. |
| `os.makedirs(reports_dir, exist_ok=True)` | Create it if it doesn't exist. |
| `timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")` | Timestamp string like `20261121_150354`. |
| `filename = f"sales_report_{timestamp}.pdf"` | Filename. **Why timestamp?** So multiple reports per minute don't collide. |
| `filepath = os.path.join(reports_dir, filename)` | Full path. |
| `c = canvas.Canvas(filepath, pagesize=A4)` | Create an empty PDF. |
| `c.setFont("Helvetica-Bold", 16)` | Set font. |
| `c.drawString(50, 800, "Sales Report")` | Draw text at (50, 800). Origin is **bottom-left**. |
| `c.setFont("Helvetica", 12)` | Change font. |
| `c.drawString(50, 770, ...)` | Period line. |
| `c.drawString(50, 750, ...)` | Timestamp line. |
| `c.drawString(50, 700, ...)` | Products header. |
| `c.drawString(50, 680, ...)` | Product A. |
| `c.drawString(50, 660, ...)` | Product B. |
| `c.drawString(50, 640, ...)` | Product C. |
| `c.drawString(50, 600, ...)` | Total. |
| `c.save()` | **Critical.** Finalize the PDF and write to disk. |
| `return {...}` | Return a dict. Celery stores it in the Result Backend. |

---

### `reports/views.py`

```python
import os

from celery.result import AsyncResult
from django.conf import settings
from django.http import JsonResponse, FileResponse, Http404
from django.shortcuts import render, redirect

from .tasks import generate_sales_report


def request_report(request):
    if request.method == "POST":
        start_date = request.POST.get("start_date", "").strip()
        end_date = request.POST.get("end_date", "").strip()
        simulate_failure = request.POST.get("simulate_failure") == "on"

        if not start_date or not end_date:
            return render(request, "reports/form.html", {
                "error": "Both dates are required."
            })

        task = generate_sales_report.delay(
            start_date, end_date, simulate_failure=simulate_failure
        )
        return redirect("report_status", task_id=task.id)

    return render(request, "reports/form.html")


def report_status(request, task_id):
    return render(request, "reports/status.html", {"task_id": task_id})


def task_status_json(request, task_id):
    result = AsyncResult(task_id)
    state = result.state

    payload = {"state": state, "ready": result.ready()}

    if state == "PENDING":
        payload["message"] = "Waiting in the queue..."
    elif state == "STARTED":
        payload["message"] = "Processing..."
    elif state == "RETRY":
        payload["message"] = "Failed once, retrying..."
    elif state == "SUCCESS":
        payload["message"] = "Done!"
        payload["result"] = result.result
    elif state == "FAILURE":
        payload["message"] = "Failed."
        payload["error"] = str(result.info)
    else:
        payload["message"] = f"State: {state}"

    return JsonResponse(payload)


def download_report(request, filename):
    filepath = os.path.join(settings.MEDIA_ROOT, "reports", filename)
    if not os.path.exists(filepath):
        raise Http404("Report not found")
    return FileResponse(open(filepath, "rb"), as_attachment=True, filename=filename)
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `import os` | For file paths. |
| `from celery.result import AsyncResult` | To read task state. |
| `from django.conf import settings` | For `MEDIA_ROOT`. |
| `from django.http import JsonResponse, FileResponse, Http404` | JSON responses, file responses, 404 errors. |
| `from django.shortcuts import render, redirect` | Rendering and redirecting. |
| `from .tasks import generate_sales_report` | The task. |
| `def request_report(request):` | Form and POST handler. |
| `if request.method == "POST":` | On form submit. |
| `start_date = request.POST.get("start_date", "").strip()` | Read the date, strip whitespace. |
| `end_date = request.POST.get("end_date", "").strip()` | Same. |
| `simulate_failure = request.POST.get("simulate_failure") == "on"` | **Interesting.** A checkbox sends `"on"` when checked, and is absent (None) when unchecked. So `== "on"` yields True/False. |
| `if not start_date or not end_date:` | If a date is empty... |
| `return render(..., {"error": "..."})` | ...re-render with error. |
| `task = generate_sales_report.delay(start_date, end_date, simulate_failure=simulate_failure)` | **Most important line.** Enqueues the task. **Returns an `AsyncResult` whose `.id` is the task_id.** Note: `simulate_failure` is passed as **keyword argument** to avoid positional confusion. |
| `return redirect("report_status", task_id=task.id)` | Redirect to the status page with the `task_id` in the URL. `redirect` with URL name + params. |
| `return render(request, "reports/form.html")` | On GET, show empty form. |
| `def report_status(request, task_id):` | Status page view. `task_id` from URL. |
| `return render(..., {"task_id": task_id})` | Render with `task_id`. |
| `def task_status_json(request, task_id):` | JSON endpoint polled by the browser. |
| `result = AsyncResult(task_id)` | Read state from Result Backend. |
| `state = result.state` | Current state. |
| `payload = {"state": state, "ready": result.ready()}` | Initial response. |
| `if state == "PENDING":` | ... |
| `payload["message"] = "Waiting in the queue..."` | ... message. |
| `elif state == "STARTED":` | ... |
| `payload["message"] = "Processing..."` | ... |
| `elif state == "RETRY":` | ... |
| `payload["message"] = "Failed once, retrying..."` | ... |
| `elif state == "SUCCESS":` | ... |
| `payload["message"] = "Done!"` | ... |
| `payload["result"] = result.result` | ...result (dict with `filename` and `size_bytes`). |
| `elif state == "FAILURE":` | ... |
| `payload["message"] = "Failed."` | ... |
| `payload["error"] = str(result.info)` | ...error text. |
| `else:` | ... |
| `payload["message"] = f"State: {state}"` | ...generic message. |
| `return JsonResponse(payload)` | Convert to JSON and return. |
| `def download_report(request, filename):` | PDF download view. |
| `filepath = os.path.join(settings.MEDIA_ROOT, "reports", filename)` | Full path. |
| `if not os.path.exists(filepath):` | If missing... |
| `raise Http404("Report not found")` | ...404. |
| `return FileResponse(open(filepath, "rb"), as_attachment=True, filename=filename)` | Stream the file to the browser as a download. |

---

### `reports/urls.py`

```python
from django.urls import path
from . import views

urlpatterns = [
    path("", views.request_report, name="request_report"),
    path("status/<str:task_id>/", views.report_status, name="report_status"),
    path("status/<str:task_id>/json/", views.task_status_json, name="task_status_json"),
    path("download/<str:filename>/", views.download_report, name="download_report"),
]
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `from django.urls import path` | The `path` helper. |
| `from . import views` | The views module. |
| `path("", views.request_report, name="request_report")` | `/reports/` → form view. |
| `path("status/<str:task_id>/", ...)` | `/reports/status/<task_id>/` → status page. |
| `path("status/<str:task_id>/json/", ...)` | JSON endpoint. |
| `path("download/<str:filename>/", ...)` | Download URL. |

---

### `templates/reports/form.html`

```html
<!DOCTYPE html>
<html>
<head>
  <title>Generate Sales Report</title>
  <style>
    body { font-family: sans-serif; max-width: 600px; margin: 50px auto; padding: 20px; }
    label { display: block; margin-top: 15px; font-weight: bold; }
    input[type="date"] { padding: 8px; width: 100%; box-sizing: border-box; }
    button { margin-top: 20px; padding: 10px 20px; background: #0066cc; color: white; border: none; border-radius: 4px; cursor: pointer; font-size: 1em; }
    button:hover { background: #0055aa; }
    .error { color: red; padding: 10px; background: #fdd; border-radius: 4px; margin-bottom: 20px; }
  </style>
</head>
<body>
  <h1>Generate Sales Report</h1>
  <p>Choose a date range. The PDF will be generated in the background.</p>

  {% if error %}
    <div class="error">{{ error }}</div>
  {% endif %}

  <form method="post">
    {% csrf_token %}
    <label>Start Date: <input type="date" name="start_date" required></label>
    <label>End Date: <input type="date" name="end_date" required></label>

    <div style="margin-top: 20px;">
      <label>
        <input type="checkbox" name="simulate_failure">
        Simulate failure (to test retry)
      </label>
    </div>

    <button type="submit">Generate Report</button>
  </form>
</body>
</html>
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `<style>...</style>` | Internal CSS for a cleaner UI. `body { max-width: 600px; margin: 50px auto; }` centers the page. |
| `{% if error %}` | Show error if passed. |
| `<form method="post">` | POST form. |
| `{% csrf_token %}` | CSRF token. **Without it, Django rejects the POST.** |
| `<input type="date" name="start_date" required>` | Date input with browser calendar. `required` makes it mandatory. |
| `<input type="checkbox" name="simulate_failure">` | Test checkbox. Sends `"on"` when checked. |
| `<button type="submit">Generate Report</button>` | Submit. |

---

### `templates/reports/status.html`

```html
<!DOCTYPE html>
<html>
<head>
  <title>Report Status</title>
  <style>
    body { font-family: sans-serif; max-width: 700px; margin: 50px auto; padding: 20px; }
    .status-box { padding: 20px; border-radius: 5px; margin-bottom: 20px; font-size: 1.1em; }
    .pending { background: #fff3cd; color: #856404; }
    .retry { background: #ffe5cc; color: #b35c00; }
    .success { background: #d4edda; color: #155724; }
    .failure { background: #f8d7da; color: #721c24; }
    .spinner {
      border: 4px solid #f3f3f3;
      border-top: 4px solid #3498db;
      border-radius: 50%;
      width: 18px;
      height: 18px;
      animation: spin 1s linear infinite;
      display: inline-block;
      vertical-align: middle;
      margin-right: 8px;
    }
    @keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
  </style>
</head>
<body>
  <h1>Report Status</h1>
  <p>Task ID: <code>{{ task_id }}</code></p>

  <div id="status" class="status-box pending">
    <span class="spinner"></span> Connecting...
  </div>

  <div id="result"></div>

  <p style="margin-top: 30px;"><a href="{% url 'request_report' %}">← Generate another report</a></p>

  <script>
    const taskId = "{{ task_id }}";
    const statusDiv = document.getElementById("status");
    const resultDiv = document.getElementById("result");

    function setStatus(state, message, ready) {
      statusDiv.className = "status-box " + (
        state === "SUCCESS" ? "success" :
        state === "FAILURE" ? "failure" :
        state === "RETRY" ? "retry" : "pending"
      );
      const spinner = ready ? "" : '<span class="spinner"></span>';
      statusDiv.innerHTML = `${spinner}<strong>State: ${state}</strong> — ${message}`;
    }

    async function poll() {
      try {
        const response = await fetch(`/reports/status/${taskId}/json/`);
        const data = await response.json();
        setStatus(data.state, data.message, data.ready);

        if (data.ready) {
          if (data.state === "SUCCESS") {
            const sizeKb = (data.result.size_bytes / 1024).toFixed(1);
            resultDiv.innerHTML = `
              <p style="font-size: 1.2em;">✅ Report ready!</p>
              <p>Size: ${sizeKb} KB</p>
              <p><a href="/reports/download/${data.result.filename}/" style="font-size: 1.3em;">⬇️ Download PDF</a></p>
            `;
          } else if (data.state === "FAILURE") {
            resultDiv.innerHTML = `<p>❌ ${data.error}</p>`;
          }
          return;
        }
        setTimeout(poll, 1500);
      } catch (err) {
        statusDiv.innerHTML = `Error: ${err.message}`;
        setTimeout(poll, 3000);
      }
    }
    poll();
  </script>
</body>
</html>
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `.status-box { ... }` | Base class. |
| `.pending { background: #fff3cd; ... }` | Yellow for PENDING/STARTED. |
| `.retry { background: #ffe5cc; ... }` | Orange for RETRY. |
| `.success { background: #d4edda; ... }` | Green for SUCCESS. |
| `.failure { background: #f8d7da; ... }` | Red for FAILURE. |
| `.spinner { ... animation: spin 1s linear infinite; }` | CSS spinning spinner. |
| `@keyframes spin { ... }` | The rotation animation. |
| `<div id="status" class="status-box pending">` | The status box, initial state = pending. |
| `<div id="result"></div>` | Container for the result (download link or error). |
| `const taskId = "{{ task_id }}";` | `task_id` from Django template. |
| `const statusDiv = document.getElementById("status");` | Element ref. |
| `function setStatus(state, message, ready) { ... }` | Update UI helper. |
| `statusDiv.className = "status-box " + (...)` | Set CSS class based on state. |
| `const spinner = ready ? "" : '...';` | Show spinner only when not done. |
| `statusDiv.innerHTML = ...` | Set HTML content. |
| `async function poll() { ... }` | Async polling function. |
| `const response = await fetch(...)` | HTTP request to JSON view. |
| `const data = await response.json();` | Parse JSON. |
| `setStatus(...)` | Update UI. |
| `if (data.ready) { ... return; }` | If done, show result and stop polling. |
| `setTimeout(poll, 1500);` | Poll again in 1.5s. |
| `poll();` | Start polling immediately. |

---

## 🚀 Part 9: Running and Testing

### Step 1: Install and migrate

```powershell
pip install -r requirements.txt
python manage.py migrate
```

### Step 2: Django server (Terminal 1)

```powershell
python manage.py runserver
```

### Step 3: Worker (Terminal 2)

```powershell
celery -A config worker --loglevel=info --pool=solo
```

**Expected:** `. reports.tasks.generate_sales_report` in the task list.

### Step 4: Happy Path

1. Open `http://127.0.0.1:8000/reports/`
2. Fill in dates (e.g., `2026-11-01` and `2026-11-30`)
3. Leave **Simulate failure** unchecked
4. Click **Generate Report**

**Expected:** State goes `PENDING` → `STARTED` → `SUCCESS`. A download link appears. Download and open the PDF.

### Step 5: Retry Path

1. Check **Simulate failure**
2. Click **Generate Report**

**Expected:** State goes `PENDING` → `STARTED` → `RETRY` → `STARTED` → `RETRY` → `STARTED` → `SUCCESS`.

**In the Worker terminal:**

```
[Attempt 1] Generating report: ...
[Attempt 1] Simulated failure - will retry
Task ... retry: Retry in 0s

[Attempt 2] Generating report: ...
[Attempt 2] Simulated failure - will retry
Task ... retry: Retry in 2s

[Attempt 3] Generating report: ...
Task ... succeeded in 5.08s: {...}
```

**Note:** the delay grows (0s → 2s). This is **exponential backoff**.

---

## ✅ Part 10: Success Checklist

- [ ] `redis-cli ping` returns `PONG`
- [ ] Worker starts and discovers `generate_sales_report`
- [ ] **Test 1** (no simulate): state goes `PENDING` → `STARTED` → `SUCCESS`
- [ ] **Test 1**: PDF downloads with correct content
- [ ] **Test 2** (with simulate): `RETRY` appears twice
- [ ] **Test 2**: third attempt reaches `SUCCESS`
- [ ] `--pool=solo` used on Windows
- [ ] PDF file is stored in `media/reports/`

If all checked → ✅ **project works**.

---

## 🧪 Part 11: Troubleshooting

### Issue 1: Worker only shows `received`

**Platform:** Windows

**Fix:** add `--pool=solo`.

### Issue 2: State stays at `PENDING` forever

**Cause:** Worker isn't running, or `task_id` is wrong.

**Fix:** check the Worker. In `redis-cli`:

```bash
redis-cli -n 1 keys "*"
```

If empty, the task never reached the Worker.

### Issue 3: `STARTED` is never shown

**Cause:** `CELERY_TASK_TRACK_STARTED` isn't enabled.

**Fix:** in `settings.py`:

```python
CELERY_TASK_TRACK_STARTED = True
```

### Issue 4: Download link doesn't work

**Cause:** `MEDIA_URL`/`MEDIA_ROOT` misconfigured, or `static()` missing in `urls.py`.

**Fix:** ensure `config/urls.py` has:

```python
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

---

## 🧠 Part 12: Summary and Key Concepts

The most important points (repeated intentionally):

1. **Task state = "Where is this task right now?"**
2. **Six main states:** `PENDING`, `STARTED`, `RETRY`, `SUCCESS`, `FAILURE`, `REVOKED`.
3. **`AsyncResult`** gives you `state`, `ready()`, `result`.
4. **`task.id`** from `.delay()` is used to track progress.
5. **Retry is for transient errors, not permanent ones.**
6. **`autoretry_for`, `retry_backoff`, `max_retries`** are the three key params.
7. **`bind=True`** grants `self.request` with `retries`, `id`, etc.
8. **`CELERY_TASK_TRACK_STARTED=True`** makes `STARTED` visible.
9. **When to use Celery:** slow, non-urgent, needs retry, needs scheduling, needs distribution.
10. **When NOT to use:** immediate responses, tasks <100ms, atomic transactions, high-throughput.

---

## ⚠️ Part 13: Security Note

This project uses **development** defaults. For production:

| Setting | Current (dev) | Production requirement |
|---------|---------------|------------------------|
| `SECRET_KEY` | Django default | Random secret in `.env` |
| `DEBUG` | `True` | `False` |
| `ALLOWED_HOSTS` | Default | Your real domain |
| Redis auth | None | Password + `bind 127.0.0.1` |
| **PDF download auth** | None (anyone with URL) | **Verify the user owns the file** |

**Important security note:** in this project, anyone with the PDF URL can download it. In production, you must check that the user is authorized to access that report.

**Where we cover it:** **Lessons 28–32 (Deployment chapter)**.

**Already protected:** the root `.gitignore` includes `.env` and `media/`, so neither secrets nor PDFs are ever committed.

---

## ⏭ Part 14: Next Lesson

**Lesson 5 — Idempotency and task_acks_late**

File: `en/05-idempotency-and-acks-late/README.md`

In the next lesson:

- Understand what **Idempotency** is and why it's critical.
- Learn how to ensure a task runs **exactly once**.
- Meet `task_acks_late` — a setting that prevents tasks from being lost when a Worker crashes.
- Build a real project: **payment processing** that must run exactly once.

**Before next lesson:** try rebuilding `projects/04-pdf-report-generation` from scratch and type the code yourself (do not copy-paste). Repetition makes concepts stick.
