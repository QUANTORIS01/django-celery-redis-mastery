[🇮🇷 فارسی](/fa/22-rate-limiting-locks-ad-serving/README.md)

# Lesson 22 — Rate Limiting + Locks + Ad Serving

## 🎯 Goal of This Lesson

By the end of this lesson:

- You will understand what **Rate Limiting** (restricting the request rate) is and why every real platform needs it.
- You will learn how a **Distributed Lock** prevents concurrent processing.
- You will learn what **Frequency Capping** (a display limit) is and how to implement it with Redis.
- You will learn the **Lua language** from scratch: why it exists, how it works, and how it makes multi-step code **atomic**.
- You will learn **every line of every file**, word by word, along with the **purpose** of each part.
- You will implement **6 real ad types**: banner, Pre-roll video, Mid-roll video, audio, Interstitial, and Native.
- You will learn **real HTML5 players**, not fake demo buttons.
- You will build a **custom dashboard** with Chart.js charts and a statistics table.
- Since this is the **last lesson of the mini-projects chapter**, we will fully review **Celery + Redis + Lua** through an **engaging story scenario**.

---

## 🧠 Part 1: What Is This Project?

### Imagine...

You run an **online advertising platform**. An advertising company tells you: "We want to show our ads to users, but **not every single time a page is opened**!"
We have **three strict rules**:

1. **Rate Limiting**: each IP (the user's internet address) may send at most **60 requests per minute**. Anything beyond that → the response is `429 Too Many Requests` (meaning "you are sending too many requests, slow down").
2. **Frequency Capping**: each user sees each ad at most **3 times per hour**. Beyond that → the ad is not shown.
3. **Distributed Lock**: if two Workers (background processes) try to show the same ad at the same time, **only one** wins. The other is rejected.

### What Is the Problem? (And Why Do We Need All These Tools?)

**1. Without Rate Limiting:** a bot can send 10,000 requests in 1 second → the server crashes or the traffic bill explodes.

**2. Without Frequency Capping:** a user sees **the same ad 50 times** → stops clicking → CTR (click-through rate) drops to zero → the advertiser's money is wasted.

**3. Without a Lock:** two Workers see the ad at the same time → the advertiser's budget is charged twice → unfair to the advertiser.

**4. Without atomicity:** Python code does "read → check → increment" → another request slips in between "read" and "increment" → both see "0" → both write "1" → wrong! **This is where Lua comes in.**

### An Everyday Story

Imagine you own a **grocery store**. A customer wants to buy **10 kilos of seeds**. If another customer shows up at the same moment, both might take it → **double**. The simple solution: a **lock** on the cash register. Whoever gets the lock finishes their business first. **This is exactly a Distributed Lock.** On an advertising platform, this lock prevents an ad from being **served twice**.

### Where Is This Project Used in the Job Market?

Every **Ad Tech** (advertising technology) / **SaaS** (software as a service) platform that displays ads follows this same pattern:

- **Ad Tech**: Google Ads, Meta Ads, programmatic platforms
- **Online stores**: sponsored products, discount banners
- **Media**: YouTube Pre-roll/Mid-roll, Spotify audio ads
- **Mobile apps**: Interstitial (in-between screen), rewarded video
- **Blogs/news**: Native Ads (ads that look like content), sidebar banners

**They all share one pattern:** "request → check Rate → check Frequency → lock → check budget → serve".

---

## 🛠️ Part 2: What Are We Building?

### Domain Models (`ads/models.py`)

A **model** means a "database table". Each model = one table.

1. **`Ad`**: an advertising campaign: title, type, placement, budget, caps, media.
2. **`AdImpression`**: every time an ad is shown, a row is recorded here: user, IP, cost, click, skip, completion.
3. **`DailyAdStat`**: aggregated daily statistics (filled by Beat, the Celery scheduler).

### Redis Services (`ads/services/`)

- **`redis_client.py`**: shared Redis connection (database number 3).
- **`rate_limiter.py`**: Sliding Window using Lua + Sorted Set.
- **`lock.py`**: SET NX EX + release with Lua.
- **`frequency_capper.py`**: INCR + EXPIRE per user and per ad.
- **`ad_selector.py`**: atomic selection and serving (lock → frequency → budget → record impression).

### Celery Tasks (`ads/tasks.py`)

1. **`record_click`**: records a click asynchronously (the user does not wait).
2. **`aggregate_daily_stats`**: hourly Beat: yesterday's statistics → `DailyAdStat`.
3. **`cleanup_old_impressions`**: daily Beat: deletes impressions older than 90 days.

### UI (User Interface)

- **`home.html`**: 3 ad slots (top/middle/bottom).
- **`blog.html`**: 4 slots (top/middle/sidebar/bottom).
- **`video.html`**: real HTML5 player with Pre-roll + Mid-roll.
- **`audio.html`**: real audio player with Mid-roll.
- **`app_simulator.html`**: locked app; unlocked by watching an ad or going premium.
- **`dashboard.html`**: 6 cards + 3 Chart.js charts + per-ad table.

---

## 🧰 Part 3: Prerequisites

### 1. `Python 3.10` or higher

```powershell
python --version
```

**Expected:** something like `Python 3.14.0`.

### 2. A running `Redis`

```powershell
memurai-cli ping
```

**Expected:** `PONG`. If not, open PowerShell **as Administrator** and run:
`Start-Service Memurai`

### 3. `Django 5.2.8` or higher

⚠️ If you use `Python 3.14`, `Django 5.0.x` crashes (error `AttributeError: 'super' object has no attribute 'dicts'`). So `Django` must be `>=5.2.8`.

### 4. Windows: run the `Celery Worker` with `--pool=solo`

⚠️ On Windows, the default `Worker` pool (`prefork`) does not work. You must use `--pool=solo`. This means "one worker, one task at a time".

---

## 📚 Part 4: Full Review of Celery + Redis + Lua (Restaurant Scenario)

Since this is the **last lesson of the mini-projects chapter**, let's review everything with a simple scenario. After this we move on to the big website projects, where these foundations are **vital**.

### 🍽️ Scenario: The "Django Kitchen" Restaurant

Imagine a busy restaurant called **"Django Kitchen"**. Customers come in and order, cooks prepare the food, and the manager does the planning.

**Main characters:**

| Restaurant role | Django/Celery equivalent | Where in this project |
|---------------|-----------------------|----------------|
| **Customer** | User | Whoever opens the site |
| **Waiter** | Celery Task | `record_click` |
| **Cook** | Celery Worker | Processes the tasks |
| **Shift manager** | Celery Beat | `aggregate_daily_stats` |
| **Order board** | Broker (Redis DB 0) | Task queue |
| **Ready board** | Result Backend (Redis DB 1) | Task results |
| **Fridge** | Django Cache (Redis DB 2) | General cache |
| **Ad shelf** | Redis DB 3 | Rate Limit + Lock + Frequency |
| **Doorman** | Rate Limiter | `rate_limiter.py` |
| **"Busy" sign** | Distributed Lock | `lock.py` |
| **"How many times you've seen it" notebook** | Frequency Capper | `frequency_capper.py` |
| **Multitasking cook** | Lua Script | `rate_limiter.py`, `lock.py`, `frequency_capper.py` |

---

### 1) What Is Celery? (The Waiter)

**Celery** is a **task queue**. A task is a "job". When a user clicks, instead of doing the work ourselves inside the `request`, we hand it to the **waiter** and say "go give this to the cook".

```python
from ads.tasks import record_click  # in views.py or anywhere else

record_click.delay(impression_id)   # → the waiter takes the order to the cook
```

`.delay()` means "don't do it right now, just register the order and come back". It returns **immediately**. The user is not blocked. The cook (Worker) picks up the order later and cooks it.

### 2) What Is Redis? (The Multi-purpose Storeroom)

**Redis** is a very fast **key-value database**: everything is stored in **memory (RAM)**, not on disk. Its speed is on the order of **microseconds**.

**Why is it vital for this project?** Because operations that must be **fast and atomic** (checking a counter, acquiring a lock, updating a sliding window) become slow on disk. Redis lives in memory → microseconds.

### 3) The Redis Data Structures We Use

Redis has several **data structures**. We use 3 of them:

| Structure | Simple definition | In this project | Key commands |
|--------|-----------|--------------|--------------|
| **String** | A single value | Lock (`SET NX EX`) | `SET`, `GET`, `DEL` |
| **String** (counter) | A number | Frequency counter | `INCR`, `EXPIRE` |
| **Sorted Set** | A list with "scores" | Rate Limiter sliding window | `ZADD`, `ZREMRANGEBYSCORE`, `ZCARD` |

**Everyday example for Sorted Set:** imagine a **ladder** where every step has a **time**. You can say "break every step whose time is older than 60 seconds". Redis does exactly this with `ZREMRANGEBYSCORE`. `ZCARD` tells you "how many steps are left?".

### 4) What Is Lua? (The Atomic Multitasking Cook)

**Lua** is a **very small programming language** with only around 20 keywords. **Redis has a built-in Lua interpreter.**

**Why is it vital?** Because when you send a Lua script to Redis (with the `EVAL` command), Redis runs **the whole script as a single atomic operation**. That means **no other command can jump into the middle of it.**

#### The Problem Without Lua (Race Condition)

Suppose we want to say "if the counter is < 3, add one to it". In Python we would write:

```python
count = redis.get("counter")       # ① read
if int(count) < 3:                  # ② check
    redis.incr("counter")           # ③ increment
```

**If two requests arrive at the same time:**

| Time | Request A | Request B | Counter |
|------|-----------|-----------|---------|
| 1 | `get` → 0 | | 0 |
| 2 | | `get` → 0 | 0 |
| 3 | check: 0 < 3 ✓ | | 0 |
| 4 | | check: 0 < 3 ✓ | 0 |
| 5 | `incr` → 1 | | 1 |
| 6 | | `incr` → 2 | 2 |

**Result:** both requests "succeeded", although only one should have! This is called a **Race Condition**. It is **the classic problem of concurrent systems.**

#### The Solution with Lua (Atomic)

With Lua, **the whole ①②③ logic is sent to Redis as one block**. Redis guarantees that **no other request** enters while this block is running. Request A runs the entire block, and only then does request B start. **They never get mixed up.**

```lua
-- Lua script
local count = tonumber(redis.call('GET', KEYS[1]) or '0')
if count >= 3 then
    return 0
end
redis.call('INCR', KEYS[1])
return 1
```

**Line-by-line meaning:**

- `local count = ...`: creates a local variable named `count`.
- `redis.call('GET', KEYS[1])`: tells Redis "read the value of the first key". `KEYS[1]` = "the first key you sent from Python".
- `or '0'`: if the key does not exist, use the default value `'0'`.
- `tonumber(...)`: converts the string to a number.
- `if count >= 3 then return 0 end`: if it is 3 or more, return "0" (meaning "no, you are not allowed").
- `redis.call('INCR', KEYS[1])`: adds one to the counter.
- `return 1`: returns "1" (meaning "yes, success").

#### The Vending Machine Analogy

Imagine a **vending machine**. You insert a coin, press a button, and get a snack. If someone could steal your coin **between "inserting the coin" and "getting the snack"**, everything would break. That is why a vending machine performs **all the steps as one atomic operation**. **Lua in Redis is just like a vending machine: the whole block runs in one go, and nobody can jump into the middle.**

#### The 3 Lua Scripts of This Project

**1) Rate Limiter (sliding window):**

```lua
redis.call('ZREMRANGEBYSCORE', key, 0, now - window)   -- ① remove old entries

local count = redis.call('ZCARD', key)     -- ② count

if count >= limit then return 0 end     -- ③ check

-- ④ add the new one
redis.call('ZADD', key, now, member)
redis.call('PEXPIRE', key, window)
return 1
```

**Meaning:** "delete every entry older than 60 seconds → how many are left? → if it is at or above the limit, reject → otherwise add this new request → set an expiry → success"

**2) Releasing the lock:**

```lua
if redis.call('get', KEYS[1]) == ARGV[1] then
    return redis.call('del', KEYS[1])
end
return 0
```

**Meaning:** "if the key's value equals my token (meaning I own the lock), delete it. Otherwise, do nothing." This prevents someone from accidentally releasing another owner's lock.

**3) Frequency Capper:**

```lua
local current = tonumber(redis.call('GET', key) or '0')
if current >= cap then return 0 end
current = redis.call('INCR', key)
if current == 1 then
    redis.call('EXPIRE', key, window)
end
return 1
```

**Meaning:** "read → check → if below the cap, increment → if it is the first time, set an expiry → success"

---

## 📦 Part 5: Required Packages

| Package | Purpose |
|------|------|
| `Django>=5.2.8,<5.3` | Web framework. Ready-made tools for models, views, templates, `admin`. |
| `celery==5.4.0` | **Task queue** library. Sends work to the background. |
| `redis>=6.1.0` | **`Redis` client** for Python. The interface through which Python talks to `Redis`. |
| `packaging==24.2` | A small library for **comparing versions** (required by `Celery`). |

> 💡 **Note:** no new package is installed in this project. You have seen all of them before. What is new is the **Lua concept**, fully explained in the previous part.

---

## 📁 Part 6: Project Structure (and the Purpose of Each File)

### Overall Structure

```text
22-rate-limiting-locks-ad-serving/
├── requirements.txt
├── manage.py
├── config/
│   ├── __init__.py
│   ├── celery.py
│   ├── settings.py
│   └── urls.py
└── ads/
    ├── models.py
    ├── admin.py
    ├── apps.py
    ├── tasks.py
    ├── views.py
    ├── urls.py
    ├── services/
    │   ├── redis_client.py
    │   ├── rate_limiter.py
    │   ├── lock.py
    │   ├── frequency_capper.py
    │   └── ad_selector.py
    ├── management/commands/
    │   └── seed_ads.py
    ├── templates/ads/
    │   ├── base.html
    │   ├── home.html
    │   ├── blog.html
    │   ├── video.html
    │   ├── audio.html
    │   ├── app_simulator.html
    │   └── dashboard.html
    ├── templates/registration/
    │   └── login.html
    └── static/ads/
        ├── ads.css
        └── ads.js
```

### 🎯 Purpose of Each File

| File / folder | Purpose |
|-------------|-----|
| `config/` | Project configuration. Where `Django` and `Celery` read from. |
| `config/__init__.py` | Makes sure **`Celery` is loaded as soon as `Django` starts**. |
| `config/celery.py` | **The brain of `Celery`**. Settings, `Redis` connection, task `autodiscover`. |
| `config/settings.py` | Full settings: queues, `CACHES`, `AD_REDIS_URL`, `AD_RATE_LIMIT_PER_MINUTE`, `Beat`. |
| `config/urls.py` | **Map of the main `URL`s** + serving `media`. |
| `ads/apps.py` | App configuration. |
| `ads/models.py` | Three models: `Ad`, `AdImpression`, `DailyAdStat`. |
| `ads/admin.py` | Registers the models in the admin. |
| `ads/tasks.py` | **Heart of the project**: `record_click`, `aggregate_daily_stats`, `cleanup_old_impressions`. |
| `ads/views.py` | `UI` views + `API` + dashboard. |
| `ads/urls.py` | `URL`s of the `ads` app. |
| **`ads/services/`** | **`Redis` services + ad selector**. |
| `ads/services/redis_client.py` | Shared `Redis` connection. |
| `ads/services/rate_limiter.py` | **Rate Limiter** with `Lua` + `Sorted Set`. |
| `ads/services/lock.py` | **Distributed Lock** with `SET NX EX` + `Lua`. |
| `ads/services/frequency_capper.py` | **Frequency Capper** with `INCR` + `Lua`. |
| `ads/services/ad_selector.py` | **Ad selector**: lock → frequency → budget → record impression. |
| `ads/management/commands/seed_ads.py` | **Demo data**: 12 real ads. |
| **`ads/templates/`** | `HTML` templates. |
| `base.html` | Base template. |
| `home.html` | 3 ad slots. |
| `blog.html` | 4 ad slots. |
| `video.html` | Real player with `pre-roll` + `mid-roll`. |
| `audio.html` | Real audio player with `mid-roll`. |
| `app_simulator.html` | Locked app; unlocked by an ad or premium. |
| `dashboard.html` | 6 cards + 3 charts + per-ad table. |
| `registration/login.html` | Login form. |
| **`ads/static/`** | Raw `CSS` and `JS`. |

