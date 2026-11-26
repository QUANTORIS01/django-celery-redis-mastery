[🇮🇷 فارسی](/fa/06-canvas-chains-groups-chords/README.md)

# Lesson 6 — Canvas: Chain, Group, and Chord

## 🎯 Goal

By the end of this lesson:

- You'll understand what **Canvas** is and why a single task isn't enough.
- You'll meet the three core Canvas concepts: **Chain**, **Group**, **Chord**.
- You'll understand why task execution order matters in Canvas.
- You'll fully grasp the classic **`.s()` vs `.si()`** bug — the very bug we hit in this project.
- You'll meet `link_error` and see how to handle errors in Canvas.
- You'll understand the code of Project 06 **line by line**.
- You'll know when to use Chain, Group, or Chord.

**Prerequisite:** Read this lesson after Lesson 5. If you skipped Project 05, go back and finish it first.

---

## 📖 Part 1: What Is Canvas? (in plain words)

### A Simple Definition

**Canvas means "workflow blueprint".** Instead of wiring tasks manually, you define **a blueprint** once and Celery runs it.

### Why Canvas?

Until now (Lessons 1–5), we called each task **separately**:

```python
send_welcome_email.delay(email)
```

One task, one job, done. But in the real world, a big job usually has **multiple stages**. For example:

- **Order processing:** stock check → pricing → reserve → payment → confirmation
- **Image processing:** fetch file → resize → watermark → upload to cloud → notify
- **Web scraping:** fetch page → extract data → clean → save → report

If you call these **manually**, two problems:

**Problem 1: Callback hell**
Each task calls the next at its end. If one fails, the rest stop silently. Reordering requires edits everywhere.

**Problem 2: Parallel coordination**
If you want 3 stages in parallel and a final callback when all complete, you must manage counters and locks yourself. Complex and bug-prone.

**Canvas solves both.** You define the blueprint once, Celery handles execution, coordination, and error handling.

### The Three Core Canvas Concepts

| Concept | In plain words | Everyday analogy |
|---------|----------------|------------------|
| **Chain** | Tasks back to back | Dominoes |
| **Group** | Tasks in parallel | Multiple workers running separate jobs |
| **Chord** | Parallel, then reduce | Restaurant kitchen (parallel dishes, then waiter serves all together) |

---

## 📖 Part 2: Chain — Back to Back

### Analogy: Dominoes

Imagine a line of dominoes. **The first falls, then the second, then the third.** Order is preserved exactly.

### Key property

**The output of each stage automatically becomes the input of the next.**

```python
from celery import chain

result = chain(
    step_one.s(arg1),
    step_two.s(),
    step_three.s(),
).apply_async()
```

**What happens?**

1. `step_one(arg1)` runs → output is `X`.
2. `X` automatically goes to `step_two` → output is `Y`.
3. `Y` goes to `step_three` → output is `Z`.
4. Final result is `Z`.

**Important:** `step_two.s()` has **no args** because its arg comes from the previous stage.

### Real example in this project

```python
chain(
    reserve_stock.s(order_id),      # ← receives pricing output
    charge_payment.s(order_id),     # ← receives reserve output
    send_confirmation.s(order_id),  # ← receives charge output
)
```

---

## 📖 Part 3: Group — Parallel

### Analogy: Multiple Workers

Imagine three employees. On one day, you give each a separate job: **they start together, each finishes at their own pace.**

### Key property

**All tasks start together. All results are collected into a list.**

```python
from celery import group

result = group(
    check_stock.s(product_1),
    check_stock.s(product_2),
    check_stock.s(product_3),
).apply_async()

print(result.get())  # [r1, r2, r3]
```

**Important:** Group doesn't guarantee which finishes first. It just says "run all and collect results".

### Real example in this project

```python
stock_checks = group(
    check_stock.s(order_id, 101),
    check_stock.s(order_id, 102),
    check_stock.s(order_id, 103),
)
```

3 stock checks, **in parallel**. 3 seconds total instead of 9.

---

## 📖 Part 4: Chord — Parallel, Then Reduce

### Analogy: Restaurant Kitchen

Imagine 5 dishes. Chefs cook **all 5 in parallel**. When **all** are ready, the **waiter serves them all together** to the table.

The waiter can't serve until **all** dishes are ready. Chord behaves exactly like this.

### Key property

**Chord = Group + a final callback**

- Stage 1 (header): parallel tasks
- Stage 2 (body): a task that runs after **all** headers complete and **receives the list of results**

```python
from celery import chord, group

result = chord(
    group(
        fetch_price.s(symbol_1),
        fetch_price.s(symbol_2),
        fetch_price.s(symbol_3),
    ),
    calculate_average.s(),   # ← runs after all
).apply_async()
```

**What happens?**

1. Three `fetch_price` tasks run **in parallel**.
2. **After all three complete**, `calculate_average` runs with the list of results.
3. Final result is `calculate_average`'s output.

**Difference from Group:** Group only collects results; Chord runs a **subsequent** step after all.

### Real example in this project

```python
pricing = chord(
    group(
        calculate_tax.si(order_id),
        apply_discount.si(order_id),
    ),
    aggregate_pricing.s(order_id),   # ← after both
)
```

`calculate_tax` and `apply_discount` in parallel. After both, `aggregate_pricing` receives `[{"tax": 9.99}, {"discount": 5.00}]` and computes the final total.

---

## 📖 Part 5: The Classic `.s()` vs `.si()` Bug

### A serious warning

This is the **most important** section of this lesson. Get it wrong and you'll hit:

```
TypeError: calculate_tax() takes 2 positional arguments but 3 were given
```

We hit this bug while building this project. Let me explain exactly.

### The difference between `.s()` and `.si()`

