[🇮🇷 فارسی](/projects/18-freelance-radar/README.fa.md)

# Project 18 — Web Scraping Pipeline (Freelance Radar)

## 🎯 Purpose

A **Freelance Radar**: a pipeline that scrapes freelance job posts from
multiple sources, extracts required skills, scores them against each user's
skillset, and shows a personalized dashboard of matched posts.

- **Scraping as a background job** — separate scraping from Django request/response.
- **Deduplication** — never store the same post twice.
- **Fan-out** — one scrape run fans out to per-source tasks, then to
  per-post processing tasks.
- **Matched dashboard** — only relevant posts for each user.

---

## 📚 Related Lesson

This project accompanies the lesson below. **Read it before starting:**

- 🇬🇧 [**Lesson 18 — Web Scraping Pipeline**](/en/18-web-scraping-pipeline/README.md)

Persian version:

- 🇮🇷 [<span dir='rtl'>درس ۱۸ — خط لوله‌ی وب‌اسکرپینگ</span>](/fa/18-web-scraping-pipeline/README.md)

> ⚠️ The lesson explains **why** a scraping pipeline needs Celery and Redis
> (Retry, Idempotency, Canvas, Beat, Rate Limit, Distributed Lock). This
> README explains **how to build and run** the project.

---

## 🧠 Why This Project?

### Everyday Story

Imagine a **freelance platform** (like Upwork, Freelancer, Ponisha). Your
users are freelancers who wake up every morning and search job boards for
projects matching their skills. This takes **hours**.

**Solution:** A system that **automatically** collects new posts from several
sources, matches them with each user's skills, and shows **only relevant**
projects.

### Job-Market Use

Any platform that aggregates external content uses this pattern:

- **Freelance platforms** — collect projects from multiple sources
- **Classifieds** — collect ads from multiple sites
- **Price trackers** — collect prices from multiple stores
- **News aggregators** — collect articles from multiple outlets
- **Job aggregators** — collect offers from LinkedIn, Indeed, etc.

**All share one pattern:** "external sources → normalize → dedup → match → notify".

---

## 🛠️ What Do We Build?

1. **`Skill` model** — Python, Django, React, …
2. **`UserProfile` model** — user skills + minimum score
3. **`Source` model** — mock / remotive / jobicy / rss
4. **`RawPost` model** — scraped post with `(source, external_id)` uniqueness
5. **`Match` model** — `(user, post, score, reasons)`
6. **Scrapers** — `MockScraper`, `RemotiveScraper`, `JobicyScraper`, `GenericRSScraper`
7. **Services** — dedup (Redis Set), rate limit (Lua token bucket), lock
   (SET NX EX), progress (Redis Hash), matcher, skill extractor
8. **Tasks** — `scrape_all_sources` (chord), `scrape_source` (retry + acks_late),
   `process_raw_post`, `match_post_for_all_users`, `finalize_scrape_run`
9. **Signals** — `task_failure` → DLQ in Redis (`radar:dlq`)
10. **Dashboard** — user-facing matches table + redirect button
11. **Admin** — `SourceAdmin` has a **"Run scrape now"** action

---

## 📁 Project Structure

```
18-freelance-radar/
├── config/
│   ├── __init__.py
│   ├── celery.py
│   ├── settings.py
│   └── urls.py
├── accounts/
│   ├── models.py                # Skill, UserProfile
│   ├── admin.py
│   └── migrations/
├── radar/
│   ├── models.py                # Source, RawPost, Match
│   ├── admin.py                 # "Run scrape now" action
│   ├── tasks.py
│   ├── signals.py               # task_failure → DLQ
│   ├── apps.py
│   ├── scrapers/
│   │   ├── base.py
│   │   ├── mock.py
│   │   ├── remotive.py
│   │   ├── jobicy.py
│   │   ├── rss.py
│   │   └── registry.py
│   ├── services/
│   │   ├── redis_client.py
│   │   ├── dedup.py
│   │   ├── lock.py
│   │   ├── rate_limit.py
│   │   ├── progress.py
│   │   ├── skill_extractor.py
│   │   └── matcher.py
│   ├── management/commands/
│   │   ├── seed_skills.py
│   │   └── seed_sources.py
│   ├── templates/radar/
│   │   ├── base.html
│   │   ├── dashboard.html
│   │   └── registration/login.html
│   ├── static/radar/css/radar.css
│   ├── views.py
│   └── urls.py
└── manage.py
```

---

## 🧰 Prerequisites

- **Python 3.10+**
- **Django 5.2.8+** (5.0.x breaks with Python 3.14 — see note below)
- **Redis (Memurai) running on localhost:6379**

```bash
memurai-cli ping
# Expect: PONG
```

---

## 🚀 How to Run (three terminals)

### Terminal 1 — Setup

```bash
cd projects/18-freelance-radar
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_skills
python manage.py seed_sources
python manage.py createsuperuser
```

### Terminal 2 — Django

```bash
python manage.py runserver
```

### Terminal 3 — Worker (⚠️ `--pool=solo` on Windows)

```bash
celery -A config worker -l info -Q scraping,processing,matching,default --pool=solo
```

### Terminal 4 — Beat (optional, every 5 min)

```bash
celery -A config beat -l info
```

---

## 🧪 Testing

### Setup — create a test user

1. Go to `http://127.0.0.1:8000/admin/`
2. **Auth → Users → Add user** → `alice` / `test1234`
3. **Accounts → User profiles → Add** → user=alice, min_score=30,
   skills = `python`, `django`, `celery`, `redis`, `docker`

