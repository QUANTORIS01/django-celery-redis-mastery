[🇮🇷 فارسی](/fa/03-celery-setup-in-django/README.md)

# Lesson 3 — Setting Up Celery in a Django Project

## 🎯 Goal

By the end of this lesson:

- You will understand exactly what **Celery** is and how it talks to Django and Redis.
- You'll meet the **four core components** of Celery: Producer, Broker, Worker, Result Backend.
- You'll understand why we need a Broker (Redis) and a Result Backend.
- You'll learn step by step how to set up Celery in a Django project.
- You'll understand the code of Project 03 **line by line**.
- You'll understand why Windows users must use `--pool=solo`.

**Prerequisite:** You must have completed Lesson 1 (why task queues) and Lesson 2 (what Redis is), and built their projects.

---

## 📖 Part 1: What Exactly Is Celery?

### A Very Simple Definition

**Celery is a Python library that lets your app hand off work to a separate process.**

That's it. Let's unpack it.

### How Celery Differs from Threads (Recall from Lesson 1)

In Lesson 1 we saw that `threading` isn't good enough, because:

- ❌ Threads run on your own computer. A crash loses them.
- ❌ No automatic retry.
- ❌ No state tracking.
- ❌ No distribution across servers.

**Celery is the opposite:**

- ✅ Tasks are sent to a **separate Broker** (Redis). A crash doesn't lose them.
- ✅ Automatic retry.
- ✅ Tracks every task's state.
- ✅ Can be spread across multiple servers.

### The Four Core Components

Celery is made of four parts. We'll repeat these many times to help you remember:

**1. Producer**
The code that "produces" a task and sends it to the queue. In our project, the `signup` view is the Producer. When `.delay()` is called, the Producer starts working.

**2. Broker**
The place where tasks are stored until a Worker picks them up. In our project, **Redis** is the Broker. It's like a mailbox: the Producer drops a letter, the Worker picks it up.

**3. Worker**
A separate process that constantly watches the Broker. Whenever a task arrives, it grabs it and executes it. In our project, `celery -A config worker` starts a Worker.

**4. Result Backend**
Where each task's result (success/failure + return value) is stored. In our project, **Redis database 1** is the Result Backend. (Notice: same Redis server, but **database 1**, not 0.)

### Task Flow Diagram

```
┌──────────────────┐
│  Django View     │  ← Producer
│  signup()        │
│    .delay(...)   │
└────────┬─────────┘
         │
         │ 1. Task is packaged and sent to the Broker
         ▼
┌──────────────────┐
│  Redis DB 0      │  ← Broker
│  (task queue)    │
└────────┬─────────┘
         │
         │ 2. Worker grabs the task
         ▼
┌──────────────────┐
│  Celery Worker   │  ← Worker
│  send_welcome_   │
│  email(...)      │
└────────┬─────────┘
         │
         │ 3. Result is stored in the Result Backend
         ▼
┌──────────────────┐
│  Redis DB 1      │  ← Result Backend
│  (task results)  │
└──────────────────┘

Key point: the Django view returns immediately after step 1.
Steps 2 and 3 happen in the background, and the view never waits.
```

### The Restaurant Analogy

A simple analogy that makes everything click:

| In a restaurant | In our project |
|-----------------|----------------|
| Customer places an order | User submits the signup form |
| Waiter takes order to the kitchen | The `signup` view calls `.delay()` |
| The kitchen window where orders sit | Redis (Broker) holds tasks |
| The chef who cooks each order | Celery Worker executes tasks |
| The notepad tracking order status | Redis DB 1 (Result Backend) |

**Key point:** the waiter returns immediately after handing off the order and moves to the next table. They **do not wait** for the food to cook. Exactly what `signup` does: it hands off the task and **returns immediately**.

---

## 📖 Part 2: Why Is Redis Both Broker and Result Backend?

Redis has 16 internal databases, **DB 0** through **DB 15**. They're completely separate (like 16 labeled drawers). We use two of them:

