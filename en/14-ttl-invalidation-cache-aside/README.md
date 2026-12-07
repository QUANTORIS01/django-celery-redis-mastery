[🇮🇷 فارسی](/fa/14-ttl-invalidation-cache-aside/README.md)

# Lesson 14 — TTL, Invalidation, Cache-Aside, Keyspace Notifications, and Memory Management

## 🎯 Goal

By the end of this lesson:

- You'll fully understand **TTL** — with everyday examples.
- You'll learn the three **invalidation strategies** (clearing cache).
- You'll fully grasp the **Cache-Aside pattern** — the pattern used in 99% of projects.
- You'll meet **Keyspace Notifications** — how Redis tells you "key X expired".
- You'll meet **Memory Management** (`maxmemory` and `maxmemory-policy`) — how to prevent Redis from filling up.
- You'll fully understand the code of Project 14 **line by line** — without skipping any file.

**Prerequisite:** Read this lesson after Lesson 13.

---

## 📖 Part 1: TTL — Time To Live

### What Is TTL? (everyday example)

Imagine **milk in the fridge**. The label says "use within 3 days". After 3 days, it spoils and you throw it away.

**TTL in caching is exactly this.** You tell Redis: "Keep this data for 5 minutes. After that, auto-delete it."

### Why is TTL critical?

**Reason 1 — Prevent Redis from filling up:** Without TTL, Redis fills with stale data and fails.

**Reason 2 — Data freshness:** Without TTL, stale data stays forever. E.g., a product price from 3 months ago!

**Reason 3 — Self-healing:** If a bug causes wrong data to be cached, TTL auto-removes it. **Like an automatic quarantine.**

### What TTL is appropriate?

Depends on **how fast the data changes**:


| Data type | Appropriate TTL | Why? |
|-----------|-----------------|------|
| Product list | 5 min – 1 hour | Changes rarely |
| Site settings | 1 hour – 1 day | Almost static |
| View count | 1–5 min | Changes fast |
| Exchange rate | 10–30 sec | Changes constantly |
| **Cinema seat availability** | **30 sec** | **Tickets may be sold at any second** |


**Rule of thumb:** choose a TTL **shorter** than "the time when the user notices staleness". If the user notices stale seat availability after 30 seconds, set TTL = 30 seconds.

### TTL in Project 14 (real examples)

In this project, three different TTLs:

```python
MOVIE_CACHE_TTL = 300   # 5 min for movie details
LIST_CACHE_TTL = 60     # 1 min for movie list
SEAT_CACHE_TTL = 30     # 30 sec for seat availability
```

**Why the differences?**

- **Movie details (5 min):** name, genre, description — change rarely.
- **Movie list (1 min):** if an admin adds a movie, it appears after 1 min — fine.
- **Seat availability (30 sec):** if cached for 5 min, user sees a seat that's sold — **disaster.**

### How to set TTL in Redis?

**Way 1 — `setex` (SET + EXpire):**

```python
r.setex("key", 300, "value")   # TTL = 300 seconds
```

**Way 2 — in Django Cache:**

```python
cache.set("key", value, timeout=300)
```

**Way 3 — `expire` (set TTL on existing key):**

```python
r.expire("existing_key", 300)
```

**Difference:** `setex` stores + sets TTL. `expire` only sets TTL on an existing key.

---

## 📖 Part 2: Invalidation — Clearing Cache

### What Is Invalidation? (everyday example)

Imagine you have a **restaurant menu**. You printed 50 copies and gave them to waiters. Now you add a new dish. If you **don't clear the old menus**, waiters still give customers the old menu.

**Invalidation means:** "When data changes, clear the old cache so the next read builds the new version".

### Three invalidation strategies

#### Strategy 1 — Short TTL (easiest)

**Idea:** just set TTL (e.g., 5 min). Auto-clears after.

**Advantage:** simple. No invalidation code.

**Drawback:** data may be stale up to 5 min.

**Example:** product list. If 5 min stale, no problem.

#### Strategy 2 — Explicit delete (most precise)

