[🇮🇷 فارسی](/projects/22-rate-limiting-locks-ad-serving/README.fa.md)

# Project 22 — Rate Limiting + Locks + Ad Serving

## 🎯 Purpose

A **SaaS Ad Tech** mini-project that implements a real ad-serving platform:

- **6 ad types**: Banner, Pre-roll video, Mid-roll video, Audio, Interstitial, Native
- **Real HTML5 players** — not fake buttons. Ads interrupt content naturally.
- **Rate Limiting** — sliding window per IP (Lua + Sorted Set)
- **Frequency Capping** — max N times per user per ad
- **Distributed Locks** — atomic "serve once" (SET NX EX + Lua)
- **Admin Dashboard** — 6 stat cards + 3 Chart.js charts + per-ad table
- **Celery Beat** — hourly aggregation + daily cleanup

**Every ad impression goes through:** `eligibility → lock → frequency → budget → serve`.

---

## 📚 Related Lesson

- 🇬🇧 [**Lesson 22 — Rate Limiting + Locks + Ad Serving**](/en/22-rate-limiting-locks-ad-serving/README.md)
- 🇮🇷 [<span dir='rtl'>درس ۲۲ — <span dir='ltr'>Rate Limiting</span> + <span dir='ltr'>Locks</span> + <span dir='ltr'>Ad Serving</span></span>](/fa/22-rate-limiting-locks-ad-serving/README.md)

---

## 🧠 Why This Project?

### Everyday Story

Imagine you run an ad-supported website. If a user sees the same ad 50 times an hour, they stop clicking. Google's ad network sends warnings. So you need:

- **Rate Limiting** — max 60 requests per minute per IP, otherwise 429
- **Frequency Capping** — same user, same ad, max 3/hour
- **Budget cap** — once an advertiser spends $1000, their ads stop
- **Distributed Lock** — 2 workers at the same time → only one serves
- **Stats** — dashboards showing CTR, revenue, remaining budget

Without these, your ad platform is broken.

### Job Market Use

Every ad tech / SaaS platform needs this:

- **Ad Tech** — Google Ads, Meta Ads, programmatic
- **E-commerce** — Sponsored products, deal banners
- **Media** — YouTube pre-roll/mid-roll, Spotify audio ads
- **Mobile Apps** — Interstitial ads, rewarded videos
- **News/Blog** — Native ads, sidebar banners

**All share one pattern:** "request → rate check → frequency check → lock → budget check → serve".

---

## 🛠️ What Do We Build?

### Domain Models (`ads/models.py`)

1. **`Ad`** — campaign: title, ad_type, placement, budget, caps, media
2. **`AdImpression`** — every served ad: user, IP, cost, clicked, skipped, completed
3. **`DailyAdStat`** — aggregated daily stats (populated by Beat)

### Redis Services (`ads/services/`)

- **`redis_client.py`** — shared connection (DB 3)
- **`rate_limiter.py`** — Lua sliding window (Sorted Set)
- **`lock.py`** — SET NX EX + Lua release
- **`frequency_capper.py`** — INCR + EXPIRE per user per ad
- **`ad_selector.py`** — atomic serve (lock → frequency → budget → impression)

### Celery Tasks (`ads/tasks.py`)

1. **`record_click`** — async click tracking
2. **`aggregate_daily_stats`** — Beat hourly: yesterday's stats → DailyAdStat
3. **`cleanup_old_impressions`** — Beat daily: delete >90 days

### UI (raw HTML/CSS + vanilla JS)

- **`home.html`** — 3 ad slots (top/mid/bottom)
- **`blog.html`** — 4 ad slots (top/native/sidebar/footer)
- **`video.html`** — real HTML5 video player with pre-roll + mid-roll
- **`audio.html`** — real HTML5 audio player with mid-roll
- **`app_simulator.html`** — locked app; unlock via ad or premium
- **`dashboard.html`** — 6 cards + 3 Chart.js charts + per-ad table

---

## 📁 Project Structure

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

---

## 🧰 Prerequisites

- **Python 3.10+**
- **Django 5.2.8+**
- **Redis (Memurai) on localhost:6379**

```powershell
memurai-cli ping
# PONG
```

---

## 📦 Packages

| Package | Purpose |
|---------|---------|
| `Django>=5.2.8,<5.3` | Web framework |
| `celery==5.4.0` | Task queue |
| `redis>=6.1.0` | Redis client |
| `packaging==24.2` | Version compare (Celery dep) |

---

## 🚀 How to Run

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

### Terminal 2 — Worker (⚠️ Windows: `--pool=solo`)

```powershell
celery -A config worker -l info -Q ads,default --pool=solo
```

### Terminal 3 — Beat

```powershell
celery -A config beat -l info
```

---

## 🧪 Testing

### Test 1 — Home (3 different banners)

1. Go to `/`
2. **Expect:** 3 different banners in 3 slots:
   - top: Summer Sale Banner or Black Friday Banner
   - mid: Home Mid Banner
   - bottom: Home Bottom Banner

### Test 2 — Blog (4 different ads)

1. Go to `/blog/`
2. **Expect:** 4 ads in 4 positions:
   - top: Blog Top Banner
   - mid: Native Blog Recommendation
   - sidebar: Blog Sidebar Ad
   - footer: Blog Footer Banner

### Test 3 — Video (real pre-roll + mid-roll)

