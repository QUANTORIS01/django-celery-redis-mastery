[🇮🇷 فارسی](/fa/12-what-is-caching/README.md)

# Lesson 12 — What Is Caching and What to Cache?

## 🎯 Goal

By the end of this lesson:

- You'll understand what **caching** is — with everyday examples.
- You'll know **what to cache** and **what NOT to cache**.
- You'll meet **TTL** and **Cache Hit/Miss**.
- You'll understand why caching is **not always faster** — and when it truly pays off.
- You'll fully understand the code of Project 12 **line by line**.

**Prerequisite:** Read this lesson after Lesson 11.

---

## 📖 Part 1: What Is Caching? (three everyday examples)

### Example 1 — Fridge

Imagine every time you're hungry, you must go to the market, buy food, come back, cook, and eat. **That's slow.**

**Solution:** a fridge. You go to the market once, buy food, store it in the fridge. Next time you're hungry, just open the fridge. **Much faster.**

**The cache is that fridge.** A small fast store next to you, so you don't go to the main source (market = database) every time.

### Example 2 — Library

Imagine you're a student. For each research, you go to the central library, spend 1 hour looking for a book, come back.

**Solution:** keep the books you use most on your desk. Next time, grab them from your desk. **Desk = cache.**

### Example 3 — Wallet

Imagine every time you want to buy a coffee, you go to the bank, withdraw cash, then go to the café. **Ridiculous, right?**

**Solution:** a wallet. Withdraw once from the bank (database), put it in your wallet (cache). Spend from your wallet until it's empty.

### The three examples summarized


| Example | Main source (slow) | Cache (fast) |
|---------|---------------------|--------------|
| Fridge | Market | Fridge |
| Library | Library shelves | Study desk |
| Wallet | Bank | Wallet |
| **Software** | **Database** | **Redis** |


**Technical definition:** a **fast memory** that holds frequently-used data so we don't re-fetch from the main source (which is slower).

---

## 📖 Part 2: Why Do We Need Caching? (a real shop story)

### Without caching

Imagine an online shop with 10,000 products. Now:

- **Every second**, 1,000 users open the "Products" page.
- For each user, Django runs: `SELECT * FROM products LIMIT 1000`
- The database must process 1,000 such queries per second.

**Result:** database slows down, CPU spikes, users wait, maybe the server crashes.

### With caching

- **First request:** Django queries the database, **stores the result in Redis**.
- **Subsequent requests:** Django reads from Redis. **Lightning fast.**

**Result:** database is freed, server breathes, users happy.

### Speed comparison (real numbers)


| Source | Response time |
|--------|---------------|
| **RAM** (Python variable) | ~0.0000001s (0.1 µs) |
| **Redis** (cache) | ~0.0001s (0.1 ms) |
| **Local DB** (SQLite) | ~0.005s (5 ms) |
| **Remote DB** (PostgreSQL on a server) | ~0.05–0.2s (50–200 ms) |
| **External API** (e.g., post) | ~0.5–2s |


**So:** reading from Redis is **500 to 2,000× faster** than a remote database. At high traffic, this is the **difference between death and life**.

---

## 📖 Part 3: What to Cache (5 criteria)

### Criterion 1 — **Read-heavy** data

If data is **read often but changes rarely** → a good cache candidate.

**Examples:**
- Product lists
- Category lists (Electronics, Books, ...)
- Profile of a popular user
- Site-wide settings (name, logo, colors)
- Top 10 bestsellers of the week

### Criterion 2 — Data whose computation is **expensive**

If computing a value takes **hundreds of milliseconds or more** → cache it.

**Examples:**
- A complex query with 5 JOINs
- Statistical reports (monthly sales, average price)
- Result of an external API (exchange rate, weather)

### Criterion 3 — Data that's **okay to be slightly stale**

If the user won't notice that the data is 1 minute old → cache it.