---

## 🛠️ Part 7: Building the Project, Step by Step

### Step 1: Folder and venv

```powershell
cd projects
mkdir 22-rate-limiting-locks-ad-serving
cd 22-rate-limiting-locks-ad-serving
python -m venv .venv
.venv\Scripts\Activate.ps1
```

| Command | Explanation |
|-------|-------|
| `cd projects` | "Go into the `projects` folder". `cd` = `Change Directory`. |
| `mkdir 22-rate-limiting-locks-ad-serving` | "Create a new folder". `mkdir` = `Make Directory`. |
| `cd 22-...` | "Go into the new folder". |
| `python -m venv .venv` | "Create a virtual environment". `python` = Python. `-m` = `module`. `venv` = `virtual environment`. `.venv` = the folder name. |
| `.venv\Scripts\Activate.ps1` | "Activate the virtual environment". From now on every `pip install` goes into `.venv`. |

### Step 2: Create the project and the app

```powershell
django-admin startproject config .
python manage.py startapp ads
```

| Command | Explanation |
|-------|-------|
| `django-admin startproject config .` | "A Django project named `config` in this folder". The dot (`.`) = "right here". |
| `python manage.py startapp ads` | "Create the `ads` app". Responsible for everything about ads. |

### Step 3: Extra folders

```powershell
mkdir ads\services
mkdir ads\management
mkdir ads\management\commands
mkdir ads\templates\ads
mkdir ads\templates\registration
mkdir ads\static\ads

type nul > ads\services\__init__.py
type nul > ads\management\__init__.py
type nul > ads\management\commands\__init__.py
type nul > ads\urls.py
type nul > ads\views.py
```

| Command | Explanation |
|-------|-------|
| `mkdir ads\services` | "Services folder". `Redis` logic + selector. |
| `mkdir ads\management` | "Management folder". Command-line commands. |
| `mkdir ads\management\commands` | "`commands` subfolder". Each file is one command. |
| `mkdir ads\templates\ads` | "Templates folder". Inside the app itself. |
| `mkdir ads\templates\registration` | "`registration` folder". `Django` looks here for the login form by itself. |
| `mkdir ads\static\ads` | "`static` folder". |
| `type nul > ...\__init__.py` | "Create an empty file". Python needs every folder to have an `__init__.py` to be recognized as a "package". |
| `type nul > ads\urls.py` | "An empty `urls.py` file". |

---

## 💻 Part 8: The Code, Line by Line

### 🔹 File 1: `requirements.txt`

```text
Django>=5.2.8,<5.3
celery==5.4.0
redis>=6.1.0
packaging==24.2
```

| Line | Explanation |
|-----|-------|
| `Django>=5.2.8,<5.3` | `Django` = the framework name; `>=` = "greater than or equal"; `5.2.8` = minimum version; `,` = "and"; `<5.3` = "less than 5.3". **Why a range?** Because 5.2.8 is compatible with `Python 3.14`, but 5.3 might change behavior. |
| `celery==5.4.0` | `celery` = the task queue library; `==` = "exactly equal"; `5.4.0` = version. |
| `redis>=6.1.0` | `redis` = the `Redis` client; `>=` = "this or higher". |
| `packaging==24.2` | `packaging` = version comparison (required by `Celery`). |

---

### 🔹 File 2: `config/__init__.py`

**🎯 Purpose:** makes sure **`Celery` is loaded as soon as `Django` starts**. Without it, `Celery` does not know where the tasks are.

```python
from .celery import app as celery_app

__all__ = ("celery_app",)
```

| Line | Explanation |
|-----|-------|
| `from .celery import app as celery_app` | `from .celery` = "from the `celery.py` file in this folder" (the dot means "this folder"). `import app` = "import the `app` object". `as celery_app` = "call it by the new name `celery_app`". |
| `__all__ = ("celery_app",)` | `__all__` = "all" (a standard Python variable with two underscores before and after). `= (...)` = "equals a tuple". `("celery_app",)` = "a one-element tuple". **The comma is vital!** Without it, Python treats these as plain parentheses. |

**Why here?** When `Django` starts, it runs the `config` folder's `__init__.py` **before anything else**. We use this opportunity to switch `Celery` on.

---

### 🔹 File 3: `config/celery.py`

**🎯 Purpose:** **the brain of `Celery`**. Before doing anything, `Celery` must know where its settings are, where its tasks are, and how to connect to `Redis`.

```python
"""Celery app for the Ad Serving pipeline."""

import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

app = Celery("config")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

app.conf.broker_connection_retry_on_startup = True
```

| Line | Explanation |
|-----|-------|
| `"""Celery app for..."""` | A docstring (descriptive text). Python ignores it, but it is good for documentation. |
| `import os` | `import` = "bring in". `os` = `Operating System`. **Purpose:** access to the operating system's **environment variables**. |
| `from celery import Celery` | `from celery` = from the `celery` package. `import Celery` = import a **class** named `Celery`. |
| `os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")` | `os.environ` = "the operating system's environment variables". `.setdefault(...)` = "set it, but if it already exists, leave it alone". `"DJANGO_SETTINGS_MODULE"` = the key name. `"config.settings"` = the value = "the `config/settings.py` file". **Why is it vital?** `Celery` starts **before** `Django`, so `Django` is not there yet to tell it where the settings are. |
| `app = Celery("config")` | `app` = variable name. `Celery("config")` = "create an instance of the `Celery` class named `"config"`". |
| `app.config_from_object("django.conf:settings", namespace="CELERY")` | `config_from_object` = "read your settings from this source". `"django.conf:settings"` = "from Django's `settings.py`". `namespace="CELERY"` = "only keys starting with `CELERY_`". **Why only `CELERY_`?** Because `settings.py` has many other settings (`SECRET_KEY`, `DEBUG`). |
| `app.autodiscover_tasks()` | "Go and find the tasks yourself". `Celery` looks for a `tasks.py` file in every installed app. **Without this line** `Celery` does not know the tasks. |
| `app.conf.broker_connection_retry_on_startup = True` | `app.conf` = "`Celery` configuration". `broker_connection_retry_on_startup` = "retry connecting to the `Broker` at startup". `= True` = "enable". |

> 🔍 **Concept: Broker**
>
> **Broker** = the "queue". The place where tasks **wait to be executed**.
>
> **Everyday example:** a mailbox. Letters stay in it until the mail carrier arrives.
>
> **In this project:** `Redis` database 0 = `Broker`.

---

### 🔹 File 4: `config/settings.py`

**🎯 Purpose:** settings for the whole project. `Django` and `Celery` read from here. New compared to previous lessons: `CACHES`, `AD_REDIS_URL`, `AD_RATE_LIMIT_PER_MINUTE`, `AD_FREQUENCY_WINDOW_SECONDS`, `AD_FREQUENCY_CAP`, `AD_LOCK_TTL_SECONDS`, the `ads` queue, and `Beat` for aggregation and cleanup.

```python
"""Django settings for Ad Serving + Rate Limiting project."""

from pathlib import Path

from kombu import Queue

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = "django-insecure-ad-serving-dev-key"
DEBUG = True
ALLOWED_HOSTS = ["127.0.0.1", "localhost"]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "ads",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Tehran"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

LOGIN_URL = "/accounts/login/"
LOGIN_REDIRECT_URL = "/dashboard/"
LOGOUT_REDIRECT_URL = "/accounts/login/"

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

# Redis cache for dashboard/views
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.redis.RedisCache",
        "LOCATION": "redis://127.0.0.1:6379/2",
    }
}

# Dedicated Redis DB for ad serving services
AD_REDIS_URL = "redis://127.0.0.1:6379/3"

# Rate limiting: max requests per IP per minute for ad API
AD_RATE_LIMIT_PER_MINUTE = 60

# Frequency capping defaults
AD_FREQUENCY_WINDOW_SECONDS = 3600
AD_FREQUENCY_CAP = 3

# Distributed lock TTL
AD_LOCK_TTL_SECONDS = 5

# Celery
CELERY_BROKER_URL = "redis://127.0.0.1:6379/0"
CELERY_RESULT_BACKEND = "redis://127.0.0.1:6379/1"
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = TIME_ZONE
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True

CELERY_TASK_QUEUES = (
    Queue("default"),
    Queue("ads"),
)
CELERY_TASK_DEFAULT_QUEUE = "default"

CELERY_TASK_ROUTES = {
    "ads.tasks.record_click": {"queue": "ads"},
    "ads.tasks.aggregate_daily_stats": {"queue": "default"},
    "ads.tasks.cleanup_old_impressions": {"queue": "default"},
}

CELERY_WORKER_PREFETCH_MULTIPLIER = 1
CELERY_TASK_TRACK_STARTED = True
CELERY_TASK_ACKS_LATE = True
CELERY_RESULT_EXPIRES = 3600

CELERY_BEAT_SCHEDULE = {
    "aggregate-ad-stats-hourly": {
        "task": "ads.tasks.aggregate_daily_stats",
        "schedule": 3600.0,
    },
    "cleanup-old-ad-impressions-daily": {
        "task": "ads.tasks.cleanup_old_impressions",
        "schedule": 86400.0,
    },
}
```

| Line | Explanation |
|-----|-------|
| `from pathlib import Path` | `pathlib` = the path library. `Path` = the modern replacement. |
| `from kombu import Queue` | `kombu` = the queue library used by `Celery`. `Queue` = the queue class. |
| `BASE_DIR = ...` | "Project root folder". |
| `SECRET_KEY = "..."` | "Security key". Used to sign `session` and `CSRF`. |
| `DEBUG = True` | "Development mode". |
| `ALLOWED_HOSTS = [...]` | "Allowed hosts". |
| `INSTALLED_APPS = [...]` | "Installed apps". Includes `ads` (our app). |
| `MIDDLEWARE = [...]` | "Middleware". Layers between `request` and `response`. |
| `ROOT_URLCONF` | "Main `URL` file". |
| `TEMPLATES = [...]` | "HTML template settings". `APP_DIRS: True` = "look in each app's `templates` folder". |
| `WSGI_APPLICATION` | "`WSGI` entry point". |
| `DATABASES = {...}` | "Database settings". `sqlite3` = "file database". |
| `AUTH_PASSWORD_VALIDATORS = [...]` | "Password validators". |
| `LANGUAGE_CODE = "en-us"` | "Default language". |
| `TIME_ZONE = "Asia/Tehran"` | "Time zone". |
| `USE_I18N = True` | "Multi-language support". |
| `USE_TZ = True` | "Store times with `timezone`". |
| `STATIC_URL = "static/"` | "`URL` for `static` files". |
| `STATIC_ROOT` | "Where `static` files are collected in `production`". |
| `DEFAULT_AUTO_FIELD` | "Default primary key type". |
| `LOGIN_URL = "/accounts/login/"` | "`URL` of the login page". |
| `LOGIN_REDIRECT_URL = "/dashboard/"` | "Where to go after login". |
| `LOGOUT_REDIRECT_URL = "/accounts/login/"` | "Where to go after `logout`". |
| `MEDIA_URL = "/media/"` | "`URL` for `media` files". |
| `MEDIA_ROOT = BASE_DIR / "media"` | "Physical path on disk". |
| `CACHES = {...}` | **"Cache settings"**. `LOCATION: redis://127.0.0.1:6379/2` = "database 2". |
| `AD_REDIS_URL = "redis://127.0.0.1:6379/3"` | **"Dedicated database of the ads app"**. Database 3. |
| `AD_RATE_LIMIT_PER_MINUTE = 60` | **"Rate limit"**. Each `IP` at most 60 requests per minute. |
| `AD_FREQUENCY_WINDOW_SECONDS = 3600` | **"Default frequency window"**. 1 hour. |
| `AD_FREQUENCY_CAP = 3` | **"Default frequency cap"**. 3 times. |
| `AD_LOCK_TTL_SECONDS = 5` | **"Lock duration"**. 5 seconds. |
| `CELERY_BROKER_URL = "..."` | "`Broker` address". Database 0. |
| `CELERY_RESULT_BACKEND = "..."` | "`Result Backend` address". Database 1. |
| `CELERY_ACCEPT_CONTENT = ["json"]` | "Accept only `JSON`". |
| `CELERY_TASK_SERIALIZER = "json"` | "Tasks as `JSON`". |
| `CELERY_RESULT_SERIALIZER = "json"` | "Results as `JSON`". |
| `CELERY_TIMEZONE = TIME_ZONE` | "Same time zone as `Django`". |
| `CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True` | "If the `Broker` connection fails at startup, try again". |
| `CELERY_TASK_QUEUES = (...)` | "List of queues". |
| `Queue("default"),` | "Default queue". |
| `Queue("ads"),` | **"Ads queue"**. For `record_click`. |
| `CELERY_TASK_DEFAULT_QUEUE = "default"` | "Default queue". |
| `CELERY_TASK_ROUTES = {...}` | **"Routing"**. |
| `"ads.tasks.record_click": {"queue": "ads"}` | "Task `record_click` goes to the `ads` queue". |
| `"ads.tasks.aggregate_daily_stats": {"queue": "default"}` | "Task `aggregate_daily_stats` goes to the `default` queue". |
| `"ads.tasks.cleanup_old_impressions": {"queue": "default"}` | "Task `cleanup_old_impressions` goes to the `default` queue". |
| `CELERY_WORKER_PREFETCH_MULTIPLIER = 1` | "Each `Worker` takes only one task at a time". |
| `CELERY_TASK_TRACK_STARTED = True` | "Record the `STARTED` state". |
| `CELERY_TASK_ACKS_LATE = True` | **"Acknowledge the task after execution"**. If the `Worker` crashes, the task returns to the queue. |
| `CELERY_RESULT_EXPIRES = 3600` | "Delete results after 1 hour". |
| `CELERY_BEAT_SCHEDULE = {...}` | "`Beat` schedule". |
| `"aggregate-ad-stats-hourly": {...}` | "Name of this scheduled task". |
| `"task": "ads.tasks.aggregate_daily_stats"` | "The task to run". |
| `"schedule": 3600.0` | "Every 3600 seconds = 1 hour". |
| `"cleanup-old-ad-impressions-daily": {...}` | "Daily task". |
| `"schedule": 86400.0` | "Every 86400 seconds = 24 hours". |

---

### 🔹 File 5: `config/urls.py`

**🎯 Purpose:** map of the main `URL`s + **serving `media` files** in development mode.

```python
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("django.contrib.auth.urls")),
    path("", include("ads.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

| Line | Explanation |
|-----|-------|
| `from django.conf import settings` | "Access to the settings". |
| `from django.conf.urls.static import static` | **"The `static` function"** for serving `media` in `dev`. |
| `from django.contrib import admin` | "`Django` admin panel". |
| `from django.urls import include, path` | `path` = "define a route". `include` = "include another app's `URL`s". |
| `urlpatterns = [` | "List of `URL` patterns". |
| `path("admin/", admin.site.urls),` | "`/admin/` → admin panel". |
| `path("accounts/", include("django.contrib.auth.urls")),` | "Ready-made `auth` `URL`s" (login, logout). |
| `path("", include("ads.urls")),` | "All other `URL`s → from `ads/urls.py`". |
| `]` | "Close the list". |
| `if settings.DEBUG:` | **"Only in development mode"**. |
| `urlpatterns += static(...)` | **"Add a route for `media` files to the list of routes"**. |

---

### 🔹 File 6: `ads/apps.py`

**🎯 Purpose:** configuration of the `ads` app.

```python
from django.apps import AppConfig


class AdsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "ads"
```

| Line | Explanation |
|-----|-------|
| `from django.apps import AppConfig` | `AppConfig` = "app configuration class". |
| `class AdsConfig(AppConfig):` | "Configuration class of the `ads` app". |
| `default_auto_field = ...` | "Default primary key type". |
| `name = "ads"` | "App name". |

---

### 🔹 File 7: `ads/models.py`

**🎯 Purpose:** the heart of the data. Three models: `Ad` (campaign), `AdImpression` (each display), `DailyAdStat` (daily statistics).

```python
"""Ad serving domain models."""

from decimal import Decimal

from django.conf import settings
from django.db import models


