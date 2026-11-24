[🇮🇷 فارسی](/fa/05-idempotency-and-acks-late/README.md)

# Lesson 5 — Idempotency and task_acks_late

## 🎯 Goal

By the end of this lesson:

- You'll understand what **Idempotency** is — with everyday examples, not just technical ones.
- You'll understand why, in payment systems, a single duplicate execution is a **disaster**.
- You'll meet **`task_acks_late`** and see how it prevents lost tasks.
- You'll understand **`worker_prefetch_multiplier=1`** and why it's mandatory for payments.
- You'll meet the **three layers of protection** against duplicate execution: idempotency key, `unique constraint`, and `get_or_create`.
- You'll understand the code of Project 05 **line by line**.
- You'll know where to use this pattern in production and where not to.

**Prerequisite:** Read this lesson after Lesson 4. If you skipped Project 04, go back and finish it first.

---

## 📖 Part 1: What Is Idempotency? (with everyday examples)

### A Simple Story

Imagine you're texting a friend: "Pick me up at 7". The message sends, but your phone shows "failed to send". You send it again. Now your friend receives **two identical messages**.

For a text message, that's harmless. But imagine the message was "Top up my phone with $10". If it arrives twice and runs twice, **$20** is deducted. Disaster!

**Idempotency means:** an operation, **no matter how many times it's sent**, should only take effect **once**.

### Idempotent vs Non-idempotent Operations

| Operation | Idempotent? | Why? |
|-----------|-------------|------|
| "Set my balance to $1,000" | ✅ Yes | Run twice → still $1,000 |
| "Add $100 to my balance" | ❌ No | Run twice → $200 added |
| "Open the door" | ✅ Yes | Open twice → still open |
| "Open the door by 10 degrees" | ❌ No | Run twice → opened 20 degrees |
| "Save this file with this content" | ✅ Yes | Twice → same content |
| "Append this line to the file" | ❌ No | Twice → two lines |

### Why This Matters in Celery

Celery **does not** guarantee that a task runs exactly once. Multiple reasons:

1. **Retry after failure:** if the task fails, Celery retries. Maybe the first attempt **actually ran** but the result wasn't saved.
2. **Worker crash:** if a Worker crashes mid-task, the message may be delivered to another Worker.
3. **`visibility_timeout`:** if a task takes longer than this, Redis assumes the Worker is dead and re-delivers the task.
4. **Prefetch:** a Worker grabs multiple tasks in advance. If it crashes, all are re-delivered.

**Conclusion:** we must write tasks so that **even if they run multiple times, they only take effect once**. That's idempotency.

---

## 📖 Part 2: The Three Layers of Protection

Production systems use **all three layers** simultaneously. Each alone is incomplete, but together they form a strong shield.

### Layer 1: Idempotency Key

Imagine a tracking code for each payment. If the same code comes again, the system knows it's a duplicate.

In Project 05, we generate a `UUID` and give it to each payment attempt:

```python
idempotency_key = str(uuid.uuid4())
```

This key is stored in the database. Before any processing, we check if it's been seen before.

### Layer 2: `unique=True` (database guarantee)

Even if our Python logic has a bug and checks twice, the **database** acts as the last line of defense:

```python
idempotency_key = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
```

`unique=True` means even if two Workers try to create two rows with the same key **simultaneously**, the database rejects one. This is an **atomic guarantee**.

### Layer 3: `get_or_create` (atomic operation)

`get_or_create` is a Django helper that acts **all-or-nothing**: it returns the existing row, or creates a new one — with no race condition.

```python
attempt, created = PaymentAttempt.objects.get_or_create(
    idempotency_key=idempotency_key,
    defaults={"order": order, "success": True},
)
```

If `created=True`, a new row was created. If `False`, the row already existed.

### Why all three?

| Layer | What it solves | If missing |
|-------|----------------|------------|
| Idempotency Key | App logic catches duplicates | Every call fully processes |
| `unique=True` | Database-level guarantee | Race condition can create two rows |
| `get_or_create` | Atomic operation, no race | Two Workers race; one gets IntegrityError |

---

## 📖 Part 3: `task_acks_late` — Preventing Lost Tasks

