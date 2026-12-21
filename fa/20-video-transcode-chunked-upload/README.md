<div align='right' dir='rtl'>

[🇬🇧 English](/en/20-video-transcode-chunked-upload/README.md)

</div>

# درس ۲۰ — صف ترنسکد ویدئو + Chunked Upload

## 🎯 هدف این درس

<div align='right' dir='rtl'>

<span dir='rtl'>در پایان این درس:</span> <br>
<span dir='rtl'>• می‌فهمی **Chunked Upload** (آپلود تیکه‌تیکه‌ی فایل بزرگ) چیه و چرا برای ویدئو لازمه.</span> <br>
<span dir='rtl'>• یاد می‌گیری چطور **چند کیفیت ویدئو** (<span dir='ltr'>1080p</span>, <span dir='ltr'>720p</span>, <span dir='ltr'>480p</span>) رو **موازی** ترنسکد کنی.</span> <br>
<span dir='rtl'>• **هر خط از هر فایل** رو کامل، کلمه‌به‌کلمه، با **هدف** هر بخش یاد می‌گیری.</span> <br>
<span dir='rtl'>• هر مفهوم <span dir='ltr'>Celery</span> و <span dir='ltr'>Redis</span> رو **همون‌جا** با مثال روزمره از صفر یاد می‌گیری.</span> <br>
<span dir='rtl'>• پکیج جدید **<span dir='ltr'>`imageio-ffmpeg`</span>** رو **از صفر** یاد می‌گیری (چیه؟ چطور کار می‌کنه؟ چرا بهش نیاز داریم؟).</span> <br>
<span dir='rtl'>• یاد می‌گیری چطور **<span dir='ltr'>subprocess</span>** رو از پایتون صدا بزنی (برای اجرای <span dir='ltr'>FFmpeg</span>).</span> <br>

</div>

---

## 🧠 بخش ۱: این پروژه چیه؟

<div align='right' dir='rtl'>

### <span dir='rtl'>تصور کن...</span> <br>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>تو یه **پلتفرم اشتراک ویدئو** داری (مثل آپارات، یوتیوب، یا یه پلتفرم محلی). کاربر یه ویدئوی ۵۰۰ مگابایتی آپلود می‌کنه. حالا چه اتفاقی باید بیفته؟</span> <br>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>**سه کار لازمه:**</span> <br>
<span dir='rtl'>۱. **آپلود ویدئو** — فایل روی سرور ذخیره بشه.</span> <br>
<span dir='rtl'>۲. **ترنسکد به کیفیت‌های مختلف** — <span dir='ltr'>1080p</span>، <span dir='ltr'>720p</span>، <span dir='ltr'>480p</span>.</span> <br>
<span dir='rtl'>۳. **انتشار** — بعد از همه، ویدئو برای کاربرا قابل دیدن باشه.</span> <br>

</div>

### مشکل چیه؟ (و چرا Celery/Redis لازمه)

<div align='right' dir='rtl'>

<span dir='rtl'>**۱. آپلود ۵۰۰MB توی یه <span dir='ltr'>request</span> ← <span dir='ltr'>timeout</span>:** اگه فایل رو یه‌جا بفرستی، <span dir='ltr'>request</span> بعد از ۳۰ ثانیه <span dir='ltr'>timeout</span> می‌شه و آپلود ناقص می‌مونه. ← **<span dir='ltr'>Chunked Upload</span>** (تیکه‌تیکه).</span> <br>
<span dir='rtl'>**۲. ترنسکد ۱-۵ دقیقه طول می‌کشه:** <span dir='ltr'>FFmpeg</span> یه برنامه‌ی <span dir='ltr'>CPU-bound</span> هست. نمی‌شه توی <span dir='ltr'>request</span> انجامش داد. ← **<span dir='ltr'>Celery</span>**.</span> <br>
<span dir='rtl'>**۳. سه کیفیت باید موازی:** اگه ترتیبی باشه، ۵ دقیقه طول می‌کشه. اگه موازی باشه، ۲ دقیقه. ← **<span dir='ltr'>Chord</span>**.</span> <br>
<span dir='rtl'>**۴. پیشرفت باید زنده باشه:** کاربر باید ببینه «چند درصد آپلود شد؟»، «چند درصد ترنسکد شد؟». ← **<span dir='ltr'>Redis Hash</span> + polling**.</span> <br>
<span dir='rtl'>**۵. اگه آپلود قطع شد:** کاربر باید بتونه از همون تیکه ادامه بده، نه از اول. ← **<span dir='ltr'>unique_together</span> + <span dir='ltr'>get_or_create</span>** (resume).</span> <br>
<span dir='rtl'>**۶. اگه یه تیکه دوبار اومد:** نباید دوبار ذخیره بشه. ← **<span dir='ltr'>unique_together</span>(<span dir='ltr'>video</span>, <span dir='ltr'>chunk_index</span>)**.</span> <br>
<span dir='rtl'>**۷. اگه دو worker هم‌زمان یه ویدئو رو ترنسکد کنن:** فقط یکی برنده بشه. ← **<span dir='ltr'>Distributed Lock</span>**.</span> <br>

</div>

### داستان روزمره

<div align='right' dir='rtl'>

تصور کن یه **پلتفرم ویدئو** داری. کاربر ویدئوی ۵۰۰MB آپلود می‌کنه. اگه یه‌جا بفرستی، timeout. پس **مرورگر** فایل رو **تیکه‌تیکه** (هر تیکه ۵۱۲ کیلوبایت) می‌فرسته. هر تیکه یه request جدا. بعد از همه‌ی تیکه‌ها، سرور **تیکه‌ها رو ترکیب می‌کنه** و یه فایل کامل می‌سازه. بعد **FFmpeg** سه کیفیت می‌سازه. بعد ویدئو **منتشر** می‌شه.</span> <br>

**مثل چی؟** مثل **پازل**. تیکه‌تیکه می‌فرستی، بعد سرور پازل رو می‌چینه. **دقیقاً همین.**

</div>

### این پروژه در بازار کار چه استفاده‌ای داره؟

<div align='right' dir='rtl'>

هر پلتفرمی که **آپلود فایل بزرگ + پردازش** داره، این الگو رو داره:</span> <br>
<span dir='rtl'>• **پلتفرم‌های اشتراک ویدئو** — آپارات، یوتیوب، <span dir='ltr'>Vimeo</span></span> <br>
<span dir='rtl'>• **پلتفرم‌های آموزش آنلاین** — ویدئو درس</span> <br>
<span dir='rtl'>• **ابزارهای ضبط صفحه** — شبیه <span dir='ltr'>Zoom</span></span> <br>
<span dir='rtl'>• **پلتفرم‌های پادکست** — ترنسکد صوتی (همون الگو)</span> <br>
<span dir='rtl'>• **<span dir='ltr'>CMS</span> / <span dir='ltr'>DAM</span>** — مدیریت رسانه</span> <br>

**همه‌شون یه الگو دارن:** «آپلود تیکه‌تیکه ← ترنسکد موازی ← پیشرفت زنده ← انتشار».

</div>

---

## 🧰 بخش ۲: پیش‌نیازها

<div align='right' dir='rtl'>

### <span dir='rtl'>۱. <span dir='ltr'>Python 3.10</span> یا بالاتر</span> <br>

</div>

```powershell
python --version
```

<div align='right' dir='rtl'>

<span dir='rtl'>**انتظار:** چیزی مثل <span dir='ltr'>`Python 3.14.0`</span>.</span> <br>

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'>۲. <span dir='ltr'>Redis</span> در حال اجرا</span> <br>

</div>

```bash
memurai-cli ping
```

<div align='right' dir='rtl'>

<span dir='rtl'>**انتظار:** <span dir='ltr'>`PONG`</span>. اگه <span dir='ltr'>`PONG`</span> دیدی، <span dir='ltr'>Redis</span> روشنه. اگه نه، <span dir='ltr'>`Start-Service Memurai`</span> بزن.</span> <br>

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'>۳. <span dir='ltr'>Django 5.2.8</span> یا بالاتر</span> <br>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>⚠️ اگه از **<span dir='ltr'>Python 3.14</span>** استفاده می‌کنی، <span dir='ltr'>Django</span> نسخه <span dir='ltr'>۵.۰.x</span> **کرش می‌کنه** (خطای <span dir='ltr'>`AttributeError: 'super' object has no attribute 'dicts'`</span>). <span dir='ltr'>Django</span> باید <span dir='ltr'>`>=5.2.8`</span> باشه.</span> <br>

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'>۴. ویندوز: <span dir='ltr'>Worker Celery</span> با <span dir='ltr'>`--pool=threads`</span></span> <br>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>⚠️ روی ویندوز، <span dir='ltr'>Worker</span> پیش‌فرض (<span dir='ltr'>`prefork`</span>) کار نمی‌کنه. باید یا <span dir='ltr'>`--pool=solo`</span> (ترتیبی، کند) یا <span dir='ltr'>`--pool=threads --concurrency=3`</span> (موازی، سریع) استفاده کنی. **برای این پروژه، <span dir='ltr'>`--pool=threads`</span> بهتره** چون سه ترنسکد موازی می‌شن.</span> <br>

</div>

---

## 📦 پکیج‌های موردنیاز (و هدف هرکدوم)

<div align='center' dir='rtl'>

| پکیج | هدف |
|------|------|
| <span dir='ltr'>`Django>=5.2.8,<5.3`</span> |<span dir='rtl'> فریم‌ورک وب. ابزارهای آماده برای ساخت مدل، ویو، قالب، <span dir='ltr'>admin</span>. </span>|
| <span dir='ltr'>`celery==5.4.0`</span> |<span dir='rtl'> کتابخونه‌ی **صف تسک**. کارها رو به پس‌زمینه می‌فرسته. </span>|
| <span dir='ltr'>`redis>=6.1.0`</span> |<span dir='rtl'> **کلاینت <span dir='ltr'>Redis</span>** برای پایتون. واسطی که پایتون از طریقش با <span dir='ltr'>Redis</span> حرف می‌زنه. </span>|
| <span dir='ltr'>`packaging==24.2`</span> |<span dir='rtl'> کتابخونه‌ی کوچیک برای **مقایسه‌ی نسخه‌ها** (Celery لازم داره). </span>|
| <span dir='ltr'>`imageio-ffmpeg>=0.5.0`</span> |<span dir='rtl'> **FFmpeg باندل‌شده** — بدون نصب دستی. برای ترنسکد ویدئو. </span>|

</div>

---

## 🎬 آموزش پکیج `imageio-ffmpeg` (از صفر)

<div align='right' dir='rtl'>

### <span dir='rtl'><span dir='ltr'>FFmpeg</span> چیه؟</span> <br>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>**<span dir='ltr'>FFmpeg</span>** یه برنامه‌ی خط فرمان (CLI) خیلی معروفه برای **تبدیل فرمت ویدئو و صدا**. تقریباً هر پلتفرم ویدئویی (یوتیوب، آپارات، <span dir='ltr'>Netflix</span>) از <span dir='ltr'>FFmpeg</span> استفاده می‌کنه.</span> <br>
<span dir='rtl'>**کارهایی که می‌تونه بکنه:**</span> <br>
<span dir='rtl'>• ویدئو رو به کیفیت‌های مختلف تبدیل کنه (<span dir='ltr'>1080p</span>، <span dir='ltr'>720p</span>، <span dir='ltr'>480p</span>).</span> <br>
<span dir='rtl'>• فرمت عوض کنه (<span dir='ltr'>MP4</span> ← <span dir='ltr'>WebM</span>).</span> <br>
<span dir='rtl'>• صدا رو جدا کنه.</span> <br>
<span dir='rtl'>• ویدئو رو برش بزنه.</span> <br>
<span dir='rtl'>• عکس بگیره از فریم‌های ویدئو (thumbnail).</span> <br>

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'><span dir='ltr'>imageio-ffmpeg</span> چیه؟ چرا بهش نیاز داریم؟</span> <br>

</div>

<div align='right' dir='rtl'>

**مشکل:** <span dir='ltr'>FFmpeg</span> یه برنامه‌ی **جدا** از پایتونه. برای استفاده‌اش، باید <span dir='ltr'>FFmpeg</span> رو **دستی نصب** کنی (از سایتش دانلود کنی، توی <span dir='ltr'>PATH</span> سیستم‌عامل بذاری). این کار روی ویندوز **دردسر** داره — و تو خیلی از محیط‌ها (مثل <span dir='ltr'>Docker</span>، <span dir='ltr'>CI/CD</span>) نمی‌تونی نصب دستی کنی.</span> <br>

**راه‌حل:** پکیج **`imageio-ffmpeg`** یه **نسخه‌ی باندل‌شده** از <span dir='ltr'>FFmpeg</span> رو **داخل خودش** داره. وقتی <span dir='ltr'>`pip install imageio-ffmpeg`</span> می‌زنی، خودکار یه باینری <span dir='ltr'>FFmpeg</span> برای سیستم‌عاملت دانلود می‌شه (ویندوز / لینوکس / مک). بعد فقط کافیه تابع <span dir='ltr'>`get_ffmpeg_exe()`</span> رو صدا بزنی تا **مسیر** باینری رو بهت بده. **بدون نصب دستی.**

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'>نحوه‌ی استفاده (خیلی ساده)</span> <br>

</div>

```python
import imageio_ffmpeg

# مسیر باینری FFmpeg رو بگیر
ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()
# مثلاً: C:\Users\...\imageio_ffmpeg\binaries\ffmpeg-win64-v4.2.2.exe

# بعد با subprocess اجراش کن (در ادامه توضیح می‌دیم)
import subprocess
subprocess.run([ffmpeg_path, "-i", "input.mp4", "output.mp4"])
```

<div align='right' dir='rtl'>

### <span dir='rtl'>چرا `subprocess`؟</span> <br>

</div>

<div align='right' dir='rtl'>

<span dir='ltr'>`imageio-ffmpeg`</span> فقط **باینری** <span dir='ltr'>FFmpeg</span> رو دانلود می‌کنه. **رابط پایتونی** برای ترنسکد نداره (البته یه <span dir='ltr'>`write_frames`</span> داره، ولی برای ترنسکد کامل مناسب نیست). برای ترنسکد کامل، **خودت باید `subprocess.run` رو صدا بزنی** و <span dir='ltr'>FFmpeg</span> رو مثل یه برنامه‌ی خط فرمان اجرا کنی.</span> <br>
<span dir='rtl'>**<span dir='ltr'>`subprocess`</span>** یه ماژول استاندارد پایتونه که بهت اجازه می‌ده **برنامه‌های بیرونی** (مثل <span dir='ltr'>FFmpeg</span>) رو از داخل پایتون اجرا کنی. مثل این‌که توی ترمینال تایپ می‌کنی <span dir='ltr'>`ffmpeg -i input.mp4 output.mp4`</span>، ولی از پایتون.</span> <br>

</div>

<div align='right' dir='rtl'>

> 🔍 **مفهوم: `subprocess.run`**
>
> <span dir='rtl'>**<span dir='ltr'>`subprocess.run(cmd, ...)`</span>** = «این دستور رو مثل توی ترمینال اجرا کن و صبر کن تا تموم بشه».</span> <br>
>
> <span dir='rtl'>**مثال روزمره:** مثل این‌که به یه کارمند بگی «برو این کار رو انجام بده، تا تموم نشه برنگرد».</span> <br>
>
> <span dir='rtl'>**پارامترها:**</span> <br>
> <span dir='rtl'>• <span dir='ltr'>`cmd`</span> — لیست آرگومان‌ها. مثلاً <span dir='ltr'>`["ffmpeg", "-i", "in.mp4", "out.mp4"]`</span>.</span> <br>
> <span dir='rtl'>• <span dir='ltr'>`capture_output=True`</span> — خروجی (stdout و stderr) رو بگیر (به‌جای چاپ توی ترمینال).</span> <br>
> <span dir='rtl'>• <span dir='ltr'>`text=True`</span> — خروجی رو به‌صورت **متن** برگردون (نه بایت).</span> <br>
> <span dir='rtl'>• <span dir='ltr'>`check=True`</span> — اگه کد خروج غیرصفر بود، exception بنداز.</span> <br>
>
> <span dir='rtl'>**خروجی:** یه شیء `CompletedProcess` با <span dir='ltr'>`returncode`</span> (۰ = موفق)، <span dir='ltr'>`stdout`</span>، <span dir='ltr'>`stderr`</span>.</span> <br>

</div>

---

## 📁 ساختار پروژه (و هدف هر فایل)

### ساختار کلی

```
20-video-transcode-chunked-upload/
├── requirements.txt
├── manage.py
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

### 🎯 هدف هر فایل

<div align='center' dir='rtl'>

| فایل / پوشه | هدف |
|-------------|-----|
| <span dir='ltr'>**`config/`**</span> |<span dir='rtl'> تنظیمات پروژه. جاهایی که <span dir='ltr'>Django</span> و <span dir='ltr'>Celery</span> ازشون می‌خونن. </span>|
| <span dir='ltr'>`config/__init__.py`</span> |<span dir='rtl'> تضمین می‌کنه **<span dir='ltr'>Celery</span> به‌محض بالا اومدن <span dir='ltr'>Django</span> لود بشه**. </span>|
| <span dir='ltr'>`config/celery.py`</span> |<span dir='rtl'> **مغز <span dir='ltr'>Celery</span>**. تنظیمات، اتصال به <span dir='ltr'>Redis</span>، <span dir='ltr'>autodiscover</span> تسک‌ها. </span>|
| <span dir='ltr'>`config/settings.py`</span> |<span dir='rtl'> تنظیمات کامل: صف‌ها، <span dir='ltr'>Routing</span>، <span dir='ltr'>MEDIA_ROOT</span>، <span dir='ltr'>VIDEO_QUALITIES</span>، <span dir='ltr'>VIDEO_CHUNK_SIZE</span>. </span>|
| <span dir='ltr'>`config/urls.py`</span> |<span dir='rtl'> **نقشه‌ی <span dir='ltr'>URL</span>های اصلی** + serve کردن فایل‌های <span dir='ltr'>media</span>. </span>|
| <span dir='ltr'>**`videos/`**</span> |<span dir='rtl'> اپ اصلی دامنه: ویدئو، تیکه‌ها، کیفیت‌ها. </span>|
| <span dir='ltr'>`videos/models.py`</span> |<span dir='rtl'> سه مدل: <span dir='ltr'>`Video`</span>, <span dir='ltr'>`VideoChunk`</span>, <span dir='ltr'>`VideoQuality`</span>. </span>|
| <span dir='ltr'>`videos/admin.py`</span> |<span dir='rtl'> ثبت مدل‌ها توی پنل ادمین (برای دیباگ). </span>|
| <span dir='ltr'>`videos/tasks.py`</span> |<span dir='rtl'> **قلب پروژه**: چهار تسک <span dir='ltr'>Celery</span>. </span>|
| <span dir='ltr'>`videos/signals.py`</span> |<span dir='rtl'> پاک‌سازی فایل تیکه‌ها موقع حذف + <span dir='ltr'>DLQ</span> برای خطاها. </span>|
| <span dir='ltr'>`videos/apps.py`</span> |<span dir='rtl'> <span dir='ltr'>`ready()`</span> ← <span dir='ltr'>import signals</span>. </span>|
| <span dir='ltr'>`videos/views.py`</span> |<span dir='rtl'> ویوهای <span dir='ltr'>UI</span> (<span dir='ltr'>dashboard</span>، <span dir='ltr'>upload_page</span>، <span dir='ltr'>video_detail</span>). </span>|
| <span dir='ltr'>`videos/api.py`</span> |<span dir='rtl'> **API endpointها**: <span dir='ltr'>init</span>، <span dir='ltr'>chunk</span>، <span dir='ltr'>status</span>. </span>|
| <span dir='ltr'>`videos/urls.py`</span> |<span dir='rtl'> <span dir='ltr'>URL</span>های اپ <span dir='ltr'>`videos`</span>. </span>|
| <span dir='ltr'>**`videos/services/`**</span> |<span dir='rtl'> **سرویس‌های Redis + FFmpeg**. </span>|
| <span dir='ltr'>`videos/services/redis_client.py`</span> |<span dir='rtl'> **کلاینت مشترک Redis**. </span>|
| <span dir='ltr'>`videos/services/lock.py`</span> |<span dir='rtl'> **Distributed Lock** برای هر ویدئو. </span>|
| <span dir='ltr'>`videos/services/progress.py`</span> |<span dir='rtl'> **Redis Hash** برای پیشرفت ترنسکد. </span>|
| <span dir='ltr'>`videos/services/ffmpeg_runner.py`</span> |<span dir='rtl'> **FFmpeg wrapper** — ترنسکد ویدئو. </span>|
| <span dir='ltr'>**`videos/management/commands/`**</span> |<span dir='rtl'> دستورات خط فرمان. </span>|
| <span dir='ltr'>`create_test_video.py`</span> |<span dir='rtl'> ساخت ویدئوی تست برای آزمایش. </span>|
| <span dir='ltr'>**`videos/templates/`**</span> |<span dir='rtl'> قالب‌های <span dir='ltr'>HTML</span>. </span>|
| <span dir='ltr'>`base.html`</span> |<span dir='rtl'> قالب پایه. </span>|
| <span dir='ltr'>`dashboard.html`</span> |<span dir='rtl'> داشبورد کاربر. </span>|
| <span dir='ltr'>`upload.html`</span> |<span dir='rtl'> فرم آپلود + <span dir='ltr'>JS</span> چانک‌کننده. </span>|
| <span dir='ltr'>`video_detail.html`</span> |<span dir='rtl'> جزئیات ویدئو + دانلود کیفیت‌ها. </span>|
| <span dir='ltr'>`registration/login.html`</span> |<span dir='rtl'> فرم لاگین. </span>|
| <span dir='ltr'>**`videos/static/`**</span> |<span dir='rtl'> <span dir='ltr'>CSS</span> خام. </span>|

</div>

---

## 🛠️ بخش ۳: ساخت پروژه، قدم‌به‌قدم

### قدم ۱: پوشه و venv

```powershell
cd projects
mkdir 20-video-transcode-chunked-upload
cd 20-video-transcode-chunked-upload
python -m venv .venv
.venv\Scripts\Activate.ps1
```

<div align='center' dir='rtl'>

| دستور | تشریح |
|-------|-------|
| <span dir='ltr'>`cd projects`</span> |<span dir='rtl'> «برو داخل پوشه‌ی <span dir='ltr'>projects</span>». <span dir='ltr'>`cd`</span> = <span dir='ltr'>Change Directory</span> = «تغییر پوشه». </span>|
| <span dir='ltr'>`mkdir 20-video-transcode-chunked-upload`</span> |<span dir='rtl'> «پوشه‌ی جدید بساز». <span dir='ltr'>`mkdir`</span> = <span dir='ltr'>Make Directory</span> = «پوشه بساز». </span>|
| <span dir='ltr'>`cd 20-video-transcode-chunked-upload`</span> |<span dir='rtl'> «برو داخل پوشه‌ی جدید». </span>|
| <span dir='ltr'>`python -m venv .venv`</span> |<span dir='rtl'> «محیط مجازی بساز». <span dir='ltr'>`python`</span> = پایتون. <span dir='ltr'>`-m`</span> = <span dir='ltr'>module</span>. <span dir='ltr'>`venv`</span> = <span dir='ltr'>virtual environment</span>. <span dir='ltr'>`.venv`</span> = «اسم پوشه». </span>|
| <span dir='ltr'>`.venv\Scripts\Activate.ps1`</span> |<span dir='rtl'> «محیط مجازی رو فعال کن». از این لحظه هر <span dir='ltr'>`pip install`</span> توی <span dir='ltr'>`.venv`</span> نصب می‌شه. </span>|

</div>

### قدم ۲: ساخت پروژه و اپ

```powershell
django-admin startproject config .
python manage.py startapp videos
```

<div align='center' dir='rtl'>

| دستور | تشریح |
|-------|-------|
| <span dir='ltr'>`django-admin startproject config .`</span> |<span dir='rtl'> «پروژه‌ی جنگو به اسم <span dir='ltr'>`config`</span> توی همین پوشه». نقطه (`.`) = «همین‌جا». </span>|
| <span dir='ltr'>`python manage.py startapp videos`</span> |<span dir='rtl'> «اپ <span dir='ltr'>`videos`</span> بساز». </span>|

</div>

### قدم ۳: پوشه‌های اضافی

```powershell
mkdir videos\services
mkdir videos\management
mkdir videos\management\commands
mkdir videos\templates\videos
mkdir videos\templates\registration
mkdir videos\static\videos

