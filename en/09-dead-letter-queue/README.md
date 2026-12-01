[🇮🇷 فارسی](/fa/09-dead-letter-queue/README.md)

# Lesson 9 — Dead-Letter Queue and Failure Recovery

## 🎯 Goal

By the end of this lesson:

- You'll understand what a **Dead-Letter Queue (DLQ)** is and why it's critical.
- You'll fully grasp the difference between **transient** and **permanent** errors.
- You'll meet the **`task_failure` signal**.
- You'll meet **`@task_failure.connect`** and **`apps.py`**.
- You'll meet **`task_revoke`** (task cancellation).
- You'll fully understand the code of Project 09 **line by line**.

**Prerequisite:** Read this lesson after Lesson 8.

---

## 📖 Part 1: What Is a Dead-Letter Queue? (with an everyday example)

### The Post Office Story

Imagine a large post office. Thousands of letters arrive daily. Clerks sort them:

- **Valid letters:** go to destinations.
- **Letters with incomplete addresses:** can't be sent.
- **Letters with invalid stamps:** can't be sent.

Now imagine **problem letters** are thrown away. What happens? The customer never knows their letter was lost, the post office doesn't know how many bad letters there were, and no one can save them.

**A professional post office's solution:** a **special room** for problem letters, called the **Dead-Letter Room**. Every letter that couldn't be delivered goes there. Each day, a clerk reviews them:

- Maybe the address can be completed → re-queue.
- Maybe the stamp can be replaced → re-queue.
- Maybe it's truly undeliverable → sign and discard.

**Celery's Dead-Letter Queue is exactly this room.** Any task that **permanently fails** goes to this queue (or, in this project, a separate table). An admin can review and re-queue.

### Why Is This Critical?

Without a DLQ, a failed task just writes an error in the log and **disappears**. No one knows what happened, why, or how to fix it. With a DLQ, every failure becomes a **reviewable row** that an admin can see, analyze, and re-queue.

---

## 📖 Part 2: Transient vs Permanent Errors — The Critical Difference

### Two Error Types in the Real World

**Transient errors:** network blip, server temporarily down, gateway slowdown, timeout. **These resolve themselves.** Retry in a few minutes, might succeed.

**Permanent errors:** invalid input, blocked account, deleted file, gateway rejected the request. **Retrying these will always fail.**

### Why Separate Them?

Imagine retrying every error. A user with a **blocked account** tries to pay. The gateway returns `ValueError("Account blocked")`. Your system retries 5 times: 5 requests to the gateway, 5 log entries, 5 user waits. **All for nothing.**

**Solution:** retry only **transient** errors. Send **permanent** errors to the DLQ.

### How to Separate in Celery?

```python
@shared_task(
    autoretry_for=(ConnectionError, TimeoutError),
    max_retries=3,
)
def process_payment(self, payment_id):
    ...
```

**Line by line:**


| Line | Meaning |
|------|---------|
| `@shared_task(` | "Open the task decorator." A decorator is "a tool that attaches to a function and changes its behavior." |
| `autoretry_for=(ConnectionError, TimeoutError),` | **"Only retry these two error types."** `ConnectionError` and `TimeoutError` are transient. Others (like `ValueError`) are not retried and go straight to DLQ. **Note:** the trailing comma is required — otherwise Python thinks it's just a parenthesis. |
| `max_retries=3,` | "Retry up to 3 times." After that, the task becomes `FAILURE`. |
| `)` | End decorator. |
| `def process_payment(self, payment_id):` | "Define `process_payment`." `self` because of `bind=True`. `payment_id` is the input. |


### What Happens?

- If `ValueError` is raised → **not retried** → directly `FAILURE` → Signal `task_failure` → DLQ.
- If `ConnectionError` is raised → **retried** → if after 3 attempts it still fails → `FAILURE` → Signal `task_failure` → DLQ.

---

## 📖 Part 3: What Is the `task_failure` Signal?

### Signal — Celery's Notification System

Celery has a **Signal** system. A Signal means "something happened; whoever cares, listen." Like a **fire alarm** in a building. When fire breaks out, the alarm sounds. Anyone in the building hears it.