1. Go to `/video/`
2. Press **Play**
3. **Expect:**
   - real **pre-roll** plays
   - Skip button appears after 5s
   - real **main video** starts
   - at 10s → pause → real **mid-roll**
   - video resumes

> ⚠️ **Important:** Default video ad URLs use Google's bucket (`commondatastorage.googleapis.com`). If blocked in your network, the ad falls back to text-only (no video). Fix in Troubleshooting.

### Test 4 — Audio (real mid-roll)

1. Go to `/audio/`
2. Press **Play**
3. **Expect:**
   - SoundHelix podcast plays
   - at 20s → **mutes**
   - real **audio ad** (SoundHelix-Song-2) plays with sound
   - podcast resumes from same point

### Test 5 — App (locked until ad or premium)

1. Go to `/app/`
2. **Expect:** blurred screen + "App Locked" modal with 2 buttons
3. **Watch Ad** → real video ad → Skip after 5s → app unlocked
4. Or **Subscribe Premium** → reload → no modal + `Premium ✓` badge

### Test 6 — Frequency Capping

1. Refresh `/` five times
2. **Expect:** after 5 impressions, banners stop showing (`No ad available`)

### Test 7 — Rate Limiting (429)

1. Open F12 → Network → Fetch/XHR
2. 61 requests to `/api/ads/serve/<placement>/` within 1 minute
3. **Expect:** 61st request → **429 Too Many Requests**

### Test 8 — Dashboard

1. Log in as staff
2. Go to `/dashboard/`
3. **Expect:**
   - 6 stat cards: Impressions / Clicks / CTR / Revenue / Skips / Completions
   - 3 Chart.js charts (last 7 days)
   - per-ad table with remaining budget

### Test 9 — Click tracking

1. Click any ad
2. Go to `/admin/ads/adimpression/`
3. **Expect:** row with `clicked=True`

### Test 10 — Beat aggregation

1. Wait for the hourly Beat task (or run manually):
   ```powershell
   python manage.py shell -c "from ads.tasks import aggregate_daily_stats; aggregate_daily_stats()"
   ```
2. **Expect:** `Aggregated N ads for YYYY-MM-DD` + new rows in `DailyAdStat`

---

## ✅ Success Checklist

- [ ] `memurai-cli ping` → `PONG`
- [ ] `python manage.py migrate` without errors
- [ ] `seed_ads` → 12 ads
- [ ] Worker with `--pool=solo`
- [ ] Test 1: 3 home banners
- [ ] Test 2: 4 blog ads
- [ ] Test 3: video pre-roll + mid-roll
- [ ] Test 4: audio mid-roll
- [ ] Test 5: app lock → ad → unlock
- [ ] Test 6: frequency cap after 5
- [ ] Test 7: 429 after 60 requests
- [ ] Test 8: dashboard with 6 cards + 3 charts
- [ ] Test 9: click recorded in admin
- [ ] Test 10: Beat aggregation

---

## 🧠 Key Concepts

1. **Sliding Window Rate Limiting** — Lua + Sorted Set. Atomic sliding window. More precise than Fixed Window.
2. **Distributed Lock** — SET NX EX + Lua release. Only the owner releases.
3. **Frequency Capping** — INCR + EXPIRE per user/ad.
4. **Atomic budget reservation** — `F()` expression in UPDATE.
5. **Celery Beat** — hourly aggregation + daily cleanup.
6. **Chart.js** — live stats visualization.
7. **Staff-only dashboard** — `@staff_member_required`.
8. **Real HTML5 players** — `<video>` and `<audio>` events.
9. **Pre-roll / Mid-roll** — content timeline vs ad timeline.
10. **Premium unlock** — session-based subscription.
11. **Media URL fallback** — external URL or uploaded file.
12. **Lua in Redis** — atomic multi-step logic.

---

## ⚠️ Security

| Setting | Current (dev) | Production requirement |
|---------|---------------|------------------------|
| `SECRET_KEY` | Hardcoded | Random secret in `.env` |
| `DEBUG` | `True` | `False` |
| Redis auth | None | Password + `bind 127.0.0.1` |
| Rate limit store | Redis | Same, or Cloudflare |
| Ad serving | SQLite + Redis | Postgres + Redis Cluster |
| Dashboard access | `staff_member_required` | + audit log |
| Video URLs | local / CDN | CDN with Signed URLs |

---

## 🔧 Troubleshooting — Video ad doesn't play

If `pre-roll` or `mid-roll` shows as text-only (not video), the Google URL is blocked in your network. **Two fixes:**

### Fix 1 — Local video (recommended)

**Step 1:** Download a short video (< 5MB):

```text
http://clips.vorwaerts-gmbh.de/big_buck_bunny.mp4
```

**Step 2:** Place it at:

```text
media/videos/sample.mp4
```

**Step 3:** In `ads/management/commands/seed_ads.py`, for video ads:

```python
"media_url": "/media/videos/sample.mp4",
```

**Step 4:** Re-seed:

```powershell
python manage.py seed_ads
```

### Fix 2 — Alternative CDN

If you don't want to download, replace the video ad `media_url` with another CDN:

```text
https://media.w3.org/2010/05/sintel/trailer.mp4
```

---

## ⏭ Next Lesson

**Lesson 23 — Multi-vendor E-commerce Platform**

File: `en/23-multi-vendor-ecommerce/README.md`
