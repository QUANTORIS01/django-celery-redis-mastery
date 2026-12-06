[🇮🇷 فارسی](/fa/13-configuring-redis-cache/README.md)

# Lesson 13 — Configuring Redis as Django's Cache Backend

## 🎯 Goal

By the end of this lesson:

- You'll understand what the **Django Cache Framework** is and why to use it.
- You'll fully grasp the difference between **raw `redis`** and **`django-redis`**.
- You'll meet **`CACHES`** in `settings.py` and its structure.
- You'll learn **`@cache_page`** (cache an entire view) and **`cache.get/set`** (manual caching).
- You'll configure **Session Storage** in Redis.
- You'll learn **Cache Invalidation** (clearing cache when data changes).
- You'll fully understand the code of Project 13 **line by line**.

**Prerequisite:** Read this lesson after Lesson 12.

---

## 📖 Part 1: What Is the Django Cache Framework? (with an everyday example)

### A Library Story

Imagine a big library. Customers come and read books. You have three employees:

- **Employee 1 (Redis):** brings books from the shelf. **Fast.**
- **Employee 2 (LocMem):** keeps books on their desk. **Very fast, but only for their own desk.**
- **Employee 3 (Database):** brings books from the underground warehouse. **Slow.**

Now imagine the customer calls **one phone number** and doesn't know which employee will answer. **Each time, one of them handles it.**

**The Django Cache Framework is exactly this:** a **middle layer** that decides "where to get the book from". You only say "give me this book", and the layer tells the right employee behind the scenes.

### Why is this layer needed?

If you work with Redis directly (like Lesson 12), you must:

- Build keys (like `products:list:top1000`)
- Convert data to JSON
- Set TTL manually
- Write separate code for each view

**Django Cache Framework automates all this.** You just say "cache this", and the layer handles everything.

### Three main benefits

**Benefit 1 — Simplicity.** `cache.set("key", value)` and done. The rest is Django.

**Benefit 2 — Integration.** `@cache_page`, Session Storage, and manual caching all use the same API.

**Benefit 3 — Swappability.** Today Redis, tomorrow LocMem, the day after Memcached. **No code changes.**

---

## 📖 Part 2: Raw `redis` vs `django-redis` — What's the difference?

### Raw `redis` (Lesson 12)

```python
import redis
r = redis.Redis(host="localhost", port=6379, db=2, decode_responses=True)
r.setex("products:list", 60, json.dumps(products))
cached = r.get("products:list")
```

**What does this do?** Connects directly to Redis; you manage keys, JSON, and TTL yourself.

**Problem:** Django doesn't know this cache exists. `@cache_page` doesn't work. Session in Redis doesn't work.

### `django-redis` (Lesson 13 — this lesson)

```python
from django.core.cache import cache
cache.set("products:list", products, timeout=60)
cached = cache.get("products:list")
```

**What does this do?** `cache` is a **global Django object** that knows where the cache is (per `CACHES` in settings). It builds keys, serializes, and sets TTL.

**Advantage:** `@cache_page`, Session, and other Django features **all use the same `cache`**.

### Comparison table

| Feature | Raw `redis` | `django-redis` |
|---------|-------------|-----------------|
| Connection | Manual | Automatic (via `CACHES`) |
| Keys | Build yourself | Automatic (with `KEY_PREFIX` + version) |
| Serialize | Convert to JSON yourself | Automatic (via pickle) |
| `@cache_page` | ❌ | ✅ |
| Session Storage | ❌ | ✅ |
| Swap backend | Change code | Change `CACHES` only |

**Conclusion:** For real projects, **always use `django-redis`**. Raw `redis` is only for specific tasks (like the Celery queue).

---

## 📖 Part 3: `CACHES` in `settings.py` — The heart of configuration

### General structure

`CACHES` is a **dictionary**. Each key is an **alias** (nickname). Each alias defines a **backend** (storage method).