**Examples:**
- Post view count (1 minute stale = fine)
- Product list (5 minutes stale = user won't notice)
- Site-wide stats (user count, product count)

### Criterion 4 — Data **shared by everyone**

If a value is **the same for all users** → cache it (public cache).

**Examples:**
- Product list
- Home page
- Category list

### Criterion 5 — Data with **frequent access**

If a value is read several times in a short window → cache it.

**Examples:**
- A product page currently on sale (high traffic)
- A page that went viral on social media

---

## 📖 Part 4: What NOT to Cache (5 warnings)

### Warning 1 — **Personal** (per-user) data

If a value **differs per user** → don't cache (or cache with a per-user key).

**Examples:**
- Shopping cart
- User profile (if it changes constantly)
- User order history
- Private messages

**Why?** A mistake here means **user A sees user B's data** — a security disaster.

### Warning 2 — Data **sensitive to real-time**

If a value **changes every second** → don't cache.

**Examples:**
- Stock count (was 100, now 99)
- Payment status (in-progress → success → fail)
- Live stock prices

**Why?** Users make important decisions (buy, pay) based on this. If stale, disaster.

### Warning 3 — **Financial / transactional** data

If a value shows **money or transactions** → cache with extreme caution (or not at all).

**Examples:**
- Bank balance
- Transaction status
- Invoice

**Why?** Users may act on stale data.

### Warning 4 — Data read **exactly once**

If a value is read **only once** → caching has **cost but no benefit**.

**Examples:**
- Order confirmation page
- Registration confirmation email

### Warning 5 — Data that **changes constantly**

If a value **updates every second** → caching is **useless** (it would have to refresh every second too).

**Examples:**
- Online user count
- Live site traffic
- Server status

---

## 📖 Part 5: TTL — Time To Live

### What Is TTL?

**TTL** = **T**ime **T**o **L**ive = "how long it stays alive".

Imagine milk in the fridge. The label says "use within 3 days". After that, it spoils.

**TTL in the cache is the same.** You tell Redis: "keep this data for 60 seconds, then auto-delete it".

### Why Is TTL Critical?

**Reason 1 — Prevent Redis from filling up:** without TTL, Redis fills with stale data and fails.

**Reason 2 — Data freshness:** without TTL, stale data stays in the cache forever.

**Reason 3 — Self-healing:** if a bug causes wrong data to be cached, TTL auto-removes it (self-recovery).

### What TTL is right?

Depends on **how fast the data changes**:


| Data type | Appropriate TTL |
|-----------|-----------------|
| Product list | 5 min – 1 hour |
| Site settings | 1 hour – 1 day |
| View count | 1–5 min |
| Statistical report | 1 hour |
| Exchange rate | 10–30 sec |
| Stock count | Do not cache (or 10 sec) |


**Rule of thumb:** choose a TTL **shorter** than "the time when the user notices staleness". If the user notices a stale product list after 5 minutes, set TTL = 5 minutes.

### TTL in Redis

```python
r.setex("key", 60, "value")   # 60-second TTL
```

`setex` = **SET** + **EX**pire. One command, two actions: store + set TTL.

---

## 📖 Part 6: Cache Hit, Cache Miss, and Hit Rate

### Three key terms

**1. Cache Hit:**
Data **was in the cache** and read from it. **Fast.**

**2. Cache Miss:**
Data **was not in the cache**, fetched from the main source (database). **Slow.**

**3. Cache Hit Rate:**
The percentage of requests that hit the cache.

```
Hit Rate = (Cache Hits / Total Requests) × 100
```

### Example

If you had 1,000 requests:
- 900 read from cache → Cache Hit
- 100 from database → Cache Miss
- **Hit Rate = 90%**

**High Hit Rate = effective cache.** If Hit Rate is below 50%, either the TTL is wrong or the data isn't suitable for caching.

### How to increase Hit Rate?

- **Longer TTL** (up to the point where staleness isn't an issue)
- **Correct key** (too specific a key = low Hit Rate)
- **Proper data** for caching (per the criteria in Part 3)

---

## 📖 Part 7: Why Caching Is Not Always Faster

### An important truth

**In dev with local SQLite, the cache may be slower than the database.**

**Why?**

**Reason 1 — SQLite is very fast.** For 1,000 rows with a simple query, SQLite answers in milliseconds. That's different from a remote PostgreSQL.

**Reason 2 — JSON conversion.** To store a list in Redis, it must be converted to JSON (`json.dumps`). Reading it back requires `json.loads`. These conversions **in Python** take time.

**Reason 3 — Redis on Windows (Memurai).** Memurai is not native Redis; it's a rewrite. Slower than Redis on Linux.

### When is caching actually faster?

**In production with:**
- A **remote database** (PostgreSQL on another server) → 50–200 ms network latency
- **Complex queries** (JOINs, GROUP BY, heavy filters) → hundreds of ms
- **High traffic** (thousands of concurrent users) → database saturates
- **Redis on Linux** (not Memurai) → microsecond speed

**This is where caching is 10–100× faster.**

### Golden rule

> **Caching is not always faster. Caching is faster when the main source is slow.**

So before caching, ask: "Am I reading this data slowly from the database?" If yes → cache it.

---

## 🧪 Part 8: Project 12 Code, Line by Line

### Before starting

> **This section is the heart of the lesson.** Every line is explained with clarity. Even if you've never written Python, you should understand why each line is there.

---

### 🔹 `requirements.txt`

```text
Django==5.0.6
redis>=6.1.0
packaging==24.2
```

**Line by line:**


| Line | Meaning |
|------|---------|
| `Django==5.0.6` | "Django, exactly 5.0.6." |
| `redis>=6.1.0` | "Redis client, at least 6.1.0." |
| `packaging==24.2` | "Small helper for version comparison." |


**Note:** this project does **not** use Celery. We focus purely on caching. We use `redis` directly, not through Celery.

**Intentional repetition from Lessons 3–11:** this file is the shopping list.

---

### 🔹 `config/settings.py`

**Change 1:** add `"shop",` to `INSTALLED_APPS`.

```python
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "shop",
]
```

**Explanation:** "Django, we have a new app `shop`. Activate it." Without it, Django doesn't know the app and models/views don't work.

**Change 2:** at the end:

```python
# ===== Redis Cache Config =====
REDIS_CACHE_DB = 2   # DB 0 = queue, DB 1 = result, DB 2 = cache
```

**Explanation:** **"Redis database number for the cache: 2."** Redis has 16 DBs. We use **DB 0 for Celery queue**, **DB 1 for Result Backend**, **DB 2 for cache**. So data never mixes.

**Why three separate DBs?**

- **DB 0 (queue):** tasks waiting to run
- **DB 1 (results):** results of executed tasks
- **DB 2 (cache):** temporary, frequently used data

If mixed:
- `FLUSHDB` on one wipes all
- Debugging is hard
- Access can't be separated

**Intentional repetition from Lessons 3, 9, 10.**

---

### 🔹 `config/urls.py`

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("shop/", include("shop.urls")),
]
```

**Line by line:**


| Line | Meaning |
|------|---------|
| `from django.contrib import admin` | "Bring Django admin." |
| `from django.urls import path, include` | "`path` for routes, `include` for another app." |
| `path("admin/", admin.site.urls)` | "`/admin/` → admin panel." |
| `path("shop/", include("shop.urls"))` | "Anything starting with `shop/` → `shop/urls.py`." |


**Intentional repetition from Lessons 3–11.**

---

### 🔹 `shop/models.py`

```python
from django.db import models


class Product(models.Model):
    name = models.CharField(max_length=200)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
```

**Line by line:**


| Line | Meaning |
|------|---------|
| `from django.db import models` | "Database model tool." |
| `class Product(models.Model):` | "Create table `Product`." |
| `name = models.CharField(max_length=200)` | "Name: text, max 200." |
| `price = models.DecimalField(max_digits=10, decimal_places=2)` | "Price: precise decimal." **Why DecimalField, not FloatField?** FloatField has rounding errors for money. |
| `category = models.CharField(max_length=100)` | "Category: text, max 100 (e.g., `Electronics`)." |
| `created_at = models.DateTimeField(auto_now_add=True)` | "Auto-filled creation time." |
| `def __str__(self):` | "Display method." |
| `return self.name` | "Just show the product name." |


**Intentional repetition from Lessons 5, 6, 9, 10, 11.**

---

### 🔹 `shop/views.py` — The heart of the demo

```python
import json
import time

import redis
from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import render

from .models import Product
```

**Imports:**


| Line | Meaning |
|------|---------|
| `import json` | "JSON conversion tool." Redis only accepts strings, so we convert Python lists to text. |
| `import time` | "Time tool." `time.perf_counter()` for precise timing. |
| `import redis` | "Redis Python client." |
| `from django.conf import settings` | "Access `settings.py`." To read `REDIS_CACHE_DB`. |
| `from django.http import JsonResponse` | "Return JSON responses." |
| `from django.shortcuts import render` | "Render HTML templates." |
| `from .models import Product` | "Product model from this folder." |


**Constants:**

```python
PRODUCT_CACHE_KEY = "products:list:top1000"
CACHE_TTL = 60
DB_HITS_NO_CACHE = "stats:db_hits_no_cache"
DB_HITS_WITH_CACHE = "stats:db_hits_with_cache"
SIMULATED_DB_LATENCY = 0.15
```


| Line | Meaning |
|------|---------|
| `PRODUCT_CACHE_KEY = "products:list:top1000"` | **"Cache key."** A unique name Redis uses to store this product list. Naming convention: `topic:type:detail`. Later you can wipe `products:*`. |
| `CACHE_TTL = 60` | **"TTL = 60 seconds."** Data auto-deletes after 60s. |
| `DB_HITS_NO_CACHE = "stats:db_hits_no_cache"` | "Counter key for DB hits (no-cache mode)." For stats. |
| `DB_HITS_WITH_CACHE = "stats:db_hits_with_cache"` | "Counter key for DB hits (with-cache mode)." |
| `SIMULATED_DB_LATENCY = 0.15` | **"Simulate 150ms network latency."** In production, the DB is on a separate server, each query takes 50–200ms. This variable simulates that. |


**`get_redis` function:**

```python
def get_redis():
    return redis.Redis(
        host="localhost",
        port=6379,
        db=settings.REDIS_CACHE_DB,
        decode_responses=True,
    )
```


| Line | Meaning |
|------|---------|
| `def get_redis():` | "Define a function returning a Redis connection." |
| `return redis.Redis(` | "Create a `Redis` instance and return it." |
| `host="localhost"` | "Redis on this computer." |
| `port=6379` | "Redis default port." |
| `db=settings.REDIS_CACHE_DB` | **"Database 2."** |
| `decode_responses=True` | "Auto-convert bytes to text." Without it, `get()` returns `b'hello'` instead of `'hello'`. |


**`_fetch_from_db` helper:**

```python
def _fetch_from_db():
    time.sleep(SIMULATED_DB_LATENCY)
    return list(
        Product.objects.values("id", "name", "price", "category")[:1000]
    )
```


| Line | Meaning |
|------|---------|
| `def _fetch_from_db():` | "Internal helper for fetching products." `_` = "don't call from outside." |
| `time.sleep(SIMULATED_DB_LATENCY)` | **"Wait 150ms."** Simulates network latency. Only for the demo. |
| `return list(` | "Convert to list and return." |
| `Product.objects.values("id", "name", "price", "category")` | **"Fetch all products as dicts, only these 4 columns."** `.values(...)` avoids fetching full `Product` objects. **More efficient.** |
| `[:1000]` | "First 1000." |


**`_serialize` helper:**

```python
def _serialize(products):
    return [
        {
            "id": p["id"],
            "name": p["name"],
            "price": float(p["price"]),
            "category": p["category"],
        }
        for p in products
    ]
```


| Line | Meaning |
|------|---------|
| `def _serialize(products):` | "Helper to convert product list to a Redis-storable format." |
| `return [` | "Return a new list." |
| `{` | "Each item is a dict." |
| `"price": float(p["price"]),` | **"Convert price to float."** `DecimalField` returns `Decimal`, which JSON can't store. |
| `for p in products` | "For each product." List comprehension. |
| `]` | End list. |


**`dashboard` view:**

```python
def dashboard(request):
    return render(request, "shop/dashboard.html", {
        "ttl": CACHE_TTL,
        "cache_key": PRODUCT_CACHE_KEY,
    })
```

"Render the dashboard template with two variables (ttl=60, cache_key)."

**`products_without_cache` view:**

```python
def products_without_cache(request):
    try:
        r = get_redis()
        r.ping()
    except redis.ConnectionError:
        return JsonResponse(
            {"error": "Redis not running. Start it with 'memurai-cli ping'."},
            status=500,
        )

    start = time.perf_counter()
    products = _fetch_from_db()
    r.incr(DB_HITS_NO_CACHE)
    elapsed = time.perf_counter() - start

    return JsonResponse({
        "source": "database",
        "count": len(products),
        "elapsed_seconds": round(elapsed, 4),
        "total_db_hits": int(r.get(DB_HITS_NO_CACHE) or 0),
    })
```


| Line | Meaning |
|------|---------|
| `try: r = get_redis(); r.ping()` | "Connect to Redis and check it's alive." |
| `except redis.ConnectionError:` | "If connection error..." |
| `start = time.perf_counter()` | "Start time (high precision)." |
| `products = _fetch_from_db()` | **"Fetch from DB."** ~150ms. |
| `r.incr(DB_HITS_NO_CACHE)` | **"Increment the DB-hit counter."** |
| `elapsed = time.perf_counter() - start` | "Total time." |
| `return JsonResponse({...})` | "Return JSON: source, count, time, hits." |


**`products_with_cache` view (the key part of the lesson):**

```python
def products_with_cache(request):
    try:
        r = get_redis()
        r.ping()
    except redis.ConnectionError:
        return JsonResponse({"error": "..."}, status=500)

    start = time.perf_counter()

    cached = r.get(PRODUCT_CACHE_KEY)
    if cached:
        serialized = json.loads(cached)
        source = "cache"
    else:
        products = _fetch_from_db()
        serialized = _serialize(products)
        r.setex(PRODUCT_CACHE_KEY, CACHE_TTL, json.dumps(serialized))
        r.incr(DB_HITS_WITH_CACHE)
        source = "database"

    elapsed = time.perf_counter() - start

    return JsonResponse({
        "source": source,
        "count": len(serialized),
        "elapsed_seconds": round(elapsed, 4),
        "total_db_hits": int(r.get(DB_HITS_WITH_CACHE) or 0),
    })
```


| Line | Meaning |
|------|---------|
| `cached = r.get(PRODUCT_CACHE_KEY)` | **"Read the cache key."** Returns JSON string if present, `None` if not. |
| `if cached:` | **"If the cache is non-empty"** (Cache Hit). |
| `serialized = json.loads(cached)` | **"Convert JSON string to a list."** |
| `source = "cache"` | "Mark that it came from cache." |
| `else:` | **"If the cache is empty"** (Cache Miss). |
| `products = _fetch_from_db()` | "Fetch from DB." |
| `serialized = _serialize(products)` | "Convert to storable format." |
| `r.setex(PRODUCT_CACHE_KEY, CACHE_TTL, json.dumps(serialized))` | **"Store in cache with TTL."** `setex` = SET + EXpire. After 60s, Redis auto-deletes. |
| `r.incr(DB_HITS_WITH_CACHE)` | "Increment the DB-hit counter." Only on Cache Miss. |
| `source = "database"` | "Mark that it came from DB." |


**This view is the heart of Lesson 12.** It shows exactly how caching works:

1. **Check:** is the data in the cache?
2. **If yes:** read from cache (~0.01s)
3. **If no:** read from DB (~0.15s), then **store in cache** for next time
4. **TTL:** after 60s, Redis auto-deletes and the cycle restarts

**`clear_cache` view:**

```python
def clear_cache(request):
    try:
        r = get_redis()
        r.delete(PRODUCT_CACHE_KEY)
        return JsonResponse({"status": "ok", "message": "Cache cleared"})
    except redis.ConnectionError:
        return JsonResponse({"error": "Redis not running."}, status=500)
```

"Delete the cache key and return a success message."

---

### 🔹 `shop/urls.py`

```python
from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("api/products/no-cache/", views.products_without_cache, name="no_cache"),
    path("api/products/with-cache/", views.products_with_cache, name="with_cache"),
    path("api/cache/clear/", views.clear_cache, name="clear_cache"),
]
```

**Line by line:**


| Line | Meaning |
|------|---------|
| `path("", views.dashboard, name="dashboard")` | "`/shop/` → dashboard." |
| `path("api/products/no-cache/", ...)` | "`/shop/api/products/no-cache/` → no-cache view." |
| `path("api/products/with-cache/", ...)` | "`/shop/api/products/with-cache/` → with-cache view." |
| `path("api/cache/clear/", ...)` | "`/shop/api/cache/clear/` → clear-cache view." |


**Intentional repetition from Lessons 3–11.**

---

### 🔹 `shop/management/commands/seed_products.py`

```python
import random

from django.core.management.base import BaseCommand

from shop.models import Product


class Command(BaseCommand):
    help = "Seed 10,000 products for caching demo"

    def handle(self, *args, **options):
        if Product.objects.count() >= 10000:
            self.stdout.write(self.style.WARNING(
                f"Already {Product.objects.count()} products. Skipping."
            ))
            return

        categories = ["Electronics", "Books", "Fashion", "Home", "Sports", "Toys"]
        products = [
            Product(
                name=f"Product {i + 1}",
                price=round(random.uniform(5, 500), 2),
                category=random.choice(categories),
            )
            for i in range(10000)
        ]

        Product.objects.bulk_create(products, batch_size=1000)
        self.stdout.write(self.style.SUCCESS(
            f"Created {Product.objects.count()} products"
        ))
```


| Line | Meaning |
|------|---------|
| `from django.core.management.base import BaseCommand` | **"`BaseCommand`."** Custom management commands inherit from it. |
| `class Command(BaseCommand):` | "Class `Command`" (fixed name Django uses). |
| `help = "..."` | "Description shown by `python manage.py help`." |
| `def handle(self, *args, **options):` | **"Main method."** Django calls it. |
| `if Product.objects.count() >= 10000:` | "If already 10,000+ products..." |
| `self.stdout.write(self.style.WARNING(...))` | "...print a yellow warning." |
| `products = [...]` | "Build the list of new products." |
| `Product(name=..., price=..., category=...)` | "Create an unsaved `Product`." |
| `price=round(random.uniform(5, 500), 2)` | "Random price 5–500, 2 decimals." |
| `Product.objects.bulk_create(products, batch_size=1000)` | **"Save all at once."** `bulk_create` is much faster than 10,000 `save()` calls. |
| `self.stdout.write(self.style.SUCCESS(...))` | "Print green success message." |


**Intentional repetition:** `class`, `def`, `for`, list comprehensions — all covered in earlier lessons.

---

### 🔹 `templates/shop/dashboard.html` (key parts)


| Line | Meaning |
|------|---------|
| `<h1>⚡ Caching Demo</h1>` | "Large heading." |
| `<div class="card ok">` | "Green card (what to cache)." |
| `<ul><li>...</li></ul>` | "Bullet list." |
| `<button onclick="test('no-cache')">Hit Database</button>` | **"Button with event handler."** `onclick` = "when clicked, call `test('no-cache')`." |
| `<div id="result-no-cache" class="result empty">Not run yet</div>` | "Result display area. `id` for JS access." |
| `async function test(type) {` | **"Async function."** |
| `const res = await fetch(...)` | **"HTTP request, wait for response."** |
| `const data = await res.json()` | "Parse JSON." |
| `result.className = "result " + (data.elapsed_seconds > 0.05 ? "slow" : "fast")` | **"Set CSS class."** Red if >0.05s, green otherwise. Ternary operator: `condition ? true : false`. |
| `result.innerHTML = \`...\`` | "Set HTML content." Backtick = template literal. |
| `${data.source}` | "Insert the value." |


**Intentional repetition from Lessons 4, 6, 9, 10.**

---

## 🚀 Part 9: Running and Testing

### Setup

```powershell
cd projects/12-caching-intro-demo
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_products
python manage.py runserver
```

### Test

1. Go to `http://127.0.0.1:8000/shop/`
2. Click **Hit Database** → ~0.16s, `total_db_hits` increases
3. Click **Clear Cache**
4. Click **Hit Cache** (first) → `source: database`, ~0.16s
5. Click **Hit Cache** (second) → `source: cache`, **~0.01s**, `total_db_hits` unchanged
6. **See the 10–18× difference**

---

## ✅ Part 10: Success Checklist

- [ ] `memurai-cli ping` → `PONG`
- [ ] 10,000 products in DB
- [ ] Hit Database → `total_db_hits` increases each time
- [ ] Hit Cache first → `source: database`
- [ ] Hit Cache second → `source: cache`, `total_db_hits` unchanged
- [ ] Clear Cache → next hit reads from DB again
- [ ] **Time difference:** ~0.16s without cache, ~0.01s with cache
- [ ] After 1 minute, TTL expires and reads from DB again

---

## 🧪 Part 11: Troubleshooting

### Issue 1: `Redis not running`

**Cause:** Memurai/Redis is off.

**Fix:** `memurai-cli ping` → if no `PONG`, start it.

### Issue 2: Cache is not faster than DB

**Cause:** Local SQLite is very fast. In dev, the gain is small.

**Fix:** `SIMULATED_DB_LATENCY = 0.15` (simulates a remote DB).

### Issue 3: Cache empties after 1 minute

**Cause:** This is **correct**! TTL = 60 seconds.

**Fix:** If you want more, set `CACHE_TTL = 300`.

### Issue 4: `seed_products` is slow

**Cause:** 10,000 rows is a lot.

**Fix:** Wait a few seconds. `bulk_create` is already the fastest way.

---

## 🧠 Part 12: Summary and Key Concepts

1. **Cache** = a fast store between your app and the database. Like a fridge.
2. **What to cache:** read-heavy, expensive to compute, slightly stale is OK, shared, frequently accessed.
3. **What NOT to cache:** personal data (per-user), real-time sensitive, financial/transactional, one-time reads, constantly changing.
4. **TTL** = time to live. After 60 seconds, Redis auto-deletes.
5. **Cache Hit** = data was in cache (fast). **Cache Miss** = data wasn't (slow).
6. **Hit Rate** = percentage of hits. Above 50% = effective cache.
7. **`setex`** = SET + EXpire. **`get`** = read. **`delete`** = remove. **`incr`** = atomic counter.
8. **Redis DB 2** for cache — DB 0 queue, DB 1 result.
9. **Caching is not always faster.** In dev with local SQLite, it may be slower. In production with a remote DB, it's 10–100× faster.
10. **Golden rule:** if you have read-heavy data with slow/expensive queries, cache it.

---

## ⚠️ Part 13: Security Note

Development defaults. For production:

| Setting | Current (dev) | Production requirement |
|---------|---------------|------------------------|
| `SECRET_KEY` | Django default | Random secret in `.env` |
| `DEBUG` | `True` | `False` |
| `ALLOWED_HOSTS` | Default | Your real domain |
| Redis auth | None | Password + `bind 127.0.0.1` |

**Covered in Lessons 28–32 (Deployment).**

---

## ⏭ Part 14: Next Lesson

**Lesson 13 — Configuring Redis as Django's Cache Backend**

File: `en/13-configuring-redis-cache/README.md`

**Before next lesson:** rebuild `projects/12-caching-intro-demo` from scratch and type the code yourself.
