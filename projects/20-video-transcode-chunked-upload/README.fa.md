<div align='right' dir='rtl'>

[🇬🇧 English](/projects/20-video-transcode-chunked-upload/README.md)

</div>

# پروژه ۲۰ — خط لوله‌ی ترنسکد ویدئو + Chunked Upload

## 🎯 هدف این پروژه

یه مینی‌پروژه‌ی **پلتفرم اشتراک ویدئو** با:

<div align='right' dir='rtl'>

<span dir='rtl'>• **Chunked Upload** — ویدئوهای بزرگ تیکه‌تیکه آپلود می‌شن (۵۱۲KB هر تیکه) تا request timeout نشه و کاربر بتونه resume کنه.</span><br>
<span dir='rtl'>• **ترنسکد موازی** — بعد از آپلود، FFmpeg سه کیفیت (1080p / 720p / 480p) **موازی** با <span dir='ltr'>Celery</span> **Chord** می‌سازه.</span><br>
<span dir='rtl'>• **پیشرفت زنده** — مرورگر پیشرفت آپلود، بعد ترنسکد، بعد «منتشرشده» رو با polling نشون می‌ده.</span><br>
<span dir='rtl'>• **قابلیت Resume** — هر تیکه با <span  dir='ltr'>`unique_together(video, chunk_index)`</span> idempotent ذخیره می‌شه، پس آپلود دوباره‌ی یه تیکه امنه.</span><br>

</div>

**هر `Video` از این مراحل می‌گذره**: <span  dir='ltr'>`uploading`</span> ← <span  dir='ltr'>`transcoding`</span> ← <span  dir='ltr'>`published`</span>.

---

## 📚 درسنامه مرتبط

این پروژه همراه درس زیر است. **قبل از شروع، درس را بخوان:**

<div align='right' dir='rtl'>

<span dir='rtl'>• 🇮🇷 [**درس ۲۰ — صف ترنسکد ویدئو + Chunked Upload**](/fa/20-video-transcode-chunked-upload/README.md)</span><br>

</div>

نسخه انگلیسی:

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>🇬🇧</span> [Lesson 20 — Video Transcode + Chunked Upload](/en/20-video-transcode-chunked-upload/README.md)</span><br>

</div>

> ⚠️ درسنامه توضیح می‌دهد **چرا** یه pipeline ویدئو به Celery و Redis نیاز داره (<span dir='ltr'>Chunked Upload</span>، <span dir='ltr'>Chord، Distributed Lock</span>، <span dir='ltr'>Idempotency</span>، <span dir='ltr'>Live Progress</span>). این README توضیح می‌دهد **چطور پروژه را بسازی و اجرا کنی**.

---

## 🧠 چرا این پروژه؟

### داستان روزمره

تصور کن یه **پلتفرم اشتراک ویدئو** داری (مثل آپارات، یوتیوب، یا یه پلتفرم ویدئوی محلی):

<div align='right' dir='rtl'>

<span dir='rtl'>• کاربر یه ویدئوی ۵۰۰MB آپلود می‌کنه</span><br>
<span dir='rtl'>• اگه یه‌جا بفرستی، request **timeout** می‌شه</span><br>
<span dir='rtl'>• حتی بعد از آپلود، ویدئو باید به **کیفیت‌های مختلف** ترنسکد شه (1080p / 720p / 480p)</span><br>
<span dir='rtl'>• هر ترنسکد ۱-۵ دقیقه طول می‌کشه (<span dir='ltr'>FFmpeg</span> CPU-bound هست)</span><br>
<span dir='rtl'>• کاربر می‌خواد پیشرفت رو ببینه</span><br>

</div>

### این پروژه در بازار کار چه استفاده‌ای داره؟

هر پلتفرمی که **آپلود فایل بزرگ + پردازش** داره، این الگو رو داره:

<div align='right' dir='rtl'>