```python
CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": "redis://127.0.0.1:6379/2",
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
        },
        "KEY_PREFIX": "newsapp",
        "TIMEOUT": 300,
    },
}
```

**Line by line:**

| Line | Meaning |
|------|---------|
| `CACHES = {` | "Open the caches dictionary." Django looks for exactly this name. |
| `"default": {` | **"Default backend."** Any `cache.set(...)` or `cache.get(...)` uses this. |
| `"BACKEND": "django_redis.cache.RedisCache"` | **"Backend type."** "My cache is Redis, using `django-redis`." |
| `"LOCATION": "redis://127.0.0.1:6379/2"` | **"Redis address."** `redis://` protocol, `127.0.0.1` this computer, `6379` port, `/2` **DB 2**. |
| `"OPTIONS": {` | "Extra settings." |
| `"CLIENT_CLASS": "django_redis.client.DefaultClient"` | **"Connection client."** `django-redis` default client. |
| `},` | End OPTIONS. |
| `"KEY_PREFIX": "newsapp"` | **"Key prefix."** Every key starts with `newsapp:`. **Why?** So multiple apps sharing Redis don't clash. |
| `"TIMEOUT": 300` | **"Default TTL: 300 seconds (5 minutes)."** |
| `}` | End `"default"`. |
| `}` | End `CACHES`. |

### Multiple backends — Why?

**You can define multiple backends** and switch between them:

```python
CACHES = {
    "default": { ... Redis ... },
    "local": { ... LocMem ... },
    "fast": { ... Redis with short TTL ... },
}
```

Each alias is accessed via `caches["alias"]`:

```python
from django.core.cache import caches

caches["default"].set("key", "value")
caches["local"].set("key", "value")
```

**Use case:** some data needs long cache (Redis), some only a few seconds (LocMem).

### Why `LocMem`?

**LocMemCache** = Local Memory Cache. Stores data in **the RAM of the Python process**.

**Advantage:** very fast.
**Drawback:** only available in that process. With 4 Django Workers, each has its own cache.

**Use case:** very short-lived caches that only matter to one process.

---

## 📖 Part 4: `@cache_page` — Cache an entire view

### What is it?

It means: **cache the entire HTML response of a view for N seconds. Every subsequent request returns that cached HTML without running the view.**

### Everyday example

Imagine a webpage that fetches a large image from the server every time it loads. It takes 2 seconds each time.

**With `@cache_page`:** first time 2 seconds, subsequent 0.01 seconds. **Because HTML is cached and no longer fetches the image.**

### How to use

```python
from django.views.decorators.cache import cache_page

@cache_page(60)
def my_view(request):
    ...
```

**Line by line:**

| Line | Meaning |
|------|---------|
| `from django.views.decorators.cache import cache_page` | "Bring `cache_page` from Django." |
| `@cache_page(60)` | **"Cache this view for 60 seconds."** |
| `def my_view(request):` | "The view function." |

**What happens:**

1. **First request:** the view runs, HTML is built, returned to user, **and cached**.
2. **Second request (within 60s):** Django **before running the view** checks whether this URL is in the cache. **If yes, returns cached HTML without running the view.**
3. **After 60s:** cache expires. Next request runs the view again.

### Important — When is `@cache_page` appropriate?

- ✅ **Public** pages (unauthenticated)
- ✅ Pages **without personal data**
- ✅ Pages **identical for everyone**

**Not suitable:**
- ❌ Personal pages (dashboards, profiles)
- ❌ Pages depending on cookies or session
- ❌ Pages changing every second

**Fix for personal pages:** add `@vary_on_cookie` (used in this project).

---

## 📖 Part 5: `cache.get` and `cache.set` — Manual caching

### Why manual caching when we have `@cache_page`?

`@cache_page` caches **the entire HTML**. But sometimes you want to cache **just one small piece**:

- A product list (not the whole page)
- Result of a heavy query
- Response of an external API

**For these, use `cache.get/set`.**

### Basic API

