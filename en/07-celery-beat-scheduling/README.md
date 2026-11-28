[🇮🇷 فارسی](/fa/07-celery-beat-scheduling/README.md)

# Lesson 7 — Scheduling Tasks with Celery Beat

## 🎯 Goal

By the end of this lesson:

- You'll understand what a **scheduler** is and why we need it.
- You'll meet **Celery Beat** — the component that automatically pushes tasks to the queue at specific times.
- You'll clearly understand the difference between **Worker** and **Beat**.
- You'll meet **crontab** — the standard format for "when to run".
- You'll fully understand the code of Project 07 **line by line**.

**Prerequisite:** Read this lesson after Lesson 6. If you skipped Project 06, go back and finish it first.

---

## 📖 Part 1: What Is Scheduling? (with an everyday example)

### The Corner Shop Story

Imagine you own a small shop. Every night when you close, you want to know "how much did I sell today?". Two options:

**Option 1 (manual):** Every night you sit down, count everything, and write a report. Exhausting!

**Option 2 (automatic):** You hire an **assistant** who wakes up at 2 AM, does the accounting, and leaves the report on your desk in the morning. You do nothing.

**Celery Beat** is that assistant. A program that constantly checks the clock and, at the right time, kicks off the work.

### Why do we need it?

Up to Lesson 6, whenever we wanted a task to run, **we** triggered it ourselves:

```python
send_welcome_email.delay(email)
```

That means "send a task to the queue — now, immediately".

But in the real world, many jobs must run **automatically at specific times**:

| Job | When? |
|-----|-------|
| Nightly sales report | Every night at 2 AM |
| Cleanup old data | Every Sunday at midnight |
| Weekly newsletter | Every Monday at 10 AM |
| Health check of servers | Every 5 minutes |
| Sync with accounting system | Every hour |

For all of these, we can't **manually** trigger. We need a **scheduler**.

---

## 📖 Part 2: Beat and Worker — Two Separate Processes

### Restaurant Analogy

Imagine a big restaurant. Two key employees:

**Chef (Worker):** Their job is **cooking food**. Every order that reaches the kitchen, the chef cooks it.

**Order-taker (Beat):** Their job is **writing orders**. They take orders and put them on the chef's counter.

Now imagine:

- **Chef exists, order-taker doesn't:** No orders reach the kitchen, so the chef is idle.
- **Order-taker exists, chef doesn't:** Orders pile up on the counter, but no one cooks them.

**Both must be present for the restaurant to run.**

### The Difference Between Worker and Beat

| | Worker | Beat |
|---|--------|------|
| **What does it do?** | **Executes** tasks | **Schedules** tasks and pushes to queue |
| **When is it running?** | Always | Always |
| **Command** | `celery -A config worker` | `celery -A config beat` |
| **What if missing?** | Tasks sit in queue, never executed | Tasks never reach the queue |

**Important:** From this lesson onward, you need **at least two separate terminals** for Celery: one for the Worker, one for Beat. Both must run simultaneously.

### Full flow of a scheduled task

```
┌─────────────────┐
│  Celery Beat    │  ← Scheduler. Constantly checks the clock.
│  (alarm clock)  │
└────────┬────────┘
         │
         │ 2 AM arrived! Push the task to queue
         ▼
┌─────────────────┐
│  Queue in Redis │  ← Task waits here
└────────┬────────┘
         │
         │ Worker picks up the task
         ▼
┌─────────────────┐
│  Celery Worker  │  ← Executes the task
│  (chef)         │
└────────┬────────┘
         │
         │ Result
         ▼
┌─────────────────┐
│  Report ready!  │
└─────────────────┘
```

---

## 📖 Part 3: What Is crontab?

### A Simple Definition

**crontab** is a **standard format** for saying "when should this job run".

The word "cron" comes from Greek and means "time". "tab" is short for table. So crontab means "table of times".

This format originated on Linux and macOS, and is now used everywhere (including Celery).

### crontab in Celery

In Celery, we write crontab as a Python function:

```python
from celery.schedules import crontab

crontab(hour=2, minute=0)   # Every day at 2:00
```

### crontab parameters