**Idea:** after every change, `cache.delete(key)`.

```python
def article_edit(request, article_id):
    article = Article.objects.get(id=article_id)
    article.title = request.POST.get("title")
    article.save()
    
    cache.delete(f"article:detail:{article_id}")   # ← this line
```

**Advantage:** precise. Next read gets fresh data.

**Drawback:** you must remember `delete` everywhere. Miss one place → stale data.

#### Strategy 3 — Versioning (for global changes)

**Idea:** have a `CACHE_VERSION`. When you want to invalidate all cache, just bump the version.

```python
CACHE_VERSION = 2   # was 1 before
```

Now keys change from `newsapp:1:article:1` to `newsapp:2:article:1`. **Old keys (version 1) are no longer read.** They expire via TTL.

**Advantage:** one change, whole cache invalidated.

**Drawback:** not suitable for a specific key.

### Which strategy to choose?


| Scenario | Strategy |
|----------|----------|
| Data changes rarely, slight staleness is OK | Short TTL |
| Data is critical, staleness is a disaster | Explicit delete |
| Global structural changes (e.g., schema change) | Versioning |


**In Project 14, we used a mix:**
- **Movie details:** explicit delete (in `movie_edit`) + 5-min TTL
- **Seat availability:** only 30-sec TTL (changes constantly)

---

## 📖 Part 3: The Cache-Aside Pattern (classic)

### What Is Cache-Aside? (everyday example)

Imagine every day you go to work. For lunch, two options:

**Option 1 (without Cache-Aside):** every noon you go to the restaurant, order, wait 30 minutes, eat. **30 minutes every day.**

**Option 2 (with Cache-Aside):** once you go to the restaurant, **buy two portions**. Eat one, put one **in the office fridge**. Next noon, first check **the fridge**:

- If food in fridge (Cache Hit): **eat immediately.**
- If not (Cache Miss): **go to restaurant again**, and this time grab two portions.

**This is exactly the Cache-Aside pattern.**

### Pattern in code

```python
def get_data(key):
    # 1. Check cache first
    cached = cache.get(key)
    
    if cached is not None:
        # Cache Hit — return from cache
        return cached
    
    # 2. Cache Miss — read from main source
    data = fetch_from_source()
    
    # 3. Store in cache
    cache.set(key, data, timeout=300)
    
    return data
```

**Line by line:**


| Line | Meaning |
|------|---------|
| `cached = cache.get(key)` | **"Check cache first"** — returns the value if exists, `None` if not. |
| `if cached is not None:` | **"If in cache"** (Cache Hit). |
| `return cached` | "Return it — fast." |
| `data = fetch_from_source()` | **"If not"** (Cache Miss) — read from main source (DB, API, ...). |
| `cache.set(key, data, timeout=300)` | **"Store in cache"** — for next time. |
| `return data` | "Return data." |


### Why `is not None` and not just `if cached:`?

This is a subtle point:

- `if cached:` → if `cached` is `0`, `False`, `""`, `[]`, `{}`, this condition is **False**! So valid data (like the number 0) is rejected.
- `if cached is not None:` → only rejects if **truly `None`** (i.e., cache is empty). **More precise.**

**Example:**

```python
cache.set("count", 0)
cached = cache.get("count")
# cached = 0

if cached:          # ❌ False (because 0) — wrong!
    return cached

if cached is not None:  # ✅ True (because 0, not None) — correct!
    return cached
```

### Cache-Aside in Project 14

The `movie_detail` view implements exactly this:

```python
def movie_detail(request, movie_id):
    cache_key = _movie_key(movie_id)
    cached = cache.get(cache_key)

    if cached:
        source = "cache"
        movie_data = cached
    else:
        movie = get_object_or_404(Movie, id=movie_id)
        movie_data = {...}
        cache.set(cache_key, movie_data, timeout=MOVIE_CACHE_TTL)
        source = "database"
```

**Exactly:** check cache first → if hit, from cache → if miss, from DB + cache.

---

## 📖 Part 4: Keyspace Notifications

### What Are Keyspace Notifications? (everyday example)

