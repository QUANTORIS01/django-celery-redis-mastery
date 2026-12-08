[🇮🇷 فارسی](/fa/15-cache-stampede-locks-lua/README.md)

# Lesson 15 — Cache Stampede, Distributed Locks, and Lua Scripting

## 🎯 Goal

By the end of this lesson:

- You'll understand **Cache Stampede** — with an everyday example.
- You'll understand **Race Condition** and why it's a disaster in flash sales.
- You'll meet **Distributed Lock** (distributed lock).
- You'll meet **Lua Script** — how to run multiple Redis commands atomically.
- You'll fully understand the code of Project 15 **line by line** — without skipping any file.
- **Full Chapter 3 summary** — all caching concepts with Redis.

**Prerequisite:** Read this lesson after Lesson 14.

---

## 📖 Part 1: Cache Stampede — Flooding the Database

### Everyday Story: Ticket Counter

Imagine you have a **ticket counter**. When you open in the morning, 10,000 people rush in simultaneously. **The counter has only one ticket seller.**

- First person comes, buys a ticket, leaves.
- Second person comes, ...
- The 10,000th person comes at 5 PM!

**That means all 10,000 people must wait.** Disaster.

**Smart solution:** put an **automatic kiosk** that pre-loads tickets. Everyone gets tickets from the kiosk, only **when the kiosk is empty**, go to the counter. **That's a cache.**

### Now imagine the kiosk **is empty**

10 AM, 10,000 people arrive simultaneously. The kiosk **is empty** (cache expired). What happens?

**Without a solution:** all 10,000 people **simultaneously** rush to the counter. The counter is paralyzed. **That's the Cache Stampede.**

**Solution:** only **one person** goes to the counter, others wait. When that one person brings the tickets and puts them in the kiosk, others get from the kiosk.

**That's the Distributed Lock.**

### Technical Definition

**Cache Stampede** = "simultaneous flooding of the database when the cache is empty."

**When does it happen?** When:
- A popular piece of data is in the cache
- Its TTL expires (cache empties)
- 100+ requests arrive simultaneously
- All 100+ requests **simultaneously** hit the database → **database is paralyzed**

### Solution: Distributed Lock

**Idea:** when the cache is empty, **only one request** is allowed to hit the database. Others **wait** until that one fills the cache. Then read from cache.

**Like what?** Like a **key** that only one person has. Others wait at the door. When the door opens, everyone comes in.

---

## 📖 Part 2: Race Condition — Competition

### Everyday Story: Two People, One Seat

Imagine an **empty seat** in a cinema. Two people (Ali and Sara) simultaneously see it and rush toward it. **Both think the seat is theirs.**

If the management system is wrong, **both may book the seat** and one must stand up. **That's a Race Condition.**

### In Flash Sales

Imagine **1 iPhone** left. Two users (Ali and Sara) click "buy" simultaneously.

**Without a solution:**
1. Ali checks: stock = 1 ✓
2. Sara checks: stock = 1 ✓
3. Ali buys: stock = 0
4. Sara buys: stock = -1

**Result:** 2 iPhones sold, but only 1 was available! **Over-sell** (selling more than stock).

**Solution:** the "check + decrement" operation must be **atomic** — **all or nothing**. No one can interfere in between.

**That's a Lua Script.**

---

## 📖 Part 3: Lua Script — Multiple Redis Commands in One Bundle

### What Is Lua? (everyday example)

Imagine you want to bake a **cake**. Three steps:
1. Pour flour
2. Add sugar
3. Mix

**Without Lua:** you do each step separately. If someone takes the flour between steps 1 and 2, **the cake is ruined.**

**With Lua:** you do **all steps in one bundle**. No one can interfere. **The cake stays safe.**

**Lua Script in Redis is exactly this:** you put multiple Redis commands into one bundle, and Redis **runs the whole bundle at once**. No other command can run in between. **Atomic.**

### Why Is Lua Important?

**Problem:** Redis is single-threaded. But when multiple clients send commands simultaneously, Redis runs them one by one. **That's fine.**

**But:** if you want "check + decrement" atomically, you can't send two separate commands. Between them, another command may run.

**Solution:** Lua Script. Redis runs the whole script **as one unit**. **Atomic.**