Celery has many Signals:


| Signal | When it fires |
|--------|---------------|
| `task_prerun` | Before any task runs |
| `task_postrun` | After any task runs |
| `task_success` | When a task completes successfully |
| **`task_failure`** | **When a task fails** |
| `task_retry` | When a task is being retried |
| `task_revoked` | When a task is revoked |


### When Does `task_failure` Fire?

Only when a task **completely fails** — i.e.:

- An error not in `autoretry_for` was raised → immediately.
- An error in `autoretry_for` was raised but `max_retries` is exhausted → after the last retry.

### How to Connect to a Signal?

With the `@task_failure.connect` decorator:

```python
from celery.signals import task_failure

@task_failure.connect
def handle_failed_task(sender=None, task_id=None, exception=None, **kwargs):
    ...
```

**Line by line:**


| Line | Meaning |
|------|---------|
| `from celery.signals import task_failure` | "Bring the `task_failure` signal from `celery.signals`." |
| `@task_failure.connect` | **"Connect to `task_failure` signal."** "Whenever `task_failure` fires, run this function." |
| `def handle_failed_task(sender=None, task_id=None, exception=None, **kwargs):` | "Handler function." Params from the Signal: `sender` (the failed task object), `task_id` (its ID), `exception` (the error). `**kwargs` is a safety net for extra parameters. |
| `...` | "Function body here." |


---

## 📖 Part 4: `apps.py` and `ready()` — Why Here?

### The Problem: Where to Register the Signal Handler?

`@task_failure.connect` is a decorator. When a function is defined with this decorator, Celery connects it immediately. **However** — the connection only happens when **the file is imported**. If `tasks.py` is never imported, the handler is never registered.

### The Solution: `apps.py` and `ready()`

Django has a special method `ready()` in `apps.py`. It runs **once**, after Django is fully up. Best place to register the signal handler.

```python
from django.apps import AppConfig


class PaymentsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "payments"

    def ready(self):
        from . import tasks  # noqa: F401
```

**Line by line:**


| Line | Meaning |
|------|---------|
| `from django.apps import AppConfig` | "Bring the base app config class." |
| `class PaymentsConfig(AppConfig):` | "Config class for `payments`." `(AppConfig)` = "inherits from AppConfig." |
| `default_auto_field = "django.db.models.BigAutoField"` | "Default PK type: auto big integer." Django 3.2+ standard. |
| `name = "payments"` | "App name." Must match the folder name. |
| `def ready(self):` | **"Method Django runs once, after startup."** Best place for signal handler registration. |
| `from . import tasks  # noqa: F401` | **"Import `tasks.py`."** This import triggers `@task_failure.connect`. `# noqa: F401` tells linters "unused but intentional." **Without this line, no failure is ever saved to DLQ.** |


**Why inside `ready()` and not at the top of the file?** If placed at the top, `tasks.py` might load before Django is ready, causing errors.

---

## 📖 Part 5: `task_revoke` — Task Cancellation

### When to Revoke?

`task_revoke` means "cancel this task." Three uses:

**Use 1:** Revoke a queued task. E.g., the user placed an order, then changed their mind.

**Use 2:** Revoke a running task. Use `revoke(terminate=True)`.

**Use 3:** Bulk revoke with `revoke_by_stamped_header`.

### Example

```python
from celery.result import AsyncResult

AsyncResult(task_id).revoke()
```

**Line by line:**


| Line | Meaning |
|------|---------|
| `from celery.result import AsyncResult` | "Bring `AsyncResult` from `celery.result`." Holds a task's state and can control it. |
| `AsyncResult(task_id).revoke()` | "Create an instance with the task's ID, then call `.revoke()`." If queued, removed. If running, waits for completion. |
| `AsyncResult(task_id).revoke(terminate=True)` | "Revoke and terminate." If running, the Worker sends a kill signal. |


### `task_revoked` Signal

When a task is revoked, `task_revoked` fires:

```python
from celery.signals import task_revoked

@task_revoked.connect
def handle_revoked(sender=None, request=None, **kwargs):
    print(f"Task {request.id} was revoked")
```

**Line by line:**


