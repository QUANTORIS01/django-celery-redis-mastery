[🇮🇷 فارسی](/projects/07-daily-sales-report/README.fa.md)

# Project 07 — Daily Sales Report with Celery Beat

## 🎯 Purpose

A small shop system that **every night at 2 AM, automatically** generates a report of yesterday's sales and emails it to the manager — **with no manual work**.

This is the pattern used in **online stores, SaaS, and reporting systems** for scheduled reports.

---

## 🧠 Why This Project?

Up to Lesson 6, we always **manually** triggered tasks. But in the real world, many jobs must run **automatically at specific times**:

- Nightly sales reports
- Cleanup of old data
- Recurring user emails
- Syncing with external services

**Celery Beat** is built for exactly this: a **scheduler** that pushes tasks to the queue at specific times.

---

## 📚 Related Lesson

- 🇬🇧 [**Lesson 7 — Celery Beat: Scheduled Tasks**](/en/07-celery-beat-scheduling/README.md)
- 🇮🇷 [<span dir='rtl'>درس ۷ — Celery Beat: تسک‌های زمان‌بندی‌شده</span>](/fa/07-celery-beat-scheduling/README.md)

---

## 🧩 Two Processes, Not One!

Unlike earlier lessons, this project needs **three concurrent processes**:

| Process | Role | Command |
|---------|------|---------|
| **Django server** | Site & API | `python manage.py runserver` |
| **Celery Worker** | Executes tasks | `celery -A config worker --pool=solo` |
| **Celery Beat** | Schedules tasks | `celery -A config beat` |

> ⚠️ **Worker without Beat:** tasks never reach the queue.
> **Beat without Worker:** tasks reach the queue but never execute.
> **Both are required.**

---

## 📁 Project Structure

```
07-daily-sales-report/
├── .venv/
├── requirements.txt
├── manage.py
├── config/
│   ├── __init__.py
│   ├── celery.py
│   ├── settings.py          ← CELERY_BEAT_SCHEDULE
│   └── urls.py
├── sales/
│   ├── models.py            ← Sale
│   ├── tasks.py             ← generate_daily_report
│   ├── views.py
│   └── urls.py
└── templates/sales/
    └── dashboard.html
```

---

## 🧰 Prerequisites

1. **Python 3.10+**
2. **Redis running on localhost:6379**
3. **Windows users:** must use `--pool=solo` for the Worker.

```bash
redis-cli ping
# or on Windows: memurai-cli ping
# Expect: PONG
```

---

## 🚀 How to Run

### Terminal 1 — Setup

```bash
cd projects/07-daily-sales-report
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
```

### Terminal 2 — Django

```bash
python manage.py runserver
```

### Terminal 3 — Celery Worker

**Linux / macOS:**
```bash
celery -A config worker --loglevel=info
```

**Windows (required):**
```bash
celery -A config worker --loglevel=info --pool=solo
```

### Terminal 4 — Celery Beat

```bash
celery -A config beat --loglevel=info
```

---

## 🧪 Step-by-Step Verification

### Step 1 — Worker discovers the task

In the Worker terminal you should see:

```
[tasks]
  . sales.tasks.generate_daily_report
```

### Step 2 — Beat starts

In the Beat terminal you should see:

```
beat: Starting...
Scheduler: Sending due task daily-sales-report (sales.tasks.generate_daily_report)
```

> **Note:** the `Sending due task` message only appears once the scheduled time arrives (2 AM). To test, use Step 3.

### Step 3 — Manual test (no waiting until 2 AM)

1. Open `http://127.0.0.1:8000/sales/`
2. Add a few sales (e.g., `Book: $25`, `Notebook: $10`)
3. Click **Generate Report Now**
4. In the Worker terminal you should see:

```
[INFO/MainProcess] Task sales.tasks.generate_daily_report[...] received
[WARNING/MainProcess] 
==================================================
Yesterday's Sales Report
=================
Number of sales: 2
Total income: $35

List of sales:
  - Book: $25.00
  - Notebook: $10.00
==================================================

[INFO/MainProcess] Task ... succeeded in 2.07s: '2 Sales, Total $35'
```

5. The email body appears in the Django terminal.

### Step 4 — Automated test (optional)

To see Beat in action without waiting until 2 AM, temporarily change in `settings.py`:

```python
"schedule": crontab(hour=2, minute=0),   # → "schedule": 60.0,
```

Restart Beat. Every 60 seconds, the Worker generates a new report. After testing, change `60.0` back to `crontab(hour=2, minute=0)`.

---

## ✅ Success Checklist

- [ ] `memurai-cli ping` (or `redis-cli ping`) → `PONG`
- [ ] **Three terminals** running (Django, Worker, Beat)
- [ ] Worker discovers `sales.tasks.generate_daily_report`
- [ ] Beat prints `beat: Starting...`
- [ ] Clicking Generate Report Now produces a report in the Worker
- [ ] Email body appears in the Django terminal

---

## 🧠 Key Concepts

1. **Celery Beat** is a **scheduler** that pushes tasks to the queue at specific times.
2. **Beat and Worker are separate processes.** Both must be running.
3. **`CELERY_BEAT_SCHEDULE`** defines what runs when.
4. **`crontab(hour=2, minute=0)`** = every day at 2:00 AM.
5. **`crontab`** is a standard format (hour, minute, day, month, day of week).
6. **For testing:** `schedule=60.0` runs every 60 seconds.
7. **This pattern is industry standard** — every system with nightly reports, cleanup jobs, or recurring emails.

---

## ⚠️ Security — What This Project Does NOT Do

| Setting | Current (dev) | Production requirement |
|---------|---------------|------------------------|
| `SECRET_KEY` | Django default | Random secret in `.env` |
| `DEBUG` | `True` | `False` |
| `ALLOWED_HOSTS` | Default | Your real domain |
| Redis auth | None | Password + `bind 127.0.0.1` |
| EMAIL_BACKEND | console | Real SMTP |
| User auth | None | login required |

**Where we cover it:** Lessons 28–32 (Deployment chapter).

---

## 🔴 What This Project Still Does NOT Cover

| Feature | Covered? |
|---------|----------|
| Beat with crontab | ✅ |
| Manual trigger for testing | ✅ |
| Automatic report | ✅ |
| Beat with interval (every N seconds) | ❌ (Lesson 8) |
| Beat with different timezones | ❌ (Lesson 8) |
| Priority queues | ❌ (Lesson 8) |
| Dead-Letter Queue | ❌ (Lesson 9) |
| Beat monitoring | ❌ (Lesson 10) |

---

## ⏭ Next Lesson

**Lesson 8 — Priority Queues and Task Routing**

File: `en/08-priority-queues/README.md`