Imagine a **smart home**. When someone leaves through the door, the **auto-doorbell** sends a message to your phone: "Sara left the house".

**Keyspace Notifications in Redis is exactly this:** Redis can tell you "key X expired" or "key Y was deleted" or "key Z changed".

### Why is this useful?

**Without Keyspace Notifications:** you must constantly check Redis "has key X expired?" (polling). **Expensive.**

**With Keyspace Notifications:** Redis **notifies you** when a key expires. **Like a notification.**

### How to enable?

Redis has this feature **off by default** (because if on, it publishes a message per event — CPU cost). You enable it manually:

```powershell
memurai-cli config set notify-keyspace-events Ex
```

**Explanation of `Ex`:**


| Letter | Meaning |
|--------|---------|
| `E` | **Keyevent** — key events (like `expired`, `del`, `set`) |
| `x` | **Expired** — only expiry events |


So `Ex` means "publish `expired` events".

### Other `notify-keyspace-events` options


| Value | What it publishes |
|-------|-------------------|
| `K` | Keyspace — events named by key |
| `E` | Keyevent — events named by event |
| `g` | Generic — `del`, `expire`, `rename`, ... |
| `$` | String — `set`, `incr`, ... |
| `l` | List — `lpush`, `rpop`, ... |
| `s` | Set — `sadd`, `srem`, ... |
| `h` | Hash — `hset`, `hdel`, ... |
| `z` | Sorted Set — `zadd`, `zrem`, ... |
| `x` | Expired — `expired` |
| `e` | Evicted — `evicted` (when LRU removes a key) |
| `A` | All of the above |


**Example:** `KEx` = "keyspace + keyevent + expired". `AKE` = "everything".

### How to listen in Python?

Redis uses **Pub/Sub** for this. There's a channel that publishes all events. We subscribe:

```python
import redis

r = redis.Redis(host="127.0.0.1", port=6379, db=2)
pubsub = r.pubsub()
pubsub.subscribe("__keyevent@2__:expired")

for message in pubsub.listen():
    if message["type"] == "message":
        key = message["data"].decode("utf-8")
        print(f"Expired: {key}")
```

**Line by line:**


| Line | Meaning |
|------|---------|
| `r = redis.Redis(...)` | "Connect to Redis." `db=2` = DB 2 (cache). |
| `pubsub = r.pubsub()` | **"Create a Pub/Sub."** Pub/Sub = Publish/Subscribe. "Subscribe to a channel." |
| `pubsub.subscribe("__keyevent@2__:expired")` | **"Subscribe to `__keyevent@2__:expired`."** This channel publishes all `expired` events in DB 2. |
| `for message in pubsub.listen():` | **"Listen for messages."** `listen` is a generator yielding each new message. **Blocking** — waits until a message arrives. |
| `if message["type"] == "message":` | "If this is a real message" (not a subscribe/confirm). |
| `key = message["data"].decode("utf-8")` | "The expired key." Redis returns bytes; `.decode("utf-8")` converts to string. |
| `print(f"Expired: {key}")` | "Print." |


### Channel naming convention

**General format:** `__keyevent@<db>__:<event>`


| Channel | Meaning |
|---------|---------|
| `__keyevent@0__:expired` | expiry events in DB 0 |
| `__keyevent@2__:expired` | expiry events in DB 2 |
| `__keyspace@2__:mykey` | events for key `mykey` in DB 2 |


**Note:** `@2` = DB 2. If cache is on DB 2, subscribe to this channel.

---

## 📖 Part 5: Memory Management

### Why Is Memory Management Important? (everyday example)

Imagine a **backpack**. For a trip, you pack clothes. It **fills up**. Now three options:

**Option 1:** open the backpack, dump everything out (flush). **Disaster.**

**Option 2:** don't allow new items (error). **Bad.**

**Option 3 (LRU):** remove the **least-used** clothes, pack new. **Smart.**

**Memory Management in Redis is exactly this:** when Redis hits its memory limit, you must know which keys to remove (or error out).

