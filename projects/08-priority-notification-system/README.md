[🇮🇷 فارسی](/projects/08-priority-notification-system/README.fa.md)

# Project 08 — Priority Notification System

## 🎯 Purpose

A notification system that routes three notification types to **three separate queues**, each with a **dedicated Worker**. Result: a security alert **never** waits behind marketing emails.

---

## 🧠 Why This Project?

Imagine an online store. Three notification types:

- **Security:** "Suspicious login to your account"
- **Transactional:** "Your order is confirmed"
- **Marketing:** "Weekend special offer"

If all go to **one queue**, a security alert waits behind 10,000 marketing emails. **Disaster.**

**Solution:** separate queues per priority + dedicated Worker for the `high` queue.

---

## 📚 Related Lesson

- 🇬🇧 [**Lesson 8 — Priority Queues and Task Routing**](/en/08-priority-queues/README.md)
- 🇮🇷 [<span dir='rtl'>درس ۸ — صف‌های اولویت‌دار و مسیریابی تسک</span>](/fa/08-priority-queues/README.md)

---

## 📁 Project Structure

```
08-priority-notification-system/
├── .venv/
├── requirements.txt
├── manage.py
├── config/
│   ├── __init__.py
│   ├── celery.py
│   ├── settings.py          ← CELERY_TASK_QUEUES + CELERY_TASK_ROUTES
│   └── urls.py
├── notifications/
│   ├── models.py            ← Notification
│   ├── tasks.py             ← 3 tasks (security, transactional, marketing)
│   ├── views.py
│   └── urls.py
└── templates/notifications/
    └── dashboard.html
```

---

## 🧰 Prerequisites

- **Python 3.10+**
- **Redis running on localhost:6379**
- **Windows:** must use `--pool=solo` for every Worker.

```bash
memurai-cli ping
# Expect: PONG
```

---

## 🚀 How to Run (three terminals)

### Terminal 1 — Setup

```bash
cd projects/08-priority-notification-system
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

### Terminal 2 — Worker for `high` queue

```bash
celery -A config worker -Q high --loglevel=info --pool=solo -n worker_high@%h
```

> If `-n` errors on Windows, remove it.

### Terminal 3 — Worker for `default,low`

```bash
celery -A config worker -Q default,low --loglevel=info --pool=solo -n worker_low@%h
```

---

## 🧪 Testing

### Test 1 — Security alert

1. Open `http://127.0.0.1:8000/notifications/`
2. Click **Send Security Alert**
3. **Terminal 2 (worker_high):** processes immediately
4. **Terminal 3 (worker_low):** nothing (only sees `default,low`)

### Test 2 — 5 marketing emails

1. Click **Send 5 Marketing**
2. **Terminal 3 (worker_low):** five notifications, one by one, 3s each
3. **Terminal 2 (worker_high):** nothing

### 🎯 Test 3 — The main demo (priority)

1. Click **Send 5 Marketing** (worker_low starts processing)
2. **Immediately** click **Send Security Alert**
3. **Result:**
   - worker_low is still busy with marketing #1
   - worker_high processes the security alert **instantly**
   - security alert arrives **before** the marketing emails finish

**This proves priority queues work.** ✅

---

## ✅ Success Checklist

- [ ] `memurai-cli ping` → `PONG`
- [ ] Three terminals running (Django + worker_high + worker_low)
- [ ] worker_high only sees `high`
- [ ] worker_low only sees `default,low`
- [ ] `Send Security Alert` → only in worker_high
- [ ] `Send 5 Marketing` → only in worker_low
- [ ] **Test 3:** security arrives before marketing finishes

---

## 🧠 Key Concepts

1. **`CELERY_TASK_QUEUES`** declares the queues.
2. **`CELERY_TASK_ROUTES`** maps each task to its queue.
3. **`worker -Q high`** processes only one queue.
4. **`worker -Q default,low`** processes multiple queues.
5. **`expires=3600`** in `apply_async` means "if not run within an hour, discard".
6. **This pattern is industry standard** — every high-traffic notification system uses it.

---

## ⚠️ Security (dev)

| Setting | Current | Production |
|---------|---------|------------|
| `SECRET_KEY` | Default | In `.env` |
| `DEBUG` | `True` | `False` |
| Redis auth | None | Password + bind 127.0.0.1 |

**Covered in Deployment chapter (Lessons 28–32).**

---

## ⏭ Next Lesson

**Lesson 9 — Dead-Letter Queue and Failure Recovery**

File: `en/09-dead-letter-queue/README.md`