| Line | Meaning |
|------|---------|
| `from celery.signals import task_revoked` | "Bring `task_revoked` signal." |
| `@task_revoked.connect` | "Connect to `task_revoked` signal." |
| `def handle_revoked(sender=None, request=None, **kwargs):` | "Handler." `request` has the revoked task's info. |
| `print(f"Task {request.id} was revoked")` | "Print: task `request.id` was revoked." |


---

## 🧪 Part 6: Project 09 Code, Line by Line

### Before Starting

> **This section is the heart of the lesson.** Every line is explained in detail.

---

### `requirements.txt` — The package list

```text
Django==5.0.6
celery==5.4.0
redis>=6.1.0
packaging==24.2
```

**Line by line:**


| Line | Meaning |
|------|---------|
| `Django==5.0.6` | "Django, exactly 5.0.6." The double equals means "this version, no other." |
| `celery==5.4.0` | "Celery, exactly 5.4.0." |
| `redis>=6.1.0` | "Redis client, at least 6.1.0." `>=` means "this or higher." Why not exact? Because `kombu` (Celery's transport) requires 6.1.0+. |
| `packaging==24.2` | "Small helper `kombu` uses for version comparison." |


---

### `config/celery.py` — Celery's brain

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


| Line | Meaning |
|------|---------|
| `import os` | "Bring the `os` module." Its job: environment variables. |
| `from celery import Celery` | "Bring only `Celery` from `celery`." |
| `os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")` | **Critical.** "If Django settings aren't set, use `config.settings`." Celery starts before Django. |
| `app = Celery("config")` | "Create a Celery instance, call it `app`." |
| `app.config_from_object("django.conf:settings", namespace="CELERY")` | "Read config from Django settings, only keys starting with `CELERY_`." So `CELERY_BROKER_URL` is seen, `SECRET_KEY` is not. |
| `app.autodiscover_tasks()` | "Scan all installed apps for `tasks.py` and register." **Without this, Celery doesn't recognize tasks.** |
| `app.conf.broker_connection_retry_on_startup = True` | "If Worker can't reach Redis at startup, retry." |


---

### `config/__init__.py` — The switch that turns Celery on

```python
from .celery import app as celery_app

__all__ = ("celery_app",)
```

**Line by line:**


| Line | Meaning |
|------|---------|
| `from .celery import app as celery_app` | "From `celery.py` in this package, import `app`, rename to `celery_app`." The dot (`.`) means "this package." `as` = "rename." |
| `__all__ = ("celery_app",)` | **"Django runs this file at startup so Celery loads."** Without this, Celery never loads. |


---

### `config/settings.py` — Celery and queue settings

**Change 1:** Add `"payments",` to `INSTALLED_APPS`.

**Change 2:** At the end:

```python
from kombu import Queue

CELERY_BROKER_URL = "redis://localhost:6379/0"
CELERY_RESULT_BACKEND = "redis://localhost:6379/1"
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = "Asia/Tehran"
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True

CELERY_TASK_QUEUES = (
    Queue("payments"),
    Queue("dlq"),
)
CELERY_TASK_DEFAULT_QUEUE = "payments"

CELERY_TASK_ROUTES = {
    "payments.tasks.process_payment": {"queue": "payments"},
    "payments.tasks.retry_failed_payment": {"queue": "dlq"},
}

CELERY_WORKER_PREFETCH_MULTIPLIER = 1
CELERY_TASK_TRACK_STARTED = True
CELERY_RESULT_EXPIRES = 3600
```

**Line by line:**


| Line | Meaning |
|------|---------|
| `from kombu import Queue` | "Bring `Queue` from `kombu`." Required to declare queues. |
| `CELERY_BROKER_URL = "..."` | "Queue address: Redis, port 6379, DB 0." |
| `CELERY_RESULT_BACKEND = "..."` | "Result address: same Redis, DB 1." Separate from queue. |
| `CELERY_ACCEPT_CONTENT = ["json"]` | "Accept only JSON." Safer than pickle. |
| `CELERY_TASK_SERIALIZER = "json"` | "Tasks as JSON." |
| `CELERY_RESULT_SERIALIZER = "json"` | "Results as JSON." |
| `CELERY_TIMEZONE = "Asia/Tehran"` | "Timezone: Tehran." |
| `CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True` | "Retry startup connection." |
| **`CELERY_TASK_QUEUES = (`** | **"Declare queues."** |
| `Queue("payments"),` | "`payments` queue for regular payments." |
| `Queue("dlq"),` | **"`dlq` queue for DLQ tasks."** |
| `)` | End of tuple. |
| `CELERY_TASK_DEFAULT_QUEUE = "payments"` | "Default queue." |
| **`CELERY_TASK_ROUTES = {`** | **"Routing notebook."** |
| `"payments.tasks.process_payment": {"queue": "payments"},` | "`process_payment` → `payments`." |
| `"payments.tasks.retry_failed_payment": {"queue": "dlq"},` | **"`retry_failed_payment` → `dlq`."** |
| `}` | End of dict. |
| `CELERY_WORKER_PREFETCH_MULTIPLIER = 1` | "One task at a time per Worker." Mandatory for payments. |
| `CELERY_TASK_TRACK_STARTED = True` | "Enable `STARTED` state." |
| `CELERY_RESULT_EXPIRES = 3600` | "Results expire after 1 hour." |


---

### `config/urls.py` — Main routes

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("payments/", include("payments.urls")),
]
```

**Line by line:**


| Line | Meaning |
|------|---------|
| `from django.contrib import admin` | "Django admin panel." |
| `from django.urls import path, include` | "`path` for routes, `include` for pulling in another app's URLs." |
| `path("admin/", admin.site.urls),` | "`/admin/` → admin panel." |
| `path("payments/", include("payments.urls")),` | "`/payments/` → payments app URLs." |


---

### `payments/apps.py` — Register the signal handler

```python
from django.apps import AppConfig


class PaymentsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "payments"

    def ready(self):
        from . import tasks  # noqa: F401
```

**Line by line:**


| Line | Meaning |
|------|---------|
| `from django.apps import AppConfig` | "Base app config class." |
| `class PaymentsConfig(AppConfig):` | "Config class for `payments`." |
| `default_auto_field = "django.db.models.BigAutoField"` | "Default PK: auto big integer." |
| `name = "payments"` | "App name." |
| `def ready(self):` | **"Method Django runs once after startup."** |
| `from . import tasks  # noqa: F401` | **"Import `tasks.py`."** This import triggers `@task_failure.connect`. **Without this, the signal handler is not registered and the DLQ doesn't work.** |


---

### `payments/models.py` — Database tables

```python
from django.db import models


class Payment(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        PROCESSING = "processing", "Processing"
        COMPLETED = "completed", "Completed"
        FAILED = "failed", "Failed"

    order_number = models.CharField(max_length=32, unique=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(
        max_length=12, choices=Status.choices, default=Status.PENDING
    )
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Payment {self.order_number} - {self.status}"


class FailedTask(models.Model):
    task_id = models.CharField(max_length=255, unique=True)
    task_name = models.CharField(max_length=255)
    payment_id = models.IntegerField()
    exception_type = models.CharField(max_length=100)
    exception_message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    resolved = models.BooleanField(default=False)
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Failed {self.task_name} - {self.exception_type}"
```

**Line by line:**