<span dir='rtl'>• **پلتفرم‌های اشتراک ویدئو** — آپارات، یوتیوب، Vimeo</span><br>
<span dir='rtl'>• **پلتفرم‌های آموزش آنلاین** — ویدئو درس</span><br>
<span dir='rtl'>• **ابزارهای ضبط صفحه** — شبیه Zoom</span><br>
<span dir='rtl'>• **پلتفرم‌های پادکست** — ترنسکد صوتی (همون الگو)</span><br>
<span dir='rtl'>• **CMS / DAM** — مدیریت رسانه</span><br>

</div>

**همه‌شون یه الگو دارن:** «آپلود تیکه‌تیکه ← ترنسکد موازی ← پیشرفت زنده ← انتشار».

---

## 🛠️ چه چیزهایی می‌سازیم؟

### مدل‌های دامنه (`videos/models.py`)

<div align='right' dir='rtl'>

<span dir='rtl'>1. **<span dir='ltr'>`Video`</span>** — <span dir='ltr'>title</span>، <span dir='ltr'>description</span>، <span dir='ltr'>owner</span>، <span dir='ltr'>status</span> (<span dir='ltr'>`uploading`</span> / <span dir='ltr'>`transcoding`</span> / <span dir='ltr'>`published`</span> / <span dir='ltr'>`failed`</span>)، <span dir='ltr'>file_size</span>، <span dir='ltr'>chunk_size</span>، <span dir='ltr'>total_chunks</span>، <span dir='ltr'>original_file</span></span><br>
<span dir='rtl'>2. **<span dir='ltr'>`VideoChunk`</span>** — یه تیکه‌ی آپلود‌شده (<span dir='ltr'>`unique_together(video, chunk_index)`</span>)</span><br>
<span dir='rtl'>3. **<span dir='ltr'>`VideoQuality`</span>** — یه کیفیت ترنسکد‌شده (<span dir='ltr'>1080p</span> / <span dir='ltr'>720p</span> / <span dir='ltr'>480p</span>، <span dir='ltr'>status</span>: <span dir='ltr'>`pending`</span> / <span dir='ltr'>`processing`</span> / <span dir='ltr'>`ready`</span> / <span dir='ltr'>`failed`</span>)</span><br>

</div>

### تسک‌های <span dir='ltr'>Celery</span> (`videos/tasks.py`)

<div align='right' dir='rtl'>

<span dir='rtl'>1. **<span dir='ltr'>`finalize_upload`</span>** — انتقال اتمیک از <span dir='ltr'>`uploading`</span> ← <span dir='ltr'>`transcoding`</span>، ترکیب تیکه‌ها به <span dir='ltr'>`original_file`</span>، بعد <span dir='ltr'>`transcode_video`</span></span><br>
<span dir='rtl'>2. **<span dir='ltr'>`transcode_video`</span>** — <span dir='ltr'>Chord</span>: <span dir='ltr'>fan-out</span> به همه‌ی کیفیت‌ها + <span dir='ltr'>callback</span> <span dir='ltr'>`finalize_transcode`</span></span><br>
<span dir='rtl'>3. **<span dir='ltr'>`transcode_quality`</span>** — ترنسکد یه کیفیت با <span dir='ltr'>FFmpeg</span> (<span dir='ltr'>idempotent</span>، <span dir='ltr'>lock</span>، <span dir='ltr'>retry</span>)</span><br>
<span dir='rtl'>4. **<span dir='ltr'>`finalize_transcode`</span>** — <span dir='ltr'>Chord callback</span>: ویدئو رو <span dir='ltr'>`published`</span> کن، lock رو آزاد کن</span><br>

</div>

### سرویس‌های <span dir='ltr'>Redis</span> (<span dir='ltr'>`videos/services/`</span>)

<div align='right' dir='rtl'>