| Signature | Full name | What it does |
|-----------|-----------|--------------|
| `.s(arg)` | Signature (mutable) | Keeps args **and** also receives the previous stage's result as the first argument. |
| `.si(arg)` | Signature Immutable | Keeps only the args. **Ignores** the previous stage's result. |

### Detailed example

Given:

```python
chain(
    step_a.s(),
    step_b.s(x),
    step_c.si(y),
)
```

**At execution:**

1. `step_a()` runs → result `R_a`
2. `step_b` called with `(R_a, x)` → result `R_b`
3. `step_c` called with `(y)` (note: `R_b` ignored) → result `R_c`

**Rule:**

- Task that **needs the previous result** → `.s()`
- Task that **doesn't need it** → `.si()`

### Why this is critical in Chord

In this project:

```python
chord(
    group(
        calculate_tax.si(order_id),
        apply_discount.si(order_id),
    ),
    aggregate_pricing.s(order_id),
)
```

If we used `.s()`:

1. `stock_checks` finishes → result `[r1, r2, r3]`
2. Celery wants to call `calculate_tax`.
3. Because `.s()` is used, Celery injects the previous result as the first argument.
4. So `calculate_tax` is called with `([r1, r2, r3], order_id)` — **three** args (with `self`).
5. But `calculate_tax(self, order_id)` takes only **two**.
6. → `TypeError: takes 2 positional arguments but 3 were given` — **exactly what we hit!**

**Fix:** `calculate_tax` and `apply_discount` use `.si()` because they don't need `stock_checks`' result.

### Golden rule

**Any task that appears in a `chain` after a `group`/`chord` and doesn't need the previous result → `.si()`**

Ask yourself: **"Does this task need the previous stage's output?"**

- **Yes** → `.s()`
- **No** → `.si()`

---

## 📖 Part 6: `link_error` — Error Handling in Canvas

### Problem

In a long Canvas, if a task fails, what happens to the rest?

Celery doesn't run the rest (they need the previous result). But there's no **error handling** — no log, no notification.

### Solution: `link_error`

`link_error` is an **error callback**: when a task fails, Celery automatically calls this function.

```python
check_stock.s(order_id, product_id).set(
    link_error=handle_workflow_error.s(order_id=order_id)
)
```

**What happens?**

1. `check_stock` runs.
2. If it succeeds → continues, `handle_workflow_error` not called.
3. If it fails → `handle_workflow_error` called automatically with **error info**.

### Signature

```python
@shared_task
def handle_workflow_error(request, exc, traceback, order_id=None):
    ...
```

**The first three args are mandatory:**

| Arg | What it is |
|-----|-----------|
| `request` | Info about the failing task (task_id, args, ...) |
| `exc` | The Exception object (error message) |
| `traceback` | Full traceback |

Later args (`order_id`) are optional and come from `.s(order_id=order_id)`.

---

## 🧪 Part 7: Project 06 Code, Line by Line

Before we start, a friendly reminder:

> **This section is the heart of the lesson.** It's not just about seeing the code — it's about **understanding why we wrote each line**. So wherever you see a technical term, there's a simple example next to it. And wherever a concept is revisited, I'll say "remember from Part X?".

---

### `requirements.txt` — The shopping list

```text
Django==5.0.6
celery==5.4.0
redis>=6.1.0
packaging==24.2
```

**What does this file do?**
Like a **shopping list**. `pip install -r requirements.txt` reads it and installs everything.

**Line by line:**

