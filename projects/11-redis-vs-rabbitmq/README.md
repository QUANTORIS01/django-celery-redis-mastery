[🇮🇷 فارسی](/projects/11-redis-vs-rabbitmq/README.fa.md)

# Project 11 — Infrastructure Alert System with Broker Switching

## 🎯 Purpose

An infrastructure alert system that routes alerts to different queues based on severity. Then we switch between **Redis** and **RabbitMQ** using an environment variable (`BROKER`) and compare their performance.

---

## 🧠 Why This Project?

Up to Lesson 10, we always used Redis as the Broker. But **RabbitMQ** is also one of the most popular Brokers. In this project:

- **Three queues** with different priorities (`critical`, `warning`, `info`)
- **Two Brokers** switchable with one variable
- **Benchmark** to measure enqueue speed
- Real **Durability** experience

---

## 📚 Related Lesson

- 🇬🇧 [**Lesson 11 — Redis vs RabbitMQ**](/en/11-redis-vs-rabbitmq/README.md)
- 🇮🇷 [<span dir='rtl'>درس ۱۱ — مقایسه Redis و RabbitMQ</span>](/fa/11-redis-vs-rabbitmq/README.md)

---

## 📁 Project Structure

```
11-redis-vs-rabbitmq/
├── .venv/
├── requirements.txt
├── manage.py
├── config/
│   ├── __init__.py
│   ├── celery.py
│   ├── settings.py          ← broker selection via BROKER env var
│   └── urls.py
├── alerts/
│   ├── apps.py
│   ├── models.py            ← Alert
│   ├── tasks.py             ← 3 tasks with different queues
│   ├── views.py
│   └── urls.py
└── templates/alerts/
    └── dashboard.html
```

---

## 🧰 Prerequisites

- **Python 3.10+**
- **Redis** (for Result Backend + default Broker)
- **RabbitMQ** (optional, for comparison)

---

## 🚀 How to Run

### Step 1 — Setup

```bash
cd projects/11-redis-vs-rabbitmq
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
```

### Step 2 — Run with Redis (default)

```powershell
# Terminal 1
python manage.py runserver

# Terminal 2
celery -A config worker -Q critical,warning,info --loglevel=info --pool=solo
```

In the Worker terminal you should see:

```
transport: redis://:**@localhost:6379/0
Connected to redis://:**@localhost:6379/0
```

### Step 3 — Run with RabbitMQ

```powershell
# Terminal 1
$env:BROKER="rabbitmq"
python manage.py runserver

# Terminal 2
$env:BROKER="rabbitmq"
celery -A config worker -Q critical,warning,info --loglevel=info --pool=solo
```

In the Worker terminal you should see:

```
transport: amqp://guest:**@localhost:5672//
Connected to amqp://guest:**@127.0.0.1:5672//
```

**Note:** To unset the env var on Windows:
```powershell
Remove-Item Env:BROKER
```

---

## ⚠️ Important: Celery 5.4 vs RabbitMQ 4.4+ Compatibility

If you're using **RabbitMQ 4.3 or higher**, you may hit:

```
INTERNAL_ERROR - Feature `transient_nonexcl_queues` is deprecated.
```

**Cause:** Celery 5.4 (more precisely `kombu`) uses `transient_nonexcl` queues for the pidbox queue. RabbitMQ 4.3+ rejects them by default.

**Temporary fix:** Create `%APPDATA%\RabbitMQ\rabbitmq.conf` and add:

```ini
deprecated_features.permit.transient_nonexcl_queues = true
```

Then restart the service:

```powershell
net stop RabbitMQ
net start RabbitMQ
```

**Permanent fix:** Upgrade to Celery 5.7+ which makes `kombu` compatible with durable queues.

---

## 🧪 Testing

### Test 1 — Send alerts from the dashboard

1. Go to `http://127.0.0.1:8000/alerts/`
2. Send a `Critical` alert → `[SMS+EMAIL]` in Worker logs
3. Send a `Warning` alert → `[EMAIL]`
4. Send an `Info` alert → `[LOG]`

### Test 2 — Benchmark

1. Click **Run Benchmark**
2. Result: `Sent 20 alerts in X.XXXXs (broker: ...)`
3. Worker processes 20 tasks back-to-back

### Test 3 — Compare Redis vs RabbitMQ

1. Run with Redis, hit Benchmark, note the time
2. Run with `$env:BROKER="rabbitmq"`, hit Benchmark, note the time
3. **Compare:** Redis is usually faster (in-memory, simpler); RabbitMQ slightly slower but more features

### Test 4 — Durability with RabbitMQ

**This is the best lesson of this project:**

1. Stop the Worker (`Ctrl+C`)
2. Send 10 alerts from the dashboard (with RabbitMQ)
3. Tasks stay in RabbitMQ queue (Worker is down)
4. Restart the Worker
5. **Watch:** all 10 tasks are picked up and executed — none lost

**With Redis:** tasks also stay in the queue (Redis has queues too), but if Redis **restarts or crashes**, data may be lost. RabbitMQ has stronger durability.

---

## ✅ Success Checklist

- [ ] `memurai-cli ping` → `PONG`
- [ ] Run with Redis: three queues in Worker (`critical`, `warning`, `info`)
- [ ] Critical → `SMS+EMAIL` channel
- [ ] Warning → `EMAIL` channel
- [ ] Info → `LOG` channel
- [ ] Benchmark with Redis: time recorded
- [ ] RabbitMQ installed and running
- [ ] Run with RabbitMQ: `$env:BROKER="rabbitmq"` before running Django and Worker
- [ ] Worker with RabbitMQ: `Connected to amqp://guest:**@127.0.0.1:5672//`
- [ ] Benchmark with RabbitMQ: time recorded
- [ ] **Durability test:** with Worker down, tasks stay in RabbitMQ and all execute after Worker restarts

---

## 🧠 Key Concepts

1. **Broker switching via env var** — `BROKER=redis` or `BROKER=rabbitmq`
2. **Result Backend stays Redis** — even when Broker changes
3. **Redis is faster** for enqueue (in-memory, simpler)
4. **RabbitMQ is more durable** — messages survive Worker downtime and RabbitMQ restarts
5. **RabbitMQ has more advanced features** — routing (exchanges), dead-letter, priority queues, transactions
6. **Project architecture** with `CELERY_TASK_QUEUES` and `CELERY_TASK_ROUTES` works identically for both Brokers

---

## ⚠️ Security

| Setting | Current (dev) | Production requirement |
|---------|---------------|------------------------|
| `SECRET_KEY` | Django default | Random secret in `.env` |
| `DEBUG` | `True` | `False` |
| Redis auth | None | Password + `bind 127.0.0.1` |
| RabbitMQ auth | `guest/guest` | Dedicated user + TLS |

**Covered in Lessons 28–32 (Deployment).**

---

## ⏭ Next Lesson

**Lesson 12 — What Is Caching and What to Cache?**

File: `en/12-what-is-caching/README.md`