```python
from django.core.cache import cache

cache.set("key", value, timeout=300)
value = cache.get("key")   # None if missing
cache.delete("key")
cache.has_key("key")
```

**Line by line:**

| Line | Meaning |
|------|---------|
| `from django.core.cache import cache` | "Bring the global `cache` object." It's bound to the `"default"` backend. |
| `cache.set("key", value, timeout=300)` | "Store `key` = `value` for 300 seconds." |
| `cache.get("key")` | "Get the value." `None` if missing. |
| `cache.delete("key")` | "Delete the key." For invalidation. |
| `cache.has_key("key")` | "Does the key exist?" (renamed to `cache.has_key` in Django 4+.) |

### Cache-Aside pattern

```python
cached = cache.get("my_key")
if cached is not None:
    data = cached           # Cache Hit
else:
    data = fetch_from_db()  # Cache Miss
    cache.set("my_key", data, timeout=300)
```

**This pattern is covered in full in Lesson 14.**

---

## 📖 Part 6: `KEY_PREFIX` and Cache Versioning

### Why is `KEY_PREFIX` needed?

If multiple apps share Redis:

- App `news` creates key `article:1`
- App `shop` creates key `article:1`
- **Clash!** One overwrites the other.

**Solution:** `KEY_PREFIX`. With `KEY_PREFIX = "newsapp"`:

- App `news` → `newsapp:article:1`
- App `shop` → `shopapp:article:1`
- **No clash.**

### Cache Versioning

Django by default adds a **version number** to the key:

```
final_key = f"{KEY_PREFIX}:{VERSION}:{user_key}"
```

Example:

```
newsapp:1:article:detail:2
```

`1` = default version. If you set `VERSION = 2`, all old keys **become invalid** (no need to manually clear). Quick way to invalidate globally.

### Example

```python
cached = cache.get("article:1")
# Actual Redis key: newsapp:1:article:1
```

**Benefit:** when you want to bump the whole cache version, just change `VERSION`. Old keys are ignored and expire.

---

## 📖 Part 7: Session Storage in Redis

### What is Session?

Imagine you log into a site. You browse subsequent pages. **How does the site know you're logged in?**

**Answer:** Session. A **session_id** is stored in a browser cookie. The site uses that ID to look up session data (user, cart, ...) from **somewhere**.

### Where is "somewhere"?

**Django default:** the database. A `django_session` table, one query per request.

**Problem:** the database slows down. One query per click.

**Solution:** Session in Redis. **Lightning fast.**

### Configuration

```python
SESSION_ENGINE = "django.contrib.sessions.backends.cache"
SESSION_CACHE_ALIAS = "default"
```

**Line by line:**

| Line | Meaning |
|------|---------|
| `SESSION_ENGINE = "django.contrib.sessions.backends.cache"` | **"Session engine: cache."** Use cache instead of DB. |
| `SESSION_CACHE_ALIAS = "default"` | **"Which alias? `default`."** Use the `"default"` backend (Redis). |

### Other session engines

| Engine | Storage |
|--------|---------|
| `django.contrib.sessions.backends.db` | Database (default) |
| `django.contrib.sessions.backends.cache` | Cache (Redis) |
| `django.contrib.sessions.backends.cached_db` | Both (cache + DB) |
| `django.contrib.sessions.backends.signed_cookies` | Cookie (signed) |

**Recommendation:** `cache` (Redis) or `cached_db` for production.

---

## 📖 Part 8: Cache Invalidation — Clearing cache

### Problem

Imagine you cached an article. Then an admin edits it. **Users still see the old version** because the cache isn't cleared.

### Solution

**Every time data changes, clear its cache.**

```python
def article_edit(request, article_id):
    article = get_object_or_404(Article, id=article_id)
    if request.method == "POST":
        article.title = request.POST.get("title")
        article.save()
        
        cache.delete(f"article:detail:{article_id}")
```

**Line by line:**

