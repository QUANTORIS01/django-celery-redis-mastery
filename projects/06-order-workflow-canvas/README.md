[🇮🇷 فارسی](/projects/06-order-workflow-canvas/README.fa.md)

# Project 06 — Order Workflow with Celery Canvas (Chain, Group, Chord)

## 🎯 Purpose

An order processing system with **multiple stages**, orchestrated by Celery Canvas:
parallel stock checks → parallel pricing (tax + discount) → aggregation → reservation → payment → confirmation.

This is exactly the pattern used in **real online stores** for order processing.

---

## 🧠 Why This Project? (A Real Story)

Imagine an online store. A customer clicks "Place Order". From this moment, these must happen:

1. **Check stock** of each product (3 products → 3 checks)
2. **Calculate tax** and **apply discount** (these can run in parallel)
3. **Aggregate** the final price from the above results
4. **Reserve** products in the warehouse
5. **Charge** the payment via gateway
6. **Send confirmation email** to the customer

If you call these tasks **manually** (each task calls the next at its end), your code becomes "callback hell":

- **If one fails mid-way**, the rest of the chain stops silently.
- **If you want parallel execution** (3 stock checks at once), you must manage threads/processes yourself.
- **If you want a final step after all complete**, you must write a counter to detect completion.

**Celery Canvas** was built exactly for this: instead of wiring tasks manually, you define the **workflow blueprint** once and Celery executes it.

---

## 📚 Related Lesson

This project accompanies the lesson below. **Read it before starting:**

- 🇬🇧 [**Lesson 6 — Canvas: Chain, Group, and Chord**](/en/06-canvas-chains-groups-chords/README.md)

Persian version:

- 🇮🇷 [<span dir='rtl'>درس ۶ — Canvas: Chain، Group و Chord</span>](/fa/06-canvas-chains-groups-chords/README.md)

---

## 🧩 The Three Canvas Concepts at a Glance

### 1. Chain — "Back to back"

Like **dominoes**: each stage after the previous. **Output of each stage automatically feeds the next.**

```python
chain(step_a.s(), step_b.s(), step_c.s())
```

### 2. Group — "Parallel"

Like **multiple workers** running separate jobs at once. All results are collected into a **list**.

```python
group(task_a.s(), task_b.s(), task_c.s())
```

### 3. Chord — "Parallel, then reduce"

A Group + a **final callback**: "Run these in parallel, **when all complete**, run this final task."

```python
chord(group(task_a.s(), task_b.s()), final_callback.s())
```

---

## 🗺️ Workflow Map

```
                    ┌─────────────────────────────┐
                    │  build_order_workflow()     │
                    └──────────────┬──────────────┘
                                   │
              ┌────────────────────▼────────────────────┐
              │           CHAIN (sequential)            │
              └────────────────────┬────────────────────┘
                                   │
        ┌──────────────────────────┼──────────────────────────┐
        │                          │                          │
   ┌────▼─────┐              ┌─────▼──────┐           ┌───────▼────┐
   │ GROUP    │              │  CHORD     │           │   CHAIN    │
   │(parallel)│              │ (parallel  │           │  (cont.)   │
   │check_    │              │  + reduce) │           │            │
   │stock×3   │              │tax +       │           │reserve_    │
   │          │              │discount    │           │stock       │
   └────┬─────┘              │  ↓         │           └─────┬──────┘
        │                    │aggregate   │                 │
        │                    │pricing     │                 │
        │                    └─────┬──────┘                 │
        │                          │                        │
        └──────────────────────────┴────────────────────────┘
                                   │
                         ┌─────────▼──────────┐
                         │  charge_payment    │
                         └─────────┬──────────┘
                                   │
                         ┌─────────▼──────────┐
                         │ send_confirmation  │
                         └────────────────────┘
```

---

## 📁 Project Structure

```
06-order-workflow-canvas/
├── .venv/
├── requirements.txt
├── manage.py
├── config/
│   ├── __init__.py
│   ├── celery.py
│   ├── settings.py          ← CELERY_RESULT_EXPIRES, TIME_LIMIT
│   └── urls.py
├── orders/
│   ├── models.py            ← Order + WorkflowLog
│   ├── tasks.py             ← 8 tasks + build_order_workflow
│   ├── views.py
│   └── urls.py
└── templates/orders/
    ├── form.html
    └── status.html
```

---

## 🧰 Prerequisites

1. **Python 3.10+**
2. **Redis running on localhost:6379**
3. **Windows users:** must use `--pool=solo`.

> ✅ **Before starting,** verify Redis is alive:

```bash
redis-cli ping
# or on Windows with Memurai:
memurai-cli ping
# Expect: PONG
```

---

## 🚀 How to Run

### Terminal 1 — Setup

```bash
cd projects/06-order-workflow-canvas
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

On Windows, Celery's default `prefork` pool **receives tasks but never executes them**. This is a known Windows bug.

| Pool | Platform | Behavior |
|------|----------|----------|
| `prefork` (default) | Linux / macOS | ✅ Works perfectly |
| `prefork` | **Windows** | ❌ Tasks hang at `received` |
| `solo` | Any | ✅ Works (slower on Linux) |
| `solo` | **Windows** | ✅ **Required** |

---

## ⚠️ Critical: `.s()` vs `.si()`

This is the most important gotcha in this project. If you get it wrong, you hit `TypeError: takes N positional arguments but M were given`.

| Signature | What it does | When to use |
|-----------|--------------|-------------|
| `.s(arg)` (mutable) | Keeps `arg` **and** receives the previous stage's result as the first argument. | Task **needs** the previous result. E.g., `reserve_stock`, `charge_payment`, `aggregate_pricing` |
| `.si(arg)` (immutable) | Keeps only `arg`. **Ignores** the previous stage's result. | Task **doesn't need** the previous result. E.g., `calculate_tax`, `apply_discount` |

**Examples from this project:**

```python
# ✅ Correct: calculate_tax only needs order_id, not stock_check results
calculate_tax.si(order_id)

