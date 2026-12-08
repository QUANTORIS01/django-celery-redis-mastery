[🇮🇷 فارسی](/projects/16-image-processing-realtime/README.fa.md)

# Project 16 — Image Processing with Real-time Progress

## 🎯 Purpose

A system that uploads images, processes them in the **background** (with Celery) to create three sizes + a watermark, and shows **live progress** in the browser.

**Why is this important?** Every real site (social network, marketplace, blog) must process images in the background when a user uploads them — not make the user wait 10 seconds.

---

## 🧠 Why This Project?

Up to Lesson 15, we used Celery and Redis in various scenarios. This is the **first mini-project of Chapter 4** and combines three key concepts:

- **Celery** for background processing
- **Redis Hash** for storing progress percentage
- **AJAX Polling** for live display in the browser

**In the job market:** this pattern is used in every platform that has file uploads (product images, avatars, videos, ...).

---

## 📚 Related Lesson

- 🇬🇧 [**Lesson 16 — Image Processing with Real-time Progress**](/en/16-image-processing-realtime/README.md)
- 🇮🇷 [<span dir='rtl'>درس ۱۶ — پردازش تصویر با پیشرفت Real-time</span>](/fa/16-image-processing-realtime/README.md)

---

## 📁 Project Structure

```
16-image-processing-realtime/
├── .venv/
├── requirements.txt
├── manage.py
├── config/
│   ├── __init__.py
│   ├── celery.py
│   ├── settings.py
│   └── urls.py
├── imageproc/
│   ├── __init__.py
│   ├── apps.py
│   ├── models.py
│   ├── forms.py
│   ├── tasks.py
│   ├── views.py
│   ├── urls.py
│   ├── templates/imageproc/
│   │   ├── base.html
│   │   ├── upload.html
│   │   └── progress.html
│   └── static/imageproc/
│       └── style.css
└── media/
    ├── uploads/
    └── processed/
```

---

## 🧰 Prerequisites

- **Python 3.14** (or 3.10+)
- **Redis (Memurai) running on localhost:6379**

```bash
memurai-cli ping
# Expect: PONG
```

### ⚠️ Note about Pillow and Python 3.14

If you use Python 3.14, **Pillow 10.4 will fail**. Use `Pillow>=12.0.0` instead:

```text
Pillow>=12.0.0
```

**Why?** Pillow 10.4 has no prebuilt wheel for Python 3.14, so pip tries to compile from source — which fails on Windows.

---

## 🚀 How to Run

### Terminal 1 — Setup

```bash
cd projects/16-image-processing-realtime
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
```

### Terminal 2 — Django

```bash
python manage.py runserver 8001
```

### Terminal 3 — Worker

```bash
celery -A config worker --loglevel=info --pool=solo
```

---

## 🧪 Testing

1. Go to `http://127.0.0.1:8001/`
2. Choose an image and click **Upload & Process**
3. **Expected:** progress page with a bar 0% → 5% → 15% → 40% → 70% → 90% → 100%
4. In `media/processed/` see three files (`thumbnail_1.jpg`, `medium_1.jpg`, `large_1.jpg`, `watermarked_1.jpg`)

---

## ✅ Success Checklist

- [ ] `memurai-cli ping` → `PONG`
- [ ] Django up on 8001
- [ ] Worker starts and discovers `imageproc.tasks.process_image`
- [ ] Upload image → progress page
- [ ] Progress bar goes 0 to 100
- [ ] Processed files appear in `media/processed/`
- [ ] Worker log shows `succeeded`

---

## 🧠 Key Concepts

1. **Background processing:** user doesn't wait; Celery works in the background
2. **Redis Hash:** stores `percent` and `message` under one key
3. **`hset` and `hgetall`:** write/read all Hash fields
4. **`expire`:** TTL on the progress key (1 hour)
5. **AJAX Polling:** browser asks "how far?" every 500ms
6. **`self.request.id`:** task ID, for the progress key
7. **Pillow:** Python image-processing library
8. **`Image.thumbnail`:** resize preserving aspect ratio
9. **`ImageDraw`:** draw on image (watermark)
10. **`MEDIA_ROOT`:** where uploaded files are stored

---

## ⚠️ Security

| Setting | Current (dev) | Production requirement |
|---------|---------------|------------------------|
| `SECRET_KEY` | Django default | Random secret in `.env` |
| `DEBUG` | `True` | `False` |
| Redis auth | None | Password + `bind 127.0.0.1` |
| File-type validation | None | jpg/png only, max 10MB |

**Covered in Lessons 28–32 (Deployment).**

---

## ⏭ Next Lesson

**Lesson 17 — Multi-channel Notification System (Email + SMS + Push)**

File: `en/17-multichannel-notifications/README.md`