| Parameter | Meaning | Example |
|-----------|---------|---------|
| `minute` | Minute (0–59) | `minute=0` = on the hour |
| `hour` | Hour (0–23) | `hour=2` = 2 o'clock |
| `day_of_week` | Day of week | `day_of_week="mon"` = Monday |
| `day_of_month` | Day of month (1–31) | `day_of_month=1` = first of the month |
| `month_of_year` | Month of year (1–12) | `month_of_year=1` = January |

### ⚠️ Important note about `day_of_week`

You may see some sources using numbers for `day_of_week` (e.g., `day_of_week=1`). **Don't do that.** Two reasons:

**Reason 1: conventions differ.**
- In **standard Linux crontab** (which many systems follow): `0` or `7` = Sunday, `1` = Monday, ..., `6` = Saturday.
- In **some other implementations** (like ISO 8601): `0` = Monday, `6` = Sunday.

The same number `0` can mean "Sunday" or "Monday" depending on which system you're on. **This is a common source of bugs.**

**Reason 2: day names are always unambiguous.**

Celery and crontab both accept **three-letter day names** instead of numbers:

```python
crontab(day_of_week="mon")   # Monday
crontab(day_of_week="sun")   # Sunday
crontab(day_of_week="fri")   # Friday
```

**This approach is 100% unambiguous and is recommended by all authoritative sources.**

**Summary:** use day names, not numbers. You'll never get stuck.

### 8 Practical Examples

| crontab | Meaning |
|---------|---------|
| `crontab(minute=0, hour=2)` | Every day at 2:00 AM |
| `crontab(minute=0, hour="*/2")` | Every 2 hours (0, 2, 4, 6, ...) |
| `crontab(minute="*/5")` | Every 5 minutes |
| `crontab(minute=0)` | Every hour, on the hour |
| `crontab(minute=0, hour=9, day_of_week="mon")` | Every Monday at 9 AM |
| `crontab(minute=0, hour=0, day_of_month=1)` | First of every month, midnight |
| `crontab(minute=30, hour=14)` | Every day at 2:30 PM |
| `crontab(minute=0, hour=0, day_of_month=1, month_of_year=1)` | January 1 every year |

**Important:** The `*/2` syntax means "every 2nd". This is a shorthand.

### For quick testing

If you don't want to wait until a specific time, you can pass a **number of seconds** instead of crontab:

```python
"schedule": 60.0   # Every 60 seconds
```

Great for testing — you don't have to stay up until 2 AM!

---

## 📖 Part 4: Configuring Beat in Django

### `settings.py` — Main config

Beat is configured in Django settings. The variable `CELERY_BEAT_SCHEDULE` is a **dictionary** that says what runs when.

```python
from celery.schedules import crontab

CELERY_BEAT_SCHEDULE = {
    "daily-sales-report": {
        "task": "sales.tasks.generate_daily_report",
        "schedule": crontab(hour=2, minute=0),
    },
}
```

### Line by line

| Line | Meaning |
|------|---------|
| `from celery.schedules import crontab` | "Bring the `crontab` helper from Celery" — used to write schedules. |
| `CELERY_BEAT_SCHEDULE = {` | "Create a dictionary called `CELERY_BEAT_SCHEDULE`". This is the list of all auto-scheduled tasks. |
| `"daily-sales-report": {` | "First entry, named `daily-sales-report`". The name is arbitrary. |
| `"task": "sales.tasks.generate_daily_report",` | "Which task to run?" — the task defined in `sales/tasks.py` with the name `generate_daily_report`. |
| `"schedule": crontab(hour=2, minute=0),` | "When?" — every day at 2:00 AM. |
| `},` | End of the first entry. |
| `}` | End of the dictionary. |

### Multiple scheduled tasks

Adding more is easy:

```python
CELERY_BEAT_SCHEDULE = {
    "daily-sales-report": {
        "task": "sales.tasks.generate_daily_report",
        "schedule": crontab(hour=2, minute=0),
    },
    "cleanup-old-data": {
        "task": "sales.tasks.cleanup_old_sales",
        "schedule": crontab(hour=3, minute=0, day_of_week="sun"),
    },
    "send-weekly-newsletter": {
        "task": "sales.tasks.send_newsletter",
        "schedule": crontab(hour=10, minute=0, day_of_week="mon"),
    },
}
```

Each task runs automatically at its own time.

---

## 📖 Part 5: Running and Testing

### Three terminals at once!

Unlike earlier lessons, you now need **three processes** running simultaneously:

**Terminal 1 — Django:**
```powershell
python manage.py runserver
```

