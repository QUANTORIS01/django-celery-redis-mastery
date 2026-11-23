[🇮🇷 فارسی](/projects/05-idempotent-payment/README.fa.md)

# Project 05 — Idempotent Payment with Celery & Redis

## 🎯 Purpose

A payment system that **deducts money only once even if a task runs multiple times**.

This is **the most important production pattern** for critical tasks:
- Payments and financial transactions
- Stock deduction
- Sending orders to the warehouse
- Any operation where "running twice" is a disaster

---

## ⚠️ Why This Project Matters (A Real Story)

Imagine an online store. A customer places an order. A Celery task is queued to confirm the payment.

**Three nightmare scenarios that can occur:**

1. **Worker crashes mid-task (without `acks_late`):** Celery acknowledges the message before execution. If the Worker crashes, the task is lost. Money is deducted, but nobody knows if the payment was confirmed.
2. **Task runs twice (without idempotency):** Celery thinks the task failed and retries it. Money is **double-charged**.
3. **Concurrency (race condition):** Two Workers run the same task simultaneously. Both try to confirm payment. Money is double-charged again.

This project solves all three:

- **`task_acks_late=True`** → prevents task loss.
- **Idempotency Key + `unique=True`** → prevents duplicate execution.
- **`transaction.atomic()` + `get_or_create`** → prevents race conditions.

---

## 📚 Related Lesson

This project accompanies the lesson below. **Read it before starting:**

- 🇬🇧 [**Lesson 5 — Idempotency and task_acks_late**](/en/05-idempotency-and-acks-late/README.md)

Persian version:

- 🇮🇷 [<span dir='rtl'>درس ۵ — Idempotency و task_acks_late</span>](/fa/05-idempotency-and-acks-late/README.md)

---

## 📁 Project Structure

```
05-idempotent-payment/
├── .venv/
├── requirements.txt
├── manage.py
├── config/
│   ├── __init__.py
│   ├── celery.py
│   ├── settings.py          ← ACKS_LATE, PREFETCH=1, REJECT_ON_LOST
│   └── urls.py
├── orders/
│   ├── models.py            ← Order + PaymentAttempt (idempotency key)
│   ├── tasks.py             ← idempotent payment task
│   ├── views.py
│   └── urls.py
└── templates/orders/
    ├── form.html
    └── status.html
```

---

## 🧰 Prerequisites

1. **Python 3.10+**
2. **Redis running on localhost:6379** (from Lesson 2)
3. **Windows users only:** read the "Windows Pool" note below.

> ✅ **Before starting,** verify Redis is alive:

```bash
redis-cli ping
# Expect: PONG
```

---

## 🚀 How to Run

### Terminal 1 — Setup

```bash
cd projects/05-idempotent-payment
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

On Windows, Celery's default `prefork` pool **receives tasks but never executes them**. This is a known Windows bug, not your code.

| Pool | Platform | Behavior |
|------|----------|----------|
| `prefork` (default) | Linux / macOS | ✅ Works perfectly |
| `prefork` | **Windows** | ❌ Tasks hang at `received` |
| `solo` | Any | ✅ Works (slower on Linux) |
| `solo` | **Windows** | ✅ **Required** |

---

## 🧪 Step-by-Step Verification

### Step 1 — Worker starts cleanly

You should see:

```
[tasks]
  . orders.tasks.process_payment
  . orders.tasks.process_payment_without_acks_late_demo
```

---

### Step 2 — Happy Path

1. Open `http://127.0.0.1:8000/orders/`
2. Enter an amount (e.g., `99.99`)
3. Click **Create Order & Pay**

**Expected:** state `PENDING` → `STARTED` → `SUCCESS` (or `RETRY` if the simulated gateway hiccups).

---

### Step 3 — Idempotency Test (the most important test)

**Open a third terminal** (besides `runserver` and `celery worker`):

```bash
python manage.py shell
```

Inside the shell, paste:

```python
import uuid
from orders.models import Order
from orders.tasks import process_payment

order = Order.objects.create(order_number=f"TEST-{uuid.uuid4().hex[:6]}", amount=10)

key = str(uuid.uuid4())

r1 = process_payment.delay(order.order_number, key)
r2 = process_payment.delay(order.order_number, key)

print("Task 1:", r1.id)
print("Task 2:", r2.id)
```