| Line | Explanation + example |
|------|----------------------|
| `Django==5.0.6` | Django framework, **exactly** version 5.0.6. Double equals (`==`) means "this version, nothing else". |
| `celery==5.4.0` | Celery, exactly 5.4.0. |
| `redis>=6.1.0` | Redis client, **at least** 6.1.0. `>=` means "this or higher". Why not exact? Because `kombu` (Celery's transport library) requires 6.1.0+, so newer versions are fine. |
| `packaging==24.2` | A small helper used by `kombu` for version comparison. |

---

### `config/celery.py` — The brain of Celery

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
It's the **heart of Celery**. Before Celery can execute tasks, it must know **where settings are**, **which packages to use**, and **where tasks live**. All that is defined here.

**Line by line:**

| Line | Explanation + example |
|------|----------------------|
| `import os` | The `os` module (Operating System). Its job: access **environment variables**. |
| `from celery import Celery` | Import **only** the `Celery` class from the `celery` package. `from X import Y` means "from X, bring Y". |
| `os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")` | **The most critical line in this file.** Why? Because Celery starts **before** Django and doesn't know where Django settings live. This line says: "If nobody set Django's settings module, use `config.settings`". `setdefault` means "if already set, don't touch". **Analogy:** like giving the driver the address before going to a party. |
| `app = Celery("config")` | Create a **Celery instance** named `app`. `"config"` is just a name. |
| `app.config_from_object("django.conf:settings", namespace="CELERY")` | Tell Celery: "Read config from **Django settings**, but only keys starting with `CELERY_`". So `CELERY_BROKER_URL` is seen, `SECRET_KEY` is not. **Analogy:** like an employee who only opens letters with a specific stamp. |
| `app.autodiscover_tasks()` | **Without this, Celery doesn't know your tasks.** This line says: "Go scan all installed apps (like `orders`), find `tasks.py`, register them." **Analogy:** like telling a librarian "go search all shelves for red-cover books". |
| `app.conf.broker_connection_retry_on_startup = True` | If the Worker can't reach Broker (Redis) **at startup**, retry instead of crashing. **Analogy:** like a browser that retries when the internet blips, instead of showing an error page. |

---

### `config/__init__.py` — The switch that turns Celery on

```python
from .celery import app as celery_app

__all__ = ("celery_app",)
```

**What does this file do?**
**It guarantees Celery loads the moment Django starts.** Without it, Celery never loads and the Worker doesn't find tasks.

**Line by line:**

| Line | Explanation + example |
|------|----------------------|
| `from .celery import app as celery_app` | From `celery.py` in this package, import `app` and rename to `celery_app`. The dot (`.`) means "this package". `as` means "rename". |
| `__all__ = ("celery_app",)` | A **standard Python variable**. Says: "When someone does `import *`, only import these names". **This line ensures Django executes this file at startup**, so Celery loads. |

**Why is this file critical? (Living example)**

Imagine Django is a building. When the building lights up, **before anything else**, `config/__init__.py` runs. We use this moment to load Celery. Result: as soon as Django is up, Celery is up.

---

### `config/settings.py` — Celery settings

**Change 1:** add `"orders",` to `INSTALLED_APPS`.

**Change 2:** at end of file:

```python
CELERY_BROKER_URL = "redis://localhost:6379/0"
CELERY_RESULT_BACKEND = "redis://localhost:6379/1"
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = "Asia/Tehran"
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True

CELERY_TASK_TRACK_STARTED = True
CELERY_RESULT_EXPIRES = 3600
CELERY_TASK_TIME_LIMIT = 300
CELERY_TASK_SOFT_TIME_LIMIT = 240
```

**What do these do?**
Like a **car's dashboard**. Celery is the car, these tell it the fuel type, speed limit, warning light colors.

**Line by line:**

| Line | Explanation + example |
|------|----------------------|
| `CELERY_BROKER_URL = "redis://localhost:6379/0"` | **Queue address (Broker).** `redis://` = protocol, `localhost` = this computer, `6379` = Redis default port, `/0` = **database 0**. **Example:** the warehouse address where we temporarily drop jobs. Remember from Lesson 2 that Redis has 16 databases? We use DB 0 for the queue and DB 1 for results. |
| `CELERY_RESULT_BACKEND = "redis://localhost:6379/1"` | **Result storage address.** `/1` = **database 1**. Each task's result (success/failure/output) is stored here. |
| `CELERY_ACCEPT_CONTENT = ["json"]` | Celery only accepts **JSON**. **Why?** JSON is a safe text format. **Unlike `pickle`**, which can execute malicious code. This is a security layer. |
| `CELERY_TASK_SERIALIZER = "json"` | Tasks are serialized as JSON. **Example:** like putting a letter in an envelope. JSON is our envelope. |
| `CELERY_RESULT_SERIALIZER = "json"` | Results too. |
| `CELERY_TIMEZONE = "Asia/Tehran"` | Celery's timezone. **Example:** needed for scheduled tasks (Lesson 7) so "2 AM" means the right time. |
| `CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True` | Retry connection at startup. |
| `CELERY_TASK_TRACK_STARTED = True` | Enables the `STARTED` state. **Without this**, the user only sees `PENDING` and `SUCCESS`, not "in progress". |
| `CELERY_RESULT_EXPIRES = 3600` | **Canvas-specific, critical.** Results **auto-expire** after 1 hour (3600 seconds). **Why?** **Chord uses temporary keys in Redis** (we'll see exactly which ones) and if they aren't cleaned up, Redis **fills up** and fails. |
| `CELERY_TASK_TIME_LIMIT = 300` | **Hard** limit of 5 minutes per task. Killed if exceeded. **Example:** like telling an employee "if a job takes more than 5 minutes, drop it". |
| `CELERY_TASK_SOFT_TIME_LIMIT = 240` | **Soft** limit of 4 minutes. An **exception** is raised so the task can clean up before being killed at 5 minutes. |

---

### `config/urls.py` — Main routes

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("orders/", include("orders.urls")),
]
```

**Line by line:**

| Line | Explanation + example |
|------|----------------------|
| `from django.contrib import admin` | Admin panel. |
| `from django.urls import path, include` | `path` for routes, `include` to "pull in" another app's URLs. **Example:** `include` = tell the main notebook "look up the rest of the routes in the small `orders` notebook". |
| `path("admin/", admin.site.urls)` | `/admin/` → admin panel. |
| `path("orders/", include("orders.urls"))` | Anything starting with `orders/` → `orders/urls.py`. |

---

### `orders/models.py` — Database structure

```python
import uuid
from django.db import models


class Order(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        PROCESSING = "processing", "Processing"
        COMPLETED = "completed", "Completed"
        FAILED = "failed", "Failed"

    order_number = models.CharField(max_length=32, unique=True)
    customer_email = models.EmailField()
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.PENDING
    )
    workflow_id = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order {self.order_number} - {self.status}"


class WorkflowLog(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="logs")
    step = models.CharField(max_length=64)
    status = models.CharField(max_length=16)
    message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.order.order_number} | {self.step} | {self.status}"