# ✅ Correct: aggregate_pricing needs the list of tax & discount results (Chord body)
aggregate_pricing.s(order_id)

# ✅ Correct: reserve_stock needs pricing result (which has total)
reserve_stock.s(order_id)
```

---

## 🧪 Step-by-Step Verification

### Step 1 — Worker starts cleanly

You should see:

```
[tasks]
  . orders.tasks.aggregate_pricing
  . orders.tasks.apply_discount
  . orders.tasks.calculate_tax
  . orders.tasks.charge_payment
  . orders.tasks.check_stock
  . orders.tasks.handle_workflow_error
  . orders.tasks.reserve_stock
  . orders.tasks.send_confirmation
```

**All 8 tasks** must be listed.

---

### Step 2 — Successful order

1. Open `http://127.0.0.1:8000/orders/`
2. Enter email and amount
3. Click **Place Order**
4. Watch the status page

**Expected in the page:** stages turn yellow (running) then green (success) one by one. Final status: `completed`.

**Expected in the Worker terminal (in order):**

```
Task orders.tasks.check_stock[...] succeeded         ← ×3 parallel
Task orders.tasks.calculate_tax[...] succeeded       ← chord header 1
Task orders.tasks.apply_discount[...] succeeded      ← chord header 2
Task orders.tasks.aggregate_pricing[...] succeeded   ← chord body
Task orders.tasks.reserve_stock[...] succeeded
Task orders.tasks.charge_payment[...] succeeded
Task orders.tasks.send_confirmation[...] succeeded
```

**Key signal:** `aggregate_pricing` runs **after** both `calculate_tax` and `apply_discount`. This proves the Chord works correctly.

---

### Step 3 — Failure scenario (optional)

Place a few more orders. Occasionally (10% chance in `check_stock`, 5% in `charge_payment`), a failure occurs and:

- `handle_workflow_error` is called
- Order becomes `failed`
- In the page, the failed stage is shown **red**

---

## ✅ Success Checklist

- [ ] `redis-cli ping` → `PONG`
- [ ] Worker starts and discovers **all 8 tasks**
- [ ] Successful order: status `completed` and all stages green
- [ ] Worker terminal shows order: check_stock ×3 → calculate_tax → apply_discount → aggregate_pricing → reserve_stock → charge_payment → send_confirmation
- [ ] `aggregate_pricing` runs **after both** `calculate_tax` and `apply_discount`
- [ ] `CELERY_RESULT_EXPIRES = 3600` set in `settings.py`
- [ ] `--pool=solo` used on Windows

---

## 🧠 Key Concepts (Repeated for Emphasis)

1. **Chain** = tasks back to back. Output of each feeds the next.
2. **Group** = tasks in parallel. Results collected in a list.
3. **Chord** = Group + a final callback after all complete.
4. **`.s()` vs `.si()`** = "receive previous result" vs "don't". **The most common Canvas bug.**
5. **`link_error`** = Canvas error handling. Called when any task fails.
6. **`build_order_workflow()`** = function that builds and returns the Canvas. Separating definition from execution keeps code clean.
7. **`workflow.apply_async()`** = starts the whole Canvas. `result.id` is the workflow's id.
8. **`CELERY_RESULT_EXPIRES`** = critical for Chord. Chord uses temp keys in Redis that must expire.
9. **`CELERY_TASK_TIME_LIMIT`** = max time per task. Killed if exceeded.
10. **This pattern is industry standard** — every online store or booking system uses it.

---

## ⚠️ Security — What This Project Does NOT Do

| Setting | Current (dev) | Production requirement |
|---------|---------------|------------------------|
| `SECRET_KEY` | Django default | Random secret in `.env` |
| `DEBUG` | `True` | `False` |
| `ALLOWED_HOSTS` | Default | Your real domain |
| Redis auth | None | Password + `bind 127.0.0.1` |
| Payment gateway | Simulated | Real gateway |
| User auth | None | Verify user owns the order |

**Where we cover it:** **Lessons 28–32 (Deployment chapter)**.

---

## 🔴 What This Project Still Does NOT Cover

| Feature | Covered? |
|---------|----------|
| Chain, Group, Chord basics | ✅ |
| Error handling with `link_error` | ✅ |
| `.s()` vs `.si()` | ✅ |
| Chord callback with args | ✅ |
| Chord with retry (more complexity) | ❌ (Lesson 7) |
| Scheduled tasks (Beat) | ❌ (Lesson 7) |
| Priority queues | ❌ (Lesson 8) |
| Dead-Letter Queue | ❌ (Lesson 9) |
| Caching results | ❌ (Chapter 3) |

---

## ⏭ Next Lesson

**Lesson 7 — Celery Beat: Scheduled Tasks**

File: `en/07-celery-beat-scheduling/README.md`

Next, we'll learn how to **schedule** tasks (every night at 2 AM, every 10 minutes, every Monday, etc.) — exactly what's needed for nightly reports, cleaning old data, and recurring emails.
