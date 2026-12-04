[🇮🇷 فارسی](/fa/11-redis-vs-rabbitmq/README.md)

# Lesson 11 — Redis vs RabbitMQ

## 🎯 Goal

By the end of this lesson:

- You'll understand what **RabbitMQ** is and how it differs from Redis.
- You'll install **RabbitMQ** on Windows, Linux, and macOS **step by step**.
- You'll meet **AMQP**, **Exchanges**, **Routing Keys**, and **Durable Queues**.
- You'll configure the project to switch between Redis and RabbitMQ via an **environment variable**.
- You'll fully understand the **Celery 5.4 vs RabbitMQ 4.4+ compatibility issue** and how to fix it.
- You'll understand the code of Project 11 **line by line**.

**Prerequisite:** Read this lesson after Lesson 10.

---

## 📖 Part 1: What Is RabbitMQ? (with an everyday example)

### The Advanced Post Office Story

In Lesson 2, you met Redis. Redis is a **fast whiteboard**: write something, read it quickly. It has queues too, but they're like a **simple line**.

Now imagine a **very advanced post office**:

- **Delivery windows (Exchanges):** each window handles a specific type of letter.
- **Labels on letters (Routing Keys):** each letter is labeled "urgent", "normal", or "promotional".
- **Mailboxes (Queues):** each box holds letters of one specific type.
- **Mail carriers (Workers):** each carrier takes letters from a specific box.
- **Safe (Durable):** letters survive even if the post office catches fire.

**RabbitMQ is exactly this advanced post office.** More complex than Redis, but with far more capabilities.

### What Exactly Is RabbitMQ?

**RabbitMQ** is a **Message Broker** using the **AMQP** protocol (Advanced Message Queuing Protocol). AMQP is an **open standard** for message exchange between systems.

---

## 📖 Part 2: Installing RabbitMQ — Step by Step

### 🪟 Windows

#### Method 1 (recommended): Docker

**Why Docker?** No manual Erlang installation; everything is managed inside the container. On Windows, this is the most stable approach.

**Prerequisite:** Docker Desktop installed and running.

```powershell
docker run -d --name rabbitmq -p 5672:5672 -p 15672:15672 rabbitmq:3-management
```

**Line by line:**


| Part | Meaning |
|------|---------|
| `docker run` | "Run a container." |
| `-d` | "Detached (in background)." |
| `--name rabbitmq` | "Container name: `rabbitmq`." |
| `-p 5672:5672` | "Map AMQP port 5672 from container to host." |
| `-p 15672:15672` | "Map management dashboard port 15672." |
| `rabbitmq:3-management` | "Official RabbitMQ image with management plugin." |


**Test:** go to `http://localhost:15672` (`guest` / `guest`).

#### Method 2: Official installer (requires Erlang)

**Prerequisite:** **Erlang** 64-bit installed.

1. Download and install 64-bit Erlang from `https://www.erlang.org/downloads`.
2. Download and run `rabbitmq-server-{version}.exe` from `https://www.rabbitmq.com/install-windows.html`.
3. The installer registers RabbitMQ as a Windows service and starts it automatically.

**Enable management dashboard:**

```powershell
cd "C:\Program Files\RabbitMQ Server\rabbitmq_server-*\sbin"
.\rabbitmq-plugins.bat enable rabbitmq_management
net stop RabbitMQ
net start RabbitMQ
```

**Test:** `http://localhost:15672` → `guest` / `guest`.

---

### 🐧 Linux (Ubuntu / Debian)

```bash
sudo apt update
sudo apt install -y curl gnupg apt-transport-https
```

**Line by line:**


| Part | Meaning |
|------|---------|
| `apt update` | "Refresh package list." |
| `apt install -y` | "Install without confirmation." |
| `curl gnupg apt-transport-https` | "Required tools for downloads and security verification." |


**Install RabbitMQ:**

```bash
sudo apt install -y rabbitmq-server
sudo systemctl enable --now rabbitmq-server
```

**Line by line:**


| Part | Meaning |
|------|---------|
| `rabbitmq-server` | "The RabbitMQ package." |
| `systemctl enable --now` | "Enable the service and start it now." |


