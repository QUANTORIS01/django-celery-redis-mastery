[🇮🇷 فارسی](/projects/04-pdf-report-generation/README.fa.md)

# Project 04 — PDF Report Generation with Celery & Redis

## 🎯 Purpose

A Django app that **generates PDF sales reports in the background**, shows **live status** in the browser, and **retries automatically on failure**.

This project follows a **different pattern** than Project 03:

| In Project 03 (email) | In Project 04 (report) |
|-----------------------|------------------------|
| User does NOT wait | **User waits** for the result |
| Task state is irrelevant | **Task state is everything** |
| Nothing reaches the user | **User downloads a PDF file** |
| Errors are just logged | **Errors trigger automatic retry** |

This is exactly the pattern used in **admin dashboards, e-commerce, SaaS**, and **reporting systems**: invoice generation, sales reports, Excel exports, and anything where the user must wait for the result.

---

## 📚 Related Lesson

This project accompanies the lesson below. **Read it before starting:**

- 🇬🇧 [**Lesson 4 — Task States, Results, and Retry**](/en/04-task-states-and-errors/README.md)

Persian version:

- 🇮🇷 [<span dir='rtl'> درس ۴ — وضعیت تسک‌ها، نتایج و تلاش مجدد (Retry)</span>](/fa/04-task-states-and-errors/README.md)

> ⚠️ The lesson explains **why** we need task states, Result Backend, and retry.
> This README explains **how to build and run** the project.

---

## 📁 Project Structure

```
04-pdf-report-generation/
├── .venv/
├── requirements.txt
├── manage.py
├── config/
│   ├── __init__.py          ← wires Celery into Django
│   ├── celery.py            ← Celery app definition
│   ├── settings.py          ← CELERY_* settings + MEDIA_ROOT + TRACK_STARTED
│   └── urls.py
├── reports/
│   ├── tasks.py             ← PDF generation task (with retry)
│   ├── views.py             ← 4 views: form, status, JSON status, download
│   └── urls.py
├── templates/reports/
│   ├── form.html            ← date-range form
│   └── status.html          ← live status page with auto-polling
└── media/reports/           ← PDFs stored here (gitignored)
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
cd projects/04-pdf-report-generation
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
  . reports.tasks.generate_sales_report
```

**What this means:** Celery scanned all installed Django apps, found `reports/tasks.py`, and registered `generate_sales_report`.

---

### Step 2 — Happy Path (no failure)

1. Open `http://127.0.0.1:8000/reports/`
2. **Start Date**: `2026-11-01`
3. **End Date**: `2026-11-30`
4. Leave **Simulate failure** **unchecked**
5. Click **Generate Report**

**What happens?**

The page redirects to `/reports/status/<task_id>/` and **automatically polls every 1.5 seconds**.

Expected in the browser:

| Time | State | Color |
|------|-------|-------|
| 0-1s | `PENDING` — "Waiting in the queue..." | Yellow |
| 1-2s | `STARTED` — "Processing..." | Yellow |
| 3-5s | `SUCCESS` — "Done!" + download link | Green |

6. Click **⬇️ Download PDF** → the PDF opens.

**Expected in the Worker terminal:**

```
[INFO/MainProcess] Task reports.tasks.generate_sales_report[...] received
[WARNING/MainProcess] [Attempt 1] Generating report: 2026-11-01 to 2026-11-30
[INFO/MainProcess] Task reports.tasks.generate_sales_report[...] succeeded in 5.04s:
{'filename': 'sales_report_20261121_150354.pdf', 'size_bytes': 1729}
```

---

### Step 3 — Retry Path (with failure)

1. Go back to `/reports/`
2. **Check** the **Simulate failure** box
3. Click **Generate Report**

**What happens?**

The task intentionally fails twice, Celery retries automatically each time, and the third attempt succeeds.

Expected in the browser:

| Time | State | Color |
|------|-------|-------|
| 0-1s | `PENDING` | Yellow |
| 1-2s | `STARTED` → `RETRY` (first) | Orange |
| 2-3s | `STARTED` → `RETRY` (second) | Orange |
| 4-8s | `STARTED` → `SUCCESS` | Green |