| Line | Meaning |
|------|---------|
| `cache.delete(f"article:detail:{article_id}")` | **"Clear this article's cache."** Next `cache.get` returns `None` (Cache Miss) and reads from DB. |

### Three invalidation strategies

**Strategy 1 — Short TTL:** just set TTL (e.g., 5 min). Auto-clears after. **Simple, but data may be stale up to 5 min.**

**Strategy 2 — Explicit delete:** `cache.delete(key)` after every change. **Precise, but you must remember everywhere.**

**Strategy 3 — Versioning:** bump `CACHE_VERSION`. **All keys invalidated. Simple for global changes.**

**This project uses Strategy 2** (in `article_edit`).

---

## 🧪 Part 9: Project 13 Code, Line by Line

### Before starting

> **This section is the heart of the lesson.** Every line explained fully, simply, clearly.

(Translations of the Persian line-by-line sections follow — same structure as the Persian version, focusing on: `requirements.txt`, `settings.py` (CACHES + SESSION_ENGINE), `config/urls.py`, `news/apps.py`, `news/models.py`, `news/views.py` (4 views with full line-by-line), `news/urls.py`, `seed_articles.py`, and templates.)

**Key parts** (translated from the Persian version):

### `settings.py` — `CACHES` line by line

| Line | Meaning |
|------|---------|
| `CACHES = {` | "Open the caches dictionary." |
| `"default": {` | **"Default backend."** |
| `"BACKEND": "django_redis.cache.RedisCache"` | "Type: Redis Cache from `django-redis`." |
| `"LOCATION": "redis://127.0.0.1:6379/2"` | "Address: Redis on this computer, **DB 2**." |
| `"OPTIONS": {` | "Extra options." |
| `"CLIENT_CLASS": "django_redis.client.DefaultClient"` | "Default `django-redis` client." |
| `},` | End OPTIONS. |
| `"KEY_PREFIX": "newsapp"` | **"Key prefix."** All keys start with `newsapp:`. |
| `"TIMEOUT": 300` | "Default TTL: 300 seconds." |
| `},` | End `"default"`. |
| `"local": {` | **"Second backend."** |
| `"BACKEND": "django.core.cache.backends.locmem.LocMemCache"` | "LocMemCache (process RAM)." |
| `"LOCATION": "newsapp-local"` | "Virtual name." |
| `},` | End `"local"`. |
| `}` | End `CACHES`. |
| `SESSION_ENGINE = "django.contrib.sessions.backends.cache"` | **"Session in cache, not DB."** |
| `SESSION_CACHE_ALIAS = "default"` | "Use `default` backend (Redis)." |

### `views.py` — `article_detail` line by line

| Line | Meaning |
|------|---------|
| `def article_detail(request, article_id):` | "Detail view." |
| `cache_key = _article_cache_key(article_id)` | "Build the cache key." |
| `cached = cache.get(cache_key)` | **"Read from cache."** `None` if missing. |
| `if cached:` | **"If cache was non-empty"** (Cache Hit). |
| `source = "cache"` | "Mark: from cache." |
| `article_data = cached` | "Use cached data." |
| `else:` | **"If cache was empty"** (Cache Miss). |
| `article = get_object_or_404(Article, id=article_id)` | "Fetch article from DB, 404 if missing." |
| `article.view_count += 1` | "Increment view count." |
| `article.save(update_fields=["view_count"])` | "Save only `view_count`." |
| `article_data = {...}` | "Build a dict." **Why dict, not `Article` object?** Django objects can't be cached directly. |
| `"updated_at": article.updated_at.isoformat()` | **"Datetime as ISO string."** For caching, must be a string. |
| `cache.set(cache_key, article_data, timeout=ARTICLE_CACHE_TTL)` | **"Store in cache with TTL."** |
| `source = "database"` | "Mark: from DB." |
| `if request.headers.get("Accept") == "application/json":` | "If JSON requested..." |
| `return JsonResponse({"source": source, **article_data})` | "...return JSON." `**article_data` unpacks all its keys. |
| `return render(...)` | "Otherwise, HTML template." |