### What Is ACK?

When a Worker takes a task from the queue, it must tell the queue "I got it". This is called **ACK** (Acknowledge).

Imagine a courier picking up a package. The warehouse has two options:

**Option 1 (early ACK):** the courier signs "picked up, remove from warehouse" the moment they grab it. If they crash on the way, the package is lost. **The warehouse has no backup.**

**Option 2 (late ACK):** the courier takes the package, delivers it, and **then** signs "delivered". If they crash on the way, the warehouse knows it wasn't delivered and sends another.

Celery defaults to **Option 1** (`acks_early`). For payments and inventory, we want **Option 2**.

### Enabling `acks_late`

In `settings.py`:

```python
CELERY_TASK_ACKS_LATE = True
```

**What happens now?**

1. Worker takes the task, but **does not ACK**.
2. It executes the task.
3. If it succeeds, **now** it ACKs, and the message is removed from the queue.
4. If the Worker crashes **before ACK**, the queue keeps the message and gives it to another Worker.

### ⚠️ Important Warning

`acks_late` alone is **not enough**! If a task takes longer than `visibility_timeout` in Redis, Redis assumes the Worker is dead and **re-delivers** the task — while the first Worker is still running. Result: **two parallel executions**.

**Solution:** always combine `acks_late` with **idempotency**. If the task runs twice, idempotency ensures only one effect.

---

## 📖 Part 4: `worker_prefetch_multiplier=1` — Preventing Dangerous Prefetch

### What Is Prefetch?

By default, each Worker grabs **multiple tasks** at once so it can move to the next quickly. That's good for performance.

But for payments, it's **dangerous**:

Imagine a Worker prefetches 10 payment tasks. Suddenly it crashes. All 10 must be re-delivered. If each was **already started** (but not ACKed), 10 duplicate payments could occur.

**Solution:** `worker_prefetch_multiplier=1`

```python
CELERY_WORKER_PREFETCH_MULTIPLIER = 1
```

**Meaning:** each Worker grabs **only one task at a time**. It waits for the current to finish, then grabs the next.

**Cost:** slightly lower throughput. For payments, it's worth it.

### `task_reject_on_worker_lost`

```python
CELERY_TASK_REJECT_ON_WORKER_LOST = True
```

**Meaning:** if a Worker suddenly dies (power cut), **reject** the task and return it to the queue. This works with `acks_late`.

---

## 📖 Part 5: `transaction.atomic()` — All-or-Nothing

### The Transaction Concept

Imagine transferring money from account A to B. Two steps:

1. Deduct from A.
2. Add to B.

If step 1 succeeds but step 2 fails, **money left A but never reached B**. It's lost in the air!

A **transaction** means: either **both** happen, or **neither**.

In Django:

```python
with transaction.atomic():
    attempt, created = PaymentAttempt.objects.get_or_create(...)
    order.status = Order.Status.PAID
    order.save(update_fields=["status"])
```

Every operation inside `with` either all succeed or all roll back.

---

## 📖 Part 6: When to Use This Pattern

This pattern (Idempotency + `acks_late` + `prefetch=1` + `transaction.atomic`) isn't needed for every task. Only for tasks where **duplicate execution is a disaster**.

### 🟢 Mandatory cases

| Use case | Why? |
|----------|------|
| **Payments** | Double-charging = disaster |
| **Stock deduction** | Double-deduct = one item sold to two people |
| **Send order to warehouse** | Double-send = two packages to one customer |
| **Transfer between accounts** | Double = money moved twice |
| **Loyalty points** | Double = fraud |
| **Send confirmation email** | Double = user confusion |
| **Paid external API call** | Double = double cost |

### 🔴 Cases where simple idempotency suffices (without `acks_late`)

| Use case | Why? |
|----------|------|
| **PDF report generation** | Two files = just extra disk |
| **Image processing** | Twice → same result |
| **Clear cache** | Twice = once |
| **Logging** | Two logs instead of one, not critical |

### Golden rule

**If duplicate execution causes "loss of money, inventory, or credibility" → use this pattern.**

If it only creates "extra work" or "extra file" → simple idempotency suffices.

---

## 🧪 Part 7: Project 05 Code, Line by Line