| DB | Purpose | URL |
|----|---------|-----|
| **DB 0** | Task queue (Broker) | `redis://localhost:6379/0` |
| **DB 1** | Task results (Result Backend) | `redis://localhost:6379/1` |

**Why separate?**

1. **Clarity:** queue data doesn't mix with result data.
2. **Cleanup:** you can wipe old results without touching the queue.
3. **Security:** you could restrict a Worker to only DB 0 if needed.

---

## 📖 Part 3: Why Does Celery Need So Many Parts?

Many people ask: "If it's just a queue, why so much complexity?" The answer:

| Part | Why it's necessary |
|------|--------------------|
| **Broker** | Without it, where would tasks live? In the app's memory? A crash kills them. Redis ensures tasks survive until executed. |
| **Separate Worker** | If tasks ran inside Django, each task would block the CPU and slow down users. A separate Worker means parallel execution, no HTTP latency. |
| **Result Backend** | Without it, how would you know if a task succeeded? How would you read the return value? |
| **Serializer** | The Broker uses the network. Networks only accept bytes. Tasks must be serialized to JSON and deserialized in the Worker. |

Each of the four parts has a clear job. None is optional.

---

## 🧰 Part 4: Prerequisite — Redis Must Be Running

Before anything else, verify Redis is running. Open a terminal:

```bash
redis-cli ping
```

**What you should see?**

```
PONG
```

**If it errors:**

- `Could not connect to Redis at 127.0.0.1:6379: Connection refused` → Redis is not running. Restart it per Lesson 2:
  - Windows (WSL): `sudo service redis-server start`
  - Windows (Memurai): Start → Services → Memurai → Start
  - Linux: `sudo systemctl start redis-server`
  - macOS: `brew services start redis`

**Without Redis, nothing in this lesson works. Take this step seriously.**

---

## 🛠️ Part 5: Building the Project, Step by Step

### Step 1: Project Folder and Virtual Environment

```powershell
mkdir projects\03-async-welcome-email
cd projects\03-async-welcome-email
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `mkdir projects\03-async-welcome-email` | `mkdir` = "make directory". Creates the project 03 folder. |
| `cd projects\03-async-welcome-email` | `cd` = "change directory". Enters the new folder. |
| `python -m venv .venv` | Creates a **virtual environment** named `.venv` — an isolated folder where Python packages are installed, without touching the system Python. |
| `.venv\Scripts\Activate.ps1` | **Activates** the virtual environment. From now on, any `pip install` goes into `.venv`, not the global Python. |

**What you'll see:** `(.venv)` appears at the start of your prompt. That means the env is active.

**If you get an Execution Policy error:** run this in PowerShell:

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

Type `Y` and press Enter. Then re-run `Activate.ps1`.

---

### Step 2: Install Dependencies

**First, create a `requirements.txt`** with this content:

```text
Django==5.0.6
celery==5.4.0
redis>=6.1.0
packaging==24.2
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `Django==5.0.6` | The Django web framework, version 5.0.6. `==` means **exactly** this version. |
| `celery==5.4.0` | The Celery task-queue library, version 5.4.0. |
| `redis>=6.1.0` | The official Redis client for Python. `>=` means **at least** 6.1.0. Why? Celery (specifically `kombu`, its transport library) requires redis-py 6.1.0+. Older versions throw `VersionMismatch`. |
| `packaging==24.2` | A small helper used by Celery to compare versions. Without it, Celery may fail to start in some environments. |

Now install:

```powershell
pip install -r requirements.txt
```

**Line by line:**

| Part | Explanation |
|------|-------------|
| `pip` | Python's package installer. |
| `install` | Install. |
| `-r` | "Read from file". |
| `requirements.txt` | The file listing all packages. |

**What you'll see:** messages ending with `Successfully installed Django-5.0.6 celery-5.4.0 ...`. That means it worked.

---

### Step 3: Create the Django Project and the `accounts` App

