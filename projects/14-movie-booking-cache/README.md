[🇮🇷 فارسی](/projects/14-movie-booking-cache/README.fa.md)

# Project 14 — Cinema Ticket Booking with Keyspace Notifications and Memory Management

## 🎯 Purpose

A cinema ticket booking system that implements two advanced Redis features in a real-world scenario:

1. **Keyspace Notifications** — listening to key-expiry events
2. **Memory Management** — configuring `maxmemory` and `maxmemory-policy` to prevent Redis from filling up

It also reinforces core caching concepts (TTL, Invalidation, Cache-Aside) in a **new domain** (booking, not e-commerce or content).

---

## 🧠 Why This Project?

**New domain:** So far we've had three domains (shop in Lesson 5, news portal in Lesson 13, and various mini-projects). This project enters the **booking domain** — where **speed and data freshness are critical** (seat count changes every second).

**Real challenge:** Seat availability cannot be cached for 5 minutes. If user A buys a ticket, user B must see the updated count immediately. So **short TTL** is required.

**Why Keyspace Notifications?** When the seat cache expires, a listener detects it and can trigger a background task (refresh cache, log, alert).

**Why Memory Management?** In production, Redis has a memory limit. If it fills up without the right policy, **it crashes**. Configuring `maxmemory` and `allkeys-lru` ensures least-used keys get evicted, not the whole system.

---

## 📚 Related Lesson

- 🇬🇧 [**Lesson 14 — TTL, Invalidation, Cache-Aside, Keyspace Notifications, Memory Management**](/en/14-ttl-invalidation-cache-aside/README.md)
- 🇮🇷 [<span dir='rtl'>درس ۱۴ — <span dir='ltr'>TTL</span>، <span dir='ltr'>Invalidation</span>، <span dir='ltr'>Cache-Aside</span>، <span dir='ltr'>Keyspace Notifications</span>، <span dir='ltr'>Memory Management</span></span>](/fa/14-ttl-invalidation-cache-aside/README.md)

---

## 📁 Project Structure

```
14-movie-booking-cache/
├── .venv/
├── requirements.txt
├── manage.py
├── config/
│   ├── __init__.py
│   ├── settings.py          ← CACHES
│   └── urls.py
├── cinema/
│   ├── __init__.py
│   ├── apps.py              ← activates listener
│   ├── models.py            ← Movie + Show
│   ├── views.py             ← 5 views
│   ├── urls.py
│   ├── listeners.py         ← Keyspace Notification listener
│   └── management/commands/seed_movies.py
└── templates/cinema/
    ├── movie_list.html
    ├── movie_detail.html
    ├── movie_edit.html
    ├── show_detail.html
    └── cache_stats.html
```

---

## 🧰 Prerequisites

- **Python 3.10+**
- **Redis (Memurai) running on localhost:6379**

```bash
memurai-cli ping
# Expect: PONG
```

### Redis Configuration

**1. Keyspace Notifications:**

```powershell
memurai-cli config set notify-keyspace-events Ex
```

**Explanation:** `E` = keyevent, `x` = expiry. "Whenever a key expires, publish a message".

**2. Memory Management:**

```powershell
memurai-cli config set maxmemory 100mb
memurai-cli config set maxmemory-policy allkeys-lru
```

- `maxmemory 100mb` = "max 100 MB"
- `allkeys-lru` = "when full, evict least-recently-used keys"

> **⚠️ Note:** These are temporary (lost on restart). For persistence, save to `%APPDATA%\Memurai\memurai.conf`.

### If port 8000 is taken

Windows may reserve port 8000 (Hyper-V, Docker). Use:

```powershell
python manage.py runserver 8081
```

Then use `http://127.0.0.1:8081/cinema/`.

---

## 🚀 How to Run

```bash
cd projects/14-movie-booking-cache
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_movies
python manage.py runserver
```

> **Note:** `seed_movies` creates 5 movies with 3 shows each (15 shows total).

---

## 🧪 Testing

### Test 1 — `@cache_page` on movie list

1. Go to `http://127.0.0.1:8000/cinema/`
2. Refresh several times → page loads **instantly**

