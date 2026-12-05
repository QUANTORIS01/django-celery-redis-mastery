[🇮🇷 فارسی](/projects/13-django-redis-cache/README.fa.md)

# Project 13 — News Portal with django-redis

## 🎯 Purpose

A simple news portal using **Django Cache Framework** connected to Redis via **`django-redis`**. In this project you'll learn:

- How to configure `CACHES` in `settings.py` for Redis
- Use **`@cache_page`** (decorator) to cache an entire view
- Use **`cache.get()`** and **`cache.set()`** (low-level API) for manual caching
- **Cache Invalidation** (clearing cache when data changes)
- **Session Storage** in Redis
- The difference between `django-redis` and raw `redis`

---

## 🧠 Why This Project?

Up to Lesson 12, we used **raw** `redis` (like `redis.Redis(...)`, `r.get()`, `r.setex()`). That approach:

- Adds **extra code** (you build keys, serialize manually)
- Is **not integrated** with Django Cache Framework (designed for `@cache_page`, sessions, multiple backends)

**`django-redis`** provides an **official backend** for Django Cache Framework. With this package:

- `@cache_page` and `cache.get/set` automatically use Redis
- Session Storage in Redis works
- You can switch between backends (Redis, LocMem, Database)
- Cleaner, standard code

---

## 📚 Related Lesson

- 🇬🇧 [**Lesson 13 — Configuring Redis as Django's Cache Backend**](/en/13-configuring-redis-cache/README.md)
- 🇮🇷 [<span dir='rtl'>درس ۱۳ — پیکربندی Redis به عنوان کش در جنگو</span>](/fa/13-configuring-redis-cache/README.md)

---

## 📁 Project Structure

```
13-django-redis-cache/
├── .venv/
├── requirements.txt
├── manage.py
├── config/
│   ├── __init__.py
│   ├── settings.py          ← CACHES + SESSION_ENGINE
│   └── urls.py
├── news/
│   ├── apps.py
│   ├── models.py            ← Article
│   ├── views.py             ← 4 views
│   ├── urls.py
│   └── management/commands/seed_articles.py
└── templates/news/
    ├── list.html
    ├── detail.html
    └── cache_stats.html
```

---

## 🧰 Prerequisites

- **Python 3.10+**
- **Redis running on localhost:6379** (Memurai on Windows)

```bash
memurai-cli ping
# Expect: PONG
```

> **⚠️ Important:** Redis **must** be running. Even `@cache_page` needs Redis. If Memurai is off, you'll get `Error 10061 connecting to 127.0.0.1:6379`.

---

## 🚀 How to Run

```bash
cd projects/13-django-redis-cache
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_articles
python manage.py runserver
```

> **Note:** `seed_articles` creates 10 articles. If already created, it skips.

---

## 🧪 Testing

### Test 1 — `@cache_page` on list

1. Go to `http://127.0.0.1:8000/news/`
2. Refresh several times
3. **Expected:** page loads instantly (HTML cached for 60s)

### Test 2 — Low-level cache on detail

1. Go to `http://127.0.0.1:8000/news/1/`
2. **First:** `🐢 Served from database` (yellow)
3. **Second:** `⚡ Served from cache` (green)
4. `view_count` stays the same on the second load (comes from cache, not DB)

### Test 3 — Cache Invalidation

1. Go to `http://127.0.0.1:8000/news/1/edit/`
2. Change title, click **Save Changes**
3. Go back to `http://127.0.0.1:8000/news/1/`
4. **Expected:** `🐢 Served from database` (cache was cleared)

### Test 4 — Cache Stats

1. Go to `http://127.0.0.1:8000/news/cache/stats/`
2. **Expected:**
   - `default` → `django_redis.cache.RedisCache`, `ping_result: pong`
   - `local` → `LocMemCache`, `ping_result: pong`
   - `redis` → `connected: True`, list of `newsapp:*` keys

### Test 5 — TTL auto-expiry (optional)

1. Go to `http://127.0.0.1:8000/news/2/` (cached, 300s)
2. Wait 5 minutes (or temporarily set `ARTICLE_CACHE_TTL = 10`)
3. Reload → `🐢 Served from database` (TTL expired)

---

## ✅ Success Checklist

- [ ] `memurai-cli ping` → `PONG`
- [ ] `django-redis` appears in `pip list`
- [ ] `@cache_page` on list works (instant refresh)
- [ ] Low-level cache: first DB, second cache
- [ ] Edit → Save → next load is DB (invalidation works)
- [ ] Cache Stats shows both backends `pong`
- [ ] Redis shows `newsapp:*` key count
- [ ] After TTL, reads from DB again

---

## 🧠 Key Concepts

1. **`CACHES` in `settings.py`** — defines the cache backend(s)
2. **`django-redis`** — official Redis backend for Django Cache
3. **`@cache_page(seconds)`** — caches the full HTML response
4. **`cache.get(key)` / `cache.set(key, value, timeout)`** — low-level API
5. **`KEY_PREFIX`** — prefix for all keys (e.g., `newsapp:`)
6. **`TIMEOUT`** — default TTL
7. **`caches["alias"]`** — access a specific backend
8. **`SESSION_ENGINE`** — sessions in Redis (not DB)
9. **Cache Invalidation** — clear cache when data changes (`cache.delete(key)`)
10. **DB 2 for cache** — DB 0 queue, DB 1 result, DB 2 cache

---

## ⚠️ Security

| Setting | Current (dev) | Production requirement |
|---------|---------------|------------------------|
| `SECRET_KEY` | Django default | Random secret in `.env` |
| `DEBUG` | `True` | `False` |
| Redis auth | None | Password + `bind 127.0.0.1` |
| Session in Redis | No auth | Redis auth + HTTPS |

**Covered in Lessons 28–32 (Deployment).**

---

## ⏭ Next Lesson

**Lesson 14 — TTL, Invalidation, and Cache-Aside**

File: `en/14-ttl-invalidation-cache-aside/README.md`