```

**What does this file do?**
Two **database tables**:
- **`Order`:** each order with number, email, amount, status.
- **`WorkflowLog`:** a log of every workflow stage (tells us which stage failed).

**Line by line:**

| Line | Explanation + example |
|------|----------------------|
| `import uuid` | For **unique IDs**. UUID = a random string like `a1b2c3d4-...` with practically zero collision chance. |
| `from django.db import models` | Django models module. Each model = a database table. |
| `class Order(models.Model):` | Order model. |
| `class Status(models.TextChoices):` | **Enum** for order status. **Everyday example:** like a traffic light with only 3 states (red/yellow/green), an order has only 4 states. |
| `PENDING = "pending", "Pending"` | `(value, label)` pair. `value` = stored in DB (always English, lowercase). `label` = shown in admin panel. |
| `PROCESSING = "processing", "Processing"` | Processing status. |
| `COMPLETED = "completed", "Completed"` | Completed. |
| `FAILED = "failed", "Failed"` | Failed. |
| `order_number = models.CharField(max_length=32, unique=True)` | Unique order number. `unique=True` means two orders can't share a number. **Example:** like a license plate. |
| `customer_email = models.EmailField()` | Customer email. `EmailField` auto-validates (needs `@`). |
| `amount = models.DecimalField(max_digits=10, decimal_places=2)` | Amount. **Why `DecimalField` not `FloatField`?** `FloatField` has rounding errors for money (`0.1 + 0.2` → `0.30000004`). `DecimalField` doesn't. |
| `status = models.CharField(..., choices=..., default=PENDING)` | Status. `choices` restricts to enum values. `default` = new orders start as PENDING. |
| `workflow_id = models.CharField(max_length=255, blank=True)` | **Canvas-specific.** Stores the workflow ID so we can track the whole chain. `blank=True` = can be empty. |
| `created_at = models.DateTimeField(auto_now_add=True)` | Auto-filled at creation. |
| `def __str__(self): ...` | String representation for admin/shell. |
| `class WorkflowLog(models.Model):` | **Log table.** |
| `order = models.ForeignKey(..., related_name="logs")` | Link to order. `CASCADE` = delete logs when order is deleted. `related_name="logs"` allows `order.logs.all()`. **Example:** like invoices belonging to a customer — delete the customer, delete invoices. |
| `step = models.CharField(max_length=64)` | Stage name, e.g., `"check_stock"`. |
| `status = models.CharField(max_length=16)` | This stage's status: `"started"`, `"done"`, `"failed"`. |
| `message = models.TextField(blank=True)` | Extra message. |
| `created_at = models.DateTimeField(auto_now_add=True)` | Timestamp. |

---

### `orders/tasks.py` — The heart of the project (read carefully!)

This is the **most important file**. Every line matters. Where needed, I'll repeat concepts from the lesson.

#### Part 1: imports and helper

```python
import time
import random

from celery import shared_task, chain, group, chord
from celery.utils.log import get_task_logger

from .models import Order, WorkflowLog

logger = get_task_logger(__name__)


def log_step(order_id, step, status, message=""):
    WorkflowLog.objects.create(
        order_id=order_id, step=step, status=status, message=message
    )
```

| Line | Explanation + example |
|------|----------------------|
| `import time` | For `sleep`. `time.sleep(1)` pauses the program **1 second**. **Example:** like pausing to pretend someone is thinking. |
| `import random` | For random numbers. `random.random()` returns a number between 0 and 1. **Example:** like flipping a coin. Used to simulate failures. |
| `from celery import shared_task, chain, group, chord` | **The four Canvas tools.** `shared_task` turns a function into a task, `chain`/`group`/`chord` build Canvas. |
| `from celery.utils.log import get_task_logger` | Standard Celery logger. Logs appear in the Worker terminal. |
| `from .models import Order, WorkflowLog` | The two models. `.` = current package. |
| `logger = get_task_logger(__name__)` | Module logger. `__name__` = this file's name. |
| `def log_step(order_id, step, status, message=""):` | **Helper.** Called at the start/end of every stage. **Why?** To avoid repeating the same log code in every task. |
| `WorkflowLog.objects.create(...)` | Create a new row in `WorkflowLog`. `create` = "make and save". |
| `order_id=order_id, step=step, status=status, message=message` | Column values. |

---

#### Part 2: `check_stock` — stock check

```python
@shared_task(bind=True, max_retries=3, retry_backoff=True)
def check_stock(self, order_id, product_id):
    log_step(order_id, "check_stock", "started")
    time.sleep(1)
    in_stock = random.random() > 0.1
    if not in_stock:
        log_step(order_id, "check_stock", "failed", "Out of stock")
        raise Exception(f"Product {product_id} out of stock")
    log_step(order_id, "check_stock", "done", f"Product {product_id} in stock")
    return {"product_id": product_id, "in_stock": True}
```

**What does it do?**
Checks if a product is in stock. **In this project, 90% of the time it is.** If not, it fails.

**Line by line (fully, repeating lesson concepts):**

| Line | Explanation + example |
|------|----------------------|
| `@shared_task(bind=True, max_retries=3, retry_backoff=True)` | **Task decorator.** Turns the function into a **Celery task**. Remember from Lesson 3: without `@shared_task`, it's a plain Python function Celery doesn't recognize. **Params:** <br>• `bind=True`: first arg is `self`, gives `self.request` access. <br>• `max_retries=3`: at most 3 attempts. <br>• `retry_backoff=True`: increasing delay between retries (0s → 2s → 4s). **Example:** when no one answers, wait 2s, then 4s, then 8s. |
| `def check_stock(self, order_id, product_id):` | Task definition. `self` because of `bind=True`. Inputs: order_id, product_id. |
| `log_step(order_id, "check_stock", "started")` | Log "starting stock check". |
| `time.sleep(1)` | Wait 1 second (simulate real work). |
| `in_stock = random.random() > 0.1` | 90% in stock. **Why 0.1?** To simulate 10% out-of-stock. |
| `if not in_stock:` | If not in stock... |
| `log_step(..., "failed", "Out of stock")` | ...log failure. |
| `raise Exception(f"Product {product_id} out of stock")` | **Raise an exception.** `raise` = "error and stop". **Key point:** this error **tells Canvas** this stage failed, so the **rest of the chain stops** and `handle_workflow_error` runs. |
| `return {"product_id": product_id, "in_stock": True}` | Return result. **This result is stored in Result Backend and (in Canvas) flows to the next stage.** |

---

#### Part 3: `calculate_tax` and `apply_discount` — parallel

```python
@shared_task(bind=True, max_retries=3, retry_backoff=True)
def calculate_tax(self, order_id):
    log_step(order_id, "calculate_tax", "started")
    time.sleep(1)
    tax = 9.99
    log_step(order_id, "calculate_tax", "done", f"Tax: {tax}")
    return {"tax": tax}


@shared_task(bind=True, max_retries=3, retry_backoff=True)
def apply_discount(self, order_id):
    log_step(order_id, "apply_discount", "started")
    time.sleep(1)
    discount = 5.00
    log_step(order_id, "apply_discount", "done", f"Discount: {discount}")
    return {"discount": discount}
