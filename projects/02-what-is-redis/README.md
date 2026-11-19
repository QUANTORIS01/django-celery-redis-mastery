[🇮🇷 فارسی](/projects/02-what-is-redis/README.fa.md)

# Project 02 — What Is Redis?

## 🎯 Purpose

In this project, you will **touch Redis with your own hands** for the first time.
By the end, you will understand:

- What Redis is (in plain words).
- How to connect to Redis from Python.
- How to store and read simple values.
- How to build a **queue** (a waiting line) using Redis lists.
- Why Redis alone is not enough, and why we still need Celery.

This project uses **only Redis and Python**. No Django, no Celery yet.
We want you to understand Redis **before** adding more layers.

---

## 📚 Related Lesson

This project accompanies the lesson below. **Read it before starting:**

- 🇬🇧 [**Lesson 2 — What Is Redis and How Can It Act as a Queue?**](/en/02-what-is-redis/README.md)

Persian version of the lesson:

- 🇮🇷 [<span dir='rtl'>درس ۲ — Redis چیست و چطور می‌تواند به عنوان صف عمل کند؟</span>](/fa/02-what-is-redis/README.md)

> ⚠️ **Important:** The lesson explains **what** Redis is and **why** it exists.
> This README explains **how to build and run** the project.
> Read **both** — they complement each other.

---

## 🧠 What Is Redis? (Very Simple Explanation)

Before we touch the code, let's make sure the core idea is clear.
We will repeat this in the lesson too, because **repetition helps learning**.

- **Redis is a program that lives on your computer and stores data in memory (RAM).**
- It is **not** a database like PostgreSQL or MySQL. It does **not** store data on disk by default.
- It is **very, very fast** — reading and writing take microseconds.
- Because it is so fast, it is often used to:
  1. Store data that is read constantly (a.k.a. **caching**).
  2. Hold a **queue** of jobs to be processed one by one later.
  3. Store temporary values (sessions, tokens, counters, etc.).

**The queue idea:** Imagine a bakery with one cashier and a line of customers.
Redis is the **line** (the physical space where people wait).
Python is the **cashier** (who serves one customer at a time).
We say customers "queue up" in Redis, and the cashier "pops" one at a time.

That's it. That's the whole idea.

---

## 📁 Project Structure

```
02-what-is-redis/
├── .venv/                  ← virtual environment (you create it)
├── requirements.txt
├── check_connection.py     ← verify Redis is reachable
├── basic_operations.py     ← set / get / incr / delete / TTL
├── queue_demo.py           ← build a queue, push, then pop
├── producer.py             ← push jobs into the queue
└── consumer.py             ← pop jobs and process them
```

---

## 🧰 Prerequisites

### 1. Python 3.10+ installed

Check with:

```bash
python --version
```

### 2. Redis installed and running

This is the **only external thing** you need. Pick **one** option:

**Option A — Windows (recommended): WSL2 + Ubuntu**

```powershell
wsl --install -d Ubuntu
```

Restart, then inside Ubuntu:

```bash
sudo apt update
sudo apt install -y redis-server
sudo service redis-server start
redis-cli ping
# Expect: PONG
```

**Option B — Windows: Memurai (native Windows Redis-compatible)**