### `requirements.txt`

```text
Django==5.0.6
celery==5.4.0
redis>=6.1.0
packaging==24.2
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `Django==5.0.6` | Django web framework, **exactly** version 5.0.6. |
| `celery==5.4.0` | Celery, exactly 5.4.0. |
| `redis>=6.1.0` | Redis client, **at least** 6.1.0. `>=` because `kombu` requires 6.1.0+. |
| `packaging==24.2` | Small helper used by `kombu` for version comparison. |

---

### `config/celery.py` (new)

```python
import os
from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

app = Celery("config")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

app.conf.broker_connection_retry_on_startup = True
```

**Line by line (repeated intentionally):**

| Line | Explanation |
|------|-------------|
| `import os` | The `os` module for environment variables. |
| `from celery import Celery` | Import the `Celery` class. |
| `os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")` | **Critical.** Tells Python: "If Django settings module isn't set, use `config.settings`." Needed because Celery starts before Django. |
| `app = Celery("config")` | Create the Celery instance named `app`. |
| `app.config_from_object("django.conf:settings", namespace="CELERY")` | Read config from Django settings, only keys starting with `CELERY_`. |
| `app.autodiscover_tasks()` | Scan installed apps for `tasks.py`. **Without this, Celery doesn't recognize your tasks.** |
| `app.conf.broker_connection_retry_on_startup = True` | Retry Broker connection at startup. |

---

### `config/__init__.py` (edit existing)

```python
from .celery import app as celery_app

__all__ = ("celery_app",)
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `from .celery import app as celery_app` | Import `app` from `celery.py`, rename to `celery_app`. |
| `__all__ = ("celery_app",)` | Standard Python variable ensuring this module is executed at Django startup. **Without it, Celery never loads.** |

---

### `config/settings.py` (changes)

**Change 1:** Add to `INSTALLED_APPS`:

```python
"orders",
```

**Explanation:** Register the `orders` app. Without this, Django doesn't know the app, and Celery can't find `tasks.py`.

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

# ===== Reliability (critical for payments) =====
CELERY_TASK_ACKS_LATE = True
CELERY_WORKER_PREFETCH_MULTIPLIER = 1
CELERY_TASK_REJECT_ON_WORKER_LOST = True

# ===== Task state tracking =====
CELERY_TASK_TRACK_STARTED = True
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `CELERY_BROKER_URL = "redis://localhost:6379/0"` | Broker URL: Redis, localhost, port 6379, **DB 0** (queue). |
| `CELERY_RESULT_BACKEND = "redis://localhost:6379/1"` | Result Backend: **DB 1** (results). Separate from queue. |
| `CELERY_ACCEPT_CONTENT = ["json"]` | Only JSON (safe, unlike pickle). |
| `CELERY_TASK_SERIALIZER = "json"` | Tasks serialized as JSON. |
| `CELERY_RESULT_SERIALIZER = "json"` | Results stored as JSON. |
| `CELERY_TIMEZONE = "Asia/Tehran"` | Celery's timezone. |
| `CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True` | Retry at startup. |
| `CELERY_TASK_ACKS_LATE = True` | **Most important line of this project.** ACK **after** success, not before. Prevents task loss on Worker crash. |
| `CELERY_WORKER_PREFETCH_MULTIPLIER = 1` | Each Worker grabs **only one task at a time**. Prevents prefetch loss. **Mandatory for payments.** |
| `CELERY_TASK_REJECT_ON_WORKER_LOST = True` | If Worker suddenly dies, **reject** the task and return it to queue. |
| `CELERY_TASK_TRACK_STARTED = True` | Enables the `STARTED` state. |

---

### `config/urls.py` (edit existing)

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("orders/", include("orders.urls")),
]
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `from django.contrib import admin` | Admin panel. |
| `from django.urls import path, include` | `path` for routes, `include` to pull in another app's URLs. |
| `path("admin/", admin.site.urls),` | `/admin/` → admin. |
| `path("orders/", include("orders.urls")),` | Anything starting with `orders/` → `orders/urls.py`. |

---

### `orders/models.py` (new)

```python
import uuid

from django.db import models


