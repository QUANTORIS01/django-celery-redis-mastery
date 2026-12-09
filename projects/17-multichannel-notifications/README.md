[🇮🇷 فارسی](/projects/17-multichannel-notifications/README.fa.md)

# Project 17 — Multi-Channel Notification System for a Clinic

## 🎯 Purpose

A notification system where **each doctor** and **each event type** has its **own channel chain**:

- **Emergency:** SMS + Telegram + In-App — all in the `critical` queue
- **Lab Result:** Email + In-App — in the `default` queue
- **Appointment:** In-App — in the `low` queue

Each channel has its **own queue**, so an emergency **never waits behind 1,000 appointments**.

---

## 📚 Related Lesson

This project accompanies the lesson below. **Read it before starting:**

- 🇬🇧 [**Lesson 17 — Multi-Channel Notification System**](/en/17-multichannel-notifications/README.md)

Persian version:

- 🇮🇷 [<span dir='rtl'>درس ۱۷ — سیستم اعلان چندکاناله</span>](/fa/17-multichannel-notifications/README.md)

> ⚠️ The lesson explains **why** a multi-channel notification system is needed and **how** Celery and Redis concepts (Fan-out, Routing, Priority Queue, Idempotency, Retry) fit together. This README explains **how to build and run** the project.

---

## 🧠 Why This Project?

### Everyday Story

Imagine a **specialty clinic** with several doctors:

- **Dr. Maryam** (cardiologist) — not always at her desk; wants **urgent SMS** for every emergency.
- **Dr. Ali** (dermatologist) — prefers **Telegram** (more active there).
- **Dr. Sara** (GP) — only **in-app notifications** (new, doesn't want to be disturbed).

**Problem:** each doctor has their own preferences. The system must pick the right channels **per doctor** and **per event type**.

### Job-Market Use

Any platform with **notifications** uses this pattern:

- **Clinic / hospital** — emergency, lab, appointment alerts
- **LMS** — assignment, dropout, live session alerts
- **Logistics** — order, complaint, delay alerts
- **DevOps** — incident, deployment error, server alerts
- **SaaS** — renewal, payment failure, usage alerts

**All of these share one pattern:** "event → user preferences → multiple channels → priority queue".

---

## 🛠️ What Do We Build?

1. **`Doctor` model** — name, email, phone, telegram chat_id
2. **`NotificationPreference` model** — each doctor's channels per event
3. **`Event` model** — emergency, lab, appointment
4. **`Notification` model** — each delivery (per event per channel)
5. **`dispatch_event` task** — fan-out: one event, many channels
6. **Four channel tasks** — `send_sms`, `send_telegram`, `send_email`, `send_in_app`
7. **Dashboard** — create event form + live notifications view

---

## 📁 Project Structure

```
17-multichannel-notifications/
├── config/
│   ├── __init__.py
│   ├── celery.py
│   ├── settings.py
│   └── urls.py
├── notify/
│   ├── models.py
│   ├── tasks.py
│   ├── views.py
│   ├── urls.py
│   ├── apps.py
│   ├── management/commands/seed_data.py
│   ├── templates/notify/dashboard.html
│   └── static/notify/style.css
└── manage.py
```

---

## 🧰 Prerequisites

- **Python 3.10+**
- **Redis (Memurai) running on localhost:6379**

```bash
memurai-cli ping
# Expect: PONG
```

---

## 🚀 How to Run (three terminals)

### Terminal 1 — Setup

```bash
cd projects/17-multichannel-notifications
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_data
```

> **Note:** `seed_data` creates 3 doctors with different preferences (10 rows).

### Terminal 2 — Django

```bash
python manage.py runserver 8002
```

### Terminal 3 — Worker for `critical`

```bash
celery -A config worker -Q critical --loglevel=info --pool=solo -n critical@%h
```

### Terminal 4 — Worker for `default,low`

```bash
celery -A config worker -Q default,low --loglevel=info --pool=solo -n default_low@%h
```

---

## 🧪 Testing

### Test 1 — Emergency for Dr. Maryam

1. Go to `http://127.0.0.1:8002/`
2. **Event Type:** Emergency
3. **Doctor:** Dr. Maryam Ahmadi
4. **Patient:** P-1234
5. **Message:** "Patient #P-1234 has critical blood pressure!"
6. Click **Dispatch Event**

**Expected in `critical` terminal:**
```
[SMS] → 09121111111: Patient #P-1234 has critical blood pressure!
[TELEGRAM] chat_id=100001: Patient #P-1234 has critical blood pressure!
succeeded: 'In-app notification stored'
```

**Dashboard:** 3 notifications (sms, telegram, in_app), all `sent`.

### Test 2 — Lab Result for Dr. Ali

**Event Type:** Lab Result, **Doctor:** Dr. Ali Rezaei

**Expected in `default,low` terminal:**
```
Subject: [Clinic] LAB_RESULT
To: ali@clinic.com
...
```

**Dashboard:** 1 notification (email) `sent`.

### Test 3 — Appointment for Dr. Sara

**Event Type:** Appointment, **Doctor:** Dr. Sara Hosseini

**Expected:** 1 notification (in_app) `sent`, in the `low` queue.

---

## ⚠️ Important Note: Why Is the Email Not in Django Terminal?

**This is a feature, not a bug.** Simple explanation:

- **Django (the receptionist)** only receives the message and drops it in Redis (the mailbox). Returns immediately.
- **Worker (the courier)** picks it up and calls `send_mail`.
- `EMAIL_BACKEND = "console"` tells the **courier**: "print the email text in **your own** terminal instead of actually sending it."

**So the email text is printed in the Worker terminal, not Django's.** This is exactly Celery's purpose — separating heavy work from Django.

---

## 🌐 How to Make Telegram Real? (Optional)

In this project, Telegram is **simulated** (printed to terminal). If you want a **real message**, follow these steps:

### Step 1: Create a Telegram bot

1. In Telegram, message [@BotFather](https://t.me/BotFather).
2. Send `/newbot`.
3. Enter the bot name (e.g., `MyClinicBot`).
4. Enter the bot username (must end in `bot`, e.g., `my_clinic_test_bot`).
5. BotFather gives you a **TOKEN**, like `123456789:ABCdefGhIJKlmNoPQRsTUVwxyZ`. Copy it.

### Step 2: Find your chat_id

1. In Telegram, send `/start` to your bot.
2. Open this URL in a browser:
   ```
   https://api.telegram.org/bot<TOKEN>/getUpdates
   ```
   (replace `<TOKEN>` with your token)
3. In the JSON response, find `"chat":{"id":123456789`. That number is your **chat_id**.

### Step 3: Install `requests`

```powershell
pip install requests
```

Add to `requirements.txt`:
```text
requests==2.32.3
```

### Step 4: Replace `send_telegram` in `tasks.py`

```python
import requests
from django.conf import settings

@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3, retry_backoff=True)
def send_telegram(self, notification_id):
    notif = Notification.objects.get(id=notification_id)
    doctor = notif.event.doctor

    if not doctor.telegram_chat_id:
        raise Exception(f"Dr. {doctor.name} has no telegram_chat_id")

    token = settings.TELEGRAM_BOT_TOKEN
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    response = requests.post(url, json={
        "chat_id": doctor.telegram_chat_id,
        "text": notif.event.message,
    }, timeout=10)
    response.raise_for_status()

    notif.status = Notification.Status.SENT
    notif.sent_at = timezone.now()
    notif.save(update_fields=["status", "sent_at"])
    return f"Telegram sent to chat {doctor.telegram_chat_id}"
```

### Step 5: Add TOKEN to `settings.py`

```python
TELEGRAM_BOT_TOKEN = "123456789:ABCdefGhIJKlmNoPQRsTUVwxyZ"  # ← your token
```

### Step 6: Set `telegram_chat_id` for a doctor

In `seed_data.py`, replace `telegram_chat_id` with your real chat_id. Or use the admin panel.

**Now every emergency for Dr. Maryam sends a real Telegram message to you!** 🎉

---

## ✅ Success Checklist

- [ ] `memurai-cli ping` → `PONG`
- [ ] `python manage.py migrate` no errors
- [ ] `python manage.py seed_data` → 3 doctors, 10 preferences
- [ ] Three terminals running (Django + critical + default_low)
- [ ] **Test 1** (emergency - Maryam): 3 notifications sent, SMS and Telegram in `critical`
- [ ] **Test 2** (lab - Ali): 1 email `sent`, in `default,low`
- [ ] **Test 3** (appointment - Sara): 1 in_app `sent`, in `low`
- [ ] Dashboard updates every 2 seconds
- [ ] (Optional) Real Telegram via BotFather

---

## 🧠 Key Concepts

1. **Fan-out** — one event, many channels. `dispatch_event` reads preferences.
2. **Routing with `apply_async(queue=...)`** — explicit queue by event type.
3. **Priority Queues** — `critical`, `default`, `low` separate. Emergencies never wait behind appointments.
4. **Idempotency** — `unique_together = ("event", "channel")` on `Notification` + `get_or_create`.
5. **Retry** — `autoretry_for=(Exception,)` + `max_retries=3` + `retry_backoff=True`.
6. **Per-event-per-doctor preferences** — `NotificationPreference` with `unique_together`.
7. **Four channels** — SMS, Telegram, Email, In-App, each in its own task.
8. **Explicit queue via `apply_async`** — full control, no `task_routes` needed.
9. **Error handling** — if Telegram fails, it retries, then `FAILURE`.
10. **`EMAIL_BACKEND = console`** — for dev, email text goes to the Worker terminal.

---

## ⚠️ Security

| Setting | Current (dev) | Production requirement |
|---------|---------------|------------------------|
| `SECRET_KEY` | Django default | Random secret in `.env` |
| `DEBUG` | `True` | `False` |
| `TELEGRAM_BOT_TOKEN` | In code | In `.env` only |
| Redis auth | None | Password + `bind 127.0.0.1` |
| SMS API | Simulated | Kavenegar / Twilio |

**Covered in Lessons 28–32 (Deployment).**

---

## ⏭ Next Lesson

**Lesson 18 — Web Scraping Pipeline**

File: `en/18-web-scraping-pipeline/README.md`