<span dir='rtl'>• **<span dir='ltr'>`redis_client.py`</span>** — کلاینت مشترک Redis</span><br>
<span dir='rtl'>• **<span dir='ltr'>`lock.py`</span>** — <span dir='ltr'>`SET NX EX`</span> برای هر ویدئو — جلوگیری از double-transcode</span><br>
<span dir='rtl'>• **<span dir='ltr'>`progress.py`</span>** — Redis Hash برای پیشرفت ترنسکد (<span dir='ltr'>`transcoded`</span> / <span dir='ltr'>`total`</span> / <span dir='ltr'>`status`</span>)</span><br>

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'><span dir='ltr'>FFmpeg Wrapper</span> (`videos/services/ffmpeg_runner.py`)</span>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>• از **<span dir='ltr'>`imageio-ffmpeg`</span>** استفاده می‌کنه — FFmpeg باندل‌شده، بدون نصب دستی</span><br>
<span dir='rtl'>• <span dir='ltr'>H.264</span> (<span dir='ltr'>`libx264`</span>) + <span dir='ltr'>AAC</span></span><br>
<span dir='rtl'>• <span dir='ltr'>`-preset ultrafast`</span> — ۳ تا ۵ برابر سریع‌تر از `veryfast` (برای سرعت dev)</span><br>

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'><span dir='ltr'>API Endpoints</span> (`videos/api.py`)</span>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>• **<span dir='ltr'>`POST /api/init/`</span>** — شروع آپلود (برمی‌گردونه <span dir='ltr'>`video_id`</span>، <span dir='ltr'>`chunk_size`</span>، <span dir='ltr'>`total_chunks`</span>)</span><br>
<span dir='rtl'>• **<span dir='ltr'>`POST /api/<video_id>/chunk/`</span>** — دریافت یه تیکه (idempotent)</span><br>
<span dir='rtl'>• **<span dir='ltr'>`GET /api/<video_id>/status/`</span>** — endpoint polling (پیشرفت آپلود + ترنسکد)</span><br>

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'><span dir='ltr'>UI</span> (HTML/CSS خام + JS خام)</span>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>• **<span dir='ltr'>`upload.html`</span>** — فرم + حلقه‌ی <span dir='ltr'>`fetch()`</span> که فایل رو تیکه می‌کنه و هر تیکه رو می‌فرسته</span><br>
<span dir='rtl'>• **<span dir='ltr'>`dashboard.html`</span>** — لیست ویدئوهای کاربر با badge وضعیت</span><br>
<span dir='rtl'>• **<span dir='ltr'>`video_detail.html`</span>** — دانلود original + کیفیت‌ها</span><br>

</div>

---

## 📁 ساختار پروژه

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

## 🧰 پیش‌نیازها

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>**Python 3.10+**</span></span><br>
<span dir='rtl'>• <span dir='ltr'>**Django 5.2.8+**</span> (<span dir='ltr'>5.0.x</span> با Python 3.14 کرش می‌کنه)</span><br>
<span dir='rtl'>• **<span dir='ltr'>Redis</span> (Memurai) در حال اجرا روی localhost:6379**</span><br>
<span dir='rtl'>• **<span dir='ltr'>`imageio-ffmpeg`</span>** — یه FFmpeg باندل‌شده نصب می‌کنه (بدون نیاز به نصب دستی)</span><br>

</div>

```bash
memurai-cli ping
# Expect: PONG
```

---

## 🚀 اجرا

### ترمینال ۱ — راه‌اندازی

```powershell
cd projects/20-video-transcode-chunked-upload
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py makemigrations videos
python manage.py migrate
python manage.py createsuperuser
```

ساخت ویدئوی تست:

```powershell
python manage.py create_test_video --duration 5 --size 640x360 --bitrate 500k   # کوچیک (تست سریع pipeline — ۱ چانک)

python manage.py create_test_video --duration 5 --size 1280x720 --bitrate 1500k  # بزرگ‌تر (chunked upload واقعی — ۲+ چانک)
```

### ترمینال ۲ — Django

```powershell
python manage.py runserver
```

### ترمینال ۳ — <span dir='ltr'>Worker</span> (⚠️ ویندوز: <span dir='ltr'>`--pool=threads`</span>)

```powershell
celery -A config worker -l info -Q uploads,transcoding,default --pool=threads --concurrency=3
```