class Ad(models.Model):
    """An advertisement campaign."""

    class AdType(models.TextChoices):
        BANNER = "banner", "Banner"
        PRE_ROLL = "pre_roll", "Pre-roll video"
        MID_ROLL = "mid_roll", "Mid-roll video"
        AUDIO = "audio", "Audio"
        INTERSTITIAL = "interstitial", "Interstitial"
        NATIVE = "native", "Native"

    class Placement(models.TextChoices):
        HOME = "home", "Home (top)"
        HOME_MID = "home_mid", "Home (middle)"
        HOME_BOTTOM = "home_bottom", "Home (bottom)"
        BLOG = "blog", "Blog (middle native)"
        BLOG_TOP = "blog_top", "Blog (top)"
        BLOG_SIDEBAR = "blog_sidebar", "Blog (sidebar)"
        BLOG_FOOTER = "blog_footer", "Blog (footer)"
        VIDEO = "video", "Video player"
        AUDIO = "audio", "Audio player"
        APP = "app", "Mobile app"

    title = models.CharField(max_length=200)
    advertiser = models.CharField(max_length=200)
    ad_type = models.CharField(max_length=16, choices=AdType.choices)
    placement = models.CharField(max_length=16, choices=Placement.choices)

    target_url = models.URLField()
    image = models.FileField(upload_to="ads/creatives/", blank=True)
    media_file = models.FileField(upload_to="ads/media/", blank=True)
    media_url = models.URLField(blank=True)

    duration_seconds = models.PositiveIntegerField(default=0)
    skip_after_seconds = models.PositiveIntegerField(default=0)

    budget_total = models.DecimalField(max_digits=12, decimal_places=4, default=0)
    budget_spent = models.DecimalField(max_digits=12, decimal_places=4, default=0)
    cpm = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    cpc = models.DecimalField(max_digits=8, decimal_places=2, default=0)

    daily_cap = models.PositiveIntegerField(default=0)
    total_cap = models.PositiveIntegerField(default=0)
    frequency_cap = models.PositiveIntegerField(default=3)
    frequency_window_seconds = models.PositiveIntegerField(default=3600)

    is_active = models.BooleanField(default=True)
    starts_at = models.DateTimeField(null=True, blank=True)
    ends_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["placement", "is_active"]),
            models.Index(fields=["ad_type", "is_active"]),
        ]

    def __str__(self):
        return f"{self.title} ({self.ad_type}, {self.placement})"

    @property
    def cost_per_impression(self):
        return (self.cpm / Decimal("1000")).quantize(Decimal("0.0001"))

    @property
    def remaining_budget(self):
        if self.budget_total <= 0:
            return None
        return max(Decimal("0"), self.budget_total - self.budget_spent)


class AdImpression(models.Model):
    """One served ad impression."""

    ad = models.ForeignKey(Ad, on_delete=models.CASCADE, related_name="impressions")
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="ad_impressions",
    )
    session_key = models.CharField(max_length=64, blank=True, db_index=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)

    placement = models.CharField(max_length=16, choices=Ad.Placement.choices)
    ad_type = models.CharField(max_length=16, choices=Ad.AdType.choices)

    cost = models.DecimalField(max_digits=10, decimal_places=4, default=0)

    clicked = models.BooleanField(default=False)
    clicked_at = models.DateTimeField(null=True, blank=True)
    skipped = models.BooleanField(default=False)
    completed = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["ad", "created_at"]),
            models.Index(fields=["placement", "created_at"]),
        ]

    def __str__(self):
        return f"Impression #{self.id} for ad #{self.ad_id}"


class DailyAdStat(models.Model):
    """Pre-aggregated daily stats per ad (populated by Beat)."""

    ad = models.ForeignKey(Ad, on_delete=models.CASCADE, related_name="daily_stats")
    date = models.DateField(db_index=True)
    impressions = models.PositiveIntegerField(default=0)
    clicks = models.PositiveIntegerField(default=0)
    skips = models.PositiveIntegerField(default=0)
    completions = models.PositiveIntegerField(default=0)
    revenue = models.DecimalField(max_digits=12, decimal_places=4, default=0)

    class Meta:
        unique_together = ("ad", "date")
        ordering = ["-date"]

    def __str__(self):
        return f"{self.ad.title} on {self.date}"
```

| Line | Explanation |
|-----|-------|
| `from decimal import Decimal` | `Decimal` = "exact decimal number". Great for money (float has rounding errors). |
| `from django.conf import settings` | "Project settings". |
| `from django.db import models` | "Table tools". |
| **`class Ad(models.Model):`** | **"Table of ad campaigns"**. |
| `class AdType(models.TextChoices):` | "Ad type enum". The values are listed in the rows below. |
| `BANNER = "banner", "Banner"` | "Banner (image) ad". |
| `PRE_ROLL = "pre_roll", "Pre-roll video"` | "Ad before the video". |
| `MID_ROLL = "mid_roll", "Mid-roll video"` | "Ad in the middle of the video". |
| `AUDIO = "audio", "Audio"` | "Audio ad". |
| `INTERSTITIAL = "interstitial", "Interstitial"` | "In-between ad (fills the screen)". |
| `NATIVE = "native", "Native"` | "Ad that looks like content". |
| `class Placement(models.TextChoices):` | "Placement enum". Each placement is a specific slot. |
| `HOME = "home", "Home (top)"` | "Top of the home page". |
| `HOME_MID = "home_mid", "Home (middle)"` | "Middle of the home page". |
| `HOME_BOTTOM = "home_bottom", "Home (bottom)"` | "Bottom of the home page". |
| `BLOG = "blog", "Blog (middle native)"` | "Middle of the blog (native)". |
| `BLOG_TOP = "blog_top", "Blog (top)"` | "Top of the blog". |
| `BLOG_SIDEBAR = "blog_sidebar", "Blog (sidebar)"` | "Blog sidebar". |
| `BLOG_FOOTER = "blog_footer", "Blog (footer)"` | "Bottom of the blog". |
| `VIDEO = "video", "Video player"` | "Inside the video player". |
| `AUDIO = "audio", "Audio player"` | "Inside the audio player". |
| `APP = "app", "Mobile app"` | "Inside the mobile app". |
| `title = models.CharField(max_length=200)` | "Ad title". |
| `advertiser = models.CharField(max_length=200)` | "Advertiser name". |
| `ad_type = models.CharField(...)` | "Ad type". `choices=AdType.choices` = "only values from the enum". |
| `placement = models.CharField(...)` | "Placement". |
| `target_url = models.URLField()` | "Ad link". |
| `image = models.FileField(...)` | "Uploaded image". `upload_to` = "folder". `blank=True` = "optional". |
| `media_file = models.FileField(...)` | "Uploaded media file (video/audio)". |
| `media_url = models.URLField(blank=True)` | **"External media URL"**. If you don't upload a file, put a URL here. |
| `duration_seconds = models.PositiveIntegerField(default=0)` | "Display duration (seconds)". |
| `skip_after_seconds = models.PositiveIntegerField(default=0)` | "Seconds before the Skip button appears". |
| `budget_total` | "Total budget". `DecimalField` = "exact decimal number". `max_digits=12` = "at most 12 digits". `decimal_places=4` = "4 decimal places". |
| `budget_spent` | "Spent budget". |
| `cpm` | "CPM" = "cost per 1000 impressions". |
| `cpc` | "CPC" = "cost per click". |
| `daily_cap = models.PositiveIntegerField(default=0)` | "Daily cap". `0` = "unlimited". |
| `total_cap = models.PositiveIntegerField(default=0)` | "Total cap". |
| `frequency_cap = models.PositiveIntegerField(default=3)` | "Frequency cap". Default is 3 times per hour. |
| `frequency_window_seconds = models.PositiveIntegerField(default=3600)` | "Frequency window". 1 hour. |
| `is_active = models.BooleanField(default=True)` | "Is it active?". |
| `starts_at = models.DateTimeField(null=True, blank=True)` | "Start time". |
| `ends_at = models.DateTimeField(null=True, blank=True)` | "End time". |
| `created_at = models.DateTimeField(auto_now_add=True)` | "Creation time". `auto_now_add=True` = "fill on creation". |
| `updated_at = models.DateTimeField(auto_now=True)` | "Last update time". |
| `class Meta: ordering = ["-created_at"]` | "Newest first". |
| `indexes = [...]` | **"Indexes"**. For fast queries. |
| `def __str__(self): return ...` | "Text representation". |
| `@property def cost_per_impression(self):` | **"Cost of each impression"**. CPM divided by 1000. |
| `.quantize(Decimal("0.0001"))` | "4 decimal places". |
| `@property def remaining_budget(self):` | "Remaining budget". `None` = "unlimited". |
| **`class AdImpression(models.Model):`** | **"Table of ad impressions"**. |
| `ad = models.ForeignKey(Ad, on_delete=models.CASCADE, related_name="impressions")` | "Which ad". `ForeignKey` = "foreign key". `on_delete=CASCADE` = "if the ad is deleted, delete these too". `related_name` = "from the ad side, `ad.impressions`". |
| `user = models.ForeignKey(...)` | "Which user". `null=True` = "may be empty". `on_delete=SET_NULL` = "if the user is deleted, set this to `NULL`". |
| `session_key = models.CharField(...)` | "Session key". For users who are not logged in. |
| `ip_address = models.GenericIPAddressField(...)` | "IP address". |
| `placement` | "Placement". |
| `ad_type` | "Ad type". |
| `cost` | "Cost of this impression". |
| `clicked = models.BooleanField(default=False)` | "Was it clicked?". |
| `clicked_at = models.DateTimeField(null=True, blank=True)` | "When it was clicked". |
| `skipped = models.BooleanField(default=False)` | "Was it skipped?". |
| `completed = models.BooleanField(default=False)` | "Was it completed?". |
| `created_at = models.DateTimeField(auto_now_add=True, db_index=True)` | "Impression time". |
| **`class DailyAdStat(models.Model):`** | **"Daily statistics table"**. |
| `ad = models.ForeignKey(...)` | "Which ad". |
| `date = models.DateField(db_index=True)` | "Date". |
| `impressions`, `clicks`, `skips`, `completions` | "Counters". |
| `revenue` | "Revenue". |
| `unique_together = ("ad", "date")` | **"Unique"**. Only one row per ad per day. |
| `ordering = ["-date"]` | "Newest first". |

---

### 🔹 File 8: `ads/admin.py`

**🎯 Purpose:** registers the models in the admin panel.

```python
from django.contrib import admin

from .models import Ad, AdImpression


@admin.register(Ad)
class AdAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "title",
        "advertiser",
        "ad_type",
        "placement",
        "is_active",
        "remaining_budget_display",
        "daily_cap",
        "frequency_cap",
        "created_at",
    )
    list_filter = ("ad_type", "placement", "is_active")
    search_fields = ("title", "advertiser")
    actions = ["activate_ads", "deactivate_ads"]

    @admin.display(description="Remaining budget")
    def remaining_budget_display(self, obj):
        if obj.remaining_budget is None:
            return "Unlimited"
        return obj.remaining_budget

    @admin.action(description="Activate selected ads")
    def activate_ads(self, request, queryset):
        queryset.update(is_active=True)

    @admin.action(description="Deactivate selected ads")
    def deactivate_ads(self, request, queryset):
        queryset.update(is_active=False)


@admin.register(AdImpression)
class AdImpressionAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "ad",
        "user",
        "placement",
        "ad_type",
        "cost",
        "clicked",
        "skipped",
        "completed",
        "created_at",
    )
    list_filter = ("placement", "ad_type", "clicked", "skipped", "completed")
    search_fields = ("ad__title", "ip_address")
    readonly_fields = ("created_at",)
```

| Line | Explanation |
|-----|-------|
| `from django.contrib import admin` | "Admin tools". |
| `from .models import Ad, AdImpression` | "Two models". |
| `@admin.register(Ad)` | "Register `Ad` in the admin". |
| `list_display = (...)` | "Table columns". |
| `list_filter = (...)` | "Filters". |
| `search_fields = (...)` | "Search fields". |
| `actions = [...]` | "Bulk actions". |
| `@admin.display(description=...)` | "Display decorator". Sets the column name. |
| `def remaining_budget_display(self, obj):` | "Budget display function". `obj` = "the row". |
| `@admin.action(description=...)` | "Action decorator". |
| `def activate_ads(self, request, queryset):` | "Bulk activation". `queryset` = "the selected rows". |
| `queryset.update(is_active=True)` | "Bulk update". |
| `@admin.register(AdImpression)` | "Register `AdImpression`". |
| `search_fields = ("ad__title", "ip_address")` | "`ad__title`" = "from the `ad` FK to `title`". |
| `readonly_fields = ("created_at",)` | "Read-only". |

---

### 🔹 File 9: `ads/services/redis_client.py`

**🎯 Purpose:** shared `Redis` connection. All services use it.

```python
"""Shared Redis client for ad serving services."""

import redis
from django.conf import settings

_client = None


def get_redis() -> redis.Redis:
    global _client
    if _client is None:
        _client = redis.Redis.from_url(
            settings.AD_REDIS_URL,
            decode_responses=True,
        )
    return _client
```

| Line | Explanation |
|-----|-------|
| `import redis` | **"`Redis` client"**. |
| `from django.conf import settings` | "Settings". |
| `_client = None` | "Global variable". `_` = "internal". |
| `def get_redis() -> redis.Redis:` | "Function that returns the client". `->` = "return type". |
| `global _client` | "Access the global variable". |
| `if _client is None:` | "If it has not been created yet". |
| `_client = redis.Redis.from_url(...)` | "Create it". `from_url` = "from a `URL`". |
| `decode_responses=True` | "Convert bytes to text". |

---

### 🔹 File 10: `ads/services/rate_limiter.py`

**🎯 Purpose:** **sliding window**. With `Lua` + `Sorted Set`. Atomic.

```python
"""Sliding-window rate limiter using a Redis sorted set + Lua."""

import time
import uuid

from .redis_client import get_redis

SLIDING_WINDOW_LUA = """
local key = KEYS[1]
local now = tonumber(ARGV[1])
local window = tonumber(ARGV[2])
local limit = tonumber(ARGV[3])
local member = ARGV[4]

redis.call('ZREMRANGEBYSCORE', key, 0, now - window)

local count = redis.call('ZCARD', key)
if count >= limit then
    return 0
end

redis.call('ZADD', key, now, member)
redis.call('PEXPIRE', key, window)
return 1
"""


def allow(key: str, limit: int, window_seconds: int) -> bool:
    if limit <= 0:
        return True

    now_ms = int(time.time() * 1000)
    member = f"{now_ms}:{uuid.uuid4().hex}"

    result = get_redis().eval(
        SLIDING_WINDOW_LUA,
        1,
        key,
        now_ms,
        window_seconds * 1000,
        limit,
        member,
    )
    return bool(result)


def ip_key(ip_address: str) -> str:
    return f"ad:rate:ip:{ip_address}"


def user_key(user_id) -> str:
    return f"ad:rate:user:{user_id}"
```

| Line | Explanation |
|-----|-------|
| `import time` | "Time". `time.time()` = "seconds since 1970". |
| `import uuid` | "Unique identifier". |
| `from .redis_client import get_redis` | "`Redis` connection". |
| `SLIDING_WINDOW_LUA = """..."""` | "`Lua` script as a string". `"""` = "multi-line string". |
| `local key = KEYS[1]` | "First key". `KEYS` = "array of keys". |
| `local now = tonumber(ARGV[1])` | "Argument 1". `ARGV` = "array of arguments". `tonumber` = "to number". |
| `redis.call('ZREMRANGEBYSCORE', key, 0, now - window)` | **"Remove old members"**. `ZREMRANGEBYSCORE` = "remove by score". `0` = "from". `now - window` = "to". |
| `local count = redis.call('ZCARD', key)` | **"Count members"**. `ZCARD` = "cardinality". |
| `if count >= limit then return 0 end` | "If at or above the limit, return 0". |
| `redis.call('ZADD', key, now, member)` | **"Add the new member"**. `ZADD` = "add to a Sorted Set". `now` = "score". `member` = "member". |
| `redis.call('PEXPIRE', key, window)` | "Set expiry". `PEXPIRE` = "expiry in milliseconds". |
| `return 1` | "Return 1". |
| `def allow(key, limit, window_seconds):` | "Main function". |
| `if limit <= 0: return True` | "If the limit is 0 or negative, everything is allowed". |
| `now_ms = int(time.time() * 1000)` | "Current time in milliseconds". |
| `member = f"{now_ms}:{uuid.uuid4().hex}"` | "Unique member". |
| `get_redis().eval(SLIDING_WINDOW_LUA, 1, key, now_ms, window_seconds * 1000, limit, member)` | **"Run the script"**. `eval` = "execute". `1` = "number of keys". `key` = "the key". The rest = "arguments". |
| `return bool(result)` | "Convert to `bool`". |
| `def ip_key(ip_address): return f"ad:rate:ip:{ip_address}"` | "Key for an IP". |
| `def user_key(user_id): return f"ad:rate:user:{user_id}"` | "Key for a user". |

---

### 🔹 File 11: `ads/services/lock.py`

**🎯 Purpose:** **distributed lock**. With `SET NX EX` + `Lua` for safe release.

```python
"""Token-based distributed lock: SET NX EX + Lua release."""

import uuid

from .redis_client import get_redis

RELEASE_LUA = """
if redis.call('get', KEYS[1]) == ARGV[1] then
    return redis.call('del', KEYS[1])
