[🇮🇷 فارسی](/projects/20-video-transcode-chunked-upload/README.fa.md)

# Project 20 — Video Transcode Pipeline + Chunked Upload

## 🎯 Purpose

A **video sharing platform** mini-project with:

- **Chunked upload** — large videos are uploaded in pieces (5MB chunks) so the request never times out and the user can resume if interrupted.
- **Parallel transcoding** — after upload, FFmpeg produces 3 quality variants (1080p / 720p / 480p) **in parallel** via a Celery **Chord**.
- **Live progress** — the browser shows upload progress, then transcode progress, then "published" — all via polling.
- **Resume capability** — every chunk is stored idempotently (`unique_together(video, chunk_index)`), so re-uploading a chunk is safe.

**Every `Video` moves through**: `uploading` → `transcoding` → `published`.

---

## 📚 Related Lesson

This project accompanies the lesson below. **Read it before starting:**

- 🇬🇧 [**Lesson 20 — Video Transcode + Chunked Upload**](/en/20-video-transcode-chunked-upload/README.md)

Persian version:

- 🇮🇷 [<span dir='rtl'>درس ۲۰ — صف ترنسکد ویدئو + Chunked Upload</span>](/fa/20-video-transcode-chunked-upload/README.md)

> ⚠️ The lesson explains **why** a video pipeline needs Celery and Redis (Chunked Upload, Chord, Distributed Lock, Idempotency, Live Progress). This README explains **how to build and run** the project.

---

## 🧠 Why This Project?

### Everyday Story

Imagine a **video sharing platform** (like Aparat, YouTube, or a local video platform):

- A user uploads a 500MB video
- The request **times out** if you send it in one piece
- Even after upload, the video must be **transcoded** into multiple qualities (1080p / 720p / 480p)
- Each transcode takes 1–5 minutes (FFmpeg is CPU-bound)
- The user wants to see progress

### Job-Market Use

Any platform that handles **large file uploads + processing** uses this pattern:

- **Video sharing platforms** — Aparat, YouTube, Vimeo
- **Online learning platforms** — lesson videos
- **Screen recording tools** — Zoom-like
- **Podcast platforms** — audio transcode (same pattern)
- **CMS / DAM** — media management

**All share one pattern:** "chunked upload → parallel transcode → live progress → publish".

---

## 🛠️ What Do We Build?

### Domain Models (`videos/models.py`)
1. **`Video`** — title, description, owner, status (`uploading` / `transcoding` / `published` / `failed`), file_size, chunk_size, total_chunks, original_file
2. **`VideoChunk`** — one uploaded piece (`unique_together(video, chunk_index)`)
3. **`VideoQuality`** — one transcoded quality (1080p / 720p / 480p, status: `pending` / `processing` / `ready` / `failed`)

### Celery Tasks (`videos/tasks.py`)
1. **`finalize_upload`** — atomic transition from `uploading` → `transcoding`, combines chunks into `original_file`, then dispatches `transcode_video`
2. **`transcode_video`** — Chord: fan-out to all qualities, then `finalize_transcode` callback
3. **`transcode_quality`** — transcode one quality with FFmpeg (idempotent, locked, retries)
4. **`finalize_transcode`** — Chord callback: mark video `published`, release lock

### Redis Services (`videos/services/`)
- **`redis_client.py`** — shared Redis client
- **`lock.py`** — `SET NX EX` per video — prevents double-transcode
- **`progress.py`** — Redis Hash for transcode progress (`transcoded` / `total` / `status`)

### FFmpeg Wrapper (`videos/services/ffmpeg_runner.py`)
- Uses **`imageio-ffmpeg`** — bundled FFmpeg binary, no manual install
- H.264 (`libx264`) + AAC
- `-preset ultrafast` — 3–5× faster than `veryfast` (for dev speed)

### API Endpoints (`videos/api.py`)
- **`POST /api/init/`** — start an upload session (returns `video_id`, `chunk_size`, `total_chunks`)
- **`POST /api/<video_id>/chunk/`** — receive one chunk (idempotent)
- **`GET /api/<video_id>/status/`** — polling endpoint (upload + transcode progress)

### UI (raw HTML/CSS + vanilla JS)
- **`upload.html`** — form + `fetch()` loop that slices the file and sends each chunk
- **`dashboard.html`** — list of user's videos with status badges
- **`video_detail.html`** — original + quality downloads

---

## 📁 Project Structure