**Enable dashboard:**

```bash
sudo rabbitmq-plugins enable rabbitmq_management
```

**Test:** `http://localhost:15672` → `guest` / `guest`.

---

### 🍎 macOS

```bash
brew update
brew install rabbitmq
```

**Line by line:**


| Part | Meaning |
|------|---------|
| `brew update` | "Update Homebrew." |
| `brew install rabbitmq` | "Install RabbitMQ" (Erlang is installed automatically). |


**Note:** brew does **not** start the service automatically. To start:

```bash
brew services start rabbitmq
```

**Enable dashboard:**

```bash
rabbitmq-plugins enable rabbitmq_management
```

**Test:** `http://localhost:15672` → `guest` / `guest`.

---

## 📖 Part 3: AMQP Protocol and Core Concepts

### What Is AMQP?

**AMQP** = **A**dvanced **M**essage **Q**ueuing **P**rotocol. An **open standard** for message exchange between distributed systems. RabbitMQ is the most popular implementation of AMQP.

### Four Core AMQP Concepts

**1. Producer:** the program that sends messages. In our project, the Django view.

**2. Exchange:** the post office window. Receives messages and routes them to queue(s) based on **exchange type**.

**3. Queue:** the mailbox. Holds messages until a Consumer takes them.

**4. Consumer:** the program that takes messages from the queue. In our project, the Celery Worker.

### Exchange Types


| Type | Behavior | Example |
|------|----------|---------|
| **direct** | Routes messages to a queue whose `routing_key` matches exactly[reference:19]. | `routing_key="critical"` → `critical` queue |
| **topic** | Pattern-based. `*` matches one word, `#` matches zero or more[reference:20]. | `routing_key="order.*"` → all `order.` queues |
| **fanout** | Routes messages to **all** bound queues. | Notify all Workers |
| **headers** | Based on message headers (not routing key). | Complex filtering |


**In Celery, the default is `direct`**.

### Durable Queue — The Heart of RabbitMQ Durability

**Durable** means "lasting". A durable queue is stored **on disk**, not just in RAM. If RabbitMQ restarts, the queue and its messages **survive**.

**Comparison with Redis:**


| | Redis | RabbitMQ |
|---|-------|----------|
| **Storage** | RAM (primary), disk (optional) | Disk (for durable queues) |
| **Durability** | Medium (AOF/RDB) | High (Durable + Quorum) |
| **Delivery guarantee** | Basic | Strong (ack + confirm) |
| **Speed** | Very high (in-memory) | High (disk-backed) |


---

## 📖 Part 4: Celery 5.4 vs RabbitMQ 4.4+ Compatibility

### Why Does This Happen?

**RabbitMQ 4.3+** has **deprecated** a legacy feature called **`transient_nonexcl_queues`** and **rejects it by default**.

This means queues that are **both `durable=false` and `exclusive=false`** (temporary, non-exclusive queues) are **rejected**.

**Celery 5.4** (specifically `kombu`) uses this queue type for the **pidbox** queue (the one Flower and `celery inspect` use for remote control). So RabbitMQ 4.4+ rejects Celery's request with:

```
INTERNAL_ERROR - Feature `transient_nonexcl_queues` is deprecated.
```

**Result:** the Worker keeps retrying to connect, but cannot declare queues. **Tasks reach the queue (Benchmark works), but the Worker cannot execute them.**

### Temporary fix: enable `deprecated_features`

Create the RabbitMQ config file (path depends on OS):


| OS | Path to `rabbitmq.conf` |
|----|------------------------|
| **Windows** | `%APPDATA%\RabbitMQ\rabbitmq.conf` |
| **Linux** | `/etc/rabbitmq/rabbitmq.conf` |
| **macOS** | `/opt/homebrew/etc/rabbitmq/rabbitmq.conf` |


**Windows (PowerShell):**

```powershell
mkdir $env:APPDATA\RabbitMQ -Force
"deprecated_features.permit.transient_nonexcl_queues = true" | Out-File -Encoding utf8 $env:APPDATA\RabbitMQ\rabbitmq.conf
net stop RabbitMQ
net start RabbitMQ
```