### Test 1 — Trigger scrape from admin

1. **Radar → Sources** → tick **Mock Feed** → Action → **"Run scrape now"**
2. Wait 10 seconds

**Expected in Worker terminal:**
```
Task radar.tasks.scrape_source[...] succeeded: {'source_id': 1, 'source_slug': 'mock', 'new_posts': 5, 'status': 'ok'}
Task radar.tasks.process_raw_post[...] succeeded: 'Processed post X with N skills'
Task radar.tasks.match_post_for_all_users[...] succeeded: 'Post X matched N new user(s)'
```

**Admin → Raw posts:** 5 posts from `mock`, all `Processed`.
**Admin → Matches:** ~3 matches for `alice`.

### Test 2 — Dashboard

1. Log out → log in as `alice` / `test1234`
2. **Expected:** matches table with score, title, source, budget, skill chips,
   and **Open ↗** button.

### Test 3 — Dedup

1. Admin → **Mock Feed** → **"Run scrape now"** again
2. **Admin → Raw posts:** still **5** (not 10).

**Expected in Worker:**
```
new_posts: 0, status: 'ok'
```
No new `process_raw_post` tasks should fire.

### Test 4 — Beat (optional)

Wait 5 minutes. Beat logs:
```
Scheduler: Sending due task scrape-all-sources-every-5-min
```
Worker runs the full chord. Still **5 posts** (dedup).

---

## ⚠️ Important Notes

### 1. Windows: Worker needs `--pool=solo`

Celery's default `prefork` pool does not work on Windows (Windows only has
`spawn`, not `fork`). You'll see scrambled output and the worker won't shut
down cleanly.

**Fix:** add `--pool=solo` to the worker command. To stop it, use
`Ctrl+Break` or `taskkill /F /IM celery.exe`.

### 2. Django 5.0.x + Python 3.14 = admin crash

Python 3.14 changed `super()` behavior, which breaks Django < 5.2.8:
```
AttributeError: 'super' object has no attribute 'dicts'
```
**Fix:** upgrade Django to `>=5.2.8`.

### 3. DB is the source of truth, not Redis

**Lesson learned the hard way:** do NOT gate writing to the database on a
Redis "seen" check. Redis can go out of sync with the DB (DB reset, partial
loss, backup restore), and you'll silently lose data forever.

**Right pattern:**
```python
post, created = RawPost.objects.get_or_create(
    source=source,
    external_id=sp.external_id,
    defaults={...},
)
```
DB's `unique_together = ("source", "external_id")` is the real idempotency
guarantee. Redis is only used for observability (`mark_seen`) and
optimization (bulk pipeline checks).

### 4. Legal note

Many freelance sites (Upwork, Fiverr, Freelancer, Ponisha, …) **forbid
scraping** in their Terms of Service. In production:

1. Prefer an official API.
2. Otherwise use RSS or sitemap.
3. Always check `robots.txt`.
4. Always rate-limit and send a clear `User-Agent`.

This demo only scrapes **public APIs** (Remotive, Jobicy) and a **Mock**
source.

---

## ✅ Success Checklist

- [ ] `memurai-cli ping` → `PONG`
- [ ] `python manage.py migrate` without errors
- [ ] `seed_skills` → 26 skills
- [ ] `seed_sources` → 3 sources
- [ ] Worker runs with `--pool=solo` (Windows)
- [ ] Test 1: Mock scrape → 5 `new_posts`, 5 `RawPost`s
- [ ] Test 2: `alice` dashboard shows ~3-4 matches
- [ ] Test 3: second scrape → `new_posts: 0` (dedup)
- [ ] Test 4: Beat triggers every 5 min (optional)
- [ ] `radar:dlq` in Redis (if any source failed)

---

## 🧠 Key Concepts

1. **Fan-out via chord** — `scrape_all_sources` fans out to per-source
   tasks, then `finalize_scrape_run` runs after all complete.
2. **Idempotency** — `unique_together = ("source", "external_id")` +
   `get_or_create`. DB is the source of truth.
3. **Retry with backoff** — `autoretry_for=(Exception,)`,
   `max_retries=3`, `retry_backoff=True`.
4. **acks_late** — task is acknowledged **after** completion, so a worker
   crash doesn't lose it.
5. **Priority queues** — `scraping`, `processing`, `matching`, `default`
   are separate; slow scraping never blocks matching.
6. **Per-source lock** — `SET NX EX` (`radar:lock:{slug}`) prevents two
   workers from scraping the same source concurrently.
7. **Rate limit** — Lua token bucket (`radar:rate:{slug}`) limits requests
   per minute.
8. **Progress tracking** — Redis Hash (`radar:progress:{run_id}`) tracks
   `done`/`failed` counters.
9. **DLQ** — `task_failure` signal pushes failures to `radar:dlq`.
10. **Beat** — periodic `scrape_all_sources` every 5 min.

---

## ⚠️ Security

| Setting | Current (dev) | Production requirement |
|---------|---------------|------------------------|
| `SECRET_KEY` | Django default | Random secret in `.env` |
| `DEBUG` | `True` | `False` |
| Redis auth | None | Password + `bind 127.0.0.1` |
| `SCRAPER_USER_AGENT` | Hard-coded | Configurable via env |
| Django version | 5.2.8+ | 5.2.8+ (Python 3.14) |

**Covered in Lessons 28–32 (Deployment).**

---

## ⏭ Next Lesson

**Lesson 19 — Email Campaign Scheduler**

File: `fa/19-email-campaign-scheduler/README.md`
