[🇮🇷 فارسی](/fa/17-multichannel-notifications/README.md)

# **Lesson 17 — Multichannel Notification System**

## **🎯 Lesson Objectives**

By the end of this lesson:

- You will understand what a **multichannel notification system** is and why every platform needs one.
- You will learn **every line of every file**, thoroughly and without skipping anything.
- You will review each Celery and Redis concept as it comes up, using everyday examples.
- You will learn how to implement **priority queues**, **Fan-out**, **Idempotency**, and **Retry** in a real-world project.

## **🧠 Part 1: What Is This Project?**

### **Imagine This...**

You run a **specialist clinic** with three doctors:

- **Dr. Mary** (cardiologist) — She is not always at her computer. If a patient becomes critically ill, you must notify her **immediately**.
- **Dr. Ali** (dermatologist) — He prefers receiving notifications through **Telegram** because he is more active there.
- **Dr. Sara** (general practitioner) — She is new to the clinic and only checks **in-app notifications**.

### **What's the Problem?**

**Each doctor has their own preferences.** Dr. Mary wants an SMS for emergencies. Dr. Ali wants emergency notifications through Telegram. Dr. Sara wants everything delivered through In-App notifications only.

**What's the solution?** The system must select the **appropriate channels** for **each doctor** and **each type of event**.

Since any channel may be slow or fail, we also have separate **priority queues**:

- **Emergency** → `critical` queue (highest priority)
- **Lab result** → `default` queue (normal priority)
- **New appointment** → `low` queue (low priority)

**What's a good analogy?** A hospital emergency department: a cardiac patient should **never** have to wait behind a patient with a common cold. **That's exactly the idea.**

### **What Is This Project Used for in the Job Market?**

This pattern is used by any platform that sends notifications:

- **Clinics / hospitals** — emergency alerts, lab results, appointments
- **Online learning platforms (LMS)** — assignment notifications, academic performance alerts, live sessions
- **Logistics** — new order notifications, complaints, delays
- **DevOps** — incident alerts, deployment errors
- **SaaS** — renewal notifications, payment failures, usage warnings

**This is an industry-standard pattern.** Whenever a system handles multiple event types with different priorities, this approach can be used.

## **🧰 Part 2: Prerequisites**

### **1. Python 3.10 or Later**

Run this command in your terminal:

```powershell
python --version
```

**Expected output:** Something like `Python 3.14.0`. If you have an older version (for example, 3.8), some packages may fail to install.

### **2. Redis Must Be Running**

Redis is a program that runs on your computer and stores temporary data. **Redis must be running for this project.**

**Check:**

```bash
memurai-cli ping
```

**Expected output:** `PONG`.

**If you don't get&#x20;**`PONG`**:**

```powershell
Start-Service Memurai
```

Then run `memurai-cli ping` again.

## **🛠️ Part 3: Creating the Project Step by Step**

### **Step 1: Create the Project Directory and Virtual Environment**

```powershell
cd projects
mkdir 17-multichannel-notifications
cd 17-multichannel-notifications
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**Explanation:**

- `cd projects` = Move into the `projects` directory. `cd` stands for **Change Directory**.
- `mkdir 17-multichannel-notifications` = Create a new directory with this name. `mkdir` stands for **Make Directory**.
- `cd 17-multichannel-notifications` = Move into the newly created directory.
- `python -m venv .venv` = Create a virtual environment. Here, `python` runs Python, `-m` runs a module, `venv` is the virtual environment module, and `.venv` is the name of the environment directory. A virtual environment is like a separate box where packages are installed without mixing them with the system-wide packages.
- `.venv\Scripts\Activate.ps1` = Activate the virtual environment. From this point on, any `pip install` command installs packages inside `.venv`.

### **Step 2: Create the Django Project and App**

```powershell
django-admin startproject config .
python manage.py startapp notify
```

**Explanation:**

- `django-admin startproject config .` = Create a Django project named `config` in the current directory. The dot (`.`) means "right here." Without the dot, Django would create an additional nested directory.
- `python manage.py startapp notify` = Create a new Django app named `notify`. An app is a distinct part of a project, such as a store, blog, or notification system.

### **Step 3: Create the Additional Directories**

```powershell
mkdir notify\templates\notify
mkdir notify\static\notify
mkdir notify\management
mkdir notify\management\commands
type nul > notify\management\__init__.py
type nul > notify\management\commands\__init__.py
```

**Explanation:**

- `mkdir notify\templates\notify` = Create the `templates/notify` directory inside the `notify` app. HTML templates will be stored here.
- `mkdir notify\static\notify` = Create the `static/notify` directory inside the `notify` app. CSS and JavaScript files will be stored here.
- `mkdir notify\management` = Create the `management` directory. Custom command-line commands will be placed here.
- `mkdir notify\management\commands` = Create the `commands` subdirectory. Each file inside this directory can define a custom command-line command.
- `type nul > notify\management\__init__.py` = Create an empty file. `type nul` produces empty content, and `>` redirects the output into a file. Python needs an `__init__.py` file in a directory for it to be recognized as a package.

## **💻 Part 4: The Code, Line by Line, Word by Word**

### **🔹 File 1:&#x20;**`requirements.txt`**&#x20;— The Shopping List**

```text
Django==5.0.6
celery==5.4.0
redis>=6.1.0
packaging==24.2
```

**What is this file?** Think of it as a **shopping list**. Before the project can run, several packages (libraries) need to be installed. This file specifies which packages are required.

**Line-by-line explanation:**

**Line 1:&#x20;**`Django==5.0.6`

- `Django` = The name of our web framework. A framework is like a toolbox containing ready-made tools for building websites.
- `==` = "Exactly equal to." It means this specific version must be installed, not another one.
- `5.0.6` = The version number, consisting of three parts: the major version (5), the minor version (0), and the patch version (6).
- **The entire line means:** "Install Django version 5.0.6 exactly."

**Line 2:&#x20;**`celery==5.4.0`

- `celery` = The name of the task queue library. A task queue is a system that sends tasks to the background for processing.
- `==` = "Exactly equal to."
- `5.4.0` = The version number.
- **The entire line means:** "Install Celery version 5.4.0 exactly."

**Line 3:&#x20;**`redis>=6.1.0`

- `redis` = The Redis client for Python. A client is an interface that Python uses to communicate with Redis.
- `>=` = "Greater than or equal to." It means this version or a newer one.
- `6.1.0` = The version number.
- **Why&#x20;**`>=`**&#x20;instead of&#x20;**`==`**?** Because Celery (through the `kombu` library) requires Redis version 6.1.0 or later. If an older version is installed, Celery will raise an error.
- **The entire line means:** "Install the Redis client at version 6.1.0 or later."

**Line 4:&#x20;**`packaging==24.2`

- `packaging` = A small library that Celery uses when comparing package versions.
- `24.2` = The version number.
- **The entire line means:** "Install `packaging` version 24.2 exactly."

**Installation:**

```powershell
pip install -r requirements.txt
```

**Explanation:**

- `pip` = The tool used to install Python packages.
- `install` = Tells pip to install the packages.
- `-r` = Tells pip to read the package list from a file (read from file).
- `requirements.txt` = The name of the file.

### **🔹 File 2:&#x20;**`config/celery.py`**&#x20;— The Brain of Celery**

```python
import os
from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

app = Celery("config")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

app.conf.broker_connection_retry_on_startup = True
```

**What is this file?** This is the **brain of Celery**. Before doing anything, Celery needs to know where its configuration is, where its tasks are, and how to connect to Redis.

**Line-by-line explanation:**

**Line 1:&#x20;**`import os`

- `import` = Imports a module.
- `os` = The name of a Python module (a ready-made code module). `os` stands for **Operating System**.
- **What does this line do?** It imports a toolbox called `os`, which allows us to access the operating system's **environment variables**. `os.environ` provides access to environment variables. An environment variable is like a note that programs can read.
- **Why is it needed here?** Because line 4 uses it.

**Line 2:&#x20;**`from celery import Celery`

- `from` identifies the package or module from which we want to import something.
- `celery` = The package name.
- `import` = Imports the specified object.
- `Celery` = The name of a **class**. A class is like a template or blueprint from which we create instances.
- **What does this line do?** It imports only the `Celery` class from the `celery` package.
- **Everyday example:** Like taking only the hammer you need from a toolbox.

**Line 3: Blank**

- This line is empty. It is only there to improve readability.

**Line 4:&#x20;**`os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")`

- `os.environ` = The operating system's environment variables. It behaves like a dictionary (a set of drawers) that stores key-value pairs.
- `.setdefault(...)` = Sets a value, but leaves it unchanged if it already exists. `set` means to assign a value, and `default` means the default value.
- `"DJANGO_SETTINGS_MODULE"` = The key name. It identifies the Django settings module.
- `"config.settings"` = The value. It points to the `config/settings.py` file.
- **Why is this line essential?** Celery starts **before** Django. Django is not yet running to tell it where the settings are, so we specify that information in advance.
- **Everyday example:** Like giving a driver the address before leaving for a party.
- **The entire line means:** "If no one has already specified where the Django settings module is, use `config.settings`."

**Line 5: Blank**

**Line 6:&#x20;**`app = Celery("config")`

- `app` = The name of the variable we want to create. `app` stands for **Application**.
- `=` = The assignment operator.
- `Celery("config")` = Create an instance of the `Celery` class and give it the name `"config"`.
- **The entire line means:** "Create a Celery instance and assign it to the variable `app`."

**Line 7:&#x20;**`app.config_from_object("django.conf:settings", namespace="CELERY")`

- `app.config_from_object(...)` = Tells the application to load its configuration from the specified source. `config` refers to configuration, and `from_object` indicates that the configuration is loaded from an object.
- `"django.conf:settings"` = Refers to Django's `settings.py` configuration. `django.conf` is Django's configuration package, `:` is a separator, and `settings` identifies the settings object.
- `namespace="CELERY"` = Tells Celery to look only for settings whose names start with `CELERY_`. A namespace is a naming scope; in this case, it acts as a prefix.
- **Why only&#x20;**`CELERY_`**?** Because `settings.py` contains many other settings (`SECRET_KEY`, `DEBUG`, `DATABASES`). We don't want Celery to read all of them.
- **Everyday example:** Like an employee who opens only letters carrying a specific stamp.

**Line 8:&#x20;**`app.autodiscover_tasks()`

- `app.autodiscover_tasks()` = Tells Celery to find the tasks automatically. `auto` means automatic, `discover` means find, and `tasks` refers to the tasks.
- **What does it do?** Celery checks all installed apps (`notify`, `admin`, `auth`) for a `tasks.py` file and registers the tasks it finds.
- **Without this line:** Celery won't know about the tasks, and the Worker won't be able to execute them.
- **Everyday example:** Like asking a librarian to search every shelf for books with red covers.

**Line 9: Blank**

**Line 10:&#x20;**`app.conf.broker_connection_retry_on_startup = True`

- `app.conf` = Celery's configuration.
- `broker_connection_retry_on_startup` = Controls whether Celery retries connecting to the Broker during startup. `broker` refers to the message broker, `connection` means connection, `retry` means trying again, and `on_startup` means during startup.
- `= True` = Enables this behavior.
- **What does it do?** If the Worker cannot connect to Redis when it starts, it tries again instead of crashing.
- **Why does it matter?** In production, the network may briefly become unavailable. This setting helps prevent the Worker from failing immediately.

> 🔍 **Concept Review: Broker (in Simple Terms)**
>
> **Broker** = A queue. It is where tasks **wait to be executed**.
>
> **Everyday example:** A mailbox. Letters stay inside until the mail carrier arrives.
>
> In this project, **Redis database 0** acts as the Broker. In other words, tasks stay in a part of Redis until a Worker picks them up.

### **🔹 File 3:&#x20;**`config/__init__.py`**&#x20;— The Switch That Loads Celery**

```python
from .celery import app as celery_app

__all__ = ("celery_app",)
```

**What is this file?** It **ensures that Celery is loaded as soon as Django starts**.

**Line-by-line explanation:**

**Line 1:&#x20;**`from .celery import app as celery_app`

- `from .celery` = Refers to the `celery.py` file in the same directory. The dot (`.`) means the current package.
- `import app` = Imports the `app` object.
- `as celery_app` = Gives the imported object a new name: `celery_app`. `as` is used to assign an alias.
- **Why change the name?** Because `app` is too generic. `celery_app` makes its purpose clearer.
- **The entire line means:** "Import the `app` object from the `celery.py` file in this directory and give it the name `celery_app`."