type nul > videos\services\__init__.py
type nul > videos\management\__init__.py
type nul > videos\management\commands\__init__.py
type nul > videos\urls.py
type nul > videos\views.py
type nul > videos\api.py
type nul > videos\tasks.py
type nul > videos\signals.py
```

<div align='center' dir='rtl'>

| دستور | تشریح |
|-------|-------|
| <span dir='ltr'>`mkdir videos\services`</span> |<span dir='rtl'> «پوشه‌ی سرویس‌ها». منطق Redis + FFmpeg. </span>|
| <span dir='ltr'>`mkdir videos\management`</span> |<span dir='rtl'> «پوشه‌ی مدیریت». دستورات خط فرمان. </span>|
| <span dir='ltr'>`mkdir videos\management\commands`</span> |<span dir='rtl'> «زیرپوشه‌ی commands». هر فایل داخلش یه دستور. </span>|
| <span dir='ltr'>`mkdir videos\templates\videos`</span> |<span dir='rtl'> «پوشه‌ی قالب‌ها». داخل خود اپ. </span>|
| <span dir='ltr'>`mkdir videos\templates\registration`</span> |<span dir='rtl'> «پوشه‌ی registration». <span dir='ltr'>Django</span> خودش اینجا رو برای فرم لاگین نگاه می‌کنه. </span>|
| <span dir='ltr'>`mkdir videos\static\videos`</span> |<span dir='rtl'> «پوشه‌ی static». </span>|
| <span dir='ltr'>`type nul > ...\__init__.py`</span> |<span dir='rtl'> «فایل خالی بساز». پایتون نیاز داره هر پوشه یه <span dir='ltr'>`__init__.py`</span> داشته باشه تا «پکیج» شناخته بشه. </span>|
| <span dir='ltr'>`type nul > videos\urls.py`</span> |<span dir='rtl'> «فایل خالی <span dir='ltr'>`urls.py`</span>». </span>|

</div>

---

## 💻 بخش ۴: کدها، خط‌به‌خط

### 🔹 فایل ۱: `requirements.txt`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** لیست پکیج‌هایی که پروژه لازم داره. با <span dir='ltr'>`pip install -r requirements.txt`</span> همه نصب می‌شن.</span> <br>
<span dir='rtl'>**🎯 هدف هر پکیج:**</span> <br>
<span dir='rtl'>• <span dir='ltr'>`Django`</span> — فریم‌ورک وب.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`celery`</span> — کتابخونه‌ی صف تسک.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`redis`</span> — کلاینت <span dir='ltr'>Redis</span>.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`packaging`</span> — مقایسه‌ی نسخه‌ها.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`imageio-ffmpeg`</span> — <span dir='ltr'>FFmpeg</span> باندل‌شده برای ترنسکد.</span> <br>

</div>

```text
Django>=5.2.8,<5.3
celery==5.4.0
redis>=6.1.0
packaging==24.2
imageio-ffmpeg>=0.5.0
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`Django>=5.2.8,<5.3`</span> |<span dir='rtl'> • <span dir='ltr'>`Django`</span> = اسم فریم‌ورک.<br> • <span dir='ltr'>`>=`</span> = «بزرگ‌تر یا مساوی».<br> • <span dir='ltr'>`5.2.8`</span> = حداقل نسخه.<br> • <span dir='ltr'>`,`</span> = «و».<br> • <span dir='ltr'>`<5.3`</span> = «کمتر از ۵.۳».<br> • **چرا بازه؟** چون ۵.۲.۸ با <span dir='ltr'>Python 3.14</span> سازگاره، ولی ۵.۳ ممکنه رفتارش عوض بشه. </span>|
| <span dir='ltr'>`celery==5.4.0`</span> |<span dir='rtl'> • `celery` = کتابخونه‌ی صف تسک.<br> • `==` = «دقیقاً برابر».<br> • `5.4.0` = شماره نسخه. </span>|
| <span dir='ltr'>`redis>=6.1.0`</span> |<span dir='rtl'> • `redis` = کلاینت <span dir='ltr'>Redis</span>.<br> • <span dir='ltr'>`>=`</span> = «این یا بالاتر».<br> • **چرا؟** <span dir='ltr'>Celery</span> از طریق <span dir='ltr'>`kombu`</span> به <span dir='ltr'>Redis</span> نسخه ۶.۱.۰ یا بالاتر نیاز داره. </span>|
| <span dir='ltr'>`packaging==24.2`</span> |<span dir='rtl'> • `packaging` = کتابخونه‌ی کوچیک برای مقایسه‌ی نسخه‌ها. </span>|
| <span dir='ltr'>`imageio-ffmpeg>=0.5.0`</span> |<span dir='rtl'> • **<span dir='ltr'>`imageio-ffmpeg`</span>** = پکیجی که <span dir='ltr'>FFmpeg</span> باندل‌شده رو نصب می‌کنه.<br> • <span dir='ltr'>`>=`</span> = «این یا بالاتر».<br> • **چرا؟** هر نسخه <span dir='ltr'>FFmpeg</span> جدیدتر بهتره. </span>|

</div>

---

### 🔹 فایل ۲: `config/__init__.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** تضمین می‌کنه **<span dir='ltr'>Celery</span> به‌محض بالا اومدن <span dir='ltr'>Django</span> لود بشه**. بدون این فایل، <span dir='ltr'>Celery</span> نمی‌شناسه تسک‌ها کجان.</span> <br>

</div>

```python
from .celery import app as celery_app

__all__ = ("celery_app",)
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from .celery import app as celery_app`</span> |<span dir='rtl'> • `from .celery` = «از فایل `celery.py` همین پوشه». نقطه (`.`) = «همین پوشه».<br> • `import app` = «شیء `app` رو وارد کن».<br> • `as celery_app` = «با اسم جدید `celery_app` صداش کن». `as` = «به‌عنوان». </span>|
| <span dir='ltr'>`__all__ = ("celery_app",)`</span> |<span dir='rtl'> • <span dir='ltr'>`__all__`</span> = «همه» (متغیر استاندارد پایتون با دو زیرخط قبل و بعد).<br> • <span dir='ltr'>`= (...)`</span> = «برابر یه تاپل».<br> • <span dir='ltr'>`("celery_app",)`</span> = «تاپل تک‌عضوی».<br> • **کاما حیاتیه!** بدون کاما، پایتون فکر می‌کنه فقط پرانتزه.<br> • **چی کار می‌کنه؟** «وقتی کسی <span dir='ltr'>`import *`</span> کرد، فقط `celery_app` رو بیار». </span>|

</div>

<div align='right' dir='rtl'>

**چرا اینجا؟** <span dir='ltr'>Django</span> وقتی بالا میاد، **قبل از هر چیز** فایل <span dir='ltr'>`__init__.py`</span> پوشه‌ی <span dir='ltr'>`config`</span> رو اجرا می‌کنه. ما از این فرصت استفاده می‌کنیم تا <span dir='ltr'>Celery</span> رو روشن کنیم.

</div>

---

### 🔹 فایل ۳: `config/celery.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** **مغز <span dir='ltr'>Celery</span>**. قبل از هر کاری، <span dir='ltr'>Celery</span> باید بدونه تنظیماتش کجاست، تسک‌هاش کجان، چطور به <span dir='ltr'>Redis</span> وصل بشه.</span> <br>

</div>

```python
"""Celery app for the Video Transcode Pipeline."""

import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

app = Celery("config")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

app.conf.broker_connection_retry_on_startup = True
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`"""Celery app for..."""`</span> |<span dir='rtl'> • Docstring (متن توضیحی). پایتون نادیده می‌گیره ولی برای مستندسازی خوبه. </span>|
| <span dir='ltr'>`import os`</span> |<span dir='rtl'> • `import` = «وارد کن».<br> • <span dir='ltr'>`os`</span> = Operating System = «سیستم‌عامل».<br> • **هدف:** دسترسی به **متغیرهای محیطی** سیستم‌عامل. متغیر محیطی = «یه یادداشت که همه‌ی برنامه‌ها می‌تونن بخوننش». </span>|
| <span dir='ltr'>`from celery import Celery`</span> |<span dir='rtl'> • `from` = «از». `celery` = اسم پکیج.<br> • `import` = «وارد کن». `Celery` = اسم یه **کلاس**. کلاس = «یه قالب یا نقشه که ازش نمونه می‌سازیم».<br> • **هدف:** فقط کلاس `Celery` رو وارد می‌کنه. </span>|
| <span dir='ltr'>`os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")`</span> |<span dir='rtl'> • `os.environ` = «متغیرهای محیطی سیستم‌عامل». یه دیکشنری (کشو) که کلید-مقدار نگه می‌داره.<br> • <span dir='ltr'>`.setdefault(...)`</span> = «تنظیم کن، ولی اگه از قبل بود، دست نزن». `set` = «بذار»، `default` = «پیش‌فرض».<br> • `"DJANGO_SETTINGS_MODULE"` = اسم کلید. یعنی «ماژول تنظیمات جنگو».<br> • <span dir='ltr'>`"config.settings"`</span> = مقدار. یعنی «فایل `config/settings.py`».<br> • **چرا حیاتیه؟** `Celery` **قبل از** `Django` بالا میاد. `Django` هنوز نیست که بهش بگه تنظیمات کجاست. </span>|
| <span dir='ltr'>`app = Celery("config")`</span> |<span dir='rtl'> • `app` = اسم متغیر.<br> • <span dir='ltr'>`Celery("config")`</span> = «از کلاس `Celery` یه نمونه بساز، اسمش رو `"config"` بذار». </span>|
| <span dir='ltr'>`app.config_from_object("django.conf:settings", namespace="CELERY")`</span> |<span dir='rtl'> • <span dir='ltr'>`app.config_from_object(...)`</span> = «تنظیماتت رو از این منبع بخون».<br> • `"django.conf:settings"` = «از فایل `settings.py` جنگو».<br> • <span dir='ltr'>`namespace="CELERY"`</span> = «فقط کلیدهایی که با <span dir='ltr'>`CELERY_`</span> شروع می‌شن».<br> • **چرا فقط <span dir='ltr'>`CELERY_`</span>؟** چون `settings.py` کلی تنظیمات دیگه داره (<span dir='ltr'>`SECRET_KEY`</span>, <span dir='ltr'>`DEBUG`</span>). </span>|
| <span dir='ltr'>`app.autodiscover_tasks()`</span> |<span dir='rtl'> • «خودت برو تسک‌ها رو پیدا کن». `Celery` می‌ره توی همه‌ی اپ‌های نصب‌شده، دنبال فایل `tasks.py` می‌گرده.<br> • **بدون این خط:** `Celery` تسک‌ها رو نمی‌شناسه. `Worker` نمی‌تونه اجراشون کنه. </span>|
| <span dir='ltr'>`app.conf.broker_connection_retry_on_startup = True`</span> |<span dir='rtl'> • `app.conf` = «تنظیمات `Celery`».<br> • `broker_connection_retry_on_startup` = «تلاش مجدد برای اتصال به `Broker` هنگام شروع».<br> • <span dir='ltr'>`= True`</span> = «فعال کن».<br> • **چی کار می‌کنه؟** اگه `Worker` در شروع نتونست به `Redis` وصل بشه، به جای کرش، دوباره تلاش می‌کنه. </span>|

</div>

<div align='right' dir='rtl'>

> 🔍 **مفهوم: Broker**
>
> <span dir='rtl'>**Broker** = «صف». جایی که تسک‌ها **منتظر اجرا** می‌مونن.</span> <br>
>
> <span dir='rtl'>**مثال روزمره:** صندوق پستی. نامه‌ها توش می‌مونن تا پستچی بیاد.</span> <br>
>
> <span dir='rtl'>**توی این پروژه:** <span dir='ltr'>Redis</span> دیتابیس ۰ = <span dir='ltr'>Broker</span>.</span> <br>

</div>

---

### 🔹 فایل ۴: `config/settings.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** تنظیمات کل پروژه. <span dir='ltr'>Django</span> و <span dir='ltr'>Celery</span> از اینجا می‌خونن. بخش‌های جدید نسبت به درس‌های قبل: <span dir='ltr'>`MEDIA_URL`</span> و <span dir='ltr'>`MEDIA_ROOT`</span> (ذخیره‌ی فایل)، <span dir='ltr'>`VIDEO_QUALITIES`</span> (کیفیت‌های ترنسکد)، <span dir='ltr'>`VIDEO_CHUNK_SIZE`</span> (اندازه‌ی تیکه)، صف‌های <span dir='ltr'>`uploads`</span> و <span dir='ltr'>`transcoding`</span>.</span> <br>

</div>

```python
"""Django settings for the Video Transcode Pipeline."""

from pathlib import Path

from kombu import Queue

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = "django-insecure-video-transcode-dev-key"
DEBUG = True
ALLOWED_HOSTS = ["127.0.0.1", "localhost"]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "videos",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Tehran"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

LOGIN_URL = "/accounts/login/"
LOGIN_REDIRECT_URL = "/"
LOGOUT_REDIRECT_URL = "/accounts/login/"

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

VIDEO_QUALITIES = {
    "1080p": 1080,
    "720p": 720,
    "480p": 480,
}
VIDEO_CHUNK_SIZE = 512 * 1024
VIDEO_LOCK_TTL = 600

CELERY_BROKER_URL = "redis://localhost:6379/0"
CELERY_RESULT_BACKEND = "redis://localhost:6379/1"
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = TIME_ZONE
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True

CELERY_TASK_QUEUES = (
    Queue("uploads"),
    Queue("transcoding"),
    Queue("default"),
)
CELERY_TASK_DEFAULT_QUEUE = "default"

CELERY_TASK_ROUTES = {
    "videos.tasks.finalize_upload": {"queue": "uploads"},
    "videos.tasks.transcode_video": {"queue": "transcoding"},
    "videos.tasks.transcode_quality": {"queue": "transcoding"},
    "videos.tasks.finalize_transcode": {"queue": "transcoding"},
}

CELERY_WORKER_PREFETCH_MULTIPLIER = 1
CELERY_TASK_TRACK_STARTED = True
CELERY_TASK_ACKS_LATE = True
CELERY_RESULT_EXPIRES = 3600
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from pathlib import Path`</span> |<span dir='rtl'> • `pathlib` = کتابخونه‌ی کار با مسیرها. `Path` = جایگزین مدرن پایتون برای مسیرها. </span>|
| <span dir='ltr'>`from kombu import Queue`</span> |<span dir='rtl'> • `kombu` = کتابخونه‌ی زیرمجموعه‌ی `Celery` که صف‌ها رو مدیریت می‌کنه. `Queue` = کلاس صف. </span>|
| <span dir='ltr'>`BASE_DIR = Path(__file__).resolve().parent.parent`</span> |<span dir='rtl'> • **«پوشه‌ی ریشه‌ی پروژه»**. <span dir='ltr'>`__file__`</span> = «این فایل تنظیمات». <span dir='ltr'>`.resolve()`</span> = «مسیر کامل». <span dir='ltr'>`.parent.parent`</span> = «دو پله برو بالا» (از <span dir='ltr'>`config/settings.py`</span> ← <span dir='ltr'>`config/`</span> ← ریشه). </span>|
| <span dir='ltr'>`SECRET_KEY = "..."`</span> |<span dir='rtl'> • «کلید امنیتی». برای امضای `session` و `CSRF`. در `production` باید راز باشه. </span>|
| <span dir='ltr'>`DEBUG = True`</span> |<span dir='rtl'> • «حالت توسعه». اگه `True`، خطاها با جزئیات نشون داده می‌شن. در `production` باید `False`. </span>|
| <span dir='ltr'>`ALLOWED_HOSTS = ["127.0.0.1", "localhost"]`</span> |<span dir='rtl'> • «هاست‌های مجاز». یعنی از این آدرس‌ها می‌شه به سایت وصل شد. </span>|
| <span dir='ltr'>`INSTALLED_APPS = [...]`</span> |<span dir='rtl'> • «اپ‌های نصب‌شده». لیستی از همه‌ی اپ‌هایی که `Django` باید بشناسه.<br> • `django.contrib.admin` = «پنل مدیریت».<br> • `django.contrib.auth` = «احراز هویت» (کاربر، لاگین، پسورد).<br> • `django.contrib.contenttypes` = «نوع محتوا» (پایه‌ی مدل‌ها).<br> • `django.contrib.sessions` = «نشست‌ها» (`session`).<br> • `django.contrib.messages` = «پیام‌ها» (`flash messages`).<br> • `django.contrib.staticfiles` = «فایل‌های <span dir='ltr'>`static`</span>» (<span dir='ltr'>`CSS`</span>, <span dir='ltr'>`JS`</span>, عکس).<br> • `videos` = «اپ خودمون». </span>|
| <span dir='ltr'>`MIDDLEWARE = [...]`</span> |<span dir='rtl'> • «میان‌افزارها». لایه‌های بین `request` و `response`. هر `middleware` یه کار خاص می‌کنه (<span dir='ltr'>`session`</span>, <span dir='ltr'>`CSRF`</span>, <span dir='ltr'>`auth`</span>, ...). </span>|
| <span dir='ltr'>`ROOT_URLCONF = "config.urls"`</span> |<span dir='rtl'> • «فایل اصلی `URL`ها». </span>|
| <span dir='ltr'>`TEMPLATES = [...]`</span> |<span dir='rtl'> • «تنظیمات قالب‌های <span dir='ltr'>`HTML`</span>». <span dir='ltr'>`APP_DIRS: True`</span> = «توی پوشه‌ی `templates` هر اپ بگرد». </span>|
| <span dir='ltr'>`WSGI_APPLICATION = "config.wsgi.application"`</span> |<span dir='rtl'> • «نقطه‌ی ورود `WSGI`» (واسط سرور). </span>|
| <span dir='ltr'>`DATABASES = {...}`</span> |<span dir='rtl'> • «تنظیمات دیتابیس». `sqlite3` = «دیتابیس فایل». `db.sqlite3` = «اسم فایل». `sqlite` برای `dev` خوبه، <span dir='ltr'>`production`</span> ← <span dir='ltr'>`PostgreSQL`</span>. </span>|
| <span dir='ltr'>`AUTH_PASSWORD_VALIDATORS = [...]`</span> |<span dir='rtl'> • «اعتبارسنج‌های پسورد». چهار قانون: شبیه نبودن به `username`، حداقل طول، نه پسورد رایج، نه فقط عدد. </span>|
| <span dir='ltr'>`LANGUAGE_CODE = "en-us"`</span> |<span dir='rtl'> • «زبان پیش‌فرض». </span>|
| <span dir='ltr'>`TIME_ZONE = "Asia/Tehran"`</span> |<span dir='rtl'> • «منطقه‌ی زمانی». </span>|
| <span dir='ltr'>`USE_I18N = True`</span> |<span dir='rtl'> • «پشتیبانی چندزبانه». </span>|
| <span dir='ltr'>`USE_TZ = True`</span> |<span dir='rtl'> • «ذخیره‌ی زمان با `timezone`». </span>|
| <span dir='ltr'>`STATIC_URL = "static/"`</span> |<span dir='rtl'> • «آدرس `URL` برای فایل‌های `static`». </span>|
| <span dir='ltr'>`STATIC_ROOT = BASE_DIR / "staticfiles"`</span> |<span dir='rtl'> • «مسیر جمع‌آوری `static` در `production`». </span>|
| <span dir='ltr'>`DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"`</span> |<span dir='rtl'> • «نوع پیش‌فرض کلید اصلی». `BigAutoField` = «عدد صحیح بزرگ، خودکار». </span>|
| <span dir='ltr'>`LOGIN_URL = "/accounts/login/"`</span> |<span dir='rtl'> • «`URL` صفحه‌ی لاگین». <span dir='ltr'>`@login_required`</span> کاربر رو به این می‌فرسته. </span>|
| <span dir='ltr'>`LOGIN_REDIRECT_URL = "/"`</span> |<span dir='rtl'> • «بعد از لاگین، کجا بره». <span dir='ltr'>`/`</span> = داشبورد. </span>|
| <span dir='ltr'>`LOGOUT_REDIRECT_URL = "/accounts/login/"`</span> |<span dir='rtl'> • «بعد از `logout`، کجا بره». </span>|
| <span dir='ltr'>`MEDIA_URL = "/media/"`</span> |<span dir='rtl'> • **«`URL` برای فایل‌های `media`»**. یعنی مرورگر با <span dir='ltr'>`/media/...`</span> به فایل‌های آپلودی دسترسی داره. </span>|
| <span dir='ltr'>`MEDIA_ROOT = BASE_DIR / "media"`</span> |<span dir='rtl'> • **«مسیر فیزیکی روی دیسک»**. یعنی فایل‌ها توی پوشه‌ی <span dir='ltr'>`media/`</span> (کنار `manage.py`) ذخیره می‌شن. </span>|
| <span dir='ltr'>`VIDEO_QUALITIES = {...}`</span> |<span dir='rtl'> • **«کیفیت‌های ترنسکد»**. دیکشنری: کلید = اسم کیفیت، مقدار = ارتفاع (پیکسل).<br> • <span dir='ltr'>`1080p`</span> ← ارتفاع ۱۰۸۰.<br> • <span dir='ltr'>`720p`</span> ← ارتفاع ۷۲۰.<br> • <span dir='ltr'>`480p`</span> ← ارتفاع ۴۸۰. </span>|
| <span dir='ltr'>`VIDEO_CHUNK_SIZE = 512 * 1024`</span> |<span dir='rtl'> • **«اندازه‌ی هر تیکه‌ی آپلود»**. ۵۱۲ ضربدر ۱۰۲۴ = ۵۲۴,۲۸۸ بایت = ۵۱۲ کیلوبایت. </span>|
| <span dir='ltr'>`VIDEO_LOCK_TTL = 600`</span> |<span dir='rtl'> • **«مدت قفل هر ویدئو»**. ۶۰۰ ثانیه = ۱۰ دقیقه. </span>|
| <span dir='ltr'>`CELERY_BROKER_URL = "redis://localhost:6379/0"`</span> |<span dir='rtl'> • «آدرس <span dir='ltr'>`Broker`</span>». <span dir='ltr'>`redis://`</span> = پروتکل، <span dir='ltr'>`localhost`</span> = همین کامپیوتر، <span dir='ltr'>`6379`</span> = پورت، <span dir='ltr'>`/0`</span> = دیتابیس ۰. </span>|
| <span dir='ltr'>`CELERY_RESULT_BACKEND = "redis://localhost:6379/1"`</span> |<span dir='rtl'> • «آدرس <span dir='ltr'>`Result Backend`</span>». <span dir='ltr'>`/1`</span> = دیتابیس ۱. </span>|
| <span dir='ltr'>`CELERY_ACCEPT_CONTENT = ["json"]`</span> |<span dir='rtl'> • «فقط `JSON` قبول کن». `JSON` یه فرمت متنی امنه. </span>|
| <span dir='ltr'>`CELERY_TASK_SERIALIZER = "json"`</span> |<span dir='rtl'> • «تسک‌ها با `JSON` بسته‌بندی بشن». </span>|
| <span dir='ltr'>`CELERY_RESULT_SERIALIZER = "json"`</span> |<span dir='rtl'> • «نتایج با `JSON` ذخیره بشن». </span>|
| <span dir='ltr'>`CELERY_TIMEZONE = TIME_ZONE`</span> |<span dir='rtl'> • «همون منطقه‌ی زمانی `Django`» = <span dir='ltr'>`"Asia/Tehran"`</span>. </span>|
| <span dir='ltr'>`CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True`</span> |<span dir='rtl'> • «اگه در شروع به `Broker` وصل نشد، دوباره تلاش کن». </span>|
| <span dir='ltr'>`CELERY_TASK_QUEUES = (...)`</span> |<span dir='rtl'> • «لیست صف‌ها». پرانتز + کاما = «تاپل». </span>|
| <span dir='ltr'>`Queue("uploads"),`</span> |<span dir='rtl'> • **«صف آپلود»**. برای تسک‌های مربوط به آپلود (`finalize_upload`). </span>|
| <span dir='ltr'>`Queue("transcoding"),`</span> |<span dir='rtl'> • **«صف ترنسکد»**. برای تسک‌های ترنسکد (`transcode_video`, `transcode_quality`, `finalize_transcode`). </span>|
| <span dir='ltr'>`Queue("default"),`</span> |<span dir='rtl'> • «صف پیش‌فرض». </span>|
| <span dir='ltr'>`CELERY_TASK_DEFAULT_QUEUE = "default"`</span> |<span dir='rtl'> • «اگه تسکی صف مشخص نکرد، به `default` بفرست». </span>|
| <span dir='ltr'>`CELERY_TASK_ROUTES = {...}`</span> |<span dir='rtl'> • **«مسیریابی»**. دیکشنری: کلید = اسم تسک، مقدار = <span dir='ltr'>`{"queue": "..."}`</span>. </span>|
| <span dir='ltr'>`"videos.tasks.finalize_upload": {"queue": "uploads"}`</span> |<span dir='rtl'> • «تسک `finalize_upload` به صف `uploads`». </span>|
| <span dir='ltr'>`"videos.tasks.transcode_video": {"queue": "transcoding"}`</span> |<span dir='rtl'> • «تسک `transcode_video` به صف `transcoding`». </span>|
| <span dir='ltr'>`"videos.tasks.transcode_quality": {"queue": "transcoding"}`</span> |<span dir='rtl'> • «تسک `transcode_quality` به صف `transcoding`». </span>|
| <span dir='ltr'>`"videos.tasks.finalize_transcode": {"queue": "transcoding"}`</span> |<span dir='rtl'> • «تسک `finalize_transcode` به صف `transcoding`». </span>|
| <span dir='ltr'>`CELERY_WORKER_PREFETCH_MULTIPLIER = 1`</span> |<span dir='rtl'> • «هر `Worker` فقط یه تسک در لحظه برداره». جلوگیری از گم شدن تسک در صورت کرش. </span>|
| <span dir='ltr'>`CELERY_TASK_TRACK_STARTED = True`</span> |<span dir='rtl'> • «وضعیت `STARTED` (در حال اجرا) رو هم ثبت کن». </span>|
| <span dir='ltr'>`CELERY_TASK_ACKS_LATE = True`</span> |<span dir='rtl'> • **«تأیید تسک بعد از اجرا»**. اگه `Worker` کرش کنه، تسک به صف برمی‌گرده. </span>|
| <span dir='ltr'>`CELERY_RESULT_EXPIRES = 3600`</span> |<span dir='rtl'> • «نتایج بعد از ۱ ساعت (۳۶۰۰ ثانیه) پاک بشن». </span>|