```powershell
django-admin startproject config .
python manage.py startapp accounts
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `django-admin startproject config .` | Creates a **Django project** named `config`. The trailing dot (`.`) means "create it in the current directory". Without the dot, Django would nest a `config/config/` folder. |
| `python manage.py startapp accounts` | Creates a **Django app** named `accounts`. An app is a section of a project (e.g., signup, blog, shop). |

**Final folder structure:**

```
03-async-welcome-email/
├── .venv/
├── requirements.txt
├── manage.py
├── config/
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── accounts/
    ├── __init__.py
    ├── admin.py
    ├── apps.py
    ├── models.py
    ├── tests.py
    └── views.py
```

Now we'll create a few new files and edit a few existing ones.

---

## 💻 Part 6: Code, Line by Line

### File 1: `config/celery.py` (new)

Create this file next to `settings.py` (i.e., inside `config/`):

```python
import os
from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

app = Celery("config")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

app.conf.broker_connection_retry_on_startup = True
```

**What does this file do?**
Defines **the brain of Celery** for this project. Every Django project that uses Celery **must** have exactly one `celery.py`.

**Line by line:**

| Line | Explanation |
|------|-------------|
| `import os` | Import the `os` module. `os` = "Operating System". We only use `os.environ.setdefault` to work with environment variables. |
| `from celery import Celery` | Import only the `Celery` class from the `celery` package. `from X import Y` = "from package X, bring item Y". `Celery` is the heart of our system. |
| `os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")` | **This line is critical.** Tells Python: "If nobody already said where the Django settings are, use `config.settings`." Why needed? Because Celery starts **before** Django and needs to know where settings live. `setdefault` = "if already set, leave it; if not, set this value". |
| `app = Celery("config")` | Create an **instance** of `Celery` named `app`. `"config"` is an optional name (usually the project folder name). From now on, anywhere Celery is needed, we use this `app`. |
| `app.config_from_object("django.conf:settings", namespace="CELERY")` | Tell Celery: "Read your config from Django's settings (`django.conf:settings`), but only keys starting with `CELERY_`." `namespace="CELERY"` enforces that filter. So `CELERY_BROKER_URL = "..."` is picked up; `MY_CUSTOM_VAR = "..."` is ignored. |
| `app.autodiscover_tasks()` | Tell Celery: "Scan all installed Django apps (like `accounts`), find `tasks.py`, and register the tasks inside." **Without this line**, Celery won't recognize your tasks, and the Worker can't execute them. |
| `app.conf.broker_connection_retry_on_startup = True` | Silences the `CPendingDeprecationWarning` we saw with Celery 5.4. Meaning: "If the Worker can't reach the Broker at startup, retry instead of crashing." Essential in production. |

---

### File 2: `config/__init__.py` (edit existing)

Open this file (it may be empty or have only a comment) and replace **everything** with:

```python
from .celery import app as celery_app

__all__ = ("celery_app",)
```

**What does this file do?**
Makes Celery load **the moment Django starts**. Without it, Celery never connects to Django and tasks never execute.

**Line by line:**

| Line | Explanation |
|------|-------------|
| `from .celery import app as celery_app` | From `celery.py` in the same folder, import `app` and rename it `celery_app`. `from .celery` = "from `celery.py` in the current package" (the dot means "here"). `as celery_app` = "rename it". |
| `__all__ = ("celery_app",)` | A **standard Python variable** named `__all__`. It says: "When someone does `import *` on this module, only import these names." This ensures Django executes this file **as the very first thing** at startup, so Celery loads. **Without this line, Celery never loads, and the Worker never sees the tasks.** |

**Why is this file critical?**
Django treats `config/` as the "settings package". When Django starts, **before anything else**, it runs `config/__init__.py`. We exploit this moment to load Celery. Result: as soon as Django is up, Celery is up.

---

### File 3: `config/settings.py` (edit existing)

Open this file. Two changes:

**Change 1:** In `INSTALLED_APPS`, add the `accounts` app:

```python
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "accounts",   # ← add this line
]
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `"accounts",` | Add the `accounts` app to installed apps. Without it, Django doesn't know the app, doesn't build its models, and Celery can't find `accounts/tasks.py`. |

**Change 2:** At the **end** of `settings.py`, append:

```python
# ===== Celery Configuration =====
CELERY_BROKER_URL = "redis://localhost:6379/0"
CELERY_RESULT_BACKEND = "redis://localhost:6379/1"
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = "Asia/Tehran"
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True

# ===== Email Configuration (development) =====
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `CELERY_BROKER_URL = "redis://localhost:6379/0"` | The **Broker** URL. `redis://` = protocol (use Redis). `localhost` = this computer. `6379` = Redis default port. `/0` = **DB 0**. Task queue lives here. |
| `CELERY_RESULT_BACKEND = "redis://localhost:6379/1"` | The **Result Backend** URL. Almost identical, but `/1` = **DB 1**. Task results are stored here. **Separate from the queue** so they don't mix. |
| `CELERY_ACCEPT_CONTENT = ["json"]` | Celery only accepts **JSON**. JSON is a simple, safe text format. This prevents security issues (unlike pickle, which is dangerous in Python). |
| `CELERY_TASK_SERIALIZER = "json"` | Task messages (sent to the queue) are packed as JSON. |
| `CELERY_RESULT_SERIALIZER = "json"` | Task results (stored in the backend) are packed as JSON. |
| `CELERY_TIMEZONE = "Asia/Tehran"` | Celery's timezone. Important for scheduled tasks (Lesson 7). |
| `CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True` | If the Worker can't reach the Broker at startup, retry instead of crashing. |
| `EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"` | Tell Django: "Print emails to the **console** (terminal) instead of sending real ones." Perfect for development. In production, this gets replaced with real SMTP. |

---

### File 4: `accounts/tasks.py` (new)

Create inside `accounts/`:

```python
from celery import shared_task
from django.core.mail import send_mail


@shared_task
def send_welcome_email(user_email: str) -> str:
    """Send a welcome email to a newly registered user."""
    subject = "Welcome to Our Platform!"
    message = f"Hi {user_email}, thanks for joining us!"
    from_email = "noreply@example.com"

    send_mail(
        subject=subject,
        message=message,
        from_email=from_email,
        recipient_list=[user_email],
        fail_silently=False,
    )

    return f"Welcome email sent to {user_email}"
```

**What does this file do?**
Defines **one Celery task** called `send_welcome_email`. When the Worker picks it up, it sends a welcome email.

**Line by line:**

| Line | Explanation |
|------|-------------|
| `from celery import shared_task` | `shared_task` is a **decorator**. A decorator = "take a function and change its behavior". `shared_task` turns a plain Python function into a Celery task. "shared" means the task is usable by any Celery instance (any Worker). |
| `from django.core.mail import send_mail` | Import Django's `send_mail` function. It handles the actual sending, reading config from `settings.py`. |
| `@shared_task` | **The most important line in this file.** Written above the function. It tells Celery: "The function below is a task. Register it and make it queueable." **Without this decorator**, `send_welcome_email` is just a normal Python function Celery doesn't know about. |
| `def send_welcome_email(user_email: str) -> str:` | Define the task. `user_email: str` = "input is a string (email address)". `-> str` = "returns a string". |
| `"""Send a welcome email..."""` | **Docstring** — a text in triple quotes. Python **does not execute it**; it's for humans. |
| `subject = "Welcome to Our Platform!"` | Email subject. |
| `message = f"Hi {user_email}, thanks for joining us!"` | Email body. `f"..."` is an **f-string** — a string with variables. `{user_email}` is replaced with the actual value. E.g., if `user_email = "ali@example.com"`, result is `"Hi ali@example.com, thanks for joining us!"`. |
| `from_email = "noreply@example.com"` | Sender. In dev, doesn't matter if real. |
| `send_mail(` | Call Django's `send_mail` function. Parentheses opened for arguments. |
| `subject=subject,` | Subject parameter. |
| `message=message,` | Body parameter. |
| `from_email=from_email,` | Sender parameter. |
| `recipient_list=[user_email],` | Recipient list. One person, so a one-item list (`[user_email]`). |
| `fail_silently=False,` | **Important line.** `fail_silently=False` = "if sending fails, raise the error." Why important? Because Celery uses that error to know the task **failed** and can retry (Lesson 4). With `True`, failures are silent, and Celery wrongly thinks the task succeeded. |
| `)` | Close paren. All args given. |
| `return f"Welcome email sent to {user_email}"` | Return a success message. Celery stores this in the **Result Backend** for later inspection. |

