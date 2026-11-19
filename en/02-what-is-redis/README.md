[🇮🇷 فارسی](/fa/02-what-is-redis/README.md)

# Lesson 2 — What Is Redis and How Can It Act as a Queue?

## 🎯 Goal

By the end of this lesson:

- You'll understand **what Redis is** and why it's so famous.
- You'll understand why Redis **is not a database** and how it differs from MySQL or PostgreSQL.
- You'll learn how to **install and run** Redis on your operating system.
- You'll meet the **Queue** concept and the **Producer–Consumer** pattern.
- You'll understand the code of Project 02 **line by line** and be able to rebuild it yourself.

**Prerequisite:** Read this lesson after Lesson 1. If you skipped Lesson 1, go back and finish it first.

---

## 📖 Part 1: What Is Redis?

### A Very Simple Definition

Redis is a **program** that runs on your computer and stores data **in memory (RAM)**.

That's it. Now let's unpack it.

### What Does Redis Actually Do?

Imagine a **whiteboard** in a classroom.

- You write on it with a marker — fast.
- You erase it with an eraser — fast.
- But if the classroom catches fire, the writing is gone.

Redis is exactly like that whiteboard, but **much, much, much** faster. Its speed is measured in **microseconds** (one millionth of a second).

### How Is Redis Different from MySQL or PostgreSQL?

| Feature | MySQL / PostgreSQL | Redis |
|---------|---------------------|-------|
| Where is data stored? | On **disk** (hard drive) | In **RAM** (memory) |
| Read speed | Milliseconds | Microseconds (roughly 100× faster) |
| If the program crashes | Data survives | **Data may be lost** |
| Best for | Permanent data | Temporary, fast data |

**Bottom line:** Redis is not for **permanent, critical** data. It's for **fast, temporary** data.

### Why the Name Redis?

Redis stands for **RE**mote **DI**ctionary **S**erver. It's a giant dictionary you can connect to over the network and store/retrieve values by key.

### Where Is Redis Commonly Used?

Three main uses:

1. **Caching:** store expensive results so we don't recompute them. Example: a product list read 1,000 times per second.
2. **Queue:** long jobs that must be processed one by one. Example: sending 1,000 emails in the background.
3. **Temporary data:** user sessions, tokens, view counters.

**This course focuses on uses 1 and 2.**

---

## 📖 Part 2: Why Do We Need Redis? (Recall from Lesson 1)

In Lesson 1 we saw that threads are faster, but they have problems:

- ❌ If the program crashes, tasks are **lost**.
- ❌ No automatic **retry**.
- ❌ No **state** tracking.
- ❌ Cannot be **distributed** across servers.

Now imagine: what if a **separate program** stored the tasks, and the main program just handed tasks to it and forgot about them?

**That's exactly what Redis does.** Redis is a **separate storage** from the main program. The main program drops tasks into Redis and moves on. Another program (a Worker) picks tasks up from Redis and processes them.

If the main program crashes → tasks stay in Redis.
If a Worker crashes → tasks are still in Redis and another Worker picks them up.

**This means durability.** Something threads couldn't give us.

---

## 🛠️ Part 3: Installing and Running Redis Step by Step

Redis runs **officially** on **Linux** and **macOS**, but **not on Windows**. So Windows users have two options. **Pick only one.**

### 🪟 Option A (recommended for Windows): WSL2 + Ubuntu

WSL stands for **Windows Subsystem for Linux** — a feature that lets Windows run a full Linux **inside** it.

**Advantage:** Redis (and later Docker) run exactly like in production.

#### Step 1: Open PowerShell as Administrator

1. Press the **Windows** key.
2. Type: `PowerShell`.
3. Right-click on **Windows PowerShell**.
4. Choose **Run as administrator**.
5. If Windows asks for confirmation, click **Yes**.

**What you'll see?** A blue (or black) window with a prompt like `PS C:\Windows\system32>`.

#### Step 2: Install WSL

In that PowerShell window, type and press Enter:

```powershell
wsl --install -d Ubuntu
```

**What happens?** Windows starts downloading Ubuntu (~200–300 MB). It takes a few minutes. You'll see messages like `Installing: Ubuntu`.

**If it errors:** `wsl --install` may require a reboot. When finished, it will tell you to **restart your computer**. Do it.

#### Step 3: Open Ubuntu After Restart

After the restart, search for **Ubuntu** in the Start menu and click it.

**What you'll see?** A black window with English text asking you to create a username:

```
Enter new UNIX username:
```

**What to type?** A simple name, lowercase, no spaces. For example `ali` or `student`. Type it and press Enter.

Then it asks for a password:

```
New password:
Retype new password:
```

**Important:** While you type the password, **nothing is shown** on screen (no stars, no dots). That's normal. Type the password and press Enter, then type it again.

If all goes well, you'll see a welcome message and the prompt changes to something like:

```
ali@DESKTOP-ABC123:~$
```

**This means you're inside Linux!** From now on, run Linux commands here.

#### Step 4: Install Redis

Inside that Ubuntu window, type and press Enter:

```bash
sudo apt update
```

**What is this?**
- `sudo` means "run as administrator" (Super User DO).
- `apt` is the package manager in Ubuntu.
- `update` means "refresh the list of available packages".

**What you'll see?** It waits a few seconds and downloads package lists. It may ask for your Ubuntu password — the one you just created.

Then:

```bash
sudo apt install -y redis-server
```

- `install` means install.
- `-y` means "yes" to all prompts (auto-confirm).
- `redis-server` is the package name.

It takes a few seconds. At the end you should see:

```
Setting up redis-server (7:7.0.15-1ubuntu0.24.04.1) ...
```

#### Step 5: Start Redis

```bash
sudo service redis-server start
```

**What you'll see?** Probably nothing. That means success.

#### Step 6: Test

```bash
redis-cli ping
```

**What you should see?**

```
PONG
```

If you see `PONG` → ✅ **Redis is installed and running.** Congratulations!

**If it errors:**

- `redis-cli: command not found` → not installed. Go back to Step 4.
- `Could not connect to Redis at 127.0.0.1:6379: Connection refused` → installed but not running. Go back to Step 5.

**Important:** Every time you reboot your computer, Redis does not auto-start. Run this again:

```bash
sudo service redis-server start
```

---

### 🪟 Option B (simpler for Windows): Memurai

Memurai is a program that **emulates** Redis on Windows. Your Python code does **not change** — the same `redis.Redis()` works.

#### Step 1: Download