### `maxmemory` — memory ceiling

```powershell
memurai-cli config set maxmemory 100mb
```

**Explanation:** "Use at most 100 MB." When Redis hits this, it acts per `maxmemory-policy`.

**Common values:**
- `100mb` = 100 MB
- `1gb` = 1 GB
- `2gb` = 2 GB

### `maxmemory-policy` — eviction policy

```powershell
memurai-cli config set maxmemory-policy allkeys-lru
```

**Explanation:** "When memory is full, evict the **least-used** keys."

### The 8 `maxmemory-policy` options


| Policy | Behavior | Use case |
|--------|----------|----------|
| `noeviction` | Error out, don't evict | DB (don't lose data) |
| `allkeys-lru` | From all keys, evict least-recently-used | **Cache (this project)** |
| `allkeys-lfu` | From all keys, evict least-frequently-used | Cache with uneven access |
| `allkeys-random` | From all keys, evict randomly | Cache (simple) |
| `volatile-lru` | From **TTL keys**, evict LRU | Mix cache + DB |
| `volatile-lfu` | From **TTL keys**, evict LFU | Mix |
| `volatile-random` | From **TTL keys**, evict randomly | Mix |
| `volatile-ttl` | From **TTL keys**, evict nearest-to-expiry | Cache with short TTL |


### What Is LRU?

**LRU** = **Least Recently Used**.

**Idea:** every time a key is read, a timestamp is attached. When memory fills, the key with the **oldest timestamp** (i.e., longest without being read) is evicted.

**Example:** a backpack that, when full, removes the clothes you **haven't worn the longest**. **Smart.**

### Why is `allkeys-lru` good for cache?

- ✅ Memory managed automatically (no manual `flush`).
- ✅ Frequently-used data stays, rarely-used is evicted.
- ✅ For cache, **data is always rebuildable** (re-read from DB).
- ❌ **Not suitable for DB** — data is lost.

### `maxmemory-policy noeviction` for DB

If you use Redis as a **DB** (e.g., Celery queue or Session), **never** use `allkeys-lru`. It may evict queue keys and lose tasks.

**For DB:** `noeviction` (error out — better than losing data).

**For cache:** `allkeys-lru` (data rebuildable).

---

## 🧪 Part 6: Project 14 Code, Line by Line

### Before starting

> **This section is the heart of the lesson.** Every line of all 14 files is explained fully and simply. No line is skipped.

(Full line-by-line translations of each file follow — same content as the Persian version. Below are the key sections.)

### `requirements.txt`

```
Django==5.0.6
django-redis==5.4.0
redis>=6.1.0
packaging==24.2
```

No new packages compared to Lesson 13. Same four packages suffice.

### `config/settings.py` — `CACHES` line by line

| Line | Meaning |
|------|---------|
| `CACHES = {` | "Open the caches dictionary." |
| `"default": {` | **"Default backend."** |
| `"BACKEND": "django_redis.cache.RedisCache"` | "Type: Redis Cache from `django-redis`." |
| `"LOCATION": "redis://127.0.0.1:6379/2"` | **"Address: Redis on this computer, DB 2."** |
| `"OPTIONS": {` | "Extra options." |
| `"CLIENT_CLASS": "django_redis.client.DefaultClient"` | "Default `django-redis` client." |
| `},` | End OPTIONS. |
| `"KEY_PREFIX": "cinema"` | **"Key prefix: `cinema`."** All keys start with `cinema:`. |
| `"TIMEOUT": 300` | "Default TTL: 300 seconds." |
| `}` | End `"default"`. |
| `}` | End `CACHES`. |

### `cinema/apps.py` — line by line

| Line | Meaning |
|------|---------|
| `from django.apps import AppConfig` | "Base app config." |
| `class CinemaConfig(AppConfig):` | "Config class for `cinema`." |
| `default_auto_field = "django.db.models.BigAutoField"` | "Default PK: auto big int." |
| `name = "cinema"` | "App name." |
| `def ready(self):` | **"Method Django runs once after startup."** |
| `from . import listeners` | "Import `listeners.py`." |
| `listeners.start_in_thread()` | **"Call `start_in_thread`."** |