---

### File 5: `accounts/views.py` (edit existing)

Open this file and replace **everything** with:

```python
from django.shortcuts import render, redirect
from django.contrib.auth.models import User

from .tasks import send_welcome_email


def signup(request):
    if request.method == "POST":
        email = request.POST.get("email", "").strip()

        if not email:
            return render(request, "accounts/signup.html", {
                "error": "Email is required."
            })

        if User.objects.filter(username=email).exists():
            return render(request, "accounts/signup.html", {
                "error": "This email is already registered. Please use another one."
            })

        user = User.objects.create_user(
            username=email,
            email=email,
            password="temporary-password",
        )

        send_welcome_email.delay(user.email)

        return redirect("signup_success")

    return render(request, "accounts/signup.html")


def signup_success(request):
    return render(request, "accounts/success.html")
```

**What does this file do?**
Defines two views: one for signup, one for the success page. A view = "a function that responds to an HTTP request".

**Line by line:**

| Line | Explanation |
|------|-------------|
| `from django.shortcuts import render, redirect` | `render` **displays an HTML template**; `redirect` **moves the user to another URL**. |
| `from django.contrib.auth.models import User` | Import Django's built-in `User` model — a database table holding user records. |
| `from .tasks import send_welcome_email` | Import the task from `tasks.py` in the same folder. |
| `def signup(request):` | Define the `signup` view. `request` holds HTTP request info (user, URL, GET/POST, etc.). |
| `if request.method == "POST":` | If the user **submitted the form** (POST), run this block. If they just opened the page (GET), skip it. |
| `email = request.POST.get("email", "").strip()` | Read the `email` field. `get("email", "")` = "give the value, or empty string if missing". `.strip()` trims whitespace. E.g., `"  ali@test.com  "` → `"ali@test.com"`. |
| `if not email:` | If email is empty... |
| `return render(request, "accounts/signup.html", {"error": "Email is required."})` | ...re-render the form with an error dict. The template shows the error. |
| `if User.objects.filter(username=email).exists():` | **Duplicate check.** Filter users whose `username` equals `email`. `.exists()` returns `True/False`. **Why?** Django's `username` field is **unique**. Without this check, a second signup with the same email throws `IntegrityError`, causing a 500 error page — terrible UX. |
| `return render(request, "accounts/signup.html", {"error": "..."})` | If duplicate, re-render form with error. `return` stops further code. |
| `user = User.objects.create_user(` | Start creating a new user. `create_user` hashes the password (stores a secure hash, not the raw string). |
| `username=email,` | Username = email. |
| `email=email,` | Email = email. |
| `password="temporary-password",` | Temporary password. In a real app, taken from the user. |
| `)` | Close paren. User created and saved. |
| `send_welcome_email.delay(user.email)` | **The most important line.** `.delay()` sends the task to the queue and **returns immediately**. It builds a JSON message, pushes it to Redis DB 0, and returns — **without waiting**. The Worker picks it up and executes in the background. **The view never waits for the email.** |
| `return redirect("signup_success")` | Redirect to the success page. `"signup_success"` is a URL name (defined in `urls.py`). |
| `return render(request, "accounts/signup.html")` | On GET, render the empty form. |
| `def signup_success(request):` | Success view. |
| `return render(request, "accounts/success.html")` | Render the success page. |