**Line 2: Blank**

**Line 3:&#x20;**`__all__ = ("celery_app",)`

- `__all__` = "All". It is a special Python variable (with two underscores before and after its name).
- `= (...)` = Assigns a tuple.
- `("celery_app",)` = A tuple containing one item.
- **What does it do?** It specifies that when someone uses `import *` from this module, only `celery_app` should be imported.
- **Why is this line essential?** When Django starts, it executes the `__init__.py` files in relevant packages as they are imported. This setup ensures that the `celery_app` name is exposed for imports and that the Celery application is loaded through the package.
- **Without this line:** Celery may not be exposed through the package as intended, and the Worker may fail to discover the tasks.

**Everyday example:** Like turning on the main power switch before doing anything else when starting up a building.

### **🔹 File 4:&#x20;**`config/settings.py`**&#x20;— Project Settings**

**What is this file?** This file contains the settings for the entire project. Both Django and Celery read their configuration from here.

**Change 1: Add the&#x20;**`notify`**&#x20;app to&#x20;**`INSTALLED_APPS`

Before:

```python
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
]
```

After:

```python
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "notify",   # ← This line
]
```


**Explanation:**

- `INSTALLED_APPS` = The list of installed apps. It contains all the apps Django needs to recognize.
- `"django.contrib.admin"` = The admin panel app. `contrib` refers to Django's official contributed packages.
- `"django.contrib.auth"` = The authentication app (users, login, passwords).
- `"django.contrib.contenttypes"` = The content types app (a foundation used by Django's model system).
- `"django.contrib.sessions"` = The sessions app.
- `"django.contrib.messages"` = The messages app (flash messages).
- `"django.contrib.staticfiles"` = The static files app (CSS, JavaScript, images).
- `"notify",` = **Our own app.** Without this line, Django won't recognize our app, its models won't be created, and Celery won't discover the `tasks.py` file inside it.

**Change 2: Add the Celery settings to the end of the file**

```python
from kombu import Queue

# ===== Celery Base =====
CELERY_BROKER_URL = "redis://localhost:6379/0"
CELERY_RESULT_BACKEND = "redis://localhost:6379/1"
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = "Asia/Tehran"
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True

# ===== Priority Queues =====
CELERY_TASK_QUEUES = (
    Queue("critical"),
    Queue("default"),
    Queue("low"),
)
CELERY_TASK_DEFAULT_QUEUE = "default"

# ===== Reliability =====
CELERY_WORKER_PREFETCH_MULTIPLIER = 1
CELERY_TASK_TRACK_STARTED = True
CELERY_RESULT_EXPIRES = 3600

# ===== Email =====
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
```

**Line-by-line explanation:**

**Line 1:&#x20;**`from kombu import Queue`

- `from` = Identifies the package or module from which we want to import something.
- `kombu` = The package name. `kombu` is a library used by Celery to manage message queues.
- `import Queue` = Imports the `Queue` class. `Queue` represents a queue.
- **The entire line means:** "Import the `Queue` class from the `kombu` package."

**Line 2: Blank**

**Line 3:&#x20;**`# ===== Celery Base =====`

- `#` = A comment. Python ignores everything after `#` on that line.
- `===== Celery Base =====` = A heading that improves readability.
- `Celery Base` = The basic Celery configuration section.

**Line 4:&#x20;**`CELERY_BROKER_URL = "redis://localhost:6379/0"`

- `CELERY_BROKER_URL` = The setting's name. `CELERY_` is the prefix recognized by Celery, and `BROKER_URL` is the Broker address.
- `=` = The assignment operator.
- `"redis://localhost:6379/0"` = The address:
  - `redis://` = The protocol, indicating that we are using Redis. A protocol is a shared set of rules that programs use to communicate.
  - `localhost` = This computer.
  - `6379` = The port. A port is like a numbered door that applications listen on.
  - `/0` = Redis database number 0.
- **The entire line means:** "The Broker address is Redis on this computer, using port 6379 and database 0."

**Line 5:&#x20;**`CELERY_RESULT_BACKEND = "redis://localhost:6379/1"`

- `CELERY_RESULT_BACKEND` = The address of the place where task results are stored. `RESULT` means the result, and `BACKEND` refers to the supporting component that stores it.
- `"redis://localhost:6379/1"` = The same address as above, but `/1` refers to Redis database number 1.
- **Why use a separate database?** If the queue and the results are stored in the same database, deleting one may affect the other. **Separation means better organization.**

> 🔍 **Concept Review: Result Backend (in Simple Terms)**
>
> **Result Backend** = The place where task results are stored. When a task is executed, its result (success/failure and output) is stored here.
>
> **Everyday example:** A notebook where the mail carrier writes, "The letter has been delivered."
>
> In this project, **Redis database 1** acts as the Result Backend.

**Line 6:&#x20;**`CELERY_ACCEPT_CONTENT = ["json"]`

- `CELERY_ACCEPT_CONTENT` = The content formats Celery is allowed to accept. `ACCEPT` means accept, and `CONTENT` refers to the content.
- `= ["json"]` = Only JSON. `[...]` represents a list, and `"json"` is the format name.
- **What does it do?** Celery accepts only data serialized in JSON format.
- **Why?** JSON is a simple text-based format and is safer for this purpose. Unlike `pickle`, it does not carry the same risk of executing arbitrary code during deserialization.

**Line 7:&#x20;**`CELERY_TASK_SERIALIZER = "json"`

- `CELERY_TASK_SERIALIZER` = The serializer used for tasks. A serializer converts data into a format that can be transmitted.
- `= "json"` = Use JSON.
- **What does it do?** Tasks (the messages sent to the queue) are packaged in JSON format.
- **Example:** Like putting a letter inside an envelope.

**Line 8:&#x20;**`CELERY_RESULT_SERIALIZER = "json"`

- Just like the previous setting, but for task results.

**Line 9:&#x20;**`CELERY_TIMEZONE = "Asia/Tehran"`

- `CELERY_TIMEZONE` = Celery's time zone setting. `TIMEZONE` refers to the time zone.
- `= "Asia/Tehran"` = Tehran.
- **What does it do?** For scheduled tasks (which we covered in previous lessons), Celery needs to know what time "2 o'clock" refers to.

**Line 10:&#x20;**`CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True`

- Just like line 10 in the `celery.py` file: "If the connection to the Broker fails during startup, try again."

**Line 11: Blank**

**Line 12:&#x20;**`# ===== Priority Queues =====`

- A comment used as a section heading.

**Line 13:&#x20;**`CELERY_TASK_QUEUES = (`

- `CELERY_TASK_QUEUES` = The list of task queues.
- `= (` = Assigns a tuple.
- **What does it do?** Defines the queues that Celery will use.

**Line 14:&#x20;**`Queue("critical"),`

- `Queue("critical")` = Create a queue named `critical`. `critical` means urgent or critical.
- `,` = Separates items in the tuple.

**Line 15:&#x20;**`Queue("default"),`

- Defines the `default` queue (the ordinary or default queue).

**Line 16:&#x20;**`Queue("low"),`

- Defines the `low` queue (for low-priority tasks).

**Line 17:&#x20;**`)`

- Closes the tuple.

**Line 18:&#x20;**`CELERY_TASK_DEFAULT_QUEUE = "default"`

- `CELERY_TASK_DEFAULT_QUEUE` = The default queue.
- `= "default"` = Use the `default` queue.
- **What does it do?** If a task does not specify a queue, it is sent to `default`.

> 🔍 **Concept Review: Priority Queues — in Simple Terms**
>
> **Priority queues** = Separate queues, each with its own priority level. Think of a hospital emergency department:
>
> - Cardiac patient → `critical` queue
> - Common cold patient → `low` queue
>
> **A cardiac patient never gets stuck behind a common cold patient.**
>
> In this project, we have three separate queues (`critical`, `default`, and `low`). Each one has its own dedicated Worker.

**Line 19: Blank**

**Line 20:&#x20;**`# ===== Reliability =====`

- A comment. `Reliability` means the ability of a system to operate reliably.

**Line 21:&#x20;**`CELERY_WORKER_PREFETCH_MULTIPLIER = 1`

- `CELERY_WORKER_PREFETCH_MULTIPLIER` = The Worker's prefetch multiplier. `WORKER` refers to the worker process, `PREFETCH` means fetching tasks in advance, and `MULTIPLIER` is the factor used.
- `= 1` = Set the value to 1.
- **What does it do?** Each Worker fetches only **one task at a time**.
- **Why?** By default, a Worker prefetches multiple tasks to work faster. But if the Worker crashes, those prefetched tasks may be lost. With a value of `1`, only one task is at risk of being lost.

> 🔍 **Concept Review: Prefetch — in Simple Terms**
>
> **Prefetch** means fetching tasks in advance. A Worker takes several tasks beforehand so that it can move to the next one quickly when the current task finishes.
>
> **The problem:** If the Worker crashes, all the prefetched tasks may be lost.
>
> **The solution:** `PREFETCH_MULTIPLIER = 1` means "fetch only one task at a time." This makes the setup more reliable.

**Line 22:&#x20;**`CELERY_TASK_TRACK_STARTED = True`

- `CELERY_TASK_TRACK_STARTED` = Tracks when a task starts. `TRACK` means track, and `STARTED` means started.
- `= True` = Enable this setting.
- **What does it do?** It also records the `STARTED` (currently running) state.
- **Why?** Without this setting, you may only see `PENDING`, `SUCCESS`, or `FAILURE`. The user would not be able to tell that a task is currently running.

**Line 23:&#x20;**`CELERY_RESULT_EXPIRES = 3600`

- `CELERY_RESULT_EXPIRES` = The expiration time for task results. `EXPIRES` means that something expires.
- `= 3600` = 3,600 seconds, or 1 hour.
- **What does it do?** Task results are deleted after one hour.

> 🔍 **Concept Review: TTL (Time To Live) — in Simple Terms**
>
> **TTL** means how long something remains available. Think of milk in a refrigerator with a label saying, "Consume within 3 days." After three days, it has expired and should be thrown away.
>
> In Redis, TTL specifies how many seconds a key remains available before it is automatically deleted.
>
> In this project, `CELERY_RESULT_EXPIRES = 3600` means "delete task results after one hour." **Why?** Redis cannot store an unlimited amount of data. If it becomes full, it may stop working.

**Line 24: Blank**

**Line 25:&#x20;**`# ===== Email =====`

- A comment used as a section heading.

**Line 26:&#x20;**`EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"`

- `EMAIL_BACKEND` = The email backend setting. `EMAIL` refers to email, and `BACKEND` refers to the supporting component responsible for handling it.
- `= "django.core.mail.backends.console.EmailBackend"` = The dotted path to the class. `django.core.mail` is Django's email package, `backends` contains the available backends, and `console` refers to the console or terminal.
- **What does it do?** It tells Django: "Instead of actually sending emails, print them **in the terminal**."
- **Why?** This is useful during development. **In production**, we replace this setting with `smtp.EmailBackend`.
- **Important note:** Since `send_mail` is called by the **Worker**, the email content is printed in the **Worker's terminal**, not the Django terminal.

### **🔹 File 5:&#x20;**`config/urls.py`**&#x20;— Main URL Routes**

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("notify.urls")),
]
```

**What is this file?** It is the **map of the website's main URLs**. It specifies which view should handle each URL.

**Line-by-line explanation:**

**Line 1:&#x20;**`from django.contrib import admin`

- `from django.contrib` = From Django's `django.contrib` package (Django's official contributed packages).
- `import admin` = Import the `admin` module. `admin` refers to the administration interface.

**Line 2:&#x20;**`from django.urls import path, include`

- `from django.urls` = From Django's URL package.
- `import path, include` = Import two objects: `path` and `include`.
- `path` = A function that connects a URL pattern to a view.
- `include` = A function that includes the URL patterns defined in another app.

**Line 3: Blank**

**Line 4:&#x20;**`urlpatterns = [`

- `urlpatterns` = URL patterns. A list containing all the URL routes.
- `=` = The assignment operator.
- `[` = Starts the list.

**Line 5:&#x20;**`path("admin/", admin.site.urls),`

- `path("admin/", ...)` = Connect the `/admin/` URL to the specified destination.
- `admin.site.urls` = The URL patterns for Django's admin panel.
- `,` = Separates this item from the next one.

**Line 6:&#x20;**`path("", include("notify.urls")),`

- `path("", ...)` = Connect the empty path (that is, `/`) to the specified destination.
- `include("notify.urls")` = Include the URL patterns from the `notify` app.
- **In other words:** "Get the remaining URL patterns from the `notify/urls.py` file."

**Line 7:&#x20;**`]`

- Closes the list.

### **🔹 File 6:&#x20;**`notify/apps.py`**&#x20;— App Configuration**

```python
from django.apps import AppConfig


class NotifyConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "notify"
```

**What is this file?** It contains the configuration for the `notify` app. Django creates this file automatically.

**Line-by-line explanation:**

**Line 1:&#x20;**`from django.apps import AppConfig`

- `from django.apps` = From Django's `apps` package.
- `import AppConfig` = Import the `AppConfig` class. `AppConfig` represents an app's configuration.

**Line 2: Blank**

**Line 3: Blank**

**Line 4:&#x20;**`class NotifyConfig(AppConfig):`

- `class` = Defines a class.
- `NotifyConfig` = The class name. `Notify` is the app name, and `Config` refers to its configuration.
- `(AppConfig)` = Inherits from `AppConfig`. This means that `NotifyConfig` is a specialized type of `AppConfig`.

**Line 5:&#x20;**`default_auto_field = "django.db.models.BigAutoField"`

- `default_auto_field` = The default primary key field type.
- `= "django.db.models.BigAutoField"` = Uses an automatically incrementing large integer field.
- **What does it do?** It determines the default primary key type for all models in this app. `BigAutoField` is a large integer field whose value is generated and incremented automatically.

**Line 6:&#x20;**`name = "notify"`

- `name` = The app's name.
- `= "notify"` = Sets the app name to `notify`.
- **This must match the app directory's name.**

### **🔹 File 7:&#x20;**`notify/models.py`**&#x20;— The Heart of the Data Layer**

```python
from django.db import models


class Doctor(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    telegram_chat_id = models.CharField(max_length=50, blank=True)

    def __str__(self):
        return self.name
```

**What is this file?** It defines the **database tables**. Each class represents a table.

**Line-by-line explanation — the&#x20;**`Doctor`**&#x20;model:**

**Line 1:&#x20;**`from django.db import models`

- `from django.db` = From Django's database package.
- `import models` = Import the `models` module, which provides the tools used to define database models and fields.

**Line 2: Blank**

**Line 3: Blank**

**Line 4:&#x20;**`class Doctor(models.Model):`

- `class` = Defines a class.
- `Doctor` = The class name and the name of the model. `Doctor` means a medical doctor.
- `(models.Model)` = Inherits from `models.Model`. This tells Django that this class represents a database model.

**Line 5:&#x20;**`name = models.CharField(max_length=100)`

- `name` = The column name.
- `= models.CharField(...)` = Defines a text column. `CharField` is a field type for storing short text.
- `max_length=100` = The maximum length is 100 characters.

**Line 6:&#x20;**`email = models.EmailField()`

- `email` = The column name.
- `= models.EmailField()` = Defines an email field. `EmailField` performs validation to check that the value has a valid email-like format, including an `@` character.

**Line 7:&#x20;**`phone = models.CharField(max_length=20)`

- `phone` = The phone number field.
- It is a text column with a maximum length of 20 characters.

**Line 8:&#x20;**`telegram_chat_id = models.CharField(max_length=50, blank=True)`

- `telegram_chat_id` = The Telegram chat ID.
- `max_length=50` = The maximum length is 50 characters.
- `blank=True` = The field is allowed to be empty.
- **Why&#x20;**`blank=True`**?** Because some doctors may not use Telegram. If this field were required, creating their records would fail when no Telegram chat ID was provided.

**Line 9: Blank**

**Line 10:&#x20;**`def __str__(self):`

- `def` = Defines a function.
- `__str__` = A special method name, with two underscores before and after it. It defines the object's human-readable string representation.
- `(self)` = Refers to the current instance. `self` means the object itself.
- **What does it do?** When Django needs to display this record (for example, in the admin panel or the shell), it uses this method.

**Line 11:&#x20;**`return self.name`

- `return` = Returns a value.
- `self.name` = The name of this doctor.
- **The entire line means:** "When displaying this record, show only the doctor's name."

```python
class EventType(models.TextChoices):
    EMERGENCY = "emergency", "Emergency"
    LAB_RESULT = "lab_result", "Lab Result"
    APPOINTMENT = "appointment", "Appointment"
```

**Explanation:**

**Line 1:&#x20;**`class EventType(models.TextChoices):`

- `EventType` = The class name. `Event` means an event, and `Type` means its type.
- `(models.TextChoices)` = Inherits from `TextChoices`, which provides text-based choices.
- **What is this?** An **enum** (enumeration). An enum is a fixed set of predefined values, like a traffic light that has only three possible states.

**Line 2:&#x20;**`EMERGENCY = "emergency", "Emergency"`

- `EMERGENCY` = The constant name.
- `"emergency"` = The value stored in the database.
- `"Emergency"` = The display label (for example, in the admin panel).
- `,` = Separates the two values.
- **Why are there two values?** `"emergency"` (lowercase) is stored in the database, while `"Emergency"` (capitalized) is displayed in the UI.

**Line 3:&#x20;**`LAB_RESULT = "lab_result", "Lab Result"`

- `LAB_RESULT` = The lab result event type.
- `"lab_result"` is the stored value, and `"Lab Result"` is the display label.

**Line 4:&#x20;**`APPOINTMENT = "appointment", "Appointment"`

- `APPOINTMENT` = The appointment event type.
- `"appointment"` is the stored value, and `"Appointment"` is the display label.

```python
class Channel(models.TextChoices):
    SMS = "sms", "SMS"
    TELEGRAM = "telegram", "Telegram"
    EMAIL = "email", "Email"
    IN_APP = "in_app", "In-App"
```

**Explanation:** This works just like the previous enum, but it defines notification channels. There are four channels: SMS, Telegram, email, and In-App.

- `SMS = "sms", "SMS"` = Text message. The stored value is `"sms"`, and the display label is `"SMS"`.
- `TELEGRAM = "telegram", "Telegram"` = Telegram.
- `EMAIL = "email", "Email"` = Email.
- `IN_APP = "in_app", "In-App"` = In-app notification. `in_app` means inside the application.

```python
class NotificationPreference(models.Model):
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name="preferences")
    event_type = models.CharField(max_length=20, choices=EventType.choices)
    channel = models.CharField(max_length=20, choices=Channel.choices)
    enabled = models.BooleanField(default=True)

    class Meta:
        unique_together = ("doctor", "event_type", "channel")

    def __str__(self):
        return f"{self.doctor.name} | {self.event_type} | {self.channel}"
```

**Line-by-line explanation:**

**Line 1:&#x20;**`class NotificationPreference(models.Model):`

- `NotificationPreference` = The class name. `Notification` means notification, and `Preference` means preference or setting.
- This class represents the **notification preferences table**.

**Line 2:&#x20;**`doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name="preferences")`

- `doctor` = The column name.
- `ForeignKey(...)` = A foreign key. A foreign key establishes a relationship with another table.
- `Doctor` = Connect this field to the `Doctor` table.
- `on_delete=models.CASCADE` = If a doctor is deleted, their notification preferences are deleted as well. `CASCADE` means that the deletion propagates to related records.
- `related_name="preferences"` = Allows us to access these preferences from the doctor object using the name `preferences`. For example: `doctor.preferences.all()`.

**Line 3:&#x20;**`event_type = models.CharField(max_length=20, choices=EventType.choices)`

- `event_type` = The event type.
- `CharField` = A text field.
- `max_length=20` = The maximum length is 20 characters.
- `choices=EventType.choices` = Only the predefined enum values are allowed. `choices` specifies the available options.
- **In other words:** This field can contain only `emergency`, `lab_result`, or `appointment`.

**Line 4:&#x20;**`channel = models.CharField(max_length=20, choices=Channel.choices)`

- Works just like the previous field, but it stores the notification channel.

**Line 5:&#x20;**`enabled = models.BooleanField(default=True)`

- `enabled` = Indicates whether the preference is enabled.
- `BooleanField` = A field that stores either `True` or `False`.
- `default=True` = Enabled by default.

**Line 6: Blank**

**Line 7:&#x20;**`class Meta:`

- `class Meta:` = The model's configuration class. It is a nested class used to define additional settings for the database model.

**Line 8:&#x20;**`unique_together = ("doctor", "event_type", "channel")`

- `unique_together` = A composite uniqueness constraint.
- `= (...)` = Specifies this three-field combination.
- **What does it do?** It requires the combination of `doctor` + `event_type` + `channel` to be unique.
- **In other words:** Each doctor can have a particular channel for a particular event type only **once**.
- **This prevents duplicate records.**

> 🔍 **Concept Review:&#x20;**`unique_together`**&#x20;(Composite Uniqueness) — in Simple Terms**
>
> `unique_together` means that a combination of multiple columns must be unique.
>
> **Example:** A student ID + a course ID must be unique together. This means that a student cannot enroll in the same course twice.
>
> In this project: `("doctor", "event_type", "channel")` means that each doctor can have each channel for each event type only once.

**Line 9: Blank**

**Line 10:&#x20;**`def __str__(self):`

- Defines the method used to display the object as text.

**Line 11:&#x20;**`return f"{self.doctor.name} | {self.event_type} | {self.channel}"`

- `return` = Returns a value.
- `f"..."` = An f-string: a string that can contain variable values.
- `{self.doctor.name}` = The doctor's name.
- `" | "` = A separator.
- `{self.event_type}` = The event type.
- `{self.channel}` = The notification channel.
- **Result:** For example, `"Dr. Maryam Ahmadi | emergency | sms"`.

**Continuing File 7:&#x20;**`notify/models.py`

```python
class Event(models.Model):
    event_type = models.CharField(max_length=20, choices=EventType.choices)
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name="events")
    patient_id = models.CharField(max_length=50)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    dispatched = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"[{self.event_type}] {self.patient_id} → Dr. {self.doctor.name}"