### Lua in Project 15

Three Lua scripts:

**1. `DECREMENT_STOCK_LUA` — decrement stock (atomic):**
```lua
local current = tonumber(redis.call('GET', KEYS[1]) or ARGV[1])
if current <= 0 then
    return -1
end
redis.call('DECR', KEYS[1])
return current - 1
```

**Translation to plain English:**
- "Get current stock (from key KEYS[1], or ARGV[1] if missing)"
- "If ≤ 0, return -1 (failure)"
- "Otherwise, decrement 1"
- "Return the new stock"

**Why atomic?** Redis runs this whole script **at once**. Two users can't come in simultaneously. **Only 1 person can buy the last item.**

**2. `ACQUIRE_LOCK_LUA` — acquire lock:**
```lua
if redis.call('SET', KEYS[1], ARGV[1], 'NX', 'EX', ARGV[2]) then
    return 1
end
return 0
```

**Translation:**
- "Try to create a key (with SET NX EX). If successful, return 1."
- "If key existed, return 0."

**Meaning:** "If the lock is free, take it. If taken, don't."

**3. `RELEASE_LOCK_LUA` — release lock:**
```lua
if redis.call('GET', KEYS[1]) == ARGV[1] then
    return redis.call('DEL', KEYS[1])
end
return 0
```

**Translation:**
- "Get the key's value. If it equals my token, delete it."
- "If not, do nothing."

**Why important?** If one process releases another's lock, disaster. **This line prevents it.**

---

## 📖 Part 4: Distributed Lock

### What Is a Lock? (everyday example)

Imagine a **restroom** in a restaurant. There's a **lock** on the door. When someone goes in, they **lock it**. Others **wait**. When they come out, **unlock**, next person goes.

**Distributed Lock in Redis is exactly this:** a key that signals "locked". Any process that creates this key **holds the lock**. Others can't.

### How It Works

**Step 1 — Acquire lock:**

```python
acquired = r.eval(ACQUIRE_LOCK_LUA, 1, "lock_key", "my_token", 5)
```

**Explanation:**
- `r.eval(...)` = "run the Lua script"
- `ACQUIRE_LOCK_LUA` = "acquire script"
- `1` = "number of keys (1)"
- `"lock_key"` = "lock key name"
- `"my_token"` = "my token (for identification)"
- `5` = "lock TTL: 5 seconds"

**Result:**
- `1` = "I got the lock" ✓
- `0` = "Lock is taken, wait" ✗

**Step 2 — Release lock:**

```python
r.eval(RELEASE_LOCK_LUA, 1, "lock_key", "my_token")
```

**Step 3 — Why token matters:**

