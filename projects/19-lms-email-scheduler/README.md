[🇮🇷 فارسی](/projects/19-lms-email-scheduler/README.fa.md)

# Project 19 — LMS Email Scheduler (Event/Lesson Reminders)

## 🎯 Purpose

An **LMS (Learning Management System)** mini-project with **role-based custom dashboards** and a **scheduled email reminder pipeline**:

- **Teachers** create courses and lessons with deadlines.
- **Students** enroll in courses.
- **Teachers** schedule reminders (e.g. "7 days before", "1 day before", "1 hour before") via their own dashboard — not Django's default admin.
- The system **automatically** dispatches reminder emails at the right time, rate-limited, idempotent, with live stats.

**Every `EmailReminder` = a scheduled email batch with its own `send_at` and recipient list.**

---

## 📚 Related Lesson

This project accompanies the lesson below. **Read it before starting:**

- 🇬🇧 [**Lesson 19 — Email Campaign Scheduler**](/en/19-email-campaign-scheduler/README.md)

Persian version:

- 🇮🇷 [<span dir='rtl'>درس ۱۹ — زمان‌بند کمپین ایمیلی</span>](/fa/19-email-campaign-scheduler/README.md)

> ⚠️ The lesson explains **why** a scheduled reminder pipeline needs Celery and Redis (Dynamic Beat, Chord, Rate Limit, Distributed Lock, Live Stats). This README explains **how to build and run** the project.

---

## 🧠 Why This Project?

### Everyday Story

Imagine a **learning platform** (like Coursera, Udemy, or a local LMS):

- A **teacher** creates "Python Basics" with a deadline for Lesson 1: "Variables"
- **Students** enroll in the course
- The teacher wants to remind every student **7 days before**, **1 day before**, and **1 hour before** the deadline — **automatically**, without manually emailing each student

**The challenge:**
- Scheduling is **dynamic** (different reminders at different times)
- Volume is **high** (100–10,000 students per reminder)
- SMTP providers have **rate limits** (SendGrid: 100/s, Gmail: 500/day)
- Emails must **never** be sent twice
- Teachers need a **dashboard**, not the default admin

### Job-Market Use

Any platform that sends **bulk scheduled emails** uses this pattern:

- **LMS platforms** — deadline reminders, course notifications
- **Event platforms** — pre-event reminders, follow-up surveys
- **SaaS products** — onboarding emails, renewal warnings
- **E-commerce** — abandoned cart, back-in-stock alerts
- **Content platforms** — weekly newsletters

**All share one pattern:** "scheduled batch → fan-out to recipients → rate limit → live stats".

---

## 🛠️ What Do We Build?

### Domain Models (`lms/models.py`)
1. **`Course`** — title, slug, instructor, is_published
2. **`Lesson`** — title, deadline_at, course
3. **`Enrollment`** — student + course (unique)
4. **`EmailReminder`** — scheduled reminder (name, send_at, subject, body_template, status)
5. **`SentEmail`** — per-student delivery record (unique_together with reminder)

### Role-Based Auth (`accounts/`)
- **`UserProfile`** — one-to-one with `User`, has a `role` (admin / teacher / student)
- **`@role_required("teacher")`** — decorator for role-gated views (superuser bypasses)

### Custom Dashboards (not admin!)
- **Student dashboard** (`/`) — enrolled courses + upcoming deadlines
- **Teacher dashboard** (`/teacher/`) — own courses + all reminders
- **Lesson reminders page** (`/teacher/lessons/<id>/reminders/`) — schedule + view live stats
- **Course list** (`/courses/`) — public list + Enroll button

### Celery Tasks (`lms/tasks.py`)
1. **`dispatch_due_reminders`** — Beat runs this every minute; finds due reminders
2. **`dispatch_reminder`** — Lock + chord fan-out to all enrolled students
3. **`send_email_to_student`** — one email (idempotent + rate-limited + retry + acks_late)
4. **`finalize_reminder`** — chord callback: mark `finished`

### Redis Services (`lms/services/`)
- **`rate_limit.py`** — Token Bucket (Lua, atomic) — protects SMTP providers
- **`lock.py`** — `SET NX EX` per reminder — prevents double-dispatch
- **`stats.py`** — Redis Hash for live counters (sent/failed/total)

---

## 📁 Project Structure