**Linux:**

```bash
echo "deprecated_features.permit.transient_nonexcl_queues = true" | sudo tee /etc/rabbitmq/rabbitmq.conf
sudo systemctl restart rabbitmq-server
```

**macOS:**

```bash
echo "deprecated_features.permit.transient_nonexcl_queues = true" >> /opt/homebrew/etc/rabbitmq/rabbitmq.conf
brew services restart rabbitmq
```

**Explanation:** this line tells RabbitMQ "even though `transient_nonexcl_queues` is deprecated, allow Celery to use it for now".

### Permanent fix: upgrade to Celery 5.7+

**Celery 5.7** (upcoming) uses **Durable Queues** by default and no longer needs `transient_nonexcl_queues`. Until then, the temporary fix above is sufficient.

---

## 📖 Part 5: Switching Between Redis and RabbitMQ with One Env Var

### Why Switch?

**Real comparison:** with one environment variable (`BROKER`), you switch between Redis and RabbitMQ without changing any code. This is the best way to **benchmark** and **understand the differences**.

### `config/settings.py`

```python
import os
from kombu import Queue

BROKER = os.environ.get("BROKER", "redis").lower()

if BROKER == "rabbitmq":
    CELERY_BROKER_URL = "amqp://guest:guest@localhost:5672//"
else:
    CELERY_BROKER_URL = "redis://localhost:6379/0"

CELERY_RESULT_BACKEND = "redis://localhost:6379/1"
```

**Line by line:**


| Line | Meaning |
|------|---------|
| `import os` | "OS module for reading environment variables." |
| `BROKER = os.environ.get("BROKER", "redis").lower()` | **"Read the `BROKER` env var. If absent, default to `redis`. And lowercase it."** |
| `if BROKER == "rabbitmq":` | "If `BROKER` is `rabbitmq`..." |
| `CELERY_BROKER_URL = "amqp://guest:guest@localhost:5672//"` | "...set Broker to AMQP." `amqp://` protocol, `guest:guest` user/pass, `localhost:5672`, `//` default vhost. |
| `else:` | "Otherwise..." |
| `CELERY_BROKER_URL = "redis://localhost:6379/0"` | "...set Broker to Redis." |
| `CELERY_RESULT_BACKEND = "redis://localhost:6379/1"` | **"Result Backend always stays Redis"** — even when Broker changes. |


**Intentional repetition from Lessons 2–10:** `CELERY_BROKER_URL` and `CELERY_RESULT_BACKEND` appeared in every project.

---

## 📖 Part 6: Queues and Routing

```python
CELERY_TASK_QUEUES = (
    Queue("critical"),
    Queue("warning"),
    Queue("info"),
)
CELERY_TASK_DEFAULT_QUEUE = "info"

CELERY_TASK_ROUTES = {
    "alerts.tasks.deliver_critical_alert": {"queue": "critical"},
    "alerts.tasks.deliver_warning_alert": {"queue": "warning"},
    "alerts.tasks.deliver_info_alert": {"queue": "info"},
}
```

**Line by line:**


| Line | Meaning |
|------|---------|
| `CELERY_TASK_QUEUES = (` | "List of queues." |
| `Queue("critical"),` | "`critical` queue for urgent alerts." |
| `Queue("warning"),` | "`warning` queue for medium alerts." |
| `Queue("info"),` | "`info` queue for informational alerts." |
| `CELERY_TASK_DEFAULT_QUEUE = "info"` | "If no queue specified, use `info`." |
| `CELERY_TASK_ROUTES = {` | "Routing notebook." |
| `"alerts.tasks.deliver_critical_alert": {"queue": "critical"},` | "`deliver_critical_alert` → `critical`." |
| `}` | End dict. |


**Intentional repetition from Lessons 8 and 10:** `CELERY_TASK_QUEUES` and `CELERY_TASK_ROUTES` were covered before.

---

## 🧪 Part 7: Project 11 Code, Line by Line

### 🔹 `requirements.txt`

```text
Django==5.0.6
celery==5.4.0
redis>=6.1.0
packaging==24.2
flower==2.0.1
```

