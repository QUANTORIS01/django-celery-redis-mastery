[🇮🇷 فارسی](/projects/03-async-welcome-email/README.fa.md)

# Project 03 — Async Welcome Email with Celery & Redis

---

## 🎯 Purpose

A **production-style** Django app that sends a welcome email **without blocking the HTTP response**.

When a user signs up, the view creates the user, **enqueues a Celery task**, and returns
immediately. A **separate Worker process** picks the task from Redis and sends the email
in the background.

This is exactly the pattern real apps (SaaS, e-commerce, social platforms) use for
transactional emails.

---

## 📚 Related Lesson

This project accompanies the lesson below. **Read it before starting:**

- 🇬🇧 [**Lesson 3 — Setting Up Celery in a Django Project**](/en/03-celery-setup-in-django/README.md)

Persian version:

- 🇮🇷 [<span dir='rtl'>درس ۳ — راه‌اندازی Celery در پروژه جنگو</span>](/fa/03-celery-setup-in-django/README.md)

> ⚠️ The lesson explains **why** Celery is needed in Django and **how** the pieces
> fit together. This README explains **how to build and run** the project.

---

## 📁 Project Structure

```
03-async-welcome-email/
├── .venv/
├── requirements.txt
├── manage.py
├── config/
│   ├── __init__.py          ← wires Celery into Django
│   ├── celery.py            ← Celery app definition
│   ├── settings.py          ← CELERY_* settings + EMAIL_BACKEND
│   └── urls.py
├── accounts/
│   ├── tasks.py             ← the Celery task
│   ├── views.py             ← signup view (with duplicate check)
│   └── urls.py
└── templates/
    └── accounts/
        ├── signup.html      ← form with error display
        └── success.html
```

---

## 🧰 Prerequisites

1. **Python 3.10+**
2. **Redis running on localhost:6379** (from Lesson 2)
3. **Windows users only:** read the "Windows Pool" note below — it will save you hours.

> ✅ **Before starting,** verify Redis is alive:

```bash
redis-cli ping
# Expect: PONG
```

---

## 🚀 How to Run

### Terminal 1 — Setup (once)

```bash
cd projects/03-async-welcome-email
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
```

### Terminal 2 — Django server

```bash
python manage.py runserver
```

### Terminal 3 — Celery Worker

**On Linux / macOS:**

```bash
celery -A config worker --loglevel=info
```

**On Windows (⚠️ required):**

```bash
celery -A config worker --loglevel=info --pool=solo
```

---

## ⚠️ Windows Pool — Read This

On Windows, Celery's default `prefork` pool **receives tasks but never executes them**.
This is a known Windows bug, not a problem with your code.

| Pool | Platform | Behavior |
|------|----------|----------|
| `prefork` (default) | Linux / macOS | ✅ Works perfectly |
| `prefork` | **Windows** | ❌ Tasks hang at `received` |
| `solo` | Any | ✅ Works everywhere (slower on Linux) |
| `solo` | **Windows** | ✅ **Required** |

**If your Worker shows `Task ... received` and nothing else on Windows, add `--pool=solo`.**

---

## 🧪 Step-by-Step Verification

### Step 1 — Worker starts cleanly

You should see:

```
[tasks]
  . accounts.tasks.send_welcome_email
```

**What this means:** Celery scanned all installed Django apps, found `accounts/tasks.py`,
and registered `send_welcome_email`.

### Step 2 — Trigger signup

1. Open `http://127.0.0.1:8000/accounts/signup/`
2. Enter a fresh email (e.g., `test5@example.com`)
3. Click **Sign Up**

**You should be redirected to the success page immediately.** No waiting for the email.

### Step 3 — Watch the Worker terminal

You should see (in order):

```
[INFO/MainProcess] Task accounts.tasks.send_welcome_email[...] received
[WARNING/MainProcess] Content-Type: text/plain; charset="utf-8"
...
Subject: Welcome to Our Platform!
From: noreply@example.com
To: test5@example.com
...
Hi test5@example.com, thanks for joining us!
[INFO/MainProcess] Task accounts.tasks.send_welcome_email[...] succeeded in 2.10s:
'Welcome email sent to test5@example.com'
```

**Three success signals:**
1. `received` — Worker got the task
2. Email content — the task actually ran
3. `succeeded in ...` — the task returned a result

### Step 4 — Try a duplicate email

Enter the same email again. You should see a **red error message**:

> This email is already registered. Please use another one.

**No 500 error, no crash.** That's the duplicate-check in action.

---

## ✅ Success Checklist

- [ ] `redis-cli ping` returns `PONG`
- [ ] Worker starts and discovers `send_welcome_email`
- [ ] Signup redirects **immediately** to success page
- [ ] Worker log shows email content and `succeeded`
- [ ] Duplicate email shows a friendly error (no 500)
- [ ] `--pool=solo` used on Windows

If all checked → ✅ **project works**.

---

## 🧠 Key Concepts (Repeated for Emphasis)

1. **`.delay()` enqueues and returns immediately.** The view never waits for the email.
2. **Celery needs a Broker (Redis DB 0) and a Result Backend (Redis DB 1).**
3. **`@shared_task` turns a plain function into a Celery task.**
4. **The Worker is a separate process.** Django doesn't know when the task finishes.
5. **Tasks survive in Redis** even if the Worker is down — that's durability.
6. **This is the standard pattern** for transactional emails in production.

---

## ⚠️ Security — What This Project Does NOT Do

This project uses development defaults on purpose:

| Setting | Current (dev) | Production requirement |
|---------|---------------|------------------------|
| `SECRET_KEY` | Django default | Random secret in `.env` |
| `DEBUG` | `True` | `False` |
| `EMAIL_BACKEND` | `console` | Real SMTP (Gmail, Mailgun, …) |
| Redis auth | None | Password + `bind 127.0.0.1` |
| `ALLOWED_HOSTS` | `["*"]` | Your real domain |

**Why we skip it here:** this project's focus is Celery + Redis. Security setup
would distract from the core concept.

**Where we cover it:** **Lessons 28–32 (Deployment chapter)** — when the app goes on a public
server and these become real risks.

**Already protected:** the root `.gitignore` includes `.env`, so even if you
create one later, Git will never commit it.

---

## 🔴 What This Project Still Does NOT Cover

| Feature | Covered? |
|---------|----------|
| Basic async task | ✅ |
| Duplicate-input handling | ✅ |
| Retry on failure | ❌ (Lesson 4) |
| Task progress tracking | ❌ (Lesson 4) |
| Scheduled / periodic tasks | ❌ (Lesson 7) |
| Priority queues | ❌ (Lesson 8) |
| Docker deployment | ❌ (Lesson 29) |

---

## ⏭ Next Lesson

**Lesson 4 — Task States, Results, and Retry**

File: `en/04-task-states-and-errors/README.md`
