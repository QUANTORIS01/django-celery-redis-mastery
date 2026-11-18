[🇮🇷 فارسی](/projects/01-why-async/README.fa.md)

# Project 01 — Why Async?

## 🎯 Purpose

In this project, by building **three simple scripts**, you will see with your own
eyes the difference between **synchronous** and **asynchronous** execution, and
understand **why we need a task queue**.

---

## 📚 Related Lesson

This project accompanies the following lesson. **Read the lesson before starting:**

- 🇬🇧 [**Lesson 1 — Why Do We Need a Task Queue?**](/en/01-why-task-queue/README.md)

Persian version of the lesson:

- 🇮🇷 [درس ۱ — چرا به صف تسک نیاز داریم؟](/fa/01-why-task-queue/README.md)

---

## 📁 Project Structure

```
01-why-async/
├── .venv/                  ← virtual environment (you create it)
├── README.md               ← this file (English)
├── README.fa.md            ← Persian version
├── sync_send.py            ← synchronous (slow) version
├── async_send.py           ← threaded (faster) version
└── async_problems.py       ← shows threading problems
```

---

## 🧰 Prerequisites

- **Python 3.10** or higher
- No extra packages needed.
- **No Redis or Celery required** in this project.

---

## 🚀 How to Run

```bash
# 1. Enter the project folder
cd projects/01-why-async

# 2. Create a virtual environment
python -m venv .venv

# 3. Activate it
source .venv/bin/activate    # Linux / macOS
# .venv\Scripts\activate     # Windows (CMD)
# .venv\Scripts\Activate.ps1 # Windows (PowerShell)

# 4. Run the three scripts
python sync_send.py
python async_send.py
python async_problems.py
```

---

## ✅ Success Checklist

Before moving to the next lesson, make sure:

- [ ] `python sync_send.py` → takes ~**10 seconds**.
- [ ] `python async_send.py` → takes ~**2 seconds**.
- [ ] `python async_problems.py` → shows at least one `RuntimeError`.
- [ ] In `async_problems.py`, you **cannot tell** which task succeeded and which failed.

If everything is checked → ✅ **project works** → move to the next lesson.

---

## 🧠 Conclusion

Threads are faster, but:

- ❌ **Not durable** (a crash loses in-flight tasks).
- ❌ **No automatic retry**.
- ❌ **No task state tracking**.
- ❌ **Not distributable** across servers.

So we need a **task queue (Celery)** and **Redis**. In the next lesson (Lesson 2),
we introduce and set up Redis.

---

## ⏭ Next Lesson

Project `02-...` — What is Redis and how can it act as a queue?
