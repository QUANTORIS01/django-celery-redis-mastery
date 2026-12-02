[🇮🇷 فارسی](/projects/10-flower-monitoring/README.fa.md)

# Project 10 — Task Monitoring with Flower

## 🎯 Purpose

A simple task management system with several task types (order processing, email sending, report generation). Then we launch **Flower** to see all queues, Workers, and tasks **live** in a web dashboard.

---

## 🧠 Why Flower?

Up to Lesson 9, we checked task status only through **terminal logs** and the **database**. That's not enough for production — the engineering team needs to see at a glance:

- Which Workers are online?
- Which queues exist and how busy are they?
- Which tasks are running, succeeded, or failed?
- How long did each task take and what was its result?

**Flower** is a web dashboard showing all of this in real time.

---

## 📚 Related Lesson

- 🇬🇧 [**Lesson 10 — Monitoring with Flower**](/en/10-flower-monitoring/README.md)
- 🇮🇷 [<span dir='rtl'>درس ۱۰ — مانیتورینگ با Flower</span>](/fa/10-flower-monitoring/README.md)

---

## 📁 Project Structure

```
10-flower-monitoring/
├── .venv/
├── requirements.txt          ← adds flower==2.0.1
├── manage.py
├── config/
│   ├── __init__.py
│   ├── celery.py
│   ├── settings.py          ← queues: default + reports
│   └── urls.py
├── tasks/
│   ├── apps.py
│   ├── tasks.py             ← 3 tasks: process_order, send_email, generate_report
│   ├── views.py
│   └── urls.py
└── templates/tasks/
    └── dashboard.html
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

## 🚀 How to Run (five terminals)

### Terminal 1 — Setup

```bash
cd projects/10-flower-monitoring
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
```

### Terminal 2 — Django

```bash
python manage.py runserver
```

### Terminal 3 — Worker for `default` queue

```bash
celery -A config worker -Q default --loglevel=info --pool=solo -n worker_default@%h
```

### Terminal 4 — Worker for `reports` queue

```bash
celery -A config worker -Q reports --loglevel=info --pool=solo -n worker_reports@%h
```

### Terminal 5 — Flower

```bash
celery -A config flower --port=5555 --basic_auth=admin:admin123
```

**Expected:** Flower runs on `http://localhost:5555`.

---

## 🧪 Testing

### Logging In

In the browser, enter (credentials in URL):

```text
http://admin:admin123@localhost:5555/
```

> **Important:** If you only enter `http://localhost:5555/`, the browser may not show the login popup and you'll see `Access denied`. With the URL above, the browser is forced to send the `Authorization` header.

### Test 1 — Viewing Workers

1. In Flower, open the **Workers** tab
2. You should see two Workers: `worker_default` and `worker_reports` (both `Online`)

### Test 2 — Viewing Queues

> **Note:** In Flower 2.x, there is **no separate "Queues" tab**. Queues are visible in the **Workers** tab, in each Worker's details, under **Active Queues**.
>
> To see queues: Workers tab → click a Worker name → look at `Active Queues`.

### Test 3 — Viewing Live Tasks

1. Go to `http://127.0.0.1:8000/tasks/`
2. Click **Bulk 10 Orders**
3. Quickly return to Flower and open the **Tasks** tab
4. You should see 10 tasks: some `STARTED`, some `SUCCESS`, some `RETRY`

### Test 4 — Viewing Task Details

1. In the **Tasks** tab, click a task
2. Full details: `State`, `args`, `Result`, `Received`, `Started`, `Succeeded`, `Runtime`, `Worker`

### Test 5 — `celery inspect` (CLI)

```powershell
celery -A config inspect active
celery -A config inspect stats
celery -A config inspect registered
```

**Expected:**
- `inspect active`: currently running tasks (if you hit it mid-execution)
- `inspect stats`: full stats per Worker
- `inspect registered`: registered tasks

### Test 6 — `celery control shutdown`

```powershell
celery -A config control shutdown
```

**Expected on Windows:** you may see `No nodes replied within time constraint`. **This is normal** — on Windows with the `solo` pool, the broadcast reply doesn't come back in time. **But the command does reach the Workers** — in the Worker logs you'll see:

```
Got shutdown from remote
```

So the Workers do shut down.

---

## ✅ Success Checklist

- [ ] `memurai-cli ping` → `PONG`
- [ ] Five terminals running
- [ ] Flower up at `http://localhost:5555`
- [ ] Logged in via `http://admin:admin123@localhost:5555/`
- [ ] **Workers** tab shows both Workers Online
- [ ] Each Worker's details show its **Active Queues**
- [ ] Clicking **Bulk 10 Orders** → 10 tasks appear in the **Tasks** tab
- [ ] Clicking a task → full details displayed
- [ ] `celery inspect stats` returns Worker stats
- [ ] `celery control shutdown` shuts down Workers (even if the message says `No nodes replied`)

---

## 🧠 Key Concepts

1. **Flower** is a web dashboard for live Celery monitoring.
2. **`--basic_auth`** enables authentication. In production use a strong password + HTTPS.
3. **In Flower 2.x**, there's no separate "Queues" tab — queues appear in Worker details.
4. **`celery inspect`** is the CLI for querying Worker status.
5. **`celery control`** is the CLI for sending commands to Workers (shutdown, rate_limit, ...).
6. **On Windows with solo pool**, `celery control shutdown` may print `No nodes replied within time constraint`, but the command does reach Workers.

---

## ⚠️ Security

| Setting | Current (dev) | Production requirement |
|---------|---------------|------------------------|
| Flower auth | `admin:admin123` | Strong password + HTTPS |
| `SECRET_KEY` | Default | Random secret in `.env` |
| `DEBUG` | `True` | `False` |
| Redis auth | None | Password + `bind 127.0.0.1` |

**Covered in Lessons 28–32 (Deployment).**

---

## ⏭ Next Lesson

**Lesson 11 — Redis vs RabbitMQ**

File: `en/11-redis-vs-rabbitmq/README.md`