**Expected in the Worker terminal:**

**For the first task:**
- `received`
- `[Attempt 1] Processing payment for TEST-...`
- `succeeded` with `'Order TEST-... paid successfully'`

**For the second task (same key):**
- `received`
- ⚠️ **No `[Attempt 1]` log line**
- `succeeded` **immediately** (in milliseconds) with `'Order TEST-... already paid - skipping (idempotent)'`

**What this means:** even though two tasks were sent with the same `idempotency_key`, only one payment was processed. The second task saw the order was already paid and exited without doing any work.

**Key confidence signal:** the second task takes only **4-5 milliseconds** — not 2 seconds. That means it skipped the `time.sleep(2)` and payment logic entirely.

---

## ✅ Success Checklist

- [ ] `redis-cli ping` returns `PONG`
- [ ] Worker starts and discovers both tasks
- [ ] **Test 1** (new order from form): `PENDING` → `STARTED` → `SUCCESS`
- [ ] **Test 2** (idempotency): second task has **no `[Attempt 1]`** and returns in milliseconds
- [ ] Second task returns `already paid - skipping` message
- [ ] `CELERY_TASK_ACKS_LATE=True` and `CELERY_WORKER_PREFETCH_MULTIPLIER=1` set in `settings.py`
- [ ] The test order has exactly **one** `PaymentAttempt` row in the database

If everything is checked → ✅ **project works**.

---

## 🧠 Key Concepts (Repeated for Emphasis)

1. **Idempotency = re-running an operation produces the same result as running once.** Like "set to 1000", not "add 1000".
2. **Idempotency Key** is a unique identifier for each payment attempt. Two attempts with the same key → only one executes.
3. **`unique=True` on `idempotency_key`** is a database-level guarantee: even if two Workers race, only one wins.
4. **`get_or_create`** is atomic: find or create — no race condition.
5. **`task_acks_late=True`** acknowledges the message *after* the task succeeds. If the Worker crashes, the task is re-delivered (never lost).
6. **`worker_prefetch_multiplier=1`** ensures each Worker grabs only one task at a time. Prevents losing multiple tasks on crash.
7. **`transaction.atomic()`** ensures multiple DB operations all succeed or all roll back.
8. **`CELERY_TASK_REJECT_ON_WORKER_LOST=True`** re-queues tasks if the Worker dies suddenly.
9. **This pattern is the industry standard** — Stripe, PayPal, and all payment gateways use it.
10. **Without idempotency, Celery is dangerous:** duplicate tasks can double-charge, double-deduct, and cause chaos.

---

## ⚠️ Security — What This Project Does NOT Do

Development defaults on purpose:

| Setting | Current (dev) | Production requirement |
|---------|---------------|------------------------|
| `SECRET_KEY` | Django default | Random secret in `.env` |
| `DEBUG` | `True` | `False` |
| `ALLOWED_HOSTS` | Default | Your real domain |
| Redis auth | None | Password + `bind 127.0.0.1` |
| Payment gateway | Simulated with `random.random()` | Real gateway (Stripe, etc.) |
| User auth | None | Verify the user owns the order |

**Where we cover it:** **Lessons 28–32 (Deployment chapter)**.

**Already protected:** the root `.gitignore` includes `.env`.

---

## 🔴 What This Project Still Does NOT Cover

| Feature | Covered? |
|---------|----------|
| Basic idempotent task | ✅ |
| `acks_late` and `prefetch=1` | ✅ |
| Race-condition protection | ✅ |
| Real payment gateway webhook | ❌ (out of scope) |
| Saga pattern for multi-step transactions | ❌ (Lesson 6) |
| Scheduled tasks | ❌ (Lesson 7) |
| Priority queues | ❌ (Lesson 8) |
| Dead-Letter Queue | ❌ (Lesson 9) |
| Caching results with Redis | ❌ (Chapter 3) |

---

## ⏭ Next Lesson

**Lesson 6 — Canvas: Chain, Group, and Chord**

File: `en/06-canvas-chains-groups-chords/README.md`

Next, we'll learn how to combine multiple tasks **sequentially** (Chain), **in parallel** (Group), and **with a final callback** (Chord) — exactly what multi-step order processing needs.