Download from [memurai.com](https://www.memurai.com/get-memurai), install the `.msi`,
it runs as a service automatically. Verify with:

```bash
redis-cli ping
# Expect: PONG
```

**Option C — Linux (Ubuntu/Debian)**

```bash
sudo apt update
sudo apt install -y redis-server
sudo systemctl enable --now redis-server
redis-cli ping
# Expect: PONG
```

**Option D — macOS**

```bash
brew install redis
brew services start redis
redis-cli ping
# Expect: PONG
```

> ✅ **Before going further,** make sure `redis-cli ping` returns `PONG`.
> If not, the rest of the project will fail. **Do not skip this step.**

---

## 🚀 How to Run

```bash
# 1. Enter the project folder
cd projects/02-what-is-redis

# 2. Create a virtual environment
python -m venv .venv

# 3. Activate it
.venv\Scripts\Activate.ps1        # Windows PowerShell
# .venv\Scripts\activate          # Windows CMD
# source .venv/bin/activate       # Linux / macOS

# 4. Install the Python Redis client
pip install -r requirements.txt
```

Now run each script in order. **Do not skip any step** — each one builds on the previous one.

---

## 🧪 Step-by-Step Walkthrough

### Step 1 — `check_connection.py`

```bash
python check_connection.py
```

**Expected output:**

```
Connected to Redis: True
```

**What this does:** It opens a connection to Redis on `localhost:6379`
(the default address where Redis listens) and sends a `PING` command.
Redis replies `PONG` (wrapped as `True` by the Python client). If this works,
your setup is correct.

**If it fails:** Redis is not running. Go back to the Prerequisites section.

---

### Step 2 — `basic_operations.py`

```bash
python basic_operations.py
```

**Expected output:**

```
greeting       = Hello, Redis!
visits         = 3
greeting after delete = None
temp_key       = expires_in_10_seconds
temp_key TTL   = 10 seconds
```

**What this does:** It shows the 5 fundamental Redis operations we will use
**throughout the entire course**:

| Operation | What it does | Python call |
|-----------|--------------|-------------|
| **SET** | Store a value | `client.set(key, value)` |
| **GET** | Read a value | `client.get(key)` |
| **INCR** | Add 1 to a number (atomically) | `client.incr(key)` |
| **DELETE** | Remove a key | `client.delete(key)` |
| **EXPIRE** | Auto-delete after N seconds | `client.setex(key, seconds, value)` |

These five operations are the foundation of **caching**, which we cover in Chapter 4.

---

### Step 3 — `queue_demo.py`

```bash
python queue_demo.py
```

**Expected output** (roughly):

```
Queued: send_email:Ali
Queued: send_email:Sara
Queued: send_email:Reza
Queued: send_email:Maryam
Queued: send_email:Hossein

Queue length: 5
Raw contents: ['send_email:Hossein', 'send_email:Maryam', 'send_email:Reza', 'send_email:Sara', 'send_email:Ali']

Processing...
Processing: send_email:Ali
Processing: send_email:Sara
Processing: send_email:Reza
Processing: send_email:Maryam
Processing: send_email:Hossein
Queue is empty.
```

**What this does:** This is the heart of the project.
It **builds a queue** inside Redis, pushes 5 jobs, then processes them in order.

**Two operations do all the magic:**

- `LPUSH queue job` → pushes the job to the **left** side of the list.
- `RPOP queue` → pops the job from the **right** side of the list.

Because we push on the left and pop on the right,
**the first job pushed is the first job popped**.
This is called **FIFO** (First In, First Out).

> 💡 **Why does `Raw contents` show jobs in reverse order?**
> Because `LPUSH` puts each new job on the **left**. So the last pushed job is
> leftmost. But `RPOP` takes from the **right**, so the first pushed job
> (which is rightmost) is the one we get first. That's exactly FIFO.

This `LPUSH` / `RPOP` pattern is **exactly** what Celery uses under the hood
when Redis is its broker. You just built a mini-Celery!

---

### Step 4 — `producer.py` and `consumer.py` (two terminals)

Open **two terminals** side by side.

**Terminal 1 — start the consumer:**

```bash
cd projects/02-what-is-redis
.venv\Scripts\Activate.ps1
python consumer.py
```

You'll see:

```
Consumer listening on 'email_queue' ...
```

The consumer is now **blocked**, waiting for jobs to arrive.
It uses `BRPOP`, the **blocking** version of `RPOP`. It will sit there doing
**nothing** (burning zero CPU) until a job appears.

**Terminal 2 — push jobs with the producer:**

```bash
cd projects/02-what-is-redis
.venv\Scripts\Activate.ps1
python producer.py
```

**What you'll see:** Terminal 2 prints each queued job. **Terminal 1**
immediately prints `Processing: ...` and `Done: ...` **for each job, one by one**.

**Try a custom job:**

```bash
python producer.py send_email:CustomUser
```

The consumer processes it instantly. You just built a **live producer–consumer
system** with Redis!

---

## ✅ Success Checklist

Before moving to the next lesson, make sure **all** of these are true:

- [ ] `redis-cli ping` returns `PONG`
- [ ] `python check_connection.py` prints `Connected to Redis: True`
- [ ] `python basic_operations.py` shows all 5 expected lines
- [ ] `python queue_demo.py` processes 5 jobs in **FIFO** order
- [ ] `python consumer.py` + `python producer.py` work together **live**
- [ ] `python producer.py send_email:CustomUser` is processed instantly

If **everything** is checked → ✅ **project works** → move to the next lesson.

---

## 🧠 Key Concepts (Repeated for Emphasis)

We covered a lot. Let's repeat the **most important** ideas so they stick:

1. **Redis stores data in RAM.** It's fast because RAM is fast.
2. **Redis is not a database.** It's a fast in-memory store.
3. **A queue is a waiting line.** Jobs go in, jobs come out in order.
4. **LPUSH + RPOP = FIFO.** Left push + right pop = first in, first out.
5. **BRPOP is a blocking pop.** It waits until a job arrives (zero CPU).
6. **Producer pushes, consumer pops.** That's the producer–consumer pattern.
7. **Celery is built on exactly this pattern.** You just built a mini-Celery.

---

## 🔴 What This Project Does NOT Solve (Motivating Celery)

You have a working queue! But look at what happens if the real world gets messy:

| Real-world problem | What this project does |
|--------------------|------------------------|
| Consumer crashes mid-job | ❌ The job is lost forever |
| A job fails | ❌ No automatic retry |
| You need 10 consumers in parallel | ❌ You must start 10 terminals manually |
| You need to know each job's state (running / done / failed) | ❌ Not tracked at all |
| You need to run a job at 2 AM every night | ❌ No scheduler |
| You need to route "urgent" jobs to a faster queue | ❌ You build it yourself |
| You need to see which jobs failed and retry them | ❌ You build it yourself |

Every single one of these ❌ items is solved by **Celery**.
That's what we build next.

---

## ⏭ Next Lesson

**Lesson 3 — Setting Up Celery in a Django Project**

File: `en/03-celery-setup-in-django/README.md`

We take everything you learned here and let **Celery** handle the hard parts.