**Why `ready()` and not `views.py`?** Because the listener must start **once at program startup**, not per view call. `ready()` runs exactly once.

### `cinema/models.py` — line by line

**Movie:**
| Line | Meaning |
|------|---------|
| `from django.db import models` | "Database model tool." |
| `class Movie(models.Model):` | "`Movie` table." |
| `title = models.CharField(max_length=200)` | "Title: text, max 200." |
| `genre = models.CharField(max_length=100)` | "Genre: text, max 100." |
| `duration_minutes = models.IntegerField()` | "Duration: integer (minutes)." |
| `description = models.TextField()` | "Description: `TextField` for long text." |
| `def __str__(self): return self.title` | "Display: title." |

**Show:**
| Line | Meaning |
|------|---------|
| `class Show(models.Model):` | "`Show` table." |
| `movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="shows")` | **"Foreign key to `Movie`."** `on_delete=CASCADE` = "delete shows when movie is deleted". `related_name="shows"` = "`movie.shows.all()` works". |
| `show_time = models.DateTimeField()` | "Show time: datetime." |
| `total_seats = models.IntegerField()` | "Total seats." |
| `available_seats = models.IntegerField()` | "Available seats." |
| `def __str__(self): return f"{self.movie.title} @ {self.show_time}"` | "Display like `Inception @ 2025-12-07 18:00`." |

### `cinema/views.py` — all 5 views

**Constants:**
| Line | Meaning |
|------|---------|
| `MOVIE_CACHE_TTL = 300` | "Movie detail TTL: 300s (5 min)." |
| `LIST_CACHE_TTL = 60` | "List TTL: 60s (1 min)." |
| `SEAT_CACHE_TTL = 30` | **"Seat TTL: 30s."** Short, because seats change fast. |

**Helper functions:**
| Line | Meaning |
|------|---------|
| `def _movie_key(movie_id):` | "Helper to build movie cache key." |
| `return f"movie:detail:{movie_id}"` | **"Key like `movie:detail:1`."** Pattern: `topic:type:id`. |
| `def _seat_key(show_id):` | "Helper for seat cache key." |
| `return f"show:seats:{show_id}"` | "Key like `show:seats:1`." |

**View `movie_list`:**
| Line | Meaning |
|------|---------|
| `@cache_page(LIST_CACHE_TTL)` | **"Cache whole HTML for 60s."** |
| `def movie_list(request):` | "List view." |
| `movies = Movie.objects.all()` | "Fetch all movies." |
| `return render(...)` | "Render template." |

**View `movie_detail` (Cache-Aside):**
| Line | Meaning |
|------|---------|
| `cache_key = _movie_key(movie_id)` | "Build cache key." |
| `cached = cache.get(cache_key)` | **"Read from cache."** `None` if missing. |
| `if cached:` | **"If cache was non-empty"** (Cache Hit). |
| `source = "cache"` | "Mark: from cache." |
| `movie_data = cached` | "Use cached data." |
| `else:` | **"If cache was empty"** (Cache Miss). |
| `movie = get_object_or_404(Movie, id=movie_id)` | "Fetch from DB, 404 if missing." |
| `movie_data = {...}` | "Build dict." **Why dict, not `Movie` object?** Django objects can't be cached directly. |
| `cache.set(cache_key, movie_data, timeout=MOVIE_CACHE_TTL)` | **"Store in cache."** |
| `source = "database"` | "Mark: from DB." |
| `return render(...)` | "Render template with data." |

**View `movie_edit` (Invalidation):**
| Line | Meaning |
|------|---------|
| `if request.method == "POST":` | "Form submitted." |
| `movie.title = request.POST.get("title", movie.title)` | "New title, or existing." |
| `movie.save()` | "Save to DB." |
| **`cache.delete(_movie_key(movie.id))`** | **"Clear this movie's cache."** Cache Invalidation. |
| `return redirect("movie_detail", movie_id=movie.id)` | "Redirect to detail." |
| `return render(...)` | "On GET, render form." |