Imagine:
- Process A acquires lock
- Process A crashes
- After TTL 5s, lock auto-releases
- Process B acquires lock
- Process A comes back, wants to release lock (but lock is B's!)

**Without token:** A releases B's lock → **disaster.**

**With token:** A checks its own token. Doesn't match current lock. **Doesn't release.** ✓

### What Is `SET NX EX`?

`SET NX EX` is a compound Redis command:

- `SET` = "store"
- `NX` = **"only if key doesn't exist"** (Not eXists)
- `EX` = "with TTL (seconds)"

**Whole command:** "Store this key with this value and TTL, **only if it wasn't there before**."

**If it existed:** does nothing, returns `nil`.
**If not:** stores, returns `OK`.

**That's exactly a distributed lock.**

---

## 📖 Part 5: Why Is TTL Critical for Locks?

### Problem: Lock Forever

Imagine process A acquires lock. **Then crashes.** Without TTL:

- Lock **stays forever** in Redis
- No other process can acquire it
- **Whole system is paralyzed**

### Solution: TTL

With `EX 5`, lock auto-releases after 5 seconds. Even if the process crashes. **Self-healing.**

### What TTL to Set?

Depends on **task duration**:

- If task is 1s → TTL = 5s (a bit more)
- If task is 10s → TTL = 30s

**Rule:** set TTL **longer** than the estimated task time, so the lock doesn't release mid-task.

---

## 🧪 Part 6: Project 15 Code, Line by Line

### Before starting

> **This section is the heart of the lesson.** Every line of all 9 files is explained fully, simply, clearly. No line is skipped.

### 🔹 `requirements.txt`

```
Django==5.0.6
django-redis==5.4.0
redis>=6.1.0
packaging==24.2
```

| Line | Meaning |
|------|---------|
| `Django==5.0.6` | "Django, exactly 5.0.6." |
| `django-redis==5.4.0` | "`django-redis`, exactly 5.4.0." |
| `redis>=6.1.0` | "Redis client, at least 6.1.0." |
| `packaging==24.2` | "Helper for version comparison." |

**Note:** no new packages vs Lesson 14. Lua Script is **part of Redis**, no extra package.

### 🔹 `config/settings.py`

**Change 1:** add `"flashsale",` to `INSTALLED_APPS`.

**Change 2:** at the end:

```python
CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": "redis://127.0.0.1:6379/2",
        "OPTIONS": {"CLIENT_CLASS": "django_redis.client.DefaultClient"},
        "KEY_PREFIX": "flashsale",
        "TIMEOUT": 300,
    },
}
```

| Line | Meaning |
|------|---------|
| `CACHES = {` | "Open the caches dictionary." |
| `"default": {` | **"Default backend."** |
| `"BACKEND": "django_redis.cache.RedisCache"` | "Type: Redis Cache." |
| `"LOCATION": "redis://127.0.0.1:6379/2"` | **"Address: Redis DB 2."** |
| `"OPTIONS": {"CLIENT_CLASS": "django_redis.client.DefaultClient"}` | "Default client." |
| `"KEY_PREFIX": "flashsale"` | **"Key prefix."** All keys start with `flashsale:`. |
| `"TIMEOUT": 300` | "Default TTL: 300s." |
| `}` | End `"default"`. |
| `}` | End `CACHES`. |

### 🔹 `config/urls.py`

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("sale/", include("flashsale.urls")),
]
```

"`/admin/` → admin. `/sale/` → flashsale app URLs."

### 🔹 `flashsale/models.py`

```python
from django.db import models


class Product(models.Model):
    name = models.CharField(max_length=200)
    stock = models.IntegerField(default=100)
    price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.name} ({self.stock} left)"
```

| Line | Meaning |
|------|---------|
| `from django.db import models` | "Database model tool." |
| `class Product(models.Model):` | "`Product` table." |
| `name = models.CharField(max_length=200)` | "Name: text, max 200." |
| `stock = models.IntegerField(default=100)` | "Stock: integer, default 100." |
| `price = models.DecimalField(max_digits=10, decimal_places=2)` | "Price: precise decimal." **Why `DecimalField` not `FloatField`?** FloatField has rounding errors for money. |
| `def __str__(self):` | "Display method." |
| `return f"{self.name} ({self.stock} left)"` | "Display like `iPhone 15 Pro (100 left)`." |

### 🔹 `flashsale/lua_scripts.py` — three Lua scripts

**Script 1 — `DECREMENT_STOCK_LUA`:**

| Line | Meaning |
|------|---------|
| `DECREMENT_STOCK_LUA = """` | "Variable name, multi-line text." |
| `local current = tonumber(redis.call('GET', KEYS[1]) or ARGV[1])` | **"Get current stock."** `redis.call('GET', KEYS[1])` = "run GET on first key". `or ARGV[1]` = "if nil, use first arg". `tonumber(...)` = "convert string to number". `local` = "local variable". |
| `if current <= 0 then` | **"If stock ≤ 0..."** |
| `return -1` | **"...return -1"** (failure). |
| `end` | End if. |
| `redis.call('DECR', KEYS[1])` | **"Decrement stock by 1."** |
| `return current - 1` | **"Return new stock."** |
| `"""` | End text. |

**Script 2 — `ACQUIRE_LOCK_LUA`:**

| Line | Meaning |
|------|---------|
| `if redis.call('SET', KEYS[1], ARGV[1], 'NX', 'EX', ARGV[2]) then` | **"Try to acquire lock."** `SET` = "store". `KEYS[1]` = "lock key name". `ARGV[1]` = "my token". `NX` = "only if not exists". `EX` = "with TTL". `ARGV[2]` = "TTL value". If successful → `then`. |
| `return 1` | **"Return 1"** (lock acquired). |
| `end` | End if. |
| `return 0` | **"Return 0"** (lock taken). |

**Script 3 — `RELEASE_LOCK_LUA`:**

| Line | Meaning |
|------|---------|
| `if redis.call('GET', KEYS[1]) == ARGV[1] then` | **"If lock value equals my token..."** |
| `return redis.call('DEL', KEYS[1])` | **"...delete lock and return result."** |
| `end` | End if. |
| `return 0` | "If not, return 0." |

### 🔹 `flashsale/views.py` — four views

**Imports:**

| Line | Meaning |
|------|---------|
| `import random` | "Random numbers" (not used here, but for later projects). |
| `import time` | **"Time tool"** — for `time.sleep` and measuring. |
| `import uuid` | **"UUID tool"** — for unique lock token. |
| `import redis` | "Redis client." |
| `from django.conf import settings` | "Access `settings.py`." |
| `from django.core.cache import cache` | "Global `cache` object." |
| `from django.http import JsonResponse` | "JSON responses." |
| `from django.shortcuts import render, get_object_or_404` | "`render` for template, `get_object_or_404` for fetch or 404." |
| `from .lua_scripts import ...` | "Three Lua scripts." |
| `from .models import Product` | "Model." |

**Constants:**

| Line | Meaning |
|------|---------|
| `STOCK_KEY = "product:1:stock"` | **"Stock cache key."** Product 1, stock. |
| `LOCK_KEY = "product:1:lock"` | **"Lock key."** Product 1, lock. |
| `STOCK_CACHE_TTL = 10` | "Stock TTL: 10s." Short, because it should be near-fresh. |

**Helper `_redis`:**

```python
def _redis():
    return redis.Redis.from_url(settings.CACHES["default"]["LOCATION"])