> **چرا <span dir='ltr'>`--pool=threads`</span>؟** هر <span dir='ltr'>`transcode_quality`</span> یه <span dir='ltr'>`subprocess.run(ffmpeg)`</span> صدا می‌زنه. Python موقع <span dir='ltr'>`subprocess`</span> GIL رو آزاد می‌کنه، پس **threadها واقعاً موازی** اجرا می‌شن — ۳ کیفیت هم‌زمان ترنسکد می‌شن به‌جای ترتیبی. **<span dir='ltr'>`--pool=solo`</span> هم کار می‌کنه، ولی ۳ کیفیت ترتیبی (<span dir='ltr'>~۳</span> برابر کندتر).**

---

## 🧪 تست

### تست ۱ — آپلود ویدئوی کوچیک

<div align='right' dir='rtl'>

<span dir='rtl'>1. لاگین در <span dir='ltr'>`http://127.0.0.1:8000/accounts/login/`</span></span><br>
<span dir='rtl'>2. برو <span dir='ltr'>`/upload/`</span></span><br>
<span dir='rtl'>3. فرم رو پر کن، <span dir='ltr'>`test_video.mp4`</span> رو انتخاب کن</span><br>
<span dir='rtl'>4. **Upload** بزن</span><br>

</div>

**انتظار:**

<div align='right' dir='rtl'>

<span dir='rtl'>• نوار پیشرفت آپلود: <span dir='ltr'>`0% → 100%`</span></span><br>
<span dir='rtl'>• بعد نوار پیشرفت ترنسکد: <span dir='ltr'>`0/3 → 3/3`</span></span><br>
<span dir='rtl'>• بعد «Done! Published.»</span><br>
<span dir='rtl'>• دکمه‌ی «View video» ظاهر می‌شه</span><br>

</div>

### تست ۲ — چک pipeline در Worker

**انتظار در ترمینال Worker:**
```
Task videos.tasks.finalize_upload[...] succeeded: 'Video 1 finalized'
Task videos.tasks.transcode_video[...] succeeded: 'Dispatched 3 qualities for 1'
Task videos.tasks.transcode_quality[...] succeeded: 'Transcoded 1 to 1080p'
Task videos.tasks.transcode_quality[...] succeeded: 'Transcoded 1 to 720p'
Task videos.tasks.transcode_quality[...] succeeded: 'Transcoded 1 to 480p'
Task videos.tasks.finalize_transcode[...] succeeded: 'Video 1 published'
```

### تست ۳ — چک فایل‌سیستم

بعد از اتمام آپلود:

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`media/videos/originals/video_1.mp4`</span> — original ترکیب‌شده ✅</span><br>
<span dir='rtl'>• <span dir='ltr'>`media/videos/qualities/video_1_1080p.mp4`</span>، <span dir='ltr'>`video_1_720p.mp4`</span>، <span dir='ltr'>`video_1_480p.mp4`</span> — ۳ کیفیت ✅</span><br>
<span dir='rtl'>• <span dir='ltr'>`media/videos/chunks/`</span> — **خالی** (تیکه‌ها بعد از ترکیب پاک می‌شن) ✅</span><br>

</div>

### تست ۴ — چک admin

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`/admin/videos/video/`</span> ← status <span dir='ltr'>`published`</span></span><br>
<span dir='rtl'>• <span dir='ltr'>`/admin/videos/videoquality/`</span> ← ۳ ردیف با status <span dir='ltr'>`ready`</span></span><br>

</div>

### تست ۵ — تأیید chunked upload

اگه از فایل بزرگ‌تر (<span dir='ltr'>`--bitrate 1500k`</span> ← <span dir='ltr'>~0.67MB</span>) استفاده کردی:

<div align='right' dir='rtl'>

<span dir='rtl'>• موقع آپلود، مرورگر **۲ تیکه** می‌فرسته (چون <span dir='ltr'>`VIDEO_CHUNK_SIZE = 512KB`</span>)</span><br>
<span dir='rtl'>• چک کن <span dir='ltr'>`media/videos/chunks/`</span> **حین** آپلود (قبل از `finalize_upload`): باید ۲ فایل باشه</span><br>
<span dir='rtl'>• بعد از <span dir='ltr'>`finalize_upload`</span>: پوشه‌ی chunks **خالی**</span><br>