| Line | Meaning |
|------|---------|
| `from django.db import models` | "Database model tool." |
| `class Payment(models.Model):` | "Payment table." |
| `class Status(models.TextChoices):` | "Enum for status." Like a traffic light with fixed states. |
| `PENDING = "pending", "Pending"` | "Pending. DB value: `pending`. Display label: `Pending`." |
| `PROCESSING = "processing", "Processing"` | "Processing." |
| `COMPLETED = "completed", "Completed"` | "Completed." |
| `FAILED = "failed", "Failed"` | "Failed." |
| `order_number = models.CharField(max_length=32, unique=True)` | "Order number: text, max 32 chars, unique." |
| `amount = models.DecimalField(max_digits=10, decimal_places=2)` | "Amount. `DecimalField` for money (precise, no rounding errors)." |
| `status = models.CharField(...)` | "Status. `choices` restricts to enum. `default=PENDING`." |
| `created_at = models.DateTimeField(auto_now_add=True)` | "Created at, auto-filled." |
| `completed_at = models.DateTimeField(null=True, blank=True)` | "Completed at, nullable." |
| `def __str__(self): ...` | "String representation." |
| **`class FailedTask(models.Model):`** | **"DLQ table."** |
| `task_id = models.CharField(max_length=255, unique=True)` | **"Failed task ID, unique."** Prevents duplicates. |
| `task_name = models.CharField(max_length=255)` | "Task name." |
| `payment_id = models.IntegerField()` | "Failed payment ID." |
| `exception_type = models.CharField(max_length=100)` | "Error type (e.g., `ValueError`)." |
| `exception_message = models.TextField()` | "Error message." |
| `created_at = models.DateTimeField(auto_now_add=True)` | "Created at." |
| `resolved = models.BooleanField(default=False)` | **"Has admin reviewed it?"** Default `False`. |
| `resolved_at = models.DateTimeField(null=True, blank=True)` | "Resolved at." |
| `class Meta: ordering = ["-created_at"]` | "Default order: newest first." The `-` means descending. |


---

### `payments/tasks.py` — The heart of the project

```python
import random
import time

from celery import shared_task
from celery.signals import task_failure
from django.utils import timezone

from .models import Payment, FailedTask
```

**Line by line:**


| Line | Meaning |
|------|---------|
| `import random` | "For random error simulation." |
| `import time` | "For `sleep`." |
| `from celery import shared_task` | "Task decorator." |
| `from celery.signals import task_failure` | **"Bring the `task_failure` signal."** |
| `from django.utils import timezone` | "Timezone-aware now." |
| `from .models import Payment, FailedTask` | "Two models." |


```python
@shared_task(
    bind=True,
    autoretry_for=(ConnectionError, TimeoutError),
    retry_backoff=True,
    max_retries=2,
)
def process_payment(self, payment_id):
    payment = Payment.objects.get(id=payment_id)
    payment.status = Payment.Status.PROCESSING
    payment.save(update_fields=["status"])

    time.sleep(2)

    if random.random() < 0.3:
        raise ValueError("Payment gateway rejected: insufficient funds")

    if random.random() < 0.1:
        raise ConnectionError("Payment gateway timeout")

    payment.status = Payment.Status.COMPLETED
    payment.completed_at = timezone.now()
    payment.save(update_fields=["status", "completed_at"])
    return f"Payment {payment.order_number} completed"
```

**Line by line:**


| Line | Meaning |
|------|---------|
| `@shared_task(` | "Task decorator." |
| `bind=True,` | "First param is `self`." Gives access to `self.request`. |
| `autoretry_for=(ConnectionError, TimeoutError),` | **"Retry only these two types."** `ValueError` is not retried. |
| `retry_backoff=True,` | "Add delays between retries." |
| `max_retries=2,` | "Max 2 retries." |
| `)` | End decorator. |
| `def process_payment(self, payment_id):` | "Payment task." |
| `payment = Payment.objects.get(id=payment_id)` | "Fetch the payment." `get` returns exactly one row. |
| `payment.status = Payment.Status.PROCESSING` | "Set to `processing`." |
| `payment.save(update_fields=["status"])` | "Save. Only `status` column." |
| `time.sleep(2)` | "2s pause (simulation)." |
| `if random.random() < 0.3:` | "30% chance." |
| `raise ValueError("...")` | **"Permanent error."** Not retried → DLQ. |
| `if random.random() < 0.1:` | "10% chance." |
| `raise ConnectionError("...")` | **"Transient error."** Retried. |
| `payment.status = Payment.Status.COMPLETED` | "If successful → `completed`." |
| `payment.completed_at = timezone.now()` | "Set completion time." |
| `payment.save(update_fields=["status", "completed_at"])` | "Save." |
| `return f"..."` | "Return result." |