**Terminal 2 — Worker:**
```powershell
celery -A config worker --loglevel=info --pool=solo
```

**Terminal 3 — Beat:**
```powershell
celery -A config beat --loglevel=info
```

> **Reminder:** on Windows, `--pool=solo` is required for the Worker.

### Three testing approaches

#### Approach 1: Manual trigger (fastest)

No need to wait until 2 AM! We create a view that triggers the same task **manually** with a button:

```python
def trigger_report(request):
    if request.method == "POST":
        generate_daily_report.delay()
    return redirect("dashboard")
```

Best for testing because you see the result **immediately**.

#### Approach 2: Interval test (60 seconds)

In `settings.py`, temporarily replace `crontab` with a number of seconds:

```python
"schedule": 60.0   # instead of crontab(hour=2, minute=0)
```

Restart Beat. Every 60 seconds, it pushes the task automatically. Watch the Worker terminal — a new report every minute.

**After testing, remember to revert to `crontab(hour=2, minute=0)`.**

#### Approach 3: Real test (wait until 2 AM)

Wait until 2 AM for real! Not practical for learning, but it's the ultimate test.

---

## 🧪 Part 6: Project 07 Code, Line by Line

Before we start, a reminder:

> **This section is the heart of the lesson.** It's not just about seeing the code — it's about **understanding why we wrote each line**. Every line is explained as if you've never written Python before.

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

| Line | Meaning |
|------|---------|
| `Django==5.0.6` | "Django, **exactly** version 5.0.6." The double equals means "this version, nothing else". |
| `celery==5.4.0` | "Celery, exactly 5.4.0." |
| `redis>=6.1.0` | "Redis client, **at least** 6.1.0." `>=` means "this or higher". Not exact because a sub-library called `kombu` requires 6.1.0+. |
| `packaging==24.2` | "A small helper Celery needs for comparing versions." |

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
It's the **heart of Celery**. Before Celery can do anything, it must know **where settings are**, **which packages to use**, and **where tasks live**. All that is defined here.

**Line by line:**

| Line | Meaning |
|------|---------|
| `import os` | "Bring the `os` module." `os` = Operating System. Its job: access **environment variables**. Like a notebook where you write notes that other programs can read. |
| `from celery import Celery` | "From the `celery` package, bring only the `Celery` class." |
| `os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")` | **The most critical line.** Tells Python: "If nobody set Django's settings module, use `config.settings`." Why? Because Celery starts **before** Django and doesn't know where the settings are. `setdefault` means "if already set, leave it alone". **Analogy:** giving the driver the destination address before the trip. |
| `app = Celery("config")` | "Create a Celery instance and call it `app`." `"config"` is just a name. |
| `app.config_from_object("django.conf:settings", namespace="CELERY")` | "Read your config from Django settings, but only keys starting with `CELERY_`." So `CELERY_BROKER_URL` is picked up, `SECRET_KEY` is not. **Analogy:** an employee who only opens letters with a specific stamp. |
| `app.autodiscover_tasks()` | "Go scan all installed apps (like `sales`), find `tasks.py`, register them." **Without this line**, Celery doesn't know your tasks. |
| `app.conf.broker_connection_retry_on_startup = True` | "If the Worker can't reach the Broker at startup, retry instead of crashing." |

---

### `config/__init__.py` — The switch that turns Celery on

```python
from .celery import app as celery_app

__all__ = ("celery_app",)
```

**What does this file do?**
**It guarantees Celery loads the moment Django starts.** Without it, Celery never loads and the Worker doesn't find tasks.

| Line | Meaning |
|------|---------|
| `from .celery import app as celery_app` | "From `celery.py` in this package, import `app` and rename it to `celery_app`." The dot (`.`) means "this package". `as` means "rename". |
| `__all__ = ("celery_app",)` | A **standard Python variable**. Says: "When someone does `import *`, only import these names". **This line ensures Django executes this file at startup**, so Celery loads. |

**Why is this file critical?**
Imagine Django is a building. When the building lights up, **before anything else**, `config/__init__.py` runs. We use this moment to load Celery. Result: as soon as Django is up, Celery is up.

---

### `config/settings.py` — Celery and Beat config

**Change 1:** Add `"sales",` to `INSTALLED_APPS`.