class Order(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        PAID = "paid", "Paid"
        FAILED = "failed", "Failed"

    order_number = models.CharField(max_length=32, unique=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.PENDING
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order {self.order_number} - {self.status}"


class PaymentAttempt(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="attempts")
    idempotency_key = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    success = models.BooleanField(default=False)
    error_message = models.TextField(blank=True)
    attempted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Attempt for {self.order.order_number} - success={self.success}"
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `import uuid` | For generating unique IDs. UUID = a random string like `a1b2c3d4-...` with practically zero collision chance. |
| `from django.db import models` | Django models module. Each model = a database table. |
| `class Order(models.Model):` | Order model. |
| `class Status(models.TextChoices):` | Enum for order status. `TextChoices` is a Django helper that defines `(value, label)` pairs. |
| `PENDING = "pending", "Pending"` | `value` stored in DB, `label` shown in admin. |
| `PAID = "paid", "Paid"` | Paid status. |
| `FAILED = "failed", "Failed"` | Failed status. |
| `order_number = models.CharField(max_length=32, unique=True)` | Order number. `unique=True` means two orders can't share a number. |
| `amount = models.DecimalField(max_digits=10, decimal_places=2)` | Amount. **Why `DecimalField` not `FloatField`?** `FloatField` has rounding errors (`0.1 + 0.2` → `0.30000004`). `DecimalField` doesn't. |
| `status = models.CharField(max_length=16, choices=Status.choices, default=Status.PENDING)` | Order status. `choices` restricts to enum values. `default` = new orders start as PENDING. |
| `created_at = models.DateTimeField(auto_now_add=True)` | Auto-filled at creation. |
| `def __str__(self): ...` | String representation for admin/shell display. |
| `class PaymentAttempt(models.Model):` | **The heart of idempotency.** One row per payment attempt. |
| `order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="attempts")` | Link to order. `CASCADE` = delete attempts when order is deleted. `related_name` allows `order.attempts.all()`. |
| `idempotency_key = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)` | **Idempotency key.** `default=uuid.uuid4` = fresh UUID per row. `unique=True` = **database-level guarantee**. `editable=False` = not editable in admin. |
| `success = models.BooleanField(default=False)` | Whether the attempt succeeded. |
| `error_message = models.TextField(blank=True)` | Error message if failed. `blank=True` allows empty. |
| `attempted_at = models.DateTimeField(auto_now_add=True)` | Timestamp of the attempt. |

---

### `orders/tasks.py` (new)

```python
import random
import time

from celery import shared_task
from django.db import transaction

from .models import Order, PaymentAttempt


@shared_task(
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_backoff_max=10,
    max_retries=5,
    acks_late=True,
)
def process_payment(self, order_number: str, idempotency_key: str) -> str:
    try:
        order = Order.objects.get(order_number=order_number)
    except Order.DoesNotExist:
        return f"Order {order_number} not found - skipping"

    if order.status == Order.Status.PAID:
        return f"Order {order_number} already paid - skipping (idempotent)"

    existing = PaymentAttempt.objects.filter(idempotency_key=idempotency_key).first()
    if existing and existing.success:
        return f"PaymentAttempt {idempotency_key} already successful - skipping (idempotent)"

    print(f"[Attempt {self.request.retries + 1}] Processing payment for {order_number}")

    time.sleep(2)

    if random.random() < 0.4:
        print(f"[Attempt {self.request.retries + 1}] Simulated gateway failure - will retry")
        raise Exception("Payment gateway temporarily unavailable")

    with transaction.atomic():
        attempt, created = PaymentAttempt.objects.get_or_create(
            idempotency_key=idempotency_key,
            defaults={"order": order, "success": True},
        )
        if not created and attempt.success:
            return f"PaymentAttempt {idempotency_key} already recorded - skipping"

        order.status = Order.Status.PAID
        order.save(update_fields=["status"])

    return f"Order {order_number} paid successfully"
```

**Line by line (complete, with intentional repetition):**

| Line | Explanation |
|------|-------------|
| `import random` | For simulating random gateway failures. `random.random()` returns 0-1. |
| `import time` | For `sleep` (simulating processing time). |
| `from celery import shared_task` | Task decorator. |
| `from django.db import transaction` | `transaction.atomic()` for all-or-nothing database operations. |
| `from .models import Order, PaymentAttempt` | The two models. `.` = current package. |
| `@shared_task(` | Start task decorator. |
| `bind=True,` | First param becomes `self` with `self.request` access. |
| `autoretry_for=(Exception,),` | Auto-retry on any exception. `(Exception,)` is a 1-item tuple — **comma is critical**. |
| `retry_backoff=True,` | Growing delay between retries (0s → 2s → 4s → 8s → 10s). |
| `retry_backoff_max=10,` | Cap the delay at 10s. |
| `max_retries=5,` | Max 5 attempts, then `FAILURE`. |
| `acks_late=True,` | **Key for this project.** ACK after success, not before execution. |
| `def process_payment(self, order_number: str, idempotency_key: str) -> str:` | Task definition. `self` because of `bind=True`. Two inputs: order number, idempotency key. Returns string. |
| `try: order = Order.objects.get(order_number=order_number)` | Fetch the order. `get()` returns exactly one row or raises. |
| `except Order.DoesNotExist: return f"Order ... not found - skipping"` | **Idempotency layer 0.** If order was deleted, exit gracefully. |
| `if order.status == Order.Status.PAID: return ...` | **Idempotency layer 1.** If already paid, skip. **This is what made our second test task return in 4ms.** |
| `existing = PaymentAttempt.objects.filter(idempotency_key=idempotency_key).first()` | **Idempotency layer 2.** Check if this key was seen. `filter()` gets all matches, `.first()` takes the first (or `None`). |
| `if existing and existing.success: return ...` | If the previous attempt was successful, exit. |
| `print(f"[Attempt {self.request.retries + 1}] Processing payment for {order_number}")` | Log attempt number. `retries` starts at 0, so `+1` for display. **This line only runs for NEW tasks** — layers 1-2 filter duplicates. |
| `time.sleep(2)` | Simulate 2s processing. |
| `if random.random() < 0.4:` | 40% chance of gateway failure. |
| `print(...)` | Log the failure. |
| `raise Exception("...")` | Raise. Celery (via `autoretry_for`) will retry. |
| `with transaction.atomic():` | **Start a DB transaction.** All-or-nothing. Rollback on any error. |
| `attempt, created = PaymentAttempt.objects.get_or_create(` | **Heart of idempotency at DB level.** Find or create. `created=True` if new, `False` if existing. **Atomic:** two concurrent Workers, only one succeeds (thanks to `unique=True`). |
| `idempotency_key=idempotency_key,` | The key to search/create. |
| `defaults={"order": order, "success": True},` | Values if creating. Ignored if existing. |
| `if not created and attempt.success: return ...` | **Idempotency layer 3.** If existing and successful, exit. (Rarely hit — layer 1 usually catches it.) |
| `order.status = Order.Status.PAID` | Mark order as paid. |
| `order.save(update_fields=["status"])` | Save only the status field (more efficient). |
| `return f"Order {order_number} paid successfully"` | Return success message. Stored in Result Backend. |

---

### `orders/views.py` (new)

```python
import uuid

from celery.result import AsyncResult
from django.http import JsonResponse
from django.shortcuts import render, redirect

from .models import Order
from .tasks import process_payment


def create_order(request):
    if request.method == "POST":
        amount = request.POST.get("amount", "").strip()
        if not amount:
            return render(request, "orders/form.html", {"error": "Amount is required."})

        order_number = f"ORD-{uuid.uuid4().hex[:8].upper()}"
        order = Order.objects.create(order_number=order_number, amount=amount)

        idempotency_key = str(uuid.uuid4())

        task = process_payment.delay(order.order_number, idempotency_key)
        return redirect("order_status", task_id=task.id)

    return render(request, "orders/form.html")


def order_status(request, task_id):
    return render(request, "orders/status.html", {"task_id": task_id})


def task_status_json(request, task_id):
    result = AsyncResult(task_id)
    state = result.state

    payload = {"state": state, "ready": result.ready()}

    if state == "PENDING":
        payload["message"] = "Payment task queued..."
    elif state == "STARTED":
        payload["message"] = "Processing payment..."
    elif state == "RETRY":
        payload["message"] = "Gateway unavailable, retrying..."
    elif state == "SUCCESS":
        payload["message"] = result.result
    elif state == "FAILURE":
        payload["message"] = "Payment failed."
        payload["error"] = str(result.info)
    else:
        payload["message"] = f"State: {state}"

    return JsonResponse(payload)
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `import uuid` | For `order_number` and `idempotency_key`. |
| `from celery.result import AsyncResult` | To read task state. |
| `from django.http import JsonResponse` | For JSON responses. |
| `from django.shortcuts import render, redirect` | Render templates, redirect. |
| `from .models import Order` | Order model. |
| `from .tasks import process_payment` | The task. |
| `def create_order(request):` | Order creation view. |
| `if request.method == "POST":` | Form submitted. |
| `amount = request.POST.get("amount", "").strip()` | Get amount, strip whitespace. |
| `if not amount: return render(..., {"error": ...})` | Re-render with error if empty. |
| `order_number = f"ORD-{uuid.uuid4().hex[:8].upper()}"` | Random order number like `ORD-A1B2C3D4`. |
| `order = Order.objects.create(order_number=order_number, amount=amount)` | Create the order. |
| `idempotency_key = str(uuid.uuid4())` | **Unique idempotency key** for this attempt. |
| `task = process_payment.delay(order.order_number, idempotency_key)` | Enqueue the task. |
| `return redirect("order_status", task_id=task.id)` | Redirect with `task_id`. |
| `return render(request, "orders/form.html")` | On GET, show empty form. |
| `def order_status(request, task_id):` | Status page view. |
| `return render(..., {"task_id": task_id})` | Render with `task_id`. |
| `def task_status_json(request, task_id):` | JSON endpoint polled by the browser. |
| `result = AsyncResult(task_id)` | Read state from Result Backend. |
| `state = result.state` | Current state. |
| `payload = {"state": state, "ready": result.ready()}` | Initial response. |
| `if state == "PENDING": ...` | Messages per state. |
| `return JsonResponse(payload)` | Return as JSON. |

---

### `orders/urls.py` (new)

```python
from django.urls import path
from . import views

urlpatterns = [
    path("", views.create_order, name="create_order"),
    path("status/<str:task_id>/", views.order_status, name="order_status"),
    path("status/<str:task_id>/json/", views.task_status_json, name="task_status_json"),
]
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `from django.urls import path` | `path` helper. |
| `from . import views` | The views module. |
| `path("", views.create_order, name="create_order")` | `/orders/` → form view. |
| `path("status/<str:task_id>/", ...)` | `/orders/status/<id>/` → status page. |
| `path("status/<str:task_id>/json/", ...)` | JSON endpoint. |

---

### `templates/orders/form.html` (new)

```html
<!DOCTYPE html>
<html>
<head>
  <title>Create Order</title>
  <style>
    body { font-family: sans-serif; max-width: 500px; margin: 50px auto; padding: 20px; }
    label { display: block; margin-top: 15px; font-weight: bold; }
    input { padding: 8px; width: 100%; box-sizing: border-box; }
    button { margin-top: 20px; padding: 10px 20px; background: #0066cc; color: white; border: none; border-radius: 4px; cursor: pointer; font-size: 1em; }
    button:hover { background: #0055aa; }
    .error { color: red; padding: 10px; background: #fdd; border-radius: 4px; margin-bottom: 20px; }
  </style>
</head>
<body>
  <h1>Create Order</h1>
  <p>Enter an amount. The payment will be processed in the background with idempotency protection.</p>

  {% if error %}
    <div class="error">{{ error }}</div>
  {% endif %}

  <form method="post">
    {% csrf_token %}
    <label>Amount (USD): <input type="number" step="0.01" name="amount" required></label>
    <button type="submit">Create Order & Pay</button>
  </form>
</body>
</html>
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `<!DOCTYPE html>` | HTML5 declaration. |
| `<style>...</style>` | Internal CSS. `body { max-width: 500px; margin: 50px auto; }` centers the page. |
| `<h1>Create Order</h1>` | Page title. |
| `{% if error %}` | Django template tag. |
| `<div class="error">{{ error }}</div>` | Show error if passed. |
| `<form method="post">` | POST form. |
| `{% csrf_token %}` | CSRF token. **Without it, Django rejects POST.** |
| `<input type="number" step="0.01" name="amount" required>` | Number input with 2 decimals. `required` = must fill. |
| `<button type="submit">Create Order & Pay</button>` | Submit. |

---

### `templates/orders/status.html` (new)

```html
<!DOCTYPE html>
<html>
<head>
  <title>Payment Status</title>
  <style>
    body { font-family: sans-serif; max-width: 600px; margin: 50px auto; padding: 20px; }
    .status-box { padding: 20px; border-radius: 5px; margin-bottom: 20px; font-size: 1.1em; }
    .pending { background: #fff3cd; color: #856404; }
    .retry { background: #ffe5cc; color: #b35c00; }
    .success { background: #d4edda; color: #155724; }
    .failure { background: #f8d7da; color: #721c24; }
    code { background: #f0f0f0; padding: 2px 6px; border-radius: 3px; }
  </style>
</head>
<body>
  <h1>Payment Status</h1>
  <p>Task ID: <code>{{ task_id }}</code></p>

  <div id="status" class="status-box pending">Connecting...</div>

  <p style="margin-top: 30px;"><a href="{% url 'create_order' %}">← Create another order</a></p>

  <script>
    const taskId = "{{ task_id }}";
    const statusDiv = document.getElementById("status");

    function setStatus(state, message) {
      statusDiv.className = "status-box " + (
        state === "SUCCESS" ? "success" :
        state === "FAILURE" ? "failure" :
        state === "RETRY" ? "retry" : "pending"
      );
      statusDiv.textContent = `State: ${state} — ${message}`;
    }

    async function poll() {
      try {
        const response = await fetch(`/orders/status/${taskId}/json/`);
        const data = await response.json();
        setStatus(data.state, data.message);

        if (data.ready) return;
        setTimeout(poll, 1500);
      } catch (err) {
        statusDiv.textContent = `Error: ${err.message}`;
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
| `.status-box { ... }` | Base status box class. |
| `.pending`, `.retry`, `.success`, `.failure` | Color classes per state. |
| `<div id="status" ...>` | Status box. |
| `<a href="{% url 'create_order' %}">` | Link via URL name (not hardcoded). |
| `const taskId = "{{ task_id }}"` | `task_id` from template. |
| `function setStatus(state, message)` | Update UI helper. |
| `statusDiv.className = "status-box " + (...)` | Set CSS class based on state. |
| `async function poll()` | Async polling. |
| `const response = await fetch(...)` | HTTP request. |
| `const data = await response.json()` | Parse JSON. |
| `setStatus(...)` | Update UI. |
| `if (data.ready) return;` | Stop polling when done. |
| `setTimeout(poll, 1500);` | Poll again in 1.5s. |
| `poll();` | Start. |

---

## 🚀 Part 8: Running and Testing

### Step 1: Install and migrate

```powershell
cd projects/05-idempotent-payment
python -m venv .venv
.venv\Scripts\Activate.ps1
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

**Expected:**

```
[tasks]
  . orders.tasks.process_payment
  . orders.tasks.process_payment_without_acks_late_demo
```

### Step 4: Happy Path

1. Open `http://127.0.0.1:8000/orders/`
2. Enter an amount (e.g., `99.99`)
3. Click **Create Order & Pay**

**Expected:** state `PENDING` → `STARTED` → `SUCCESS` (or `RETRY` on simulated failure).

### Step 5: Idempotency Test (the most important)

**Open a third terminal:**

```bash
python manage.py shell
```

Inside:

```python
import uuid
from orders.models import Order
from orders.tasks import process_payment

order = Order.objects.create(order_number=f"TEST-{uuid.uuid4().hex[:6]}", amount=10)
key = str(uuid.uuid4())

r1 = process_payment.delay(order.order_number, key)
r2 = process_payment.delay(order.order_number, key)

print("Task 1:", r1.id)
print("Task 2:", r2.id)
```

**Expected in the Worker terminal:**

**First task:**
- `received`
- `[Attempt 1] Processing payment for TEST-...`
- `succeeded in ~4s: 'Order TEST-... paid successfully'`

**Second task (same key):**
- `received`
- ⚠️ **No `[Attempt 1]` line**
- `succeeded in ~0.005s: 'Order TEST-... already paid - skipping (idempotent)'`

**What this proves:**
1. **Second task returned in milliseconds** — it skipped `time.sleep(2)` and payment logic.
2. **No `[Attempt 1]` printed** — idempotency layers caught the duplicate.
3. **`already paid - skipping` message** — logic detected prior completion.

---

## ✅ Part 9: Success Checklist

- [ ] `redis-cli ping` → `PONG`
- [ ] Worker starts and discovers both tasks
- [ ] **Test 1** (new order): `PENDING` → `STARTED` → `SUCCESS`
- [ ] **Test 2** (idempotency): second task has **no `[Attempt 1]`** and returns in milliseconds
- [ ] Second task returns `already paid - skipping`
- [ ] `CELERY_TASK_ACKS_LATE=True` and `CELERY_WORKER_PREFETCH_MULTIPLIER=1` in `settings.py`
- [ ] Only **one** `PaymentAttempt` row for the test order

---

## 🧪 Part 10: Troubleshooting

### Issue 1: Worker only shows `received`

**Fix:** add `--pool=solo` on Windows.

### Issue 2: `[Attempt 1]` printed on the second task too

**Cause:** idempotency key not passed correctly, or different keys for two tasks.

**Fix:** ensure `key` is created once and reused for both tasks.

### Issue 3: `IntegrityError: duplicate key value violates unique constraint`

**Cause:** shouldn't happen normally. `get_or_create` handles races.

**Fix:** verify `unique=True` is in place. Re-run `migrate`.

### Issue 4: `CELERY_TASK_ACKS_LATE` not applied

**Cause:** old Worker still running.

**Fix:** `Ctrl+C` and restart the Worker.

---

## 🧠 Part 11: Summary and Key Concepts

1. **Idempotency:** re-running produces the same result as running once.
2. **Celery does NOT guarantee exactly-once.** Due to retry, Worker crash, `visibility_timeout`, and prefetch.
3. **Three layers of protection:**
   - Idempotency Key (logic-level detection)
   - `unique=True` (database guarantee)
   - `get_or_create` (atomic operation)
4. **`task_acks_late=True`:** ACK after success, not before.
5. **`worker_prefetch_multiplier=1`:** one task at a time per Worker.
6. **`task_reject_on_worker_lost=True`:** re-queue if Worker dies.
7. **`transaction.atomic()`:** all-or-nothing DB operations.
8. **Mandatory for critical tasks:** payments, inventory, transfers, order dispatch.
9. **For non-critical tasks, simple idempotency suffices:** PDF reports, image processing, cache clearing.
10. **Stripe, PayPal, and all payment gateways use this pattern.**

---

## ⚠️ Part 12: Security Note

Development defaults. For production:

| Setting | Current (dev) | Production requirement |
|---------|---------------|------------------------|
| `SECRET_KEY` | Django default | Random secret in `.env` |
| `DEBUG` | `True` | `False` |
| `ALLOWED_HOSTS` | Default | Your real domain |
| Redis auth | None | Password + `bind 127.0.0.1` |
| Payment gateway | Simulated | Real gateway (Stripe, etc.) |
| User auth | None | Verify user owns the order |

**Important security note:** anyone with a `task_id` can read that payment's state. In production, verify the user has access to the order.

**Where we cover it:** **Lessons 28–32 (Deployment chapter)**.

**Already protected:** `.gitignore` includes `.env`.

---

## ⏭ Part 13: Next Lesson

**Lesson 6 — Canvas: Chain, Group, and Chord**

File: `en/06-canvas-chains-groups-chords/README.md`

In the next lesson:

- Chain tasks **sequentially**.
- Group tasks **in parallel**.
- Run a **final callback** after all complete (Chord).
- Build a real project: **multi-step order processing** (stock check → reserve → pay → notify).

**Before next lesson:** try rebuilding `projects/05-idempotent-payment` from scratch and type the code yourself (do not copy-paste). Repetition makes concepts stick.