**Why?** `@cache_page(60)` caches the whole HTML for 60 seconds.

### Test 2 — Cache-Aside on movie detail

1. Go to `http://127.0.0.1:8000/cinema/movies/1/`
2. **First:** `🐢 Served from database` (yellow)
3. **Second:** `⚡ Served from cache` (green)

**Why?** `cache.get()` checks first; if empty, read from DB and `cache.set()`.

### Test 3 — Invalidation

1. Go to `http://127.0.0.1:8000/cinema/movies/1/edit/`
2. Change title, **Save**
3. Back to `movies/1/`

**Expected:**
- First: `🐢 Served from database` (because `cache.delete()` ran)
- Second: `⚡ Served from cache`

### Test 4 — Short TTL for seats

1. Go to `http://127.0.0.1:8000/cinema/shows/1/`
2. **First:** `🐢 Served from database` (TTL=30s)
3. **Second:** `⚡ Served from cache`
4. **Wait 30 seconds**
5. Again: `🐢 Served from database` (TTL expired)

**Why short TTL?** Seat count changes every second. Long caching is dangerous.

### Test 5 — Keyspace Notifications

After TTL, in the Django terminal:

```
[LISTENER] Cache key expired: cinema:1:show:seats:1
[LISTENER] Cache key expired: cinema:1:movie:detail:1
```

**Why?** Listener subscribes to `__keyevent@2__:expired`.

### Test 6 — Memory Management

Go to `http://127.0.0.1:8000/cinema/cache/stats/`:

- `maxmemory_human: "100.00M"`
- `policy: "allkeys-lru"`
- `used_memory_human: "...K"`
- `movie_keys: [...]`
- `seat_keys: [...]`

---

## 📊 Expected Results

| Test | Result |
|------|--------|
| `@cache_page` | instant refresh |
| Cache-Aside | first DB, second cache |
| Invalidation | Edit → Save → next DB |
| Short TTL | after 30s, DB again |
| Keyspace Notifications | `[LISTENER] Cache key expired:` |
| Memory Management | `maxmemory: 100M`, `policy: allkeys-lru` |

---

## ✅ Success Checklist

- [ ] `memurai-cli ping` → `PONG`
- [ ] `notify-keyspace-events` set to `Ex`
- [ ] `maxmemory` set to `100mb`
- [ ] `maxmemory-policy` set to `allkeys-lru`
- [ ] Movie list uses `@cache_page` (instant refresh)
- [ ] Movie detail: first DB, second cache
- [ ] Edit → Save → next DB
- [ ] Seats: TTL=30s, after 30s DB again
- [ ] Django terminal shows `[LISTENER] Cache key expired:`
- [ ] Cache Stats: `maxmemory: 100M`, `policy: allkeys-lru`

---

## 🧠 Key Concepts

1. **Keyspace Notifications** = Redis can tell you "key X expired"
2. **`notify-keyspace-events Ex`** = `E` (keyevent) + `x` (expiry)
3. **`__keyevent@2__:expired`** = Pub/Sub channel for expiry events in DB 2
4. **`pubsub.subscribe()`** = subscribe to a channel
5. **`pubsub.listen()`** = listen for messages (blocking)
6. **Memory Management** = `maxmemory` + `maxmemory-policy`
7. **`allkeys-lru`** = evict least-recently-used keys when memory fills
8. **Different TTL for different data** = movie 300s, seats 30s
9. **Explicit invalidation** = `cache.delete()` after data change
10. **Cache-Aside** = check, if missing read and cache

---

## ⚠️ Security

| Setting | Current (dev) | Production requirement |
|---------|---------------|------------------------|
| `SECRET_KEY` | Django default | Random secret in `.env` |
| `DEBUG` | `True` | `False` |
| Redis auth | None | Password + `bind 127.0.0.1` |
| Keyspace Notifications | All keys | Filtered in production |

**Covered in Lessons 28–32 (Deployment).**

---

## ⏭ Next Lesson

**Lesson 15 — Cache Stampede, Distributed Locks, and Lua Scripting**

File: `en/15-cache-stampede-locks-lua/README.md`
