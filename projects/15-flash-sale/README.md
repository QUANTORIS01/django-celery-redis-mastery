[🇮🇷 فارسی](/projects/15-flash-sale/README.fa.md)

# Project 15 — Flash Sale with Lua Script and Distributed Lock

## 🎯 Purpose

A Flash Sale system that solves three classic challenges:

1. **Over-selling** (selling more than stock) — with **Lua Script**
2. **Cache Stampede** (flooding the database when cache is empty) — with **Distributed Lock**
3. **Race Condition** (competition between users) — with **Atomic Operations**

---

## 🧠 Why This Project?

Up to Lesson 14, we covered caching, TTL, Invalidation, Cache-Aside, Keyspace Notifications, and Memory Management. But **three advanced challenges** remain that are critical in real-world scenarios (like Flash Sale):

- **Lua Script:** atomic operations in Redis — multiple commands in one bundle, no interference
- **Distributed Lock:** a distributed lock — only one process can do a task
- **Cache Stampede:** preventing simultaneous flooding of the database

**This project in the job market:** every online store (Amazon, Digikala, ...) faces these challenges during flash sales campaigns.

---

## 📚 Related Lesson

- 🇬🇧 [**Lesson 15 — Cache Stampede, Distributed Locks, and Lua Scripting**](/en/15-cache-stampede-locks-lua/README.md)
- 🇮🇷 [<span dir='rtl'>درس ۱۵ — <span dir='ltr'>Cache Stampede</span>، <span dir='ltr'>Distributed Locks</span> و Lua Scripting</span>](/fa/15-cache-stampede-locks-lua/README.md)

---

## 📁 Project Structure

```
15-flash-sale/
├── .venv/
├── requirements.txt
├── manage.py
├── config/
│   ├── __init__.py
│   ├── settings.py          ← CACHES
│   └── urls.py
├── flashsale/
│   ├── __init__.py
│   ├── apps.py
│   ├── models.py            ← Product
│   ├── lua_scripts.py       ← three Lua Scripts
│   ├── views.py             ← 4 views
│   ├── urls.py
│   └── management/commands/seed_flash.py
└── templates/flashsale/
    └── product.html
```

---

## 🧰 Prerequisites

- **Python 3.10+**
- **Redis (Memurai) running on localhost:6379**

```bash
memurai-cli ping
# Expect: PONG
```

> **⚠️ Note:** If port 8000 is taken, use `runserver 8082`.

---

## 🚀 How to Run

```bash
cd projects/15-flash-sale
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_flash
python manage.py runserver 8082
```

> **Note:** `seed_flash` creates one product (`iPhone 15 Pro`) with stock 100.

---

## 🧪 Testing

### Test 1 — Lua Atomic (Over-selling)

1. Go to `http://127.0.0.1:8082/sale/`
2. Click **Buy Now** 5 times

**Expected:**
- First: `Purchase successful. 99 left.`
- Second: `Purchase successful. 98 left.`
- ...
- Fifth: `Purchase successful. 95 left.`

**Without Lua:** two users might buy the last item simultaneously → **over-sell**.

### Test 2 — Cache Stampede

1. Click **Reset Stock to 100**
2. Click **Trigger 20 Requests**

**Expected:**
```json
{
  "database (lock holder)": 1,
  "cache": 19
}
```

**Meaning:** only **1 request** hit the database (held the lock), **19 requests** read from cache.

**Without Lock:** all 20 would hit the database → **Cache Stampede**.

### Test 3 — Full Sale

1. Click **Reset**
2. Click **Buy Now** 100 times (or use a script)
3. On the 101st click

**Expected:** `Sold out!`

---

## 📊 Expected Results

| Test | Result |
|------|--------|
| Buy Now (5 times) | stock from 100 to 95, no over-sell |
| Cache Stampede | `database: 1`, `cache: 19` |
| Full sale | `Sold out!` after 100 |

---

## ✅ Success Checklist

- [ ] `memurai-cli ping` → `PONG`
- [ ] Buy Now → stock decreases, no over-sell
- [ ] Cache Stampede → `database: 1`, `cache: 19`
- [ ] After 100 buys, `Sold out!`

---

## 🧠 Key Concepts

1. **Lua Script** = multiple Redis commands in one atomic bundle
2. **`redis.call()`** = call a Redis command from Lua
3. **`tonumber()`** = convert string to number in Lua
4. **`KEYS[1]`** = first key passed from Python
5. **`ARGV[1]`** = first argument passed from Python
6. **`redis.eval(script, num_keys, *keys_and_args)`** = run Lua
7. **Distributed Lock** = distributed lock (via `SET NX EX`)
8. **`SET NX EX`** = "only if key doesn't exist, create it, with TTL"
9. **Lock Token** = unique ID for each lock (prevents releasing others' locks)
10. **Cache Stampede** = simultaneous flooding of DB when cache is empty
11. **Atomic** = indivisible — all or nothing
12. **Race Condition** = competition — when multiple processes access the same data simultaneously

---

## ⚠️ Security

| Setting | Current (dev) | Production requirement |
|---------|---------------|------------------------|
| `SECRET_KEY` | Django default | Random secret in `.env` |
| `DEBUG` | `True` | `False` |
| Redis auth | None | Password + `bind 127.0.0.1` |
| Rate Limiting | None | To prevent bots |

**Covered in Lessons 28–32 (Deployment).**

---

## ⏭ Next Lesson

**Lesson 16 — Image Processing with Real-time Progress**

File: `en/16-image-processing-realtime/README.md`