**View `show_detail` (short TTL):**
| Line | Meaning |
|------|---------|
| `cache_key = _seat_key(show_id)` | "Seat cache key." |
| `cached = cache.get(cache_key)` | "Read from cache." |
| `else:` | "If not in cache..." |
| `show = get_object_or_404(Show, id=show_id)` | "Fetch from DB." |
| `"movie_title": show.movie.title` | "Movie title via ForeignKey." |
| `"show_time": show.show_time.isoformat()` | **"Show time as ISO string."** For caching, must be a string. |
| `cache.set(cache_key, show_data, timeout=SEAT_CACHE_TTL)` | **"Store in cache with 30s TTL."** |
| `return render(...)` | "Render template." |

**View `cache_stats`:**
| Line | Meaning |
|------|---------|
| `import redis` | "Import raw `redis` for direct inspection." |
| `r = redis.Redis(...)` | "Direct Redis connection (DB 2)." |
| `info = r.info("memory")` | **"Memory info."** Returns a dict with `used_memory`, `maxmemory`, `maxmemory_policy`, etc. |
| `config = r.config_get("maxmemory*")` | **"`maxmemory*` config."** Wildcard. |
| `"used_memory_human": info.get("used_memory_human")` | "Used memory, human-readable (e.g., `810.84K`)." |
| `"maxmemory_human": info.get("maxmemory_human")` | "Memory ceiling, human-readable (e.g., `100.00M`)." |
| `"policy": config.get("maxmemory-policy")` | "Eviction policy (e.g., `allkeys-lru`)." |
| `stats["movie_keys"] = r.keys("cinema:1:movie:*")` | **"Movie keys."** `keys(pattern)` returns all matching keys. |
| `stats["seat_keys"] = r.keys("cinema:1:show:*")` | "Seat keys." |
| `except Exception as e:` | "On error (e.g., Redis off)." |

### `cinema/urls.py` — line by line

| Line | Meaning |
|------|---------|
| `path("", views.movie_list, name="movie_list")` | "`/cinema/` → list." |
| `path("movies/<int:movie_id>/", views.movie_detail, name="movie_detail")` | "`/cinema/movies/<id>/` → detail." |
| `path("movies/<int:movie_id>/edit/", views.movie_edit, name="movie_edit")` | "`/cinema/movies/<id>/edit/` → edit." |
| `path("shows/<int:show_id>/", views.show_detail, name="show_detail")` | "`/cinema/shows/<id>/` → seat view." |
| `path("cache/stats/", views.cache_stats, name="cache_stats")` | "`/cinema/cache/stats/` → stats." |

### `cinema/listeners.py` — line by line

| Line | Meaning |
|------|---------|
| `import threading` | "Threading tool." |
| `import redis` | "Redis client." |
| `from django.conf import settings` | "Access `settings.py`." |
| `def start_expiry_listener():` | **"Main listener function."** |
| `r = redis.Redis.from_url(settings.CACHES["default"]["LOCATION"])` | **"Connect via URL."** `settings.CACHES["default"]["LOCATION"]` = `"redis://127.0.0.1:6379/2"`. `from_url` parses it. |
| `pubsub = r.pubsub()` | **"Create a Pub/Sub."** |
| `pubsub.subscribe("__keyevent@2__:expired")` | **"Subscribe to `__keyevent@2__:expired`."** `@2` = DB 2, `expired` = expiry event. |
| `print("[LISTENER] Started...")` | "Start message." |
| `for message in pubsub.listen():` | **"Listen for messages."** `listen` is an infinite generator. Blocking — waits until a message. |
| `if message["type"] != "message":` | "Skip subscribe/confirm messages." Only `type == "message"` is a real message. |
| `continue` | "Next message." |
| `key = message["data"].decode("utf-8")` | **"Convert key from bytes to string."** Redis returns bytes. |
| `if key.startswith("cinema:"):` | **"Only `cinema:` keys."** Ignore other apps' keys. |
| `print(f"[LISTENER] Cache key expired: {key}")` | "Print." |
| `def start_in_thread():` | "Helper to start listener in a separate thread." |
| `t = threading.Thread(target=start_expiry_listener, daemon=True)` | **"Create a thread."** `target` = function to run. `daemon=True` = "die when main program dies". |
| `t.start()` | "Start." |