**Expected in the Worker terminal:**

```
[Attempt 1] Generating report: 2026-11-01 to 2026-11-30
[Attempt 1] Simulated failure - will retry
Task ... retry: Retry in 0s

[Attempt 2] Generating report: 2026-11-01 to 2026-11-30
[Attempt 2] Simulated failure - will retry
Task ... retry: Retry in 2s

[Attempt 3] Generating report: 2026-11-01 to 2026-11-30
Task ... succeeded in 5.08s: {...}
```

**Interesting detail:** the delay between attempts grows (0s → 2s). This is **exponential backoff**, which we cover in Lesson 4.

---

## ✅ Success Checklist

- [ ] `redis-cli ping` returns `PONG`
- [ ] Worker starts and discovers `generate_sales_report`
- [ ] **Test 1 (no Simulate)**: state goes `PENDING` → `STARTED` → `SUCCESS`
- [ ] **Test 1**: PDF downloads with correct content
- [ ] **Test 2 (with Simulate)**: state goes `RETRY` twice
- [ ] **Test 2**: third attempt reaches `SUCCESS`
- [ ] `--pool=solo` used on Windows
- [ ] PDF file is stored in `media/reports/`

If everything is checked → ✅ **project works**.

---

## 🧠 Key Concepts (Repeated for Emphasis)

1. **`.delay()` enqueues the task and returns a task_id immediately.** The view uses this id to track progress.
2. **`AsyncResult(task_id)` reads the task state from Result Backend.** Without it, we wouldn't know where the task is.
3. **`@shared_task(bind=True, ...)` gives the function access to `self.request`** — so it knows which attempt it's on.
4. **`autoretry_for=(Exception,)` auto-retries on any exception.**
5. **`retry_backoff=True` puts a growing delay between attempts** (0s → 2s → 4s → ...).
6. **`max_retries=3` means at most 3 attempts.** After that, the task reaches `FAILURE`.
7. **`CELERY_TASK_TRACK_STARTED = True`** makes the `STARTED` state visible (not just `PENDING`).
8. **Polling with JavaScript** — the page requests JSON from the server every 1.5 seconds and updates the UI.
9. **`FileResponse`** reads the PDF from disk and sends it to the browser.
10. **This pattern is standard in the job market** — every dashboard with "generate a report and download it" uses it.

---

## ⚠️ Security — What This Project Does NOT Do

This project uses development defaults on purpose:

| Setting | Current (dev) | Production requirement |
|---------|---------------|------------------------|
| `SECRET_KEY` | Django default | Random secret in `.env` |
| `DEBUG` | `True` | `False` |
| `ALLOWED_HOSTS` | Default | Your real domain |
| Redis auth | None | Password + `bind 127.0.0.1` |
| PDF download auth | None (anyone with the URL) | Verify the user owns the file |

**Why we skip it here:** this project focuses on Celery, task states, and retry. Security setup distracts from the core concept.

**Where we cover it:** **Lessons 28–32 (Deployment chapter)** — when the app goes on a public server and these become real risks.

**Already protected:** the root `.gitignore` includes `.env` and `media/`, so neither secrets nor PDFs are ever committed.

---

## 🔴 What This Project Still Does NOT Cover

| Feature | Covered? |
|---------|----------|
| Basic async task | ✅ |
| Live state tracking | ✅ |
| Automatic retry with backoff | ✅ |
| Download the output | ✅ |
| Scheduled / periodic tasks (Beat) | ❌ (Lesson 7) |
| Priority queues | ❌ (Lesson 8) |
| Dead-Letter Queue | ❌ (Lesson 9) |
| Canvas: Chain, Group, Chord | ❌ (Lesson 6) |
| Monitoring with Flower | ❌ (Lesson 10) |
| Caching results with Redis | ❌ (Chapter 3) |
| Docker deployment | ❌ (Lesson 29) |

---

## ⏭ Next Lesson

**Lesson 5 — Idempotency and task_acks_late**

File: `en/05-idempotency-and-acks-late/README.md`

Next, we'll learn how to make sure a task runs **exactly once** — even if the Worker crashes mid-task.