</div>

### تست ۶ — Idempotency

همون تیکه رو دوباره آپلود کن (مثلاً refresh مرورگر حین آپلود):

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`VideoChunk.objects.get_or_create(video=video, chunk_index=index)`</span> ← فقط یه ردیف</span><br>
<span dir='rtl'>• فایل تیکه‌ی تکراری ساخته نمی‌شه</span><br>

</div>

---

## ⚠️ نکته‌های مهم

### ۱. ویندوز: Worker با <span dir='ltr'>`--pool=threads`</span> برای ترنسکد موازی

پیش‌فرض <span dir='ltr'>Celery</span> (`prefork`) روی ویندوز کار نمی‌کنه. دو گزینه:

<div align='right' dir='rtl'>

<span dir='rtl'>• **<span dir='ltr'>`--pool=threads --concurrency=3`</span>** — **موازی** (۳ کیفیت هم‌زمان ترنسکد) ✅ پیشنهاد</span><br>
<span dir='rtl'>• **<span dir='ltr'>`--pool=solo`</span>** — ترتیبی (هر کیفیت پشت سر هم، <span dir='ltr'>~۳</span> برابر کندتر)</span><br>

</div>

برای production روی Linux، <span dir='ltr'>`prefork`</span> نیتیو کار می‌کنه — بدون flag.

### ۲. چرا ترنسکد کند هست (طبیعی، نه باگ)

<div align='right' dir='rtl'>

<span dir='rtl'>FFmpeg <span dir='ltr'>**CPU-bound**</span> هست. روی یه سیستم dev:</span><br>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>• ویدئوی ۵ ثانیه <span dir='ltr'>۷۲۰p</span> ← ۳۰ تا ۱۸۰ ثانیه برای هر کیفیت</span><br>
<span dir='rtl'>• ۳ کیفیت موازی روی یه لپ‌تاپ ← ۲-۳ دقیقه کل</span><br>

</div>

این **طبیعیه**. Production از سرورهای ترنسکد اختصاصی استفاده می‌کنه (GPU یا multi-core).

<div align='right' dir='rtl'>

### <span dir='rtl'>۳. <span dir='ltr'>`-preset ultrafast`</span> vs <span dir='ltr'>`-preset veryfast`</span></span><br>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>• **<span dir='ltr'>`veryfast`</span>** — کیفیت خوب، کندتر</span><br>
<span dir='rtl'>• **<span dir='ltr'>`ultrafast`</span>** — کیفیت پایین‌تر (فایل بزرگ‌تر، انکود سریع)، **۳ تا ۵ برابر سریع‌تر**</span><br>

</div>

در dev، `ultrafast` خوبه. در production، <span dir='ltr'>`veryfast`</span> یا `medium` برای tradeoff بهتر.

<div align='right' dir='rtl'>

### <span dir='rtl'>۴. <span dir='ltr'>Django 5.0.x</span> + <span dir='ltr'>Python 3.14</span> = کرش ادمین</span><br>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'><sapn dir='ltr'>`Django < 5.2.8`</span> روی `Python 3.14` کرش می‌کنه (<span dir='ltr'>`AttributeError: 'super' object has no attribute 'dicts'`</span>). ارتقاء بده به <span dir='ltr'>`>=5.2.8`</span>.</sapn><br>

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'>۵. DB منبع حقیقته، نه Redis</span><br>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>• **<span dir='ltr'>Idempotency</span> تیکه** به <span dir='ltr'>`unique_together(video, chunk_index)`</span> توی DB وابسته‌ست، **نه** چک Redis</span><br>
<span dir='rtl'>• **<span dir='ltr'>Idempotency</span> کیفیت** به <span dir='ltr'>`unique_together(video, quality_label)`</span> وابسته‌ست</span><br>
<span dir='rtl'>• Redis فقط برای **lock** و **progress** استفاده می‌شه</span><br>