```

**Explanation:**

**Line 1:&#x20;**`class Event(models.Model):`

- `Event` = An event.
- This class represents the events table.

**Line 2:&#x20;**`event_type = models.CharField(max_length=20, choices=EventType.choices)`

- The event type column. Only values defined in the enum are allowed.

**Line 3:&#x20;**`doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name="events")`

- A foreign key to the `Doctor` model.
- `related_name="events"` = Allows us to access a doctor's events using `doctor.events.all()`.
- **In other words:** It identifies which doctor this event belongs to.

**Line 4:&#x20;**`patient_id = models.CharField(max_length=50)`

- `patient_id` = The patient's identifier.
- A text column with a maximum length of 50 characters.

**Line 5:&#x20;**`message = models.TextField()`

- `message` = The message text.
- `TextField` = A field for storing longer text (including multiline text).

**Line 6:&#x20;**`created_at = models.DateTimeField(auto_now_add=True)`

- `created_at` = The creation time.
- `DateTimeField` = A date-and-time field.
- `auto_now_add=True` = Automatically sets the current date and time when the record is created.
- **Why&#x20;**`auto_now_add`**?** So users cannot manually change this value when creating the record. It is populated automatically.

**Line 7:&#x20;**`dispatched = models.BooleanField(default=False)`

- `dispatched` = Indicates whether the event has been dispatched.
- `BooleanField` = A true/false field.
- `default=False` = Defaults to `False`.
- **In other words:** "Has this event been sent to the notification channels?"

**Line 8: Blank**

**Line 9:&#x20;**`class Meta:`

- Defines the model's configuration.

**Line 10:&#x20;**`ordering = ["-created_at"]`

- `ordering` = The ordering of records.
- `= ["-created_at"]` = Sort by `created_at` in descending order. The `-` sign means descending order (newest records first).

**Line 11: Blank**

**Line 12:&#x20;**`def __str__(self):`

- Defines the method used to display the object as text.

**Line 13:&#x20;**`return f"[{self.event_type}] {self.patient_id} → Dr. {self.doctor.name}"`

- For example: `[emergency] P-1234 → Dr. Maryam Ahmadi`.
- `→` is a Unicode arrow character.

```python
class Notification(models.Model):
    class Status(models.TextChoices):
        QUEUED = "queued", "Queued"
        SENT = "sent", "Sent"
        FAILED = "failed", "Failed"

    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="notifications")
    channel = models.CharField(max_length=20, choices=Channel.choices)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.QUEUED)
    sent_at = models.DateTimeField(null=True, blank=True)
    error = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("event", "channel")
        ordering = ["-created_at"]

    def __str__(self):
        return f"Event #{self.event_id} | {self.channel} | {self.status}"