**Explanation:** "Django, we have a new app called `sales`. Please activate it." Without this, Django doesn't know the app and Celery can't find `tasks.py`.

**Change 2:** At the end of the file:

```python
from celery.schedules import crontab

CELERY_BROKER_URL = "redis://localhost:6379/0"
CELERY_RESULT_BACKEND = "redis://localhost:6379/1"
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = "Asia/Tehran"
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True

EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

CELERY_BEAT_SCHEDULE = {
    "daily-sales-report": {
        "task": "sales.tasks.generate_daily_report",
        "schedule": crontab(hour=2, minute=0),
    },
}
```

**Line by line:**

| Line | Meaning |
|------|---------|
| `from celery.schedules import crontab` | "Bring the `crontab` helper from Celery." Needed for writing schedules. |
| `CELERY_BROKER_URL = "redis://localhost:6379/0"` | "Queue address: Redis, this computer, port 6379, database 0." Remember from Lesson 2: Redis has 16 databases. We use DB 0 for the queue and DB 1 for results. |
| `CELERY_RESULT_BACKEND = "redis://localhost:6379/1"` | "Result storage address: same Redis, database 1." |
| `CELERY_ACCEPT_CONTENT = ["json"]` | "Only accept JSON." A simple, safe format. Unlike `pickle`, which can execute malicious code. Security layer. |
| `CELERY_TASK_SERIALIZER = "json"` | "Tasks serialized as JSON." |
| `CELERY_RESULT_SERIALIZER = "json"` | "Results stored as JSON." |
| `CELERY_TIMEZONE = "Asia/Tehran"` | "Timezone: Tehran." **Critical for Beat** — "2 AM" must mean something specific. |
| `CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True` | "If you can't reach Redis at startup, retry." |
| `EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"` | "Print emails to the console instead of sending." Great for dev. |
| **`CELERY_BEAT_SCHEDULE = {`** | **"Open the schedule notebook."** The list of all auto-scheduled tasks. |
| `"daily-sales-report": {` | "First entry, named `daily-sales-report`." |
| `"task": "sales.tasks.generate_daily_report",` | "Which task?" The task in `sales/tasks.py` named `generate_daily_report`. |
| `"schedule": crontab(hour=2, minute=0),` | "When?" Every day at 2:00 AM. |
| `},` | End of the first entry. |
| `}` | End of the dictionary. |

---

### `config/urls.py` — Main routes

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("sales/", include("sales.urls")),
]
```

| Line | Meaning |
|------|---------|
| `from django.contrib import admin` | "Bring Django's admin panel." |
| `from django.urls import path, include` | "Bring `path` (for defining routes) and `include` (for pulling in another app's URLs)." |
| `path("admin/", admin.site.urls),` | "Route `/admin/` to the admin panel." |
| `path("sales/", include("sales.urls")),` | "Anything starting with `sales/` goes to `sales/urls.py`." |

---

### `sales/models.py` — Database table

```python
from django.db import models


class Sale(models.Model):
    product_name = models.CharField(max_length=100)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    sold_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.product_name} - ${self.amount}"
```

**What does this file do?**
Defines a **database table** where each row is one sale. Like a ledger.

| Line | Meaning |
|------|---------|
| `from django.db import models` | "Bring Django's database model tool." |
| `class Sale(models.Model):` | "Create a new table called `Sale`." `models.Model` = "this is a database table". |
| `product_name = models.CharField(max_length=100)` | "A text column `product_name`, max 100 chars." |
| `amount = models.DecimalField(max_digits=10, decimal_places=2)` | "A decimal column `amount`, max 10 digits, 2 after the decimal." **Why `DecimalField` not `FloatField`?** `FloatField` has rounding errors for money. |
| `sold_at = models.DateTimeField(auto_now_add=True)` | "A datetime column `sold_at`, auto-filled on creation." |
| `def __str__(self):` | "Define how this row is displayed (in admin or shell)." |
| `return f"{self.product_name} - ${self.amount}"` | "Display as `[product] - $[amount]`." |

---

### `sales/tasks.py` — The scheduled task

```python
from datetime import timedelta

from celery import shared_task
from django.core.mail import send_mail
from django.utils import timezone
from django.db.models import Sum

from .models import Sale