1. Open your browser and go to: [https://www.memurai.com/get-memurai](https://www.memurai.com/get-memurai)
2. Click **Download** for **Memurai Developer** (free).
3. The `.msi` file downloads.

#### Step 2: Install

1. Double-click the downloaded `.msi` file.
2. If Windows asks, click **Yes**.
3. In the installer: **Next** → **Next** → **Install** → **Finish**.

**Note:** Memurai installs itself as a Windows service and runs automatically from now on.

#### Step 3: Test

1. Press the **Windows** key.
2. Type: `cmd` and press Enter.
3. In the Command Prompt, type:

```bash
memurai-cli ping
```

**What you should see?**

```
PONG
```

If you see `PONG` → ✅ **Memurai (Redis) is running.**

**If it errors:** search **Services** in Start, open it, find `Memurai`, and make sure it is `Running`. If not, right-click and **Start**.

---

### 🐧 Linux (Ubuntu / Debian)

#### Step 1: Open the Terminal

Press **Ctrl + Alt + T**. A terminal window opens.

#### Step 2: Install

```bash
sudo apt update
sudo apt install -y redis-server
```

#### Step 3: Start and Enable Auto-Start

```bash
sudo systemctl enable --now redis-server
```

- `systemctl` manages services on modern Linux.
- `enable` = auto-start on boot.
- `--now` = start it now too.
- `redis-server` is the service name.

#### Step 4: Test

```bash
redis-cli ping
```

Expect: `PONG`.

---

### 🍎 macOS

#### Step 1: Open Terminal

Press **Cmd + Space**, type `Terminal`, press Enter.

#### Step 2: Install Homebrew (if you don't have it)

Homebrew is a package manager for macOS. If you don't have it:

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

It takes a few minutes and may ask for your Mac password.

#### Step 3: Install Redis

```bash
brew install redis
```

#### Step 4: Start

```bash
brew services start redis
```

#### Step 5: Test

```bash
redis-cli ping
```

Expect: `PONG`.

---

### ✅ Final Check (all OSes)

Before moving on, make sure this returns `PONG`:

```bash
redis-cli ping
```

(On Windows Memurai: `memurai-cli ping`)

**If you don't get `PONG`, do not continue.** Redis must be running for the project to work.

---

## 🧪 Part 4: Project 02 Code — Line by Line

Now that Redis is running, let's go through the code. We'll explain **every line** in detail.

### File `requirements.txt`

```
redis==5.2.1
```

**What is it?** A simple file that lists the Python packages needed by the project.

**Line by line:**

| Line | Meaning |
|------|---------|
| `redis==5.2.1` | Install the `redis` package (the official Redis client for Python) at exactly version `5.2.1`. Double equals means "exactly this version". |

**Why pin the version?** If a new version is released with different behavior, your project might break. With `==`, we always get the version we tested.

**How to install it?**

```bash
pip install -r requirements.txt
```

- `pip` installs Python packages.
- `install` = install.
- `-r` = "read from file" (requirements).
- `requirements.txt` is the file name.

---

### File `check_connection.py`

```python
import redis

def main() -> None:
    """Connect to Redis and verify it's alive."""
    client = redis.Redis(host="localhost", port=6379, decode_responses=True)

    try:
        response = client.ping()
        print(f"Connected to Redis: {response}")
    except redis.ConnectionError as exc:
        print(f"Could not connect to Redis: {exc}")
        print("Make sure Redis is running on localhost:6379.")
        raise SystemExit(1) from exc

if __name__ == "__main__":
    main()
```

**What does this file do?** It connects to Redis and sends a `PING`. If Redis answers, everything is fine. If not, it prints a clear error.

**Line by line:**

| Line | Explanation |
|------|-------------|
| `import redis` | Import the `redis` package. `import` means "bring this package in so I can use it". After this line, we can use `redis.Redis`. |
| `def main() -> None:` | Define a **function** named `main`. `def` = "define". `main` is the name. The empty parentheses mean "no input". `-> None` means "returns nothing". |
| `"""Connect to Redis..."""` | Docstring — a note in triple quotes. Python **does not execute** it. It's for humans. |
| `client = redis.Redis(...)` | Create a **connection object** to Redis, named `client`. From now on, we talk to Redis through `client`. |
| `host="localhost"` | The server address where Redis runs. `localhost` = "this same computer". If Redis were on another server, we'd write its address. |
| `port=6379` | The **port** number. Every program on a computer has a port number (like a door number). Redis uses port `6379` by default. |
| `decode_responses=True` | By default, Redis returns data as **bytes** (like `b'Hello'`). With `True`, we tell the client to automatically convert to **text** (like `'Hello'`). Easier to work with. |
| `try:` | Start a **try/except** block. "Try these steps; if an error occurs, jump to except." |
| `response = client.ping()` | Send the `PING` command to Redis. If Redis is alive, it returns `PONG` (wrapped as `True` by the Python client). The result is stored in the variable `response`. |
| `print(f"Connected to Redis: {response}")` | Print the success message. `f"..."` is an f-string — text with variables embedded. `{response}` is replaced with the value. |
| `except redis.ConnectionError as exc:` | If a **connection** error occurs (e.g., Redis is not running), this block runs. `as exc` = "store the error in `exc` so I can see its message". |
| `print(f"Could not connect to Redis: {exc}")` | Print the error with its details. |
| `print("Make sure Redis is running on localhost:6379.")` | A simple hint to the user. |
| `raise SystemExit(1) from exc` | Exit with code `1` (error). `SystemExit(1)` means "close the program with error code". `from exc` records the original error as the cause. |
| `if __name__ == "__main__":` | A Python standard. "If this file is run **directly** (not imported), execute this block." |
| `main()` | Call the `main` function so it runs. |

**Output:** `Connected to Redis: True`

---

### File `basic_operations.py`

```python
import redis

def main() -> None:
    """Demonstrate the basic Redis operations we'll rely on later."""
    client = redis.Redis(host="localhost", port=6379, decode_responses=True)

    # 1. Simple key-value (String)
    client.set("greeting", "Hello, Redis!")
    print(f"greeting       = {client.get('greeting')}")

    # 2. Atomic counter (INCR)
    client.delete("visits")
    for _ in range(3):
        client.incr("visits")
    print(f"visits         = {client.get('visits')}")

    # 3. Delete a key
    client.delete("greeting")
    print(f"greeting after delete = {client.get('greeting')}")

    # 4. Key with expiry (TTL)
    client.setex("temp_key", 10, "expires_in_10_seconds")
    print(f"temp_key       = {client.get('temp_key')}")
    print(f"temp_key TTL   = {client.ttl('temp_key')} seconds")

if __name__ == "__main__":
    main()
```

**What does this file do?** Shows the five core Redis operations: **SET, GET, INCR, DELETE, EXPIRE**. These are the foundation of everything we build.

**Line by line:**

| Line | Explanation |
|------|-------------|
| `import redis` | Import the `redis` package. (Intentional repeat from the previous file — repetition helps memory.) |
| `def main() -> None:` | Define `main` (no input, no output). |
| `"""Demonstrate..."""` | Docstring. |
| `client = redis.Redis(...)` | Same connection object. `host="localhost"` (this computer), `port=6379` (default port), `decode_responses=True` (convert bytes to text). |
| `# 1. Simple key-value (String)` | Comment. Starts with `#`; Python ignores it. For humans only. |
| `client.set("greeting", "Hello, Redis!")` | Send `SET` to Redis: store key `greeting` with value `Hello, Redis!`. Like writing on a whiteboard. |
| `print(f"greeting = {client.get('greeting')}")` | Send `GET`: fetch the value of `greeting`. Print it. |
| `client.delete("visits")` | Delete key `visits` (if it exists). So each run starts fresh. |
| `for _ in range(3):` | Loop 3 times. `range(3)` produces 0, 1, 2. `_` = "this variable doesn't matter, just loop". |
| `client.incr("visits")` | Send `INCR`: increment the value of `visits` by 1. If the key doesn't exist, starts at 0 and becomes 1. **Atomic** — two concurrent callers won't race. |
| `print(f"visits = {client.get('visits')}")` | Read and print the new value. Should be `3`. |
| `client.delete("greeting")` | Delete key `greeting`. |
| `print(f"greeting after delete = {client.get('greeting')}")` | Try reading a deleted key. Redis returns `None` ("nothing there"). |
| `client.setex("temp_key", 10, "expires_in_10_seconds")` | `SETEX` = SET + EXpire. Store `temp_key` with the value, but **auto-delete after 10 seconds**. This is the foundation of **caching**. |
| `print(f"temp_key = {client.get('temp_key')}")` | Read the key. It's still alive. |
| `print(f"temp_key TTL = {client.ttl('temp_key')} seconds")` | `TTL` = Time To Live — "how many more seconds it stays alive". Returns a number between 0 and 10. |
| `if __name__ == "__main__":` | Run only if executed directly. (Intentional repeat.) |
| `main()` | Call the function. |

---

### File `queue_demo.py`

```python
import redis

QUEUE_NAME = "email_queue"

def main() -> None:
    """Build a queue with Redis, push 5 jobs, then process them all."""
    client = redis.Redis(host="localhost", port=6379, decode_responses=True)

    client.delete(QUEUE_NAME)

    users = ["Ali", "Sara", "Reza", "Maryam", "Hossein"]
    for user in users:
        job = f"send_email:{user}"
        client.lpush(QUEUE_NAME, job)
        print(f"Queued: {job}")

    print(f"\nQueue length: {client.llen(QUEUE_NAME)}")
    print(f"Raw contents: {client.lrange(QUEUE_NAME, 0, -1)}")

    print("\nProcessing...")
    while True:
        job = client.rpop(QUEUE_NAME)
        if job is None:
            print("Queue is empty.")
            break
        print(f"Processing: {job}")

if __name__ == "__main__":
    main()
```

**What does this file do?** Builds a queue inside Redis, pushes 5 jobs, then processes them one by one. This is the **heart** of the project.

**Line by line:**

| Line | Explanation |
|------|-------------|
| `import redis` | Import the package. (Intentional repeat.) |
| `QUEUE_NAME = "email_queue"` | A **constant**. Our queue name is `email_queue`. Constants in Python are **uppercase** by convention. |
| `def main() -> None:` | Main function. (Intentional repeat.) |
| `"""Build a queue..."""` | Docstring. |
| `client = redis.Redis(...)` | Connect to Redis. `host="localhost"` (this computer), `port=6379` (default), `decode_responses=True` (bytes → text). |
| `client.delete(QUEUE_NAME)` | Clear the queue so we start fresh. `delete` removes a key; no error if missing. |
| `users = [...]` | Build a list of 5 users. `[...]` = list. |
| `for user in users:` | Loop over each user. |
| `job = f"send_email:{user}"` | Build the job text with an f-string. E.g., `send_email:Ali`. |
| `client.lpush(QUEUE_NAME, job)` | **LPUSH** = Left PUSH. Push the job to the **left** side of the list. `QUEUE_NAME` is the list key, `job` is the value. |
| `print(f"Queued: {job}")` | Print each queued job. |
| `print(f"\nQueue length: {client.llen(QUEUE_NAME)}")` | `LLEN` = List LENgth. Returns the number of items in the list. `\n` = newline. |
| `print(f"Raw contents: {client.lrange(QUEUE_NAME, 0, -1)}")` | `LRANGE` = List RANGE. Returns items from index `0` to `-1` (the last item). |
| `print("\nProcessing...")` | Print "Processing" header. |
| `while True:` | Infinite loop. Runs until `break`. |
| `job = client.rpop(QUEUE_NAME)` | **RPOP** = Right POP. Pop from the **right** side; removes the item from the list. Returns `None` if empty. |
| `if job is None:` | If empty (no jobs left)... |
| `print("Queue is empty.")` | ...print a message... |
| `break` | ...and break the loop. |
| `print(f"Processing: {job}")` | Otherwise, print the job. |
| `if __name__ == "__main__":` | Direct-run check. (Intentional repeat.) |
| `main()` | Call main. |

**Key insight — why LPUSH + RPOP = FIFO:**

1. `LPUSH A` → list is `[A]` (A from left).
2. `LPUSH B` → `[B, A]` (B from left, A shifted right).
3. `LPUSH C` → `[C, B, A]`.
4. `RPOP` → returns **A**. List becomes `[C, B]`.
5. `RPOP` → **B**. List becomes `[C]`.
6. `RPOP` → **C**. List becomes `[]`.

**Result:** pushed A, B, C → popped A, B, C. **Exactly FIFO.**

---

### File `producer.py`

```python
import sys
import time

import redis

QUEUE_NAME = "email_queue"

def main() -> None:
    """Add jobs to the queue. Optional CLI arg = custom job name."""
    client = redis.Redis(host="localhost", port=6379, decode_responses=True)

    if len(sys.argv) > 1:
        job = " ".join(sys.argv[1:])
        client.lpush(QUEUE_NAME, job)
        print(f"Queued: {job}")
    else:
        for user in ["Ali", "Sara", "Reza", "Maryam", "Hossein"]:
            job = f"send_email:{user}"
            client.lpush(QUEUE_NAME, job)
            print(f"Queued: {job}")
            time.sleep(0.3)

    print(f"Queue length: {client.llen(QUEUE_NAME)}")

if __name__ == "__main__":
    main()
```

**What does this file do?** A **Producer**. Pushes jobs into the queue. Either pushes the 5 default jobs or whatever you pass on the command line.

**Line by line:**

| Line | Explanation |
|------|-------------|
| `import sys` | `sys` is a built-in module for **command-line arguments**. When you run `python producer.py my_task`, `my_task` goes into `sys.argv`. |
| `import time` | For `sleep` (pause). |
| `import redis` | Redis client. (Intentional repeat.) |
| `QUEUE_NAME = "email_queue"` | Same queue name used by the Consumer. |
| `def main() -> None:` | Main function. (Intentional repeat.) |
| `"""Add jobs..."""` | Docstring. |
| `client = redis.Redis(...)` | Connect to Redis. (Intentional repeat.) |
| `if len(sys.argv) > 1:` | `sys.argv` is a list. `sys.argv[0]` is the file name (`producer.py`). If `len > 1`, the user passed extra arguments. |
| `job = " ".join(sys.argv[1:])` | Join all args from index 1 onward with spaces. E.g., `python producer.py send email to ali` → `"send email to ali"`. |
| `client.lpush(QUEUE_NAME, job)` | Push to the left side of the queue. |
| `print(f"Queued: {job}")` | Print confirmation. |
| `else:` | If no CLI arguments, run the default block. |
| `for user in [...]:` | Loop over 5 default users. |
| `job = f"send_email:{user}"` | Build the job text. |
| `client.lpush(QUEUE_NAME, job)` | Push to the queue. |
| `print(f"Queued: {job}")` | Print. |
| `time.sleep(0.3)` | Pause 0.3s. So the Consumer (in another terminal) can visibly process one by one. |
| `print(f"Queue length: {client.llen(QUEUE_NAME)}")` | Print the current queue length. |
| `if __name__ == "__main__":` | (Intentional repeat.) |
| `main()` | Call main. |

---

### File `consumer.py`

```python
import time

import redis

QUEUE_NAME = "email_queue"

def process_job(job: str) -> None:
    """Pretend to do the work."""
    print(f"Processing: {job}")
    time.sleep(1)
    print(f"Done:       {job}")

def main() -> None:
    """Block on BRPOP and process every incoming job."""
    client = redis.Redis(host="localhost", port=6379, decode_responses=True)
    print(f"Consumer listening on '{QUEUE_NAME}' ...")

    while True:
        result = client.brpop(QUEUE_NAME, timeout=5)
        if result is None:
            print("No jobs for 5 seconds. Still listening ...")
            continue
        _, job = result
        process_job(job)

if __name__ == "__main__":
    main()
```

**What does this file do?** A **Consumer**. Watches the queue. Picks up any job that appears and processes it.

**Line by line:**

| Line | Explanation |
|------|-------------|
| `import time` | For `sleep`. |
| `import redis` | Redis client. (Intentional repeat.) |
| `QUEUE_NAME = "email_queue"` | Same name as the Producer's queue. **Must match exactly**, otherwise the Consumer sees a different queue. |
| `def process_job(job: str) -> None:` | A separate function for processing. `job: str` = string input, `-> None` = no output. Separating processing from queue logic keeps the code clean. |
| `"""Pretend to do the work."""` | Docstring. |
| `print(f"Processing: {job}")` | Print start. |
| `time.sleep(1)` | Sleep 1s. Simulates real work (e.g., actual email send). |
| `print(f"Done:       {job}")` | Print finish. |
| `def main() -> None:` | Main function. (Intentional repeat.) |
| `"""Block on BRPOP..."""` | Docstring. |
| `client = redis.Redis(...)` | Connect to Redis. (Intentional repeat.) |
| `print(f"Consumer listening on '{QUEUE_NAME}' ...")` | Print "listening" message. |
| `while True:` | Infinite loop — Consumer stays alive. |
| `result = client.brpop(QUEUE_NAME, timeout=5)` | **BRPOP** = Blocking Right POP. Like `RPOP` but **blocks** if the queue is empty, waiting for a job. `timeout=5` = "wait at most 5 seconds, then return `None`". This is important: `BRPOP` uses **zero CPU** while waiting. |
| `if result is None:` | If 5 seconds passed with nothing... |
| `print("No jobs for 5 seconds. Still listening ...")` | ...print a message... |
| `continue` | ...and go back to the top of the loop (i.e., `BRPOP` again). |
| `_, job = result` | `BRPOP` returns a tuple: `(key, value)`. `_` = "I don't need the key". `job` gets the value. |
| `process_job(job)` | Call the processing function. |
| `if __name__ == "__main__":` | (Intentional repeat.) |
| `main()` | Call main. |

**Important — why `BRPOP` and not `RPOP`?**
With `RPOP`, the Consumer would loop checking "any job? none? any?" — burning CPU. `BRPOP` tells Redis "wake me up when a job arrives" — **zero CPU** while waiting.

---

## 🧠 Part 5: Key Concepts (Repeated for Emphasis)

The most important points of this lesson:

1. **Redis is a program that stores data in RAM.** Fast but temporary.
2. **Redis is not a database.** It doesn't persist to disk. A crash may lose data.
3. **A queue is a waiting line.** Jobs enter on one side and exit on the other.
4. **LPUSH + RPOP = FIFO.** Push left, pop right → first in, first out.
5. **BRPOP is blocking.** Waits for jobs without burning CPU.
6. **Producer–Consumer is the base pattern.** Producer pushes, Consumer pops.
7. **Celery implements exactly this pattern** — with many extras (retry, status, scheduling, ...).

---

## 🔴 Part 6: What This Project Does NOT Solve

You have a working queue! But watch what happens when the real world gets messy:

| Real-world problem | This project |
|--------------------|--------------|
| Consumer crashes mid-job | ❌ The job is lost forever |
| A job fails | ❌ No automatic retry |
| You want 10 parallel consumers | ❌ You must open 10 terminals manually |
| You want each job's state | ❌ Not tracked at all |
| You want a scheduled job at 2 AM | ❌ No scheduler |
| You want "urgent" jobs on a fast queue | ❌ Build it yourself |
| You want to see and retry failed jobs | ❌ Build it yourself |

Each of these ❌ is solved by **Celery**. We start in Lesson 3.

---

## ⏭ Next Lesson

**Lesson 3 — Setting Up Celery in a Django Project**

File: `en/03-celery-setup-in-django/README.md`

We take everything you learned and let **Celery** handle the hard parts.

**Before next lesson:** try rebuilding `projects/02-what-is-redis` from scratch and type the code yourself (do not copy-paste). Repetition helps concepts stick.