```python
@task_failure.connect
def handle_failed_task(
    sender=None, task_id=None, exception=None, args=None, **kwargs
):
    if sender.name != "payments.tasks.process_payment":
        return
    if not args:
        return

    payment_id = args[0]

    Payment.objects.filter(id=payment_id).update(status=Payment.Status.FAILED)

    FailedTask.objects.get_or_create(
        task_id=task_id,
        defaults={
            "task_name": sender.name,
            "payment_id": payment_id,
            "exception_type": type(exception).__name__,
            "exception_message": str(exception),
        },
    )
```

**Line by line:**


| Line | Meaning |
|------|---------|
| `@task_failure.connect` | **"Connect to `task_failure` signal."** Every failure triggers this. |
| `def handle_failed_task(sender=None, task_id=None, exception=None, args=None, **kwargs):` | "Handler." `sender` = failed task, `task_id` = its ID, `exception` = error, `args` = task args. |
| `if sender.name != "payments.tasks.process_payment":` | **"Only care about `process_payment`."** Ignore others. |
| `return` | "Not our task → exit." |
| `if not args:` | "No args → exit." |
| `return` | "Exit." |
| `payment_id = args[0]` | **"First task arg = `payment_id`."** |
| `Payment.objects.filter(id=payment_id).update(status=Payment.Status.FAILED)` | "Set payment to failed." |
| `FailedTask.objects.get_or_create(` | **"Save to DLQ. Skip if exists."** |
| `task_id=task_id,` | "Task ID." |
| `defaults={` | "Values if creating." |
| `"task_name": sender.name,` | "Task name." |
| `"payment_id": payment_id,` | "Payment ID." |
| `"exception_type": type(exception).__name__,` | "Error type." `type(exception)` = class, `__name__` = name. |
| `"exception_message": str(exception),` | "Error message." |
| `},` | End defaults. |
| `)` | End `get_or_create`. |


```python
@shared_task
def retry_failed_payment(failed_task_id):
    failed = FailedTask.objects.get(id=failed_task_id)
    failed.resolved = True
    failed.resolved_at = timezone.now()
    failed.save(update_fields=["resolved", "resolved_at"])

    process_payment.delay(failed.payment_id)
    return f"Re-queued payment {failed.payment_id}"
```

**Line by line:**


| Line | Meaning |
|------|---------|
| `@shared_task` | "Task decorator." |
| `def retry_failed_payment(failed_task_id):` | "Manual retry task." |
| `failed = FailedTask.objects.get(id=failed_task_id)` | "Fetch the DLQ row." |
| `failed.resolved = True` | "Mark reviewed." |
| `failed.resolved_at = timezone.now()` | "Set review time." |
| `failed.save(update_fields=["resolved", "resolved_at"])` | "Save." |
| `process_payment.delay(failed.payment_id)` | **"Re-queue the payment."** → `payments` queue per routes. |
| `return f"..."` | "Return result." |


---

### `payments/views.py` — Views

```python
import uuid

from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.views.decorators.csrf import ensure_csrf_cookie

from .models import Payment, FailedTask
from .tasks import process_payment, retry_failed_payment


def create_payment(request):
    if request.method == "POST":
        amount = request.POST.get("amount", "").strip()
        if not amount:
            return render(request, "payments/form.html", {
                "error": "Amount is required."
            })

        order_number = f"ORD-{uuid.uuid4().hex[:8].upper()}"
        payment = Payment.objects.create(order_number=order_number, amount=amount)
        process_payment.delay(payment.id)
        return redirect("payment_list")

    return render(request, "payments/form.html")


@ensure_csrf_cookie
def payment_list(request):
    payments = Payment.objects.all().order_by("-created_at")[:20]
    failed_tasks = FailedTask.objects.filter(resolved=False)
    return render(request, "payments/dlq_dashboard.html", {
        "payments": payments,
        "failed_tasks": failed_tasks,
    })


def payments_json(request):
    payments = list(
        Payment.objects.all().order_by("-created_at")[:20].values(
            "id", "order_number", "amount", "status"
        )
    )
    failed_tasks = list(
        FailedTask.objects.filter(resolved=False).values(
            "id", "task_name", "payment_id",
            "exception_type", "exception_message"
        )
    )
    return JsonResponse({"payments": payments, "failed_tasks": failed_tasks})


def retry_task(request, failed_task_id):
    if request.method == "POST":
        retry_failed_payment.delay(failed_task_id)
    return redirect("payment_list")
```