---

### File 6: `accounts/urls.py` (new)

Create inside `accounts/`:

```python
from django.urls import path
from . import views

urlpatterns = [
    path("signup/", views.signup, name="signup"),
    path("signup/success/", views.signup_success, name="signup_success"),
]
```

**What does this file do?**
Wires URLs to views for the `accounts` app.

**Line by line:**

| Line | Explanation |
|------|-------------|
| `from django.urls import path` | Import `path` — connects a URL to a view. |
| `from . import views` | Import the `views` module (same folder). |
| `urlpatterns = [` | A list named `urlpatterns`. **The name matters.** Django looks for exactly this list. |
| `path("signup/", views.signup, name="signup"),` | Connect `/accounts/signup/` to the `signup` view. `name="signup"` is the internal name (used in `redirect("signup")`). |
| `path("signup/success/", views.signup_success, name="signup_success"),` | Connect `/accounts/signup/success/` to the `signup_success` view. |
| `]` | Close the list. |

---

### File 7: `config/urls.py` (edit existing)

Open this file and replace its contents with:

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),
]
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `from django.contrib import admin` | Import Django's admin panel. |
| `from django.urls import path, include` | `path` for routes; `include` to "pull in" another app's URLs. |
| `path("admin/", admin.site.urls),` | Connect `/admin/` to the admin panel. |
| `path("accounts/", include("accounts.urls")),` | **Key line.** Any URL starting with `accounts/` is forwarded to `accounts/urls.py`. Result: our app's URLs are available under `/accounts/`, e.g., `/accounts/signup/`. |

---

### File 8: `templates/accounts/signup.html` (new)

First create the folders. From the project root:

```powershell
mkdir templates
mkdir templates\accounts
```

Then create `templates/accounts/signup.html`:

```html
<!DOCTYPE html>
<html>
<head><title>Sign Up</title></head>
<body>
  <h1>Create an Account</h1>

  {% if error %}
    <p style="color: red;">{{ error }}</p>
  {% endif %}

  <form method="post">
    {% csrf_token %}
    <label>Email: <input type="email" name="email" required></label>
    <button type="submit">Sign Up</button>
  </form>
</body>
</html>
```

**Line by line:**

| Line | Explanation |
|------|-------------|
| `<!DOCTYPE html>` | Tells the browser: "This is HTML5." |
| `<html>` | Root of the HTML document. |
| `<head><title>Sign Up</title></head>` | The "head" section. `<title>` sets the browser tab text. |
| `<body>` | The "body". Everything visible goes here. |
| `<h1>Create an Account</h1>` | A large heading. |
| `{% if error %}` | A **Django template tag.** If `error` was passed and isn't empty, run the block below. |
| `<p style="color: red;">{{ error }}</p>` | Paragraph. `style` makes text red. `{{ error }}` prints the variable's value. |
| `{% endif %}` | End `if` block. |
| `<form method="post">` | A form submitted via POST. |
| `{% csrf_token %}` | **CSRF security token.** Without it, Django rejects the POST (to prevent CSRF attacks). Generates a hidden input Django verifies. |
| `<label>Email: <input type="email" name="email" required></label>` | An email input. `name="email"` = the value arrives at the view under key `"email"`. `required` = must be filled. |
| `<button type="submit">Sign Up</button>` | Submit button. |
| `</form>` | End form. |
| `</body>` | End body. |
| `</html>` | End document. |

---

### File 9: `templates/accounts/success.html` (new)

```html
<!DOCTYPE html>
<html>
<head><title>Success</title></head>
<body>
  <h1>Welcome!</h1>
  <p>Your account was created. Check your email shortly.</p>
</body>
</html>
```

**Line by line:** A simple success page. Same structure as `signup.html`, but no form and no Django tags.

---

## 🚀 Part 7: Running the Project