**Note:** for RabbitMQ **no extra package is needed**. `celery` uses `kombu` which supports AMQP. Only the **RabbitMQ server** must be installed.

---

### 🔹 `config/celery.py`

```python
import os
from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

app = Celery("config")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

app.conf.broker_connection_retry_on_startup = True
```

**Explanation:** **full repeat from Lessons 3–10** — this file is identical in every project.


| Line | Meaning |
|------|---------|
| `import os` | "OS module." |
| `from celery import Celery` | "The `Celery` class." |
| `os.environ.setdefault(...)` | **Critical:** "If Django settings not set, use `config.settings`." |
| `app = Celery("config")` | "Celery instance." |
| `app.config_from_object(...)` | "Read from `settings.py`, only `CELERY_*`." |
| `app.autodiscover_tasks()` | "Find tasks." |
| `broker_connection_retry_on_startup = True` | "Retry connection at startup." |


---

### 🔹 `config/__init__.py`

```python
from .celery import app as celery_app

__all__ = ("celery_app",)
```

**Explanation:** **full repeat from Lessons 3–10** — ensures Celery loads at Django startup.

---

### 🔹 `config/urls.py`

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("alerts/", include("alerts.urls")),
]
```

**Explanation:** **full repeat from Lessons 3–10**.

---

### 🔹 `alerts/models.py`

```python
from django.db import models


class Alert(models.Model):
    class Severity(models.TextChoices):
        CRITICAL = "critical", "Critical"
        WARNING = "warning", "Warning"
        INFO = "info", "Info"

    severity = models.CharField(max_length=10, choices=Severity.choices)
    source = models.CharField(max_length=100)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    delivered = models.BooleanField(default=False)
    delivered_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"[{self.severity}] {self.source}: {self.message[:50]}"
```

**Line by line:**


| Line | Meaning |
|------|---------|
| `from django.db import models` | "Database model tool." |
| `class Alert(models.Model):` | "`Alert` table." |
| `class Severity(models.TextChoices):` | "Enum: critical / warning / info." |
| `severity = models.CharField(...)` | "Severity column." |
| `source = models.CharField(max_length=100)` | "Source column (e.g., `database`, `server-1`)." |
| `message = models.TextField()` | "Alert message." |
| `created_at = models.DateTimeField(auto_now_add=True)` | "Created at, auto." |
| `delivered = models.BooleanField(default=False)` | "Delivered?" default `False`. |
| `delivered_at = models.DateTimeField(null=True, blank=True)` | "Delivery time." |
| `class Meta: ordering = ["-created_at"]` | "Default order: newest first." |
| `def __str__(self): ...` | "String representation." |


**Intentional repetition from Lessons 5, 6, 9, 10.**

---

### 🔹 `alerts/tasks.py`

```python
import time

from celery import shared_task
from django.utils import timezone

from .models import Alert


def _deliver(alert, channel):
    print(f"[{channel}] Delivering alert #{alert.id}: {alert.message}")
    time.sleep(1)
    print(f"[{channel}] Alert #{alert.id} delivered.")
    Alert.objects.filter(id=alert.id).update(
        delivered=True, delivered_at=timezone.now()
    )


@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3, retry_backoff=True)
def deliver_critical_alert(self, alert_id):
    alert = Alert.objects.get(id=alert_id)
    _deliver(alert, "SMS+EMAIL")
    return f"Critical alert {alert_id} delivered"


@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3, retry_backoff=True)
def deliver_warning_alert(self, alert_id):
    alert = Alert.objects.get(id=alert_id)
    _deliver(alert, "EMAIL")
    return f"Warning alert {alert_id} delivered"


@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3, retry_backoff=True)
def deliver_info_alert(self, alert_id):
    alert = Alert.objects.get(id=alert_id)
    _deliver(alert, "LOG")
    return f"Info alert {alert_id} delivered"