</div>

### ۶. انتقال اتمیک `finalize_upload`

```python
updated = Video.objects.filter(
    pk=video_id, status=Video.Status.UPLOADING
).update(status=Video.Status.TRANSCODING)
if not updated:
    return f"Video {video_id} not in uploading state"
```

**چرا؟** اگه دو worker هم‌زمان `finalize_upload` رو صدا بزنن (مثلاً request تکراری از client)، فقط **اولی** اتمیک UPDATE رو می‌بره. دومی early برمی‌گرده. **بدون double-transcode.**

### ۷. پاک‌سازی تیکه‌ها با Signal

وقتی `finalize_upload` صدا می‌زنه <span dir='ltr'>`chunks.delete()`</span>، سیگنال `post_delete` هر فایل تیکه رو از دیسک پاک می‌کنه. **بدون signal، فایل‌های تیکه برای همیشه می‌مونن.**

---

## ✅ چک‌لیست موفقیت

<div align='right' dir='rtl'>

<span dir='rtl'>• [ ] <span dir='ltr'>`memurai-cli ping`</span> ← `PONG`</span><br>
<span dir='rtl'>• [ ] <span dir='ltr'>`python manage.py migrate`</span> بدون خطا</span><br>
<span dir='rtl'>• [ ] <span dir='ltr'>`create_test_video`</span> فایل ویدئو می‌سازه</span><br>
<span dir='rtl'>• [ ] Worker با <span dir='ltr'>`--pool=threads --concurrency=3`</span> (ویندوز)</span><br>
<span dir='rtl'>• [ ] تست ۱: آپلود از <span dir='ltr'>`/upload/`</span> ← نوار پیشرفت پر</span><br>
<span dir='rtl'>• [ ] تست ۲: Worker لاگ: <span dir='ltr'>`finalize_upload`</span> ← <span dir='ltr'>`transcode_video`</span> ← ۳× <span dir='ltr'>`transcode_quality`</span> ← <span dir='ltr'>`finalize_transcode`</span></span><br>
<span dir='rtl'>• [ ] تست ۳: <span dir='ltr'>`media/videos/originals/`</span>، <span dir='ltr'>`media/videos/qualities/`</span> پر، <span dir='ltr'>`media/videos/chunks/`</span> خالی</span><br>
<span dir='rtl'>• [ ] تست ۴: <span dir='ltr'>Admin</span>: <span dir='ltr'>video</span> <span dir='ltr'>`published`</span>، ۳ کیفیت <span dir='ltr'>`ready`</span></span><br>
<span dir='rtl'>• [ ] تست ۵: فایل بزرگ‌تر ← ۲+ تیکه از مرورگر</span><br>
<span dir='rtl'>• [ ] تست ۶: Idempotency روی آپلود مجدد تیکه</span><br>

</div>

---

## 🧠 مفاهیم کلیدی

<div align='right' dir='rtl'>