### Step 1: Run Migrations

```powershell
python manage.py migrate
```

**Line by line:**

| Part | Explanation |
|------|-------------|
| `python manage.py migrate` | Django runs all **migrations** — building database tables from models. Creates `User` and other built-in tables. |

**What you'll see:** messages like `Applying auth.0001_initial... OK`. That means tables are built.

---

### Step 2: Run Django Server (Terminal 1)

```powershell
python manage.py runserver
```

**What you'll see:**

```
Starting development server at http://127.0.0.1:8000/
Quit the server with CTRL-BREAK.
```

The server is up at `http://127.0.0.1:8000/`. **Leave this terminal open.**

---

### Step 3: Run the Celery Worker (Terminal 2)

Open a **new terminal** (`Ctrl + Shift + N` in PowerShell). In it:

```powershell
cd projects\03-async-welcome-email
.venv\Scripts\Activate.ps1
celery -A config worker --loglevel=info --pool=solo
```

**Line by line:**

| Part | Explanation |
|------|-------------|
| `cd projects\03-async-welcome-email` | Enter the project folder. |
| `.venv\Scripts\Activate.ps1` | Activate the virtual environment. **Required**, otherwise `celery` isn't found. |
| `celery` | The Celery CLI. |
| `-A config` | `-A` = "app". Tells Celery: "Find `app` in the `config` module" (i.e., load `config/celery.py`). |
| `worker` | Sub-command: "start a worker". |
| `--loglevel=info` | Set log level to `info` — show all important messages. |
| `--pool=solo` | **Windows only.** Explained below. |

**What you'll see:** after a few seconds, a list of discovered tasks:

```
[tasks]
  . accounts.tasks.send_welcome_email
```

**What this means:** Celery scanned installed apps, found `accounts/tasks.py`, and registered `send_welcome_email`. **Everything is wired correctly.**

---

### ⚠️ Why `--pool=solo` on Windows?

Celery on Windows has a **known bug:** the default `prefork` pool (multiple parallel processes) **receives tasks but never executes them**. In the log, you only see:

```
[INFO/MainProcess] Task accounts.tasks.send_welcome_email[...] received
```

...and never `succeeded` or the email body.

| Pool | Platform | Behavior |
|------|----------|----------|
| `prefork` (default) | Linux / macOS | ✅ Works perfectly |
| `prefork` | **Windows** | ❌ Tasks hang at `received` |
| `solo` | Any | ✅ Works (slower on Linux) |
| `solo` | **Windows** | ✅ **Required** |

**So on Windows, always add `--pool=solo`.**

**On Linux/macOS**, `--pool=solo` also works but is slower. Use `prefork` (no flag) there.

---

## ✅ Part 8: Full Test

### Test 1: Worker is up

In the Worker terminal you should see:

```
. accounts.tasks.send_welcome_email
```

### Test 2: Signup with a fresh email

1. Open `http://127.0.0.1:8000/accounts/signup/`
2. Enter a fresh email (e.g., `test1@example.com`)
3. Click **Sign Up**

**Expected:** immediate redirect to `/accounts/signup/success/`. **No waiting.**

### Test 3: Worker terminal messages

Back in the Worker terminal, you should see (in order):

```
[INFO/MainProcess] Task accounts.tasks.send_welcome_email[...] received
[WARNING/MainProcess] Content-Type: text/plain; charset="utf-8"
...
Subject: Welcome to Our Platform!
From: noreply@example.com
To: test1@example.com
...
Hi test1@example.com, thanks for joining us!
[INFO/MainProcess] Task accounts.tasks.send_welcome_email[...] succeeded in 2.10s:
'Welcome email sent to test1@example.com'
```

**Three success signals:**
1. `received` — Worker got the task.
2. Email content — the task actually ran.
3. `succeeded in ...` — the task returned a result.

### Test 4: Duplicate email

Enter `test1@example.com` again and click **Sign Up**.