```
19-lms-email-scheduler/
├── config/
│   ├── __init__.py
│   ├── celery.py
│   ├── settings.py
│   └── urls.py
├── accounts/
│   ├── models.py              # UserProfile (role)
│   ├── decorators.py          # @role_required
│   ├── admin.py
│   └── migrations/
└── lms/
    ├── models.py              # Course, Lesson, Enrollment, EmailReminder, SentEmail
    ├── admin.py               # + "Dispatch reminder now" action
    ├── tasks.py               # 4 tasks
    ├── signals.py             # task_failure → DLQ
    ├── apps.py                # wire signals
    ├── forms.py               # ReminderForm
    ├── views.py               # role-based dashboards
    ├── urls.py
    ├── services/
    │   ├── redis_client.py
    │   ├── rate_limit.py      # Lua token bucket
    │   ├── lock.py            # SET NX EX
    │   └── stats.py           # Redis Hash
    ├── management/commands/
    │   └── seed_data.py
    ├── templates/lms/
    │   ├── base.html
    │   ├── student_dashboard.html
    │   ├── teacher_dashboard.html
    │   ├── reminder_form.html
    │   └── course_list.html
    ├── templates/registration/
    │   └── login.html
    └── static/lms/css/lms.css
```

---

## 🧰 Prerequisites

- **Python 3.10+**
- **Django 5.2.8+** (5.0.x breaks with Python 3.14)
- **Redis (Memurai) running on localhost:6379**

```bash
memurai-cli ping
# Expect: PONG
```

---

## 🚀 How to Run (three terminals)

### Terminal 1 — Setup

```powershell
cd projects/19-lms-email-scheduler
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py makemigrations accounts lms
python manage.py migrate
python manage.py seed_data
python manage.py runserver
```

> **Note:** `seed_data` creates three demo users (admin, teacher1, student1), a course "Python Basics", a lesson "Lesson 1: Variables", an enrollment, and a reminder due in 2 minutes.

### Terminal 2 — Worker (⚠️ Windows: `--pool=solo`)

```powershell
celery -A config worker -l info -Q scheduling,emailing,default --pool=solo
```

### Terminal 3 — Beat

```powershell
celery -A config beat -l info
```

---

## 🧪 Testing

### Test 1 — Role-based dashboards

**As student1** (`student1` / `student1234`):
1. Log in at `/accounts/login/`
2. **Expected:** personal dashboard with "My Courses" + "Upcoming Deadlines"
3. The **Teacher** link is **not** in the header
4. Navigate to `/teacher/` → **403 Forbidden** ✅

**As teacher1** (`teacher1` / `teacher1234`):
1. Log in
2. **Expected:** dashboard + a **Teacher** link in the header
3. Visit `/teacher/` → own courses + all reminders
4. Click **Reminders** on a course → schedule form + existing reminders

**As admin** (`admin` / `admin1234`):
- Full access everywhere (superuser bypasses `@role_required`)

### Test 2 — Schedule a new reminder (from teacher dashboard)

1. Log in as `teacher1`
2. Go to `/teacher/lessons/1/reminders/`
3. Fill the form:
   - **Name:** `1 day before`
   - **Send at:** a moment 2 minutes from now
   - **Subject:** `Soon: {{lesson_title}}`
   - **Body template:** `Hi {{student_name}}, lesson "{{lesson_title}}" starts soon. Deadline: {{deadline}}.`
4. Click **Schedule**
5. **Expected:** the reminder appears in the "Existing reminders" table with `pending` badge

### Test 3 — Manual trigger from admin

1. Log in as `admin`
2. Go to `/admin/lms/emailreminder/`
3. Tick a **pending** reminder → Action → **"Dispatch reminder now"** → Go
4. **Expected in Worker terminal:**
```
Task lms.tasks.dispatch_reminder[...] succeeded: 'Dispatched reminder X to 1 students'
Task lms.tasks.send_email_to_student[...] succeeded: 'Sent to student1@lms.local'
Task lms.tasks.finalize_reminder[...] succeeded: 'Reminder X finished'
```
5. The **rendered email text** is printed in the Worker terminal (because `EMAIL_BACKEND = console`).
6. `Subject:` should show the rendered value (no `{{...}}` placeholders).

### Test 4 — Check results in admin

- `/admin/lms/emailreminder/` → the reminder is `finished`, `dispatched_at` and `finished_at` are set
- `/admin/lms/sentemail/` → one row with `status=sent`

### Test 5 — Live Stats (Redis Hash)

1. Log in as `teacher1`
2. Go to `/teacher/lessons/1/reminders/`
3. The "Existing reminders" table shows: `sent=1 / failed=0 / total=1`

### Test 6 — Beat automatic dispatch

1. Watch the Beat terminal — every 60 seconds:
```
Scheduler: Sending due task dispatch-due-reminders-every-minute
```
2. Any `pending` reminder whose `send_at <= now` will be dispatched within 60s.

### Test 7 — Idempotency

1. Manually trigger a reminder that's already finished
2. **Expected:** the admin action reports "Dispatched 0 reminder(s)." (only `pending` ones are dispatched)
3. Even if you dispatch the same reminder twice, `SentEmail.get_or_create` prevents duplicates