```

"Build a Redis connection from URL. `settings.CACHES["default"]["LOCATION"]` = `"redis://127.0.0.1:6379/2"`."

**View `product_page`:**

```python
def product_page(request):
    product = get_object_or_404(Product, id=1)
    return render(request, "flashsale/product.html", {"product": product})
```

"Fetch product with id=1, render template."

**View `get_stock` — with Distributed Lock:**

| Line | Meaning |
|------|---------|
| `def get_stock(request):` | "Stock view." |
| `r = _redis()` | "Connect to Redis." |
| `lock_token = str(uuid.uuid4())` | **"Generate a unique token."** |
| `stock = r.get(STOCK_KEY)` | **"Read from cache."** `None` if missing. |
| `if stock is not None:` | **"If in cache"** (Cache Hit). |
| `return JsonResponse({"stock": int(stock), "source": "cache"})` | "Return stock, source: cache." |
| `acquired = r.eval(ACQUIRE_LOCK_LUA, 1, LOCK_KEY, lock_token, 5)` | **"Try to acquire lock."** |
| `if acquired == 1:` | **"If I got the lock"** ✓. |
| `try:` | "Try." |
| `product = Product.objects.get(id=1)` | "Fetch from DB." |
| `r.set(STOCK_KEY, product.stock, ex=STOCK_CACHE_TTL)` | **"Store in cache."** |
| `return JsonResponse({"stock": ..., "source": "database (lock holder)"})` | "Return stock, source: DB." |
| `finally:` | **"In any case (success or failure), run this."** |
| `r.eval(RELEASE_LOCK_LUA, 1, LOCK_KEY, lock_token)` | **"Release lock."** |
| `for _ in range(20):` | **"Loop 20 times"** (when lock not acquired). |
| `time.sleep(0.05)` | "Wait 50ms." |
| `stock = r.get(STOCK_KEY)` | "Read from cache." |
| `if stock is not None:` | "If filled." |
| `return JsonResponse({...})` | "Return stock, source: cache after waiting." |
| `return JsonResponse({"error": "timeout"}, status=503)` | "Error if still empty after 20 tries." |

**View `buy` — with Lua Script:**

| Line | Meaning |
|------|---------|
| `def buy(request):` | "Buy view." |
| `r = _redis()` | "Connect to Redis." |
| `if r.get(STOCK_KEY) is None:` | **"If stock not in cache"** (first time). |
| `product = Product.objects.get(id=1)` | "Fetch from DB." |
| `r.set(STOCK_KEY, product.stock, ex=STOCK_CACHE_TTL)` | "Store in cache." |
| **`new_stock = r.eval(DECREMENT_STOCK_LUA, 1, STOCK_KEY, "0")`** | **"Run the Lua script."** `"0"` = default if key missing. |
| `if new_stock == -1:` | **"If -1 returned"** (failure, stock is zero). |
| `return JsonResponse({"success": False, "message": "Sold out!"}, status=409)` | "Return: Sold out" (status 409 = conflict). |
| `Product.objects.filter(id=1, stock__gt=0).update(stock=new_stock)` | **"Update DB too."** `stock__gt=0` = "only if stock > 0". Atomic update. |
| `return JsonResponse({"success": True, "message": f"... {new_stock} left.", "new_stock": new_stock})` | "Return: success, new stock." |

**View `reset_stock`:**

```python
def reset_stock(request):
    r = _redis()
    r.delete(STOCK_KEY)
    Product.objects.filter(id=1).update(stock=100)
    return JsonResponse({"status": "ok", "stock": 100})