```
20-video-transcode-chunked-upload/
├── config/
│   ├── __init__.py
│   ├── celery.py
│   ├── settings.py
│   └── urls.py
└── videos/
    ├── models.py
    ├── admin.py
    ├── tasks.py
    ├── signals.py
    ├── apps.py
    ├── views.py
    ├── api.py
    ├── urls.py
    ├── services/
    │   ├── redis_client.py
    │   ├── lock.py
    │   ├── progress.py
    │   └── ffmpeg_runner.py
    ├── management/commands/
    │   └── create_test_video.py
    ├── templates/videos/
    │   ├── base.html
    │   ├── dashboard.html
    │   ├── upload.html
    │   └── video_detail.html
    ├── templates/registration/
    │   └── login.html
    └── static/videos/
        └── videos.css
```

---

## 🧰 Prerequisites

- **Python 3.10+**
- **Django 5.2.8+** (5.0.x breaks with Python 3.14)
- **Redis (Memurai) running on localhost:6379**
- **`imageio-ffmpeg`** — installs a bundled FFmpeg binary automatically (no manual FFmpeg install needed)

```bash
memurai-cli ping
# Expect: PONG
```

---

## 🚀 How to Run

### Terminal 1 — Setup

```powershell
cd projects/20-video-transcode-chunked-upload
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py makemigrations videos
python manage.py migrate
python manage.py createsuperuser
```

Generate a test video:

```powershell
# Small (fast pipeline test — 1 chunk)
python manage.py create_test_video --duration 5 --size 640x360 --bitrate 500k

# Bigger (real chunked upload — 2+ chunks)
python manage.py create_test_video --duration 5 --size 1280x720 --bitrate 1500k
```

### Terminal 2 — Django

```powershell
python manage.py runserver
```

### Terminal 3 — Worker (⚠️ Windows: `--pool=threads`)

```powershell
celery -A config worker -l info -Q uploads,transcoding,default --pool=threads --concurrency=3
```

> **Why `--pool=threads`?** Each `transcode_quality` task calls `subprocess.run(ffmpeg)`. Python releases the GIL during `subprocess`, so **threads really run in parallel** — 3 qualities transcode concurrently instead of sequentially. **`--pool=solo` works too, but then all 3 qualities run one after another (~3× slower).**

---

## 🧪 Testing

### Test 1 — Upload a small video

1. Log in at `http://127.0.0.1:8000/accounts/login/`
2. Go to `/upload/`
3. Fill the form, pick `test_video.mp4`
4. Click **Upload**

**Expected:**
- Upload progress bar fills: `0% → 100%`
- Then transcode progress bar: `0/3 → 3/3`
- Then "Done! Published."
- The "View video" button appears

### Test 2 — Check the pipeline in Worker

**Expected in the Worker terminal:**
```
Task videos.tasks.finalize_upload[...] succeeded: 'Video 1 finalized'
Task videos.tasks.transcode_video[...] succeeded: 'Dispatched 3 qualities for 1'
Task videos.tasks.transcode_quality[...] succeeded: 'Transcoded 1 to 1080p'
Task videos.tasks.transcode_quality[...] succeeded: 'Transcoded 1 to 720p'
Task videos.tasks.transcode_quality[...] succeeded: 'Transcoded 1 to 480p'
Task videos.tasks.finalize_transcode[...] succeeded: 'Video 1 published'
```

### Test 3 — Check the filesystem

After upload completes:

- `media/videos/originals/video_1.mp4` — the combined original ✅
- `media/videos/qualities/video_1_1080p.mp4`, `video_1_720p.mp4`, `video_1_480p.mp4` — the 3 transcoded variants ✅
- `media/videos/chunks/` — **empty** (chunks cleaned up after combine) ✅

### Test 4 — Check the admin

- `/admin/videos/video/` → status `published`
- `/admin/videos/videoquality/` → 3 rows with status `ready`

### Test 5 — Verify chunked upload actually happened

If you used the bigger file (`--bitrate 1500k` → ~0.67MB):

- During upload, the browser sends **2 chunks** (because `VIDEO_CHUNK_SIZE = 512KB`)
- Check `media/videos/chunks/` **during** upload (before `finalize_upload`): should have 2 files
- After `finalize_upload`: chunks folder is **empty**

### Test 6 — Idempotency

Re-upload the same chunk (e.g. via browser refresh during upload):

- `VideoChunk.objects.get_or_create(video=video, chunk_index=index)` → only one row
- No duplicate chunk file

---

## ⚠️ Important Notes

### 1. Windows: Worker needs `--pool=threads` for parallel transcoding

Celery's default `prefork` doesn't work on Windows. Two options:

- **`--pool=threads --concurrency=3`** — **parallel** (all 3 qualities transcode at once) ✅ recommended
- **`--pool=solo`** — sequential (each quality one after another, ~3× slower)

For production on Linux, `prefork` works natively — no flags needed.

