[🇮🇷 فارسی](/projects/09-payment-with-dlq/README.fa.md)

# Project 09 — Payment System with Dead-Letter Queue

## 🎯 Purpose

A payment system that stores **permanently failed** tasks in a **Dead-Letter Queue (DLQ)** so an admin can review and **manually retry** them.

---

## 🧠 Why DLQ?

When a task **permanently** fails, Celery gives up and marks it `FAILURE`. But in the real world, we don't want such tasks to silently disappear — they must be kept for review.

**DLQ is that "somewhere".** A separate queue/table that holds failed tasks.

---

## 📚 Related Lesson

- 🇬🇧 [**Lesson 9 — Dead-Letter Queue and Failure Recovery**](/en/09-dead-letter-queue/README.md)
- 🇮🇷 [<span dir='rtl'>درس ۰۹ — Dead-Letter Queue و بازیابی خطا</span>](/fa/09-dead-letter-queue/README.md)

---

## 🧩 Two Key Concepts

### 1. `task_failure` Signal

Celery has a **Signal** system. Whenever any task fails, the `task_failure` signal fires. We hook into it and save the failed task to the `FailedTask` table.

### 2. Permanent vs Transient Errors

- **Transient (`ConnectionError`, `TimeoutError`):** auto-retried via `autoretry_for`.
- **Permanent (`ValueError`):** not retried; goes straight to DLQ.

---

## 📁 Project Structure

```
09-payment-with-dlq/
├── .venv/
├── requirements.txt
├── manage.py
├── config/
│   ├── __init__.py
│   ├── celery.py
│   ├── settings.py          ← queues: payments + dlq
│   └── urls.py
├── payments/
│   ├── apps.py              ← registers the signal handler
│   ├── models.py            ← Payment + FailedTask
│   ├── tasks.py             ← process_payment + retry_failed_payment + signal
│   ├── views.py
│   └── urls.py
└── templates/payments/
    ├── form.html
    └── dlq_dashboard.html
```

---

## 🧰 Prerequisites

- **Python 3.10+**
- **Redis running on localhost:6379**

```bash
memurai-cli ping
# Expect: PONG
```

---

## 🚀 How to Run (three terminals)

### Terminal 1 — Setup

```bash
cd projects/09-payment-with-dlq
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

### Terminal 2 — Worker for `payments`

```bash
celery -A config worker -Q payments --loglevel=info --pool=solo
```

### Terminal 3 — Worker for `dlq`

```bash
celery -A config worker -Q dlq --loglevel=info --pool=solo
```

---

## 🧪 Scenarios

### Test 1 — Successful payment

1. Open `http://127.0.0.1:8000/payments/create/`
2. Enter amount, click **Create Payment**
3. **Expected:** payment becomes `completed`

### Test 2 — Permanent failure → DLQ

Create several payments until one raises `ValueError` (30% chance):

- **Terminal 2:** `ValueError`, no retry
- **Dashboard:** payment `failed`, new row in DLQ section

### Test 3 — Transient failure

Sometimes (10%) `ConnectionError` occurs:

- **Terminal 2:** `retry: Retry in Xs`, tries again
- If still failing → DLQ

### Test 4 — Manual retry

1. Click **Retry** on a failed task
2. **Terminal 3 (dlq):** `retry_failed_payment` runs
3. **Terminal 2 (payments):** `process_payment` re-runs
4. **Dashboard:** DLQ row disappears

---

## ✅ Success Checklist

- [ ] `memurai-cli ping` → `PONG`
- [ ] Three terminals running (Django + worker payments + worker dlq)
- [ ] Successful payment → `completed`
- [ ] `ValueError` → `failed` + row in DLQ
- [ ] `ConnectionError` → auto-retry
- [ ] Click **Retry** in DLQ → task re-queued
- [ ] After successful retry → DLQ row disappears

---

## 🧠 Key Concepts

1. **`task_failure` signal** — Celery fires this whenever a task fails.
2. **`@task_failure.connect`** — decorator to attach a function to the signal.
3. **`get_or_create`** — prevents duplicate DLQ rows for the same task.
4. **Error separation** — `autoretry_for=(ConnectionError, TimeoutError)` only retries transient errors.
5. **`apps.py` ready()** — where we import the signal handler so Celery registers it.

---

## ⚠️ Security

| Setting | Current | Production |
|---------|---------|------------|
| `SECRET_KEY` | Default | In `.env` |
| `DEBUG` | `True` | `False` |
| Redis auth | None | Password + bind 127.0.0.1 |

**Covered in Deployment chapter.**

---

## ⏭ Next Lesson

**Lesson 10 — Monitoring with Flower**

File: `en/10-flower-monitoring/README.md`
