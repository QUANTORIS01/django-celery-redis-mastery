[🇮🇷 فارسی](/fa/01-why-task-queue/README.md)

# Lesson 1 — Why Do We Need a Task Queue?

## 🎯 Goal

By the end of this lesson, you will:

- Understand why some tasks should not run inside an HTTP response.
- See with your own eyes how slow synchronous execution is.
- Speed it up with threads.
- Understand why even threads are not enough, and why we need a task queue.

**You do not need Redis or Celery in this lesson.**
We deliberately want you to feel the pain first, then meet the cure.

---

## 📖 Part 1: Sync vs. Async Concepts

### Key Terms

**1. Synchronous Execution**
The program runs tasks **one by one**. It cannot move on until the current task finishes. Like a bakery queue where each person waits for their turn.

**2. Asynchronous Execution**
The program runs tasks **in parallel or in the background**. While a heavy task runs, the program continues handling other work. Like a restaurant: the waiter takes the order, the chef cooks in the kitchen, and the waiter can serve the next customer.

**3. Blocking**
When a piece of code **locks** the rest of the program until it finishes. `time.sleep(2)` is a simple example: the program stops for 2 seconds.

**4. Thread**
A separate execution path inside the same program. Think of a Thread as another worker who can work alongside the others. Threads **share memory**, which makes them tricky.

**5. Task Queue**
A system that puts jobs into a queue, and Workers pick them up one by one and execute them. This happens **outside the main program**, so the main program stays fast.

---

### The Problem

Imagine a signup form. After the user submits it, you must send a welcome email. Sending takes ~2 seconds.

If your view does this:

```python
def register(request):
    user = User.objects.create(...)
    send_email(user.email)   # ← waits 2 seconds
    return redirect("success")
```

the user waits 2 seconds before seeing the success page. With 1,000 concurrent signups, the server slows down badly.

This is **blocking (synchronous) execution**.

**The solution:** move email sending outside the HTTP response. The user sees the success page immediately; the email is sent **in the background**.

Let's see it in practice.

---

## 🧪 Part 2: Hands-On Project

### Step 1: Project Folder and Virtual Environment

**What is a Virtual Environment?**
A separate "box" where you install Python packages. Each project gets its own box. This way, project A's packages do not clash with project B's. Without venv, two projects needing different versions of the same package will break.

```bash
cd projects/01-why-async
python -m venv .venv
source .venv/bin/activate        # Linux / macOS
# .venv\Scripts\activate         # Windows (CMD)
# .venv\Scripts\Activate.ps1     # Windows (PowerShell)
```

**Line by line:**

- `python -m venv .venv` creates a hidden folder `.venv` with its own Python.
- `source .venv/bin/activate` **activates** it. From now on, `pip install` goes into `.venv`, not your global Python.

---

### Step 2: `sync_send.py` — Synchronous Version

```python
import time

def send_email(user: str) -> None:
    """Simulate sending an email that takes 2 seconds."""
    print(f"Sending email to {user} ...")
    time.sleep(2)  # Replace with real SMTP call
    print(f"Email to {user} sent.")

def main() -> None:
    users = ["Ali", "Sara", "Reza", "Maryam", "Hossein"]
    start = time.perf_counter()
    for user in users:
        send_email(user)  # Program waits here each iteration
    elapsed = time.perf_counter() - start
    print(f"\nTotal time: {elapsed:.2f} seconds")

if __name__ == "__main__":
    main()
```

**Line by line:**

| Line | Purpose |
|------|---------|
| `import time` | Import the time module so we can sleep and measure. |
| `def send_email(user: str) -> None:` | Define a function taking a username; returns nothing (`-> None`). |
| `"""Simulate ..."""` | Docstring — a human-readable note that is not executed. |
| `print(f"Sending email to {user} ...")` | Print the start message. `f"..."` is an f-string that injects variables into text. |
| `time.sleep(2)` | **Pause** the program for 2 seconds. Simulates the real email send. |
| `print(f"Email to {user} sent.")` | Print the success message. |
| `def main() -> None:` | Define the main entry function. Keeping the main logic in `main` is a good habit. |
| `users = [...]` | Build the list of 5 users. |
| `start = time.perf_counter()` | Record the start time using Python's most precise timer. |
| `for user in users:` | A loop over each user. |
| `send_email(user)` | Call the function. Because it is synchronous, **the program waits 2 seconds here** before the next iteration. |
| `elapsed = time.perf_counter() - start` | Compute the time difference. |
| `print(f"\nTotal time: {elapsed:.2f} seconds")` | Print with 2 decimals. `:.2f` means "two digits after the dot". |
| `if __name__ == "__main__":` | Standard Python idiom so `main()` runs only when the file is executed directly, not when imported. |