```

**Line-by-line explanation:**

**Line 1:&#x20;**`class Notification(models.Model):`

- `Notification` = A notification.
- This is the notifications table. Each row represents one delivery attempt for a particular event through one channel.

**Line 2:&#x20;**`class Status(models.TextChoices):`

- Defines a status enum as a nested class.

**Line 3:&#x20;**`QUEUED = "queued", "Queued"`

- `QUEUED` = Waiting in the queue.
- `"queued"` is the stored value, and `"Queued"` is the display label.

**Line 4:&#x20;**`SENT = "sent", "Sent"`

- Means the notification was sent.

**Line 5:&#x20;**`FAILED = "failed", "Failed"`

- Means the delivery failed.

**Line 6: Blank**

**Line 7:&#x20;**`event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="notifications")`

- A foreign key to the `Event` model.
- `related_name="notifications"` = Allows us to access an event's notifications using `event.notifications.all()`.

**Line 8:&#x20;**`channel = models.CharField(max_length=20, choices=Channel.choices)`

- The channel column.
- Only values defined in the `Channel` enum are allowed.

**Line 9:&#x20;**`status = models.CharField(max_length=10, choices=Status.choices, default=Status.QUEUED)`

- The status column.
- `default=Status.QUEUED` = The default status is `QUEUED`.

**Line 10:&#x20;**`sent_at = models.DateTimeField(null=True, blank=True)`

- `sent_at` = The time the notification was sent.
- `null=True` = The database is allowed to store `NULL` for this field.
- `blank=True` = The field is allowed to be empty in forms.
- **In other words:** It is initially empty and is populated after the notification is sent.

**Line 11:&#x20;**`error = models.TextField(blank=True)`

- `error` = The error.
- Stores the error message if delivery fails.

**Line 12:&#x20;**`created_at = models.DateTimeField(auto_now_add=True)`

- The creation time, populated automatically.

**Line 13: Blank**

**Line 14:&#x20;**`class Meta:`

- Defines additional model settings.

**Line 15:&#x20;**`unique_together = ("event", "channel")`

- **A uniqueness constraint.** Each event can have only **one** `Notification` record for each channel.
- **This is idempotency at the database level.**

**Line 16:&#x20;**`ordering = ["-created_at"]`

- Displays the newest records first.

**Line 17: Blank**

**Line 18:&#x20;**`def __str__(self):`

- Defines the method used to display the object as text.

**Line 19:&#x20;**`return f"Event #{self.event_id} | {self.channel} | {self.status}"`

- For example: `Event #1 | sms | sent`.

> 🔍 **Concept Review:&#x20;**`ForeignKey`**&#x20;— in Simple Terms**
>
> **ForeignKey** = A relationship between two database tables.
>
> **Example:** Each **book** (in the books table) belongs to a **library** (in the libraries table). A `library_id` field in the books table points to a record in the libraries table.
>
> In this project, each `Notification` belongs to an `Event`.
>
> `on_delete=CASCADE` = If an `Event` is deleted, its related `Notification` records are deleted automatically as well.

> 🔍 **Concept Review: Idempotency — in Simple Terms**
>
> **Idempotency** means that executing an operation multiple times produces the same result as executing it once.
>
> **Example:** "Set my account balance to 1,000" is idempotent: even if you execute it twice, the balance remains 1,000. But "Add 1,000 to my account" is not idempotent: executing it twice results in 2,000.
>
> In this project, by combining `unique_together` with `get_or_create`, executing `dispatch_event` twice creates only one `Notification` record. **This makes the operation safer and more reliable.**

## **🔹 File 8:&#x20;**`notify/tasks.py`**&#x20;— The Heart of the Project**

```python
import time

from celery import shared_task
from django.core.mail import send_mail
from django.utils import timezone

from .models import Doctor, Event, Notification, NotificationPreference
```

**Line-by-line explanation:**

**Line 1:&#x20;**`import time`

- `import` = Imports a module.
- `time` = The name of Python's time module.
- **What does this line do?** It imports the `time` module, which allows us to use functions such as `time.sleep()` (to pause execution) and measure time.

**Line 2: Blank**

**Line 3:&#x20;**`from celery import shared_task`

- `from celery` = From the `celery` package.
- `import shared_task` = Imports the `shared_task` decorator.
- `shared_task` = A shared task. It is a **decorator**.
- **What is a decorator?** A tool that wraps a function and modifies or extends its behavior. Think of it as a label that tells Celery, "This function is a Celery task."
- **What does it do?** It turns an ordinary Python function into a **Celery task**.

**Line 4:&#x20;**`from django.core.mail import send_mail`

- `from django.core.mail` = From Django's email package.
- `import send_mail` = Imports the `send_mail` function.
- `send_mail` = The function used to send email messages.

**Line 5:&#x20;**`from django.utils import timezone`

- `from django.utils` = From Django's utilities package.
- `import timezone` = Imports the `timezone` module.
- `timezone` = Provides time-zone utilities. `timezone.now()` returns the current time using Django's time-zone configuration.

**Line 6: Blank**

**Line 7:&#x20;**`from .models import Doctor, Event, Notification, NotificationPreference`

- `from .models` = From the `models.py` file in the same app. The dot (`.`) refers to the current package.
- `import Doctor, Event, Notification, NotificationPreference` = Imports four models.

```python
EVENT_TO_QUEUE = {
    "emergency": "critical",
    "lab_result": "default",
    "appointment": "low",
}
```

**Explanation:**

**Line 1:&#x20;**`EVENT_TO_QUEUE = {`

- `EVENT_TO_QUEUE` = The name of a constant. `EVENT` refers to an event, `TO` indicates a mapping to something, and `QUEUE` refers to a queue.
- `= {` = Assigns a dictionary. A dictionary is a collection of key-value pairs.

**Line 2:&#x20;**`"emergency": "critical",`

- `"emergency"` = The key. `"critical"` = The value.
- **In other words:** If the event type is `emergency`, send it to the `critical` queue.

**Line 3:&#x20;**`"lab_result": "default",`

- If the event type is `lab_result`, use the `default` queue.

**Line 4:&#x20;**`"appointment": "low",`

- If the event type is `appointment`, use the `low` queue.

**Line 5:&#x20;**`}`

- Closes the dictionary.

**What is this?** This is **the heart of our priority system**. It determines which queue each event type should use.

```python
CHANNEL_TO_TASK = {
    "sms": "send_sms",
    "telegram": "send_telegram",
    "email": "send_email",
    "in_app": "send_in_app",
}
```

**Explanation:** This maps each channel name to its corresponding task name. For example, `sms` maps to `send_sms`.

**Why do we need this dictionary?** So that `dispatch_event` can identify the correct task function based on the channel name.

```python
@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3, retry_backoff=True)
def dispatch_event(self, event_id):
    event = Event.objects.get(id=event_id)
    queue = EVENT_TO_QUEUE[event.event_type]

    channels = NotificationPreference.objects.filter(
        doctor=event.doctor,
        event_type=event.event_type,
        enabled=True,
    ).values_list("channel", flat=True)

    for channel in channels:
        notification, _ = Notification.objects.get_or_create(
            event=event, channel=channel,
        )
        send_notification_for_channel(channel, notification.id, queue)

    event.dispatched = True
    event.save(update_fields=["dispatched"])
    return f"Dispatched event {event_id} to {len(channels)} channels on queue '{queue}'"
```

**Line-by-line explanation:**

**Line 1:&#x20;**`@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3, retry_backoff=True)`

- `@shared_task` = The task decorator. It turns an ordinary function into a Celery task.
- `(...)` = The decorator's arguments.
- `bind=True` = Makes the first function argument `self`. Why? Because `self.request` provides access to task information, such as its `id` and retry count. `bind` means binding the task instance to the function.
- `autoretry_for=(Exception,)` = **Automatically retry the task if any&#x20;**`Exception`**&#x20;occurs.** `auto` means automatic, and `retry` means trying again.
  - `(Exception,)` = A tuple containing one item. **The comma is essential**; without it, Python treats the parentheses as ordinary grouping rather than a single-item tuple.
- `max_retries=3` = Retry a maximum of three times.
- `retry_backoff=True` = Add a delay between retries. `backoff` refers to increasing the delay between attempts. For example: 0 seconds, 2 seconds, 4 seconds, and so on.

**Line 2:&#x20;**`def dispatch_event(self, event_id):`

- `def` = Defines a function.
- `dispatch_event` = The function name. `dispatch` means to distribute or send, and `event` means an event.
- `(self, event_id)` = The function parameters. `self` is required because `bind=True` was specified, and `event_id` is the event's identifier.

**Line 3:&#x20;**`event = Event.objects.get(id=event_id)`

- `Event` = The model.
- `.objects` = The model manager, which provides methods for querying the database.
- `.get(...)` = Retrieves one record. If no matching record exists, it raises an exception.
- `id=event_id` = Finds the record whose `id` matches `event_id`.
- **The entire line means:** "Retrieve the event from the database."

**Line 4:&#x20;**`queue = EVENT_TO_QUEUE[event.event_type]`

- `EVENT_TO_QUEUE` = The dictionary defined above.
- `[event.event_type]` = Looks up the value using the event's type as the key.
- **In other words:** Get the queue associated with `event.event_type` from the dictionary and assign it to `queue`.
- **Example:** If `event_type = "emergency"`, then `queue = "critical"`.

**Line 5: Blank**

**Line 6:&#x20;**`channels = NotificationPreference.objects.filter(`

- `NotificationPreference.objects` = The manager for the notification preferences table.
- `.filter(...)` = Filters the records and returns only those that match the specified conditions.

**Line 7:&#x20;**`doctor=event.doctor,`

- `doctor=event.doctor` = The `doctor` field must match `event.doctor`.
- `,` = Separates this condition from the next one.

**Line 8:&#x20;**`event_type=event.event_type,`

- The `event_type` field must match `event.event_type`.

**Line 9:&#x20;**`enabled=True,`

- The `enabled` field must be `True`. Only enabled preferences are selected.

**Line 10:&#x20;**`).values_list("channel", flat=True)`

- `)` = Closes the `filter()` call.
- `.values_list("channel", flat=True)` = Returns only the `channel` column as a simple list.
  - `values_list` = Retrieves a list of field values.
  - `"channel"` = Selects only this field.
  - `flat=True` = Flattens the result into a simple list instead of a list of tuples.
- **Example:** `["sms", "telegram", "in_app"]`.

**Line 11: Blank**

**Line 12:&#x20;**`for channel in channels:`

- Iterates over every channel in the list.

**Line 13:&#x20;**`notification, _ = Notification.objects.get_or_create(`

- `notification, _` = Receives two returned values. `notification` stores the record, while `_` indicates that we do not need the second value.
- `.get_or_create(...)` = "Get the record if it exists; otherwise, create it."
- **What does it return?** A tuple `(object, created)`. `object` is the record, and `created` indicates whether a new record was created.
- **What does&#x20;**`_`**&#x20;mean?** "I don't need the `created` value."

**Line 14:&#x20;**`event=event, channel=channel,`

- Specifies the lookup conditions: `event` must match this event, and `channel` must match this channel.

**Line 15:&#x20;**`)`

- Closes the `get_or_create()` call.

**Line 16:&#x20;**`send_notification_for_channel(channel, notification.id, queue)`

- Calls the helper function.
- `channel` = The channel name.
- `notification.id` = The notification record's ID.
- `queue` = The queue name.

**Line 17: Blank**

**Line 18:&#x20;**`event.dispatched = True`

- Sets the `dispatched` attribute to `True`. `dispatched` indicates whether the event has been dispatched.

**Line 19:&#x20;**`event.save(update_fields=["dispatched"])`