```

**Line by line:**

**Helper `_deliver`:**


| Line | Meaning |
|------|---------|
| `def _deliver(alert, channel):` | "Internal helper." `_` = "don't call from outside." |
| `print(f"[{channel}] Delivering alert #{alert.id}: {alert.message}")` | "Print: start." |
| `time.sleep(1)` | "1s pause (simulation)." |
| `print(f"[{channel}] Alert #{alert.id} delivered.")` | "Print: delivered." |
| `Alert.objects.filter(id=alert.id).update(delivered=True, delivered_at=timezone.now())` | "Set `delivered=True` in DB." |


**Three tasks:**


| Line | Meaning |
|------|---------|
| `@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3, retry_backoff=True)` | **Task decorator.** **Full repeat from Lessons 4, 5, 9, 10.** |
| `def deliver_critical_alert(self, alert_id):` | "Critical alert task." |
| `alert = Alert.objects.get(id=alert_id)` | "Fetch the alert." |
| `_deliver(alert, "SMS+EMAIL")` | "Deliver via `SMS+EMAIL`." |
| `return f"..."` | "Return result." |


---

### 🔹 `alerts/views.py`

```python
import time

from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import render, redirect

from .models import Alert
from .tasks import (
    deliver_critical_alert,
    deliver_warning_alert,
    deliver_info_alert,
)


def dashboard(request):
    if request.method == "POST":
        severity = request.POST.get("severity", "info")
        source = request.POST.get("source", "unknown")
        message = request.POST.get("message", "").strip()

        if message:
            alert = Alert.objects.create(
                severity=severity, source=source, message=message
            )
            if severity == Alert.Severity.CRITICAL:
                deliver_critical_alert.delay(alert.id)
            elif severity == Alert.Severity.WARNING:
                deliver_warning_alert.delay(alert.id)
            else:
                deliver_info_alert.delay(alert.id)

        return redirect("dashboard")

    alerts = Alert.objects.all()[:20]
    return render(request, "alerts/dashboard.html", {"alerts": alerts})


def benchmark(request):
    start = time.perf_counter()

    for i in range(20):
        alert = Alert.objects.create(
            severity=Alert.Severity.INFO,
            source="benchmark",
            message=f"Benchmark alert #{i+1}",
        )
        deliver_info_alert.delay(alert.id)

    elapsed = time.perf_counter() - start

    return JsonResponse({
        "alerts_sent": 20,
        "elapsed_seconds": round(elapsed, 4),
        "broker": settings.CELERY_BROKER_URL,
    })
```

**Line by line:**


| Line | Meaning |
|------|---------|
| `import time` | "Time module for benchmark." |
| `from django.conf import settings` | "Access settings (to read `CELERY_BROKER_URL`)." |
| `from django.http import JsonResponse` | "JSON responses." |
| `from .models import Alert` | "Model." |
| `from .tasks import ...` | "Three tasks." |
| `def dashboard(request):` | "Dashboard view." |
| `if request.method == "POST":` | "If form submitted." |
| `severity = request.POST.get("severity", "info")` | "Read severity." |
| `alert = Alert.objects.create(...)` | "Save alert." |
| `if severity == Alert.Severity.CRITICAL:` | "If critical..." |
| `deliver_critical_alert.delay(alert.id)` | "...enqueue critical task." |
| `elif severity == Alert.Severity.WARNING:` | "If warning..." |
| `deliver_warning_alert.delay(alert.id)` | "...enqueue warning task." |
| `else:` | "Else (info)..." |
| `deliver_info_alert.delay(alert.id)` | "...enqueue info task." |
| `return redirect("dashboard")` | "Redirect." |
| `return render(...)` | "On GET, show dashboard." |
| `def benchmark(request):` | "Benchmark view." |
| `start = time.perf_counter()` | "Start time." |
| `for i in range(20):` | "Loop 20 times." |
| `alert = Alert.objects.create(...)` | "Create alert." |
| `deliver_info_alert.delay(alert.id)` | "Enqueue." |
| `elapsed = time.perf_counter() - start` | "Total time." |
| `return JsonResponse({...})` | "Return result." |


**Intentional repetition from Lessons 3–10.**

---

## 🚀 Part 8: Running and Testing

### Step 1 — Run with Redis (default)

**Terminal 1 — Django:**
```powershell
python manage.py runserver
```

**Terminal 2 — Worker:**
```powershell
celery -A config worker -Q critical,warning,info --loglevel=info --pool=solo
```

**Test:** go to `http://127.0.0.1:8000/alerts/`, send alerts, hit Benchmark, note the time.