</div>

<div align='right' dir='rtl'>

> 🔍 **مفهوم: MEDIA_ROOT و MEDIA_URL**
>
> <span dir='rtl'>**MEDIA_ROOT** = مسیر **فیزیکی** روی دیسک که فایل‌های آپلودی توش ذخیره می‌شن (مثل <span dir='ltr'>`C:\...\media\`</span>).</span> <br>
>
> <span dir='rtl'>**MEDIA_URL** = آدرس **URL** که مرورگر با اون به فایل‌ها دسترسی داره (مثل <span dir='ltr'>`/media/videos/originals/video_1.mp4`</span>).</span> <br>
>
> <span dir='rtl'>**مثال روزمره:** `MEDIA_ROOT` = انبار (فیزیکی)، `MEDIA_URL` = آدرس توی نقشه (برای مشتری).</span> <br>
>
> <span dir='rtl'>**تفاوت با <span dir='ltr'>`STATIC`</span>:** <span dir='ltr'>`STATIC`</span> برای فایل‌های **ثابت** پروژه (<span dir='ltr'>CSS</span>, <span dir='ltr'>JS</span>) — توسط توسعه‌دهنده ساخته می‌شن. `MEDIA` برای فایل‌های **آپلودی کاربر** — توسط کاربر ساخته می‌شن.</span> <br>

</div>

---

### 🔹 فایل ۵: `config/urls.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** نقشه‌ی `URL`های اصلی + **سرو کردن فایل‌های `media`** در حالت توسعه.</span> <br>

</div>

```python
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("django.contrib.auth.urls")),
    path("", include("videos.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from django.conf import settings`</span> |<span dir='rtl'> • «دسترسی به تنظیمات». </span>|
| <span dir='ltr'>`from django.conf.urls.static import static`</span> |<span dir='rtl'> • **«تابع `static`»** برای سرو کردن فایل‌های `media` در حالت توسعه. </span>|
| <span dir='ltr'>`from django.contrib import admin`</span> |<span dir='rtl'> • «پنل مدیریت `Django`». </span>|
| <span dir='ltr'>`from django.urls import include, path`</span> |<span dir='rtl'> • `path` = «تعریف مسیر». `include` = «وارد کردن `URL`های اپ دیگه». </span>|
| <span dir='ltr'>`urlpatterns = [`</span> |<span dir='rtl'> • «لیست الگوهای `URL`». </span>|
| <span dir='ltr'>`path("admin/", admin.site.urls),`</span> |<span dir='rtl'> • «<span dir='ltr'>`/admin/`</span> ← پنل ادمین». </span>|
| <span dir='ltr'>`path("accounts/", include("django.contrib.auth.urls")),`</span> |<span dir='rtl'> • «`URL`های آماده‌ی `auth`» (لاگین، لاگ‌اوت). </span>|
| <span dir='ltr'>`path("", include("videos.urls")),`</span> |<span dir='rtl'> • «بقیه‌ی `URL`ها ← از <span dir='ltr'>`videos/urls.py`</span>». `""` = «از ریشه». </span>|
| <span dir='ltr'>`]`</span> |<span dir='rtl'> • «بستن لیست». </span>|
| <span dir='ltr'>`if settings.DEBUG:`</span> |<span dir='rtl'> • **«فقط توی حالت توسعه (`DEBUG=True`)»**. </span>|
| <span dir='ltr'>`urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)`</span> |<span dir='rtl'> • **«به لیست مسیرها اضافه کن یه مسیر برای فایل‌های `media`»**.<br> • <span dir='ltr'>`+=`</span> = «اضافه کن».<br> • <span dir='ltr'>`static(...)`</span> = «تابع `static` که مسیرها رو می‌سازه».<br> • <span dir='ltr'>`settings.MEDIA_URL`</span> = «<span dir='ltr'>`/media/`</span>».<br> • <span dir='ltr'>`document_root=settings.MEDIA_ROOT`</span> = «مسیر فیزیکی».<br> • **چرا فقط در `DEBUG`؟** توی <span dir='ltr'>`production`</span>، `Django` این فایل‌ها رو سرو نمی‌کنه. به‌جاش `Nginx` یا `CDN` این کار رو می‌کنه — سریع‌تر و امن‌تر. </span>|

</div>

---

### 🔹 فایل ۶: `videos/apps.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** **اتصال سیگنال‌ها**. <span dir='ltr'>Django</span> وقتی آماده شد (<span dir='ltr'>`ready()`</span>), سیگنال‌ها رو import می‌کنه تا وصل بشن.</span> <br>

</div>

```python
from django.apps import AppConfig


class VideosConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "videos"

    def ready(self):
        from . import signals  # noqa: F401
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from django.apps import AppConfig`</span> |<span dir='rtl'> • `AppConfig` = «کلاس تنظیمات اپ». </span>|
| <span dir='ltr'>`class VideosConfig(AppConfig):`</span> |<span dir='rtl'> • «کلاس تنظیمات اپ `videos`». </span>|
| <span dir='ltr'>`default_auto_field = "django.db.models.BigAutoField"`</span> |<span dir='rtl'> • «نوع پیش‌فرض کلید اصلی». `BigAutoField` = «عدد صحیح بزرگ، خودکار». </span>|
| <span dir='ltr'>`name = "videos"`</span> |<span dir='rtl'> • «اسم اپ». باید با اسم پوشه یکی باشه. </span>|
| <span dir='ltr'>`def ready(self):`</span> |<span dir='rtl'> • **«وقتی `Django` آماده شد، این تابع صدا زده می‌شه»**. `ready` = «آماده». </span>|
| <span dir='ltr'>`from . import signals  # noqa: F401`</span> |<span dir='rtl'> • **«سیگنال‌ها رو import کن»**. این خط <span dir='ltr'>`@receiver`</span>ها رو اجرا می‌کنه.<br> • <span dir='ltr'>`# noqa: F401`</span> = «لینتر، این import استفاده‌نشده رو نادیده بگیر». </span>|

</div>

---

### 🔹 فایل ۷: `videos/models.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** **قلب داده‌ها**. سه مدل برای دامنه‌ی ویدئو.</span> <br>
<span dir='rtl'>**🎯 هدف هر مدل:**</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`Video`</span>** — ویدئو. یه ویدئو از <span dir='ltr'>`uploading`</span> ← <span dir='ltr'>`transcoding`</span> ← <span dir='ltr'>`published`</span> می‌ره.</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`VideoChunk`</span>** — یه تیکه‌ی آپلود‌شده. <span dir='ltr'>`unique_together(video, chunk_index)`</span> = **<span dir='ltr'>Idempotency</span> در سطح `DB`**.</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`VideoQuality`</span>** — یه کیفیت ترنسکد‌شده. <span dir='ltr'>`unique_together(video, quality_label)`</span> = **<span dir='ltr'>Idempotency</span>**.</span> <br>

</div>

```python
"""Video pipeline models: Video, VideoChunk, VideoQuality."""

from django.contrib.auth.models import User
from django.db import models


class Video(models.Model):
    """A video being uploaded and transcoded."""

    class Status(models.TextChoices):
        UPLOADING = "uploading", "Uploading"
        TRANSCODING = "transcoding", "Transcoding"
        PUBLISHED = "published", "Published"
        FAILED = "failed", "Failed"

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name="videos")
    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.UPLOADING
    )
    file_size = models.BigIntegerField(default=0)
    chunk_size = models.PositiveIntegerField(default=0)
    total_chunks = models.PositiveIntegerField(default=0)
    original_file = models.FileField(upload_to="videos/originals/", blank=True)
    published_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.title} ({self.status})"


class VideoChunk(models.Model):
    """A single uploaded chunk of a video."""

    video = models.ForeignKey(Video, on_delete=models.CASCADE, related_name="chunks")
    chunk_index = models.PositiveIntegerField()
    file = models.FileField(upload_to="videos/chunks/")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("video", "chunk_index")
        ordering = ["chunk_index"]

    def __str__(self):
        return f"Chunk {self.chunk_index} of video {self.video_id}"


class VideoQuality(models.Model):
    """One transcoded quality variant of a video."""

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        PROCESSING = "processing", "Processing"
        READY = "ready", "Ready"
        FAILED = "failed", "Failed"

    video = models.ForeignKey(Video, on_delete=models.CASCADE, related_name="qualities")
    quality_label = models.CharField(max_length=16)
    file = models.FileField(upload_to="videos/qualities/", blank=True)
    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.PENDING
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("video", "quality_label")
        ordering = ["quality_label"]

    def __str__(self):
        return f"{self.video_id} @ {self.quality_label} ({self.status})"
```

<div align='center' dir='rtl'>

| خط / مدل | تشریح |
|----------|-------|
| <span dir='ltr'>`from django.contrib.auth.models import User`</span> |<span dir='rtl'> • «مدل `User`». </span>|
| <span dir='ltr'>`from django.db import models`</span> |<span dir='rtl'> • «ابزار جدول». </span>|
| <span dir='ltr'>**`class Video(models.Model):`**</span> |<span dir='rtl'> • **«جدول ویدئوها»**. </span>|
| <span dir='ltr'>`class Status(models.TextChoices):`</span> |<span dir='rtl'> • «enum وضعیت». چهار حالت: <span dir='ltr'>`uploading`</span>, <span dir='ltr'>`transcoding`</span>, <span dir='ltr'>`published`</span>, <span dir='ltr'>`failed`</span>. </span>|
| <span dir='ltr'>`UPLOADING = "uploading", "Uploading"`</span> |<span dir='rtl'> • «در حال آپلود». مقدار <span dir='ltr'>`DB`</span> = <span dir='ltr'>`"uploading"`</span>، برچسب نمایش = <span dir='ltr'>`"Uploading"`</span>. </span>|
| <span dir='ltr'>`TRANSCODING = "transcoding", "Transcoding"`</span> |<span dir='rtl'> • «در حال ترنسکد». </span>|
| <span dir='ltr'>`PUBLISHED = "published", "Published"`</span> |<span dir='rtl'> • «منتشرشده». </span>|
| <span dir='ltr'>`FAILED = "failed", "Failed"`</span> |<span dir='rtl'> • «شکست‌خورده». </span>|
| <span dir='ltr'>`title = models.CharField(max_length=200)`</span> |<span dir='rtl'> • «عنوان ویدئو». `CharField` = «ستون متنی». `max_length=200` = «حداکثر ۲۰۰ کاراکتر». </span>|
| <span dir='ltr'>`description = models.TextField(blank=True)`</span> |<span dir='rtl'> • «توضیحات». `TextField` = «متن بلند چندخطی». `blank=True` = «می‌تونه خالی باشه». </span>|
| <span dir='ltr'>`owner = models.ForeignKey(User, ...)`</span> |<span dir='rtl'> • **«صاحب ویدئو»**. `ForeignKey` = «کلید خارجی». `on_delete=CASCADE` = «اگه کاربر حذف شد، ویدئوهاش هم حذف بشن». <span dir='ltr'>`related_name="videos"`</span> = «از سمت کاربر، `user.videos`». </span>|
| <span dir='ltr'>`status = models.CharField(..., default=Status.UPLOADING)`</span> |<span dir='rtl'> • «وضعیت». `default=Status.UPLOADING` = «پیش‌فرض: در حال آپلود». </span>|
| <span dir='ltr'>`file_size = models.BigIntegerField(default=0)`</span> |<span dir='rtl'> • **«حجم فایل (بایت)»**. `BigIntegerField` = «عدد صحیح بزرگ» (برای فایل‌های بزرگ). `default=0` = «پیش‌فرض صفر». </span>|
| <span dir='ltr'>`chunk_size = models.PositiveIntegerField(default=0)`</span> |<span dir='rtl'> • **«اندازه‌ی هر تیکه (بایت)»**. `PositiveIntegerField` = «عدد صحیح مثبت». </span>|
| <span dir='ltr'>`total_chunks = models.PositiveIntegerField(default=0)`</span> |<span dir='rtl'> • **«تعداد کل تیکه‌ها»**. </span>|
| <span dir='ltr'>`original_file = models.FileField(upload_to="videos/originals/", blank=True)`</span> |<span dir='rtl'> • **«فایل اصلی ترکیب‌شده»**. `FileField` = «فیلد فایل». <span dir='ltr'>`upload_to="videos/originals/"`</span> = «کجا ذخیره بشه». `blank=True` = «اول خالیه». </span>|
| <span dir='ltr'>`published_at = models.DateTimeField(null=True, blank=True)`</span> |<span dir='rtl'> • «زمان انتشار». اول خالیه. </span>|
| <span dir='ltr'>`created_at = models.DateTimeField(auto_now_add=True)`</span> |<span dir='rtl'> • «زمان ساخت». `auto_now_add=True` = «هنگام ساخت ردیف، زمان الان رو بذار». </span>|
| <span dir='ltr'>`class Meta: ordering = ["-created_at"]`</span> |<span dir='rtl'> • «جدیدترین اول». `-` = «نزولی». </span>|
| <span dir='ltr'>`def __str__(self): return f"{self.title} ({self.status})"`</span> |<span dir='rtl'> • «نمایش: مثلاً <span dir='ltr'>`"My Video (uploading)"`</span>». </span>|
| <span dir='ltr'>**`class VideoChunk(models.Model):`**</span> |<span dir='rtl'> • **«جدول تیکه‌ها»**. </span>|
| <span dir='ltr'>`video = models.ForeignKey(Video, ...)`</span> |<span dir='rtl'> • «ویدئوی مربوطه». <span dir='ltr'>`related_name="chunks"`</span> = «از سمت ویدئو، `video.chunks`». </span>|
| <span dir='ltr'>`chunk_index = models.PositiveIntegerField()`</span> |<span dir='rtl'> • **«شماره‌ی تیکه»**. از ۰ شروع می‌شه. </span>|
| <span dir='ltr'>`file = models.FileField(upload_to="videos/chunks/")`</span> |<span dir='rtl'> • **«فایل تیکه»**. </span>|
| <span dir='ltr'>`created_at = models.DateTimeField(auto_now_add=True)`</span> |<span dir='rtl'> • «زمان ساخت». </span>|
| <span dir='ltr'>`class Meta: unique_together = ("video", "chunk_index")`</span> |<span dir='rtl'> • **«قید یکتایی ترکیبی»**. یعنی «هر ویدئو، برای هر شماره‌ی تیکه، فقط یه ردیف». اگه تیکه دوبار آپلود بشه، دوباره ساخته نمی‌شه ← **Idempotency**. </span>|
| <span dir='ltr'>`ordering = ["chunk_index"]`</span> |<span dir='rtl'> • «مرتب بر اساس شماره‌ی تیکه». </span>|
| <span dir='ltr'>`def __str__(self): return f"Chunk {self.chunk_index} of video {self.video_id}"`</span> |<span dir='rtl'> • «نمایش». </span>|
| <span dir='ltr'>**`class VideoQuality(models.Model):`**</span> |<span dir='rtl'> • **«جدول کیفیت‌های ترنسکد»**. </span>|
| <span dir='ltr'>`class Status(models.TextChoices):`</span> |<span dir='rtl'> • «enum وضعیت». چهار حالت: <span dir='ltr'>`pending`</span>, <span dir='ltr'>`processing`</span>, <span dir='ltr'>`ready`</span>, <span dir='ltr'>`failed`</span>. </span>|
| <span dir='ltr'>`PENDING = "pending", "Pending"`</span> |<span dir='rtl'> • «در انتظار». </span>|
| <span dir='ltr'>`PROCESSING = "processing", "Processing"`</span> |<span dir='rtl'> • «در حال پردازش». </span>|
| <span dir='ltr'>`READY = "ready", "Ready"`</span> |<span dir='rtl'> • «آماده». </span>|
| <span dir='ltr'>`FAILED = "failed", "Failed"`</span> |<span dir='rtl'> • «شکست‌خورده». </span>|
| <span dir='ltr'>`video = models.ForeignKey(Video, ...)`</span> |<span dir='rtl'> • «ویدئوی مربوطه». <span dir='ltr'>`related_name="qualities"`</span> = «از سمت ویدئو، `video.qualities`». </span>|
| <span dir='ltr'>`quality_label = models.CharField(max_length=16)`</span> |<span dir='rtl'> • **«اسم کیفیت»** (مثل <span dir='ltr'>`"1080p"`</span>, <span dir='ltr'>`"720p"`</span>, <span dir='ltr'>`"480p"`</span>). </span>|
| <span dir='ltr'>`file = models.FileField(upload_to="videos/qualities/", blank=True)`</span> |<span dir='rtl'> • **«فایل ترنسکد‌شده»**. اول خالیه. </span>|
| <span dir='ltr'>`status = models.CharField(..., default=Status.PENDING)`</span> |<span dir='rtl'> • «وضعیت». `default=Status.PENDING` = «پیش‌فرض: در انتظار». </span>|
| <span dir='ltr'>`created_at = models.DateTimeField(auto_now_add=True)`</span> |<span dir='rtl'> • «زمان ساخت». </span>|
| <span dir='ltr'>`class Meta: unique_together = ("video", "quality_label")`</span> |<span dir='rtl'> • **«قید یکتایی ترکیبی»**. «هر ویدئو، برای هر کیفیت، فقط یه `VideoQuality`». جلوگیری از ترنسکد تکراری. </span>|
| <span dir='ltr'>`ordering = ["quality_label"]`</span> |<span dir='rtl'> • «مرتب بر اساس اسم کیفیت». </span>|
| <span dir='ltr'>`def __str__(self): return f"{self.video_id} @ {self.quality_label} ({self.status})"`</span> |<span dir='rtl'> • «نمایش: مثلاً <span dir='ltr'>`"1 @ 1080p (ready)"`</span>». </span>|

</div>

<div align='right' dir='rtl'>

> 🔍 **مفهوم: `FileField` و `upload_to`**
>
> <span dir='rtl'>**`FileField`** = یه ستون توی `DB` که **مسیر** فایل رو نگه می‌داره، و خود **فایل** روی **دیسک** ذخیره می‌شه (توی `MEDIA_ROOT`).</span> <br>
>
> <span dir='rtl'>**<span dir='ltr'>`upload_to="videos/originals/"`</span>** = فایل‌ها توی پوشه‌ی <span dir='ltr'>`media/videos/originals/`</span> ذخیره می‌شن.</span> <br>
>
> <span dir='rtl'>**مثال:** `video.original_file.path` = مسیر فیزیکی روی دیسک. `video.original_file.url` = آدرس `URL` (مثل <span dir='ltr'>`/media/videos/originals/video_1.mp4`</span>).</span> <br>

> 🔍 **مفهوم: Idempotency با `unique_together`**
>
> <span dir='rtl'>**Idempotency** = «اگه یه عملیات چند بار اجرا بشه، همون نتیجه‌ی یک بار رو بده».</span> <br>
>
> <span dir='rtl'>**مثال روزمره:** «حساب من رو روی ۱۰۰۰ بذار» = idempotent (دو بار اجرا کنی، باز ۱۰۰۰). ولی «۱۰۰۰ اضافه کن» = غیر idempotent (دو بار کنی، ۲۰۰۰).</span> <br>
>
> <span dir='rtl'>**توی این پروژه:** <span dir='ltr'>`unique_together = ("video", "chunk_index")`</span> روی `VideoChunk`. اگه تیکه دوبار آپلود بشه، `get_or_create` می‌گه «قبلاً بود» ← ردیف جدید ساخته نمی‌شه.</span> <br>

</div>

---

### 🔹 فایل ۸: `videos/admin.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** ثبت مدل‌ها در پنل ادمین (برای دیباگ).</span> <br>

</div>

```python
from django.contrib import admin

from .models import Video, VideoChunk, VideoQuality


@admin.register(Video)
class VideoAdmin(admin.ModelAdmin):
    list_display = ("title", "owner", "status", "file_size", "total_chunks", "created_at")
    list_filter = ("status",)
    search_fields = ("title", "owner__username")


@admin.register(VideoChunk)
class VideoChunkAdmin(admin.ModelAdmin):
    list_display = ("video", "chunk_index", "created_at")
    list_filter = ("video",)


@admin.register(VideoQuality)
class VideoQualityAdmin(admin.ModelAdmin):
    list_display = ("video", "quality_label", "status", "created_at")
    list_filter = ("status", "quality_label")
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from django.contrib import admin`</span> |<span dir='rtl'> • «ابزار ادمین». </span>|
| <span dir='ltr'>`from .models import Video, VideoChunk, VideoQuality`</span> |<span dir='rtl'> • «سه مدل از `models.py` همین پوشه». </span>|
| <span dir='ltr'>`@admin.register(Video)`</span> |<span dir='rtl'> • **«این کلاس رو به پنل ادمین ثبت کن»**. </span>|
| <span dir='ltr'>`list_display = ("title", "owner", "status", "file_size", "total_chunks", "created_at")`</span> |<span dir='rtl'> • «ستون‌های جدول توی پنل ادمین». </span>|
| <span dir='ltr'>`list_filter = ("status",)`</span> |<span dir='rtl'> • «فیلترهای کنار جدول». </span>|
| <span dir='ltr'>`search_fields = ("title", "owner__username")`</span> |<span dir='rtl'> • «فیلدهای جستجو». <span dir='ltr'>`owner__username`</span> = «از <span dir='ltr'>FK</span> `owner`، فیلد `username`». </span>|
| <span dir='ltr'>`@admin.register(VideoChunk)`</span> |<span dir='rtl'> • «ثبت `VideoChunk`». </span>|
| <span dir='ltr'>`list_display = ("video", "chunk_index", "created_at")`</span> |<span dir='rtl'> • «ستون‌های جدول». </span>|
| <span dir='ltr'>`list_filter = ("video",)`</span> |<span dir='rtl'> • «فیلتر بر اساس ویدئو». </span>|
| <span dir='ltr'>`@admin.register(VideoQuality)`</span> |<span dir='rtl'> • «ثبت `VideoQuality`». </span>|
| <span dir='ltr'>`list_display = ("video", "quality_label", "status", "created_at")`</span> |<span dir='rtl'> • «ستون‌های جدول». </span>|
| <span dir='ltr'>`list_filter = ("status", "quality_label")`</span> |<span dir='rtl'> • «فیلترها». </span>|

</div>

---

### 🔹 فایل ۹: `videos/signals.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** **دو سیگنال**: (۱) پاک‌سازی فایل تیکه‌ها موقع حذف (۲) <span dir='ltr'>DLQ</span> برای تسک‌های fail شده.</span> <br>

</div>

```python
"""Signals: cleanup chunk files on delete + DLQ."""

from celery.signals import task_failure
from django.db.models.signals import post_delete
from django.dispatch import receiver

from .models import VideoChunk


@receiver(post_delete, sender=VideoChunk)
def delete_chunk_file(sender, instance, **kwargs):
    if instance.file:
        try:
            instance.file.delete(save=False)
        except Exception:
            pass


@task_failure.connect
def on_task_failure(sender=None, task_id=None, exception=None, **kwargs):
    if sender is None or exception is None:
        return
    from .tasks import push_failure_to_dlq
    push_failure_to_dlq(sender.name, task_id or "", exception)
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from celery.signals import task_failure`</span> |<span dir='rtl'> • **«سیگنال `task_failure`»**. هر بار تسکی fail شد، این سیگنال ارسال می‌شه. </span>|
| <span dir='ltr'>`from django.db.models.signals import post_delete`</span> |<span dir='rtl'> • **«سیگنال `post_delete`»**. بعد از حذف هر ردیف از `DB`، این سیگنال ارسال می‌شه. </span>|
| <span dir='ltr'>`from django.dispatch import receiver`</span> |<span dir='rtl'> • **«دکوراتور <span dir='ltr'>`@receiver`</span>»**. برای اتصال به سیگنال. </span>|
| <span dir='ltr'>`from .models import VideoChunk`</span> |<span dir='rtl'> • «مدل `VideoChunk`». </span>|
| <span dir='ltr'>`@receiver(post_delete, sender=VideoChunk)`</span> |<span dir='rtl'> • **«این تابع رو به سیگنال `post_delete` روی `VideoChunk` وصل کن»**. `sender=VideoChunk` = «فقط وقتی `VideoChunk` حذف شد». </span>|
| <span dir='ltr'>`def delete_chunk_file(sender, instance, **kwargs):`</span> |<span dir='rtl'> • «تابع handler». <span dir='ltr'>`sender`</span> = «مدل». `instance` = «ردیف حذف‌شده». <span dir='ltr'>`**kwargs`</span> = «بقیه‌ی پارامترها». </span>|
| <span dir='ltr'>`if instance.file:`</span> |<span dir='rtl'> • «اگه فایل داشت...». </span>|
| <span dir='ltr'>`try: instance.file.delete(save=False)`</span> |<span dir='rtl'> • «...فایل رو حذف کن». `save=False` = «خود ردیف رو دست نزن، فقط فایل». </span>|
| <span dir='ltr'>`except Exception: pass`</span> |<span dir='rtl'> • «اگه خطا، نادیده بگیر». </span>|
| <span dir='ltr'>`@task_failure.connect`</span> |<span dir='rtl'> • **«به سیگنال `task_failure` وصل شو»**. هر بار تسکی fail شد، این تابع صدا زده می‌شه. </span>|
| <span dir='ltr'>`def on_task_failure(sender=None, task_id=None, exception=None, **kwargs):`</span> |<span dir='rtl'> • «پارامترهای سیگنال». `sender` = «تسک». `task_id` = «شناسه». `exception` = «خطا». </span>|
| <span dir='ltr'>`if sender is None or exception is None: return`</span> |<span dir='rtl'> • «اگه اطلاعات کافی نبود، برگرد». **محافظت.** </span>|
| <span dir='ltr'>`from .tasks import push_failure_to_dlq`</span> |<span dir='rtl'> • «import داخل تابع» — جلوگیری از `circular import`. </span>|
| <span dir='ltr'>`push_failure_to_dlq(sender.name, task_id or "", exception)`</span> |<span dir='rtl'> • «برو به `DLQ`». <span dir='ltr'>`task_id or ""`</span> = «اگه `None` بود، رشته خالی». </span>|

</div>

<div align='right' dir='rtl'>

> 🔍 **مفهوم: Signal (سیگنال)**
>
> <span dir='rtl'>**Signal** = «رویداد». `Django` وقتی یه واقعه رخ بده، یه **سیگنال** می‌فرسته. هر کدی که بهش «گوش بده»، مطلع می‌شه.</span> <br>
>
> <span dir='rtl'>**مثال روزمره:** آژیر آتش‌نشانی. آژیر یه **سیگنال**ه. هر کسی که صداش رو بشنوه (گوش بده)، واکنش نشون می‌ده.</span> <br>
>
> <span dir='rtl'>**توی این پروژه:** با `post_delete` روی `VideoChunk`، وقتی ردیف حذف شد، فایل هم پاک می‌شه. با `task_failure`، خطاها به `DLQ` می‌رن.</span> <br>

</div>

---

### 🔹 فایل ۱۰: `videos/services/redis_client.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** **کلاینت مشترک `Redis`**. همه‌ی سرویس‌ها (<span dir='ltr'>`lock`</span>، <span dir='ltr'>`progress`</span>) از این استفاده می‌کنن تا کلاینت تکراری نسازن.</span> <br>

</div>

```python
"""Shared Redis client."""

import redis
from django.conf import settings


def get_redis() -> redis.Redis:
    return redis.Redis.from_url(settings.CELERY_BROKER_URL, decode_responses=True)
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`import redis`</span> |<span dir='rtl'> • **«کلاینت `Redis` برای پایتون»**. </span>|
| <span dir='ltr'>`from django.conf import settings`</span> |<span dir='rtl'> • «تنظیمات پروژه». </span>|
| <span dir='ltr'>`def get_redis() -> redis.Redis:`</span> |<span dir='rtl'> • «تابع برگرداندن کلاینت». <span dir='ltr'>`-> redis.Redis`</span> = «خروجی: کلاینت `Redis`». </span>|
| <span dir='ltr'>`return redis.Redis.from_url(settings.CELERY_BROKER_URL, decode_responses=True)`</span> |<span dir='rtl'> • `from_url` = «از `URL`».<br> • <span dir='ltr'>`settings.CELERY_BROKER_URL`</span> = «<span dir='ltr'>`redis://localhost:6379/0`</span>».<br> • `decode_responses=True` = «بایت‌ها رو خودکار به متن تبدیل کن». بدون این، <span dir='ltr'>`r.get("k")`</span> می‌ده <span dir='ltr'>`b"v"`</span> نه <span dir='ltr'>`"v"`</span>. </span>|

</div>

---

### 🔹 فایل ۱۱: `videos/services/lock.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** **Distributed Lock** — جلوگیری از ترنسکد همزمان یه ویدئو. اگه دو `Worker` هم‌زمان بخوان یه ویدئو رو ترنسکد کنن، فقط یکی برنده بشه.</span> <br>

</div>

```python
"""Distributed lock per video (prevents double-transcode)."""

from django.conf import settings

from .redis_client import get_redis


def acquire(video_id: int) -> bool:
    client = get_redis()
    return bool(
        client.set(
            f"videos:lock:{video_id}",
            "1",
            nx=True,
            ex=settings.VIDEO_LOCK_TTL,
        )
    )


def release(video_id: int) -> None:
    client = get_redis()
    client.delete(f"videos:lock:{video_id}")
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from django.conf import settings`</span> |<span dir='rtl'> • «تنظیمات». </span>|
| <span dir='ltr'>`from .redis_client import get_redis`</span> |<span dir='rtl'> • «اتصال `Redis`». </span>|
| <span dir='ltr'>`def acquire(video_id: int) -> bool:`</span> |<span dir='rtl'> • «گرفتن قفل». `video_id` = «شناسه‌ی ویدئو». </span>|
| <span dir='ltr'>`client = get_redis()`</span> |<span dir='rtl'> • «اتصال». </span>|
| <span dir='ltr'>`return bool(client.set(...))`</span> |<span dir='rtl'> • «`SET` با `NX` و `EX`» — یه دستور اتمیک.<br> • `nx=True` = «فقط اگه وجود نداره».<br> • <span dir='ltr'>`ex=600`</span> = «<span dir='ltr'>`TTL`</span> ۶۰۰ ثانیه (۱۰ دقیقه)».<br> • <span dir='ltr'>`bool()`</span> = «به `True/False` تبدیل کن». </span>|
| <span dir='ltr'>`f"videos:lock:{video_id}"`</span> |<span dir='rtl'> • «اسم کلید». مثلاً <span dir='ltr'>`videos:lock:1`</span>. </span>|
| <span dir='ltr'>`def release(video_id: int) -> None:`</span> |<span dir='rtl'> • «آزاد کردن قفل». </span>|
| <span dir='ltr'>`client.delete(f"videos:lock:{video_id}")`</span> |<span dir='rtl'> • «حذف کلید». </span>|

</div>

<div align='right' dir='rtl'>

> 🔍 **مفهوم: Distributed Lock**
>
> <span dir='rtl'>**Distributed Lock** = «قفلی که همه‌ی `Worker`ها می‌بیننش».</span> <br>
>
> <span dir='rtl'>**مشکل:** دو تا `Worker` هم‌زمان سعی می‌کنن یه ویدئو رو ترنسکد کنن. هر دو `transcode_quality` رو صدا می‌زنن. **کدوم یکی برنده می‌شه؟**</span> <br>
>
> <span dir='rtl'>**راه‌حل:** قبل از ترنسکد، هر `Worker` سعی می‌کنه قفل بگیره. **فقط یکی موفق می‌شه.**</span> <br>
>
> <span dir='rtl'>**چرا `TTL`؟** اگه `Worker` کرش کنه و قفل رو آزاد نکنه، **برای همیشه قفل می‌مونه**. با `ex=600`، بعد از ۱۰ دقیقه خودکار باز می‌شه.</span> <br>

</div>

---

### 🔹 فایل ۱۲: `videos/services/progress.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** **Redis Hash برای پیشرفت ترنسکد**. هر ویدئو یه `Hash` داره: <span dir='ltr'>`transcoded`</span>, <span dir='ltr'>`total`</span>, <span dir='ltr'>`status`</span>.</span> <br>
<span dir='rtl'>**🎯 هدف هر تابع:**</span> <br>
<span dir='rtl'>• **`start`** — شروع: `Hash` رو با <span dir='ltr'>`transcoded=0`</span>, <span dir='ltr'>`total=N`</span>, <span dir='ltr'>`status="transcoding"`</span> مقداردهی می‌کنه.</span> <br>
<span dir='rtl'>• **`increment`** — افزایش `transcoded`. **اتمیک** با `HINCRBY`.</span> <br>
<span dir='rtl'>• **`finish`** — علامت پایان: <span dir='ltr'>`status="finished"`</span>.</span> <br>
<span dir='rtl'>• **`get`** — خوندن همه‌ی فیلدها. برای API status.</span> <br>

</div>

```python
"""Redis Hash for transcode progress."""

from .redis_client import get_redis


def _key(video_id: int) -> str:
    return f"videos:progress:{video_id}"


def start(video_id: int, total: int) -> None:
    client = get_redis()
    client.hset(
        _key(video_id),
        mapping={"transcoded": 0, "total": total, "status": "transcoding"},
    )
    client.expire(_key(video_id), 3600)


def increment(video_id: int) -> None:
    client = get_redis()
    client.hincrby(_key(video_id), "transcoded", 1)


def finish(video_id: int) -> None:
    client = get_redis()
    client.hset(_key(video_id), "status", "finished")


def get(video_id: int) -> dict:
    client = get_redis()
    return client.hgetall(_key(video_id))
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from .redis_client import get_redis`</span> |<span dir='rtl'> • «اتصال `Redis`». </span>|
| <span dir='ltr'>`def _key(video_id: int) -> str:`</span> |<span dir='rtl'> • «اسم کلید». `_` = «داخلی، از بیرون صداش نزن». </span>|
| <span dir='ltr'>`return f"videos:progress:{video_id}"`</span> |<span dir='rtl'> • «مثلاً <span dir='ltr'>`videos:progress:1`</span>». </span>|
| <span dir='ltr'>`def start(video_id: int, total: int) -> None:`</span> |<span dir='rtl'> • «شروع آمار». `total` = «تعداد کل کیفیت‌ها». </span>|
| <span dir='ltr'>`client = get_redis()`</span> |<span dir='rtl'> • «اتصال». </span>|
| <span dir='ltr'>`client.hset(_key(video_id), mapping={...})`</span> |<span dir='rtl'> • **«ذخیره‌ی چند فیلد در `Hash`»**.<br> • <span dir='ltr'>`hset`</span> = «چند فیلد ذخیره کن».<br> • <span dir='ltr'>`mapping`</span> = «دیکشنری».<br> • <span dir='ltr'>`transcoded=0`</span> = «۰ تا ترنسکد شده».<br> • <span dir='ltr'>`total=N`</span> = «کل N تا».<br> • <span dir='ltr'>`status="transcoding"`</span> = «در حال اجرا». </span>|
| <span dir='ltr'>`client.expire(_key(video_id), 3600)`</span> |<span dir='rtl'> • «<span dir='ltr'>`TTL`</span> ۱ ساعت». اگه دیگه استفاده نشد، پاک بشه. </span>|
| <span dir='ltr'>`def increment(video_id: int) -> None:`</span> |<span dir='rtl'> • «افزایش شمارنده». </span>|
| <span dir='ltr'>`client.hincrby(_key(video_id), "transcoded", 1)`</span> |<span dir='rtl'> • **«<span dir='ltr'>`HINCRBY`</span> = افزایش فیلد»**. <span dir='ltr'>`+1`</span> روی `transcoded`. **اتمیک** — دو `Worker` هم‌زمان، تداخل نمی‌کنن. </span>|
| <span dir='ltr'>`def finish(video_id: int) -> None:`</span> |<span dir='rtl'> • «پایان». </span>|
| <span dir='ltr'>`client.hset(_key(video_id), "status", "finished")`</span> |<span dir='rtl'> • «تنظیم وضعیت». </span>|
| <span dir='ltr'>`def get(video_id: int) -> dict:`</span> |<span dir='rtl'> • «گرفتن آمار». </span>|
| <span dir='ltr'>`return client.hgetall(_key(video_id))`</span> |<span dir='rtl'> • **«همه‌ی فیلدها»**. دیکشنری برمی‌گردونه. </span>|

</div>

---

### 🔹 فایل ۱۳: `videos/services/ffmpeg_runner.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** **FFmpeg Wrapper** — ترنسکد ویدئو با `imageio-ffmpeg`.</span> <br>
<span dir='rtl'>**🎯 هدف توابع:**</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`get_ffmpeg_exe()`</span>** — مسیر باینری `FFmpeg` رو برمی‌گردونه.</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`transcode(input_path, output_path, height)`</span>** — ویدئو رو به ارتفاع `height` ترنسکد می‌کنه.</span> <br>

</div>

```python
"""FFmpeg wrapper for transcoding via imageio-ffmpeg."""

import subprocess
from pathlib import Path

import imageio_ffmpeg


def get_ffmpeg_exe() -> str:
    """Return path to the bundled FFmpeg binary."""
    return imageio_ffmpeg.get_ffmpeg_exe()


def transcode(input_path: str, output_path: str, height: int) -> None:
    """Transcode input video to `height` using H.264 + AAC."""
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    ffmpeg = get_ffmpeg_exe()
    cmd = [
        ffmpeg,
        "-y",
        "-i", input_path,
        "-vf", f"scale=-2:{height}",
        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-c:a", "aac",
        output_path,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        tail = (result.stderr or "")[-500:]
        raise RuntimeError(f"FFmpeg failed: {tail}")
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`import subprocess`</span> |<span dir='rtl'> • **«ماژول `subprocess`»**. برای اجرای برنامه‌های بیرونی (مثل `FFmpeg`) از داخل پایتون. </span>|
| <span dir='ltr'>`from pathlib import Path`</span> |<span dir='rtl'> • «`Path`» برای کار با مسیرها. </span>|
| <span dir='ltr'>`import imageio_ffmpeg`</span> |<span dir='rtl'> • **«پکیج <span dir='ltr'>`imageio-ffmpeg`</span>»**. `FFmpeg` باندل‌شده رو نصب می‌کنه. </span>|
| <span dir='ltr'>`def get_ffmpeg_exe() -> str:`</span> |<span dir='rtl'> • «تابع برگرداندن مسیر باینری `FFmpeg`». </span>|
| <span dir='ltr'>`return imageio_ffmpeg.get_ffmpeg_exe()`</span> |<span dir='rtl'> • **«مسیر باینری رو بگیر»**. مثلاً <span dir='ltr'>`C:\Users\...\ffmpeg-win64.exe`</span>. </span>|
| <span dir='ltr'>`def transcode(input_path: str, output_path: str, height: int) -> None:`</span> |<span dir='rtl'> • «تابع ترنسکد». <span dir='ltr'>`input_path`</span> = «مسیر ورودی». <span dir='ltr'>`output_path`</span> = «مسیر خروجی». <span dir='ltr'>`height`</span> = «ارتفاع هدف (مثلاً ۷۲۰)». </span>|
| <span dir='ltr'>`Path(output_path).parent.mkdir(parents=True, exist_ok=True)`</span> |<span dir='rtl'> • «پوشه‌ی خروجی رو بساز اگه نیست». `parents=True` = «پوشه‌های والد رو هم بساز». `exist_ok=True` = «اگه بود، خطا نده». </span>|
| <span dir='ltr'>`ffmpeg = get_ffmpeg_exe()`</span> |<span dir='rtl'> • «مسیر باینری `FFmpeg`». </span>|
| <span dir='ltr'>`cmd = [...]`</span> |<span dir='rtl'> • **«لیست آرگومان‌های `FFmpeg`»**. </span>|
| <span dir='ltr'>`ffmpeg,`</span> |<span dir='rtl'> • «خود برنامه». </span>|
| <span dir='ltr'>`"-y",`</span> |<span dir='rtl'> • **«<span dir='ltr'>`-y`</span> = <span dir='ltr'>Overwrite</span>»**. اگه فایل خروجی وجود داشت، بازنویسی کن (بدون پرسیدن). </span>|
| <span dir='ltr'>`"-i", input_path,`</span> |<span dir='rtl'> • **«<span dir='ltr'>`-i`</span> = <span dir='ltr'>Input</span>»**. فایل ورودی. </span>|
| <span dir='ltr'>`"-vf", f"scale=-2:{height}",`</span> |<span dir='rtl'> • **«<span dir='ltr'>`-vf`</span> = <span dir='ltr'>Video Filter</span>»**. <span dir='ltr'>`scale=-2:{height}`</span> = «تغییر اندازه به ارتفاع `height`، عرض خودکار». <span dir='ltr'>`-2`</span> = «عرض باید مضرب ۲ باشه» (الزام <span dir='ltr'>`libx264`</span>). </span>|
| <span dir='ltr'>`"-c:v", "libx264",`</span> |<span dir='rtl'> • **«<span dir='ltr'>`-c:v`</span> = <span dir='ltr'>Codec Video</span>»**. <span dir='ltr'>`libx264`</span> = «کدک <span dir='ltr'>H.264</span>» — استاندارد صنعت. </span>|
| <span dir='ltr'>`"-preset", "ultrafast",`</span> |<span dir='rtl'> • **«<span dir='ltr'>`-preset`</span> = <span dir='ltr'>Preset</span>»**. <span dir='ltr'>`ultrafast`</span> = «سریع‌ترین حالت» (کیفیت کمتر، سرعت ۳ تا ۵ برابر). برای `dev`. در <span dir='ltr'>`production`</span> ← <span dir='ltr'>`veryfast`</span> یا <span dir='ltr'>`medium`</span>. </span>|
| <span dir='ltr'>`"-c:a", "aac",`</span> |<span dir='rtl'> • **«<span dir='ltr'>`-c:a`</span> = <span dir='ltr'>Codec Audio</span>»**. <span dir='ltr'>`aac`</span> = «کدک AAC» — استاندارد صدا. </span>|
| <span dir='ltr'>`output_path,`</span> |<span dir='rtl'> • «مسیر خروجی». </span>|
| <span dir='ltr'>`result = subprocess.run(cmd, capture_output=True, text=True)`</span> |<span dir='rtl'> • **«اجرای `FFmpeg`»**.<br> • `capture_output=True` = «خروجی رو بگیر (به‌جای چاپ توی ترمینال)».<br> • `text=True` = «به‌صورت متن». </span>|
| <span dir='ltr'>`if result.returncode != 0:`</span> |<span dir='rtl'> • «اگه کد خروج صفر نبود (یعنی خطا)...». </span>|
| <span dir='ltr'>`tail = (result.stderr or "")[-500:]`</span> |<span dir='rtl'> • «۵۰۰ کاراکتر آخر خطا». <span dir='ltr'>`-500:`</span> = «۵۰۰ تای آخر». </span>|
| <span dir='ltr'>`raise RuntimeError(f"FFmpeg failed: {tail}")`</span> |<span dir='rtl'> • «`RuntimeError` با پیام خطا بنداز». `autoretry_for` می‌گیره‌ش. </span>|

</div>

---

### 🔹 فایل ۱۴: `videos/tasks.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** **قلب پروژه**. چهار تسک اصلی که کل `pipeline` رو می‌سازن.</span> <br>
<span dir='rtl'>**🎯 هدف هر تسک:**</span> <br>
<span dir='rtl'>• **`finalize_upload`** — بعد از همه‌ی تیکه‌ها: انتقال اتمیک <span dir='ltr'>`uploading`</span> ← <span dir='ltr'>`transcoding`</span>، ترکیب تیکه‌ها به `original_file`، پاک کردن تیکه‌ها، سپس `transcode_video`.</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`transcode_video`</span>** — <span dir='ltr'>`Chord`</span>: <span dir='ltr'>`fan-out`</span> به همه‌ی کیفیت‌ها + <span dir='ltr'>`finalize_transcode`</span> <span dir='ltr'>callback</span>. <span dir='ltr'>`Progress`</span> رو هم `start` می‌کنه.</span> <br>
<span dir='rtl'>• **`transcode_quality`** — ترنسکد یه کیفیت با <span dir='ltr'>`FFmpeg`</span> (<span dir='ltr'>idempotent</span>، <span dir='ltr'>lock</span>، <span dir='ltr'>retry</span>).</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`finalize_transcode`</span>** — <span dir='ltr'>`Chord callback`</span>: ویدئو رو `published` کن، lock رو آزاد کن.</span> <br>
<span dir='rtl'>**تابع کمکی `push_failure_to_dlq`:** خطاها رو به لیست `videos:dlq` توی `Redis` می‌فرسته.</span> <br>

</div>

```python
"""Celery tasks for the video pipeline."""

import logging
from pathlib import Path

from celery import chord, shared_task
from django.conf import settings
from django.utils import timezone

from .models import Video, VideoQuality
from .services import ffmpeg_runner, lock, progress

logger = logging.getLogger(__name__)


@shared_task
def finalize_upload(video_id: int) -> str:
    """Combine chunks into the original file, then dispatch transcode."""
    # Atomic transition — only one worker wins
    updated = Video.objects.filter(
        pk=video_id, status=Video.Status.UPLOADING
    ).update(status=Video.Status.TRANSCODING)
    if not updated:
        return f"Video {video_id} not in uploading state"

    try:
        video = Video.objects.get(pk=video_id)
        chunks = video.chunks.order_by("chunk_index")
        if chunks.count() != video.total_chunks:
            raise ValueError(
                f"Incomplete: {chunks.count()}/{video.total_chunks} chunks"
            )

        originals_dir = Path(settings.MEDIA_ROOT) / "videos" / "originals"
        originals_dir.mkdir(parents=True, exist_ok=True)
        original_path = originals_dir / f"video_{video_id}.mp4"

        with open(original_path, "wb") as out:
            for chunk in chunks:
                with open(chunk.file.path, "rb") as cf:
                    out.write(cf.read())

        video.original_file.name = f"videos/originals/video_{video_id}.mp4"
        video.save(update_fields=["original_file"])

        # Cleanup chunks (deleting rows also deletes files via signal)
        chunks.delete()

        transcode_video.delay(video_id)
        return f"Video {video_id} finalized"
    except Exception:
        # Revert status so user can retry
        Video.objects.filter(pk=video_id).update(status=Video.Status.UPLOADING)
        logger.exception("finalize_upload failed for %s", video_id)
        raise


@shared_task(bind=True)
def transcode_video(self, video_id: int) -> str:
    """Chord: fan out to all qualities, then finalize."""
    try:
        video = Video.objects.get(pk=video_id)
    except Video.DoesNotExist:
        return f"Video {video_id} not found"

    if not lock.acquire(video_id):
        return f"Video {video_id}: transcode already in progress"

    qualities = list(settings.VIDEO_QUALITIES.keys())
    for q in qualities:
        VideoQuality.objects.get_or_create(video=video, quality_label=q)

    progress.start(video_id, total=len(qualities))

    header = [transcode_quality.s(video_id, q) for q in qualities]
    chord(header)(finalize_transcode.s(video_id))

    return f"Dispatched {len(qualities)} qualities for {video_id}"


@shared_task(
    bind=True,
    autoretry_for=(Exception,),
    max_retries=2,
    retry_backoff=True,
    acks_late=True,
)
def transcode_quality(self, video_id: int, quality_label: str) -> str:
    """Transcode one quality."""
    try:
        video = Video.objects.get(pk=video_id)
        quality = VideoQuality.objects.get(video=video, quality_label=quality_label)
    except (Video.DoesNotExist, VideoQuality.DoesNotExist):
        return f"Missing video={video_id} or quality={quality_label}"

    if quality.status == VideoQuality.Status.READY:
        return f"Already transcoded: {quality_label}"

    quality.status = VideoQuality.Status.PROCESSING
    quality.save(update_fields=["status"])

    height = settings.VIDEO_QUALITIES[quality_label]
    input_path = video.original_file.path
    output_dir = Path(settings.MEDIA_ROOT) / "videos" / "qualities"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"video_{video_id}_{quality_label}.mp4"

    try:
        ffmpeg_runner.transcode(input_path, str(output_path), height)
        quality.file.name = f"videos/qualities/video_{video_id}_{quality_label}.mp4"
        quality.status = VideoQuality.Status.READY
        quality.save(update_fields=["file", "status"])
        progress.increment(video_id)
        return f"Transcoded {video_id} to {quality_label}"
    except Exception:
        quality.status = VideoQuality.Status.FAILED
        quality.save(update_fields=["status"])
        raise


@shared_task
def finalize_transcode(results, video_id: int) -> str:
    """Chord callback: mark video as published."""
    try:
        video = Video.objects.get(pk=video_id)
    except Video.DoesNotExist:
        return f"Video {video_id} not found"

    video.status = Video.Status.PUBLISHED
    video.published_at = timezone.now()
    video.save(update_fields=["status", "published_at"])
    progress.finish(video_id)
    lock.release(video_id)

    return f"Video {video_id} published"


def push_failure_to_dlq(task_name: str, task_id: str, exc: Exception) -> None:
    """Append a failed task to the DLQ list."""
    from .services.redis_client import get_redis

    try:
        client = get_redis()
        client.lpush(
            "videos:dlq",
            f"{task_name}|{task_id}|{type(exc).__name__}: {exc}",
        )
        client.ltrim("videos:dlq", 0, 499)
    except Exception:
        logger.exception("Failed to push to DLQ")
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`import logging`</span> |<span dir='rtl'> • «ابزار لاگ». برای ثبت پیام‌های دیباگ. </span>|
| <span dir='ltr'>`from pathlib import Path`</span> |<span dir='rtl'> • «`Path`» برای کار با مسیرها. </span>|
| <span dir='ltr'>`from celery import chord, shared_task`</span> |<span dir='rtl'> • <span dir='ltr'>`chord`</span> = «ترکیب <span dir='ltr'>`group`</span> + <span dir='ltr'>`callback`</span>».<br> • `shared_task` = «دکوراتور تسک». </span>|
| <span dir='ltr'>`from django.conf import settings`</span> |<span dir='rtl'> • «تنظیمات». </span>|
| <span dir='ltr'>`from django.utils import timezone`</span> |<span dir='rtl'> • <span dir='ltr'>`timezone.now()`</span> = «زمان الان با `timezone`». </span>|
| <span dir='ltr'>`from .models import Video, VideoQuality`</span> |<span dir='rtl'> • «دو مدل». </span>|
| <span dir='ltr'>`from .services import ffmpeg_runner, lock, progress`</span> |<span dir='rtl'> • «سه سرویس». </span>|
| <span dir='ltr'>`logger = logging.getLogger(__name__)`</span> |<span dir='rtl'> • «لاگر». <span dir='ltr'>`__name__`</span> = «اسم این ماژول». </span>|
| <span dir='ltr'>**`finalize_upload`**</span> |<span dir='rtl'> • «تسک ترکیب تیکه‌ها». </span>|
| <span dir='ltr'>`@shared_task`</span> |<span dir='rtl'> • «دکوراتور تسک». </span>|
| <span dir='ltr'>`def finalize_upload(video_id: int) -> str:`</span> |<span dir='rtl'> • «تابع تسک». </span>|
| <span dir='ltr'>`updated = Video.objects.filter(pk=video_id, status=Video.Status.UPLOADING).update(status=Video.Status.TRANSCODING)`</span> |<span dir='rtl'> • **«انتقال اتمیک»**. فقط اگه `status` الان `UPLOADING` باشه، به `TRANSCODING` تغییر می‌ده. `updated` = «تعداد ردیف‌های آپدیت‌شده». اگه `0` بود، یعنی یکی دیگه زودتر این کار رو کرده. </span>|
| <span dir='ltr'>`if not updated: return f"Video {video_id} not in uploading state"`</span> |<span dir='rtl'> • **«اگه یکی دیگه زودتر برنده شد، برگرد»**. جلوگیری از `double-transcode`. </span>|
| <span dir='ltr'>`try:`</span> |<span dir='rtl'> • «سعی کن». </span>|
| <span dir='ltr'>`video = Video.objects.get(pk=video_id)`</span> |<span dir='rtl'> • «ویدئو رو بگیر». </span>|
| <span dir='ltr'>`chunks = video.chunks.order_by("chunk_index")`</span> |<span dir='rtl'> • «تیکه‌ها، مرتب بر اساس شماره». </span>|
| <span dir='ltr'>`if chunks.count() != video.total_chunks: raise ValueError(...)`</span> |<span dir='rtl'> • «اگه تعداد تیکه‌ها کامل نبود، خطا». `total_chunks` = «تعداد کل تیکه‌های مورد انتظار». </span>|
| <span dir='ltr'>`originals_dir = Path(settings.MEDIA_ROOT) / "videos" / "originals"`</span> |<span dir='rtl'> • «پوشه‌ی <span dir='ltr'>`originals`</span>». <span dir='ltr'>`/`</span> = «عملگر مسیر». </span>|
| <span dir='ltr'>`originals_dir.mkdir(parents=True, exist_ok=True)`</span> |<span dir='rtl'> • «پوشه رو بساز اگه نیست». </span>|
| <span dir='ltr'>`original_path = originals_dir / f"video_{video_id}.mp4"`</span> |<span dir='rtl'> • «مسیر فایل اصلی». مثلاً <span dir='ltr'>`media/videos/originals/video_1.mp4`</span>. </span>|
| <span dir='ltr'>`with open(original_path, "wb") as out:`</span> |<span dir='rtl'> • «فایل خروجی رو باز کن برای نوشتن». <span dir='ltr'>`"wb"`</span> = «نوشتن باینری». `with` = «مدیریت خودکار بستن فایل». </span>|
| <span dir='ltr'>`for chunk in chunks:`</span> |<span dir='rtl'> • «حلقه روی تیکه‌ها». </span>|
| <span dir='ltr'>`with open(chunk.file.path, "rb") as cf:`</span> |<span dir='rtl'> • «فایل تیکه رو باز کن». <span dir='ltr'>`"rb"`</span> = «خواندن باینری». </span>|
| <span dir='ltr'>`out.write(cf.read())`</span> |<span dir='rtl'> • **«محتوای تیکه رو بنویس توی فایل اصلی»**. <span dir='ltr'>`cf.read()`</span> = «کل محتوا رو بخون». </span>|
| <span dir='ltr'>`video.original_file.name = f"videos/originals/video_{video_id}.mp4"`</span> |<span dir='rtl'> • **«مسیر نسبی فایل رو توی `DB` ذخیره کن»**. `FileField` فقط مسیر نسبی رو نگه می‌داره، نه فایل. </span>|
| <span dir='ltr'>`video.save(update_fields=["original_file"])`</span> |<span dir='rtl'> • «ذخیره. فقط فیلد `original_file`». </span>|
| <span dir='ltr'>`chunks.delete()`</span> |<span dir='rtl'> • **«پاک کردن تیکه‌ها از `DB`»**. سیگنال `post_delete` فایل‌ها رو هم پاک می‌کنه. </span>|
| <span dir='ltr'>`transcode_video.delay(video_id)`</span> |<span dir='rtl'> • **«`Fan-out` به تسک بعدی»**. <span dir='ltr'>`.delay()`</span> = «بفرست و برگرد». </span>|
| <span dir='ltr'>`return f"Video {video_id} finalized"`</span> |<span dir='rtl'> • «پیام». </span>|
| <span dir='ltr'>`except Exception:`</span> |<span dir='rtl'> • «اگه خطا...». </span>|
| <span dir='ltr'>`Video.objects.filter(pk=video_id).update(status=Video.Status.UPLOADING)`</span> |<span dir='rtl'> • «...برگردون به `UPLOADING`». کاربر می‌تونه دوباره تلاش کنه. </span>|
| <span dir='ltr'>`logger.exception("finalize_upload failed for %s", video_id)`</span> |<span dir='rtl'> • «لاگ کن». </span>|
| <span dir='ltr'>`raise`</span> |<span dir='rtl'> • «باز `raise` کن» — `autoretry` می‌گیره‌ش. </span>|
| <span dir='ltr'>**`transcode_video`**</span> |<span dir='rtl'> • «تسک `Fan-out`». </span>|
| <span dir='ltr'>`@shared_task(bind=True)`</span> |<span dir='rtl'> • «دکوراتور». <span dir='ltr'>`bind=True`</span> = «<span dir='ltr'>`self`</span> برای دسترسی به `request`». </span>|
| <span dir='ltr'>`try: video = Video.objects.get(pk=video_id)`</span> |<span dir='rtl'> • «ویدئو رو بگیر». </span>|
| <span dir='ltr'>`except Video.DoesNotExist: return ...`</span> |<span dir='rtl'> • «اگه نبود، برگرد». </span>|
| <span dir='ltr'>`if not lock.acquire(video_id): return ...`</span> |<span dir='rtl'> • **«اگه قفل گرفته شده، برگرد»**. </span>|
| <span dir='ltr'>`qualities = list(settings.VIDEO_QUALITIES.keys())`</span> |<span dir='rtl'> • «لیست اسم کیفیت‌ها». مثلاً <span  dir='ltr'>`["1080p", "720p", "480p"]`</span>. </span>|
| <span dir='ltr'>`for q in qualities: VideoQuality.objects.get_or_create(...)`</span> |<span dir='rtl'> • «برای هر کیفیت، یه ردیف `VideoQuality` بساز اگه نبود». </span>|
| <span dir='ltr'>`progress.start(video_id, total=len(qualities))`</span> |<span dir='rtl'> • **«شروع آمار»**. `Redis Hash`. </span>|
| <span dir='ltr'>`header = [transcode_quality.s(video_id, q) for q in qualities]`</span> |<span dir='rtl'> • **«<span dir='ltr'>`.s`</span> = signature»**. لیست تسک‌های بدون اجرا. </span>|
| <span dir='ltr'>`chord(header)(finalize_transcode.s(video_id))`</span> |<span dir='rtl'> • **«`Chord`: همه‌ی `header`، بعد `callback`»**. </span>|
| <span dir='ltr'>`return f"Dispatched ..."`</span> |<span dir='rtl'> • «پیام». </span>|
| <span dir='ltr'>**`transcode_quality`**</span> |<span dir='rtl'> • «تسک ترنسکد یه کیفیت». </span>|
| <span dir='ltr'>`@shared_task(bind=True, autoretry_for=(Exception,), max_retries=2, retry_backoff=True, acks_late=True)`</span> |<span dir='rtl'> • «دکوراتور». `autoretry_for` = «اگه هر خطایی، `retry`». <span dir='ltr'>`max_retries=2`</span> = «حداکثر ۲ بار». `retry_backoff=True` = «فاصله بین تلاش‌ها». `acks_late=True` = «تأیید بعد از اجرا». </span>|
| <span dir='ltr'>`def transcode_quality(self, video_id: int, quality_label: str) -> str:`</span> |<span dir='rtl'> • «تابع تسک». </span>|
| <span dir='ltr'>`try: video = ...; quality = ...`</span> |<span dir='rtl'> • «هر دو رو بگیر». </span>|
| <span dir='ltr'>`except (Video.DoesNotExist, VideoQuality.DoesNotExist): return ...`</span> |<span dir='rtl'> • «اگه هرکدوم نبود، برگرد». </span>|
| <span dir='ltr'>`if quality.status == VideoQuality.Status.READY: return ...`</span> |<span dir='rtl'> • **«اگه قبلاً ترنسکد شده، <span dir='ltr'>`skip`</span>»**. Idempotency. </span>|
| <span dir='ltr'>`quality.status = VideoQuality.Status.PROCESSING`</span> |<span dir='rtl'> • «علامت `processing`». </span>|
| <span dir='ltr'>`quality.save(update_fields=["status"])`</span> |<span dir='rtl'> • «ذخیره». </span>|
| <span dir='ltr'>`height = settings.VIDEO_QUALITIES[quality_label]`</span> |<span dir='rtl'> • «ارتفاع هدف از تنظیمات». مثلاً برای <span dir='ltr'>`"720p"`</span> ← <span dir='ltr'>`720`</span>. </span>|
| <span dir='ltr'>`input_path = video.original_file.path`</span> |<span dir='rtl'> • **«مسیر فیزیکی فایل اصلی»**. <span dir='ltr'>`.path`</span> = «مسیر روی دیسک». </span>|
| <span dir='ltr'>`output_dir = Path(settings.MEDIA_ROOT) / "videos" / "qualities"`</span> |<span dir='rtl'> • «پوشه‌ی خروجی». </span>|
| <span dir='ltr'>`output_dir.mkdir(parents=True, exist_ok=True)`</span> |<span dir='rtl'> • «بساز اگه نیست». </span>|
| <span dir='ltr'>`output_path = output_dir / f"video_{video_id}_{quality_label}.mp4"`</span> |<span dir='rtl'> • «مسیر فایل خروجی». مثلاً <span dir='ltr'>`video_1_1080p.mp4`</span>. </span>|
| <span dir='ltr'>`try:`</span> |<span dir='rtl'> • «سعی کن». </span>|
| <span dir='ltr'>`ffmpeg_runner.transcode(input_path, str(output_path), height)`</span> |<span dir='rtl'> • **«ترنسکد»**. <span dir='ltr'>`str(output_path)`</span> = «به رشته تبدیل کن» (چون `Path` نیست، `str` می‌خواد). </span>|
| <span dir='ltr'>`quality.file.name = f"videos/qualities/..."`</span> |<span dir='rtl'> • «مسیر نسبی رو توی `DB` ذخیره کن». </span>|
| <span dir='ltr'>`quality.status = VideoQuality.Status.READY`</span> |<span dir='rtl'> • «علامت `ready`». </span>|
| <span dir='ltr'>`quality.save(update_fields=["file", "status"])`</span> |<span dir='rtl'> • «ذخیره». </span>|
| <span dir='ltr'>`progress.increment(video_id)`</span> |<span dir='rtl'> • **«شمارنده +۱»**. `Redis Hash`. </span>|
| <span dir='ltr'>`return f"Transcoded {video_id} to {quality_label}"`</span> |<span dir='rtl'> • «پیام». </span>|
| <span dir='ltr'>`except Exception:`</span> |<span dir='rtl'> • «اگه خطا...». </span>|
| <span dir='ltr'>`quality.status = VideoQuality.Status.FAILED`</span> |<span dir='rtl'> • «...ناموفق». </span>|
| <span dir='ltr'>`quality.save(update_fields=["status"])`</span> |<span dir='rtl'> • «ذخیره». </span>|
| <span dir='ltr'>`raise`</span> |<span dir='rtl'> • «باز `raise` کن». </span>|
| <span dir='ltr'>**`finalize_transcode`**</span> |<span dir='rtl'> • «`Chord callback`». </span>|
| <span dir='ltr'>`@shared_task def finalize_transcode(results, video_id: int) -> str:`</span> |<span dir='rtl'> • «callback». <span dir='ltr'>`results`</span> = «لیست خروجی همه‌ی `transcode_quality`ها». </span>|
| <span dir='ltr'>`try: video = Video.objects.get(pk=video_id)`</span> |<span dir='rtl'> • «ویدئو رو بگیر». </span>|
| <span dir='ltr'>`except Video.DoesNotExist: return ...`</span> |<span dir='rtl'> • «اگه نبود، برگرد». </span>|
| <span dir='ltr'>`video.status = Video.Status.PUBLISHED`</span> |<span dir='rtl'> • «علامت `published`». </span>|
| <span dir='ltr'>`video.published_at = timezone.now()`</span> |<span dir='rtl'> • «زمان انتشار». </span>|
| <span dir='ltr'>`video.save(update_fields=["status", "published_at"])`</span> |<span dir='rtl'> • «ذخیره». </span>|
| <span dir='ltr'>`progress.finish(video_id)`</span> |<span dir='rtl'> • «پایان آمار». </span>|
| <span dir='ltr'>`lock.release(video_id)`</span> |<span dir='rtl'> • «آزاد کردن قفل». </span>|
| <span dir='ltr'>`return f"Video {video_id} published"`</span> |<span dir='rtl'> • «پیام». </span>|
| <span dir='ltr'>**`push_failure_to_dlq`**</span> |<span dir='rtl'> • «تابع `DLQ`». </span>|
| <span dir='ltr'>`def push_failure_to_dlq(task_name: str, task_id: str, exc: Exception) -> None:`</span> |<span dir='rtl'> • «تابع `DLQ`». </span>|
| <span dir='ltr'>`from .services.redis_client import get_redis`</span> |<span dir='rtl'> • «import داخل تابع» — جلوگیری از `circular`. </span>|
| <span dir='ltr'>`client = get_redis()`</span> |<span dir='rtl'> • «اتصال». </span>|
| <span dir='ltr'>`client.lpush("videos:dlq", f"{task_name}\|{task_id}\|{...}")`</span> |<span dir='rtl'> • **«`LPUSH` = اضافه به ابتدای لیست»**. `dlq` = «صف نامه‌های مرده». `\|` = «جداکننده». <span dir='ltr'>`type(exc).__name__`</span> = «اسم کلاس خطا». </span>|
| <span dir='ltr'>`client.ltrim("videos:dlq", 0, 499)`</span> |<span dir='rtl'> • **«فقط ۵۰۰ تای آخر»**. جلوگیری از پر شدن `Redis`. </span>|
| <span dir='ltr'>`except Exception: logger.exception(...)`</span> |<span dir='rtl'> • «اگه خطا، لاگ کن». </span>|

</div>

<div align='right' dir='rtl'>

> 🔍 **مفهوم: Chord**
>
> <span dir='rtl'>**<span dir='ltr'>Chord</span>** = «<span dir='ltr'>`group`</span> + <span dir='ltr'>`callback`</span>».</span> <br>
>
> <span dir='rtl'>**مثال روزمره:** هم‌زمان ۳ تا ماشین لباس‌شویی رو روشن کن، وقتی همه تموم شد، خشک کن.</span> <br>
>
> <span dir='rtl'>**توی این پروژه:** <span dir='ltr'>`chord([transcode_quality.s(vid, q) for q in qualities])(finalize_transcode.s(vid))`</span> — سه تا `transcode_quality` موازی، بعد `finalize_transcode`.</span> <br>

> 🔍 **مفهوم: <span dir='ltr'>`.s()`</span> = signature**
>
> <span dir='rtl'>**<span dir='ltr'>`.s()`</span>** = «ساخت امضا» = «ساخت تسک **بدون** اجرا».</span> <br>
>
> <span dir='rtl'>**<span dir='ltr'>`.delay()`</span>** = «هم بساز، هم به صف بفرست».</span> <br>
>
> <span dir='rtl'>**<span dir='ltr'>`.s()`</span>** = «فقط بساز» (برای `Canvas`).</span> <br>

> 🔍 **مفهوم: انتقال اتمیک**
>
> <span dir='rtl'>**«انتقال اتمیک»** = «فقط اگه الان توی وضعیت درست باشه، تغییر بده».</span> <br>
>
> <span dir='rtl'>**کد:** <span dir='ltr'>`Video.objects.filter(pk=video_id, status=UPLOADING).update(status=TRANSCODING)`</span>.</span> <br>
>
> <span dir='rtl'>**چرا؟** اگه دو `Worker` هم‌زمان `finalize_upload` رو صدا بزنن، فقط **اولی** UPDATE رو می‌بره (چون `status` هنوز `UPLOADING` بود). دومی `updated=0` می‌گیره و early برمی‌گرده. **بدون `double-transcode`.**</span> <br>

</div>

---

### 🔹 فایل ۱۵: `videos/views.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** ویوهای <span dir='ltr'>`UI`</span> (<span dir='ltr'>dashboard</span>, <span dir='ltr'>upload_page</span>, <span dir='ltr'>video_detail</span>).</span> <br>

</div>

```python
"""UI views: dashboard, upload page, video detail."""

from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render

from .models import Video


@login_required
def dashboard(request):
    videos = Video.objects.filter(owner=request.user).order_by("-created_at")
    return render(request, "videos/dashboard.html", {"videos": videos})


@login_required
def upload_page(request):
    return render(request, "videos/upload.html")


@login_required
def video_detail(request, video_id):
    video = get_object_or_404(Video, pk=video_id, owner=request.user)
    qualities = video.qualities.all()
    return render(
        request,
        "videos/video_detail.html",
        {"video": video, "qualities": qualities},
    )
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from django.contrib.auth.decorators import login_required`</span> |<span dir='rtl'> • «دکوراتور <span dir='ltr'>`@login_required`</span>». </span>|
| <span dir='ltr'>`from django.shortcuts import get_object_or_404, render`</span> |<span dir='rtl'> • <span dir='ltr'>`get_object_or_404`</span> = «گرفتن یا 404».<br> • `render` = «نمایش قالب». </span>|
| <span dir='ltr'>`from .models import Video`</span> |<span dir='rtl'> • «مدل `Video`». </span>|
| <span dir='ltr'>`@login_required`</span> |<span dir='rtl'> • «فقط کاربر لاگین‌کرده». </span>|
| <span dir='ltr'>`def dashboard(request):`</span> |<span dir='rtl'> • «ویو داشبورد». </span>|
| <span dir='ltr'>`videos = Video.objects.filter(owner=request.user).order_by("-created_at")`</span> |<span dir='rtl'> • **«ویدئوهای این کاربر»**. <span dir='ltr'>`filter(owner=request.user)`</span> = «فقط مال خود کاربر». <span dir='ltr'>`order_by("-created_at")`</span> = «جدیدترین اول». </span>|
| <span dir='ltr'>`return render(request, "videos/dashboard.html", {"videos": videos})`</span> |<span dir='rtl'> • «نمایش قالب با context». </span>|
| <span dir='ltr'>`@login_required def upload_page(request):`</span> |<span dir='rtl'> • «ویو صفحه‌ی آپلود». </span>|
| <span dir='ltr'>`return render(request, "videos/upload.html")`</span> |<span dir='rtl'> • «نمایش قالب». </span>|
| <span dir='ltr'>`@login_required def video_detail(request, video_id):`</span> |<span dir='rtl'> • «ویو جزئیات ویدئو». </span>|
| <span dir='ltr'>`video = get_object_or_404(Video, pk=video_id, owner=request.user)`</span> |<span dir='rtl'> • **«ویدئو رو بگیر، ولی فقط اگه مال کاربر باشه»**. محافظت — کاربر A نباید ویدئوی کاربر B رو ببینه. </span>|
| <span dir='ltr'>`qualities = video.qualities.all()`</span> |<span dir='rtl'> • «همه‌ی کیفیت‌ها». <span dir='ltr'>`video.qualities`</span> = «`related_name`». </span>|
| <span dir='ltr'>`return render(...)`</span> |<span dir='rtl'> • «نمایش قالب با context». </span>|

</div>

---

### 🔹 فایل ۱۶: `videos/api.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** **API endpointها** برای آپلود و polling.</span> <br>
<span dir='rtl'>**🎯 هدف هر endpoint:**</span> <br>
<span dir='rtl'>• **`api_init`** — شروع آپلود: `Video` بساز، `chunk_size` و `total_chunks` رو برگردون.</span> <br>
<span dir='rtl'>• **`api_chunk`** — دریافت یه تیکه (idempotent). اگه آخرین تیکه بود، <span dir='ltr'>`finalize_upload.delay()`</span>.</span> <br>
<span dir='rtl'>• **`api_status`** — درصد آپلود + ترنسکد (JSON برای polling).</span> <br>

</div>

```python
"""API endpoints for chunked upload + status polling."""

import json
import math

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_GET, require_POST

from .models import Video, VideoChunk, VideoQuality
from .services import progress
from .tasks import finalize_upload


@login_required
@require_POST
def api_init(request):
    """Start a new upload session. Returns video_id + chunk_size + total_chunks."""
    try:
        data = json.loads(request.body)
    except (ValueError, TypeError):
        return JsonResponse({"error": "invalid JSON"}, status=400)

    title = (data.get("title") or "").strip()
    description = (data.get("description") or "").strip()
    file_size = int(data.get("file_size") or 0)

    if not title or file_size <= 0:
        return JsonResponse(
            {"error": "title and positive file_size required"}, status=400
        )

    chunk_size = settings.VIDEO_CHUNK_SIZE
    total_chunks = math.ceil(file_size / chunk_size)

    video = Video.objects.create(
        owner=request.user,
        title=title,
        description=description,
        file_size=file_size,
        chunk_size=chunk_size,
        total_chunks=total_chunks,
        status=Video.Status.UPLOADING,
    )
    return JsonResponse(
        {
            "video_id": video.id,
            "chunk_size": chunk_size,
            "total_chunks": total_chunks,
        }
    )


@login_required
@require_POST
def api_chunk(request, video_id: int):
    """Receive one chunk. Idempotent via unique_together."""
    video = get_object_or_404(Video, pk=video_id, owner=request.user)

    if video.status != Video.Status.UPLOADING:
        return JsonResponse({"error": "video not uploading"}, status=400)

    try:
        chunk_index = int(request.POST.get("chunk_index", -1))
    except (TypeError, ValueError):
        return JsonResponse({"error": "invalid chunk_index"}, status=400)

    if chunk_index < 0 or chunk_index >= video.total_chunks:
        return JsonResponse({"error": "chunk_index out of range"}, status=400)

    file = request.FILES.get("file")
    if not file:
        return JsonResponse({"error": "file required"}, status=400)

    chunk, created = VideoChunk.objects.get_or_create(
        video=video,
        chunk_index=chunk_index,
        defaults={"file": file},
    )

    received = video.chunks.count()
    complete = received == video.total_chunks

    if complete:
        finalize_upload.delay(video.id)

    return JsonResponse(
        {
            "chunk_index": chunk_index,
            "received": received,
            "total": video.total_chunks,
            "complete": complete,
            "was_duplicate": not created,
        }
    )


@login_required
@require_GET
def api_status(request, video_id: int):
    """Get current upload/transcode status."""
    video = get_object_or_404(Video, pk=video_id, owner=request.user)

    uploaded = video.chunks.count()
    transcoded = video.qualities.filter(status=VideoQuality.Status.READY).count()
    total_qualities = video.qualities.count()

    return JsonResponse(
        {
            "video_id": video.id,
            "status": video.status,
            "uploaded_chunks": uploaded,
            "total_chunks": video.total_chunks,
            "transcoded_qualities": transcoded,
            "total_qualities": total_qualities,
            "redis_progress": progress.get(video.id),
        }
    )
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`import json`</span> |<span dir='rtl'> • «ماژول `JSON`» — برای خواندن `body` درخواست. </span>|
| <span dir='ltr'>`import math`</span> |<span dir='rtl'> • «ماژول ریاضی» — برای `math.ceil` (گرد کردن به بالا). </span>|
| <span dir='ltr'>`from django.conf import settings`</span> |<span dir='rtl'> • «تنظیمات». </span>|
| <span dir='ltr'>`from django.contrib.auth.decorators import login_required`</span> |<span dir='rtl'> • «دکوراتور <span dir='ltr'>`@login_required`</span>». </span>|
| <span dir='ltr'>`from django.http import JsonResponse`</span> |<span dir='rtl'> • «پاسخ `JSON`». </span>|
| <span dir='ltr'>`from django.shortcuts import get_object_or_404`</span> |<span dir='rtl'> • «گرفتن یا 404». </span>|
| <span dir='ltr'>`from django.views.decorators.http import require_GET, require_POST`</span> |<span dir='rtl'> • «دکوراتورهای <span dir='ltr'>`require_GET`</span> / <span dir='ltr'>`require_POST`</span>». </span>|
| <span dir='ltr'>`from .models import Video, VideoChunk, VideoQuality`</span> |<span dir='rtl'> • «سه مدل». </span>|
| <span dir='ltr'>`from .services import progress`</span> |<span dir='rtl'> • «سرویس پیشرفت `Redis`». </span>|
| <span dir='ltr'>`from .tasks import finalize_upload`</span> |<span dir='rtl'> • «تسک `finalize_upload`». </span>|
| <span dir='ltr'>**`api_init`**</span> |<span dir='rtl'> • «endpoint شروع آپلود». </span>|
| <span dir='ltr'>`@login_required @require_POST`</span> |<span dir='rtl'> • «فقط کاربر لاگین‌کرده» + «فقط `POST`». </span>|
| <span dir='ltr'>`def api_init(request):`</span> |<span dir='rtl'> • «تابع ویو». </span>|
| <span dir='ltr'>`try: data = json.loads(request.body)`</span> |<span dir='rtl'> • «خواندن `body` به‌عنوان `JSON`». <span dir='ltr'>`request.body`</span> = «محتوای درخواست». </span>|
| <span dir='ltr'>`except (ValueError, TypeError): return JsonResponse({"error": "invalid JSON"}, status=400)`</span> |<span dir='rtl'> • «اگه <span dir='ltr'>`JSON`</span> معتبر نبود، 400». </span>|
| <span dir='ltr'>`title = (data.get("title") or "").strip()`</span> |<span dir='rtl'> • «عنوان». <span dir='ltr'>`or ""`</span> = «اگه `None` بود، رشته خالی». <span dir='ltr'>`.strip()`</span> = «حذف فاصله‌های ابتدا/انتها». </span>|
| <span dir='ltr'>`description = (data.get("description") or "").strip()`</span> |<span dir='rtl'> • «توضیحات». </span>|
| <span dir='ltr'>`file_size = int(data.get("file_size") or 0)`</span> |<span dir='rtl'> • «حجم فایل به عدد». </span>|
| <span dir='ltr'>`if not title or file_size <= 0: return JsonResponse(...)`</span> |<span dir='rtl'> • «اگه عنوان خالی یا حجم نامعتبر بود، 400». </span>|
| <span dir='ltr'>`chunk_size = settings.VIDEO_CHUNK_SIZE`</span> |<span dir='rtl'> • «اندازه‌ی تیکه از تنظیمات» (۵۱۲KB). </span>|
| <span dir='ltr'>`total_chunks = math.ceil(file_size / chunk_size)`</span> |<span dir='rtl'> • **«تعداد کل تیکه‌ها»**. `math.ceil` = «گرد به بالا». مثلاً ۱.۲ ← ۲. </span>|
| <span dir='ltr'>`video = Video.objects.create(...)`</span> |<span dir='rtl'> • «ساخت `Video` جدید». </span>|
| <span dir='ltr'>`return JsonResponse({...})`</span> |<span dir='rtl'> • «پاسخ `JSON` با <span dir='ltr'>`video_id`</span>, <span dir='ltr'>`chunk_size`</span>, <span dir='ltr'>`total_chunks`</span>». </span>|
| <span dir='ltr'>**`api_chunk`**</span> |<span dir='rtl'> • «endpoint دریافت تیکه». </span>|
| <span dir='ltr'>`@login_required @require_POST`</span> |<span dir='rtl'> • «فقط کاربر لاگین‌کرده» + «فقط `POST`». </span>|
| <span dir='ltr'>`def api_chunk(request, video_id: int):`</span> |<span dir='rtl'> • «تابع ویو». `video_id` = «شناسه‌ی ویدئو از `URL`». </span>|
| <span dir='ltr'>`video = get_object_or_404(Video, pk=video_id, owner=request.user)`</span> |<span dir='rtl'> • «ویدئو رو بگیر، فقط اگه مال کاربر باشه». </span>|
| <span dir='ltr'>`if video.status != Video.Status.UPLOADING: return ...`</span> |<span dir='rtl'> • «اگه ویدئو در حال آپلود نیست، 400». </span>|
| <span dir='ltr'>`try: chunk_index = int(request.POST.get("chunk_index", -1))`</span> |<span dir='rtl'> • «شماره‌ی تیکه از `POST`». <span dir='ltr'>`-1`</span> = «پیش‌فرض نامعتبر». </span>|
| <span dir='ltr'>`except (TypeError, ValueError): return JsonResponse({"error": "invalid chunk_index"}, status=400)`</span> |<span dir='rtl'> • «اگه عدد نبود، 400». </span>|
| <span dir='ltr'>`if chunk_index < 0 or chunk_index >= video.total_chunks: return ...`</span> |<span dir='rtl'> • «اگه شماره توی بازه نبود، 400». </span>|
| <span dir='ltr'>`file = request.FILES.get("file")`</span> |<span dir='rtl'> • **«فایل تیکه»**. `request.FILES` = «فایل‌های آپلودی». </span>|
| <span dir='ltr'>`if not file: return ...`</span> |<span dir='rtl'> • «اگه فایل نبود، 400». </span>|
| <span dir='ltr'>`chunk, created = VideoChunk.objects.get_or_create(video=video, chunk_index=chunk_index, defaults={"file": file})`</span> |<span dir='rtl'> • **«`get_or_create`» = «اگه بود بگیر، نبود بساز»**. `defaults` = «اگه ساخت، این مقادیر رو بذار». **Idempotency**. </span>|
| <span dir='ltr'>`received = video.chunks.count()`</span> |<span dir='rtl'> • «تعداد تیکه‌های دریافت‌شده تا الان». </span>|
| <span dir='ltr'>`complete = received == video.total_chunks`</span> |<span dir='rtl'> • «آیا همه‌ی تیکه‌ها رسیدن؟». </span>|
| <span dir='ltr'>`if complete: finalize_upload.delay(video.id)`</span> |<span dir='rtl'> • **«اگه همه‌ی تیکه‌ها رسیدن، `finalize_upload` رو به صف بفرست»**. </span>|
| <span dir='ltr'>`return JsonResponse({...})`</span> |<span dir='rtl'> • «پاسخ با <span dir='ltr'>`chunk_index`</span>, <span dir='ltr'>`received`</span>, <span dir='ltr'>`total`</span>, <span dir='ltr'>`complete`</span>, <span dir='ltr'>`was_duplicate`</span>». <span dir='ltr'>`was_duplicate = not created`</span> = «آیا تکراری بود؟». </span>|
| <span dir='ltr'>**`api_status`**</span> |<span dir='rtl'> • «endpoint وضعیت». </span>|
| <span dir='ltr'>`@login_required @require_GET`</span> |<span dir='rtl'> • «فقط کاربر لاگین‌کرده» + «فقط `GET`». </span>|
| <span dir='ltr'>`video = get_object_or_404(...)`</span> |<span dir='rtl'> • «ویدئو رو بگیر». </span>|
| <span dir='ltr'>`uploaded = video.chunks.count()`</span> |<span dir='rtl'> • «تعداد تیکه‌های دریافت‌شده». </span>|
| <span dir='ltr'>`transcoded = video.qualities.filter(status=VideoQuality.Status.READY).count()`</span> |<span dir='rtl'> • «تعداد کیفیت‌های ترنسکدشده». </span>|
| <span dir='ltr'>`total_qualities = video.qualities.count()`</span> |<span dir='rtl'> • «تعداد کل کیفیت‌ها». </span>|
| <span dir='ltr'>`return JsonResponse({...})`</span> |<span dir='rtl'> • «پاسخ `JSON`». <span dir='ltr'>`redis_progress`</span> = «آمار از `Redis Hash`». </span>|

</div>

---

### 🔹 فایل ۱۷: `videos/urls.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** نقشه‌ی `URL`های اپ `videos` با **<span dir='ltr'>`namespace`</span> <span dir='ltr'>`videos`</span>**.</span> <br>

</div>

```python
from django.urls import path

from . import api, views

app_name = "videos"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("upload/", views.upload_page, name="upload"),
    path("videos/<int:video_id>/", views.video_detail, name="video_detail"),
    path("api/init/", api.api_init, name="api_init"),
    path("api/<int:video_id>/chunk/", api.api_chunk, name="api_chunk"),
    path("api/<int:video_id>/status/", api.api_status, name="api_status"),
]
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from django.urls import path`</span> |<span dir='rtl'> • «تابع `path`». </span>|
| <span dir='ltr'>`from . import api, views`</span> |<span dir='rtl'> • «ماژول‌های `api` و `views`». </span>|
| <span dir='ltr'>`app_name = "videos"`</span> |<span dir='rtl'> • **«`namespace`»**. برای <span dir='ltr'>`{% url 'videos:dashboard' %}`</span>. </span>|
| <span dir='ltr'>`path("", views.dashboard, name="dashboard")`</span> |<span dir='rtl'> • «<span dir='ltr'>`/`</span> ← داشبورد». </span>|
| <span dir='ltr'>`path("upload/", views.upload_page, name="upload")`</span> |<span dir='rtl'> • «<span dir='ltr'>`/upload/`</span> ← صفحه‌ی آپلود». </span>|
| <span dir='ltr'>`path("videos/<int:video_id>/", ...)`</span> |<span dir='rtl'> • «<span dir='ltr'>`/videos/<id>/`</span> ← جزئیات ویدئو». <span dir='ltr'>`<int:video_id>`</span> = «پارامتر عدد صحیح». </span>|
| <span dir='ltr'>`path("api/init/", ...)`</span> |<span dir='rtl'> • «<span dir='ltr'>`/api/init/`</span> ← شروع آپلود». </span>|
| <span dir='ltr'>`path("api/<int:video_id>/chunk/", ...)`</span> |<span dir='rtl'> • «<span dir='ltr'>`/api/<id>/chunk/`</span> ← دریافت تیکه». </span>|
| <span dir='ltr'>`path("api/<int:video_id>/status/", ...)`</span> |<span dir='rtl'> • «<span dir='ltr'>`/api/<id>/status/`</span> ← وضعیت». </span>|

</div>

---

### 🔹 فایل ۱۸: `videos/management/commands/create_test_video.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** **ساخت ویدئوی تست** با `imageio-ffmpeg` برای آزمایش.</span> <br>
<span dir='rtl'>**🎯 چرا؟** برای این‌که کاربر لازم نباشه ویدئوی واقعی داشته باشه. یه ویدئوی مصنوعی با `testsrc` (الگوی رنگی) + `sine` (صدای سینوسی) می‌سازه.</span> <br>

</div>

```python
"""Generate a test video file using imageio-ffmpeg."""

import subprocess
from pathlib import Path

import imageio_ffmpeg
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Create a test video file for chunked upload testing."

    def add_arguments(self, parser):
        parser.add_argument("--output", default="test_video.mp4")
        parser.add_argument("--duration", type=int, default=5)
        parser.add_argument("--size", default="640x360")
        parser.add_argument("--bitrate", default="500k",
                            help="Higher bitrate = bigger file = more chunks.")

    def handle(self, *args, **options):
        output = options["output"]
        duration = options["duration"]
        size = options["size"]
        bitrate = options["bitrate"]

        ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
        cmd = [
            ffmpeg,
            "-y",
            "-f", "lavfi", "-i", f"testsrc=duration={duration}:size={size}:rate=24",
            "-f", "lavfi", "-i", f"sine=frequency=440:duration={duration}",
            "-c:v", "libx264",
            "-preset", "ultrafast",
            "-b:v", bitrate,
            "-c:a", "aac",
            "-b:a", "96k",
            "-t", str(duration),
            output,
        ]
        subprocess.run(cmd, check=True, capture_output=True)
        path = Path(output).resolve()
        size_mb = path.stat().st_size / (1024 * 1024)
        self.stdout.write(self.style.SUCCESS(f"Created {path} ({size_mb:.2f} MB)"))
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`import subprocess`</span> |<span dir='rtl'> • «ماژول `subprocess`». </span>|
| <span dir='ltr'>`from pathlib import Path`</span> |<span dir='rtl'> • «`Path`» برای مسیرها. </span>|
| <span dir='ltr'>`import imageio_ffmpeg`</span> |<span dir='rtl'> • «پکیج `imageio-ffmpeg`». </span>|
| <span dir='ltr'>`from django.core.management.base import BaseCommand`</span> |<span dir='rtl'> • **«کلاس پایه‌ی دستور»**. `Django` خودش فایل‌های <span dir='ltr'>`commands/*.py`</span> رو پیدا می‌کنه. </span>|
| <span dir='ltr'>`class Command(BaseCommand):`</span> |<span dir='rtl'> • **«کلاس دستور»**. </span>|
| <span dir='ltr'>`help = "Create a test video..."`</span> |<span dir='rtl'> • «توضیح دستور». با <span dir='ltr'>`python manage.py help create_test_video`</span> دیده می‌شه. </span>|
| <span dir='ltr'>`def add_arguments(self, parser):`</span> |<span dir='rtl'> • «متدی برای اضافه کردن آرگومان‌های خط فرمان». `parser` = «پارسر `argparse`». </span>|
| <span dir='ltr'>`parser.add_argument("--output", default="test_video.mp4")`</span> |<span dir='rtl'> • «آرگومان <span dir='ltr'>`--output`</span>». پیش‌فرض <span dir='ltr'>`test_video.mp4`</span>. </span>|
| <span dir='ltr'>`parser.add_argument("--duration", type=int, default=5)`</span> |<span dir='rtl'> • «مدت ویدئو (ثانیه)». پیش‌فرض ۵. </span>|
| <span dir='ltr'>`parser.add_argument("--size", default="640x360")`</span> |<span dir='rtl'> • «ابعاد ویدئو». پیش‌فرض <span dir='ltr'>`640x360`. </span>|
| <span dir='ltr'>`parser.add_argument("--bitrate", default="500k", ...)`</span> |<span dir='rtl'> • **«بیت‌ریت»**. `help` = «توضیح». <span dir='ltr'>`500k`</span> = «۵۰۰ کیلوبیت بر ثانیه». بالاتر = فایل بزرگ‌تر = تیکه‌های بیشتر. </span>|
| <span dir='ltr'>`def handle(self, *args, **options):`</span> |<span dir='rtl'> • **«متد اصلی»**. `Django` وقتی <span dir='ltr'>`python manage.py create_test_video`</span> بزنی، این صدا زده می‌شه. </span>|
| <span dir='ltr'>`output = options["output"]`</span> |<span dir='rtl'> • «مقدار <span dir='ltr'>`--output`</span>». </span>|
| <span dir='ltr'>`duration = options["duration"]`</span> |<span dir='rtl'> • «مقدار <span dir='ltr'>`--duration`</span>». </span>|
| <span dir='ltr'>`size = options["size"]`</span> |<span dir='rtl'> • «مقدار <span dir='ltr'>`--size`</span>». </span>|
| <span dir='ltr'>`bitrate = options["bitrate"]`</span> |<span dir='rtl'> • «مقدار <span dir='ltr'>`--bitrate`</span>». </span>|
| <span dir='ltr'>`ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()`</span> |<span dir='rtl'> • «مسیر باینری `FFmpeg`». </span>|
| <span dir='ltr'>`cmd = [...]`</span> |<span dir='rtl'> • «لیست آرگومان‌های `FFmpeg`». </span>|
| <span dir='ltr'>`ffmpeg,`</span> |<span dir='rtl'> • «خود برنامه». </span>|
| <span dir='ltr'>`"-y",`</span> |<span dir='rtl'> • «بازنویسی». </span>|
| <span dir='ltr'>`"-f", "lavfi", "-i", f"testsrc=duration={duration}:size={size}:rate=24",`</span> |<span dir='rtl'> • **«<span dir='ltr'>`-f lavfi`</span> = <span dir='ltr'>`libavfilter`</span> input»**. یه ورودی مصنوعی. `testsrc` = «الگوی رنگی متحرک + متن». `duration` = «مدت». `size` = «ابعاد». <span dir='ltr'>`rate=24`</span> = «۲۴ فریم در ثانیه». </span>|
| <span dir='ltr'>`"-f", "lavfi", "-i", f"sine=frequency=440:duration={duration}",`</span> |<span dir='rtl'> • **«صدای سینوسی»**. `sine` = «موج سینوسی». <span dir='ltr'>`frequency=440`</span> = «۴۴۰ هرتز (لا)». `duration` = «مدت». </span>|
| <span dir='ltr'>`"-c:v", "libx264",`</span> |<span dir='rtl'> • «کدک ویدئو: H.264». </span>|
| <span dir='ltr'>`"-preset", "ultrafast",`</span> |<span dir='rtl'> • «سریع‌ترین حالت». </span>|
| <span dir='ltr'>`"-b:v", bitrate,`</span> |<span dir='rtl'> • **«<span dir='ltr'>`-b:v`</span> = Bitrate Video»**. «بیت‌ریت ویدئو». </span>|
| <span dir='ltr'>`"-c:a", "aac",`</span> |<span dir='rtl'> • «کدک صدا: AAC». </span>|
| <span dir='ltr'>`"-b:a", "96k",`</span> |<span dir='rtl'> • «بیت‌ریت صدا: ۹۶ کیلوبیت». </span>|
| <span dir='ltr'>`"-t", str(duration),`</span> |<span dir='rtl'> • **«<span dir='ltr'>`-t`</span> = Duration»**. «مدت خروجی». </span>|
| <span dir='ltr'>`output,`</span> |<span dir='rtl'> • «مسیر خروجی». </span>|
| <span dir='ltr'>`subprocess.run(cmd, check=True, capture_output=True)`</span> |<span dir='rtl'> • **«اجرای `FFmpeg`»**. <span dir='ltr'>`check=True`</span> = «اگه کد خروج غیرصفر بود، exception». </span>|
| <span dir='ltr'>`path = Path(output).resolve()`</span> |<span dir='rtl'> • «مسیر کامل». </span>|
| <span dir='ltr'>`size_mb = path.stat().st_size / (1024 * 1024)`</span> |<span dir='rtl'> • «حجم به مگابایت». `st_size` = «اندازه‌ی فایل». </span>|
| <span dir='ltr'>`self.stdout.write(self.style.SUCCESS(...))`</span> |<span dir='rtl'> • «چاپ پیام سبز». <span dir='ltr'>`:.2f`</span> = «۲ رقم اعشار». </span>|

</div>

---

### 🔹 فایل ۱۹: `videos/templates/videos/base.html`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** **قالب پایه**. هدر + ناوبری + `footer`.</span> <br>

</div>

```html
{% load static %}
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{% block title %}VideoHub{% endblock %}</title>
  <link rel="stylesheet" href="{% static 'videos/videos.css' %}">
</head>
<body>
  <header class="topbar">
    <a href="{% url 'videos:dashboard' %}" class="brand">VideoHub</a>
    <nav>
      {% if user.is_authenticated %}
        <a href="{% url 'videos:upload' %}">Upload</a>
        <span class="muted">{{ user.username }}</span>
        <form method="post" action="{% url 'logout' %}" class="inline">
          {% csrf_token %}
          <button type="submit" class="link-btn">Log out</button>
        </form>
      {% else %}
        <a href="{% url 'login' %}">Log in</a>
      {% endif %}
    </nav>
  </header>
  <main class="container">{% block content %}{% endblock %}</main>
  <footer class="footer"><small>Lesson 20 — Video Transcode Pipeline</small></footer>
</body>
</html>
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`{% load static %}`</span> |<span dir='rtl'> • «کتابخونه‌ی `static`». برای <span dir='ltr'>`{% static %}`</span>. </span>|
| <span dir='ltr'>`<!doctype html>`</span> |<span dir='rtl'> • «به مرورگر بگو `HTML5` است». </span>|
| <span dir='ltr'>`<html lang="en">`</span> |<span dir='rtl'> • «ریشه سند، زبان انگلیسی». </span>|
| <span dir='ltr'>`<meta charset="utf-8">`</span> |<span dir='rtl'> • «کدگذاری `UTF-8`». </span>|
| <span dir='ltr'>`<title>{% block title %}VideoHub{% endblock %}</title>`</span> |<span dir='rtl'> • «عنوان صفحه». `block` = «بلوک قابل جایگزینی». </span>|
| <span dir='ltr'>`{% static 'videos/videos.css' %}`</span> |<span dir='rtl'> • **«مسیر فایل `CSS`»**. </span>|
| <span dir='ltr'>`<a href="{% url 'videos:dashboard' %}" class="brand">VideoHub</a>`</span> |<span dir='rtl'> • «لینک به داشبورد». <span dir='ltr'>`{% url 'videos:dashboard' %}`</span> = «`URL` معکوس». </span>|
| <span dir='ltr'>`{% if user.is_authenticated %}`</span> |<span dir='rtl'> • «اگه کاربر لاگین کرده». </span>|
| <span dir='ltr'>`<a href="{% url 'videos:upload' %}">Upload</a>`</span> |<span dir='rtl'> • «لینک آپلود». </span>|
| <span dir='ltr'>`{{ user.username }}`</span> |<span dir='rtl'> • «یوزرنیم». </span>|
| <span dir='ltr'>`<form method="post" action="{% url 'logout' %}">`</span> |<span dir='rtl'> • «فرم `POST` برای `logout`». </span>|
| <span dir='ltr'>`{% csrf_token %}`</span> |<span dir='rtl'> • «توکن `CSRF`». </span>|
| <span dir='ltr'>`<button type="submit">Log out</button>`</span> |<span dir='rtl'> • «دکمه». </span>|
| <span dir='ltr'>`{% else %}<a href="{% url 'login' %}">Log in</a>{% endif %}`</span> |<span dir='rtl'> • «اگه لاگین نکرده، لینک ورود». </span>|
| <span dir='ltr'>`{% block content %}{% endblock %}`</span> |<span dir='rtl'> • «بلوک محتوا». قالب فرزند این رو پر می‌کنه. </span>|
| <span dir='ltr'>`<footer class="footer">`</span> |<span dir='rtl'> • «پاورقی». </span>|

</div>

---

### 🔹 فایل ۲۰: `videos/templates/videos/dashboard.html`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** نمایش لیست ویدئوهای کاربر.</span> <br>

</div>

```html
{% extends "videos/base.html" %}
{% block title %}My Videos — VideoHub{% endblock %}
{% block content %}
<h1>My Videos</h1>
<p><a href="{% url 'videos:upload' %}" class="btn">+ Upload new video</a></p>

{% if videos %}
<table class="table">
  <thead><tr><th>Title</th><th>Status</th><th>Created</th><th></th></tr></thead>
  <tbody>
    {% for v in videos %}
      <tr>
        <td>{{ v.title }}</td>
        <td><span class="badge badge-{{ v.status }}">{{ v.status }}</span></td>
        <td>{{ v.created_at|date:"Y-m-d H:i" }}</td>
        <td><a href="{% url 'videos:video_detail' v.id %}" class="btn">View</a></td>
      </tr>
    {% endfor %}
  </tbody>
</table>
{% else %}
<p class="empty">No videos yet. Upload your first one!</p>
{% endif %}
{% endblock %}
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`{% extends "videos/base.html" %}`</span> |<span dir='rtl'> • «از قالب پایه ارث ببر». </span>|
| <span dir='ltr'>`{% block content %}`</span> |<span dir='rtl'> • «شروع بلوک محتوا». </span>|
| <span dir='ltr'>`<h1>My Videos</h1>`</span> |<span dir='rtl'> • «عنوان اصلی». </span>|
| <span dir='ltr'>`<a href="{% url 'videos:upload' %}" class="btn">+ Upload new video</a>`</span> |<span dir='rtl'> • «لینک آپلود». </span>|
| <span dir='ltr'>`{% if videos %}`</span> |<span dir='rtl'> • «اگه ویدئو داره». </span>|
| <span dir='ltr'>`{% for v in videos %}`</span> |<span dir='rtl'> • «حلقه روی ویدئوها». </span>|
| <span dir='ltr'>`{{ v.title }}`</span> |<span dir='rtl'> • «عنوان». </span>|
| <span dir='ltr'>`<span class="badge badge-{{ v.status }}">{{ v.status }}</span>`</span> |<span dir='rtl'> • **«`badge` با کلاس پویا»**. مثلاً <span dir='ltr'>`badge-uploading`</span>، <span dir='ltr'>`badge-published`</span>. </span>|
| <span dir='ltr'>`{{ v.created_at\|date:"Y-m-d H:i" }}`</span> |<span dir='rtl'> • **«فرمت زمان»**. <span dir='ltr'>`\|date`</span> = فیلتر `Django`. خروجی: مثلاً <span dir='ltr'>`2026-12-19 22:15`</span>. </span>|
| <span dir='ltr'>`<a href="{% url 'videos:video_detail' v.id %}" class="btn">View</a>`</span> |<span dir='rtl'> • «لینک جزئیات». </span>|
| <span dir='ltr'>`{% else %}<p class="empty">No videos yet. Upload your first one!</p>{% endif %}`</span> |<span dir='rtl'> • «اگه ویدئو نبود، پیام». </span>|

</div>

---

### 🔹 فایل ۲۱: `videos/templates/videos/upload.html`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** **فرم آپلود + `JS` چانک‌کننده**. این مهم‌ترین صفحه‌ی پروژه‌ست — فایل رو تیکه‌تیکه می‌فرسته + پیشرفت آپلود و ترنسکد رو نشون می‌ده.</span> <br>

</div>

```html
{% extends "videos/base.html" %}
{% block title %}Upload — VideoHub{% endblock %}
{% block content %}
<h1>Upload a video</h1>

<form id="upload-form" class="form">
  <p>
    <label>Title<br><input type="text" id="title" required></label>
  </p>
  <p>
    <label>Description<br><textarea id="description" rows="3"></textarea></label>
  </p>
  <p>
    <label>Video file<br><input type="file" id="file" accept="video/*" required></label>
  </p>
  <button type="submit" class="btn" id="upload-btn">Upload</button>
</form>

<div id="upload-status" class="progress-block" style="display:none">
  <p id="upload-text">Starting...</p>
  <div class="progress-bar"><div class="progress-fill" id="upload-fill"></div></div>
</div>

<div id="transcode-status" class="progress-block" style="display:none">
  <p id="transcode-text">Transcoding...</p>
  <div class="progress-bar"><div class="progress-fill" id="transcode-fill"></div></div>
  <p><a href="#" id="video-link" class="btn">View video</a></p>
</div>

<script>
const csrftoken = (function() {
  const m = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/);
  return m ? decodeURIComponent(m[1]) : '';
})();

document.getElementById('upload-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const title = document.getElementById('title').value.trim();
  const description = document.getElementById('description').value.trim();
  const file = document.getElementById('file').files[0];
  if (!file) return;

  document.getElementById('upload-status').style.display = 'block';
  document.getElementById('upload-text').textContent = 'Initializing...';
  document.getElementById('upload-btn').disabled = true;

  const initRes = await fetch('/api/init/', {
    method: 'POST',
    headers: {'Content-Type': 'application/json', 'X-CSRFToken': csrftoken},
    body: JSON.stringify({title, description, file_size: file.size}),
  });
  const initData = await initRes.json();
  if (!initRes.ok) {
    document.getElementById('upload-text').textContent = 'Error: ' + (initData.error || 'unknown');
    return;
  }

  const {video_id, chunk_size, total_chunks} = initData;

  for (let i = 0; i < total_chunks; i++) {
    const start = i * chunk_size;
    const end = Math.min(start + chunk_size, file.size);
    const blob = file.slice(start, end);

    const fd = new FormData();
    fd.append('chunk_index', i);
    fd.append('file', blob, `chunk_${i}.part`);

    const res = await fetch(`/api/${video_id}/chunk/`, {
      method: 'POST',
      headers: {'X-CSRFToken': csrftoken},
      body: fd,
    });
    const data = await res.json();
    if (!res.ok) {
      document.getElementById('upload-text').textContent = 'Error: ' + (data.error || 'unknown');
      return;
    }
    const percent = (data.received / data.total) * 100;
    document.getElementById('upload-fill').style.width = percent + '%';
    document.getElementById('upload-text').textContent = `${percent.toFixed(0)}% (${data.received}/${data.total} chunks)`;
  }

  document.getElementById('upload-text').textContent = 'Upload complete. Transcode starting...';
  document.getElementById('transcode-status').style.display = 'block';
  document.getElementById('video-link').href = `/videos/${video_id}/`;

  async function pollStatus() {
    const res = await fetch(`/api/${video_id}/status/`, {headers: {'X-CSRFToken': csrftoken}});
    const data = await res.json();

    if (data.status === 'published') {
      document.getElementById('transcode-text').textContent = 'Done! Published.';
      document.getElementById('transcode-fill').style.width = '100%';
      return;
    }
    if (data.status === 'failed') {
      document.getElementById('transcode-text').textContent = 'Transcode failed.';
      return;
    }
    const total = data.total_qualities || 1;
    const percent = (data.transcoded_qualities / total) * 100;
    document.getElementById('transcode-fill').style.width = percent + '%';
    document.getElementById('transcode-text').textContent =
      `Transcoding: ${data.transcoded_qualities}/${total} qualities (${data.status})`;
    setTimeout(pollStatus, 2000);
  }
  pollStatus();
});
</script>
{% endblock %}
```

<div align='center' dir='rtl'>

| بخش | تشریح |
|-----|-------|
| <span dir='ltr'>`<form id="upload-form" class="form">`</span> |<span dir='rtl'> • «فرم». `id` برای `JS`. </span>|
| <span dir='ltr'>`<input type="text" id="title" required>`</span> |<span dir='rtl'> • «فیلد عنوان». `required` = «اجباری». </span>|
| <span dir='ltr'>`<textarea id="description" rows="3">`</span> |<span dir='rtl'> • «توضیحات، ۳ خطی». </span>|
| <span dir='ltr'>`<input type="file" id="file" accept="video/*" required>`</span> |<span dir='rtl'> • «فیلد فایل». <span dir='ltr'>`accept="video/*"`</span> = «فقط ویدئو». </span>|
| <span dir='ltr'>`<div id="upload-status" ... style="display:none">`</span> |<span dir='rtl'> • «بخش پیشرفت آپلود». اول مخفی (`display:none`). </span>|
| <span dir='ltr'>`<div class="progress-bar">`</span> |<span dir='rtl'> • «نوار پیشرفت». </span>|
| <span dir='ltr'>`<div class="progress-fill" id="upload-fill">`</span> |<span dir='rtl'> • «بخش پرشده‌ی نوار». `width` با `JS` تنظیم می‌شه. </span>|
| <span dir='ltr'>`const csrftoken = ...`</span> |<span dir='rtl'> • **«خواندن `csrftoken` از `cookie`»**. <span dir='ltr'>`Django`</span> توکن رو توی `cookie` می‌ذاره. <span dir='ltr'>`match(...)`</span> = «جستجوی `regex`». <span dir='ltr'>`decodeURIComponent`</span> = «رمزگشایی». </span>|
| <span dir='ltr'>`document.getElementById('upload-form').addEventListener('submit', async (e) => {...})`</span> |<span dir='rtl'> • **«گوش دادن به `submit` فرم»**. <span dir='ltr'>`e.preventDefault()`</span> = «جلوی رفتار پیش‌فرض (فرستادن فرم) رو بگیر». `async` = «تابع async که می‌تونه `await` داشته باشه». </span>|
| <span dir='ltr'>`const title = ...`</span> |<span dir='rtl'> • «مقدار عنوان». <span dir='ltr'>`.trim()`</span> = «حذف فاصله‌های اضافه». </span>|
| <span dir='ltr'>`const file = document.getElementById('file').files[0]`</span> |<span dir='rtl'> • «فایل انتخاب‌شده». <span dir='ltr'>`files[0]`</span> = «اولین فایل». </span>|
| <span dir='ltr'>`if (!file) return;`</span> |<span dir='rtl'> • «اگه فایلی نبود، برگرد». </span>|
| <span dir='ltr'>`document.getElementById('upload-status').style.display = 'block'`</span> |<span dir='rtl'> • «نشون دادن بخش پیشرفت». </span>|
| <span dir='ltr'>`document.getElementById('upload-btn').disabled = true`</span> |<span dir='rtl'> • «دکمه‌ی آپلود رو غیرفعال کن». جلوگیری از دوبار کلیک. </span>|
| <span dir='ltr'>`const initRes = await fetch('/api/init/', {...})`</span> |<span dir='rtl'> • **«`POST` به <span dir='ltr'>`/api/init/`</span>»**. `await` = «صبر کن تا پاسخ بیاد». `fetch` = «درخواست `HTTP`». <span dir='ltr'>`headers`</span> = «<span dir='ltr'>`Content-Type: application/json`</span>» + «<span dir='ltr'>`X-CSRFToken`</span>». <span dir='ltr'>`body`</span> = «`JSON` داده‌ها». </span>|
| <span dir='ltr'>`const initData = await initRes.json()`</span> |<span dir='rtl'> • «پاسخ رو به `JSON` تبدیل کن». </span>|
| <span dir='ltr'>`if (!initRes.ok) { ...; return; }`</span> |<span dir='rtl'> • «اگه خطا، پیام نشون بده و برگرد». </span>|
| <span dir='ltr'>`const {video_id, chunk_size, total_chunks} = initData`</span> |<span dir='rtl'> • **«`destructuring`»**. مقادیر رو از `initData` جدا کن. </span>|
| <span dir='ltr'>`for (let i = 0; i < total_chunks; i++) { ... }`</span> |<span dir='rtl'> • **«حلقه روی تیکه‌ها»**. </span>|
| <span dir='ltr'>`const start = i * chunk_size;`</span> |<span dir='rtl'> • «بایت شروع». </span>|
| <span dir='ltr'>`const end = Math.min(start + chunk_size, file.size);`</span> |<span dir='rtl'> • «بایت پایان». `Math.min` = «حداقل». </span>|
| <span dir='ltr'>`const blob = file.slice(start, end);`</span> |<span dir='rtl'> • **«برش فایل»**. `slice` = «یه بخش از فایل». </span>|
| <span dir='ltr'>`const fd = new FormData();`</span> |<span dir='rtl'> • «`FormData`» = «ساختار داده‌ی فرم». </span>|
| <span dir='ltr'>`fd.append('chunk_index', i);`</span> |<span dir='rtl'> • «اضافه کردن شماره‌ی تیکه». </span>|
| <span dir='ltr'>`fd.append('file', blob, 'chunk_i.part');`</span> |<span dir='rtl'> • «اضافه کردن فایل». پارامتر سوم = «اسم فایل». </span>|
| <span dir='ltr'>`const res = await fetch('/api/${video_id}/chunk/', {...})`</span> |<span dir='rtl'> • **«`POST` به <span dir='ltr'>`/api/<id>/chunk/`</span>»**. `body: fd` = «بدنه‌ی `FormData`». </span>|
| <span dir='ltr'>`if (!res.ok) { ...; return; }`</span> |<span dir='rtl'> • «اگه خطا، برگرد». </span>|
| <span dir='ltr'>`const percent = (data.received / data.total) * 100;`</span> |<span dir='rtl'> • «درصد پیشرفت». </span>|
| <span dir='ltr'>`document.getElementById('upload-fill').style.width = percent + '%';`</span> |<span dir='rtl'> • **«تنظیم عرض نوار»**. مثلاً <span dir='ltr'>`50%`</span>. </span>|
| <span dir='ltr'>`document.getElementById('upload-text').textContent = ...`</span> |<span dir='rtl'> • «متن پیشرفت». <span dir='ltr'>`toFixed(0)`</span> = «۰ رقم اعشار». </span>|
| <span dir='ltr'>`document.getElementById('transcode-status').style.display = 'block'`</span> |<span dir='rtl'> • «نشون دادن بخش ترنسکد». </span>|
| <span dir='ltr'>`document.getElementById('video-link').href = '/videos/${video_id}/'`</span> |<span dir='rtl'> • «لینک به صفحه‌ی ویدئو». </span>|
| <span dir='ltr'>`async function pollStatus() { ... }`</span> |<span dir='rtl'> • **«تابع `polling`»**. هر ۲ ثانیه وضعیت رو می‌گیره. </span>|
| <span dir='ltr'>`const res = await fetch('/api/${video_id}/status/', ...)`</span> |<span dir='rtl'> • «`GET` به <span dir='ltr'>`/api/<id>/status/`</span>». </span>|
| <span dir='ltr'>`if (data.status === 'published') { ...; return; }`</span> |<span dir='rtl'> • «اگه منتشر شد، پیام نشون بده و برگرد». </span>|
| <span dir='ltr'>`if (data.status === 'failed') { ...; return; }`</span> |<span dir='rtl'> • «اگه شکست خورد، پیام». </span>|
| <span dir='ltr'>`const total = data.total_qualities \|\| 1;`</span> |<span dir='rtl'> • «تعداد کل کیفیت‌ها». <span dir='ltr'>`\|\| 1`</span> = «اگه صفر بود، ۱». جلوگیری از تقسیم بر صفر. </span>|
| <span dir='ltr'>`const percent = (data.transcoded_qualities / total) * 100;`</span> |<span dir='rtl'> • «درصد پیشرفت ترنسکد». </span>|
| <span dir='ltr'>`setTimeout(pollStatus, 2000);`</span> |<span dir='rtl'> • **«۲ ثانیه صبر کن، بعد دوباره `pollStatus`»**. </span>|

</div>

---

### 🔹 فایل ۲۲: `videos/templates/videos/video_detail.html`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** نمایش ویدئو + دانلود کیفیت‌ها.</span> <br>

</div>

```html
{% extends "videos/base.html" %}
{% block title %}{{ video.title }} — VideoHub{% endblock %}
{% block content %}
<h1>{{ video.title }}</h1>
<p class="muted">{{ video.description|default:"" }}</p>
<p><span class="badge badge-{{ video.status }}">{{ video.status }}</span></p>

{% if video.original_file %}
<h2>Original</h2>
<video controls width="640" src="{{ video.original_file.url }}"></video>
{% endif %}

<h2>Qualities</h2>
{% if qualities %}
<table class="table">
  <thead><tr><th>Quality</th><th>Status</th><th></th></tr></thead>
  <tbody>
    {% for q in qualities %}
      <tr>
        <td>{{ q.quality_label }}</td>
        <td><span class="badge badge-{{ q.status }}">{{ q.status }}</span></td>
        <td>
          {% if q.file %}
            <a href="{{ q.file.url }}" target="_blank" class="btn">Download</a>
          {% endif %}
        </td>
      </tr>
    {% endfor %}
  </tbody>
</table>
{% else %}
<p class="empty">No qualities yet.</p>
{% endif %}
{% endblock %}
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`{{ video.description\|default:"" }}`</span> |<span dir='rtl'> • «توضیحات». <span dir='ltr'>`\|default:""`</span> = «اگه خالی بود، رشته خالی». </span>|
| <span dir='ltr'>`<span class="badge badge-{{ video.status }}">{{ video.status }}</span>`</span> |<span dir='rtl'> • «`badge` با کلاس پویا». </span>|
| <span dir='ltr'>`{% if video.original_file %}`</span> |<span dir='rtl'> • «اگه فایل اصلی داشت». </span>|
| <span dir='ltr'>`<video controls width="640" src="{{ video.original_file.url }}"></video>`</span> |<span dir='rtl'> • **«پخش‌کننده‌ی ویدئو»**. `controls` = «دکمه‌های پخش». `src` = «<span dir='ltr'>`URL`</span> فایل». <span dir='ltr'>`width="640"`</span> = «عرض». </span>|
| <span dir='ltr'>`{% for q in qualities %}`</span> |<span dir='rtl'> • «حلقه روی کیفیت‌ها». </span>|
| <span dir='ltr'>`{{ q.quality_label }}`</span> |<span dir='rtl'> • «اسم کیفیت» (مثلاً <span dir='ltr'>`1080p`</span>). </span>|
| <span dir='ltr'>`{% if q.file %}<a href="{{ q.file.url }}" target="_blank">Download</a>{% endif %}`</span> |<span dir='rtl'> • «اگه فایل داشت، لینک دانلود». <span dir='ltr'>`target="_blank"`</span> = «تب جدید». </span>|

</div>

---

### 🔹 فایل ۲۳: `videos/templates/registration/login.html`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** قالب لاگین ساده (`Django` خودش فرم رو می‌سازه).</span> <br>

</div>

```html
{% extends "videos/base.html" %}
{% block title %}Log in — VideoHub{% endblock %}
{% block content %}
<h1>Log in</h1>
<form method="post" class="form">
  {% csrf_token %}
  {{ form.as_p }}
  <button type="submit" class="btn">Log in</button>
</form>
{% endblock %}
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`{{ form.as_p }}`</span> |<span dir='rtl'> • **«فرم با پاراگراف»**. `Django` خودش فرم لاگین رو از `django.contrib.auth.urls` می‌سازه. </span>|
| <span dir='ltr'>`{% csrf_token %}`</span> |<span dir='rtl'> • «توکن `CSRF`». </span>|

</div>

---

### 🔹 فایل ۲۴: `videos/static/videos/videos.css`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** `CSS` خام. بدون `Bootstrap`، بدون `Tailwind`.</span> <br>

</div>

```css
* { box-sizing: border-box; }
body { margin: 0; font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; background: #f6f7fb; color: #1f2330; min-height: 100vh; display: flex; flex-direction: column; }
.topbar { display: flex; align-items: center; justify-content: space-between; padding: 12px 24px; background: #1f2330; color: #fff; }
.topbar .brand { color: #ffb648; font-weight: 700; text-decoration: none; font-size: 1.1rem; }
.topbar nav { display: flex; align-items: center; gap: 14px; }
.topbar nav a { color: #ffb648; text-decoration: none; }
.muted { color: #9aa0aa; }
.inline { display: inline; margin: 0; }
.link-btn { background: none; border: none; color: #ffb648; cursor: pointer; font: inherit; padding: 0; text-decoration: underline; }
.container { flex: 1; max-width: 1000px; margin: 0 auto; padding: 32px 24px; width: 100%; }
.table { width: 100%; border-collapse: collapse; background: #fff; border-radius: 8px; overflow: hidden; box-shadow: 0 1px 3px rgba(0,0,0,0.06); }
.table th, .table td { padding: 10px 14px; text-align: left; border-bottom: 1px solid #eef0f4; }
.table th { background: #f1f3f9; font-size: 0.85rem; text-transform: uppercase; color: #4a5060; }
.badge { display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 0.75rem; background: #e6f0ff; color: #1e40af; }
.badge-uploading, .badge-pending { background: #fff2cc; color: #8a6100; }
.badge-transcoding, .badge-processing { background: #e0e7ff; color: #3730a3; }
.badge-published, .badge-ready { background: #d4f5d5; color: #146b2c; }
.badge-failed { background: #fbd5d5; color: #7a1f1f; }
.btn { display: inline-block; padding: 6px 12px; border-radius: 6px; background: #1f2330; color: #fff; text-decoration: none; font-size: 0.9rem; border: none; cursor: pointer; }
.btn:hover { background: #363c52; }
.btn:disabled { opacity: 0.6; cursor: not-allowed; }
.form { background: #fff; padding: 20px; border-radius: 8px; max-width: 600px; box-shadow: 0 1px 3px rgba(0,0,0,0.06); }
.form p { margin: 0 0 12px; }
.form input[type="text"], .form textarea { width: 100%; padding: 8px 10px; border: 1px solid #ccd2dd; border-radius: 6px; font: inherit; }
.progress-block { background: #fff; padding: 16px; border-radius: 8px; margin-top: 16px; box-shadow: 0 1px 3px rgba(0,0,0,0.06); }
.progress-bar { width: 100%; height: 24px; background: #e5e7eb; border-radius: 12px; overflow: hidden; }
.progress-fill { height: 100%; background: linear-gradient(90deg, #0066cc, #00b4d8); width: 0%; transition: width 0.3s ease; }
.empty { padding: 16px; background: #fff; border-radius: 8px; text-align: center; color: #6b7280; }
.footer { padding: 16px 24px; text-align: center; color: #6b7280; }
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`* { box-sizing: border-box; }`</span> |<span dir='rtl'> • «`border` و `padding` داخل `width` حساب». </span>|
| <span dir='ltr'>`body { display: flex; flex-direction: column; min-height: 100vh; }`</span> |<span dir='rtl'> • «صفحه‌ی چسبناک به پایین». </span>|
| <span dir='ltr'>`.container { flex: 1; ... }`</span> |<span dir='rtl'> • «`container` فضای باقی‌مونده رو پر کنه». `footer` می‌چسبه به پایین. </span>|
| <span dir='ltr'>`.badge-uploading { background: #fff2cc; ... }`</span> |<span dir='rtl'> • «زرد برای `uploading`». </span>|
| <span dir='ltr'>`.badge-transcoding { background: #e0e7ff; ... }`</span> |<span dir='rtl'> • «آبی برای `transcoding`». </span>|
| <span dir='ltr'>`.badge-published { background: #d4f5d5; ... }`</span> |<span dir='rtl'> • «سبز برای `published`». </span>|
| <span dir='ltr'>`.badge-failed { background: #fbd5d5; ... }`</span> |<span dir='rtl'> • «قرمز برای `failed`». </span>|
| <span dir='ltr'>`.progress-bar { width: 100%; height: 24px; ... }`</span> |<span dir='rtl'> • «نوار پیشرفت». </span>|
| <span dir='ltr'>`.progress-fill { width: 0%; transition: width 0.3s ease; }`</span> |<span dir='rtl'> • **«بخش پرشده»**. <span dir='ltr'>`width: 0%`</span> = «اولیه خالی». `transition` = «تغییر نرم عرض در ۰.۳ ثانیه». </span>|
| <span dir='ltr'>`.btn:disabled { opacity: 0.6; cursor: not-allowed; }`</span> |<span dir='rtl'> • «دکمه‌ی غیرفعال». `opacity: 0.6` = «نیمه‌شفاف». `cursor: not-allowed` = «موس ممنوع». </span>|

</div>

---

## 🚀 بخش ۵: اجرا و تست

<div align='right' dir='rtl'>

### <span dir='rtl'>ترمینال ۱ — راه‌اندازی</span> <br>

</div>

```powershell
cd projects/20-video-transcode-chunked-upload
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py makemigrations videos
python manage.py migrate
python manage.py createsuperuser
```

<div align='right' dir='rtl'>

**ساخت ویدئوی تست:**

</div>

```powershell
python manage.py create_test_video --duration 5 --size 640x360 --bitrate 500k    # کوچیک (سریع)

python manage.py create_test_video --duration 5 --size 1280x720 --bitrate 1500k  # بزرگ‌تر (chunked upload واقعی)
```

<div align='right' dir='rtl'>

### <span dir='rtl'>ترمینال ۲ — Django</span> <br>

</div>

```powershell
python manage.py runserver
```

<div align='right' dir='rtl'>

### <span dir='rtl'>ترمینال ۳ — Worker (ویندوز: <span dir='ltr'>`--pool=threads`</span>)</span> <br>

</div>

```powershell
celery -A config worker -l info -Q uploads,transcoding,default --pool=threads --concurrency=3
```

<div align='right' dir='rtl'>

> **چرا <span dir='ltr'>`--pool=threads`</span>؟** هر `transcode_quality` یه `subprocess.run(ffmpeg)` صدا می‌زنه. پایتون موقع <span dir='ltr'>`subprocess`</span> <span dir='ltr'>`GIL`</span> رو آزاد می‌کنه، پس threadها **واقعاً موازی** اجرا می‌شن. <span dir='ltr'>`--pool=solo`</span> ترتیبیه (<span dir='ltr'>~۳</span> برابر کندتر).

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'>تست ۱ — آپلود ویدئوی کوچیک</span> <br>
<span dir='rtl'>۱. لاگین در <span dir='ltr'>`http://127.0.0.1:8000/accounts/login/`</span></span> <br>
<span dir='rtl'>۲. برو <span dir='ltr'>`/upload/`</span></span> <br>
<span dir='rtl'>۳. فرم رو پر کن، <span dir='ltr'>`test_video.mp4`</span> رو انتخاب کن</span> <br>
<span dir='rtl'>۴. **Upload** بزن</span> <br>
<span dir='rtl'>**انتظار:**</span> <br>
<span dir='rtl'>• نوار پیشرفت آپلود: <span dir='ltr'>`0% → 100%`</span></span> <br>
<span dir='rtl'>• بعد نوار پیشرفت ترنسکد: <span dir='ltr'>`0/3 → 3/3`</span></span> <br>
<span dir='rtl'>• بعد «Done! Published.»</span> <br>

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'>تست ۲ — چک pipeline در Worker</span> <br>
<span dir='rtl'>**انتظار در ترمینال Worker:**</span> <br>

</div>

```
Task videos.tasks.finalize_upload[...] succeeded: 'Video 1 finalized'
Task videos.tasks.transcode_video[...] succeeded: 'Dispatched 3 qualities for 1'
Task videos.tasks.transcode_quality[...] succeeded: 'Transcoded 1 to 1080p'
Task videos.tasks.transcode_quality[...] succeeded: 'Transcoded 1 to 720p'
Task videos.tasks.transcode_quality[...] succeeded: 'Transcoded 1 to 480p'
Task videos.tasks.finalize_transcode[...] succeeded: 'Video 1 published'
```

<div align='right' dir='rtl'>

### <span dir='rtl'>تست ۳ — چک فایل‌سیستم</span> <br>
<span dir='rtl'>• <span dir='ltr'>`media/videos/originals/video_1.mp4`</span> — original ترکیب‌شده ✅</span> <br>
<span dir='rtl'>• <span dir='ltr'>`media/videos/qualities/video_1_1080p.mp4`</span>, <span dir='ltr'>`video_1_720p.mp4`</span>, <span dir='ltr'>`video_1_480p.mp4`</span> — ۳ کیفیت ✅</span> <br>
<span dir='rtl'>• <span dir='ltr'>`media/videos/chunks/`</span> — **خالی** (تیکه‌ها بعد از ترکیب پاک شدن) ✅</span> <br>

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'>تست ۴ — چک admin</span> <br>
<span dir='rtl'>• <span dir='ltr'>`/admin/videos/video/`</span> ← <span dir='ltr'>`status=published`</span></span> <br>
<span dir='rtl'>• <span dir='ltr'>`/admin/videos/videoquality/`</span> ← ۳ ردیف با <span dir='ltr'>`status=ready`</span></span> <br>

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'>تست ۵ — تأیید chunked upload</span> <br>
<span dir='rtl'>اگه از فایل بزرگ‌تر (<span dir='ltr'>`--bitrate 1500k`</span>) استفاده کردی، مرورگر **۲ تیکه** می‌فرسته. چک کن <span dir='ltr'>`media/videos/chunks/`</span> حین آپلود (قبل از <span dir='ltr'>`finalize_upload`</span>): ۲ فایل.</span> <br>

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'>تست ۶ — Idempotency</span> <br>
<span dir='rtl'>همون تیکه رو دوباره آپلود کن ← `get_or_create` می‌گه «قبلاً بود» ← `was_duplicate: true`. فایل تکراری ساخته نمی‌شه.</span> <br>

</div>

---

## ✅ چک‌لیست موفقیت

<div align='right' dir='rtl'>

<span dir='rtl'>• [ ] <span dir='ltr'>`memurai-cli ping`</span> ← `PONG`</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>`python manage.py migrate`</span> بدون خطا</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>`create_test_video`</span> فایل می‌سازه</span> <br>
<span dir='rtl'>• [ ] Worker با <span dir='ltr'>`--pool=threads --concurrency=3`</span></span> <br>
<span dir='rtl'>• [ ] تست ۱: آپلود از <span dir='ltr'>`/upload/`</span> ← نوار پیشرفت</span> <br>
<span dir='rtl'>• [ ] تست ۲: Worker لاگ کامل</span> <br>
<span dir='rtl'>• [ ] تست ۳: فایل‌ها درست، <span dir='ltr'>`chunks/`</span> خالی</span> <br>
<span dir='rtl'>• [ ] تست ۴: <span dir='ltr'>Admin</span>: <span dir='ltr'>video</span> <span dir='ltr'>`published`</span>، ۳ کیفیت <span dir='ltr'>`ready`</span></span> <br>
<span dir='rtl'>• [ ] تست ۵: فایل بزرگ ← ۲+ تیکه</span> <br>
<span dir='rtl'>• [ ] تست ۶: Idempotency</span> <br>

</div>

---

## ⚠️ نکته‌های مهم

<div align='right' dir='rtl'>

### <span dir='rtl'>۱. ویندوز: Worker با <span dir='ltr'>`--pool=threads --concurrency=3`</span></span> <br>
<span dir='rtl'>پیش‌فرض `prefork` روی ویندوز کار نمی‌کنه. دو گزینه:</span> <br>
<span dir='rtl'>• <span dir='ltr'>`--pool=threads --concurrency=3`</span> — **موازی** (۳ کیفیت هم‌زمان) ✅ پیشنهاد</span> <br>
<span dir='rtl'>• <span dir='ltr'>`--pool=solo`</span> — ترتیبی (<span dir='ltr'>~۳</span> برابر کندتر)</span> <br>

### <span dir='rtl'>۲. چرا ترنسکد کند هست (طبیعی، نه باگ)</span> <br>
<span dir='rtl'><span dir='ltr'>`FFmpeg`</span> <span dir='ltr'>**CPU-bound**</span> هست. ویدئوی ۵ ثانیه <span dir='ltr'>۷۲۰p</span> روی یه لپ‌تاپ ← ۳۰-۱۸۰ ثانیه برای هر کیفیت. ۳ کیفیت موازی ← ۲-۳ دقیقه کل. **طبیعیه.**</span> <br>

### <span dir='rtl'>۳. <span dir='ltr'>`-preset ultrafast`</span> vs <span dir='ltr'>`-preset veryfast`</span></span> <br>
<span dir='rtl'>• <span dir='ltr'>`veryfast`</span> — کیفیت خوب، کندتر</span> <br>
<span dir='rtl'>• <span dir='ltr'>`ultrafast`</span> — کیفیت پایین‌تر، **۳-۵ برابر سریع‌تر**</span> <br>
<span dir='rtl'>در <span dir='ltr'>`dev`</span>: <span dir='ltr'>`ultrafast`</span>. در <span dir='ltr'>`production`</span>: <span dir='ltr'>`veryfast`</span> یا `medium`.</span> <br>

### <span dir='rtl'>۴. <span dir='ltr'>Django 5.0.x</span> + <span dir='ltr'>Python 3.14</span> = کرش ادمین</span> <br>
<span dir='rtl'><span dir='ltr'>`Django < 5.2.8`</span> روی <span dir='ltr'>`Python 3.14`</span> کرش می‌کنه. ارتقاء بده به <span dir='ltr'>`>=5.2.8`</span>.</span> <br>

### <span dir='rtl'>۵. DB منبع حقیقته، نه Redis</span> <br>
<span dir='rtl'>• **Idempotency تیکه**: <span dir='ltr'>`unique_together(video, chunk_index)`</span> در `DB`</span> <br>
<span dir='rtl'>• **Idempotency کیفیت**: <span dir='ltr'>`unique_together(video, quality_label)`</span></span> <br>
<span dir='rtl'>• `Redis` فقط برای **lock** و **progress**</span> <br>

### <span dir='rtl'>۶. انتقال اتمیک `finalize_upload`</span> <br>
<span dir='rtl'><span dir='ltr'>`Video.objects.filter(pk=video_id, status=UPLOADING).update(status=TRANSCODING)`</span></span> <br>
<span dir='rtl'>**چرا؟** اگه دو `Worker` هم‌زمان `finalize_upload` رو صدا بزنن، فقط اولی `UPDATE` رو می‌بره. دومی `updated=0` می‌گیره و early برمی‌گرده. **بدون `double-transcode`.**</span> <br>

### <span dir='rtl'> ۷. پاک‌سازی تیکه‌ها با Signal</span> <br>
<span dir='rtl'>وقتی `finalize_upload` صدا می‌زنه <span dir='ltr'>`chunks.delete()`</span>، سیگنال `post_delete` فایل‌های تیکه رو از دیسک پاک می‌کنه. **بدون signal، فایل‌ها برای همیشه می‌مونن.**</span> <br>

</div>

---

## 🧠 جمع‌بندی مفاهیم

<div align='right' dir='rtl'>

### <span dir='rtl'> این پروژه چه چیزی به ما یاد داد؟</span> <br>
<span dir='rtl'>۱. **<span dir='ltr'>Chunked Upload</span>** — فایل رو سمت `client` تیکه کن، `N` درخواست بفرست، سمت سرور ترکیب کن.</span> <br>
<span dir='rtl'>۲. **<span dir='ltr'>Resume capability</span>** — <span dir='ltr'>`unique_together(video, chunk_index)`</span> + <span dir='ltr'>`get_or_create`</span>.</span> <br>
<span dir='rtl'>۳. **ترنسکد موازی با <span dir='ltr'>Chord</span>** — <span dir='ltr'>`chord([transcode_quality.s(...)])(finalize_transcode.s(...))`</span>.</span> <br>
<span dir='rtl'>۴. **انتقال اتمیک** — <span dir='ltr'>`filter(...).update(...)`</span> — فقط یه `Worker` برنده.</span> <br>
<span dir='rtl'>۵. **<span dir='ltr'>Distributed Lock</span>** — <span dir='ltr'>`SET NX EX`</span> برای هر ویدئو.</span> <br>
<span dir='rtl'>۶. **<span dir='ltr'>Idempotency</span>** — <span dir='ltr'>`unique_together(video, chunk_index)`</span> و <span dir='ltr'>`(video, quality_label)`</span>.</span> <br>
<span dir='rtl'>۷. **<span dir='ltr'>Progress</span> در <span dir='ltr'>Redis Hash</span>** — <span dir='ltr'>`HSET`</span> + <span dir='ltr'>`HINCRBY`</span>.</span> <br>
<span dir='rtl'>۸. **پاک‌سازی فایل با signal** — <span dir='ltr'>`post_delete`</span> روی <span dir='ltr'>`VideoChunk`</span>.</span> <br>
<span dir='rtl'>۹. **<span dir='ltr'>`subprocess`</span> + <span dir='ltr'>threads</span>** — <span dir='ltr'>`subprocess.run()`</span> <span dir='ltr'>`GIL`</span> رو آزاد می‌کنه، <span dir='ltr'>`--pool=threads`</span> واقعاً موازی.</span> <br>
<span dir='rtl'>۱۰. **<span dir='ltr'>`imageio-ffmpeg`</span>** — <span dir='ltr'>`FFmpeg`</span> باندل‌شده.</span> <br>
<span dir='rtl'>۱۱. **<span dir='ltr'>Retry</span> + <span dir='ltr'>`acks_late`</span>** — <span dir='ltr'>`autoretry_for`</span>, <span dir='ltr'>`max_retries=2`</span>.</span> <br>
<span dir='rtl'>۱۲. **<span dir='ltr'>DLQ</span> با <span dir='ltr'>signals</span>** — <span dir='ltr'>`task_failure`</span> ← <span dir='ltr'>`videos:dlq`</span>.</span> <br>

</div>

---

## ⚠️ نکته امنیتی

<div align='center' dir='rtl'>

| تنظیم |<span dir='rtl'> فعلی (dev) </span>|<span dir='rtl'> نیاز production </span>|
|-------|-----------|-----------------|
| <span dir='ltr'>`SECRET_KEY`</span> |<span dir='rtl'> Hard-coded </span>|<span dir='rtl'> راز تصادفی در <span dir='ltr'>`.env`</span> </span>|
| <span dir='ltr'>`DEBUG`</span> | <span dir='ltr'>`True`</span> | <span dir='ltr'>`False`</span> |
| <span dir='ltr'>Redis auth</span> |<span dir='rtl'> ندارد </span>|<span dir='rtl'> رمز + <span dir='ltr'>`bind 127.0.0.1`</span> </span>|
| <span dir='ltr'>`MEDIA_ROOT`</span> |<span dir='rtl'> دیسک محلی </span>|<span dir='ltr'> S3 / MinIO / GCS </span>|
| <span dir='rtl'>اعتبارسنجی آپلود </span>|<span dir='rtl'> ندارد </span>|<span dir='rtl'> MIME + حجم + virus scan </span>|
| <span dir='ltr'>Chunk size</span> |<span dir='ltr'> ۵۱۲KB </span>|<span dir='ltr'> ۵-۱۰MB </span>|
| <span dir='ltr'>Transcode preset</span> | <span dir='ltr'>`ultrafast`</span> | <span dir='ltr'>`veryfast`/`medium`</span> |

</div>

<div align='right' dir='rtl'>

**کجا پوشش می‌دهیم:** درس ۲۸ تا ۳۲ (فصل دیپلوی).

</div>

---

## ⏭ جلسه بعد

<div align='right' dir='rtl'>

<span dir='rtl'>**درس ۲۱ — تولید گزارش PDF/Excel**</span> <br>
<span dir='rtl'>فایل: `fa/21-pdf-excel-report-generation/README.md`</span> <br>
<span dir='rtl'>**قبل از جلسه بعد:** پروژه ۲۰ را یک بار دیگر از صفر بساز و کدها را **خودت تایپ کن** (کپی نکن). تکرار، مطالب را عمیق توی ذهنت جا می‌کند.</span> <br>

</div>