**Why `threading`?** Because `pubsub.listen()` is **blocking**. If run in the main thread, Django won't start. With `threading`, it runs in the background.

**Why `daemon=True`?** Without it, when Django stops, this thread stays alive and the program doesn't exit.

### `cinema/management/commands/seed_movies.py` — line by line

| Line | Meaning |
|------|---------|
| `from datetime import timedelta` | "Time-delta tool." |
| `from django.core.management.base import BaseCommand` | "`BaseCommand`." |
| `from django.utils import timezone` | **"Timezone-aware now."** `timezone.now()` = aware datetime. |
| `from cinema.models import Movie, Show` | "Two models." |
| `class Command(BaseCommand):` | "Command class (fixed name)." |
| `def handle(self, *args, **options):` | **"Main method."** Django calls it. |
| `if Movie.objects.count() > 0:` | "If movies exist..." |
| `self.stdout.write(self.style.WARNING(...))` | "...print yellow warning." |
| `return` | "Exit." |
| `movies_data = [...]` | "List of 5 movies." Each item is a tuple. |
| `base_time = timezone.now() + timedelta(days=1)` | **"Tomorrow, same time."** `timezone.now()` = aware. |
| `for i, (title, genre, duration, desc) in enumerate(movies_data, start=1):` | **"Loop with index."** `enumerate(..., start=1)` = "with index from 1". Tuple unpacking. |
| `movie = Movie.objects.create(...)` | "Create movie." |
| `for j in range(3):` | "3 times." |
| `Show.objects.create(...)` | "Create show." |
| `show_time = base_time + timedelta(hours=j * 3)` | **"Show time: base + j×3 hours."** `j=0` → base, `j=1` → base+3h, `j=2` → base+6h. |
| `total_seats=100, available_seats=100` | "100 seats, all empty." |
| `self.stdout.write(self.style.SUCCESS(...))` | "Green success message." |

**Important:** `timezone.now()` instead of `datetime.now()` — Django with `USE_TZ = True` expects **aware datetime**. `datetime.now()` is **naive** and gives a warning.

### Templates (5 files)

**`movie_list.html`:**
| Line | Meaning |
|------|---------|
| `<h1>🎬 Now Showing</h1>` | "Large heading." |
| `{% for movie in movies %}` | "Loop movies." |
| `<a href="{% url 'movie_detail' movie.id %}">{{ movie.title }}</a>` | "Link to detail via URL name." |
| `<span class="badge">{{ movie.genre }}</span>` | "Genre badge." |
| `{% empty %}` | "If list empty." |
| `{% endfor %}` | "End loop." |

**`movie_detail.html`:**
| Line | Meaning |
|------|---------|
| `{% if source == "cache" %}` | "If from cache..." |
| `<div class="source cache">` | "...green box." |
| `⚡ Served from cache` | "Text." |
| `{% else %}` | "Otherwise..." |
| `<div class="source database">` | "...yellow box." |
| `🐢 Served from database` | "Text." |
| `{% endif %}` | "End if." |
| `<div class="body">{{ movie.description }}</div>` | "Description." |
| `<a href="{% url 'movie_edit' movie.id %}">✏️ Edit this movie</a>` | "Edit link." |

**`movie_edit.html`:**
| Line | Meaning |
|------|---------|
| `<form method="post">` | "POST form." |
| `{% csrf_token %}` | **"CSRF token."** Without it, Django rejects POST. |
| `<input type="text" name="title" value="{{ movie.title }}" required>` | "Title input with initial value." |
| `<textarea name="description" rows="6" required>{{ movie.description }}</textarea>` | "Multi-line text." |