### Step 2 — Switch to RabbitMQ

**Terminal 1 — Django:**
```powershell
$env:BROKER="rabbitmq"
python manage.py runserver
```

**Terminal 2 — Worker:**
```powershell
$env:BROKER="rabbitmq"
celery -A config worker -Q critical,warning,info --loglevel=info --pool=solo
```

**Expected in Worker:** `Connected to amqp://guest:**@127.0.0.1:5672//`

**Test:** hit Benchmark again, compare the time with Redis.

### Durability test with RabbitMQ

**This is the best lesson of this project:**

1. Stop the Worker (`Ctrl+C`)
2. Send 10 alerts from the dashboard (with RabbitMQ)
3. Restart the Worker
4. **Watch:** all 10 tasks are picked up and executed — none lost

---

## ✅ Part 9: Success Checklist

- [ ] RabbitMQ installed and running (Docker, installer, apt, or brew)
- [ ] RabbitMQ dashboard at `http://localhost:15672`
- [ ] Run with Redis: three queues in Worker
- [ ] Critical → `SMS+EMAIL`
- [ ] Warning → `EMAIL`
- [ ] Info → `LOG`
- [ ] Benchmark with Redis: time recorded
- [ ] Run with RabbitMQ: `$env:BROKER="rabbitmq"`
- [ ] Worker with RabbitMQ: `Connected to amqp://guest:**@127.0.0.1:5672//`
- [ ] Benchmark with RabbitMQ: time recorded
- [ ] **Durability test:** Worker down → send alerts → Worker up → all execute

---

## 🧪 Part 10: Troubleshooting

### Issue 1: `INTERNAL_ERROR - Feature transient_nonexcl_queues is deprecated`

**Cause:** RabbitMQ 4.3+ rejects this feature.

**Fix:** add `deprecated_features.permit.transient_nonexcl_queues = true` to `rabbitmq.conf` (Part 4).

### Issue 2: Worker can't connect to RabbitMQ

**Cause:** RabbitMQ not running, or wrong address.

**Fix:** open `http://localhost:15672`. If it fails, restart RabbitMQ.

### Issue 3: Worker uses Redis but not RabbitMQ

**Cause:** `BROKER` env var not set, or terminal not restarted.

**Fix:** set `$env:BROKER="rabbitmq"` **before** running Celery.

### Issue 4: `Error 10061 connecting to localhost:6379`

**Cause:** Redis is off (for Result Backend).

**Fix:** `memurai-cli ping`. Redis must always run because Result Backend stays Redis.

---

## 🧠 Part 11: Summary and Key Concepts

1. **RabbitMQ** is an **AMQP**-based Message Broker — an open standard.
2. **Four AMQP concepts:** Producer, Exchange, Queue, Consumer.
3. **Durable Queue** = stored on disk, survives RabbitMQ restarts.
4. **Redis is faster** (in-memory); **RabbitMQ is more durable** (disk + Quorum).
5. **Switch via env var** — `BROKER=redis` or `BROKER=rabbitmq`, no code change.
6. **Result Backend stays Redis** even when Broker changes.
7. **Celery 5.4 vs RabbitMQ 4.4+** — fixed with `deprecated_features.permit.transient_nonexcl_queues = true`.
8. **Permanent fix:** upgrade to Celery 5.7+ which uses Durable Queues.

---

## ⚠️ Part 12: Security Note

| Setting | Current (dev) | Production requirement |
|---------|---------------|------------------------|
| RabbitMQ auth | `guest/guest` | Dedicated user + TLS |
| Redis auth | None | Password + `bind 127.0.0.1` |
| `SECRET_KEY` | Default | Random secret in `.env` |
| `DEBUG` | `True` | `False` |

**Covered in Lessons 28–32 (Deployment).**

---

## ⏭ Part 13: Next Lesson

**Lesson 12 — What Is Caching and What to Cache?**

File: `en/12-what-is-caching/README.md`

**Before next lesson:** rebuild `projects/11-redis-vs-rabbitmq` from scratch and type the code yourself.