```

**What do they do?**
- `calculate_tax`: computes tax (simple here: always 9.99).
- `apply_discount`: applies discount (simple here: always 5.00).

**Key insight — why they run in parallel in a Chord:**
Remember from Part 4 that Chord = Group + callback? These two tasks are the **header** of that Chord:
1. Celery sends both to the queue **at the same time**.
2. Both run **in parallel**.
3. After **both** finish, `aggregate_pricing` runs.

**Line by line:**

| Line | Explanation + example |
|------|----------------------|
| `def calculate_tax(self, order_id):` | Only `order_id`. **Why no `product_id`?** Tax is per-order, not per-product. |
| `tax = 9.99` | In real life, a DB query or complex calc. Fixed here for simplicity. |
| `return {"tax": tax}` | Result as a dict. **This dict gets added to the Chord's result list.** |

---

#### Part 4: `aggregate_pricing` — Chord body

```python
@shared_task
def aggregate_pricing(results, order_id):
    log_step(order_id, "aggregate_pricing", "started")
    tax = next((r["tax"] for r in results if "tax" in r), 0)
    discount = next((r["discount"] for r in results if "discount" in r), 0)
    total = 100.00 + tax - discount
    log_step(order_id, "aggregate_pricing", "done", f"Total: {total}")
    return {"total": total}
```

**What does it do?**
**Chord body.** Runs **after both `calculate_tax` and `apply_discount` complete**, and receives their **result list**. Extracts tax and discount, computes total.

**Line by line:**

| Line | Explanation + example |
|------|----------------------|
| `def aggregate_pricing(results, order_id):` | **What's `results`?** A **list** of header outputs. E.g., `[{"tax": 9.99}, {"discount": 5.00}]`. **Remember from Part 4:** the Chord body receives the results list. That's exactly this. |
| `tax = next((r["tax"] for r in results if "tax" in r), 0)` | From `results`, find the first dict with key `"tax"` and return its value. If none, return `0`. **Detailed:** <br>• `(r["tax"] for r in results if "tax" in r)` = a **generator** iterating over list items that have `"tax"`. <br>• `next(...)` = first value. <br>• `, 0` = default if generator is empty. |
| `discount = next(...)` | Same for discount. |
| `total = 100.00 + tax - discount` | Base 100 + tax − discount = `100.00 + 9.99 - 5.00 = 104.99`. |
| `return {"total": total}` | Result flows to the next stage. |

---

#### Part 5: `reserve_stock` — reservation

```python
@shared_task(bind=True, max_retries=3, retry_backoff=True)
def reserve_stock(self, pricing_result, order_id):
    log_step(order_id, "reserve_stock", "started")
    time.sleep(1)
    log_step(order_id, "reserve_stock", "done", "Stock reserved")
    return {"reserved": True, "total": pricing_result["total"]}
```

**What does it do?**
Reserves products in the warehouse. After this, no one else can buy them.

**Line by line:**

| Line | Explanation + example |
|------|----------------------|
| `def reserve_stock(self, pricing_result, order_id):` | **What's `pricing_result`?** The **output of `aggregate_pricing`**, i.e., `{"total": 104.99}`. **Why?** Because this task is in the `chain` **after** `pricing` (which contains the Chord). Remember from Part 2: output of each stage automatically flows to the next. Exactly this. |
| `return {"reserved": True, "total": pricing_result["total"]}` | Return `reserved` and `total`. `total` comes from `pricing_result`. |

---

#### Part 6: `charge_payment` — payment

```python
@shared_task(bind=True, max_retries=3, retry_backoff=True)
def charge_payment(self, reservation_result, order_id):
    log_step(order_id, "charge_payment", "started")
    time.sleep(1)
    if random.random() < 0.05:
        log_step(order_id, "charge_payment", "failed", "Payment gateway timeout")
        raise Exception("Payment gateway timeout")
    log_step(order_id, "charge_payment", "done", "Payment charged")
    return {"paid": True}
```

**What does it do?**
Charges via gateway. **5% of the time, the gateway fails** (simulated).

**Line by line:**

| Line | Explanation + example |
|------|----------------------|
| `def charge_payment(self, reservation_result, order_id):` | `reservation_result` is the output of `reserve_stock`. |
| `if random.random() < 0.05:` | 5% chance of gateway failure. **Why 5% not 10%?** Gateway is more reliable than warehouse. Realistic simulation. |
| `raise Exception("Payment gateway timeout")` | **Key point:** this error stops the `chain` and triggers `handle_workflow_error`. |
| `return {"paid": True}` | If success, return result. |

---

#### Part 7: `send_confirmation` — final confirmation

```python
@shared_task
def send_confirmation(payment_result, order_id):
    log_step(order_id, "send_confirmation", "started")
    order = Order.objects.get(id=order_id)
    logger.info(f"Confirmation email sent to {order.customer_email}")
    log_step(order_id, "send_confirmation", "done", "Email sent")
    Order.objects.filter(id=order_id).update(status=Order.Status.COMPLETED)
    return {"email_sent": True}
```

**What does it do?**
Last stage. Sends confirmation email and marks order `COMPLETED`.

**Line by line:**

| Line | Explanation + example |
|------|----------------------|
| `def send_confirmation(payment_result, order_id):` | `payment_result` is `charge_payment`'s output. |
| `order = Order.objects.get(id=order_id)` | Fetch the order. `get` returns **exactly one row** (raises if none). |
| `logger.info(...)` | Log to Worker terminal. |
| `Order.objects.filter(id=order_id).update(status=COMPLETED)` | Mark order `COMPLETED`. **Why `filter().update()` not `order.save()`?** `update` is a single query, more efficient. `save()` rewrites all fields. |
| `return {"email_sent": True}` | Result. |

---

#### Part 8: `handle_workflow_error` — error handling

```python
@shared_task
def handle_workflow_error(request, exc, traceback, order_id=None):
    logger.error(f"Workflow failed for order {order_id}: {exc}")
    log_step(order_id, "workflow", "failed", str(exc))
    Order.objects.filter(id=order_id).update(status=Order.Status.FAILED)