**Line by line:**


| Line | Meaning |
|------|---------|
| `import uuid` | "For order numbers." |
| `from django.http import JsonResponse` | "JSON responses." |
| `from django.shortcuts import render, redirect` | "`render` = show template, `redirect` = move to another page." |
| `from django.views.decorators.csrf import ensure_csrf_cookie` | **"`ensure_csrf_cookie` decorator."** Guarantees the CSRF cookie is set. |
| `from .models import Payment, FailedTask` | "Two models." |
| `from .tasks import process_payment, retry_failed_payment` | "Two tasks." |
| `def create_payment(request):` | "Create payment view." |
| `if request.method == "POST":` | "User submitted form." |
| `amount = request.POST.get("amount", "").strip()` | "Read amount." |
| `if not amount: return render(...)` | "Empty → re-render with error." |
| `order_number = f"ORD-{uuid.uuid4().hex[:8].upper()}"` | "Unique number like `ORD-A1B2C3D4`." |
| `payment = Payment.objects.create(...)` | "Create payment." |
| `process_payment.delay(payment.id)` | **"Enqueue task."** → `payments` queue. |
| `return redirect("payment_list")` | "Redirect." |
| **`@ensure_csrf_cookie`** | **"Always set CSRF cookie."** Retry button is JS-built. |
| `def payment_list(request):` | "Dashboard view." |
| `payments = Payment.objects.all().order_by("-created_at")[:20]` | "Last 20 payments." |
| `failed_tasks = FailedTask.objects.filter(resolved=False)` | **"Unresolved DLQ rows."** |
| `return render(...)` | "Render with data." |
| `def payments_json(request):` | "JSON view for polling." |
| `payments = list(...values(...))` | "Payments as dicts." |
| `failed_tasks = list(...values(...))` | "Failed tasks as dicts." |
| `return JsonResponse(...)` | "Return JSON." |
| `def retry_task(request, failed_task_id):` | "Retry view." |
| `if request.method == "POST":` | "On button click..." |
| `retry_failed_payment.delay(failed_task_id)` | **"Enqueue retry task."** → `dlq` queue. |
| `return redirect("payment_list")` | "Redirect." |


---

### `payments/urls.py` — App routes

```python
from django.urls import path
from . import views

urlpatterns = [
    path("", views.payment_list, name="payment_list"),
    path("create/", views.create_payment, name="create_payment"),
    path("json/", views.payments_json, name="payments_json"),
    path("retry/<int:failed_task_id>/", views.retry_task, name="retry_task"),
]
```

**Line by line:**


| Line | Meaning |
|------|---------|
| `from django.urls import path` | "`path` function." |
| `from . import views` | "Views module." |
| `path("", views.payment_list, name="payment_list")` | "`/payments/` → dashboard." |
| `path("create/", views.create_payment, name="create_payment")` | "`/payments/create/` → form." |
| `path("json/", views.payments_json, name="payments_json")` | "`/payments/json/` → JSON API." |
| `path("retry/<int:failed_task_id>/", views.retry_task, name="retry_task")` | "`/payments/retry/<id>/` → retry." `<int:...>` = integer URL param. |


---

### Templates

#### `templates/payments/form.html`

```html
<!DOCTYPE html>
<html>
<head>
  <title>Create Payment</title>
  <style>...</style>
</head>
<body>
  <h1>Create Payment</h1>
  <p>Enter an amount. The payment will be processed in the background.</p>

  {% if error %}
    <div class="error">{{ error }}</div>
  {% endif %}

  <form method="post">
    {% csrf_token %}
    <label>Amount (USD): <input type="number" step="0.01" name="amount" required></label>
    <button type="submit">Create Payment</button>
  </form>

  <p><a href="{% url 'payment_list' %}">← Back to dashboard</a></p>
</body>
</html>
```

**Line by line:**