**Expected:** form returns with a red message:

> This email is already registered. Please use another one.

**No 500, no crash.** The duplicate check works.

---

## 🧪 Part 9: Troubleshooting

### Issue 1: Worker only shows `received`, nothing else

**Platform:** Windows

**Fix:** add `--pool=solo`.

### Issue 2: `celery: command not found` or `celery is not recognized`

**Cause:** virtual environment not activated.

**Fix:** run `.venv\Scripts\Activate.ps1`, then retry.

### Issue 3: `Could not connect to Redis`

**Cause:** Redis not running.

**Fix:** start Redis per Lesson 2.

### Issue 4: `kombu.exceptions.VersionMismatch: Redis transport requires redis-py versions 6.1.0 or later`

**Cause:** outdated `redis`.

**Fix:**

```powershell
python -m pip install --upgrade "redis>=6.1.0"
```

### Issue 5: `ModuleNotFoundError: No module named 'packaging'`

**Cause:** `packaging` not installed.

**Fix:**

```powershell
python -m pip install packaging
```

### Issue 6: `Task ... received` but no email printed (even with `--pool=solo`)

**Cause:** possibly stuck on the task (e.g., waiting for an SMTP connection).

**Fix:** stop the Worker with `Ctrl+C`. Restart with debug logging:

```powershell
celery -A config worker --loglevel=debug --pool=solo
```

The full log usually reveals the issue.

---

## 🧠 Part 10: Summary and Key Concepts

The most important points (repeated intentionally):

1. **Celery is a Python library** that hands off work to a separate process.
2. **Four components:** Producer (view), Broker (Redis DB 0), Worker (separate process), Result Backend (Redis DB 1).
3. **`.delay()` enqueues the task and returns immediately.** The view never waits for execution.
4. **Redis has 16 databases.** We use DB 0 for the queue, DB 1 for results. Kept separate for clarity.
5. **`@shared_task` turns a plain Python function into a Celery task.**
6. **`__init__.py` in `config/` must import `celery_app`,** otherwise Celery never loads.
7. **`app.autodiscover_tasks()` finds `tasks.py` across apps.**
8. **On Windows, `--pool=solo` is mandatory.** Without it, tasks hang at `received`.
9. **`fail_silently=False` in `send_mail`** lets Celery see errors and retry.
10. **Duplicate inputs must show a friendly error, not a 500.** This check is the difference between a "demo" and a "production-ready" app.

---

## ⚠️ Part 11: Security Note for Production

This project uses **development** defaults. For real production:

| Setting | Current (dev) | Production requirement |
|---------|---------------|------------------------|
| `SECRET_KEY` | Django default | Random secret in `.env` |
| `DEBUG` | `True` | `False` |
| `EMAIL_BACKEND` | `console` | Real SMTP (Gmail, Mailgun, …) |
| Redis auth | None | Password + `bind 127.0.0.1` |
| `ALLOWED_HOSTS` | Default | Your real domain |

**Why we skip it for now:** this lesson focuses on Celery + Redis. Security setup distracts from the core concept.

**Where we cover it:** **Lessons 28–32 (Deployment chapter)** — when the app goes on a public server and these become real risks.

**Already protected:** the root `.gitignore` includes `.env`, so Git never commits one even if you create it later.

---

## ⏭ Part 12: Next Lesson

**Lesson 4 — Task States, Results, and Retry**

File: `en/04-task-states-and-errors/README.md`

In the next lesson:

- Read task states from the Result Backend (`PENDING`, `STARTED`, `RETRY`, `SUCCESS`, `FAILURE`).
- Learn how to **automatically re-queue** a failed task.
- Meet `autoretry_for`, `retry_backoff`, and `max_retries`.
- Build a real project: **PDF sales report generation** with live status tracking in the browser and automatic retry on failure.

**Before next lesson:** try rebuilding `projects/03-async-welcome-email` from scratch and type the code yourself (do not copy-paste). Repetition makes concepts stick.