- `.save(...)` = Saves the changes.
- `update_fields=["dispatched"]` = Updates only this field in the database. `update` means update, and `fields` refers to the model fields.
- **Why update only one field?** It is more efficient. The entire database record does not need to be updated.

**Line 20:&#x20;**`return f"Dispatched event {event_id} to {len(channels)} channels on queue '{queue}'"`

- `return` = Returns a value.
- `f"..."` = An f-string.
- `{event_id}` = The event ID.
- `{len(channels)}` = The number of channels. `len` returns the length or number of items.
- `{queue}` = The queue name.
- **Example result:** `"Dispatched event 1 to 3 channels on queue 'critical'"`.

> 🔍 **Concept Review: Fan-out — in Simple Terms**
>
> **Fan-out** = One event distributed across multiple channels.
>
> **Example:** You have an important announcement and want to send it through Telegram, email, and SMS at the same time.
>
> In this project: One `Event` → Multiple `Notification` records (one for each enabled channel).

> 🔍 **Concept Review:&#x20;**`get_or_create`**&#x20;and Idempotency — in Simple Terms**
>
> `get_or_create` = "Get it if it exists; otherwise, create it." It is an atomic Django method.
>
> **Why does this matter?** If `dispatch_event` runs twice (for example, because of a retry), `get_or_create` prevents two `Notification` records from being created for the same `(event, channel)` combination.
>
> **Idempotency** = Safe repeatability. Running an operation twice produces the same result as running it once.

**Continuing File 8:&#x20;**`notify/tasks.py`

### **The&#x20;**`send_notification_for_channel`**&#x20;Function**

```python
def send_notification_for_channel(channel, notification_id, queue):
    mapping = {
        "sms": send_sms,
        "telegram": send_telegram,
        "email": send_email,
        "in_app": send_in_app,
    }
    task = mapping[channel]
    task.apply_async(args=[notification_id], queue=queue)
```

**Line-by-line explanation:**

**Line 1:&#x20;**`def send_notification_for_channel(channel, notification_id, queue):`

- `def` = Defines a function.
- `send_notification_for_channel` = Sends a notification through a specific channel.
- Parameters:
  - `channel` = The channel name.
  - `notification_id` = The notification ID.
  - `queue` = The queue name.

**Line 2:&#x20;**`mapping = {`

- `mapping` = The mapping. It is a dictionary.
- `= {` = Starts the dictionary.

**Line 3:&#x20;**`"sms": send_sms,`

- `"sms"` = The key. `send_sms` = The function value (without parentheses, meaning the function itself, not a function call).
- **Important:** `send_sms` (without `()`) refers to the function itself. `send_sms()` (with `()`) executes the function. Here, we want the function itself.

**Lines 4–6:&#x20;**`"telegram": send_telegram,`**,&#x20;**`"email": send_email,`**,&#x20;**`"in_app": send_in_app,`

- These work the same way as the previous mapping.

**Line 7:&#x20;**`}`

- Closes the dictionary.

**Line 8:&#x20;**`task = mapping[channel]`

- `mapping[channel]` = Retrieves the function associated with this channel.
- **Example:** If `channel = "sms"`, then `task = send_sms`.

**Line 9:&#x20;**`task.apply_async(args=[notification_id], queue=queue)`

- `task` = The selected task function.
- `.apply_async(...)` = Sends the task to a queue asynchronously, with additional options.
- `args=[notification_id]` = The task arguments. `args` stands for arguments. Here, it is a list containing one item.
- `queue=queue` = Explicitly specifies **which queue** the task should be sent to.
- **The entire line means:** "Send the task to the queue specified by `queue`, passing `notification_id` as its argument."

> 🔍 **Concept Review:&#x20;**`apply_async`**&#x20;vs.&#x20;**`delay`**&#x20;— in Simple Terms**
>
> `delay` = The simplest way to send a task to the queue. It uses the default queue.
>
> `apply_async` = A more flexible approach: send the task to the queue, **while explicitly specifying which queue to use**.
>
> In this project, we use `apply_async(queue=queue)` because we want to send each task to its corresponding priority queue.
### **The&#x20;**`send_sms`**&#x20;Task**

```python
@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3, retry_backoff=True)
def send_sms(self, notification_id):
    notif = Notification.objects.get(id=notification_id)
    doctor = notif.event.doctor

    print(f"[SMS] → {doctor.phone}: {notif.event.message}")
    time.sleep(1)

    notif.status = Notification.Status.SENT
    notif.sent_at = timezone.now()
    notif.save(update_fields=["status", "sent_at"])
    return f"SMS sent to {doctor.phone}"
```

**Line-by-line explanation:**

**Line 1:&#x20;**`@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3, retry_backoff=True)`

- Same as before. This is the Celery task decorator with automatic retries enabled.

**Line 2:&#x20;**`def send_sms(self, notification_id):`

- `send_sms` = Sends an SMS message.
- `self` is required because `bind=True` is enabled.
- `notification_id` = The notification record's ID.

**Line 3:&#x20;**`notif = Notification.objects.get(id=notification_id)`

- Retrieves the `Notification` record from the database.
- `notif` = Short for `Notification`.

**Line 4:&#x20;**`doctor = notif.event.doctor`

- `notif.event` = The related event.
- `.doctor` = The doctor associated with that event.
- **The entire line means:** "Get the doctor through the related event."

> 🔍 **Concept Review: Accessing Related Objects (Relationship Traversal) — in Simple Terms**
>
> In Django, `ForeignKey` relationships allow you to move from one model to another:
>
> - `notif.event` = The event associated with this notification.
> - `notif.event.doctor` = The doctor associated with that event.
>
> Django automatically performs the required database query and retrieves the related data. Think of it as following a chain of relationships.

**Line 5: Blank**

**Line 6:&#x20;**`print(f"[SMS] → {doctor.phone}: {notif.event.message}")`

- `print(...)` = Prints the specified content.
- `f"..."` = An f-string.
- `[SMS]` = The channel label.
- `→` = An arrow.
- `{doctor.phone}` = The doctor's phone number.
- `:` = A separator.
- `{notif.event.message}` = The event message.
- **Example output:** `[SMS] → 09121111111: Patient #P-1234 has critical blood pressure!`

**Line 7:&#x20;**`time.sleep(1)`

- `time.sleep(1)` = Wait for one second. This simulates the time required for a real message delivery.
- `sleep` = Pauses execution for the specified duration.

**Line 8: Blank**

**Line 9:&#x20;**`notif.status = Notification.Status.SENT`

- `notif.status` = The status of this notification.
- `= Notification.Status.SENT` = Sets it to `SENT`. In other words, change the notification status to `sent`.

**Line 10:&#x20;**`notif.sent_at = timezone.now()`

- `notif.sent_at` = The delivery time.
- `= timezone.now()` = Sets it to the current time. `now` means the present time.

**Line 11:&#x20;**`notif.save(update_fields=["status", "sent_at"])`

- Saves the changes, updating only these two fields.

**Line 12:&#x20;**`return f"SMS sent to {doctor.phone}"`

- **Result:** For example, `SMS sent to 09121111111`.

### **The&#x20;**`send_telegram`**&#x20;Task**

```python
@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3, retry_backoff=True)
def send_telegram(self, notification_id):
    notif = Notification.objects.get(id=notification_id)
    doctor = notif.event.doctor

    if not doctor.telegram_chat_id:
        raise Exception(f"Dr. {doctor.name} has no telegram_chat_id")

    print(f"[TELEGRAM] chat_id={doctor.telegram_chat_id}: {notif.event.message}")
    time.sleep(1)

    notif.status = Notification.Status.SENT
    notif.sent_at = timezone.now()
    notif.save(update_fields=["status", "sent_at"])
    return f"Telegram sent to chat {doctor.telegram_chat_id}"
```

**Explanation — What's different from&#x20;**`send_sms`**:**

**Line 5:&#x20;**`if not doctor.telegram_chat_id:`

- `if` = Checks a condition.
- `not doctor.telegram_chat_id` = Checks whether `telegram_chat_id` is empty.
- `not` = The logical negation operator.
- **In other words:** "If the doctor does not have a Telegram chat ID..."

**Line 6:&#x20;**`raise Exception(f"Dr. {doctor.name} has no telegram_chat_id")`

- `raise` = Raises an exception.
- `Exception(...)` = Creates a general exception.
- `f"..."` = The error message.
- **What does it do?** It raises an error. Since `autoretry_for=(Exception,)` is enabled, Celery automatically retries the task.

> 🔍 **Concept Review:&#x20;**`raise Exception`**&#x20;and Retry — in Simple Terms**
>
> `raise Exception` = Raise an error.
>
> When an error is raised, Celery automatically retries the task because we configured `autoretry_for=(Exception,)`.
>
> **Why does this matter?** If Telegram is temporarily unavailable, Celery can try again after a delay. If all three retries fail, the task enters the `FAILURE` state.

### **The&#x20;**`send_email`**&#x20;Task**

```python
@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3, retry_backoff=True)
def send_email(self, notification_id):
    notif = Notification.objects.get(id=notification_id)
    doctor = notif.event.doctor

    send_mail(
        subject=f"[Clinic] {notif.event.event_type.upper()}",
        message=notif.event.message,
        from_email="clinic@example.com",
        recipient_list=[doctor.email],
        fail_silently=False,
    )

    notif.status = Notification.Status.SENT
    notif.sent_at = timezone.now()
    notif.save(update_fields=["status", "sent_at"])
    return f"Email sent to {doctor.email}"
```

**Explanation — What's different:**

**Line 5:&#x20;**`send_mail(`

- Calls Django's email-sending function. The opening parenthesis begins the function arguments.

**Line 6:&#x20;**`subject=f"[Clinic] {notif.event.event_type.upper()}",`

- `subject` = The email subject.
- `f"[Clinic] {notif.event.event_type.upper()}"` = For example, `[Clinic] EMERGENCY`.
- `.upper()` = Converts the text to uppercase.

**Line 7:&#x20;**`message=notif.event.message,`

- `message` = The email body.

**Line 8:&#x20;**`from_email="clinic@example.com",`

- `from_email` = The sender's email address.

**Line 9:&#x20;**`recipient_list=[doctor.email],`

- `recipient_list` = The list of recipients.
- `[doctor.email]` = A list containing one recipient. Why a list? Because `send_mail` can send an email to multiple recipients.

**Line 10:&#x20;**`fail_silently=False,`

- `fail_silently` = Controls whether errors are suppressed. `fail` means failure, and `silently` means without reporting it.
- `= False` = Do not suppress errors. If sending fails, raise an exception.
- **Why does this matter?** If this were `True`, errors could be silently ignored, and Celery might treat the task as successful even though the email was not sent.

**Line 11:&#x20;**`)`

- Closes the `send_mail()` call.

**Lines 12–15:** Just like before: update the notification status, store the delivery time, save the changes, and return a result.

**Why isn't the email content printed in the Django terminal?**

Because `send_mail` is called by the **Worker**, not by Django's web process. `EMAIL_BACKEND = console` tells the **Worker** to print the email content. Therefore, the email appears in the **Worker's terminal**.

### **The&#x20;**`send_in_app`**&#x20;Task**

```python
@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3, retry_backoff=True)
def send_in_app(self, notification_id):
    notif = Notification.objects.get(id=notification_id)
    time.sleep(0.5)

    notif.status = Notification.Status.SENT
    notif.sent_at = timezone.now()
    notif.save(update_fields=["status", "sent_at"])
    return "In-app notification stored"
```

**Explanation:**

**Line 1:&#x20;**`def send_in_app(self, notification_id):`

- The In-App task. (The notification is only stored in the database; no actual external delivery takes place.)

**Line 2:&#x20;**`notif = Notification.objects.get(id=notification_id)`

- Retrieves the `Notification` record.

**Line 3:&#x20;**`time.sleep(0.5)`

- Waits for 0.5 seconds to simulate processing time.

**Lines 4–6:** Set the status to `sent`, store the current time, and save the record.

**Line 7:&#x20;**`return "In-app notification stored"`

- **Result:** `In-app notification stored`.

### **🔹 File 9:&#x20;**`notify/views.py`**&#x20;— Views**

```python
from django.http import JsonResponse
from django.shortcuts import render, redirect

from .models import Doctor, Event, Notification
from .tasks import dispatch_event
```

**Line-by-line explanation:**

**Line 1:&#x20;**`from django.http import JsonResponse`