@shared_task
def generate_daily_report():
    yesterday = timezone.now() - timedelta(days=1)

    sales = Sale.objects.filter(sold_at__gte=yesterday)
    count = sales.count()
    total = sales.aggregate(Sum("amount"))["amount__sum"] or 0

    lines = [
        "Yesterday's Sales Report",
        "=================",
        f"Number of sales: {count}",
        f"Total income: ${total}",
        "",
        "List of sales:",
    ]
    for sale in sales:
        lines.append(f"  - {sale.product_name}: ${sale.amount}")

    message = "\n".join(lines)

    print("\n" + "=" * 50)
    print(message)
    print("=" * 50 + "\n")

    send_mail(
        subject="Yesterday's Sales Report",
        message=message,
        from_email="noreply@shop.com",
        recipient_list=["manager@shop.com"],
        fail_silently=False,
    )

    return f"{count} Sales, Total ${total}"
```

**What does this file do?**
The heart of the project. `generate_daily_report` is the **scheduled task** that Beat pushes at 2 AM. It:

1. Fetches all sales from the last 24 hours
2. Computes count and total revenue
3. Builds a formatted report
4. Prints it to the Worker terminal
5. Emails it to the manager

**Line by line:**

| Line | Meaning |
|------|---------|
| `from datetime import timedelta` | "Bring the `timedelta` helper." Used for **time ranges** (e.g., "one day ago"). |
| `from celery import shared_task` | "Bring `shared_task` from Celery." Turns a normal function into a **Celery task**. |
| `from django.core.mail import send_mail` | "Bring `send_mail` from Django." Sends emails. |
| `from django.utils import timezone` | "Bring `timezone` from Django." Gets the **current time with timezone**. |
| `from django.db.models import Sum` | "Bring `Sum` from Django." Sums values (like `SUM` in SQL). |
| `from .models import Sale` | "Bring the `Sale` model from `models.py` in this folder." |
| `@shared_task` | **Task decorator.** Turns the function into a **Celery task**. **Without this**, it's a plain function Celery doesn't recognize. |
| `def generate_daily_report():` | "Define a function `generate_daily_report` with no inputs." |
| `yesterday = timezone.now() - timedelta(days=1)` | "Current time minus 1 day, stored in `yesterday`." i.e., "24 hours ago". |
| `sales = Sale.objects.filter(sold_at__gte=yesterday)` | "Fetch all sales whose `sold_at` is **greater than or equal to** `yesterday`." `gte` = Greater Than or Equal. i.e., "since 24 hours ago". |
| `count = sales.count()` | "How many sales? Store in `count`." |
| `total = sales.aggregate(Sum("amount"))["amount__sum"] or 0` | "Sum the `amount` of all these sales." `aggregate(Sum("amount"))` returns `{"amount__sum": 35.00}`. We extract `35.00` with `["amount__sum"]`. `or 0` = "if no sales (empty sum), use 0". |
| `lines = [` | "Build a list of lines." |
| `"Yesterday's Sales Report",` | Title line. |
| `"=================",` | Separator. |
| `f"Number of sales: {count}",` | "Number of sales: [count]." `f"..."` = f-string (variables embedded). |
| `f"Total income: ${total}",` | "Total income: $[total]." |
| `"",` | Empty line. |
| `"List of sales:",` | "List of sales:". |
| `]` | End of list. |
| `for sale in sales:` | "For each sale..." |
| `lines.append(f"  - {sale.product_name}: ${sale.amount}")` | "...append a line: `- [product]: $[amount]`." `append` = "add to the end". |
| `message = "\n".join(lines)` | "Join all lines with `\n` (newline) in between." `join` = "glue together". |
| `print("\n" + "=" * 50)` | "Print: newline + 50 equals signs." |
| `print(message)` | "Print the report." |
| `print("=" * 50 + "\n")` | "Print 50 equals signs + newline." |
| `send_mail(` | "Send the email." |
| `subject="Yesterday's Sales Report",` | Subject. |
| `message=message,` | Body. |
| `from_email="noreply@shop.com",` | Sender. |
| `recipient_list=["manager@shop.com"],` | Recipients. One person → single-item list. |
| `fail_silently=False,` | "If email fails, raise." `False` = "don't stay silent". |
| `)` | End of `send_mail`. |
| `return f"{count} Sales, Total ${total}"` | "Return the result." Stored in Result Backend. |

---

### `sales/views.py` — Views

```python
from django.shortcuts import render, redirect