```

**What does it do?**
**Error handler.** When **any task** in Canvas fails, this is called automatically (via `link_error`, which we'll see in `build_order_workflow`). Marks order `FAILED` and logs the error.

**Line by line:**

| Line | Explanation + example |
|------|----------------------|
| `def handle_workflow_error(request, exc, traceback, order_id=None):` | **First three args are mandatory** (from Celery): <br>• `request`: failing task info. <br>• `exc`: Exception object. <br>• `traceback`: full error trace. <br>• `order_id=None`: optional, from `.s(order_id=order_id)`. |
| `logger.error(...)` | Log with ERROR level. |
| `log_step(..., str(exc))` | Record in log table. `str(exc)` = error as string. |
| `Order.objects.filter(...).update(status=FAILED)` | Mark order `FAILED`. |

---

#### Part 9: `build_order_workflow` — build the Canvas (most important function)

```python
def build_order_workflow(order_id, product_ids):
    stock_checks = group(
        check_stock.s(order_id, pid).set(
            link_error=handle_workflow_error.s(order_id=order_id)
        )
        for pid in product_ids
    )

    pricing = chord(
        group(
            calculate_tax.si(order_id),
            apply_discount.si(order_id),
        ),
        aggregate_pricing.s(order_id),
    )

    pipeline = chain(
        stock_checks,
        pricing,
        reserve_stock.s(order_id),
        charge_payment.s(order_id),
        send_confirmation.s(order_id),
    )
    return pipeline
```

**What does it do?**
Builds the **complete workflow blueprint** and returns it. This function brings together everything from this lesson: `group`, `chord`, `chain`, `.s()`, `.si()`, `link_error`.

**Line by line (fully, repeating lesson concepts):**

| Line | Explanation + example |
|------|----------------------|
| `def build_order_workflow(order_id, product_ids):` | Input: order_id, product_ids list. Output: a ready-to-run Canvas. **Why separate this function?** To keep the view clean. The view just calls this and `apply_async`. |
| `stock_checks = group(...)` | **Group.** Stock checks **in parallel**. **Remember from Part 3?** Exactly. |
| `check_stock.s(order_id, pid)` | A Signature per product. **Why `.s()` not `.si()`?** Because `stock_checks` is the **first stage** in the chain, with **no prior stage** to pull results from. |
| `.set(link_error=...)` | Attach **error handler**. |
| `for pid in product_ids` | One task per product. If `[101, 102, 103]`, three tasks. |
| `pricing = chord(...)` | **Chord.** Tax & discount in parallel, then `aggregate_pricing`. **Remember from Part 4?** Exactly. |
| `group(calculate_tax.si(...), apply_discount.si(...))` | **Group (header).** These two run **in parallel**. |
| `calculate_tax.si(order_id)` | **`.si()` — not `.s()`!** **The most important gotcha.** **Why?** Because `calculate_tax` is after `stock_checks` (a Group) in the chain. If `.s()`, Celery would inject `stock_checks`' result (a list) as the first arg, and `calculate_tax(self, order_id)` takes only **two** args → `TypeError: takes 2 positional arguments but 3 were given`. **Remember from Part 5?** That's exactly the bug. With `.si()` we say "ignore the previous result, only use `order_id`". |
| `apply_discount.si(order_id)` | **`.si()` for the same reason.** |
| `aggregate_pricing.s(order_id)` | **`.s()` — not `.si()`!** Because this is the Chord **body** and **must** receive the header's results list. |
| `pipeline = chain(...)` | **Chain.** Stitch stages. **Remember from Part 2?** Exactly. |
| `stock_checks,` | Stage 1: stock group. |
| `pricing,` | Stage 2: pricing chord. |
| `reserve_stock.s(order_id),` | Stage 3: reserve. **`.s()`** — needs `total` from pricing. |
| `charge_payment.s(order_id),` | Stage 4: payment. **`.s()`** — needs reserve result. |
| `send_confirmation.s(order_id),` | Stage 5: confirm. **`.s()`** — needs charge result. |
| `return pipeline` | Return the Canvas. |

**Summary of `build_order_workflow`:**

1. **`stock_checks`** = parallel stock-check Group, each with `link_error`.
2. **`pricing`** = Chord (parallel tax + discount, callback = aggregate_pricing).
3. **`pipeline`** = Chain stitching them.
4. **`.si()`** for `calculate_tax` and `apply_discount` (don't need stock result).
5. **`.s()`** for `aggregate_pricing` (Chord body needs results list).
6. **`.s()`** for `reserve_stock`, `charge_payment`, `send_confirmation` (need previous stage's result).

---

### `orders/views.py` — views

```python
import uuid

from celery.result import AsyncResult
from django.http import JsonResponse
from django.shortcuts import render, redirect

from .models import Order, WorkflowLog
from .tasks import build_order_workflow


def create_order(request):
    if request.method == "POST":
        email = request.POST.get("email", "").strip()
        amount = request.POST.get("amount", "0").strip()

        if not email:
            return render(request, "orders/form.html", {"error": "Email is required."})

        order_number = f"ORD-{uuid.uuid4().hex[:8].upper()}"
        order = Order.objects.create(
            order_number=order_number,
            customer_email=email,
            amount=amount,
            status=Order.Status.PROCESSING,
        )

        product_ids = [101, 102, 103]
        workflow = build_order_workflow(order.id, product_ids)
        result = workflow.apply_async()

        Order.objects.filter(id=order.id).update(workflow_id=result.id)
        return redirect("order_status", order_id=order.id)

    return render(request, "orders/form.html")