**Result:** ~**10 seconds** (5 × 2 seconds).

---

### Step 3: `async_send.py` — Threaded Version

```python
import threading
import time

def send_email(user: str) -> None:
    print(f"Sending email to {user} ...")
    time.sleep(2)
    print(f"Email to {user} sent.")

def main() -> None:
    users = ["Ali", "Sara", "Reza", "Maryam", "Hossein"]
    start = time.perf_counter()

    threads = [threading.Thread(target=send_email, args=(u,)) for u in users]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    elapsed = time.perf_counter() - start
    print(f"\nTotal time: {elapsed:.2f} seconds")

if __name__ == "__main__":
    main()
```

**Line by line:**

| Line | Purpose |
|------|---------|
| `import threading` | Import Python's threading module. |
| `threading.Thread(target=send_email, args=(u,))` | Create a Thread that will run `send_email` with argument `u`. `(u,)` is a **one-item tuple** — the trailing comma is required. |
| `for u in users` | Build one Thread per user (list comprehension). Note: this **creates** the threads, it does not start them. |
| `t.start()` | **Start** the Thread. From now on, it runs concurrently. |
| `t.join()` | Make the main program **wait** for the Thread to finish. Needed to measure total time accurately. |

**Result:** ~**2 seconds**.

---

### Step 4: `async_problems.py` — Exposing Thread Problems

```python
import threading
import time
import random

def send_email(user: str) -> None:
    print(f"Sending email to {user}")
    time.sleep(random.uniform(0.5, 1.5))
    if random.random() < 0.3:
        raise RuntimeError(f"SMTP down for {user}")
    print(f"Email to {user} sent successfully")

def main() -> None:
    users = [f"user{i}" for i in range(10)]
    for u in users:
        threading.Thread(target=send_email, args=(u,)).start()

if __name__ == "__main__":
    main()
```

**Line by line:**

| Line | Purpose |
|------|---------|
| `import random` | Needed to simulate random delays and random failures. |
| `random.uniform(0.5, 1.5)` | Returns a random float between 0.5 and 1.5 — simulates variable SMTP delay. |
| `random.random() < 0.3` | True ~30% of the time → simulate a random failure. |
| `raise RuntimeError(...)` | Raise an error. **Important:** it happens inside a Thread, and the main program never hears about it. |
| `[f"user{i}" for i in range(10)]` | List comprehension → `user0` … `user9`. |
| `Thread(...).start()` | Create a Thread and start it immediately (we don't keep a reference). |
| **⚠️ Note** | No `join()`. The main program may exit before threads finish. |

**Result:** you will see several `RuntimeError` lines, some tasks lost silently, and no state tracking whatsoever.

---

### Step 5: Confirm Success

- [ ] `python sync_send.py` → ~10 seconds
- [ ] `python async_send.py` → ~2 seconds
- [ ] `python async_problems.py` → at least one `RuntimeError`
- [ ] In `async_problems.py` you cannot tell which task succeeded

If all checked → ✅ **project works** → time to wrap up.

---

## 🧠 Part 3: Conclusion

| Concept | Key takeaway |
|---------|--------------|
| **Sync** | Slow, user waits, bad UX |
| **Threads** | Faster, but not durable, no retry, no tracking |
| **Task Queue** | The professional answer: durable, trackable, scalable, distributed |

**Threads have these problems:**

- ❌ If the program crashes, in-flight tasks are **lost**.
- ❌ Errors inside Threads go silent.
- ❌ No automatic retry.
- ❌ No task state tracking (success/failure/running).
- ❌ Cannot be distributed across servers.

We need a system that **solves all of the above**.
It is called **Celery**, and its best friend is **Redis**.

---

## ⏭ Next Lesson

**Lesson 2 — What is Redis and how can it act as a queue?**

What is Redis? Why can it act as a queue? And how do we work with it in Python?

**Before next lesson:** try rebuilding `projects/01-why-async` from scratch and type the code yourself (do not copy-paste). This makes the concepts stick.