- `from django.http` = From Django's HTTP package.
- `import JsonResponse` = Imports the `JsonResponse` class.
- `JsonResponse` = A JSON response. `JSON` is a simple text-based data format, and `Response` means a response.

**Line 2:&#x20;**`from django.shortcuts import render, redirect`

- `from django.shortcuts` = From Django's shortcuts package.
- `import render, redirect` = Imports two functions.
- `render` = Renders a template, converts it into HTML, and returns the response.
- `redirect` = Redirects the user to another URL.

**Line 3: Blank**

**Line 4:&#x20;**`from .models import Doctor, Event, Notification`

- Imports the three models.

**Line 5:&#x20;**`from .tasks import dispatch_event`

- Imports the `dispatch_event` task.

```python
def dashboard(request):
    doctors = Doctor.objects.prefetch_related("preferences").all()
    events = Event.objects.select_related("doctor").all()[:20]
    notifications = (
        Notification.objects
        .select_related("event", "event__doctor")
        .all()[:30]
    )

    return render(request, "notify/dashboard.html", {
        "doctors": doctors,
        "events": events,
        "notifications": notifications,
    })
```

**Line-by-line explanation:**

**Line 1:&#x20;**`def dashboard(request):`

- `def` = Defines a function.
- `dashboard` = The dashboard view.
- `request` = The HTTP request object.

**Line 2:&#x20;**`doctors = Doctor.objects.prefetch_related("preferences").all()`

- `Doctor.objects` = The manager for the `Doctor` table.
- `.prefetch_related("preferences")` = **Fetches the preferences as well, in an optimized way.** `prefetch_related` performs prefetching for related objects.
- `.all()` = Retrieves all records.
- **What does it do?** Retrieves all doctors and their preferences **efficiently**, using fewer database queries.

**Line 3:&#x20;**`events = Event.objects.select_related("doctor").all()[:20]`

- `Event.objects` = The manager for the `Event` table.
- `.select_related("doctor")` = **Fetches the related doctor at the same time.** `select_related` retrieves related objects through a database join.
- `.all()` = Retrieves all records.
- `[:20]` = Limits the result to 20 records.

**Lines 4–7:**

- `notifications = (` = Starts a grouped expression.
- `Notification.objects` = The manager for the `Notification` table.
- `.select_related("event", "event__doctor")` = Retrieves the related event and doctor together.
- `.all()[:30]` = Retrieves up to 30 records.
- `)` = Closes the expression.

**Line 8: Blank**

**Line 9:&#x20;**`return render(request, "notify/dashboard.html", {`

- `return` = Returns a value.
- `render(...)` = Renders the template.
- `request` = The HTTP request.
- `"notify/dashboard.html"` = The template path.
- `{` = Starts the context dictionary containing the data passed to the template.

**Lines 10–12:**

- `"doctors": doctors,` = Passes the `doctors` variable to the template.
- `"events": events,` = Passes the `events` variable.
- `"notifications": notifications,` = Passes the `notifications` variable.

**Line 13:&#x20;**`})`

- Closes the context dictionary and the `render()` call.

> 🔍 **Concept Review:&#x20;**`select_related`**&#x20;and&#x20;**`prefetch_related`**&#x20;— in Simple Terms**
>
> **The problem:** When you retrieve a `Notification` and want to access `notif.event.doctor.name`, Django may execute **one additional query** for `event` and **another query** for `doctor`. This can make the application slower.
>
> `select_related` = Retrieves related objects using a SQL `JOIN` in the same query. It is used for `ForeignKey` and `OneToOneField` relationships.
>
> `prefetch_related` = Retrieves related objects using separate queries and combines the results in Python. It is useful for `ManyToMany` and reverse `ForeignKey` relationships.

### **The&#x20;**`create_event`**&#x20;View**

```python
def create_event(request):
    if request.method != "POST":
        return redirect("dashboard")

    event_type = request.POST.get("event_type")
    doctor_id = request.POST.get("doctor_id")
    patient_id = request.POST.get("patient_id", "").strip() or "unknown"
    message = request.POST.get("message", "").strip()

    if not (event_type and doctor_id and message):
        return redirect("dashboard")

    event = Event.objects.create(
        event_type=event_type,
        doctor_id=doctor_id,
        patient_id=patient_id,
        message=message,
    )
    dispatch_event.delay(event.id)
    return redirect("dashboard")
```

**Line-by-line explanation:**

**Line 1:&#x20;**`def create_event(request):`

- The view responsible for creating an event.

**Line 2:&#x20;**`if request.method != "POST":`

- `if` = Checks a condition.
- `request.method` = The HTTP request method.
- `!=` = Not equal to.
- `"POST"` = The POST method.
- **In other words:** "If the request method is not POST..."

**Line 3:&#x20;**`return redirect("dashboard")`

- **"...redirect back to the dashboard."**

**Line 4: Blank**

**Line 5:&#x20;**`event_type = request.POST.get("event_type")`

- `request.POST` = The data submitted through a POST request.
- `.get("event_type")` = Retrieves the value of the `event_type` field.
- **In other words:** "Get the event type from the form."

**Line 6:&#x20;**`doctor_id = request.POST.get("doctor_id")`

- Retrieves the doctor's ID from the submitted form.

**Line 7:&#x20;**`patient_id = request.POST.get("patient_id", "").strip() or "unknown"`

- `request.POST.get("patient_id", "")` = Retrieves the field value, or an empty string if the field does not exist.
- `.strip()` = Removes leading and trailing whitespace.
- `or "unknown"` = If the result is empty, use `"unknown"` instead.
- **In other words:** The patient ID defaults to `unknown` if no value is provided.

**Line 8:&#x20;**`message = request.POST.get("message", "").strip()`

- Retrieves the message text and removes leading and trailing whitespace.

**Line 9: Blank**

**Line 10:&#x20;**`if not (event_type and doctor_id and message):`

- `not (...)` = Negates the condition inside the parentheses.
- `event_type and doctor_id and message` = All three values must be present.
- **In other words:** "If any of these fields is empty..."

**Line 11:&#x20;**`return redirect("dashboard")`

- "...redirect back to the dashboard."

**Line 12: Blank**

**Line 13:&#x20;**`event = Event.objects.create(`

- `Event.objects.create(...)` = Creates a new database record.
- In this case, it creates the event.

**Lines 14–17:**

- `event_type=event_type,` = Sets the `event_type` field.
- `doctor_id=doctor_id,` = Sets the `doctor_id` field. Since this is a `ForeignKey`, Django also allows assigning the related object's ID directly through the `_id` attribute.
- `patient_id=patient_id,` = Sets the `patient_id` field.
- `message=message,` = Sets the `message` field.

**Line 18:&#x20;**`)`

- Closes the `create()` call.

**Line 19:&#x20;**`dispatch_event.delay(event.id)`

- `dispatch_event` = The Celery task.
- `.delay(event.id)` = **Sends the task to the queue.** `delay` is a shortcut for sending a task for asynchronous execution.
- `event.id` = The event's ID.
- **What does it do?** Celery sends the task to the queue. `.delay()` returns immediately; it does not wait for the task to finish.

**Line 20:&#x20;**`return redirect("dashboard")`

- Redirects the user back to the dashboard.

### **The&#x20;**`events_json`**&#x20;View**

```python
def events_json(request):
    events = list(Event.objects.values(
        "id", "event_type", "doctor__name", "patient_id",
        "message", "dispatched", "created_at",
    )[:20])
    notifications = list(
        Notification.objects.select_related("event").values(
            "id", "event_id", "event__event_type", "channel",
            "status", "sent_at", "error",
        )[:30]
    )
    return JsonResponse({"events": events, "notifications": notifications})
```

**Line-by-line explanation:**

**Line 1:&#x20;**`def events_json(request):`

- Defines the JSON view used for polling.

**Line 2:&#x20;**`events = list(Event.objects.values(`

- `list(...)` = Converts the result into a Python list.
- `Event.objects.values(...)` = Retrieves only the specified columns, returning each record as a dictionary.
- In this case, it retrieves event data.

**Lines 3–4: The selected fields**

- `"id", "event_type", "doctor__name", "patient_id",` = The selected fields. `doctor__name` retrieves the doctor's name from the related table. The double underscore (`__`) allows Django to follow a relationship.
- `"message", "dispatched", "created_at",` = The remaining fields.

**Line 5:&#x20;**`)[:20])`

- `[:20]` = Limits the result to 20 records.
- `)` = Closes the `list()` call.

**Lines 6–12:&#x20;**`notifications`

- Works like the previous query, but retrieves data from the `Notification` model.

**Line 13:&#x20;**`return JsonResponse({"events": events, "notifications": notifications})`

- `JsonResponse(...)` = Creates a JSON response.
- `{...}` = A dictionary.
- **The entire line means:** "Convert this dictionary into a JSON response and return it."

> 🔍 **Concept Review:&#x20;**`values()`**&#x20;in Django — in Simple Terms**
>
> `values(...)` = Retrieves only the specified fields and returns them as dictionaries.
>
> **Example:** `Event.objects.values("id", "message")` → `[{"id": 1, "message": "..."}, ...]`.
>
> **Why use it?** It is useful for producing lightweight, optimized JSON responses.

> 🔍 **Concept Review:&#x20;**`__`**&#x20;(Double Underscore) in Django — in Simple Terms**
>
> `doctor__name` = Follow the `doctor` relationship and retrieve the `name` field.
>
> `event__event_type` = Follow the `event` relationship and retrieve the `event_type` field.
>
> This is a Django syntax for traversing model relationships.

### **🔹 File 10:&#x20;**`notify/urls.py`**&#x20;— App URL Routes**

```python
from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("events/create/", views.create_event, name="create_event"),
    path("json/", views.events_json, name="events_json"),
]
```

**Line-by-line explanation:**

**Line 1:&#x20;**`from django.urls import path`

- Imports the `path` function.

**Line 2:&#x20;**`from . import views`

- Imports the `views` module from the current app directory.

**Line 3: Blank**

**Line 4:&#x20;**`urlpatterns = [`

- Defines the list of URL patterns.

**Line 5:&#x20;**`path("", views.dashboard, name="dashboard"),`

- `path("", ...)` = The empty path (`/`).
- `views.dashboard` = The dashboard view.
- `name="dashboard"` = The internal name of this URL pattern.
- **In other words:** `/` → Dashboard.

**Line 6:&#x20;**`path("events/create/", views.create_event, name="create_event"),`

- `/events/create/` → The event creation view.

**Line 7:&#x20;**`path("json/", views.events_json, name="events_json"),`

- `/json/` → The JSON view.

**Line 8:&#x20;**`]`

- Closes the list.

### **🔹 File 11:&#x20;**`notify/management/commands/seed_data.py`**&#x20;— Seeding the Database**

```python
from django.core.management.base import BaseCommand

from notify.models import (
    Channel, Doctor, EventType, NotificationPreference,
)


class Command(BaseCommand):
    help = "Seed 3 doctors with different notification preferences"

    def handle(self, *args, **options):
        if Doctor.objects.exists():
            self.stdout.write(self.style.WARNING("Already seeded. Skipping."))
            return

        dr_maryam = Doctor.objects.create(
            name="Dr. Maryam Ahmadi",
            email="maryam@clinic.com",
            phone="09121111111",
            telegram_chat_id="100001",
        )
        NotificationPreference.objects.bulk_create([
            NotificationPreference(doctor=dr_maryam, event_type=EventType.EMERGENCY, channel=Channel.SMS),
            NotificationPreference(doctor=dr_maryam, event_type=EventType.EMERGENCY, channel=Channel.TELEGRAM),
            NotificationPreference(doctor=dr_maryam, event_type=EventType.EMERGENCY, channel=Channel.IN_APP),
            NotificationPreference(doctor=dr_maryam, event_type=EventType.LAB_RESULT, channel=Channel.EMAIL),
            NotificationPreference(doctor=dr_maryam, event_type=EventType.LAB_RESULT, channel=Channel.IN_APP),
            NotificationPreference(doctor=dr_maryam, event_type=EventType.APPOINTMENT, channel=Channel.IN_APP),
        ])

        dr_ali = Doctor.objects.create(...)
        NotificationPreference.objects.bulk_create([...])

        dr_sara = Doctor.objects.create(...)
        NotificationPreference.objects.bulk_create([...])

        self.stdout.write(self.style.SUCCESS(f"Created {Doctor.objects.count()} doctors"))
```