def order_status(request, order_id):
    return render(request, "orders/status.html", {"order_id": order_id})


def order_status_json(request, order_id):
    try:
        order = Order.objects.get(id=order_id)
    except Order.DoesNotExist:
        return JsonResponse({"error": "Order not found"}, status=404)

    logs = list(order.logs.values("step", "status", "message", "created_at"))
    payload = {
        "status": order.status,
        "workflow_id": order.workflow_id,
        "logs": logs,
    }
    return JsonResponse(payload)
```

**Line by line:**

| Line | Explanation + example |
|------|----------------------|
| `import uuid` | For order number. |
| `from celery.result import AsyncResult` | To read task state. |
| `from django.http import JsonResponse` | JSON responses. |
| `from django.shortcuts import render, redirect` | Render templates, redirect. |
| `from .models import Order, WorkflowLog` | Models. |
| `from .tasks import build_order_workflow` | **Canvas builder.** Most important import. |
| `def create_order(request):` | Order creation view. |
| `if request.method == "POST":` | On form submit. |
| `email = request.POST.get("email", "").strip()` | Read email. |
| `amount = request.POST.get("amount", "0").strip()` | Read amount. |
| `if not email: return render(...)` | Empty check. |
| `order_number = f"ORD-{uuid.uuid4().hex[:8].upper()}"` | Unique number like `ORD-A1B2C3D4`. |
| `order = Order.objects.create(...)` | Create order with `PROCESSING`. |
| `product_ids = [101, 102, 103]` | Sample products. |
| `workflow = build_order_workflow(order.id, product_ids)` | **Build Canvas.** |
| `result = workflow.apply_async()` | **Run it.** `result.id` is the workflow id. |
| `Order.objects.filter(...).update(workflow_id=result.id)` | Save workflow_id. |
| `return redirect("order_status", order_id=order.id)` | Redirect to status page. |
| `return render(request, "orders/form.html")` | On GET, empty form. |
| `def order_status(request, order_id):` | Status page view. |
| `return render(..., {"order_id": order_id})` | Render with order_id. |
| `def order_status_json(request, order_id):` | JSON endpoint polled by browser. |
| `order = Order.objects.get(id=order_id)` | Fetch order. |
| `logs = list(order.logs.values(...))` | Logs as list of dicts. `.values(...)` returns only specified columns (more efficient than `all()`). |
| `payload = {...}` | Response dict. |
| `return JsonResponse(payload)` | Return as JSON. |

---

### `orders/urls.py` — app routes

```python
from django.urls import path
from . import views