<span dir='rtl'>1. **<span dir='ltr'>Chunked Upload</span>** — فایل رو سمت client تیکه کن، N request بفرست، سمت سرور ترکیب کن.</span><br>
<span dir='rtl'>2. **<span dir='ltr'>Resume</span>** — <span dir='ltr'>`unique_together(video, chunk_index)`</span> + <span dir='ltr'>`get_or_create`</span> یعنی آپلود مجدد یه تیکه امنه.</span><br>
<span dir='rtl'>3. **ترنسکد موازی با <span dir='ltr'>Chord</span>** — <span dir='ltr'>`chord([transcode_quality.s(vid, q) for q in qualities])(finalize_transcode.s(vid))`</span>.</span><br>
<span dir='rtl'>4. **انتقال اتمیک** — <span dir='ltr'>`Video.objects.filter(pk=..., status=UPLOADING).update(status=TRANSCODING)`</span> — فقط یه worker برنده می‌شه.</span><br>
<span dir='rtl'>5. **<span dir='ltr'>Distributed Lock</span>** — <span dir='ltr'>`SET NX EX`</span> برای هر ویدئو ← بدون double-transcode.</span><br>
<span dir='rtl'>6. **<span dir='ltr'>Idempotency</span>** — <span dir='ltr'>`unique_together(video, chunk_index)`</span> و <span dir='ltr'>`(video, quality_label)`</span>.</span><br>
<span dir='rtl'>7. **<span dir='ltr'>Progress</span> در <span dir='ltr'>Redis Hash</span>** — <span dir='ltr'>`HSET`</span> + <span dir='ltr'>`HINCRBY`</span> برای شمارنده‌ی ترنسکد.</span><br>
<span dir='rtl'>8. **پاک‌سازی فایل با <span dir='ltr'>signal</span>** — <span dir='ltr'>`post_delete`</span> روی <span dir='ltr'>`VideoChunk`</span> فایل‌ها رو از دیسک پاک می‌کنه.</span><br>
<span dir='rtl'>9. **<span dir='ltr'>`subprocess`</span> + <span dir='ltr'>threads</span>** — <span dir='ltr'>`subprocess.run()`</span> GIL رو آزاد می‌کنه، پس <span dir='ltr'>`--pool=threads`</span> واقعاً موازی.</span><br>
<span dir='rtl'>10. **<span dir='ltr'>`imageio-ffmpeg`</span>** — FFmpeg باندل‌شده، بدون نصب دستی.</span><br>
<span dir='rtl'>11. **<span dir='ltr'>Retry</span> + <span dir='ltr'>acks_late</span>** — <span dir='ltr'>`autoretry_for=(Exception,)`</span>، <span dir='ltr'>`max_retries=2`</span>، <span dir='ltr'>`acks_late=True`</span>.</span><br>
<span dir='rtl'>12. **<span dir='ltr'>DLQ</span> با <span dir='ltr'>signals</span>** — <span dir='ltr'>`task_failure`</span> ← <span dir='ltr'>`videos:dlq`</span> توی Redis.</span><br>

</div>

---

## ⚠️ امنیت

<div align='center' dir='rtl'>

| تنظیم |<span dir='rtl'> فعلی (dev) </span>|<span dir='rtl'> نیاز production </span>|
|-------|-----------|-----------------|
| <span dir='ltr'>`SECRET_KEY`</span> | <span dir='ltr'>Hard-coded</span> |<span dir='rtl'> راز تصادفی در <span dir='ltr'>`.env`</span> </span>|
| <span dir='ltr'>`DEBUG`</span> | <span dir='ltr'>`True`</span> | <span dir='ltr'>`False`</span> |
| <span dir='ltr'>Redis auth</span> |<span dir='rtl'> ندارد </span>|<span dir='rtl'> رمز + <span dir='ltr'>`bind 127.0.0.1`</span> </span>|
| <span dir='ltr'>`MEDIA_ROOT`</span> |<span dir='rtl'> دیسک محلی </span>| <span dir='ltr'>S3</span> / <span dir='ltr'>MinIO</span> / <span dir='ltr'>GCS</span> |
|<span dir='rtl'> اعتبارسنجی آپلود </span>|<span dir='rtl'> ندارد </span>|<span dir='rtl'> MIME type + حداکثر حجم + virus scan </span>|
| <span dir='ltr'>Chunk size</span> | <span dir='ltr'>۵۱۲KB</span> |<span dir='rtl'> <span dir='ltr'>۵-۱۰MB</span> (درخواست‌های کمتر) </span>|
| <span dir='ltr'>Transcode preset</span> | <span dir='ltr'>`ultrafast`</span> |<span dir='rtl'> <span dir='ltr'>`veryfast`</span> یا <span dir='ltr'>`medium`</span> </span>|

</div>

**کجا پوشش می‌دهیم:** درس ۲۸ تا ۳۲ (فصل دیپلوی).

---

## ⏭ جلسه بعد

**درس ۲۱ — تولید گزارش PDF/Excel**

فایل: `fa/21-pdf-excel-report-generation/README.md`