### 2. Why transcode is slow (expected, not a bug)

FFmpeg is **CPU-bound**. On a dev machine:

- 5-second 720p video → 30–180 seconds per quality
- 3 qualities in parallel on a laptop → 2–3 minutes total

This is **normal**. Production uses dedicated transcode servers (GPU or multi-core).

### 3. `-preset ultrafast` vs `-preset veryfast`

- **`veryfast`** — good quality, slower
- **`ultrafast`** — lower quality (larger files, faster encode), **3–5× faster**

In dev, `ultrafast` is fine. In production, use `veryfast` or `medium` for better file size / quality tradeoff.

### 4. Django 5.0.x + Python 3.14 = admin crash

`Django < 5.2.8` crashes on `Python 3.14` (`AttributeError: 'super' object has no attribute 'dicts'`). Upgrade to `>=5.2.8`.

### 5. DB is the source of truth, not Redis

- **Chunk idempotency** relies on `unique_together(video, chunk_index)` in the DB, **not** a Redis check
- **Quality idempotency** relies on `unique_together(video, quality_label)`
- Redis is used only for **locks** and **progress**

### 6. `finalize_upload` atomic transition

```python
updated = Video.objects.filter(
    pk=video_id, status=Video.Status.UPLOADING
).update(status=Video.Status.TRANSCODING)
if not updated:
    return f"Video {video_id} not in uploading state"
```

**Why?** If two workers call `finalize_upload` at the same time (e.g. duplicate request from client), only the **first** one wins the atomic UPDATE. The second returns early. **No double-transcode.**

### 7. Chunk cleanup via signal

When `finalize_upload` calls `chunks.delete()`, the `post_delete` signal deletes each chunk file from disk. **Without the signal, chunk files would linger forever.**

---

## ✅ Success Checklist

- [ ] `memurai-cli ping` → `PONG`
- [ ] `python manage.py migrate` without errors
- [ ] `create_test_video` creates a video file
- [ ] Worker runs with `--pool=threads --concurrency=3` (Windows)
- [ ] Test 1: Upload from `/upload/` → progress bars fill
- [ ] Test 2: Worker logs: `finalize_upload` → `transcode_video` → 3× `transcode_quality` → `finalize_transcode`
- [ ] Test 3: `media/videos/originals/`, `media/videos/qualities/` populated, `media/videos/chunks/` empty
- [ ] Test 4: Admin: video `published`, 3 qualities `ready`
- [ ] Test 5: Bigger file → 2+ chunks sent by browser
- [ ] Test 6: Idempotency holds on chunk re-upload

---

## 🧠 Key Concepts

1. **Chunked Upload** — split the file client-side, send N requests, combine server-side.
2. **Resume capability** — `unique_together(video, chunk_index)` + `get_or_create` means re-uploading a chunk is safe.
3. **Parallel transcode via Chord** — `chord([transcode_quality.s(vid, q) for q in qualities])(finalize_transcode.s(vid))`.
4. **Atomic state transition** — `Video.objects.filter(pk=..., status=UPLOADING).update(status=TRANSCODING)` — only one worker wins.
5. **Distributed Lock** — `SET NX EX` per video → no double-transcode.
6. **Idempotency** — `unique_together(video, chunk_index)` and `(video, quality_label)`.
7. **Progress in Redis Hash** — `HSET` + `HINCRBY` for transcode counter.
8. **File cleanup via signal** — `post_delete` on `VideoChunk` removes files from disk.
9. **`subprocess` + threads** — `subprocess.run()` releases the GIL, so `--pool=threads` is truly parallel.
10. **`imageio-ffmpeg`** — bundles an FFmpeg binary; zero manual install.
11. **Retry + acks_late** — `autoretry_for=(Exception,)`, `max_retries=2`, `acks_late=True`.
12. **DLQ via signals** — `task_failure` → `videos:dlq` Redis list.

---

## ⚠️ Security

| Setting | Current (dev) | Production requirement |
|---------|---------------|------------------------|
| `SECRET_KEY` | Hard-coded | Random secret in `.env` |
| `DEBUG` | `True` | `False` |
| Redis auth | None | Password + `bind 127.0.0.1` |
| `MEDIA_ROOT` | Local disk | S3 / MinIO / GCS |
| Upload validation | None | MIME type + max size + virus scan |
| Chunk size | 512 KB | 5–10 MB (fewer requests) |
| Transcode preset | `ultrafast` | `veryfast` or `medium` |

**Covered in Lessons 28–32 (Deployment).**

---

## ⏭ Next Lesson

**Lesson 21 — PDF/Excel Report Generation**

File: `en/21-pdf-excel-report-generation/README.md`