end
return 0
"""


def acquire(key: str, ttl_seconds: int) -> str | None:
    token = uuid.uuid4().hex
    ok = get_redis().set(key, token, nx=True, ex=ttl_seconds)
    return token if ok else None


def release(key: str, token: str | None) -> None:
    if token:
        get_redis().eval(RELEASE_LUA, 1, key, token)
```

| Line | Explanation |
|-----|-------|
| `import uuid` | "Unique identifier". |
| `from .redis_client import get_redis` | "`Redis` connection". |
| `RELEASE_LUA = """..."""` | "`Lua` release script". |
| `if redis.call('get', KEYS[1]) == ARGV[1] then` | "If the key's value equals my token...". |
| `return redis.call('del', KEYS[1])` | "...delete it". |
| `end` | "End of the condition". |
| `return 0` | "Return 0". |
| `def acquire(key, ttl_seconds):` | "Acquire the lock". `-> str \| None` = "either a string or None". |
| `token = uuid.uuid4().hex` | "Unique token". |
| `ok = get_redis().set(key, token, nx=True, ex=ttl_seconds)` | **"`SET` with `NX` and `EX`"**. `nx=True` = "only if it does not exist". `ex=ttl_seconds` = "TTL (expiry time)". |
| `return token if ok else None` | "On success, the token. Otherwise `None`". |
| `def release(key, token):` | "Release the lock". |
| `if token:` | "If you have a token". |
| `get_redis().eval(RELEASE_LUA, 1, key, token)` | "Run the script". |

---

### 🔹 File 12: `ads/services/frequency_capper.py`

**🎯 Purpose:** **frequency cap**. With `INCR` + `EXPIRE` inside `Lua`.

```python
"""Per-user per-ad frequency capping using Redis INCR + EXPIRE."""

from .redis_client import get_redis

ALLOW_LUA = """
local key = KEYS[1]
local cap = tonumber(ARGV[1])
local window = tonumber(ARGV[2])

if cap <= 0 then
    return 1
end

local current = tonumber(redis.call('GET', key) or '0')
if current >= cap then
    return 0
end

current = redis.call('INCR', key)
if current == 1 then
    redis.call('EXPIRE', key, window)
end