urlpatterns = [
    path("", views.create_order, name="create_order"),
    path("status/<int:order_id>/", views.order_status, name="order_status"),
    path("status/<int:order_id>/json/", views.order_status_json, name="order_status_json"),
]
```

**Line by line:**

| Line | Explanation + example |
|------|----------------------|
| `from django.urls import path` | `path` helper. |
| `from . import views` | Views module. |
| `path("", views.create_order, name="create_order")` | `/orders/` → form view. |
| `path("status/<int:order_id>/", ...)` | `/orders/status/<id>/` → status page. `<int:order_id>` = integer URL param. |
| `path("status/<int:order_id>/json/", ...)` | JSON endpoint. |

---

### HTML templates

#### `templates/orders/form.html`

```html
<!DOCTYPE html>
<html>
<head>
  <title>Place Order</title>
  <style>
    body { font-family: sans-serif; max-width: 500px; margin: 50px auto; padding: 20px; }
    label { display: block; margin-top: 15px; font-weight: bold; }
    input { padding: 8px; width: 100%; box-sizing: border-box; }
    button { margin-top: 20px; padding: 10px 20px; background: #0066cc; color: white; border: none; border-radius: 4px; cursor: pointer; font-size: 1em; }
    button:hover { background: #0055aa; }
  </style>
</head>
<body>
  <h1>Place Order</h1>
  <p>Enter your email. The order will go through: stock check → pricing → reserve → payment → confirmation.</p>

  {% if error %}
    <div style="color:red; padding:10px; background:#fdd; border-radius:4px; margin-bottom:20px;">{{ error }}</div>
  {% endif %}

  <form method="post">
    {% csrf_token %}
    <label>Email: <input type="email" name="email" required></label>
    <label>Amount: <input type="number" step="0.01" name="amount" value="100.00" required></label>
    <button type="submit">Place Order</button>
  </form>
</body>
</html>
```

**Line by line:**

| Line | Explanation + example |
|------|----------------------|
| `<!DOCTYPE html>` | HTML5 declaration. |
| `<style>...</style>` | Internal CSS. `body { max-width: 500px; margin: 50px auto; }` centers the page. |
| `<h1>Place Order</h1>` | Page title. |
| `{% if error %}` | **Django template tag.** If `error` is passed, show the block. |
| `<div>{{ error }}</div>` | Show error message. `{{ error }}` prints the variable. |
| `{% endif %}` | End `if`. |
| `<form method="post">` | POST form. |
| `{% csrf_token %}` | **CSRF security token.** Without it, Django rejects POST. **Example:** like an ID card that Django requires from every form. |
| `<input type="email" ... required>` | Email field. `type="email"` = browser validates. `required` = must fill. |
| `<input type="number" step="0.01" ...>` | Amount. `step="0.01"` allows 2 decimals. |
| `<button type="submit">Place Order</button>` | Submit. |

#### `templates/orders/status.html`

```html
<!DOCTYPE html>
<html>
<head>
  <title>Order Workflow Status</title>
  <style>
    body { font-family: sans-serif; max-width: 800px; margin: 50px auto; padding: 20px; }
    .step { padding: 10px; margin: 5px 0; border-radius: 4px; background: #f5f5f5; }
    .step.done { background: #d4edda; }
    .step.failed { background: #f8d7da; }
    .step.started { background: #fff3cd; }
    .status-badge { font-weight: bold; }
  </style>
</head>
<body>
  <h1>Order Workflow</h1>
  <p>Order ID: <code>{{ order_id }}</code></p>
  <p>Status: <span id="order-status" class="status-badge">Loading...</span></p>

  <h2>Workflow Steps</h2>
  <div id="steps"></div>

  <p style="margin-top: 30px;"><a href="{% url 'create_order' %}">← Place another order</a></p>

  <script>
    const orderId = "{{ order_id }}";
    const statusEl = document.getElementById("order-status");
    const stepsEl = document.getElementById("steps");

    async function poll() {
      try {
        const res = await fetch(`/orders/status/${orderId}/json/`);
        const data = await res.json();

        statusEl.textContent = data.status;
        statusEl.style.color =
          data.status === "completed" ? "green" :
          data.status === "failed" ? "red" : "#856404";

        stepsEl.innerHTML = data.logs.map(log =>
          `<div class="step ${log.status}">
            <strong>${log.step}</strong> — ${log.status} ${log.message ? `(${log.message})` : ""}
          </div>`
        ).join("");

        if (data.status === "completed" || data.status === "failed") return;
        setTimeout(poll, 2000);
      } catch (err) {
        setTimeout(poll, 3000);
      }
    }
    poll();
  </script>
</body>
</html>
```

**Line by line:**

| Line | Explanation + example |
|------|----------------------|
| `.step.done { background: #d4edda; }` | Green for success. |
| `.step.failed { background: #f8d7da; }` | Red for failure. |
| `.step.started { background: #fff3cd; }` | Yellow for running. |
| `<div id="steps"></div>` | Where logs are injected. |
| `<a href="{% url 'create_order' %}">` | Link via URL name (not hardcoded). |
| `const orderId = "{{ order_id }}"` | order_id from template. |
| `async function poll()` | Async polling function. |
| `const res = await fetch(...)` | HTTP request to JSON view. |
| `const data = await res.json()` | Parse JSON. |
| `statusEl.textContent = data.status` | Show status text. |
| `statusEl.style.color = ...` | Color per status (green/red/yellow). |
| `stepsEl.innerHTML = data.logs.map(...).join("")` | Each log → a `<div>`, all concatenated. |
| `if (data.status === "completed" \|\| ...) return;` | Stop polling when done. |
| `setTimeout(poll, 2000)` | Poll again in 2s. |
| `poll()` | Start. |

---

## 🚀 Part 8: Running and Testing

### Step 1: Install and migrate

```powershell
cd projects/06-order-workflow-canvas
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

**Expected:** all 8 tasks listed.

### Step 4: Test

1. Open `http://127.0.0.1:8000/orders/`
2. Enter email and amount
3. Click **Place Order**

**Expected:** stages turn green one by one. Final status: `completed`.

---

## ✅ Part 9: Success Checklist

- [ ] `redis-cli ping` → `PONG`
- [ ] Worker starts and discovers **all 8 tasks**
- [ ] Successful order: status `completed`, all stages green
- [ ] Execution order: check_stock ×3 → calculate_tax → apply_discount → aggregate_pricing → reserve_stock → charge_payment → send_confirmation
- [ ] `aggregate_pricing` runs **after both** `calculate_tax` and `apply_discount`
- [ ] `CELERY_RESULT_EXPIRES = 3600` set
- [ ] `--pool=solo` on Windows

---

## 🧪 Part 10: Troubleshooting

### Issue 1: `TypeError: takes N positional arguments but M were given`

**Cause:** you forgot `.si()`.

**Fix:** for tasks after a `group`/`chord` in a `chain` that don't need the previous result, use `.si()`.

### Issue 2: Worker only shows `received`

**Fix:** `--pool=solo` on Windows.

### Issue 3: `ChordError: Join error`

**Cause:** a header task failed.

**Fix:** check Worker log. `handle_workflow_error` should have fired.

### Issue 4: `task_id must not be empty`

**Cause:** usually a downstream effect of a previous bug (e.g., `TypeError`). Fix that first.

---

## 🧠 Part 11: Summary and Key Concepts

1. **Canvas** = workflow blueprint.
2. **Chain** = tasks back to back, output of each feeds the next.
3. **Group** = tasks in parallel, results in a list.
4. **Chord** = Group + a final callback after all complete.
5. **`.s()` vs `.si()`** = "receive previous result" vs "don't". **The classic Canvas bug.**
6. **`link_error`** = error handling. First three args are mandatory: `request`, `exc`, `traceback`.
7. **`CELERY_RESULT_EXPIRES`** = critical for Chord (temp keys in Redis).
8. **When Chain:** order matters, each output feeds the next.
9. **When Group:** independent stages can run in parallel.
10. **When Chord:** independent stages + a final aggregation.

---

## ⚠️ Part 12: Security Note

Development defaults. For production:

| Setting | Current (dev) | Production requirement |
|---------|---------------|------------------------|
| `SECRET_KEY` | Default | Random secret in `.env` |
| `DEBUG` | `True` | `False` |
| `ALLOWED_HOSTS` | Default | Your real domain |
| Redis auth | None | Password + `bind 127.0.0.1` |
| Payment gateway | Simulated | Real gateway |
| User auth | None | Verify user owns the order |

**Where we cover it:** Lessons 28–32 (Deployment chapter).

---

## ⏭ Part 13: Next Lesson

**Lesson 7 — Celery Beat: Scheduled Tasks**

File: `en/07-celery-beat-scheduling/README.md`

In the next lesson:

- Learn how to **schedule** tasks (every night at 2 AM, every 10 minutes, every Monday).
- Meet `crontab` and `schedule`.
- Build a real project: **nightly report system** (generate yesterday's sales report every night and email it).

**Before next lesson:** rebuild `projects/06-order-workflow-canvas` from scratch and type the code yourself.