### `views.py` — `article_edit` (invalidation)

| Line | Meaning |
|------|---------|
| `if request.method == "POST":` | "If form submitted." |
| `article.title = request.POST.get("title", article.title)` | "New title, or existing." |
| `article.save()` | "Save to DB." |
| **`cache.delete(_article_cache_key(article.id))`** | **"Clear this article's cache."** Cache Invalidation. |
| `return redirect("detail", article_id=article.id)` | "Redirect to detail page." |

### `views.py` — `cache_stats`

| Line | Meaning |
|------|---------|
| `for alias in ["default", "local"]:` | "Loop over two aliases." |
| `c = caches[alias]` | **"Get the backend for this alias."** |
| `c.set("ping", "pong", timeout=10)` | "Set a test key." |
| `"backend": str(type(c))` | "Backend class type." |
| `"ping_result": c.get("ping")` | "Test key value." `pong` = working. |
| `r = redis.Redis(...)` | "Direct Redis connection (DB 2)." |
| `keys = r.keys("newsapp:*")` | **"All keys with `newsapp:` prefix."** |
| `except Exception as e:` | "On error (e.g., Redis off)." |

---

## 🚀 Part 10: Running and Testing

(As in the Persian version — 5 tests: cache_page, low-level cache, invalidation, cache_stats, TTL.)

---

## ✅ Part 11: Success Checklist

- [ ] `memurai-cli ping` → `PONG`
- [ ] `django-redis` installed
- [ ] `@cache_page` on list works
- [ ] Low-level cache: first DB, second cache
- [ ] Edit → Save → next load is DB
- [ ] Cache Stats shows both backends `pong`
- [ ] Redis shows `newsapp:*` keys

---

## 🧪 Part 12: Troubleshooting

### Issue 1: `Error 10061 connecting to 127.0.0.1:6379`

**Cause:** Redis is off.

**Fix:** `memurai-cli ping` → if no `PONG`, start it.

### Issue 2: `django-redis` not installed

**Cause:** incomplete `pip install`.

**Fix:** run `pip install -r requirements.txt` again.

### Issue 3: `@cache_page` not working

**Cause:** `CACHES` not configured, or Redis off.

**Fix:** check `settings.py`, ensure Redis is on.

### Issue 4: Keys not visible in Redis

**Cause:** different `KEY_PREFIX`.

**Fix:** `redis-cli -n 2 keys "*"` — see what prefix is used.

---

## 🧠 Part 13: Summary and Key Concepts

1. **Django Cache Framework** = middle layer deciding "where to cache from".
2. **`django-redis`** = official Redis backend. Better than raw `redis` for caching.
3. **`CACHES`** = dictionary defining backends.
4. **`@cache_page(seconds)`** = cache the whole view HTML.
5. **`cache.get/set/delete`** = low-level API.
6. **`KEY_PREFIX`** = prefix for keys, prevents clashes.
7. **`VERSION`** = version number, for global invalidation.
8. **`TIMEOUT`** = default TTL.
9. **`caches["alias"]`** = access a specific backend.
10. **`SESSION_ENGINE`** = Session in Redis, not DB.
11. **Cache Invalidation** = `cache.delete(key)` after data change.

---

## ⚠️ Part 14: Security Note

| Setting | Current (dev) | Production requirement |
|---------|---------------|------------------------|
| `SECRET_KEY` | Default | Random secret in `.env` |
| `DEBUG` | `True` | `False` |
| Redis auth | None | Password + `bind 127.0.0.1` |
| Session in Redis | No auth | Redis auth + HTTPS |

**Covered in Lessons 28–32 (Deployment).**

---

## ⏭ Part 15: Next Lesson

**Lesson 14 — TTL, Invalidation, and Cache-Aside**

File: `en/14-ttl-invalidation-cache-aside/README.md`

**Before next lesson:** rebuild `projects/13-django-redis-cache` from scratch and type the code yourself.