| Line | Meaning |
|------|---------|
| `<!DOCTYPE html>` | "HTML5 declaration." |
| `<style>...</style>` | "Internal CSS." |
| `<h1>Create Payment</h1>` | "Large heading." |
| `{% if error %}` | "If `error` was passed..." |
| `<div class="error">{{ error }}</div>` | "...show it." |
| `{% endif %}` | "End if." |
| `<form method="post">` | "POST form." |
| `{% csrf_token %}` | **"CSRF token."** Without it, Django rejects POST. |
| `<input type="number" step="0.01" name="amount" required>` | "Amount, decimal, required." |
| `<button type="submit">Create Payment</button>` | "Submit button." |
| `<a href="{% url 'payment_list' %}">...</a>` | "Back link via URL name." |


#### `templates/payments/dlq_dashboard.html` (key parts)

```html
{% csrf_token %}
```

**Top of body:** "Render CSRF token always." Outside any form, for JS.

```html
{% for p in payments %}
  <tr>...</tr>
{% empty %}
  <tr><td colspan="4" class="empty">No payments yet.</td></tr>
{% endfor %}
```

"Loop over payments. `{% empty %}` handles the empty case."

```html
<button onclick="retryTask({{ f.id }})">Retry</button>
```

"Retry button. `onclick` = 'when clicked, call `retryTask` with this row's ID'."

```javascript
const csrftoken = document.querySelector('[name=csrfmiddlewaretoken]').value;
```

"Read CSRF token from the hidden input."

```javascript
fetch(..., { method: "POST", headers: { "X-CSRFToken": csrftoken } })
```

**"POST request with CSRF token in header."** Standard Django AJAX approach.

```javascript
setInterval(async () => { ... }, 2000);
```

"Every 2000ms (2s)."

```javascript
data.payments.map(p => ...).join("")
```

"Map each payment to a `<tr>`, concatenate."

---

## 🧪 Part 7: Troubleshooting

### Issue 1: Task fails but doesn't appear in DLQ

**Cause:** `apps.py` not configured, or signal handler not registered.

**Fix:** Ensure `payments/apps.py` `ready()` contains `from . import tasks`.

### Issue 2: 403 CSRF error on Retry button

**Cause:** CSRF token not sent.

**Fix:** Ensure `{% csrf_token %}` is in the template, and JS sends it in `X-CSRFToken` header.

### Issue 3: Worker dlq receives no tasks

**Cause:** `CELERY_TASK_ROUTES` not configured.

**Fix:** Ensure `"payments.tasks.retry_failed_payment": {"queue": "dlq"}` is in `settings.py`.

### Issue 4: `Error 10061 connecting to localhost:6379`

**Cause:** Redis off.

**Fix:** Run `memurai-cli ping`. If no `PONG`, start Redis.

---

## 🧠 Part 8: Summary

1. **DLQ** = queue for permanently failed tasks.
2. **Transient errors** = retried (`ConnectionError`, `TimeoutError`).
3. **Permanent errors** = not retried (`ValueError`). Goes to DLQ.
4. **`autoretry_for=(ConnectionError, TimeoutError)`** = only these retry.
5. **`task_failure` signal** = fires when a task fails.
6. **`@task_failure.connect`** = decorator to connect a handler.
7. **`apps.py` + `ready()`** = where the handler is registered. `from . import tasks` is required.
8. **`get_or_create`** = prevents duplicate DLQ rows.
9. **`task_revoke`** = cancel a task. `revoke()` for queue, `revoke(terminate=True)` to stop running.
10. **This pattern is industry standard** — every payment, email, or sensitive processing system uses DLQ.

---

## ⚠️ Part 9: Security Note

Development defaults. For production:


| Setting | Current (dev) | Production requirement |
|---------|---------------|------------------------|
| `SECRET_KEY` | Django default | Random secret in `.env` |
| `DEBUG` | `True` | `False` |
| `ALLOWED_HOSTS` | Default | Your real domain |
| Redis auth | None | Password + `bind 127.0.0.1` |
| User auth | None | `login_required` |


**Covered in Lessons 28–32 (Deployment).**

---

## ⏭ Part 10: Next Lesson

**Lesson 10 — Monitoring with Flower**

File: `en/10-flower-monitoring/README.md`

**Before next lesson:** rebuild `projects/09-payment-with-dlq` from scratch and type the code yourself.