**Line-by-line explanation:**

**Line 1:&#x20;**`from django.core.management.base import BaseCommand`

- `from django.core.management.base` = From Django's management commands package.
- `import BaseCommand` = Imports the `BaseCommand` class.
- `BaseCommand` = The base command class. Every custom Django management command inherits from it.

**Line 2: Blank**

**Line 3:&#x20;**`from notify.models import (`

- Imports objects from `notify.models`.
- `(` = Starts a multiline import statement.

**Line 4:&#x20;**`Channel, Doctor, EventType, NotificationPreference,`

- Imports four models or model-related classes.

**Line 5:&#x20;**`)`

- Closes the import statement.

**Line 6: Blank**

**Line 7: Blank**

**Line 8:&#x20;**`class Command(BaseCommand):`

- `Command` = The class name. **This name is required** — Django looks for a class with this name.
- `(BaseCommand)` = Inherits from `BaseCommand`.

**Line 9:&#x20;**`help = "Seed 3 doctors with different notification preferences"`

- `help` = The command's description. This text is displayed when you run `python manage.py help`.
- `Seed` = Populate the database with initial data.

**Line 10: Blank**

**Line 11:&#x20;**`def handle(self, *args, **options):`

- `def handle(...)` = Defines the main method. Django calls this method when the management command is executed.
- `self` = Refers to the current command instance.
- `*args` = Accepts any number of positional arguments. `*` collects them.
- `**options` = Accepts any number of keyword arguments. `**` collects them.

**Line 12:&#x20;**`if Doctor.objects.exists():`

- `Doctor.objects.exists()` = Checks whether at least one doctor record exists.
- **In other words:** "If data has already been added..."

**Line 13:&#x20;**`self.stdout.write(self.style.WARNING("Already seeded. Skipping."))`

- `self.stdout.write(...)` = Writes a message to the command output.
- `self.style.WARNING(...)` = Formats the message using Django's warning style (typically yellow).
- `"Already seeded. Skipping."` = "The database has already been seeded. Skipping."

**Line 14:&#x20;**`return`

- Exits the method.

**Line 15: Blank**

**Line 16:&#x20;**`dr_maryam = Doctor.objects.create(`

- Creates a doctor record and assigns it to `dr_maryam`.

**Lines 17–20:**

- `name="Dr. Maryam Ahmadi",` = The doctor's name.
- `email="maryam@clinic.com",` = The email address.
- `phone="09121111111",` = The phone number.
- `telegram_chat_id="100001",` = The Telegram chat ID.

**Line 21:&#x20;**`)`

- Closes the `create()` call.

**Line 22:&#x20;**`NotificationPreference.objects.bulk_create([`

- `NotificationPreference.objects.bulk_create([...])` = **Creates multiple records in one operation.** `bulk` means in a batch, and `create` means to create.
- **Why use&#x20;**`bulk_create`**?** It is much faster than calling `create()` inside a loop. It can create all six records with one query instead of six separate queries.

**Lines 23–28: Six&#x20;**`NotificationPreference`**&#x20;records**

Each record specifies:

- `doctor=dr_maryam` = The doctor these preferences belong to.
- `event_type=EventType.EMERGENCY` = The event type is an emergency.
- `channel=Channel.SMS` = The notification channel is SMS.

The remaining records define Dr. Maryam's other channel preferences for emergency events, lab results, and appointments.

**Line 29:&#x20;**`])`

- Closes the list and the `bulk_create()` call.

**Line 30: Blank**

**Lines 31–33:** Create Dr. Ali and three notification preferences for him.

**Line 34: Blank**

**Lines 35–37:** Create Dr. Sara and three notification preferences for her.

**Line 38: Blank**

**Line 39:&#x20;**`self.stdout.write(self.style.SUCCESS(f"Created {Doctor.objects.count()} doctors"))`

- Displays a success message using Django's success style (typically green).
- `{Doctor.objects.count()}` = The number of doctor records. `count` returns the record count.
- **Example output:** `Created 3 doctors`.

### **🔹 File 12:&#x20;**`notify/templates/notify/dashboard.html`**&#x20;— HTML Template (Line by Line)**

```html
{% load static %}
<!DOCTYPE html>
<html>
<head>
  <title>Clinic Notifications</title>
  <link rel="stylesheet" href="{% static 'notify/style.css' %}">
</head>
<body>
  <div class="container">
    <h1>🏥 Clinic Notification System</h1>

    <div class="card">
      <h2>Create Event</h2>
      <form method="post" action="{% url 'create_event' %}">
        {% csrf_token %}
        <label>Event Type:</label>
        <select name="event_type" required>
          <option value="emergency">Emergency</option>
          <option value="lab_result">Lab Result</option>
          <option value="appointment">Appointment</option>
        </select>

        <label>Doctor:</label>
        <select name="doctor_id" required>
          {% for d in doctors %}
            <option value="{{ d.id }}">{{ d.name }}</option>
          {% endfor %}
        </select>

        <label>Patient ID:</label>
        <input type="text" name="patient_id" placeholder="e.g., P-1234">

        <label>Message:</label>
        <textarea name="message" rows="3" required></textarea>

        <button type="submit">Dispatch Event</button>
      </form>
    </div>

    <!-- Doctors section -->
    <div class="card">
      <h2>Doctors & Preferences</h2>
      {% for d in doctors %}
        <div class="doctor">
          <strong>{{ d.name }}</strong>
          <small>({{ d.email }} / {{ d.phone }}{% if d.telegram_chat_id %} / TG:{{ d.telegram_chat_id }}{% endif %})</small>
          <ul>
            {% for p in d.preferences.all %}
              <li>{{ p.event_type }} → {{ p.channel }}</li>
            {% empty %}
              <li class="muted">No preferences</li>
            {% endfor %}
          </ul>
        </div>
      {% endfor %}
    </div>

    <!-- Events section -->
    <div class="card">
      <h2>Recent Events</h2>
      <table>
        <thead>
          <tr><th>Type</th><th>Doctor</th><th>Patient</th><th>Dispatched</th></tr>
        </thead>
        <tbody id="events-body">
          {% for e in events %}
            <tr>
              <td><span class="badge {{ e.event_type }}">{{ e.event_type }}</span></td>
              <td>{{ e.doctor.name }}</td>
              <td>{{ e.patient_id }}</td>
              <td>{{ e.dispatched }}</td>
            </tr>
          {% empty %}
            <tr><td colspan="4" class="muted">No events</td></tr>
          {% endfor %}
        </tbody>
      </table>
    </div>

    <!-- Notifications section -->
    <div class="card">
      <h2>Recent Notifications</h2>
      <table>
        <thead>
          <tr><th>Channel</th><th>Status</th><th>Sent At</th><th>Error</th></tr>
        </thead>
        <tbody id="notifs-body">
          {% for n in notifications %}
            <tr>
              <td>{{ n.channel }}</td>
              <td><span class="status {{ n.status }}">{{ n.status }}</span></td>
              <td>{{ n.sent_at|default:"—" }}</td>
              <td class="muted">{{ n.error|default:"" }}</td>
            </tr>
          {% empty %}
            <tr><td colspan="4" class="muted">No notifications yet</td></tr>
          {% endfor %}
        </tbody>
      </table>
    </div>
  </div>

  <script>
    async function refresh() {
      const res = await fetch("{% url 'events_json' %}");
      const data = await res.json();

      const eventsTbody = document.getElementById("events-body");
      eventsTbody.innerHTML = data.events.length
        ? data.events.map(e => `
            <tr>
              <td><span class="badge ${e.event_type}">${e.event_type}</span></td>
              <td>${e.doctor__name}</td>
              <td>${e.patient_id}</td>
              <td>${e.dispatched}</td>
            </tr>`).join("")
        : '<tr><td colspan="4" class="muted">No events</td></tr>';

      const notifsTbody = document.getElementById("notifs-body");
      notifsTbody.innerHTML = data.notifications.length
        ? data.notifications.map(n => `
            <tr>
              <td>${n.channel}</td>
              <td><span class="status ${n.status}">${n.status}</span></td>
              <td>${n.sent_at || "—"}</td>
              <td class="muted">${n.error || ""}</td>
            </tr>`).join("")
        : '<tr><td colspan="4" class="muted">No notifications yet</td></tr>';
    }

    setInterval(refresh, 2000);
  </script>
</body>
</html>
```

**Line-by-line explanation:**

**Line 1:&#x20;**`{% load static %}`

- `{% ... %}` = A **Django template tag**. Template tags are special instructions used by Django templates.
- `load` = Loads a template library.
- `static` = The static files template library.
- **In other words:** "Load the `static` template library." Without this, `{% static %}` cannot be used.

**Line 2:&#x20;**`<!DOCTYPE html>`

- `!DOCTYPE` = Declares the document type.
- `html` = HTML5.
- **In other words:** Tells the browser that this document uses HTML5.

**Line 3:&#x20;**`<html>`

- The root element of the HTML document.

**Line 4:&#x20;**`<head>`

- The head section. It contains information about the page that is not directly displayed as page content.

**Line 5:&#x20;**`<title>Clinic Notifications</title>`

- `title` = The page title. This text appears in the browser tab.

**Line 6:&#x20;**`<link rel="stylesheet" href="{% static 'notify/style.css' %}">`

- `link` = An HTML element used to link an external resource.
- `rel="stylesheet"` = Specifies that the linked resource is a stylesheet (CSS).
- `href="..."` = Specifies the resource's address.
- `{% static 'notify/style.css' %}` = Resolves the path to the static file. Django generates the appropriate URL.
- **In other words:** Link the CSS file from the `notify` app's static directory.

**Line 7:&#x20;**`</head>`

- Closes the head section.

**Line 8:&#x20;**`<body>`

- The body section. It contains the content displayed on the page.

**Line 9:&#x20;**`<div class="container">`

- `div` = A generic container element.
- `class="container"` = Assigns the CSS class used to style this container.

**Line 10:&#x20;**`<h1>🏥 Clinic Notification System</h1>`

- `h1` = A level-one heading, usually the main page heading.

**Line 11: Blank**

**Line 12:&#x20;**`<div class="card">`

- Creates a container with the CSS class `card`, which is used to give the section a card-like appearance.

**Line 13:&#x20;**`<h2>Create Event</h2>`

- `h2` = A level-two heading.

**Line 14:&#x20;**`<form method="post" action="{% url 'create_event' %}">`

- `form` = An HTML form.
- `method="post"` = Specifies the POST request method.
- `action="{% url 'create_event' %}"` = Specifies where the form should be submitted. `{% url '...' %}` resolves a URL by its name.
- **In other words:** Submit this form using POST to `/events/create/`.

**Line 15:&#x20;**`{% csrf_token %}`

- Adds a CSRF token. It generates a hidden input field.
- **Without this:** Django rejects the POST request with a 403 error.

**Line 16:&#x20;**`<label>Event Type:</label>`

- `label` = A label describing a form field.

**Line 17:&#x20;**`<select name="event_type" required>`

- `select` = A dropdown list.
- `name="event_type"` = The form field's name.
- `required` = Makes the field mandatory.

**Lines 18–20:&#x20;**`<option value="...">...</option>`

- `option` = An option in the dropdown list.
- `value` = The value submitted with the form.
- `Emergency`, `Lab Result`, and `Appointment` = The labels displayed to the user.

**Line 21:&#x20;**`</select>`

- Closes the dropdown list.

**Line 22: Blank**

**Lines 23–24:** Similar to the previous fields, but for the `Doctor` label and its dropdown list.

**Line 25:&#x20;**`{% for d in doctors %}`

- Starts a template loop that iterates over every doctor in the `doctors` list.
- `d` = The temporary variable representing the current doctor.

**Line 26:&#x20;**`<option value="{{ d.id }}">{{ d.name }}</option>`

- `value="{{ d.id }}"` = The submitted value is the doctor's ID.
- `{{ d.name }}` = The displayed text is the doctor's name.
- `{{ ... }}` = A Django template variable. Its value is provided by the view.

**Line 27:&#x20;**`{% endfor %}`

- Ends the loop.

**Line 28:&#x20;**`</select>`

- Closes the dropdown list.

**Lines 29–33:** The `Patient ID` input field and the `Message` textarea.