```

"Delete cache key, reset DB stock to 100, return success."

### 🔹 `flashsale/urls.py`

```python
urlpatterns = [
    path("", views.product_page, name="product_page"),
    path("stock/", views.get_stock, name="get_stock"),
    path("buy/", views.buy, name="buy"),
    path("reset/", views.reset_stock, name="reset"),
]
```

"`/sale/` → page. `/sale/stock/` → stock API. `/sale/buy/` → buy API. `/sale/reset/` → reset."

### 🔹 `flashsale/management/commands/seed_flash.py`

| Line | Meaning |
|------|---------|
| `from django.core.management.base import BaseCommand` | "`BaseCommand`." |
| `from flashsale.models import Product` | "Model." |
| `class Command(BaseCommand):` | "Command class (fixed name)." |
| `help = "Seed flash sale product"` | "Description." |
| `def handle(self, *args, **options):` | "Main method." |
| `if Product.objects.filter(id=1).exists():` | **"If product id=1 exists..."** |
| `self.stdout.write(self.style.WARNING(...))` | "...print yellow warning." |
| `return` | "Exit." |
| `Product.objects.create(...)` | "Create product." |
| `id=1` | "With explicit id 1." |
| `name="iPhone 15 Pro"` | "Name." |
| `stock=100` | "Stock 100." |
| `price=999.99` | "Price." |
| `self.stdout.write(self.style.SUCCESS(...))` | "Green success message." |

### 🔹 `templates/flashsale/product.html`

Key parts (line by line):

| Line | Meaning |
|------|---------|
| `<h2>{{ product.name }}</h2>` | "Product name." |
| `<p>Price: ${{ product.price }}</p>` | "Price." |
| `<p>Stock in DB: <span id="db-stock">{{ product.stock }}</span></p>` | "DB stock. `id="db-stock"` for JS." |
| `<button onclick="buy()">Buy Now</button>` | **"Button, call `buy` on click."** |
| `<div id="buy-result" class="result info">Click "Buy Now"</div>` | "Result display." |
| `<button class="danger" onclick="reset()">Reset Stock to 100</button>` | "Red button." |
| `async function buy() {` | **"Async function."** |
| `const res = await fetch("/sale/buy/");` | **"HTTP request."** |
| `const data = await res.json();` | "Parse JSON." |
| `el.className = "result " + (data.success ? "ok" : "fail");` | **"Set CSS class based on success."** `? :` = ternary operator. |
| `const responses = await Promise.all(` | **"Send all 20 requests in parallel."** |
| `Array.from({ length: 20 }, () => fetch("/sale/stock/").then(r => r.json()))` | **"Array of 20 requests."** |
| `const sources = responses.map(r => r.source);` | "Collect sources." |
| `const counts = {};` | "Empty dict." |
| `sources.forEach(s => counts[s] = (counts[s] \|\| 0) + 1);` | **"Count."** "If existed, +1, else 0+1." |
| `JSON.stringify(counts, null, 2)` | "Convert to JSON string with indentation 2." |

---

## 🚀 Part 7: Running and Testing

### Setup

```powershell
cd projects/15-flash-sale
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_flash
python manage.py runserver 8082
```

### Tests

1. **Buy Now (5 times)** → 100→95, no over-sell
2. **Cache Stampede** → `database (lock holder): 1`, `cache: 19`
3. **Reset + 100 buys** → `Sold out!`

---

## ✅ Part 8: Success Checklist

- [ ] `memurai-cli ping` → `PONG`
- [ ] Buy Now → stock decreases, no over-sell
- [ ] Cache Stampede → `database: 1`, `cache: 19`
- [ ] After 100 buys, `Sold out!`

---

## 🧪 Part 9: Troubleshooting

### Issue 1: `You don't have permission to access that port`

**Cause:** Windows reserved port 8000.

**Fix:** `python manage.py runserver 8082`.

### Issue 2: Cache Stampede reports `database: 20`

**Cause:** lock not working.

**Fix:** check `ACQUIRE_LOCK_LUA`. Ensure `SET NX EX` is correctly written.

### Issue 3: Over-sell (more than 100 sold)

**Cause:** Lua Script not working.

**Fix:** check `DECREMENT_STOCK_LUA`. Ensure `if current <= 0 then return -1`.

---

## 🧠 Part 10: Chapter 3 Summary — All Caching Concepts with Redis

This is the last theory lesson of Chapter 3. Let's review everything:


| Lesson | Concepts |
|--------|----------|
| 12 | What is cache, what to cache, TTL, Cache Hit/Miss |
| 13 | `django-redis`, `CACHES`, `@cache_page`, `cache.get/set`, Session Storage |
| 14 | TTL advanced, Invalidation, Cache-Aside, Keyspace Notifications, Memory Management |
| 15 | Cache Stampede, Distributed Lock, Lua Scripting, Race Condition |


### When to Use Which Tool?


| Scenario | Tool |
|----------|------|
| Cache whole view HTML | `@cache_page` |
| Cache a small piece | `cache.get/set` |
| Short TTL for fast-changing data | `cache.set(key, val, timeout=30)` |
| Long TTL for slow-changing data | `cache.set(key, val, timeout=3600)` |
| Clear cache after change | `cache.delete(key)` |
| Prevent DB flood | Distributed Lock (Lua) |
| Prevent over-sell | Atomic decrement (Lua) |
| Listen for expiry | Keyspace Notifications |
| Prevent Redis from filling | `maxmemory` + `maxmemory-policy` |


### Golden Rules

1. **Always set TTL** — unless data is truly permanent.
2. **For fast data, short TTL** — like seat availability.
3. **For slow data, long TTL** — like site settings.
4. **After data change, clear cache** — `cache.delete()`.
5. **For atomic data, use Lua** — like counters.
6. **For Stampede prevention, use Lock** — SET NX EX.
7. **Configure `maxmemory` and `maxmemory-policy`** — prevent filling.
8. **`allkeys-lru` for cache, `noeviction` for DB.**

---

## ⚠️ Part 11: Security Note

| Setting | Current (dev) | Production requirement |
|---------|---------------|------------------------|
| `SECRET_KEY` | Django default | Random secret in `.env` |
| `DEBUG` | `True` | `False` |
| Redis auth | None | Password + `bind 127.0.0.1` |
| Rate Limiting | None | To prevent bots |
| Lua Scripts | No validation | In production, add limits |

**Covered in Lessons 28–32 (Deployment).**

---

## ⏭ Part 12: Next Lesson — Start of Chapter 4

**Lesson 16 — Image Processing with Real-time Progress**

File: `en/16-image-processing-realtime/README.md`

**Chapter 4 (Lessons 16–22):** 7 job-market mini-projects.

**Chapter 4b (Lessons 23–27):** 5 full websites with **diverse features and close to real-world examples** — such as e-commerce, content platform, booking system, subscription platform, and LMS. The goal is to learn **standard job-market patterns** (correct app structure, HTML/CSS separation, security, caching, Celery, etc.) — not to build something "better than Amazon" or "better than YouTube." Those platforms have years of development teams; here we **learn how they think and how to build the right structure**.

**Chapter 5 (Lessons 28–32):** 5 deployment sites.

**Chapter 6 (Lesson 33):** Cheat sheet.

**Before next lesson:** rebuild `projects/15-flash-sale` from scratch and type the code yourself.