**`show_detail.html`:**
| Line | Meaning |
|------|---------|
| `<h1>{{ show.movie_title }}</h1>` | "Movie title." |
| `<strong>Available seats:</strong> {{ show.available_seats }} / {{ show.total_seats }}` | **"Available seats: X / Y."** |

**`cache_stats.html`:**
| Line | Meaning |
|------|---------|
| `<pre>{{ stats.memory }}</pre>` | **"Show memory info."** `<pre>` = preformatted. |
| `<pre>{{ stats.movie_keys }}</pre>` | "Movie keys." |
| `<pre>{{ stats.seat_keys }}</pre>` | "Seat keys." |

---

## 🚀 Part 7: Running and Testing

(Same 6 tests as in the Persian version.)

---

## ✅ Part 8: Success Checklist

- [ ] `memurai-cli ping` → `PONG`
- [ ] `notify-keyspace-events` set to `Ex`
- [ ] `maxmemory` set to `100mb`
- [ ] `maxmemory-policy` set to `allkeys-lru`
- [ ] `@cache_page` on list works
- [ ] Cache-Aside on detail works
- [ ] Invalidation after Edit works
- [ ] Seat TTL 30s
- [ ] Keyspace Notifications (`[LISTENER]` message)
- [ ] Memory Management (`maxmemory: 100M`, `policy: allkeys-lru`)

---

## 🧪 Part 9: Troubleshooting

### Issue 1: `You don't have permission to access that port`

**Cause:** Windows reserved port 8000 (Hyper-V or Docker).

**Fix:** use another port:

```powershell
python manage.py runserver 8081
```

### Issue 2: `[LISTENER]` printed twice

**Cause:** Django's `StatReloader` runs two processes (watcher + child). Both call `ready()`.

**Fix:** in production (with `gunicorn` or `uwsgi`) this isn't an issue. For dev, you can check `sys.argv` and skip starting the listener in the child process. (Will show in later projects.)

### Issue 3: `RuntimeWarning: naive datetime`

**Cause:** `datetime.now()` instead of `timezone.now()`.

**Fix:** `from django.utils import timezone` and `timezone.now()`.

### Issue 4: `[LISTENER]` prints nothing

**Cause:** `notify-keyspace-events` not enabled.

**Fix:** `memurai-cli config set notify-keyspace-events Ex` and restart Memurai.

---

## 🧠 Part 10: Summary and Key Concepts

1. **TTL** = time data lives in cache. Like milk in the fridge.
2. **Appropriate TTL** = shorter than "the time the user notices staleness".
3. **Three invalidation strategies:** short TTL, explicit delete, versioning.
4. **Cache-Aside** = check cache → if miss, read from DB + cache. Standard pattern.
5. **`if cached is not None`** better than `if cached` (handles 0 and False correctly).
6. **Keyspace Notifications** = Redis tells you "key X expired".
7. **`notify-keyspace-events Ex`** = publish `expired` events.
8. **`__keyevent@2__:expired`** = Pub/Sub channel for expiry in DB 2.
9. **Memory Management** = `maxmemory` (ceiling) + `maxmemory-policy` (eviction).
10. **`allkeys-lru`** = evict least-recently-used. Suitable for cache.
11. **`noeviction`** = error out, no eviction. Suitable for DB.
12. **`timezone.now()`** better than `datetime.now()` in Django (aware vs naive).

---

## ⚠️ Part 11: Security Note

| Setting | Current (dev) | Production requirement |
|---------|---------------|------------------------|
| `SECRET_KEY` | Django default | Random secret in `.env` |
| `DEBUG` | `True` | `False` |
| Redis auth | None | Password + `bind 127.0.0.1` |
| Keyspace Notifications | All keys | Filtered |
| Session in Redis | No auth | Redis auth + HTTPS |

**Covered in Lessons 28–32 (Deployment).**

---

## ⏭ Part 12: Next Lesson

**Lesson 15 — Cache Stampede, Distributed Locks, and Lua Scripting**

File: `en/15-cache-stampede-locks-lua/README.md`

**Before next lesson:** rebuild `projects/14-movie-booking-cache` from scratch and type the code yourself.