return 1
"""


def allow(user_key: str, ad_id: int, cap: int, window_seconds: int) -> bool:
    key = f"ad:freq:{user_key}:{ad_id}"
    result = get_redis().eval(ALLOW_LUA, 1, key, cap, window_seconds)
    return bool(result)


def rollback(user_key: str, ad_id: int) -> None:
    key = f"ad:freq:{user_key}:{ad_id}"
    current = get_redis().decr(key)
    if current <= 0:
        get_redis().delete(key)
```

| Line | Explanation |
|-----|-------|
| `from .redis_client import get_redis` | "`Redis` connection". |
| `ALLOW_LUA = """..."""` | "Permission script". |
| `local key = KEYS[1]` | "Key". |
| `local cap = tonumber(ARGV[1])` | "Cap". |
| `local window = tonumber(ARGV[2])` | "Window". |
| `if cap <= 0 then return 1 end` | "If the cap is 0, unlimited". |
| `local current = tonumber(redis.call('GET', key) or '0')` | "Read". |
| `if current >= cap then return 0 end` | "If the cap is reached, reject". |
| `current = redis.call('INCR', key)` | "Add one". |
| `if current == 1 then redis.call('EXPIRE', key, window) end` | "If it is the first time, set an expiry". |
| `return 1` | "Success". |
| `def allow(user_key, ad_id, cap, window_seconds):` | "Permission function". |
| `key = f"ad:freq:{user_key}:{ad_id}"` | "Composite key". |
| `result = get_redis().eval(ALLOW_LUA, 1, key, cap, window_seconds)` | "Execute". |
| `return bool(result)` | "To `bool`". |
| `def rollback(user_key, ad_id):` | "Undo". Used if the budget is rejected after the frequency check. |
| `current = get_redis().decr(key)` | "Subtract one". |
| `if current <= 0: get_redis().delete(key)` | "If zero or negative, delete the key". |

---

### 🔹 File 13: `ads/services/ad_selector.py`

**🎯 Purpose:** **ad selector**. Lock → frequency → budget → record impression. All together.

```python
"""Select and serve an eligible ad safely."""

import random
from decimal import Decimal

from django.db.models import F, Q
from django.utils import timezone

from ..models import Ad, AdImpression
from . import frequency_capper, lock
from .redis_client import get_redis


def get_user_key(request) -> str:
    if request.user.is_authenticated:
        return f"user:{request.user.pk}"

    if not request.session.session_key:
        request.session.save()
    return f"session:{request.session.session_key}"


def _eligible(ad: Ad) -> bool:
    now = timezone.now()

    if not ad.is_active:
        return False
    if ad.starts_at and ad.starts_at > now:
        return False
    if ad.ends_at and ad.ends_at < now:
        return False

    if ad.budget_total > 0 and ad.remaining_budget <= 0:
        return False

    if ad.daily_cap > 0:
        today = timezone.localdate()
        daily_count = AdImpression.objects.filter(
            ad=ad,
            created_at__date=today,
        ).count()
        if daily_count >= ad.daily_cap:
            return False

    if ad.total_cap > 0:
        if AdImpression.objects.filter(ad=ad).count() >= ad.total_cap:
            return False

    return True


def _reserve_budget(ad: Ad, cost: Decimal) -> bool:
    if ad.budget_total <= 0:
        return True

    updated = Ad.objects.filter(
        pk=ad.pk,
        budget_spent__lte=F("budget_total") - cost,
    ).update(budget_spent=F("budget_spent") + cost)
    return updated == 1


def _refund_budget(ad: Ad, cost: Decimal) -> None:
    if ad.budget_total <= 0:
        return
    Ad.objects.filter(pk=ad.pk).update(budget_spent=F("budget_spent") - cost)


def _has_media(ad) -> bool:
    return bool(ad.media_url or ad.media_file or ad.image)


def serve_ad(request, placement: str, ad_type: str | None = None):
    now = timezone.now()

    qs = Ad.objects.filter(is_active=True, placement=placement)
    if ad_type:
        qs = qs.filter(ad_type=ad_type)
    qs = qs.filter(Q(starts_at__isnull=True) | Q(starts_at__lte=now))
    qs = qs.filter(Q(ends_at__isnull=True) | Q(ends_at__gte=now))

    candidates = list(qs)
    random.shuffle(candidates)

    user_key = get_user_key(request)

    for ad in candidates:
        if not _has_media(ad):
            continue
        if not _eligible(ad):
            continue

        cost = ad.cost_per_impression
        lock_key = f"ad:serve:{user_key}:{ad.pk}"
        token = lock.acquire(lock_key, 5)
        if token is None:
            continue

        frequency_reserved = False
        budget_reserved = False
        served = False
        try:
            if not frequency_capper.allow(
                user_key, ad.pk, ad.frequency_cap, ad.frequency_window_seconds
            ):
                continue
            frequency_reserved = True

            if not _reserve_budget(ad, cost):
                continue
            budget_reserved = True

            impression = AdImpression.objects.create(
                ad=ad,
                user=request.user if request.user.is_authenticated else None,
                session_key=request.session.session_key,
                ip_address=request.META.get("REMOTE_ADDR"),
                placement=placement,
                ad_type=ad.ad_type,
                cost=cost,
            )
            served = True
            return ad, impression
        finally:
            if frequency_reserved and not served:
                frequency_capper.rollback(user_key, ad.pk)
            if budget_reserved and not served:
                _refund_budget(ad, cost)
            lock.release(lock_key, token)

    return None, None
```

| Line | Explanation |
|-----|-------|
| `import random` | "Randomness". For picking randomly among candidates. |
| `from decimal import Decimal` | "Exact decimal number". |
| `from django.db.models import F, Q` | **`F`** = "reference to a field in the `DB`". **`Q`** = "complex condition". |
| `from django.utils import timezone` | "Time". |
| `from ..models import Ad, AdImpression` | "Two models". `..` = "one package level up". |
| `from . import frequency_capper, lock` | "Two services". `.` = "the same folder". |
| `def get_user_key(request):` | "User key". |
| `if request.user.is_authenticated:` | "If logged in". |
| `return f"user:{request.user.pk}"` | "Key for a logged-in user". |
| `if not request.session.session_key:` | "If there is no session". |
| `request.session.save()` | "Create a session". |
| `return f"session:{request.session.session_key}"` | "Key for a session". |
| `def _eligible(ad):` | "Can this ad be shown?". |
| `if not ad.is_active: return False` | "Inactive → no". |
| `if ad.starts_at and ad.starts_at > now: return False` | "Not started yet → no". |
| `if ad.ends_at and ad.ends_at < now: return False` | "Already ended → no". |
| `if ad.budget_total > 0 and ad.remaining_budget <= 0: return False` | "Budget exhausted → no". |
| `if ad.daily_cap > 0:` | "If there is a daily cap...". |
| `today = timezone.localdate()` | "Today's date". |
| `daily_count = AdImpression.objects.filter(...).count()` | "Count today's impressions". |
| `created_at__date=today` | **`__date`** = "the date part". |
| `if daily_count >= ad.daily_cap: return False` | "Daily cap reached → no". |
| `if ad.total_cap > 0:` | "If there is a total cap...". |
| `if AdImpression.objects.filter(ad=ad).count() >= ad.total_cap: return False` | "Total cap reached → no". |
| `return True` | "OK". |
| `def _reserve_budget(ad, cost):` | "Reserve budget". |
| `if ad.budget_total <= 0: return True` | "If there is no budget limit, always succeed". |
| `updated = Ad.objects.filter(...).update(...)` | **"Atomic update"**. `update()` returns "how many rows were updated". |
| `pk=ad.pk` | "The same row". |
| `budget_spent__lte=F("budget_total") - cost` | **"Safe filter"**. Only if the remaining budget ≥ cost. `__lte` = "less than or equal". |
| `budget_spent=F("budget_spent") + cost` | **"Increase the spent budget"**. `F` = "the field itself instead of a value". |
| `return updated == 1` | "If 1 row was updated, success". |
| `def _refund_budget(ad, cost):` | "Refund the budget". |
| `Ad.objects.filter(pk=ad.pk).update(budget_spent=F("budget_spent") - cost)` | "Subtract". |
| `def _has_media(ad):` | "Does it have media?". |
| `return bool(ad.media_url or ad.media_file or ad.image)` | "Any one of these". |
| `def serve_ad(request, placement, ad_type=None):` | "Main function". |
| `qs = Ad.objects.filter(...)` | "Initial query". |
| `if ad_type: qs = qs.filter(ad_type=ad_type)` | "If a type is given, filter by it". |
| `qs = qs.filter(Q(starts_at__isnull=True) \| Q(starts_at__lte=now))` | **`Q`** = "complex condition". `\|` = "or". `isnull=True` = "is empty". `lte` = "less than or equal". |
| `qs = qs.filter(Q(ends_at__isnull=True) \| Q(ends_at__gte=now))` | "Or not ended yet". |
| `candidates = list(qs)` | "Convert to a list". |
| `random.shuffle(candidates)` | "Shuffle randomly". |
| `user_key = get_user_key(request)` | "User key". |
| `for ad in candidates:` | "Loop". |
| `if not _has_media(ad): continue` | "If it has no media, go to the next one". `continue` = "go to the next iteration". |
| `if not _eligible(ad): continue` | "If it cannot be shown, go to the next one". |
| `cost = ad.cost_per_impression` | "Cost of each impression". |
| `lock_key = f"ad:serve:{user_key}:{ad.pk}"` | "Lock key". |
| `token = lock.acquire(lock_key, 5)` | "Acquire a 5-second lock". |
| `if token is None: continue` | "If the lock was not acquired, go to the next one". |
| `frequency_reserved = False` | "Flag". For cleanup. |
| `budget_reserved = False` | "Flag". |
| `served = False` | "Flag". |
| `try:` | "Start of the safe block". |
| `if not frequency_capper.allow(...): continue` | "If frequency does not allow it...". |
| `frequency_reserved = True` | "Set the flag". |
| `if not _reserve_budget(ad, cost): continue` | "If the budget was not reserved...". |
| `budget_reserved = True` | "Set the flag". |
| `impression = AdImpression.objects.create(...)` | "Record the impression". |
| `user=request.user if request.user.is_authenticated else None` | "If logged in, the user. Otherwise `None`". |
| `session_key=request.session.session_key` | "Session". |
| `ip_address=request.META.get("REMOTE_ADDR")` | "IP". |
| `served = True` | "Flag". |
| `return ad, impression` | "Return". |
| `finally:` | **"Always runs"** (success or failure). |
| `if frequency_reserved and not served:` | "If frequency was reserved but the ad was not shown". |
| `frequency_capper.rollback(user_key, ad.pk)` | "Undo". |
| `if budget_reserved and not served:` | "If budget was reserved but the ad was not shown". |
| `_refund_budget(ad, cost)` | "Refund". |
| `lock.release(lock_key, token)` | "Release". |
| `return None, None` | "No ad was found". |

---

### 🔹 File 14: `ads/tasks.py`

**🎯 Purpose:** `Celery` tasks for background work.

```python
"""Celery tasks for ad serving."""

import json
from datetime import timedelta
from decimal import Decimal

from celery import shared_task
from django.db.models import Count, Q, Sum
from django.utils import timezone

from .models import AdImpression, DailyAdStat
from .services.redis_client import get_redis


@shared_task
def record_click(impression_id: int) -> str:
    AdImpression.objects.filter(pk=impression_id, clicked=False).update(
        clicked=True,
        clicked_at=timezone.now(),
    )
    return f"Click recorded for impression {impression_id}"


@shared_task
def aggregate_daily_stats() -> str:
    yesterday = timezone.localdate() - timedelta(days=1)

    rows = (
        AdImpression.objects.filter(created_at__date=yesterday)
        .values("ad_id")
        .annotate(
            impressions=Count("id"),
            clicks=Count("id", filter=Q(clicked=True)),
            skips=Count("id", filter=Q(skipped=True)),
            completions=Count("id", filter=Q(completed=True)),
            revenue=Sum("cost"),
        )
    )

    count = 0
    for row in rows:
        DailyAdStat.objects.update_or_create(
            ad_id=row["ad_id"],
            date=yesterday,
            defaults={
                "impressions": row["impressions"],
                "clicks": row["clicks"],
                "skips": row["skips"],
                "completions": row["completions"],
                "revenue": row["revenue"] or Decimal("0"),
            },
        )
        count += 1

    payload = {"date": str(yesterday), "ads": count}
    get_redis().set("ad:stats:last_aggregation", json.dumps(payload), ex=86400)

    return f"Aggregated {count} ads for {yesterday}"


@shared_task
def cleanup_old_impressions(days: int = 90) -> str:
    cutoff = timezone.now() - timedelta(days=days)
    deleted, _ = AdImpression.objects.filter(created_at__lt=cutoff).delete()
    return f"Deleted {deleted} impressions older than {days} days"
```

| Line | Explanation |
|-----|-------|
| `import json` | "JSON" = "a text format for data". |
| `from datetime import timedelta` | "Time interval". |
| `from decimal import Decimal` | "Exact decimal number". |
| `from celery import shared_task` | **"Task decorator"**. `@shared_task` = "this function is a `Celery` task". |
| `from django.db.models import Count, Q, Sum` | `Count` = "count". `Q` = "condition". `Sum` = "sum". |
| `from django.utils import timezone` | "Time". |
| `from .models import AdImpression, DailyAdStat` | "Two models". |
| `from .services.redis_client import get_redis` | "`Redis` connection". |
| `@shared_task` | **"This function is a task"**. |
| `def record_click(impression_id):` | "Record a click". |
| `AdImpression.objects.filter(pk=impression_id, clicked=False).update(...)` | "Only if not clicked before". Safe. |
| `clicked=True, clicked_at=timezone.now()` | "Set". |
| `return f"..."` | "Return". |
| `@shared_task` | "Next task". |
| `def aggregate_daily_stats():` | "Aggregate yesterday's statistics". |
| `yesterday = timezone.localdate() - timedelta(days=1)` | "Yesterday's date". |
| `rows = (...)` | "Query". |
| `.filter(created_at__date=yesterday)` | "Yesterday only". |
| `.values("ad_id")` | "Group by `ad_id`". |
| `.annotate(impressions=Count("id"), ...)` | **"Calculate"**. |
| `Count("id", filter=Q(clicked=True))` | **"Conditional count"**. `filter=Q(...)` = "only those with `clicked=True`". |
| `revenue=Sum("cost")` | "Sum of `cost`". |
| `count = 0` | "Counter". |
| `for row in rows:` | "Loop". |
| `DailyAdStat.objects.update_or_create(...)` | "Either create or update". |
| `defaults={...}` | "Values to set". |
| `count += 1` | "Counter". |
| `payload = {...}` | "JSON data". |
| `get_redis().set("ad:stats:last_aggregation", json.dumps(payload), ex=86400)` | "Store in `Redis`". `ex=86400` = "1 day". |
| `return f"..."` | "Return". |
| `@shared_task` | "Next task". |
| `def cleanup_old_impressions(days=90):` | "Clean up old records". |
| `cutoff = timezone.now() - timedelta(days=days)` | "Cutoff date". |
| `deleted, _ = AdImpression.objects.filter(created_at__lt=cutoff).delete()` | **"Delete"**. `__lt` = "less than". `delete()` returns "(count, dictionary)". |
| `return f"..."` | "Return". |

---

### 🔹 File 15: `ads/views.py`

**🎯 Purpose:** `UI` views + `API` + dashboard.

```python
"""Views for ad serving, tracking, and admin dashboard."""

import json
from datetime import timedelta

from django.conf import settings
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Count, Q, Sum
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.utils import timezone
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST

from .models import Ad, AdImpression
from .services import ad_selector, rate_limiter

SAMPLE_VIDEO = "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample"
SAMPLE_AUDIO = "https://www.soundhelix.com/examples/mp3"


def _rate_limited(request) -> bool:
    ip = request.META.get("REMOTE_ADDR") or "0.0.0.0"
    return not rate_limiter.allow(
        rate_limiter.ip_key(ip),
        settings.AD_RATE_LIMIT_PER_MINUTE,
        60,
    )


@ensure_csrf_cookie
def home(request):
    return render(request, "ads/home.html")


@ensure_csrf_cookie
def blog(request):
    return render(request, "ads/blog.html")


@ensure_csrf_cookie
def video(request):
    return render(
        request,
        "ads/video.html",
        {
            "content_url": f"{SAMPLE_VIDEO}/ForBiggerJoyrides.mp4",
            "mid_roll_at": 10,
        },
    )


@ensure_csrf_cookie
def audio(request):
    return render(
        request,
        "ads/audio.html",
        {
            "content_url": f"{SAMPLE_AUDIO}/SoundHelix-Song-1.mp3",
            "mid_roll_at": 20,
        },
    )


@ensure_csrf_cookie
def app_simulator(request):
    return render(
        request,
        "ads/app_simulator.html",
        {"is_premium": request.session.get("is_premium", False)},
    )


@require_POST
def api_subscribe_premium(request):
    request.session["is_premium"] = True
    return JsonResponse({"ok": True, "is_premium": True})


@require_POST
def api_cancel_premium(request):
    request.session.pop("is_premium", None)
    return JsonResponse({"ok": True, "is_premium": False})


def _media_url(ad):
    if ad.media_file:
        return ad.media_file.url
    if ad.image:
        return ad.image.url
    return ad.media_url or ""


def api_serve_ad(request, placement):
    if _rate_limited(request):
        return JsonResponse({"ok": False, "error": "rate_limited"}, status=429)

    ad_type = request.GET.get("ad_type") or None
    ad, impression = ad_selector.serve_ad(request, placement, ad_type)
    if ad is None:
        return JsonResponse({"ok": True, "ad": None})

    return JsonResponse(
        {
            "ok": True,
            "ad": {
                "id": ad.id,
                "title": ad.title,
                "advertiser": ad.advertiser,
                "ad_type": ad.ad_type,
                "placement": ad.placement,
                "media": _media_url(ad),
                "target_url": ad.target_url,
                "duration_seconds": ad.duration_seconds,
                "skip_after_seconds": ad.skip_after_seconds,
            },
            "impression_id": impression.id,
        }
    )


@require_POST
def api_click_ad(request, impression_id):
    get_object_or_404(AdImpression, pk=impression_id)
    AdImpression.objects.filter(pk=impression_id, clicked=False).update(
        clicked=True, clicked_at=timezone.now()
    )
    return JsonResponse({"ok": True})


@require_POST
def api_skip_ad(request, impression_id):
    AdImpression.objects.filter(pk=impression_id).update(skipped=True)
    return JsonResponse({"ok": True})


@require_POST
def api_complete_ad(request, impression_id):
    AdImpression.objects.filter(pk=impression_id).update(completed=True)
    return JsonResponse({"ok": True})


@staff_member_required
def dashboard(request):
    total_impressions = AdImpression.objects.count()
    total_clicks = AdImpression.objects.filter(clicked=True).count()
    total_skips = AdImpression.objects.filter(skipped=True).count()
    total_completions = AdImpression.objects.filter(completed=True).count()
    total_revenue = AdImpression.objects.aggregate(t=Sum("cost"))["t"] or 0
    ctr = (total_clicks / total_impressions * 100) if total_impressions else 0

    ads_stats = (
        Ad.objects.annotate(
            impression_count=Count("impressions"),
            click_count=Count("impressions", filter=Q(impressions__clicked=True)),
            skip_count=Count("impressions", filter=Q(impressions__skipped=True)),
            revenue=Sum("impressions__cost"),
        )
        .order_by("-impression_count")
    )

    today = timezone.localdate()
    days = [today - timedelta(days=i) for i in range(6, -1, -1)]
    labels, imp_series, click_series, rev_series = [], [], [], []
    for d in days:
        qs = AdImpression.objects.filter(created_at__date=d)
        labels.append(d.strftime("%m/%d"))
        imp_series.append(qs.count())
        click_series.append(qs.filter(clicked=True).count())
        rev_series.append(float(qs.aggregate(t=Sum("cost"))["t"] or 0))

    return render(
        request,
        "ads/dashboard.html",
        {
            "total_impressions": total_impressions,
            "total_clicks": total_clicks,
            "total_skips": total_skips,
            "total_completions": total_completions,
            "total_revenue": total_revenue,
            "ctr": round(ctr, 2),
            "ads_stats": ads_stats,
            "chart_labels": json.dumps(labels),
            "chart_impressions": json.dumps(imp_series),
            "chart_clicks": json.dumps(click_series),
            "chart_revenue": json.dumps(rev_series),
        },
    )
```

| Line | Explanation |
|-----|-------|
| `import json` | "JSON". |
| `from datetime import timedelta` | "Time interval". |
| `from django.conf import settings` | "Settings". |
| `from django.contrib.admin.views.decorators import staff_member_required` | **"Staff-only decorator"**. |
| `from django.db.models import Count, Q, Sum` | "Count, condition, sum". |
| `from django.http import JsonResponse` | **"JSON response"**. |
| `from django.shortcuts import get_object_or_404, render` | `render` = "render a template". `get_object_or_404` = "get it or return 404". |
| `from django.utils import timezone` | "Time". |
| `from django.views.decorators.csrf import ensure_csrf_cookie` | **"CSRF decorator"**. Sets the CSRF cookie. |
| `from django.views.decorators.http import require_POST` | **"POST decorator"**. Accepts only POST requests. |
| `from .models import Ad, AdImpression` | "Two models". |
| `from .services import ad_selector, rate_limiter` | "Two services". |
| `SAMPLE_VIDEO = "..."` | **"Sample video address"**. From a Google bucket. |
| `SAMPLE_AUDIO = "..."` | **"Sample audio address"**. From SoundHelix. |
| `def _rate_limited(request):` | "Is this request limited?". |
| `ip = request.META.get("REMOTE_ADDR") or "0.0.0.0"` | "User's IP". `META` = "request metadata dictionary". |
| `return not rate_limiter.allow(...)` | **"Negation"**. `allow` returns True if permitted. We want "is it limited?", which is `not allow`. |
| `rate_limiter.ip_key(ip)` | "Key for the IP". |
| `settings.AD_RATE_LIMIT_PER_MINUTE` | "Limit" (60). |
| `60` | "Window" (60 seconds). |
| `@ensure_csrf_cookie` | "Set the CSRF cookie". |
| `def home(request):` | "Home page view". |
| `return render(request, "ads/home.html")` | "Render". |
| `def blog(request):` | "Blog view". |
| `def video(request):` | "Video view". |
| `"content_url": f"{SAMPLE_VIDEO}/ForBiggerJoyrides.mp4"` | "Main video address". |
| `"mid_roll_at": 10` | "Mid-roll at second 10". |
| `def audio(request):` | "Audio view". |
| `"content_url": f"{SAMPLE_AUDIO}/SoundHelix-Song-1.mp3"` | "Song address". |
| `"mid_roll_at": 20` | "Mid-roll at second 20". |
| `def app_simulator(request):` | "App view". |
| `"is_premium": request.session.get("is_premium", False)` | "Premium?". `session.get` = "get it or use the default". |
| `@require_POST` | "POST only". |
| `def api_subscribe_premium(request):` | "Premium subscription". |
| `request.session["is_premium"] = True` | "Store in the session". |
| `return JsonResponse({"ok": True, "is_premium": True})` | "JSON response". |
| `def api_cancel_premium(request):` | "Cancel premium". |
| `request.session.pop("is_premium", None)` | **"Remove from the session"**. `pop` = "remove and return the value". |
| `def _media_url(ad):` | "Media address". |
| `if ad.media_file: return ad.media_file.url` | "If there is an uploaded file, its `URL`". |
| `if ad.image: return ad.image.url` | "If there is an image, its `URL`". |
| `return ad.media_url or ""` | "Otherwise the external `URL`". |
| `def api_serve_ad(request, placement):` | "Ad serving API". |
| `if _rate_limited(request): return JsonResponse(...)` | "If limited, 429". |
| `ad_type = request.GET.get("ad_type") or None` | "Ad type (optional)". `GET` = "URL parameters". |
| `ad, impression = ad_selector.serve_ad(request, placement, ad_type)` | "Serve". |
| `if ad is None: return JsonResponse({"ok": True, "ad": None})` | "If there is no ad". |
| `return JsonResponse({...})` | "Success response with the ad data". |
| `"media": _media_url(ad)` | "Media address". |
| `@require_POST` | "POST only". |
| `def api_click_ad(request, impression_id):` | "Click API". |
| `get_object_or_404(AdImpression, pk=impression_id)` | "Get it or return 404". |
| `AdImpression.objects.filter(...).update(...)` | "Atomic update". |
| `@require_POST` | "POST only". |
| `def api_skip_ad(request, impression_id):` | "Skip API". |
| `AdImpression.objects.filter(pk=impression_id).update(skipped=True)` | "Set". |
| `@require_POST` | "POST only". |
| `def api_complete_ad(request, impression_id):` | "Completion API". |
| `@staff_member_required` | "Staff only". |
| `def dashboard(request):` | "Dashboard". |
| `total_impressions = AdImpression.objects.count()` | "Total count". |
| `total_clicks = AdImpression.objects.filter(clicked=True).count()` | "Number of clicks". |
| `total_skips`, `total_completions` | "Skips, completions". |
| `total_revenue = AdImpression.objects.aggregate(t=Sum("cost"))["t"] or 0` | **"Total revenue"**. `aggregate` = "global calculation". `Sum` = "sum". `["t"]` = "the result". `or 0` = "0 if it is `None`". |
| `ctr = (total_clicks / total_impressions * 100) if total_impressions else 0` | **CTR** = "click-through rate". `(clicks / impressions) * 100`. |
| `ads_stats = Ad.objects.annotate(...)` | "Statistics per ad". |
| `impression_count=Count("impressions")` | "Count impressions". `"impressions"` = "the `related_name` of the `FK`". |
| `click_count=Count("impressions", filter=Q(impressions__clicked=True))` | "Count clicks". `impressions__clicked` = "through the `FK` to `clicked`". |
| `.order_by("-impression_count")` | "Sorting". |
| `today = timezone.localdate()` | "Today". |
| `days = [today - timedelta(days=i) for i in range(6, -1, -1)]` | **"List of the last 7 days, oldest to newest"**. `range(6, -1, -1)` = "6, 5, 4, 3, 2, 1, 0". |
| `labels, imp_series, click_series, rev_series = [], [], [], []` | "Four lists". |
| `for d in days:` | "Loop". |
| `qs = AdImpression.objects.filter(created_at__date=d)` | "Query for the day". |
| `labels.append(d.strftime("%m/%d"))` | "Date label". |
| `imp_series.append(qs.count())` | "Count". |
| `click_series.append(qs.filter(clicked=True).count())` | "Clicks". |
| `rev_series.append(float(qs.aggregate(t=Sum("cost"))["t"] or 0))` | "Revenue". |
| `return render(request, "ads/dashboard.html", {...})` | "Render with context". |
| `"chart_labels": json.dumps(labels)` | **"Convert to JSON"**. `json.dumps` = "to a JSON string". |
| `"chart_impressions": json.dumps(imp_series)` | "Chart data". |

---

### 🔹 File 16: `ads/urls.py`

**🎯 Purpose:** `URL` map of the `ads` app.

```python
from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("blog/", views.blog, name="blog"),
    path("video/", views.video, name="video"),
    path("audio/", views.audio, name="audio"),
    path("app/", views.app_simulator, name="app_simulator"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("api/ads/serve/<str:placement>/", views.api_serve_ad, name="api_serve_ad"),
    path("api/ads/click/<int:impression_id>/", views.api_click_ad, name="api_click_ad"),
    path("api/ads/skip/<int:impression_id>/", views.api_skip_ad, name="api_skip_ad"),
    path("api/ads/complete/<int:impression_id>/", views.api_complete_ad, name="api_complete_ad"),
    path("api/ads/premium/subscribe/", views.api_subscribe_premium, name="api_subscribe_premium"),
    path("api/ads/premium/cancel/", views.api_cancel_premium, name="api_cancel_premium"),
]
```

| Line | Explanation |
|-----|-------|
| `from django.urls import path` | "Define a route". |
| `from . import views` | "Views". |
| `path("", views.home, name="home")` | "`/` → `home`". |
| `path("blog/", views.blog, name="blog")` | "`/blog/` → `blog`". |
| `path("video/", views.video, name="video")` | "`/video/` → `video`". |
| `path("audio/", views.audio, name="audio")` | "`/audio/` → `audio`". |
| `path("app/", views.app_simulator, name="app_simulator")` | "`/app/` → `app_simulator`". |
| `path("dashboard/", views.dashboard, name="dashboard")` | "`/dashboard/` → `dashboard`". |
| `path("api/ads/serve/<str:placement>/", ...)` | **"Dynamic pattern"**. `<str:placement>` = "a part of the `URL` that is passed to the view". |
| `path("api/ads/click/<int:impression_id>/", ...)` | `<int:impression_id>` = "integer". |
| `path("api/ads/premium/subscribe/", ...)` | "Subscribe". |
| `path("api/ads/premium/cancel/", ...)` | "Cancel". |

---

### 🔹 File 17: `ads/management/commands/seed_ads.py`

**🎯 Purpose:** fills the database with 12 real ads for testing.

```python
"""Seed real ad campaigns with distinct placements and real media URLs."""

from decimal import Decimal

from django.core.management.base import BaseCommand

from ads.models import Ad

GVT = "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample"
AUDIO = "https://www.soundhelix.com/examples/mp3"

ADS = [
    {
        "title": "Summer Sale Banner",
        "advertiser": "Acme Store",
        "ad_type": "banner",
        "placement": "home",
        "target_url": "https://example.com/summer",
        "media_url": "https://picsum.photos/seed/adsummer/1200/300",
        "cpm": Decimal("50.00"),
    },
    # ... 11 more ads
]


class Command(BaseCommand):
    help = "Seed real ad campaigns with distinct placements."

    def handle(self, *args, **options):
        created = updated = 0
        for item in ADS:
            defaults = {k: v for k, v in item.items() if k != "title"}
            defaults.setdefault("budget_total", Decimal("1000.0000"))
            defaults.setdefault("daily_cap", 1000)
            defaults.setdefault("total_cap", 100000)
            defaults.setdefault("frequency_cap", 5)
            defaults.setdefault("frequency_window_seconds", 3600)
            defaults.setdefault("duration_seconds", 0)
            defaults.setdefault("skip_after_seconds", 0)
            defaults["is_active"] = True

            obj, was_created = Ad.objects.update_or_create(
                title=item["title"], defaults=defaults
            )
            if was_created:
                created += 1
            else:
                updated += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded ads: {created} created, {updated} updated."
            )
        )
```

| Line | Explanation |
|-----|-------|
| `from decimal import Decimal` | "Exact decimal number". |
| `from django.core.management.base import BaseCommand` | **"Base command class"**. |
| `from ads.models import Ad` | "The `Ad` model". |
| `GVT = "..."` | "Base address of the Google videos". |
| `AUDIO = "..."` | "Base address of the SoundHelix audio files". |
| `ADS = [...]` | "List of 12 ads". |
| `"title": "Summer Sale Banner"` | "Title". |
| `"ad_type": "banner"` | "Type". |
| `"placement": "home"` | "Placement". |
| `"media_url": "..."` | "Media address". |
| `"cpm": Decimal("50.00")` | "CPM". |
| `class Command(BaseCommand):` | **"Command class"**. |
| `help = "..."` | "Command description". |
| `def handle(self, *args, **options):` | **"Main method"**. |
| `created = updated = 0` | "Two counters". |
| `for item in ADS:` | "Loop". |
| `defaults = {k: v for k, v in item.items() if k != "title"}` | **"Copy of the dictionary without `title`"**. |
| `defaults.setdefault("budget_total", ...)` | "If missing, set a default". |
| `Ad.objects.update_or_create(title=..., defaults=...)` | **"Either create or update"**. `title` = "the key". `defaults` = "the values". |
| `if was_created: created += 1 else: updated += 1` | "Counting". |
| `self.stdout.write(...)` | "Print". |
| `self.style.SUCCESS(...)` | "Green color". |

---

### 🔹 File 18: `ads/templates/ads/base.html`

**🎯 Purpose:** base template. All pages inherit from it.

```html
{% load static %}
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>{% block title %}Ad Platform{% endblock %}</title>
    <link rel="stylesheet" href="{% static 'ads/ads.css' %}">
    {% csrf_token %}
</head>
<body>
<nav class="nav">
    <a href="/">Home</a>
    <a href="/blog/">Blog</a>
    <a href="/video/">Video</a>
    <a href="/audio/">Audio</a>
    <a href="/app/">App</a>
    <a href="/dashboard/" class="nav-right">Dashboard</a>
</nav>
<main class="container">
    {% block content %}{% endblock %}
</main>
<script src="{% static 'ads/ads.js' %}"></script>
{% block scripts %}{% endblock %}
</body>
</html>
```

| Line | Explanation |
|-----|-------|
| `{% load static %}` | **"Load `static`"**. Enables the `static` tag. |
| `<!DOCTYPE html>` | "Declare HTML5". |
| `<html lang="en">` | "Start of HTML". `lang` = "language". |
| `<head>` | "Page head". |
| `<meta charset="UTF-8">` | "Character encoding". |
| `<title>{% block title %}Ad Platform{% endblock %}</title>` | **"Page title"**. `{% block %}` = "a placeholder to override". |
| `<link rel="stylesheet" href="{% static 'ads/ads.css' %}">` | **"CSS"**. `{% static %}` = "address of a static file". |
| `{% csrf_token %}` | **"CSRF token"**. For forms. |
| `<body>` | "Body". |
| `<nav class="nav">` | "Navigation bar". |
| `<a href="/">Home</a>` | "Link". |
| `<main class="container">` | "Content". |
| `{% block content %}{% endblock %}` | "Content placeholder". |
| `<script src="{% static 'ads/ads.js' %}"></script>` | "JS". |
| `{% block scripts %}{% endblock %}` | "Script placeholder". |

---

### 🔹 File 19: `ads/templates/ads/home.html`

**🎯 Purpose:** home page with 3 ad slots.

```html
{% extends "ads/base.html" %}
{% block title %}Home{% endblock %}
{% block content %}
<h1>Ad-Supported Landing Page</h1>
<p>Three real ad slots — top, middle, bottom. Each has its own placement.</p>

<div class="ad-slot ad-slot-top" id="slot-home-top"></div>

<section class="content-section">
    <h2>Our Features</h2>
    <p>Lorem ipsum dolor sit amet...</p>
</section>

<div class="ad-slot ad-slot-mid" id="slot-home-mid"></div>

<section class="content-section">
    <h2>Pricing</h2>
    <p>More content here...</p>
</section>

<div class="ad-slot ad-slot-bottom" id="slot-home-bottom"></div>
{% endblock %}
{% block scripts %}
<script>
    loadAdIntoSlot("home", "slot-home-top");
    loadAdIntoSlot("home_mid", "slot-home-mid");
    loadAdIntoSlot("home_bottom", "slot-home-bottom");
</script>
{% endblock %}
```

| Line | Explanation |
|-----|-------|
| `{% extends "ads/base.html" %}` | **"Inheritance"**. This template inherits from `base.html`. |
| `{% block title %}Home{% endblock %}` | "Fill the `title` block". |
| `{% block content %}` | "Start of content". |
| `<div class="ad-slot ..." id="slot-home-top"></div>` | **"Ad slot"**. `id` = "identifier". |
| `loadAdIntoSlot("home", "slot-home-top")` | **"Call the JS function"**. Loads an ad for `placement="home"` into `slot-home-top`. |
| `loadAdIntoSlot("home_mid", "slot-home-mid")` | "Middle slot". |
| `loadAdIntoSlot("home_bottom", "slot-home-bottom")` | "Bottom slot". |

---

### 🔹 File 20: `ads/templates/ads/blog.html`

**🎯 Purpose:** blog with 4 ad slots.

```html
{% extends "ads/base.html" %}
{% block title %}Blog{% endblock %}
{% block content %}
<div class="blog-layout">
    <div class="blog-top-ad ad-slot" id="slot-blog-top"></div>

    <div class="blog-main">
        <article>
            <h1>How Ad Tech Actually Works</h1>
            <p>Ad platforms decide in under 50ms...</p>
            <p>Rate limiting and frequency capping...</p>
            <div class="blog-mid-ad ad-slot" id="slot-blog-native"></div>
            <h2>Frequency Capping</h2>
            <p>If you see the same ad 20 times...</p>
        </article>
    </div>

    <aside class="blog-sidebar">
        <div class="blog-sidebar-ad ad-slot" id="slot-blog-sidebar"></div>
    </aside>

    <div class="blog-footer-ad ad-slot" id="slot-blog-footer"></div>
</div>
{% endblock %}
{% block scripts %}
<script>
    loadAdIntoSlot("blog_top", "slot-blog-top");
    loadAdIntoSlot("blog", "slot-blog-native");
    loadAdIntoSlot("blog_sidebar", "slot-blog-sidebar");
    loadAdIntoSlot("blog_footer", "slot-blog-footer");
</script>
{% endblock %}
```

| Line | Explanation |
|-----|-------|
| `<div class="blog-layout">` | "Blog layout". A `grid` layout. |
| `<div class="blog-top-ad ad-slot" id="slot-blog-top">` | "Top slot". |
| `<div class="blog-main">` | "Main column". |
| `<article>` | "Article". |
| `<div class="blog-mid-ad ad-slot" id="slot-blog-native">` | "Middle slot". |
| `<aside class="blog-sidebar">` | "Sidebar". |
| `<div class="blog-footer-ad ad-slot" id="slot-blog-footer">` | "Bottom slot". |
| `loadAdIntoSlot("blog_top", ...)` | "Placement `blog_top`". |
| `loadAdIntoSlot("blog", ...)` | "Placement `blog`". |
| `loadAdIntoSlot("blog_sidebar", ...)` | "Placement `blog_sidebar`". |
| `loadAdIntoSlot("blog_footer", ...)` | "Placement `blog_footer`". |

---

### 🔹 File 21: `ads/templates/ads/video.html`

**🎯 Purpose:** real video player with `pre-roll` + `mid-roll`.

```html
{% extends "ads/base.html" %}
{% block title %}Video{% endblock %}
{% block content %}
<h1>Real Video Player with Pre-roll and Mid-roll Ads</h1>
<p>Click Play → real pre-roll ad plays → then real video...</p>

<div class="video-container">
    <video id="main-video" controls preload="auto" playsinline src="{{ content_url }}"></video>

    <div class="ad-overlay" id="ad-overlay" style="display:none;">
        <video id="ad-video" playsinline></video>
        <div class="ad-info">
            <div class="ad-label">Advertisement</div>
            <div class="ad-title" id="ad-title"></div>
            <div class="ad-actions">
                <button id="ad-click" class="btn btn-primary">Visit Advertiser</button>
                <button id="ad-skip" class="btn btn-secondary" style="display:none;">Skip Ad</button>
            </div>
            <div class="ad-timer" id="ad-timer"></div>
        </div>
    </div>
</div>

<div id="video-error" style="color:#dc2626; margin-top:.5rem; display:none;"></div>
{% endblock %}
{% block scripts %}
<script>
    const mv = document.getElementById("main-video");
    mv.addEventListener("loadeddata", () => console.log("✅ Main video loaded, duration:", mv.duration));
    mv.addEventListener("error", (e) => {
        const el = document.getElementById("video-error");
        el.style.display = "block";
        el.textContent = "⚠️ Video failed to load. Open F12 Console for details.";
        console.error("Main video error:", mv.error, "src:", mv.src);
    });
    initVideoPlayer({{ mid_roll_at }});
</script>
{% endblock %}
```

| Line | Explanation |
|-----|-------|
| `<video id="main-video" controls preload="auto" playsinline src="{{ content_url }}">` | **"Main video"**. `controls` = "playback buttons". `preload="auto"` = "load in advance". `playsinline` = "play inside the page". `src` = "address". `{{ content_url }}` = "from the context". |
| `<div class="ad-overlay" style="display:none;">` | **"Ad overlay"**. `display:none` = "hidden at first". |
| `<video id="ad-video" playsinline></video>` | "Ad video". JS sets its `src`. |
| `<div class="ad-label">Advertisement</div>` | "Label". |
| `<div class="ad-title" id="ad-title"></div>` | "Title". |
| `<button id="ad-click">` | "Click". |
| `<button id="ad-skip" style="display:none;">` | "Skip, hidden". |
| `mv.addEventListener("loadeddata", ...)` | **"Listener"**. `addEventListener` = "listen". `loadeddata` = "when loaded". `() => ...` = "arrow function". |
| `mv.addEventListener("error", (e) => {...})` | "Listen for errors". |
| `el.style.display = "block"` | "Show". |
| `initVideoPlayer({{ mid_roll_at }});` | **"Call JS"**. `{{ mid_roll_at }}` = "from the context". |

---

### 🔹 File 22: `ads/templates/ads/audio.html`

**🎯 Purpose:** real audio player with `mid-roll`.

```html
{% extends "ads/base.html" %}
{% block title %}Audio{% endblock %}
{% block content %}
<h1>Real Audio Player with Mid-roll Ad</h1>
<p>Play the podcast → real audio streams. At 20s a real audio ad interrupts.</p>

<div class="audio-container">
    <div class="audio-header">
        <h3>Podcast Episode #1</h3>
        <p>Sample audio content (SoundHelix)</p>
    </div>
    <audio id="main-audio" controls preload="auto">
        <source src="{{ content_url }}" type="audio/mpeg">
    </audio>

    <div class="ad-overlay" id="audio-ad-overlay" style="display:none;">
        <div class="ad-box">
            <div class="ad-label">Audio Ad</div>
            <div class="ad-title" id="audio-ad-title"></div>
            <div class="ad-advertiser" id="audio-ad-advertiser"></div>
            <audio id="audio-ad-element" controls style="width:100%;"></audio>
            <div class="ad-actions">
                <button id="audio-ad-click" class="btn btn-primary">Visit Advertiser</button>
            </div>
            <div class="ad-timer" id="audio-ad-timer"></div>
        </div>
    </div>
</div>
{% endblock %}
{% block scripts %}
<script>
    initAudioPlayer({{ mid_roll_at }});
</script>
{% endblock %}
```

| Line | Explanation |
|-----|-------|
| `<audio id="main-audio" controls preload="auto">` | **"Main track"**. |
| `<source src="{{ content_url }}" type="audio/mpeg">` | **"Source"**. `type` = "type". `audio/mpeg` = "MP3". |
| `<audio id="audio-ad-element">` | "Ad audio". |
| `initAudioPlayer({{ mid_roll_at }})` | "Start". |

---

### 🔹 File 23: `ads/templates/ads/app_simulator.html`

**🎯 Purpose:** locked app. Unlocked by an ad or premium.

```html
{% extends "ads/base.html" %}
{% block title %}App Simulator{% endblock %}
{% block content %}
<h1>Mobile App Simulator — Locked Until Ad or Premium</h1>

<div class="phone-frame">
    <div class="phone-status">
        {% if is_premium %}
        <span class="premium-badge">Premium ✓</span>
        {% else %}
        <span class="free-badge">Free</span>
        {% endif %}
    </div>

    <div class="app-content {% if not is_premium %}blurred{% endif %}" id="app-content">
        <h2 id="screen-title">Home</h2>
        <div id="screen-body">
            <div class="app-item">Item 1</div>
            <div class="app-item">Item 2</div>
            <div class="app-item">Item 3</div>
        </div>
    </div>

    <nav class="app-nav">
        <button onclick="switchScreen('home')">Home</button>
        <button onclick="switchScreen('profile')">Profile</button>
        <button onclick="switchScreen('settings')">Settings</button>
    </nav>
</div>

{% if is_premium %}
<div class="controls">
    <button onclick="cancelPremium()" class="btn btn-secondary">Cancel Premium (test)</button>
</div>
{% endif %}

<div class="modal" id="lock-modal" style="display:{% if not is_premium %}flex{% else %}none{% endif %};">
    <div class="modal-box">
        <h2>App Locked</h2>
        <p>Watch a short ad to unlock for this session, or subscribe to Premium.</p>
        <button onclick="watchAdAndUnlock()" class="btn btn-primary">Watch Ad</button>
        <button onclick="subscribePremium()" class="btn btn-secondary">Subscribe Premium</button>
    </div>
</div>

<div class="modal" id="interstitial-overlay" style="display:none;">
    <div class="ad-box">
        <div class="ad-label">Advertisement</div>
        <div class="ad-title" id="interstitial-title"></div>
        <video id="interstitial-video" playsinline></video>
        <div class="ad-actions">
            <button id="interstitial-click" class="btn btn-primary">Visit</button>
            <button id="interstitial-skip" class="btn btn-secondary" style="display:none;">Skip</button>
        </div>
        <div class="ad-timer" id="interstitial-timer"></div>
    </div>
</div>
{% endblock %}
{% block scripts %}
<script>
    initAppPage({{ is_premium|yesno:"true,false" }});
</script>
{% endblock %}
```

| Line | Explanation |
|-----|-------|
| `{% if is_premium %}` | **"Condition"**. If premium. |
| `{% else %}` | "Otherwise". |
| `{% endif %}` | "End of the condition". |
| `Premium ✓` | "Premium badge". |
| `class="app-content {% if not is_premium %}blurred{% endif %}"` | **"Dynamic class"**. If not premium, `blurred`. |
| `style="display:{% if not is_premium %}flex{% else %}none{% endif %};"` | "Show or hide". |
| `onclick="switchScreen('home')"` | "Click". |
| `{{ is_premium\|yesno:"true,false" }}` | **"The `yesno` filter"**. `True` → `"true"`. `False` → `"false"`. |

---

### 🔹 File 24: `ads/templates/ads/dashboard.html`

**🎯 Purpose:** dashboard with 6 cards + 3 charts + a table.

```html
{% extends "ads/base.html" %}
{% block title %}Ad Dashboard{% endblock %}
{% block content %}
<h1>Ad Platform Dashboard</h1>

<div class="stats-grid">
    <div class="stat-card"><div class="stat-label">Impressions</div><div class="stat-value">{{ total_impressions }}</div></div>
    <div class="stat-card"><div class="stat-label">Clicks</div><div class="stat-value">{{ total_clicks }}</div></div>
    <div class="stat-card"><div class="stat-label">CTR</div><div class="stat-value">{{ ctr }}%</div></div>
    <div class="stat-card"><div class="stat-label">Revenue</div><div class="stat-value">${{ total_revenue|floatformat:2 }}</div></div>
    <div class="stat-card"><div class="stat-label">Skips</div><div class="stat-value">{{ total_skips }}</div></div>
    <div class="stat-card"><div class="stat-label">Completions</div><div class="stat-value">{{ total_completions }}</div></div>
</div>

<div class="charts-grid">
    <div class="chart-card"><h3>Impressions (7 days)</h3><canvas id="chartImpressions"></canvas></div>
    <div class="chart-card"><h3>Clicks (7 days)</h3><canvas id="chartClicks"></canvas></div>
    <div class="chart-card"><h3>Revenue (7 days)</h3><canvas id="chartRevenue"></canvas></div>
</div>

<h2>Per-Ad Stats</h2>
<table class="data-table">
    <thead>
        <tr>
            <th>Ad</th><th>Type</th><th>Placement</th><th>Active</th>
            <th>Impressions</th><th>Clicks</th><th>Skips</th><th>Revenue</th>
            <th>Remaining Budget</th>
        </tr>
    </thead>
    <tbody>
        {% for ad in ads_stats %}
        <tr>
            <td>{{ ad.title }}</td>
            <td>{{ ad.get_ad_type_display }}</td>
            <td>{{ ad.get_placement_display }}</td>
            <td>{% if ad.is_active %}✅{% else %}⏸{% endif %}</td>
            <td>{{ ad.impression_count }}</td>
            <td>{{ ad.click_count }}</td>
            <td>{{ ad.skip_count }}</td>
            <td>${{ ad.revenue|default:"0"|floatformat:2 }}</td>
            <td>{% if ad.remaining_budget is None %}Unlimited{% else %}${{ ad.remaining_budget|floatformat:2 }}{% endif %}</td>
        </tr>
        {% empty %}
        <tr><td colspan="9">No ads yet. Run <code>python manage.py seed_ads</code>.</td></tr>
        {% endfor %}
    </tbody>
</table>
{% endblock %}
{% block scripts %}
<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
<script>
const labels = {{ chart_labels|safe }};
const mkChart = (id, label, data, color) => {
    new Chart(document.getElementById(id), {
        type: "line",
        data: { labels, datasets: [{ label, data, borderColor: color, fill: false, tension: 0.3 }] },
        options: { responsive: true, plugins: { legend: { display: false } } }
    });
};
mkChart("chartImpressions", "Impressions", {{ chart_impressions|safe }}, "#2563eb");
mkChart("chartClicks", "Clicks", {{ chart_clicks|safe }}, "#16a34a");
mkChart("chartRevenue", "Revenue $", {{ chart_revenue|safe }}, "#f59e0b");
</script>
{% endblock %}
```

| Line | Explanation |
|-----|-------|
| `<div class="stats-grid">` | "Card grid". |
| `<div class="stat-card">` | "Card". |
| `<div class="stat-label">Impressions</div>` | "Label". |
| `<div class="stat-value">{{ total_impressions }}</div>` | "Value". `{{ ... }}` = "variable". |
| `{{ total_revenue\|floatformat:2 }}` | **"Filter"**. `floatformat:2` = "2 decimal places". |
| `<canvas id="chartImpressions"></canvas>` | "Canvas". `Chart.js` draws on it. |
| `<thead>` | "Table head". |
| `<tbody>` | "Table body". |
| `{% for ad in ads_stats %}` | **"Loop"**. |
| `{% empty %}` | **"If it is empty"**. |
| `<tr>` | "Row". |
| `<td>` | "Cell". |
| `{{ ad.get_ad_type_display }}` | **"Display method"**. `Django` automatically creates a `get_<field>_display` method for every field with `choices`. |
| `{% if ad.is_active %}✅{% else %}⏸{% endif %}` | "Condition". |
| `{{ ad.revenue\|default:"0"\|floatformat:2 }}` | "Chained filters". `default` = "if empty, use this". `floatformat` = "decimals". |
| `{{ ad.remaining_budget is None }}` | "Is it `None`?". |
| `{{ chart_labels\|safe }}` | **"The `safe` filter"**. No escaping. Needed for JSON. |
| `const mkChart = (id, label, data, color) => {...}` | **"Arrow function"**. `=>` = "function". |
| `new Chart(document.getElementById(id), {...})` | "Create a chart". `type: "line"` = "line chart". |
| `datasets: [{ label, data, ... }]` | "Data". |
| `borderColor: color` | "Line color". |
| `fill: false` | "No fill". |
| `tension: 0.3` | "Line curvature". |
| `mkChart("chartImpressions", ...)` | "Call". |
| `#2563eb` | "Blue color". |

---

### 🔹 File 25: `ads/templates/registration/login.html`

**🎯 Purpose:** login form.

```html
{% load static %}
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Login</title>
    <link rel="stylesheet" href="{% static 'ads/ads.css' %}">
</head>
<body class="login-body">
<div class="login-card">
    <h1>Sign in</h1>
    <form method="post">
        {% csrf_token %}
        {{ form.as_p }}
        <button type="submit" class="btn btn-primary">Sign in</button>
    </form>
</div>
</body>
</html>
```

| Line | Explanation |
|-----|-------|
| `{% load static %}` | "Load `static`". |
| `<body class="login-body">` | "Body with a class". |
| `<form method="post">` | **"POST form"**. |
| `{% csrf_token %}` | **"CSRF token"**. Security. |
| `{{ form.as_p }}` | **"Render the form"**. `as_p` = "as paragraphs". |
| `<button type="submit">` | "Submit button". |

---

### 🔹 File 26: `ads/static/ads/ads.css`

**🎯 Purpose:** `UI` styles. Sections:

```css
* { box-sizing: border-box; margin: 0; padding: 0; }   /* ① Base */
body { font-family: system-ui, -apple-system, sans-serif; background: #f8fafc; color: #0f172a; }

/* ② Navigation */
.nav { display: flex; gap: 1rem; padding: 1rem 2rem; background: #1e293b; color: #fff; }
.nav a { color: #cbd5e1; text-decoration: none; padding: 0.4rem 0.8rem; border-radius: 6px; }
.nav a:hover { background: #334155; color: #fff; }
.nav-right { margin-left: auto; }

/* ③ Ad slot */
.ad-slot { min-height: 120px; border: 2px dashed #cbd5e1; border-radius: 8px; ... }
.ad-card { display: flex; gap: 1rem; padding: 1rem; background: #fff; ... }
.ad-card img { max-width: 160px; border-radius: 6px; }
.ad-card-title { font-weight: 600; font-size: 1.1rem; }
.ad-card-cta { padding: .4rem .8rem; background: #2563eb; color: #fff; ... }

/* ④ Player */
.video-container { position: relative; background: #000; border-radius: 12px; overflow: hidden; }
.video-container #main-video { width: 100%; display: block; }
.ad-overlay { position: absolute; inset: 0; background: rgba(0,0,0,.95); ... }
.ad-overlay #ad-video { width: 100%; max-height: 70%; border-radius: 8px; }

/* ⑤ Audio */
.audio-container { background: #fff; padding: 2rem; border-radius: 12px; ... }
.audio-container audio { width: 100%; }

/* ⑥ App */
.phone-frame { width: 360px; background: #0f172a; border-radius: 24px; ... }
.phone-status { padding: .5rem 1rem; text-align: center; background: #1e293b; color: #fff; }
.premium-badge { background: #f59e0b; color: #0f172a; ... }
.free-badge { background: #475569; color: #fff; ... }
.app-content { flex: 1; padding: 1.5rem; color: #f1f5f9; }
.app-content.blurred { filter: blur(8px); pointer-events: none; }
.app-item { padding: 1rem; background: #1e293b; border-radius: 8px; margin-bottom: .5rem; }
.app-nav { display: grid; grid-template-columns: repeat(3, 1fr); background: #1e293b; }

/* ⑦ Modal */
.modal { position: fixed; inset: 0; background: rgba(0,0,0,.75); display: flex; ... }
.modal-box { background: #fff; padding: 2rem; border-radius: 12px; ... }

/* ⑧ Dashboard */
.stats-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); gap: 1rem; }
.stat-card { background: #fff; padding: 1rem; border-radius: 8px; }
.stat-label { font-size: .8rem; color: #64748b; text-transform: uppercase; }
.stat-value { font-size: 1.6rem; font-weight: 700; }
.charts-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); }
.chart-card { background: #fff; padding: 1rem; border-radius: 8px; }
.data-table { width: 100%; border-collapse: collapse; }
.data-table th, .data-table td { padding: .75rem; text-align: left; border-bottom: 1px solid #e2e8f0; }
.data-table th { background: #f1f5f9; font-weight: 600; }

/* ⑨ Login */
.login-body { display: flex; align-items: center; justify-content: center; min-height: 100vh; background: #0f172a; }
.login-card { background: #fff; padding: 2rem; border-radius: 12px; width: 340px; }

/* ⑩ Blog layout */
.blog-layout { display: grid; grid-template-columns: 1fr 280px; ... }
.blog-top-ad { grid-area: top; }
.blog-main { grid-area: main; background: #fff; padding: 1.5rem; border-radius: 8px; }
.blog-sidebar { grid-area: sidebar; display: flex; flex-direction: column; gap: 1rem; }
```

| Part | Explanation |
|-----|-------|
| `* { box-sizing: border-box; margin: 0; padding: 0; }` | **`*`** = "all elements". `margin: 0; padding: 0` = "remove default spacing". |
| `display: flex` | **"Flexible layout"**. |
| `gap: 1rem` | "Space between children". |
| `background: #1e293b` | "Background color". |
| `text-decoration: none` | "Remove the link underline". |
| `border-radius: 6px` | "Rounded corners". |
| `:hover` | **"Pseudo-class"**. When the mouse is over it. |
| `margin-left: auto` | "Push to the right". |
| `min-height: 120px` | "Minimum height". |
| `border: 2px dashed #cbd5e1` | "Dashed border". |
| `position: relative` | "Reference point" for `absolute` children. |
| `position: absolute; inset: 0` | "0 from all four sides". |
| `filter: blur(8px)` | "Blur". |
| `pointer-events: none` | "Not clickable". |
| `grid-template-columns: repeat(3, 1fr)` | "3 equal columns". |
| `grid-template-columns: repeat(auto-fit, minmax(160px, 1fr))` | **"Responsive"**. As many as fit. |
| `border-collapse: collapse` | "Remove the space between cells". |
| `text-transform: uppercase` | "Capital letters". |
| `grid-area: top` | "Area name". |

---

### 🔹 File 27: `ads/static/ads/ads.js`

**🎯 Purpose:** client-side logic.

```javascript
// ① Utility
function getCookie(name) {
    const value = `; ${document.cookie}`;
    const parts = value.split(`; ${name}=`);
    if (parts.length === 2) return decodeURIComponent(parts.pop().split(";").shift());
    return null;
}

async function postJSON(url) {
    const res = await fetch(url, {
        method: "POST",
        headers: { "X-CSRFToken": getCookie("csrftoken") },
    });
    return res.json();
}

async function fetchAd(placement, adType) {
    let url = `/api/ads/serve/${placement}/`;
    if (adType) url += `?ad_type=${encodeURIComponent(adType)}`;
    const res = await fetch(url);
    if (res.status === 429) return { error: "rate_limited" };
    return res.json();
}

async function trackClick(impressionId) {
    try { await postJSON(`/api/ads/click/${impressionId}/`); } catch (e) {}
}

// ② Slot loader
async function loadAdIntoSlot(placement, slotId) {
    const slot = document.getElementById(slotId);
    if (!slot) return;

    const data = await fetchAd(placement);
    if (data.error) {
        slot.innerHTML = `<div class="ad-placeholder">⚠️ Rate limited</div>`;
        return;
    }
    if (!data.ad) {
        slot.innerHTML = `<div class="ad-placeholder">No ad available</div>`;
        return;
    }
    const ad = data.ad;
    slot.innerHTML = `
        <div class="ad-card">
            ${ad.media ? `<img src="${ad.media}" alt="${ad.title}" onerror="this.style.display='none'">` : ""}
            <div class="ad-card-body">
                <div class="ad-card-title">${ad.title}</div>
                <div class="ad-card-advertiser">by ${ad.advertiser}</div>
                <a href="${ad.target_url}" class="ad-card-cta"
                   onclick="trackClick(${data.impression_id})"
                   target="_blank">Learn more</a>
            </div>
        </div>
    `;
}

// ③ Video
const videoState = {
    preRollDone: false,
    midRollShown: false,
    adPlaying: false,
    handlingPlay: false,
    handlingMidRoll: false,
    midRollAt: 10,
};

function initVideoPlayer(midRollAt) {
    videoState.preRollDone = false;
    videoState.midRollShown = false;
    videoState.midRollAt = midRollAt;

    const mainVideo = document.getElementById("main-video");

    mainVideo.addEventListener("play", async function () {
        if (videoState.handlingPlay || videoState.adPlaying) return;
        if (videoState.preRollDone) return;

        videoState.handlingPlay = true;
        mainVideo.pause();

        await playVideoAdOverlay("pre_roll");

        videoState.preRollDone = true;
        videoState.handlingPlay = false;
        try { await mainVideo.play(); } catch (e) {}
    });

    mainVideo.addEventListener("timeupdate", async function () {
        if (videoState.handlingMidRoll || videoState.adPlaying) return;
        if (videoState.midRollShown) return;
        if (mainVideo.currentTime < videoState.midRollAt) return;

        videoState.handlingMidRoll = true;
        mainVideo.pause();

        await playVideoAdOverlay("mid_roll");

        videoState.midRollShown = true;
        videoState.handlingMidRoll = false;
        try { await mainVideo.play(); } catch (e) {}
    });
}

async function playVideoAdOverlay(adType) {
    videoState.adPlaying = true;

    const data = await fetchAd("video", adType);
    if (data.error || !data.ad || !data.ad.media) {
        videoState.adPlaying = false;
        return;
    }

    const ad = data.ad;
    const overlay = document.getElementById("ad-overlay");
    const adVideo = document.getElementById("ad-video");
    const titleEl = document.getElementById("ad-title");
    const skipBtn = document.getElementById("ad-skip");
    const clickBtn = document.getElementById("ad-click");
    const timerEl = document.getElementById("ad-timer");

    titleEl.textContent = `${ad.title} — ${ad.advertiser}`;
    adVideo.src = ad.media;
    overlay.style.display = "flex";
    skipBtn.style.display = "none";
    timerEl.textContent = "";

    clickBtn.onclick = () => {
        trackClick(data.impression_id);
        window.open(ad.target_url, "_blank");
    };

    return new Promise((resolve) => {
        let elapsed = 0;
        let skipped = false;
        let ended = false;
        const skipAfter = ad.skip_after_seconds || 5;
        const duration = ad.duration_seconds || 15;

        const tick = setInterval(() => {
            elapsed++;
            const remaining = Math.max(0, duration - elapsed);
            timerEl.textContent = `Ad ends in ${remaining}s`;
            if (skipAfter > 0 && elapsed >= skipAfter) {
                skipBtn.style.display = "inline-block";
            }
            if (elapsed >= duration + 3) {
                if (!ended && !skipped) postJSON(`/api/ads/complete/${data.impression_id}/`);
                finish();
            }
        }, 1000);

        skipBtn.onclick = async () => {
            skipped = true;
            await postJSON(`/api/ads/skip/${data.impression_id}/`);
            finish();
        };

        adVideo.onended = async () => {
            ended = true;
            await postJSON(`/api/ads/complete/${data.impression_id}/`);
            finish();
        };

        function finish() {
            clearInterval(tick);
            try { adVideo.pause(); } catch (e) {}
            adVideo.src = "";
            overlay.style.display = "none";
            videoState.adPlaying = false;
            resolve();
        }

        adVideo.play().catch((e) => console.warn("ad video play failed:", e));
    });
}

// ④ Audio
const audioState = {
    midRollShown: false,
    adPlaying: false,
    handlingMidRoll: false,
    midRollAt: 20,
};

function initAudioPlayer(midRollAt) {
    audioState.midRollShown = false;
    audioState.adPlaying = false;
    audioState.midRollAt = midRollAt;

    const mainAudio = document.getElementById("main-audio");

    mainAudio.addEventListener("timeupdate", async function () {
        if (audioState.handlingMidRoll || audioState.adPlaying) return;
        if (audioState.midRollShown) return;
        if (mainAudio.currentTime < audioState.midRollAt) return;

        audioState.handlingMidRoll = true;

        mainAudio.pause();
        mainAudio.muted = true;

        await playAudioAdOverlay();

        audioState.midRollShown = true;
        audioState.handlingMidRoll = false;

        mainAudio.muted = false;
        try { await mainAudio.play(); } catch (e) {}
    });
}

async function playAudioAdOverlay() {
    audioState.adPlaying = true;

    const data = await fetchAd("audio");
    if (data.error || !data.ad || !data.ad.media) {
        audioState.adPlaying = false;
        return;
    }

    const ad = data.ad;
    const overlay = document.getElementById("audio-ad-overlay");
    const titleEl = document.getElementById("audio-ad-title");
    const advEl = document.getElementById("audio-ad-advertiser");
    const audioEl = document.getElementById("audio-ad-element");
    const clickBtn = document.getElementById("audio-ad-click");
    const timerEl = document.getElementById("audio-ad-timer");

    titleEl.textContent = ad.title;
    advEl.textContent = "by " + ad.advertiser;
    audioEl.src = ad.media;
    audioEl.muted = false;
    audioEl.load();
    overlay.style.display = "flex";
    timerEl.textContent = "";

    clickBtn.onclick = () => {
        trackClick(data.impression_id);
        window.open(ad.target_url, "_blank");
    };

    return new Promise((resolve) => {
        let elapsed = 0;
        let ended = false;
        const duration = ad.duration_seconds || 20;

        const tick = setInterval(() => {
            elapsed++;
            const remaining = Math.max(0, duration - elapsed);
            timerEl.textContent = `Audio ad ends in ${remaining}s`;
            if (elapsed >= duration + 5) {
                if (!ended) postJSON(`/api/ads/complete/${data.impression_id}/`);
                finish();
            }
        }, 1000);

        audioEl.onended = async () => {
            ended = true;
            await postJSON(`/api/ads/complete/${data.impression_id}/`);
            finish();
        };

        function finish() {
            clearInterval(tick);
            try { audioEl.pause(); } catch (e) {}
            audioEl.src = "";
            overlay.style.display = "none";
            audioState.adPlaying = false;
            resolve();
        }

        audioEl.play().catch((e) => console.warn("audio ad play failed:", e));
    });
}

// ⑤ App
const SCREENS = {
    home: { title: "Home", items: ["Item 1", "Item 2", "Item 3"] },
    profile: { title: "Profile", items: ["Account", "Billing", "Sign out"] },
    settings: { title: "Settings", items: ["Notifications", "Theme", "Language"] },
};

function initAppPage(isPremium) {
    window._isPremium = isPremium;
}

function switchScreen(name) {
    const screen = SCREENS[name];
    if (!screen) return;
    document.getElementById("screen-title").textContent = screen.title;
    document.getElementById("screen-body").innerHTML = screen.items
        .map((i) => `<div class="app-item">${i}</div>`)
        .join("");
}

async function subscribePremium() {
    await postJSON("/api/ads/premium/subscribe/");
    window.location.reload();
}

async function cancelPremium() {
    await postJSON("/api/ads/premium/cancel/");
    window.location.reload();
}

async function watchAdAndUnlock() {
    document.getElementById("lock-modal").style.display = "none";
    await playInterstitialAd();
    document.getElementById("app-content").classList.remove("blurred");
}

async function playInterstitialAd() {
    const data = await fetchAd("app");
    if (data.error || !data.ad || !data.ad.media) return;

    const ad = data.ad;
    const overlay = document.getElementById("interstitial-overlay");
    const titleEl = document.getElementById("interstitial-title");
    const adVideo = document.getElementById("interstitial-video");
    const skipBtn = document.getElementById("interstitial-skip");
    const clickBtn = document.getElementById("interstitial-click");
    const timerEl = document.getElementById("interstitial-timer");

    titleEl.textContent = `${ad.title} — ${ad.advertiser}`;
    adVideo.src = ad.media;
    overlay.style.display = "flex";
    skipBtn.style.display = "none";
    timerEl.textContent = "";

    clickBtn.onclick = () => {
        trackClick(data.impression_id);
        window.open(ad.target_url, "_blank");
    };

    return new Promise((resolve) => {
        let elapsed = 0;
        let skipped = false;
        let ended = false;
        const skipAfter = ad.skip_after_seconds || 5;
        const duration = ad.duration_seconds || 10;

        const tick = setInterval(() => {
            elapsed++;
            const remaining = Math.max(0, duration - elapsed);
            timerEl.textContent = `Ad ends in ${remaining}s`;
            if (skipAfter > 0 && elapsed >= skipAfter) {
                skipBtn.style.display = "inline-block";
            }
            if (elapsed >= duration + 3) {
                if (!ended && !skipped) postJSON(`/api/ads/complete/${data.impression_id}/`);
                finish();
            }
        }, 1000);

        skipBtn.onclick = async () => {
            skipped = true;
            await postJSON(`/api/ads/skip/${data.impression_id}/`);
            finish();
        };

        adVideo.onended = async () => {
            ended = true;
            await postJSON(`/api/ads/complete/${data.impression_id}/`);
            finish();
        };

        function finish() {
            clearInterval(tick);
            try { adVideo.pause(); } catch (e) {}
            adVideo.src = "";
            overlay.style.display = "none";
            resolve();
        }

        adVideo.play().catch((e) => console.warn("interstitial play failed:", e));
    });
}
```

| Part | Explanation |
|-----|-------|
| `function getCookie(name)` | **"Get a cookie"**. `document.cookie` = "the cookie string". `split` = "split". `decodeURIComponent` = "decode". |
| `async function postJSON(url)` | **`async`** = "asynchronous". `await` = "wait". `fetch` = "request". `method: "POST"`. `headers: {"X-CSRFToken": ...}` = "CSRF header". `return res.json()` = "JSON response". |
| `async function fetchAd(placement, adType)` | "Fetch an ad". `encodeURIComponent` = "URL encoding". `res.status === 429` = "limited". |
| `async function trackClick(impressionId)` | "Record a click". `try/catch` = "try / catch errors". |
| `async function loadAdIntoSlot(placement, slotId)` | "Load into a slot". `getElementById` = "get an element". `innerHTML` = "set the HTML". |
| `if (data.error)` | "If there is an error". |
| `if (!data.ad)` | "If there is no ad". |
| `${ad.media ? ``<img src="...">`` : ""}` | **"Ternary expression"**. "If there is media, an `img`". |
| `onerror="this.style.display='none'"` | "On error, hide". |
| `const videoState = {...}` | "State". `false` = "not done". |
| `function initVideoPlayer(midRollAt)` | "Set up the player". |
| `mainVideo.addEventListener("play", ...)` | **The `play` event**. When the user presses Play. |
| `if (videoState.handlingPlay \|\| videoState.adPlaying) return;` | "If we are already processing, return". |
| `if (videoState.preRollDone) return;` | "If the pre-roll is done, return". |
| `videoState.handlingPlay = true;` | "Flag". |
| `mainVideo.pause();` | "Pause". |
| `await playVideoAdOverlay("pre_roll");` | "Show the ad". |
| `videoState.preRollDone = true;` | "Flag". |
| `try { await mainVideo.play(); } catch (e) {}` | "Resume the video". |
| `mainVideo.addEventListener("timeupdate", ...)` | **The `timeupdate` event**. Every few hundred milliseconds. |
| `if (mainVideo.currentTime < videoState.midRollAt) return;` | "If we have not reached that point yet, return". |
| `async function playVideoAdOverlay(adType)` | "Show the ad". |
| `titleEl.textContent = ...` | "Text". |
| `adVideo.src = ad.media;` | "Set `src`". |
| `overlay.style.display = "flex";` | "Show". |
| `clickBtn.onclick = () => {...}` | "Click". `window.open(ad.target_url, "_blank")` = "open in a new tab". |
| `return new Promise((resolve) => {...})` | **`Promise`**. `resolve` = "finished". `reject` = "error". |
| `let elapsed = 0;` | "Counter". |
| `const skipAfter = ad.skip_after_seconds \|\| 5;` | "If 0, default to 5". |
| `const tick = setInterval(() => {...}, 1000);` | **`setInterval`**. Every 1 second. |
| `elapsed++;` | "One second has passed". |
| `const remaining = Math.max(0, duration - elapsed);` | "How much is left". |
| `if (skipAfter > 0 && elapsed >= skipAfter)` | "Show Skip". |
| `if (elapsed >= duration + 3)` | "3 extra seconds" to be safe. |
| `skipBtn.onclick = async () => {...}` | "Skip click". `skipped = true;` "flag". `postJSON(.../skip/...)`. `finish()`. |
| `adVideo.onended = async () => {...}` | "Video ended". `ended = true`. `postJSON(.../complete/...)`. `finish()`. |
| `function finish() { clearInterval(tick); ... }` | "Finish". `clearInterval` = "stop". `resolve()` = "done". |
| `adVideo.play().catch(...)` | **`play()` returns a Promise**. `catch` = "if it fails". **Note:** we do not call `finish()` here because the timer is running. |
| `const audioState = {...}` | "Audio state". |
| `mainAudio.pause(); mainAudio.muted = true;` | **"Mute"**. `muted = true`. |
| `mainAudio.muted = false;` | "Restore the sound". |
| `audioEl.load();` | **"Reload"**. |
| `const SCREENS = {...}` | "App screens". |
| `function initAppPage(isPremium) { window._isPremium = isPremium; }` | "Store globally". |
| `function switchScreen(name) {...}` | "Change screen". `.map(...).join("")` = "convert to HTML". |
| `async function subscribePremium() { await postJSON(...); window.location.reload(); }` | "Subscribe + reload". |
| `async function watchAdAndUnlock() {...}` | "Watch an ad + unlock". `classList.remove("blurred")` = "remove the class". |
| `async function playInterstitialAd() {...}` | "Show an interstitial ad". |

---

## 🚀 Part 9: Running and Testing

### Terminal 1 — Setup

```powershell
cd projects/22-rate-limiting-locks-ad-serving
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_ads
python manage.py createsuperuser
python manage.py runserver
```

### Terminal 2 — Worker

```powershell
celery -A config worker -l info -Q ads,default --pool=solo
```

### Terminal 3 — Beat

```powershell
celery -A config beat -l info
```

---

## 🧪 Part 10: Tests

### Test 1 — Home (3 different banners)

Go to `/` → **Expected:** 3 different banners in 3 slots.

### Test 2 — Blog (4 different ads)

Go to `/blog/` → **Expected:** 4 ads in 4 positions.

### Test 3 — Video

Go to `/video/` → **Play** → **real pre-roll** → Skip after 5 seconds → **main video** → **mid-roll** at second 10 → resume.

> ⚠️ **Note:** if the Google URL is blocked on your network, the video will not play. See the Troubleshooting part for the solution.

### Test 4 — Audio

Go to `/audio/` → **Play** → podcast → **muted** at second 20 → **audio ad** → resume.

### Test 5 — App

Go to `/app/` → **blur + modal** → **Watch Ad** → ad → Skip → app unlocked. Or **Subscribe Premium** → reload → no modal.

### Test 6 — Frequency Capping

Refresh `/` 5 times → after 5 times, **the banners no longer appear**.

### Test 7 — Rate Limiting

F12 → Network → 61 requests to `/api/ads/serve/<placement>/` within 1 minute → **429**.

### Test 8 — Dashboard

Log in as staff → `/dashboard/` → **6 cards + 3 charts + table**.

### Test 9 — Click

Click an ad → `/admin/ads/adimpression/` → `clicked=True`.

### Test 10 — Beat

```powershell
python manage.py shell -c "from ads.tasks import aggregate_daily_stats; aggregate_daily_stats()"
```

→ `Aggregated N ads for YYYY-MM-DD` + new rows in `DailyAdStat`.

---

## ✅ Part 11: Success Checklist

- [ ] `memurai-cli ping` → `PONG`
- [ ] `python manage.py migrate` without errors
- [ ] `seed_ads` → 12 ads
- [ ] `Worker` with `--pool=solo`
- [ ] Test 1: 3 home banners
- [ ] Test 2: 4 blog ads
- [ ] Test 3: video `pre-roll` + `mid-roll`
- [ ] Test 4: audio `mid-roll`
- [ ] Test 5: locked app → ad → unlocked
- [ ] Test 6: Frequency Cap after 5 times
- [ ] Test 7: 429 after 60 requests
- [ ] Test 8: dashboard with 6 cards + 3 charts
- [ ] Test 9: click recorded in the admin
- [ ] Test 10: `Beat` aggregation

---

## 🧠 Part 12: Key Concepts

1. **Sliding Window Rate Limiting**: `Lua` + `Sorted Set`. Atomic sliding window.
2. **Distributed Lock**: `SET NX EX` + `Lua release`. Only the lock owner releases it.
3. **Frequency Capping**: `INCR` + `EXPIRE` per user and per ad.
4. **Atomic budget reservation**: `F()` expression in `UPDATE`.
5. **Celery Beat**: hourly aggregation + daily cleanup.
6. **Chart.js**: live display of statistics.
7. **Staff-only dashboard**: `@staff_member_required`.
8. **Real HTML5 players**: `<video>` and `<audio>` events.
9. **Pre-roll / Mid-roll**: content timeline vs. ad timeline.
10. **Premium unlock**: session-based subscription.
11. **Media URL fallback**: external URL or uploaded file.
12. **Lua in Redis**: atomic multi-step logic.

---

## ⚠️ Part 13: Security

| Setting | Current (dev) | Needed in production |
|-------|-----------|-----------------|
| `SECRET_KEY` | Hardcoded | Random secret in `.env` |
| `DEBUG` | `True` | `False` |
| Redis auth | None | Password + `bind 127.0.0.1` |
| Rate limit store | Redis | Same, or Cloudflare |
| Ad serving | SQLite + Redis | Postgres + Redis Cluster |
| Dashboard access | `staff_member_required` | + audit log |
| Video URLs | local / CDN | CDN with Signed URLs |

---

## 🔧 Part 14: Troubleshooting — The Video Ad Does Not Play

If the `pre-roll` or `mid-roll` shows up as text (not video), the Google URL is blocked on your network.

### Solution 1 — Local video

**Step 1:** download a short video:

```text
http://clips.vorwaerts-gmbh.de/big_buck_bunny.mp4
```

**Step 2:** put it in `media/videos/sample.mp4`.

**Step 3:** in `seed_ads.py`, for the video ads:

```python
"media_url": "/media/videos/sample.mp4",
```

**Step 4:** seed again:

```powershell
python manage.py seed_ads
```

### Solution 2 — Alternative CDN

```text
https://media.w3.org/2010/05/sintel/trailer.mp4
```

---

## ⏭ Part 15: Next Session

**Lesson 23 — Multi-vendor E-commerce**
File: `en/23-multi-vendor-ecommerce/README.md`