- `<input type="text" name="patient_id" placeholder="e.g., P-1234">` = A text input field. `placeholder` specifies the hint displayed inside the field.
- `<textarea name="message" rows="3" required>` = A multiline text field. `rows="3"` specifies a height of three text rows.
- `</textarea>` = Closes the textarea element.

**Line 34:&#x20;**`<button type="submit">Dispatch Event</button>`

- A submit button that sends the form.

**Line 35:&#x20;**`</form>`

- Closes the form.

**Line 36:&#x20;**`</div>`

- Closes the card container.

**Lines 37–39:** The doctors section, which displays doctor information and preferences.

**Line 40:&#x20;**`{% for d in doctors %}`

- Iterates over every doctor.

**Line 41:&#x20;**`<div class="doctor-card">`

- Creates a container for the doctor's information.

**Line 42:&#x20;**`<strong>{{ d.name }}</strong>`

- `strong` = Displays the doctor's name with strong emphasis (usually bold).

**Line 43:&#x20;**`<small>({{ d.email }} / {{ d.phone }}{% if d.telegram_chat_id %} / TG:{{ d.telegram_chat_id }}{% endif %})</small>`

- `small` = Displays text in a smaller size.
- `{% if ... %} ... {% endif %}` = A conditional template block.
- **In other words:** If `telegram_chat_id` exists, display it as well.

**Line 44:&#x20;**`<ul>`

- Starts an unordered list.

**Line 45:&#x20;**`{% for p in d.preferences.all %}`

- Iterates over each preference belonging to the current doctor.
- `d.preferences.all` = Retrieves all preferences for this doctor.

**Line 46:&#x20;**`<li>{{ p.event_type }} → {{ p.channel }}</li>`

- `li` = A list item.
- Displays the event type and its corresponding notification channel.

**Line 47:&#x20;**`{% empty %}`

- Specifies what should be rendered if the loop's list is empty.

**Line 48:&#x20;**`<li class="muted">No preferences</li>`

- Displays `No preferences` when the doctor has no notification preferences.

**Line 49:&#x20;**`{% endfor %}`

- Ends the preferences loop.

**Line 50:&#x20;**`</ul>`

- Closes the unordered list.

**Line 51:&#x20;**`</div>`

- Closes the doctor's information container.

**Line 52:&#x20;**`{% endfor %}`

- Ends the loop over doctors.

**Line 53:&#x20;**`</div>`

- Closes the surrounding container.

**Continuing File 12:&#x20;**`dashboard.html`

**Line 54–58:** The events table, which follows the same general structure as the previous sections.

**Line 59:&#x20;**`<td><span class="badge {{ e.event_type }}">{{ e.event_type }}</span></td>`

- `span` = An inline HTML element used to group a small piece of content.
- `class="badge {{ e.event_type }}"` = Assigns two CSS classes: `badge` and the event type. This allows each event type to have a different color.

**Lines 60–64:** The remaining columns of the events table.

**Line 65:&#x20;**`{% empty %}`

- Specifies what to display if the events list is empty.

**Line 66:&#x20;**`<tr><td colspan="4" class="muted">No events</td></tr>`

- `colspan="4"` = Makes the cell span four columns, allowing the message to occupy the full table width.

**Lines 67–69:** The notifications table.

**Line 70:&#x20;**`<td>{{ n.sent_at|default:"—" }}</td>`

- `n.sent_at` = The notification's delivery time.
- `|default:"—"` = The Django `default` template filter. If `sent_at` is empty, display `—` instead.

**Lines 71–95:&#x20;**`<script>`**&#x20;— JavaScript**

**Line 72:&#x20;**`async function refresh() {`

- `async` = Declares an asynchronous function, allowing it to use `await`.
- `function refresh()` = Defines a function named `refresh`.

**Line 73:&#x20;**`const res = await fetch("{% url 'events_json' %}");`

- `const` = Declares a constant variable.
- `await fetch(...)` = Sends a request and waits for the response.
- `fetch` = The JavaScript function used to make an HTTP request.
- `"{% url 'events_json' %}"` = The URL of the JSON API endpoint.

**Line 74:&#x20;**`const data = await res.json();`

- `res.json()` = Parses the response body as JSON and converts it into a JavaScript object.

**Line 75: Blank**

**Line 76:&#x20;**`const eventsTbody = document.getElementById("events-body");`

- `document` = Represents the HTML document.
- `.getElementById("events-body")` = Finds the element whose ID is `events-body`.
- In this case, it retrieves the events table body.

**Line 77:&#x20;**`eventsTbody.innerHTML = data.events.length`

- `innerHTML` = The HTML content inside an element.
- `data.events.length` = The number of events returned by the API.

**Line 78: `? data.events.map(e => \``**

- `? :` = The **ternary operator**. It means: "If the condition is true, use this result; otherwise, use the other result."
- `.map(e => ...)` = Runs the specified operation for each item `e` in the array.
- The backtick (\`) starts a JavaScript **template literal**.

**Lines 79–85:** The HTML markup for each table row, populated with values such as `$DIL0` and other event properties.

**Line 86:&#x20;**`.join("")`

- Joins all the generated strings together into one string.

**Line 87:&#x20;**`: 'DIL0';`

- Specifies what to display if the list is empty.

**Lines 88–95:** The same process is repeated for notifications.

**Line 96: Blank**

**Line 97:&#x20;**`setInterval(refresh, 2000);`

- `setInterval(f, ms)` = Calls function `f` every `ms` milliseconds.
- Here, `refresh` is called every 2,000 milliseconds (2 seconds).

### **🔹 File 13:&#x20;**`notify/static/notify/style.css`

```css
body {
    font-family: sans-serif;
    background: #f5f7fa;
    margin: 0;
    padding: 20px;
}

.card {
    background: white;
    border-radius: 8px;
    padding: 20px;
    margin-bottom: 20px;
    box-shadow: 0 1px 4px rgba(0, 0, 0, 0.08);
}

.badge.emergency { background: #d32f2f; }
.badge.lab_result { background: #f57c00; }
.badge.appointment { background: #1976d2; }

.status.queued { background: #888; }
.status.sent { background: #2e7d32; }
.status.failed { background: #c62828; }
```

**Line-by-line explanation:**

**Line 1:&#x20;**`body {`

- `body` = Selects the page's main content element.
- `{` = Starts the CSS declaration block.

**Line 2:&#x20;**`font-family: sans-serif;`

- `font-family` = Specifies the font family used by the element.
- `sans-serif` = Uses a sans-serif font, such as Arial.

**Line 3:&#x20;**`background: #f5f7fa;`

- `background` = Sets the element's background.
- `#f5f7fa` = A very light blue-gray color.

**Line 4:&#x20;**`margin: 0;`

- `margin` = Controls the outer spacing around an element.
- `0` = Removes the outer margin.

**Line 5:&#x20;**`padding: 20px;`

- `padding` = Controls the inner spacing between an element's content and its border.
- `20px` = Adds 20 pixels of inner spacing.

**Line 6:&#x20;**`}`

- Closes the CSS declaration block.

**Lines 8–14:&#x20;**`.card { ... }`

- `.card` = Selects elements with the `card` CSS class.
- `background: white;` = Sets a white background.
- `border-radius: 8px;` = Rounds the corners by 8 pixels.
- `padding: 20px;` = Adds 20 pixels of inner spacing.
- `margin-bottom: 20px;` = Adds 20 pixels of space below the element.
- `box-shadow: 0 1px 4px rgba(0, 0, 0, 0.08);` = Adds a subtle shadow.

**Line 16:&#x20;**`.badge.emergency { background: #d32f2f; }`

- `.badge.emergency` = Selects an element that has both the `badge` and `emergency` classes.
- `#d32f2f` = A dark red color.

**Line 17:&#x20;**`.badge.lab_result { background: #f57c00; }`

- Sets the background color of the `lab_result` badge to orange.

**Line 18:&#x20;**`.badge.appointment { background: #1976d2; }`

- Sets the background color of the `appointment` badge to blue.

**Line 20:&#x20;**`.status.queued { background: #888; }`

- Sets the background color of the `queued` status to gray.

**Line 21:&#x20;**`.status.sent { background: #2e7d32; }`

- Sets the background color of the `sent` status to dark green.

**Line 22:&#x20;**`.status.failed { background: #c62828; }`

- Sets the background color of the `failed` status to red.

## **🚀 Part 5: Running and Testing the Project**

### **Terminal 1 — Setup**

```powershell
cd projects/17-multichannel-notifications
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_data
```

**Expected output:**

```powershell
Created 3 doctors, 10 preferences
```

### **Terminal 2 — Django Development Server**

```powershell
python manage.py runserver 8002
```

### **Terminal 3 — Worker for the&#x20;**`critical`**&#x20;Queue**

```powershell
celery -A config worker -Q critical --loglevel=info --pool=solo -n critical@%h
```

### **Terminal 4 — Worker for the&#x20;**`default`**&#x20;and&#x20;**`low`**&#x20;Queues**

```powershell
celery -A config worker -Q default,low --loglevel=info --pool=solo -n default_low@%h
```

## **🧪 Part 6: Tests**

### **Test 1 — Emergency Notification for Dr. Maryam**

1. Open `http://127.0.0.1:8002/`.
2. **Event Type:** `Emergency`
3. **Doctor:** `Dr. Maryam Ahmadi`
4. **Patient:** `P-1234`
5. **Message:** `Patient #P-1234 has critical blood pressure!`
6. Click **Dispatch Event**.

**Expected output in the&#x20;**`critical`**&#x20;terminal:**

Three output lines should appear:

- `[SMS]`
- `[TELEGRAM]`
- `succeeded: 'In-app notification stored'`

**Expected result on the dashboard:**

Three notifications should appear:

- `sms`
- `telegram`
- `in_app`

All three should have the `sent` status.

### **Test 2 — Lab Result Notification for Dr. Ali**

**Expected output in the&#x20;**`default,low`**&#x20;terminal:**

The email content should be printed in the terminal.

### **Test 3 — Appointment Notification for Dr. Sara**

**Expected result:**

One `in_app` notification with the `sent` status should be processed through the `low` queue.

## **✅ Part 7: Success Checklist**

- `memurai-cli ping` returns `PONG`.
- `python manage.py migrate` completes without errors.
- `python manage.py seed_data` creates 3 doctors and 10 preferences.
- All three terminals are running.
- Test 1 (Emergency — Maryam): 3 notifications with the `sent` status.
- Test 2 (Lab Result — Ali): 1 email notification with the `sent` status.
- Test 3 (Appointment — Sara): 1 `in_app` notification with the `sent` status.
- The dashboard refreshes every 2 seconds.

## **🧠 Part 8: Summary**

### **What Did This Project Teach Us?**

1. **Fan-out** — One event distributed across multiple channels.
2. **Priority queues** — `critical`, `default`, and `low`.
3. **Explicit routing with&#x20;**`apply_async(queue=...)`**.**
4. **Idempotency** — `unique_together` combined with `get_or_create`.
5. **Automatic retries** — `autoretry_for`, `max_retries`, and `retry_backoff`.
6. **Django models** — `ForeignKey`, `TextChoices`, and `unique_together`.
7. `select_related`**&#x20;and&#x20;**`prefetch_related`**.**
8. **CSRF tokens.**
9. **Polling** — Live UI updates.
10. `bulk_create` — Creating multiple database records in a single batch.

## **⚠️ Part 9: Security Note**

| Setting              | Current Configuration (Development) | Required Configuration (Production)        |
| -------------------- | ----------------------------------- | ------------------------------------------ |
| `SECRET_KEY`         | Default value                       | Randomly generated secret stored in `.env` |
| `DEBUG`              | `True`                              | `False`                                    |
| `TELEGRAM_BOT_TOKEN` | Stored directly in the code         | Stored only in `.env`                      |
| Redis authentication | Not configured                      | Password authentication + `bind 127.0.0.1` |
| SMS API              | Simulated                           | Kavenegar / Twilio                         |

**When will we cover these topics?**

Lessons 28–32 (the deployment chapter).

## **⏭ Part 10: Next Lesson**

**Lesson 18 — Web Scraping Pipeline**

File: `fa/18-web-scraping-pipeline/README.md`

**Before moving on to the next lesson:**

Rebuild Project 17 from scratch and **type the code yourself**.