from .models import Sale
from .tasks import generate_daily_report


def dashboard(request):
    if request.method == "POST":
        product = request.POST.get("product_name", "").strip()
        amount = request.POST.get("amount", "").strip()

        if product and amount:
            Sale.objects.create(product_name=product, amount=amount)
            return redirect("dashboard")

    sales = Sale.objects.all().order_by("-sold_at")
    return render(request, "sales/dashboard.html", {"sales": sales})


def trigger_report(request):
    if request.method == "POST":
        generate_daily_report.delay()
    return redirect("dashboard")
```

**What does this file do?**
Two views:
- `dashboard`: shows sales + form to add a sale
- `trigger_report`: manually triggers the report task (for testing)

**Line by line:**

| Line | Meaning |
|------|---------|
| `from django.shortcuts import render, redirect` | "Bring `render` (show page) and `redirect` (move to another page)." |
| `from .models import Sale` | "Bring the `Sale` model." |
| `from .tasks import generate_daily_report` | "Bring the report task." |
| `def dashboard(request):` | "Define the dashboard view." `request` holds HTTP info. |
| `if request.method == "POST":` | "If the user submitted the form." |
| `product = request.POST.get("product_name", "").strip()` | "Read `product_name` from the form." |
| `amount = request.POST.get("amount", "").strip()` | "Read `amount`." |
| `if product and amount:` | "If both are filled..." |
| `Sale.objects.create(product_name=product, amount=amount)` | "...create a new sale." |
| `return redirect("dashboard")` | "Reload the page." |
| `sales = Sale.objects.all().order_by("-sold_at")` | "Fetch all sales, newest first." The `-` = descending. |
| `return render(request, "sales/dashboard.html", {"sales": sales})` | "Render the dashboard with the sales list." |
| `def trigger_report(request):` | "The manual trigger view." |
| `if request.method == "POST":` | "On button click..." |
| `generate_daily_report.delay()` | "...send the task to the queue." |
| `return redirect("dashboard")` | "Back to dashboard." |

---

### `sales/urls.py` — App routes

```python
from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("trigger-report/", views.trigger_report, name="trigger_report"),
]
```

| Line | Meaning |
|------|---------|
| `from django.urls import path` | "Bring `path`." |
| `from . import views` | "Bring the views module." |
| `urlpatterns = [` | "Define a list of routes." The name matters — Django looks for exactly this list. |
| `path("", views.dashboard, name="dashboard")` | "`/sales/` → dashboard." |
| `path("trigger-report/", views.trigger_report, name="trigger_report")` | "`/sales/trigger-report/` → trigger view." |
| `]` | End. |

---

### `templates/sales/dashboard.html` — Template

```html
<!DOCTYPE html>
<html>
<head>
  <title>Shop Dashboard</title>
  <style>
    body { font-family: sans-serif; max-width: 700px; margin: 50px auto; padding: 20px; }
    form { background: #f5f5f5; padding: 20px; border-radius: 8px; margin-bottom: 30px; }
    input { padding: 8px; margin: 5px 0; width: 100%; box-sizing: border-box; }
    button { padding: 10px 20px; background: #0066cc; color: white; border: none; border-radius: 4px; cursor: pointer; margin-top: 10px; }
    .sale { padding: 8px; background: white; border-radius: 4px; margin: 5px 0; border: 1px solid #ddd; }
    .actions { margin-top: 20px; padding: 15px; background: #e7f3ff; border-radius: 8px; }
  </style>
</head>
<body>
  <h1>Shop Dashboard</h1>

  <h2>Add a New Sale</h2>
  <form method="post">
    {% csrf_token %}
    <label>Product name:</label>
    <input type="text" name="product_name" required>
    <label>Amount (USD):</label>
    <input type="number" step="0.01" name="amount" required>
    <button type="submit">Add Sale</button>
  </form>

  <h2>Recent Sales</h2>
  {% for sale in sales %}
    <div class="sale">
      <strong>{{ sale.product_name }}</strong> — ${{ sale.amount }}
      <small style="color: gray;">({{ sale.sold_at }})</small>
    </div>
  {% empty %}
    <p>No sales yet.</p>
  {% endfor %}

  <div class="actions">
    <h3>Test Nightly Report</h3>
    <p>This button triggers the same task that Beat runs at 2 AM:</p>
    <form method="post" action="{% url 'trigger_report' %}">
      {% csrf_token %}
      <button type="submit">Generate Report Now</button>
    </form>
  </div>
</body>
</html>
```

| Line | Meaning |
|------|---------|
| `<!DOCTYPE html>` | HTML5 declaration. |
| `<style>...</style>` | Internal CSS. |
| `body { max-width: 700px; margin: 50px auto; }` | Center the page, max 700px. |
| `<h1>Shop Dashboard</h1>` | Page title. |
| `<form method="post">` | POST form. |
| `{% csrf_token %}` | **CSRF token.** Without it, Django rejects POST. |
| `<input type="text" name="product_name" required>` | Text field, required. |
| `<input type="number" step="0.01" name="amount" required>` | Number field with 2 decimals. |
| `<button type="submit">Add Sale</button>` | Submit. |
| `{% for sale in sales %}` | "For each sale..." |
| `<div class="sale">` | A box per sale. |
| `<strong>{{ sale.product_name }}</strong>` | Bold product name. |
| `— ${{ sale.amount }}` | Amount. |
| `{% empty %}` | "If list is empty..." |
| `<p>No sales yet.</p>` | "...show this." |
| `{% endfor %}` | End loop. |
| `<div class="actions">` | Test button box. |
| `<form method="post" action="{% url 'trigger_report' %}">` | Form to trigger view. |
| `<button type="submit">Generate Report Now</button>` | Trigger button. |

---

## 🧪 Part 7: Troubleshooting

### Issue 1: Beat doesn't run

**Symptom:** No output in the Beat terminal.

**Fix:**
- Make sure you ran `celery -A config beat --loglevel=info` (not `worker`).
- Make sure `CELERY_BEAT_SCHEDULE` is defined in `settings.py`.

### Issue 2: Beat pushes tasks but Worker doesn't execute

**Cause:** Worker isn't running.

**Fix:** Start the Worker in a separate terminal.

### Issue 3: On Windows, Worker doesn't execute tasks

**Fix:** Add `--pool=solo` to the Worker command.

### Issue 4: Wrong timing (e.g., 2 PM instead of 2 AM)

**Cause:** Wrong timezone.

**Fix:** Verify `CELERY_TIMEZONE = "Asia/Tehran"` in `settings.py`.

### Issue 5: `Error 10061 connecting to localhost:6379`

**Cause:** Redis not running.

**Fix:** `memurai-cli ping` (or `redis-cli ping`). If no `PONG`, start Redis (Lesson 2).

---

## 🧠 Part 8: Summary and Key Concepts

1. **Celery Beat** is a **scheduler** that pushes tasks to the queue at specific times.
2. **Beat and Worker are separate processes.** Both must run simultaneously.
3. **`CELERY_BEAT_SCHEDULE`** is a dictionary saying what runs when.
4. **`crontab`** is a standard format. E.g., `crontab(hour=2, minute=0)` = every day at 2:00 AM.
5. **`*/N` syntax** = "every Nth". E.g., `minute="*/5"` = every 5 minutes.
6. **For testing**, use `schedule=60.0` = every 60 seconds.
7. **`CELERY_TIMEZONE`** is critical for Beat — "2 AM" must mean something.
8. **This pattern is industry standard** — nightly reports, cleanup, recurring emails all use it.

---

## ⚠️ Part 9: Security Note

Development defaults. For production:

| Setting | Current (dev) | Production requirement |
|---------|---------------|------------------------|
| `SECRET_KEY` | Default | Random secret in `.env` |
| `DEBUG` | `True` | `False` |
| `ALLOWED_HOSTS` | Default | Your real domain |
| Redis auth | None | Password + `bind 127.0.0.1` |
| `EMAIL_BACKEND` | console | Real SMTP |
| User auth | None | `login_required` |

**Where we cover it:** Lessons 28–32 (Deployment chapter).

---

## ⏭ Part 10: Next Lesson

**Lesson 8 — Priority Queues and Task Routing**

File: `en/08-priority-queues/README.md`

In the next lesson:

- Learn how to **route tasks to different queues** (e.g., "urgent" queue, "normal" queue).
- Meet `task_routes`.
- Build a real project: **notification system with priorities** (urgent security alerts, normal marketing notifications).

**Before next lesson:** rebuild `projects/07-daily-sales-report` from scratch and type the code yourself (do not copy-paste).
