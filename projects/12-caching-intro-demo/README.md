[🇮🇷 فارسی](/projects/12-caching-intro-demo/README.fa.md)

# Project 12 — Caching Demo: With vs Without Cache

## 🎯 Purpose

A shop with **10,000 products** in the database. Two endpoints:
- **Without cache:** queries the database every time
- **With cache:** queries the first time, then reads from Redis

A dashboard compares **time** and **database hits** side by side.

> **Note:** this project does not use Celery. Chapter 3 focuses only on **caching with Redis**.

---

## 🧠 Why This Project?

Up to Lesson 11, we used Redis as a **Broker** (task queue). But Redis has a second big use: **Caching**. In this project you'll learn:

- **What to cache** and **what NOT to cache**
- How **TTL (Time To Live)** works
- The difference between **Cache Hit** and **Cache Miss**
- Why caching is **not always faster** — and when it truly pays off

---

## 📚 Related Lesson

- 🇬🇧 [**Lesson 12 — What Is Caching and What to Cache?**](/en/12-what-is-caching/README.md)
- 🇮🇷 [<span dir='rtl'>درس ۱۲ — کش چیست و چه چیزهایی را کش کنیم؟</span>](/fa/12-what-is-caching/README.md)

---

## 📁 Project Structure

```
12-caching-intro-demo/
├── .venv/
├── requirements.txt
├── manage.py
├── config/
│   ├── __init__.py
│   ├── settings.py          ← REDIS_CACHE_DB = 2
│   └── urls.py
├── shop/
│   ├── apps.py
│   ├── models.py            ← Product
│   ├── views.py             ← 4 views: dashboard, no_cache, with_cache, clear_cache
│   ├── urls.py
│   └── management/commands/seed_products.py
└── templates/shop/
    └── dashboard.html
```

---

## 🧰 Prerequisites

- **Python 3.10+**
- **Redis running on localhost:6379** (on Windows via Memurai)

```bash
memurai-cli ping
# Expect: PONG
```

---

## 🚀 How to Run

```bash
cd projects/12-caching-intro-demo
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_products
python manage.py runserver
```

> **Note:** `seed_products` takes ~3-5 seconds and creates 10,000 products. Only needs to run once.

---

## 🧪 Testing

### Step 1 — Without cache

1. Go to `http://127.0.0.1:8000/shop/`
2. Click **Hit Database** several times
3. **Expected:** ~0.16s each time, `total_db_hits` increases each click

### Step 2 — With cache

1. Click **Clear Cache** (fresh start)
2. Click **Hit Cache** (first time)
3. **Expected:** `source: database`, ~0.16s, `total_db_hits` increments once
4. Click **Hit Cache** again (second time)
5. **Expected:** `source: cache`, ~0.01s, `total_db_hits` **unchanged**

### Step 3 — TTL test

1. After Step 2, wait **1 minute**
2. Click **Hit Cache** again
3. **Expected:** `source: database` (TTL expired, cache cleared)

---

## 📊 Expected Results

| Operation | Time | DB Hits |
|-----------|------|---------|
| Database (no cache) | ~0.16s | increases each time |
| Cache miss (first) | ~0.16s | increments once |
| **Cache hit (second)** | **~0.01s** | **unchanged** |

**Speed ratio:** 6 to 18× faster with cache.

---

## ✅ Success Checklist

- [ ] `memurai-cli ping` → `PONG`
- [ ] 10,000 products in DB
- [ ] Hit Database → `total_db_hits` increases each time
- [ ] Hit Cache first → `source: database`
- [ ] Hit Cache second → `source: cache`, `total_db_hits` unchanged
- [ ] Clear Cache → next hit reads from database again
- [ ] **Speed difference:** ~0.16s without cache, ~0.01s with cache
- [ ] After 1 minute, TTL expires and reads from database again

---

## 🧠 Key Concepts

1. **Cache** = a fast store between your app and the database
2. **Cache Hit** = data was in the cache (fast)
3. **Cache Miss** = data wasn't in the cache, fetched from DB (slow)
4. **TTL (Time To Live)** = how many seconds data stays in the cache before auto-deletion
5. **`setex`** = SET + EXpire (set with TTL)
6. **`get`** = read from cache (returns `None` if missing)
7. **`incr`** = atomic counter (for stats)
8. **`delete`** = manual invalidation
9. **Redis DB 2** for cache — DB 0 for queue, DB 1 for results, DB 2 for cache
10. **Caching is not always faster** — in dev with local SQLite, the gain is small. In production with a remote DB, it's 10–100×.

---

## ⚠️ Security

| Setting | Current (dev) | Production requirement |
|---------|---------------|------------------------|
| `SECRET_KEY` | Django default | Random secret in `.env` |
| `DEBUG` | `True` | `False` |
| Redis auth | None | Password + `bind 127.0.0.1` |

**Covered in Lessons 28–32 (Deployment).**

---

## ⏭ Next Lesson

**Lesson 13 — Configuring Redis as Django's Cache Backend**

File: `en/13-configuring-redis-cache/README.md`