### Test 8 — Rate Limit (advanced)

1. Create several more students + enroll them in the same course
2. Schedule a reminder due in ~2 minutes
3. Wait for Beat to fire
4. Worker sends at **most `LMS_EMAIL_RATE_LIMIT_PER_SEC` emails per second** (default: 5). If it hits the limit, `autoretry_for` catches the exception and retries with backoff.

---

## ⚠️ Important Notes

### 1. Windows: Worker needs `--pool=solo`

Celery's default `prefork` pool doesn't work on Windows (Windows only has `spawn`, not `fork`). Add `--pool=solo` to the worker command. To stop it, use `Ctrl+Break` or `taskkill /F /IM celery.exe`.

### 2. Django 5.0.x + Python 3.14 = admin crash

Python 3.14 changed `super()` behavior, breaking Django < 5.2.8:
```
AttributeError: 'super' object has no attribute 'dicts'
```
**Fix:** upgrade Django to `>=5.2.8`.

### 3. DB is the source of truth, not Redis

**Lesson learned the hard way:** never gate database writes on a Redis "seen" check. Redis can go out of sync with the DB, and you'll silently lose data forever.

**Right pattern:** always use `get_or_create`. The DB's `unique_together` is the real Idempotency guarantee. Redis is only for observability (`stats`) and optimization (`rate_limit`, `lock`).

### 4. Custom dashboards, not admin

Django's default admin is a **developer tool** — useful for quick edits but limited for end-users. In production, users (teachers, students) need **purpose-built dashboards** with:
- Role-based access control (`@role_required`)
- Only the actions they need (schedule a reminder, enroll, ...)
- Live feedback (polling, real-time stats)

This is why we built `/teacher/` and `/teacher/lessons/<id>/reminders/` — even though the admin can do the same thing, end-users should never touch `/admin/`.

### 5. Email backend = console (for dev)

`EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"` prints the email text to the **Worker's terminal** (not Django's). This is intentional — it's a dev-only feature. Production (SMTP) is covered in Lessons 28–32.

---

## ✅ Success Checklist

- [ ] `memurai-cli ping` → `PONG`
- [ ] `python manage.py migrate` without errors
- [ ] `seed_data` → 3 users, 1 course, 1 lesson, 1 reminder due in 2 min
- [ ] Worker runs with `--pool=solo` (Windows)
- [ ] Beat runs and logs every 60s
- [ ] Test 1: student1 → `/teacher/` → 403
- [ ] Test 2: teacher1 → new reminder scheduled
- [ ] Test 3: admin action → email rendered + sent (subject placeholder rendered too)
- [ ] Test 4: reminder = finished, `SentEmail` = sent
- [ ] Test 5: live stats show `sent=1 / total=1`
- [ ] Test 6: Beat auto-dispatches due reminders
- [ ] Test 7: idempotency holds after re-dispatch

---

## 🧠 Key Concepts

1. **Dynamic Beat** — Beat calls `dispatch_due_reminders` every minute; each reminder's `send_at` decides when it fires.
2. **Chord** — `dispatch_reminder` fans out to all students, then `finalize_reminder` runs after all complete.
3. **Idempotency** — `unique_together(reminder, student)` + `get_or_create` → never send twice.
4. **Retry with backoff** — `autoretry_for=(Exception,)`, `max_retries=3`, `retry_backoff=True`.
5. **acks_late** — task acknowledged after completion, so a crash doesn't lose the email.
6. **Rate Limit (Lua)** — Token bucket protects SMTP providers from being hammered.
7. **Distributed Lock** — `SET NX EX` per reminder, prevents double-dispatch when multiple Beats race.
8. **Live Stats (Redis Hash)** — `HSET` + `HINCRBY` for `sent`/`failed`/`total` counters.
9. **Role-based dashboards** — `@role_required("teacher")` decorator + `UserProfile.role`.
10. **DLQ** — `task_failure` signal → `lms:dlq` list in Redis.

---

## ⚠️ Security

| Setting | Current (dev) | Production requirement |
|---------|---------------|------------------------|
| `SECRET_KEY` | Hard-coded | Random secret in `.env` |
| `DEBUG` | `True` | `False` |
| Redis auth | None | Password + `bind 127.0.0.1` |
| `EMAIL_BACKEND` | `console` | SMTP (SendGrid/Mailgun) |
| Django version | 5.2.8+ | 5.2.8+ (Python 3.14) |

**Covered in Lessons 28–32 (Deployment).**

---

## ⏭ Next Lesson

**Lesson 20 — Video Transcode Queue + Chunked Upload**

File: `en/20-video-transcode-chunked-upload/README.md`
