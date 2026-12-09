<div align='right' dir='rtl'>

[🇬🇧 English](/en/16-image-processing-realtime/README.md)

</div>

# درس ۱۶ — پردازش تصویر با نمایش پیشرفت Real-time

## 🎯 هدف این درس

در پایان این درس:

<div align='right' dir='rtl'>

<span dir='rtl'>• می‌فهمی **پردازش پس‌زمینه** چیه و چرا برای عکس‌ها لازمه.</span> <br>
<span dir='rtl'>• **خط‌به‌خط** کدهای پروژه رو کامل یاد می‌گیری — بدون ارجاع به هیچ جای دیگه.</span> <br>
<span dir='rtl'>• هر جا مفهوم Celery یا Redis دیدی، **همون‌جا با مثال** مرورش می‌کنیم.</span> <br>
<span dir='rtl'>• یاد می‌گیری چطور **درصد پیشرفت** رو در Redis ذخیره کنی و در مرورگر نشون بدی.</span> <br>

</div>

---

## 🧠 این پروژه چیه؟ (داستان روزمره)

### تصور کن...

تو یه شبکه‌ی اجتماعی داری. کاربر یه عکس آپلود می‌کنه. حالا **چه اتفاقی باید بیفته؟**

سه کار لازمه:

<div align='right' dir='rtl'>

<span dir='rtl'>1. **عکس اصلی** ذخیره بشه</span> <br>
<span dir='rtl'>2. **سه نسخه‌ی کوچیک‌تر** ساخته بشه (برای نمایش در لیست، در پروفایل، در صفحه‌ی بزرگ)</span> <br>
<span dir='rtl'>3. **یه واترمارک** (امضای کوچیک) روی عکس اضافه بشه</span> <br>

</div>

**مشکل چیه؟** این سه کار **چند ثانیه** طول می‌کشه. اگه توی همون صفحه انجام بشن، کاربر باید **۱۰ ثانیه منتظر بمونه** — که تجربه‌ی خیلی بدیه.

**راه‌حل چیه؟** این کارها **در پس‌زمینه** انجام بشن. کاربر بلافاصله صفحه‌ی پیشرفت رو ببینه و **درصد پیشرفت** رو زنده تماشا کنه.

**مثل چی؟** مثل وقتی یه فایل بزرگ رو توی تلگرام می‌فرستی: یه نوار پیشرفت (۰٪ ← ۵۰٪ ← ۱۰۰٪) می‌بینی. **دقیقاً همینه.**

### این پروژه در بازار کار چه استفاده‌ای داره؟

هر سایتی که **آپلود فایل** داره، به این الگو نیاز داره:

<div align='right' dir='rtl'>

<span dir='rtl'>• **شبکه‌های اجتماعی** (عکس پروفایل، پست)</span> <br>
<span dir='rtl'>• **مارکت‌پلیس‌ها** (عکس محصول)</span> <br>
<span dir='rtl'>• **بلاگ‌ها** (عکس مقاله)</span> <br>
<span dir='rtl'>• **پلتفرم‌های ویدئو** (thumbnail ویدئو)</span> <br>
<span dir='rtl'>• **سیستم‌های CRM** (آواتار کاربر)</span> <br>

</div>

**این الگو استاندارد صنعته.** هر جا کاربر فایل آپلود می‌کنه، این معماری وجود داره.

---

## 🛠️ این پروژه چه چیزهایی می‌سازیم؟

<div align='right' dir='rtl'>

<span dir='rtl'>1. **فرم آپلود** — کاربر عکس انتخاب می‌کنه.</span> <br>
<span dir='rtl'>2. **ذخیره‌ی عکس** — توی پوشه‌ی <span dir='ltr'>`media/`</span> ذخیره می‌شه.</span> <br>
<span dir='rtl'>3. **تسک پس‌زمینه (Celery)** — سه سایز می‌سازه + واترمارک اضافه می‌کنه.</span> <br>
<span dir='rtl'>4. **درصد پیشرفت در Redis** — هر مرحله، درصد رو به‌روز می‌کنه.</span> <br>
<span dir='rtl'>5. **مرورگر** — هر ۵۰۰ میلی‌ثانیه از سرور می‌پرسه «چقدر پیشرفت؟» و نوار رو به‌روز می‌کنه.</span> <br>

</div>

---

## 🧰 پیش‌نیازها

<div align='right' dir='rtl'>

### <span dir='rtl'>۱. Python 3.10 یا بالاتر</span>

</div>

تو مسیر <span dir='ltr'>`python --version`</span> رو بزن، باید چیزی مثل <span dir='ltr'>`Python 3.14.0`</span> ببینی.

<div align='right' dir='rtl'>

### <span dir='rtl'>۲. Redis در حال اجرا</span>

</div>

<p dir='rtl'>
Redis یه برنامه‌ست که روی کامپیوتر تو اجرا می‌شه و داده‌های موقت رو نگه می‌داره. برای این پروژه، باید Redis روشن باشه.
</p>

**چک کن:**

```bash
memurai-cli ping
```

**چی باید ببینی؟** `PONG`. اگه `PONG` دیدی، Redis روشنه.

**اگه خطا داد:**

```powershell
Start-Service Memurai
```

بعد دوباره `memurai-cli ping` بزن.

<div align='right' dir='rtl'>

### <span dir='rtl'>۳. Pillow نسخه ۱۲ یا بالاتر</span>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>Pillow کتابخونه‌ی پایتونه برای کار با عکس. اگه از Python 3.14 استفاده می‌کنی، **باید** نسخه‌ی ۱۲ یا بالاتر باشه، وگرنه نصب نمی‌شه.</span>

</div>

توی <span dir='ltr'>`requirements.txt`</span> بنویس <span dir='ltr'>`Pillow>=12.0.0`</span> (نه <span dir='ltr'>`Pillow==10.4.0`</span>).

---

## 📁 ساختار پروژه

```
16-image-processing-realtime/
├── .venv/                    ← محیط مجازی (پکیج‌ها)
├── requirements.txt          ← لیست پکیج‌ها
├── manage.py                 ← ابزار خط فرمان Django
├── config/                   ← تنظیمات پروژه
│   ├── __init__.py           ← روشن کردن Celery
│   ├── celery.py             ← مغز Celery
│   ├── settings.py           ← تنظیمات Django و Celery
│   └── urls.py               ← مسیرهای اصلی
├── imageproc/                ← اپ پردازش تصویر
│   ├── models.py             ← جدول دیتابیس
│   ├── forms.py              ← فرم آپلود
│   ├── tasks.py              ← تسک Celery
│   ├── views.py              ← ویوها (منطق)
│   ├── urls.py               ← مسیرهای اپ
│   ├── templates/imageproc/  ← قالب‌های HTML (داخل اپ)
│   │   ├── base.html         ← قالب پایه
│   │   ├── upload.html       ← فرم آپلود
│   │   └── progress.html     ← صفحه‌ی پیشرفت
│   └── static/imageproc/     ← فایل‌های CSS (داخل اپ)
│       └── style.css
└── media/                    ← فایل‌های آپلودی و پردازش‌شده
    ├── uploads/              ← عکس‌های اصلی
    └── processed/            ← عکس‌های پردازش‌شده
```

**نکته‌ی مهم:** پوشه‌های `templates` و `static` **داخل اپ `imageproc`** هستن، نه در ریشه‌ی پروژه. این استاندارد بازار کاره — چون اگه بعداً اپ رو جدا کنی، همه‌چیزش با خودش می‌ره.

---

## 🛠️ کدها، خط‌به‌خط

قبل از شروع، یه قرار بذاریم: **قرار نیست هیچ چیزی رو از قبل بدونیم**. هر خط رو مثل یه داستان تعریف می‌کنم. هر جا کلمه‌ی تخصصی دیدی، همون‌جا معنی‌ش رو با مثال می‌گم.

---

### 🔹 فایل `requirements.txt` — لیست خرید

```text
Django==5.0.6
celery==5.4.0
redis>=6.1.0
packaging==24.2
Pillow>=12.0.0
```

**این فایل چیه؟** مثل **لیست خرید** supermarket. قبل از اینکه پروژه کار کنه، باید یه سری پکیج (کتابخونه) نصب بشن. این فایل می‌گه کدوم‌ها.

**خط‌به‌خط:**

<div align='center' dir='rtl'>

| خط | توضیح ساده |
|----|-------------|
| <span dir='ltr'>`Django==5.0.6`</span> |<span dir='rtl'> «Django، **دقیقاً** نسخه ۵.۰.۶ نصب کن». `==` یعنی «این نسخه و نه هیچ نسخه‌ی دیگه». چرا دقیق؟ چون نسخه‌ی جدیدتر ممکنه رفتارش عوض بشه و پروژه خراب بشه. </span>|
| <span dir='ltr'>`celery==5.4.0`</span> |<span dir='rtl'> «Celery، دقیقاً نسخه ۵.۴.۰». Celery کتابخونه‌ایه که به ما اجازه می‌ده کارها رو به **پس‌زمینه** بفرستیم. </span>|
| <span dir='ltr'>`redis>=6.1.0`</span> |<span dir='rtl'> «کلاینت Redis، حداقل نسخه ۶.۱.۰». <span dir='ltr'>`>=`</span> یعنی «این یا بالاتر». کلاینت یعنی «واسطی که پایتون از طریقش با Redis حرف می‌زنه». </span>|
| <span dir='ltr'>`packaging==24.2`</span> |<span dir='rtl'> «یه کتابخونه‌ی کوچیک که Celery برای مقایسه‌ی نسخه‌ها بهش نیاز داره». </span>|
| <span dir='ltr'>`Pillow>=12.0.0`</span> |<span dir='rtl'> «Pillow، حداقل نسخه ۱۲». Pillow کتابخونه‌ی **پردازش عکسه**. باهاش عکس رو کوچیک می‌کنیم. </span>|

</div>

**نصب:**

```powershell
pip install -r requirements.txt
```

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`pip`</span> = «ابزار نصب پکیج‌های پایتون».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`install`</span> = «نصب کن».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`-r`</span> = «از فایل بخون».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`requirements.txt`</span> = اسم فایل.</span> <br>

</div>

---

### 🔹 فایل `config/celery.py` — مغز Celery

```python
import os
from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

app = Celery("config")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

app.conf.broker_connection_retry_on_startup = True
```

**این فایل چی کار می‌کنه؟** این **مغز Celery**ه. Celery قبل از هر کاری، باید بدونه تنظیماتش کجاست، تسک‌هاش کجان، و چطور به Redis وصل بشه. همه‌ش این‌جاست.

**خط‌به‌خط:**

<div align='center' dir='rtl'>

| خط | توضیح ساده |
|----|-------------|
| <span dir='ltr'>`import os`</span> |<span dir='rtl'> «ابزار `os` رو بیار». <span dir='ltr'>`os`</span> = Operating System (سیستم‌عامل). کارش دسترسی به **متغیرهای محیطی** سیستمه. </span>|
| <span dir='ltr'>`from celery import Celery`</span> |<span dir='rtl'> «از پکیج `celery`، فقط کلاس `Celery` رو بیار». کلاس یه **قالبه**. ازش نمونه (instance) می‌سازیم. </span>|
| <span dir='ltr'>`os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")`</span> |<span dir='rtl'> **حیاتی‌ترین خط.** «اگه کسی از قبل نگفته فایل تنظیمات جنگو کجاست، از `config.settings` استفاده کن». چرا؟ چون Celery **قبل از** Django بالا میاد و نمی‌دونه تنظیمات کجاست. `setdefault` یعنی «اگه از قبل تنظیم شده، دست نزن». </span>|
| <span dir='ltr'>`app = Celery("config")`</span> |<span dir='rtl'> «یه نمونه از Celery بساز، اسمش رو بذار `app`». <span dir='ltr'>`"config"`</span> یه اسم دلخواهه. </span>|
| <span dir='ltr'>`app.config_from_object("django.conf:settings", namespace="CELERY")`</span> |<span dir='rtl'> «تنظیماتت رو از فایل `settings.py` جنگو بخون، ولی فقط کلیدهایی که با <span dir='ltr'>`CELERY_`</span> شروع می‌شن». یعنی `CELERY_BROKER_URL` رو می‌بینه، ولی `SECRET_KEY` رو نه. </span>|
| <span dir='ltr'>`app.autodiscover_tasks()`</span> |<span dir='rtl'> «خودت برو توی همه‌ی اپ‌های نصب‌شده، دنبال فایل `tasks.py` بگرد و تسک‌هاش رو ثبت کن». **بدون این خط، Celery تسک‌ها رو نمی‌شناسه.** </span>|
| <span dir='ltr'>`app.conf.broker_connection_retry_on_startup = True`</span> |<span dir='rtl'> «اگه Worker در شروع نتونست به Redis وصل بشه، به جای کرش، دوباره تلاش کن». </span>|

</div>

<div align='right' dir='rtl'>

> 🔍 **مرور مفهوم: Broker و Result Backend**
>
> <span dir='rtl'>**Broker** = «صف». جایی که تسک‌ها **منتظر اجرا** می‌مونن. مثل صندوق پستی که نامه‌ها توش می‌مونن تا پستچی بیاد.</span> <br>
>
> <span dir='rtl'>**Result Backend** = «محل ذخیره‌ی نتیجه». وقتی تسک اجرا شد، نتیجه‌ش (موفق/ناموفق + خروجی) این‌جا ذخیره می‌شه. مثل دفتر یادداشتی که پستچی می‌نویسه «نامه تحویل داده شد».</span> <br>
>
> توی این پروژه: <br>
> <span dir='rtl'>• <span dir='ltr'>**Broker**</span> = Redis دیتابیس ۰ (صف تسک‌ها)</span> <br>
> <span dir='rtl'>• <span dir='ltr'>**Result Backend**</span> = Redis دیتابیس ۱ (نتیجه‌ی تسک‌ها)</span> <br>
> <span dir='rtl'>• **Redis دیتابیس ۲** = محل ذخیره‌ی **درصد پیشرفت** (این پروژه)</span> <br>
>
> چرا سه تا دیتابیس جدا؟ چون اگه همه قاطی باشن، پاک کردن یکی، همه رو پاک می‌کنه. **جدایی = نظم.**

</div>

---

### 🔹 فایل `config/__init__.py` — کلید روشن کردن Celery

```python
from .celery import app as celery_app

__all__ = ("celery_app",)
```

**این فایل چی کار می‌کنه؟** **تضمین می‌کنه Celery به‌محض بالا اومدن Django لود بشه.** بدون این، Celery هیچ‌وقت لود نمی‌شه و Worker تسک‌ها رو پیدا نمی‌کنه.

**خط‌به‌خط:**

<div align='center' dir='rtl'>

| خط | توضیح ساده |
|----|-------------|
| <span dir='ltr'>`from .celery import app as celery_app`</span> |<span dir='rtl'> «از فایل `celery.py` (همین پوشه)، شیء `app` رو بیار، اسمش رو بذار `celery_app`». نقطه (`.`) = «همین پوشه». `as` = «با این اسم جدید صداش کن». </span>|
| <span dir='ltr'>`__all__ = ("celery_app",)`</span> |<span dir='rtl'> «این خط تضمین می‌کنه Django در همان لحظه‌ی اول بالا آمدن، این فایل رو اجرا کنه». <span dir='ltr'>`__all__`</span> یه متغیر استاندارد پایتونه که می‌گه «وقتی کسی از این ماژول <span dir='ltr'>`import *`</span> کرد، فقط این اسم‌ها رو بیار». </span>|

</div>

**چرا اینجا و نه جای دیگه؟** تصور کن Django یه ساختمونه. وقتی ساختمون روشن می‌شه، **قبل از هر چیز** فایل <span dir='ltr'>`__init__.py`</span> پوشه‌ی `config` اجرا می‌شه. ما از این فرصت استفاده می‌کنیم و Celery رو همین‌جا روشن می‌کنیم.

---

### 🔹 فایل `config/settings.py` — تنظیمات

**تغییر ۱:** <span dir='ltr'>`"imageproc",`</span> رو به `INSTALLED_APPS` اضافه کن.

```python
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "imageproc",   # ← این خط
]
```

**توضیح:** «ای Django، یه اپ جدید به اسم `imageproc` داریم. لطفاً راهش بنداز». بدون این خط، Django اپ رو نمی‌شناسه.

**تغییر ۲:** در انتهای فایل:

```python
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

STATIC_URL = "/static/"

CELERY_BROKER_URL = "redis://localhost:6379/0"
CELERY_RESULT_BACKEND = "redis://localhost:6379/1"
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = "Asia/Tehran"
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True

CELERY_WORKER_PREFETCH_MULTIPLIER = 1
CELERY_TASK_TRACK_STARTED = True
CELERY_RESULT_EXPIRES = 3600

PROGRESS_REDIS_DB = 2
```

**خط‌به‌خط:**

<div align='center' dir='rtl'>

| خط | توضیح ساده |
|----|-------------|
| <span dir='ltr'>`import os`</span> |<span dir='rtl'> «ابزار سیستم‌عامل». </span>|
| <span dir='ltr'>`from pathlib import Path`</span> |<span dir='rtl'> «ابزار کار با مسیرها». `Path` جایگزین مدرن پایتون برای مسیرهاست. </span>|
| <span dir='ltr'>`BASE_DIR = Path(__file__).resolve().parent.parent`</span> |<span dir='rtl'> **«پوشه‌ی ریشه‌ی پروژه».** <span dir='ltr'>`__file__`</span> = «این فایل تنظیمات». <span dir='ltr'>`.resolve()`</span> = «مسیر کامل». <span dir='ltr'>`.parent.parent`</span> = «دو پله برو بالا» (از <span dir='ltr'>`config/settings.py`</span> ← <span dir='ltr'>`config/`</span> ← ریشه). </span>|
| <span dir='ltr'>`MEDIA_URL = "/media/"`</span> |<span dir='rtl'> **«آدرس URL برای فایل‌های آپلودی».** یعنی مرورگر با <span dir='ltr'>`/media/...`</span> بهشون دسترسی داره. </span>|
| <span dir='ltr'>`MEDIA_ROOT = BASE_DIR / "media"`</span> |<span dir='rtl'> **«مسیر فیزیکی روی دیسک».** یعنی فایل‌ها توی پوشه‌ی <span dir='ltr'>`media/`</span> (کنار `manage.py`) ذخیره می‌شن. </span>|
| <span dir='ltr'>`STATIC_URL = "/static/"`</span> |<span dir='rtl'> «آدرس URL برای فایل‌های CSS/JS». </span>|
| <span dir='ltr'>`CELERY_BROKER_URL = "redis://localhost:6379/0"`</span> |<span dir='rtl'> **«آدرس Broker».** <span dir='ltr'>`redis://`</span> پروتکل، `localhost` همین کامپیوتر، `6379` پورت، <span dir='ltr'>`/0`</span> دیتابیس شماره ۰. </span>|
| <span dir='ltr'>`CELERY_RESULT_BACKEND = "redis://localhost:6379/1"`</span> |<span dir='rtl'> «آدرس Result Backend». <span dir='ltr'>`/1`</span> = دیتابیس ۱. جدا از صف. </span>|
| <span dir='ltr'>`CELERY_ACCEPT_CONTENT = ["json"]`</span> |<span dir='rtl'> «فقط JSON قبول کن». JSON یه فرمت متنی امنه. </span>|
| <span dir='ltr'>`CELERY_TASK_SERIALIZER = "json"`</span> |<span dir='rtl'> «تسک‌ها با JSON بسته‌بندی بشن». </span>|
| <span dir='ltr'>`CELERY_RESULT_SERIALIZER = "json"`</span> |<span dir='rtl'> «نتایج با JSON ذخیره بشن». </span>|
| <span dir='ltr'>`CELERY_TIMEZONE = "Asia/Tehran"`</span> |<span dir='rtl'> «منطقه‌ی زمانی: تهران». </span>|
| <span dir='ltr'>`CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True`</span> |<span dir='rtl'> «اگه در شروع به Redis وصل نشد، دوباره تلاش کن». </span>|
| <span dir='ltr'>`CELERY_WORKER_PREFETCH_MULTIPLIER = 1`</span> |<span dir='rtl'> «هر Worker فقط یه تسک در لحظه برداره». </span>|
| <span dir='ltr'>`CELERY_TASK_TRACK_STARTED = True`</span> |<span dir='rtl'> «وضعیت `STARTED` (در حال اجرا) رو هم ثبت کن». </span>|
| <span dir='ltr'>`CELERY_RESULT_EXPIRES = 3600`</span> |<span dir='rtl'> «نتایج بعد از ۱ ساعت منقضی بشن». </span>|
| <span dir='ltr'>`PROGRESS_REDIS_DB = 2`</span> |<span dir='rtl'> **«شماره‌ی دیتابیس Redis برای درصد پیشرفت».** `2` = دیتابیس ۲. </span>|

</div>

<div align='right' dir='rtl'>

> 🔍 **مرور مفهوم: <span dir='ltr'>TTL</span> (Time To Live)**
>
> <span dir='rtl'>**TTL** = «چقدر زنده بمونه». مثل شیر توی یخچال که روش نوشته «تا ۳ روز مصرف کن». بعد از ۳ روز، خرابه، دورش می‌ندازی.</span> <br>
>
> توی <span dir='ltr'>Redis</span>، TTL یعنی «این کلید چند ثانیه زنده بمونه، بعد خودکار پاک بشه».
>
> توی این پروژه: `CELERY_RESULT_EXPIRES = 3600` یعنی «نتیجه‌ی تسک‌ها بعد از ۱ ساعت (۳۶۰۰ ثانیه) پاک بشن». چرا؟ چون Redis نمی‌تونه بی‌نهایت داده ذخیره کنه. اگه پر بشه، از کار می‌افته.

</div>

---

### 🔹 فایل `config/urls.py` — مسیرهای اصلی

```python
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("imageproc.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

**خط‌به‌خط:**

<div align='center' dir='rtl'>

| خط | توضیح ساده |
|----|-------------|
| <span dir='ltr'>`from django.contrib import admin`</span> |<span dir='rtl'> «پنل مدیریت Django». </span>|
| <span dir='ltr'>`from django.urls import path, include`</span> |<span dir='rtl'> «`path` برای تعریف مسیر، `include` برای وارد کردن URLهای یه اپ دیگه». </span>|
| <span dir='ltr'>`from django.conf import settings`</span> |<span dir='rtl'> «دسترسی به تنظیمات». </span>|
| <span dir='ltr'>`from django.conf.urls.static import static`</span> |<span dir='rtl'> «تابع `static` برای سرو کردن فایل‌های media در حالت توسعه». </span>|
| <span dir='ltr'>`path("admin/", admin.site.urls)`</span> |<span dir='rtl'> «<span dir='ltr'>`/admin/`</span> ← پنل مدیریت». </span>|
| <span dir='ltr'>`path("", include("imageproc.urls"))`</span> |<span dir='rtl'> «بقیه‌ی URLها ← توی `imageproc/urls.py`». <span dir='ltr'>`""`</span> یعنی «از ریشه». </span>|
| <span dir='ltr'>`if settings.DEBUG:`</span> |<span dir='rtl'> «فقط توی حالت توسعه (`DEBUG=True`)». </span>|
| <span dir='ltr'>`urlpatterns += static(...)`</span> |<span dir='rtl'> «به لیست مسیرها اضافه کن یه مسیر برای فایل‌های media». <span dir='ltr'>`document_root`</span> = «مسیر فیزیکی». </span>|

</div>

**چرا `static` فقط توی `DEBUG`؟** توی production (وقتی `DEBUG=False`)، Django این فایل‌ها رو سرو نمی‌کنه. به‌جاش Nginx یا CDN این کار رو می‌کنه — که **سریع‌تر و امن‌تره**.

---

### 🔹 فایل `imageproc/models.py` — جدول دیتابیس

```python
from django.db import models


class ImageUpload(models.Model):
    original = models.ImageField(upload_to="uploads/")
    thumbnail = models.ImageField(upload_to="processed/", blank=True, null=True)
    medium = models.ImageField(upload_to="processed/", blank=True, null=True)
    large = models.ImageField(upload_to="processed/", blank=True, null=True)
    task_id = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Image #{self.id}"
```

**این فایل چی کار می‌کنه؟** یه **جدول دیتابیس** تعریف می‌کنه که هر ردیفش یه عکس آپلودی رو نگه می‌داره.

**خط‌به‌خط:**

<div align='center' dir='rtl'>

| خط | توضیح ساده |
|----|-------------|
| <span dir='ltr'>`from django.db import models`</span> |<span dir='rtl'> «ابزار ساخت جدول». </span>|
| <span dir='ltr'>`class ImageUpload(models.Model):`</span> |<span dir='rtl'> «یه جدول به اسم `ImageUpload` بساز». `models.Model` = «این کلاس یه جدول دیتابیسه». </span>|
| <span dir='ltr'>`original = models.ImageField(upload_to="uploads/")`</span> |<span dir='rtl'> **«ستون عکس اصلی».** `ImageField` = «ستون عکس». `upload_to` = «کجا ذخیره بشه» (<span dir='ltr'>`media/uploads/`</span>). </span>|
| <span dir='ltr'>`thumbnail = models.ImageField(upload_to="processed/", blank=True, null=True)`</span> |<span dir='rtl'> «ستون thumbnail (عکس کوچیک)». `blank=True` = «می‌تونه خالی باشه» (چون بعد از پردازش پر می‌شه). `null=True` = «توی دیتابیس هم می‌تونه NULL باشه». </span>|
| <span dir='ltr'>`medium = ...`</span> |<span dir='rtl'> «ستون سایز متوسط». </span>|
| <span dir='ltr'>`large = ...`</span> |<span dir='rtl'> «ستون سایز بزرگ». </span>|
| <span dir='ltr'>`task_id = models.CharField(max_length=255, blank=True)`</span> |<span dir='rtl'> **«شناسه‌ی تسک Celery».** برای پیگیری درصد پیشرفت. </span>|
| <span dir='ltr'>`created_at = models.DateTimeField(auto_now_add=True)`</span> |<span dir='rtl'> «زمان آپلود. خودکار پر می‌شه». </span>|
| <span dir='ltr'>`def __str__(self): return f"Image #{self.id}"`</span> |<span dir='rtl'> «وقتی این ردیف رو نشون می‌دیم، بگو <span dir='ltr'>`Image #1`</span>». </span>|

</div>

**چرا <span dir='ltr'>`blank=True, null=True`</span>؟** چون موقع آپلود، فقط `original` پر می‌شه. سه تای دیگه بعد از پردازش پر می‌شن. اگه الان پر نباشن، خطا نمی‌دیم.

---

### 🔹 فایل `imageproc/forms.py` — فرم آپلود

```python
from django import forms
from .models import ImageUpload


class ImageUploadForm(forms.ModelForm):
    class Meta:
        model = ImageUpload
        fields = ["original"]
        widgets = {
            "original": forms.FileInput(attrs={"accept": "image/*"}),
        }
```

**خط‌به‌خط:**

<div align='center' dir='rtl'>

| خط | توضیح ساده |
|----|-------------|
| <span dir='ltr'>`from django import forms`</span> |<span dir='rtl'> «ابزار فرم». </span>|
| <span dir='ltr'>`from .models import ImageUpload`</span> |<span dir='rtl'> «مدل `ImageUpload`». </span>|
| <span dir='ltr'>`class ImageUploadForm(forms.ModelForm):`</span> |<span dir='rtl'> **«فرمی که از مدل ساخته می‌شه».** `ModelForm` = «خودکار از مدل فرم بساز». </span>|
| <span dir='ltr'>`class Meta:`</span> |<span dir='rtl'> «تنظیمات فرم». </span>|
| <span dir='ltr'>`model = ImageUpload`</span> |<span dir='rtl'> «از کدوم مدل؟». </span>|
| <span dir='ltr'>`fields = ["original"]`</span> |<span dir='rtl'> «کدوم فیلدها توی فرم باشن؟ فقط `original`». </span>|
| <span dir='ltr'>`widgets = {...}`</span> |<span dir='rtl'> «ظاهر فیلد». </span>|
| <span dir='ltr'>`"original": forms.FileInput(attrs={"accept": "image/*"})`</span> |<span dir='rtl'> «یه فیلد انتخاب فایل که فقط عکس قبول کنه». `accept` = «پسوندهای مجاز». </span>|

</div>

---

### 🔹 فایل `imageproc/tasks.py` — قلب پروژه

```python
import os

import redis
from celery import shared_task
from django.conf import settings
from PIL import Image, ImageDraw, ImageFont


def _redis():
    return redis.Redis(
        host="localhost",
        port=6379,
        db=settings.PROGRESS_REDIS_DB,
        decode_responses=True,
    )


def _set_progress(task_id, percent, message):
    r = _redis()
    r.hset(
        f"progress:{task_id}",
        mapping={"percent": percent, "message": message},
    )
    r.expire(f"progress:{task_id}", 3600)
```

**قسمت اول — `import`ها:**

<div align='center' dir='rtl'>

| خط | توضیح ساده |
|----|-------------|
| <span dir='ltr'>`import os`</span> |<span dir='rtl'> «ابزار کار با فایل‌ها و مسیرها». </span>|
| <span dir='ltr'>`import redis`</span> |<span dir='rtl'> «کلاینت Redis». </span>|
| <span dir='ltr'>`from celery import shared_task`</span> |<span dir='rtl'> «دکوراتور `shared_task` برای تعریف تسک». </span>|
| <span dir='ltr'>`from django.conf import settings`</span> |<span dir='rtl'> «تنظیمات». </span>|
| <span dir='ltr'>`from PIL import Image, ImageDraw, ImageFont`</span> |<span dir='rtl'> **«Pillow»** = «کتابخونه‌ی پردازش عکس». `Image` = «باز کردن و تغییر اندازه». `ImageDraw` = «کشیدن روی عکس». `ImageFont` = «فونت برای متن». </span>|

</div>

**قسمت دوم — تابع <span dir='ltr'>`_redis`</span>:**

<div align='center' dir='rtl'>

| خط | توضیح ساده |
|----|-------------|
| <span dir='ltr'>`def _redis():`</span> |<span dir='rtl'> «یه تابع برای اتصال به Redis». <span dir='ltr'>`_`</span> = «داخلی، از بیرون صداش نزن». </span>|
| <span dir='ltr'>`return redis.Redis(`</span> |<span dir='rtl'> «از کلاس Redis نمونه بساز و برگردون». </span>|
| <span dir='ltr'>`host="localhost"`</span> |<span dir='rtl'> «Redis روی همین کامپیوتر». </span>|
| <span dir='ltr'>`port=6379`</span> |<span dir='rtl'> «پورت ۶۳۷۹». </span>|
| <span dir='ltr'>`db=settings.PROGRESS_REDIS_DB`</span> |<span dir='rtl'> «دیتابیس شماره ۲» (از تنظیمات). </span>|
| <span dir='ltr'>`decode_responses=True`</span> |<span dir='rtl'> «داده‌ها رو خودکار از بایت به متن تبدیل کن». بدون این، <span dir='ltr'>`r.get()`</span> مقدار <span dir='ltr'>`b'hello'`</span> برمی‌گردوند نه <span dir='ltr'>`'hello'`</span>. </span>|

</div>

**قسمت سوم — تابع <span dir='ltr'>`_set_progress`</span>:**

<div align='center' dir='rtl'>

| خط | توضیح ساده |
|----|-------------|
| <span dir='ltr'>`def _set_progress(task_id, percent, message):`</span> |<span dir='rtl'> «تابع کمکی برای ذخیره‌ی درصد پیشرفت». </span>|
| <span dir='ltr'>`r = _redis()`</span> |<span dir='rtl'> «به Redis وصل شو». </span>|
| <span dir='ltr'>`r.hset(`</span> |<span dir='rtl'> **«دستور <span dir='ltr'>`HSET`</span>».** <span dir='ltr'>`H`</span> = <span dir='ltr'>Hash</span>. یه ساختار داده که چند **field-value** رو توی یه کلید نگه می‌داره. </span>|
| <span dir='ltr'>`f"progress:{task_id}",`</span> |<span dir='rtl'> **«کلید».** مثلاً <span dir='ltr'>`progress:abc-123`</span>. <span dir='ltr'>`f"..."`</span> یعنی «متن با متغیر». </span>|
| <span dir='ltr'>`mapping={"percent": percent, "message": message},`</span> |<span dir='rtl'> **«مقادیر».** `mapping` = «دیکشنری». <span dir='ltr'>`{"percent": 5, "message": "Starting..."}`</span>. </span>|
| <span dir='ltr'>`)`</span> |<span dir='rtl'> پایان HSET. </span>|
| <span dir='ltr'>`r.expire(f"progress:{task_id}", 3600)`</span> |<span dir='rtl'> **«<span dir='ltr'>TTL</span>: ۱ ساعت».** `expire` = «بعد از ۳۶۰۰ ثانیه، این کلید رو پاک کن». </span>|

</div>

<div align='right' dir='rtl'>

> 🔍 **مرور مفهوم: Redis Hash و `HSET`**
>
> <span dir='rtl'>**Hash** = یه «کشو» که چند تا «خونه» داره. هر خونه یه اسم داره (field) و یه مقدار.</span> <br>
>
> **مثال روزمره:** مثل یه پوشه‌ی پزشکی. توی یه پوشه (کلید)، چند تا برگه هست: «اسم» (field) با مقدار «علی»، «سن» با مقدار «۳۰»، «قد» با مقدار «۱۸۰».
>
> <span dir='rtl'>**`hset`** = «چند تا برگه رو یه‌جا بذار توی پوشه».</span> <br>
>
> <span dir='rtl'>**`hgetall`** = «همه‌ی برگه‌های پوشه رو بیار».</span> <br>
>
> توی این پروژه: کلید <span dir='ltr'>`progress:abc-123`</span>، فیلدهای `percent` و `message`.
>
> **چرا Hash و نه دو تا کلید جدا؟** چون Hash **یکجا** ذخیره می‌کنه. خوندنش **سریع‌تره** و **atomic‌تر**.

> 🔍 **مرور مفهوم: TTL در Redis با `expire`**
>
> <span dir='rtl'>**`expire`** = «این کلید رو بعد از N ثانیه پاک کن».</span> <br>
>
> توی این پروژه: <span dir='ltr'>`r.expire(f"progress:{task_id}", 3600)`</span> = «کلید پیشرفت رو بعد از ۱ ساعت پاک کن».
>
> **چرا؟** چون بعد از ۱ ساعت، دیگه کسی نمی‌خواد درصد پیشرفت یه تسک قدیمی رو ببینه. Redis باید تمیز بمونه.

</div>

---

**قسمت چهارم — تسک `process_image`:**

```python
@shared_task(bind=True)
def process_image(self, image_id):
    from .models import ImageUpload

    task_id = self.request.id
    _set_progress(task_id, 5, "Starting...")

    image_obj = ImageUpload.objects.get(id=image_id)
    original_path = image_obj.original.path

    img = Image.open(original_path)
    _set_progress(task_id, 15, "Loading original image...")

    sizes = {
        "thumbnail": (150, 150),
        "medium": (600, 600),
        "large": (1200, 1200),
    }

    total_steps = len(sizes) + 1
    step = 0

    for field_name, size in sizes.items():
        step += 1
        _set_progress(
            task_id,
            int(15 + (step / total_steps) * 70),
            f"Resizing to {field_name}...",
        )

        resized = img.copy()
        resized.thumbnail(size, Image.LANCZOS)

        out_name = f"{field_name}_{image_id}.jpg"
        out_path = os.path.join(settings.MEDIA_ROOT, "processed", out_name)
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        resized.convert("RGB").save(out_path, "JPEG", quality=85)

        setattr(image_obj, field_name, f"processed/{out_name}")
        image_obj.save(update_fields=[field_name])

    _set_progress(task_id, 90, "Adding watermark...")

    watermarked = img.copy()
    draw = ImageDraw.Draw(watermarked)
    text = "© MyApp"
    draw.text((20, 20), text, fill=(255, 255, 255, 128))
    wm_path = os.path.join(settings.MEDIA_ROOT, "processed", f"watermarked_{image_id}.jpg")
    watermarked.convert("RGB").save(wm_path, "JPEG", quality=85)

    _set_progress(task_id, 100, "Done!")

    return {
        "image_id": image_id,
        "watermarked": f"processed/watermarked_{image_id}.jpg",
    }
```

**خط‌به‌خط:**

<div align='center' dir='rtl'>

| خط | توضیح ساده |
|----|-------------|
| <span dir='ltr'>`@shared_task(bind=True)`</span> |<span dir='rtl'> **«دکوراتور تسک».** `shared_task` یه تابع معمولی رو تبدیل به **تسک Celery** می‌کنه. `bind=True` = «اولین پارامتر تابع `self` باشه» تا به `self.request` دسترسی داشته باشه. </span>|
| <span dir='ltr'>`def process_image(self, image_id):`</span> |<span dir='rtl'> «تابع تسک». `self` به خاطر <span dir='ltr'>`bind=True`</span>. <span dir='ltr'>`image_id`</span> ورودی. </span>|
| <span dir='ltr'>`from .models import ImageUpload`</span> |<span dir='rtl'> «مدل رو import کن». **چرا داخل تابع؟** برای جلوگیری از circular import (وقتی دو فایل همدیگه رو import می‌کنن). </span>|
| <span dir='ltr'>`task_id = self.request.id`</span> |<span dir='rtl'> **«شناسه‌ی این تسک».** Celery خودش یه شناسه‌ی یکتا به هر تسک می‌ده. </span>|
| <span dir='ltr'>`_set_progress(task_id, 5, "Starting...")`</span> |<span dir='rtl'> «پیشرفت ۵٪». </span>|
| <span dir='ltr'>`image_obj = ImageUpload.objects.get(id=image_id)`</span> |<span dir='rtl'> «رکورد عکس رو از DB بگیر». </span>|
| <span dir='ltr'>`original_path = image_obj.original.path`</span> |<span dir='rtl'> **«مسیر فیزیکی فایل اصلی».** <span dir='ltr'>`.path`</span> = «مسیر روی دیسک». </span>|
| <span dir='ltr'>`img = Image.open(original_path)`</span> |<span dir='rtl'> «عکس رو باز کن». </span>|
| <span dir='ltr'>`_set_progress(task_id, 15, "Loading original image...")`</span> |<span dir='rtl'> «پیشرفت ۱۵٪». </span>|
| <span dir='ltr'>`sizes = {...}`</span> |<span dir='rtl'> «سه سایز مورد نظر». دیکشنری. </span>|
| <span dir='ltr'>`total_steps = len(sizes) + 1`</span> |<span dir='rtl'> «تعداد کل مراحل = ۳ + ۱ (واترمارک) = ۴». <span dir='ltr'>`len()`</span> = «تعداد اعضا». </span>|
| <span dir='ltr'>`step = 0`</span> |<span dir='rtl'> «شمارنده». </span>|
| <span dir='ltr'>`for field_name, size in sizes.items():`</span> |<span dir='rtl'> **«حلقه روی هر سایز».** <span dir='ltr'>`.items()`</span> = «هر (کلید، مقدار)». </span>|
| <span dir='ltr'>`step += 1`</span> |<span dir='rtl'> «شمارنده <span dir='ltr'>+1</span>». </span>|
| <span dir='ltr'>`_set_progress(task_id, int(15 + (step / total_steps) * 70), ...)`</span> |<span dir='rtl'> **«محاسبه‌ی درصد».** وقتی <span dir='ltr'>step=1</span>: <span dir='ltr'>`15 + (1/4)*70 = 32`</span>. وقتی <span dir='ltr'>step=2</span>: `50`. وقتی <span dir='ltr'>step=3</span>: `67`. </span>|
| <span dir='ltr'>`resized = img.copy()`</span> |<span dir='rtl'> «کپی از عکس اصلی». </span>|
| <span dir='ltr'>`resized.thumbnail(size, Image.LANCZOS)`</span> |<span dir='rtl'> **«تغییر اندازه با کیفیت بالا».** `thumbnail` = «کوچیک کن». `LANCZOS` = «الگوریتم باکیفیت». </span>|
| <span dir='ltr'>`out_name = f"{field_name}_{image_id}.jpg"`</span> |<span dir='rtl'> «اسم فایل خروجی». مثلاً `thumbnail_1.jpg`. </span>|
| <span dir='ltr'>`out_path = os.path.join(settings.MEDIA_ROOT, "processed", out_name)`</span> |<span dir='rtl'> «مسیر کامل فایل». </span>|
| <span dir='ltr'>`os.makedirs(os.path.dirname(out_path), exist_ok=True)`</span> |<span dir='rtl'> «پوشه رو بساز اگه نیست». <span dir='ltr'>`exist_ok=True`</span> = «اگه بود، خطا نده». </span>|
| <span dir='ltr'>`resized.convert("RGB").save(out_path, "JPEG", quality=85)`</span> |<span dir='rtl'> **«ذخیره به JPEG».** <span dir='ltr'>`convert("RGB")`</span> = «فرمت رنگی رو تنظیم کن». <span dir='ltr'>`quality=85`</span> = «کیفیت ۸۵٪». </span>|
| <span dir='ltr'>`setattr(image_obj, field_name, f"processed/{out_name}")`</span> |<span dir='rtl'> **«مقدار فیلد رو تنظیم کن».** <span dir='ltr'>`setattr(obj, "thumbnail", "processed/thumbnail_1.jpg")`</span>. </span>|
| <span dir='ltr'>`image_obj.save(update_fields=[field_name])`</span> |<span dir='rtl'> «ذخیره. فقط اون فیلد». </span>|
| <span dir='ltr'>`_set_progress(task_id, 90, "Adding watermark...")`</span> |<span dir='rtl'> «پیشرفت ۹۰٪». </span>|
| <span dir='ltr'>`watermarked = img.copy()`</span> |<span dir='rtl'> «کپی از عکس اصلی». </span>|
| <span dir='ltr'>`draw = ImageDraw.Draw(watermarked)`</span> |<span dir='rtl'> «ابزار نقاشی روی عکس». </span>|
| <span dir='ltr'>`text = "© MyApp"`</span> |<span dir='rtl'> «متن واترمارک». </span>|
| <span dir='ltr'>`draw.text((20, 20), text, fill=(255, 255, 255, 128))`</span> |<span dir='rtl'> **«متن رو روی عکس بنویس».** <span dir='ltr'>`(20, 20)`</span> = «مختصات». `fill` = «رنگ». <span dir='ltr'>`(255, 255, 255, 128)`</span> = «سفید با شفافیت ۵۰٪». </span>|
| <span dir='ltr'>`wm_path = ...`</span> |<span dir='rtl'> «مسیر فایل واترمارک». </span>|
| <span dir='ltr'>`watermarked.convert("RGB").save(wm_path, "JPEG", quality=85)`</span> |<span dir='rtl'> «ذخیره». </span>|
| <span dir='ltr'>`_set_progress(task_id, 100, "Done!")`</span> |<span dir='rtl'> «پیشرفت ۱۰۰٪». </span>|
| <span dir='ltr'>`return {...}`</span> |<span dir='rtl'> «نتیجه». Celery توی Result Backend ذخیره می‌کنه. </span>|

</div>

<div align='right' dir='rtl'>

> 🔍 **مرور مفهوم: <span dir='ltr'>`@shared_task`</span> و `bind=True`**
>
> <span dir='rtl'>**<span dir='ltr'>`@shared_task`</span>** = «یه دکوراتور که تابع معمولی رو تبدیل به **تسک Celery** می‌کنه». بدون این، تابع فقط یه تابع معمولیه و Celery نمی‌شناسدش.</span> <br>
>
> **مثال روزمره:** مثل اینه که به یه کارمند بگی «از این به بعد، کارهای محوله رو توی دفتر مخصوص ثبت کن». بدون این، کارمند کارش رو انجام می‌ده ولی ثبت نمی‌کنه.
>
> <span dir='rtl'>**`bind=True`** = «اولین پارامتر تابع `self` باشه». چرا؟ چون `self.request` به اطلاعات تسک (مثل <span dir='ltr'>`id`</span>، <span dir='ltr'>`retries`</span>) دسترسی داره.</span> <br>
>
> <span dir='rtl'>**`self.request.id`** = **شناسه‌ی این تسک**. Celery به هر تسک یه UUID یکتا می‌ده. ما از این id برای کلید Redis استفاده می‌کنیم.</span> <br>

> 🔍 **مرور مفهوم: <span dir='ltr'>`.delay()`</span> و `apply_async`**
>
> توی این تسک، ما از <span dir='ltr'>`.delay()`</span> استفاده نکردیم. ولی توی `views.py` (که در ادامه می‌بینیم)، <span dir='ltr'>`process_image.delay(obj.id)`</span> رو صدا می‌زنیم.
>
> <span dir='rtl'>**<span dir='ltr'>`.delay()`</span>** = «این تسک رو به صف بفرست و فوراً برگرد». **منتظر اجرا نمی‌مونه**. Worker در پس‌زمینه برش می‌داره و اجرا می‌کنه.</span> <br>

</div>

---

### 🔹 فایل `imageproc/views.py` — ویوها

```python
import json

import redis
from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404

from .forms import ImageUploadForm
from .models import ImageUpload
from .tasks import process_image


def _redis():
    return redis.Redis(
        host="localhost",
        port=6379,
        db=settings.PROGRESS_REDIS_DB,
        decode_responses=True,
    )


def upload(request):
    if request.method == "POST":
        form = ImageUploadForm(request.POST, request.FILES)
        if form.is_valid():
            obj = form.save()
            task = process_image.delay(obj.id)
            obj.task_id = task.id
            obj.save(update_fields=["task_id"])
            return redirect("progress", image_id=obj.id)
    else:
        form = ImageUploadForm()

    return render(request, "imageproc/upload.html", {"form": form})


def progress(request, image_id):
    image_obj = get_object_or_404(ImageUpload, id=image_id)
    return render(request, "imageproc/progress.html", {"image_obj": image_obj})


def progress_json(request, image_id):
    image_obj = get_object_or_404(ImageUpload, id=image_id)
    if not image_obj.task_id:
        return JsonResponse({"percent": 0, "message": "Not started"})

    r = _redis()
    data = r.hgetall(f"progress:{image_obj.task_id}")
    if not data:
        return JsonResponse({"percent": 0, "message": "Queued"})

    return JsonResponse({
        "percent": int(data.get("percent", 0)),
        "message": data.get("message", ""),
        "done": int(data.get("percent", 0)) >= 100,
    })
```

**خط‌به‌خط:**

<div align='center' dir='rtl'>

| خط | توضیح ساده |
|----|-------------|
| <span dir='ltr'>`import json`</span> |<span dir='rtl'> «ابزار JSON». </span>|
| <span dir='ltr'>`import redis`</span> |<span dir='rtl'> «کلاینت Redis». </span>|
| <span dir='ltr'>`from django.conf import settings`</span> |<span dir='rtl'> «تنظیمات». </span>|
| <span dir='ltr'>`from django.http import JsonResponse`</span> |<span dir='rtl'> «پاسخ JSON». </span>|
| <span dir='ltr'>`from django.shortcuts import render, redirect, get_object_or_404`</span> |<span dir='rtl'> «`render` نمایش، `redirect` انتقال، `get_object_or_404` گرفتن یا 404». </span>|
| <span dir='ltr'>`from .forms import ImageUploadForm`</span> |<span dir='rtl'> «فرم». </span>|
| <span dir='ltr'>`from .models import ImageUpload`</span> |<span dir='rtl'> «مدل». </span>|
| <span dir='ltr'>`from .tasks import process_image`</span> |<span dir='rtl'> «تسک». </span>|
| <span dir='ltr'>`def _redis():`</span> |<span dir='rtl'> «اتصال به Redis». (مثل تابع قبلی) </span>|
| <span dir='ltr'>`def upload(request):`</span> |<span dir='rtl'> «ویو آپلود». </span>|
| <span dir='ltr'>`if request.method == "POST":`</span> |<span dir='rtl'> «اگه کاربر فرم فرستاده». </span>|
| <span dir='ltr'>`form = ImageUploadForm(request.POST, request.FILES)`</span> |<span dir='rtl'> «فرم رو از داده‌ها بساز». `request.FILES` = «فایل‌های آپلودی». </span>|
| <span dir='ltr'>`if form.is_valid():`</span> |<span dir='rtl'> «اگه داده‌ها معتبرن». </span>|
| <span dir='ltr'>`obj = form.save()`</span> |<span dir='rtl'> «رکورد رو ذخیره کن». </span>|
| <span dir='ltr'>`task = process_image.delay(obj.id)`</span> |<span dir='rtl'> **«تسک رو به صف بفرست».** <span dir='ltr'>`.delay()`</span> فوراً برمی‌گرده. `task.id` = شناسه‌ی تسک. </span>|
| <span dir='ltr'>`obj.task_id = task.id`</span> |<span dir='rtl'> «شناسه رو ذخیره کن». </span>|
| <span dir='ltr'>`obj.save(update_fields=["task_id"])`</span> |<span dir='rtl'> «ذخیره». </span>|
| <span dir='ltr'>`return redirect("progress", image_id=obj.id)`</span> |<span dir='rtl'> «برو به صفحه‌ی پیشرفت». </span>|
| <span dir='ltr'>`else: form = ImageUploadForm()`</span> |<span dir='rtl'> «اگه GET بود، فرم خالی». </span>|
| <span dir='ltr'>`return render(...)`</span> |<span dir='rtl'> «نمایش قالب». </span>|
| <span dir='ltr'>`def progress(request, image_id):`</span> |<span dir='rtl'> «ویو صفحه‌ی پیشرفت». </span>|
| <span dir='ltr'>`image_obj = get_object_or_404(...)`</span> |<span dir='rtl'> «رکورد رو بگیر یا 404». </span>|
| <span dir='ltr'>`return render(...)`</span> |<span dir='rtl'> «نمایش». </span>|
| <span dir='ltr'>`def progress_json(request, image_id):`</span> |<span dir='rtl'> **«ویو JSON که مرورگر هر ۵۰۰ms صدا می‌زنه».** </span>|
| <span dir='ltr'>`if not image_obj.task_id:`</span> |<span dir='rtl'> «اگه تسکی شروع نشده...». </span>|
| <span dir='ltr'>`return JsonResponse({"percent": 0, "message": "Not started"})`</span> |<span dir='rtl'> «...پاسخ». </span>|
| <span dir='ltr'>`r = _redis()`</span> |<span dir='rtl'> «اتصال». </span>|
| <span dir='ltr'>`data = r.hgetall(f"progress:{image_obj.task_id}")`</span> |<span dir='rtl'> **«همه‌ی فیلدهای Hash رو بگیر».** </span>|
| <span dir='ltr'>`if not data:`</span> |<span dir='rtl'> «اگه خالی...». </span>|
| <span dir='ltr'>`return JsonResponse({"percent": 0, "message": "Queued"})`</span> |<span dir='rtl'> «...پاسخ». </span>|
| <span dir='ltr'>`return JsonResponse({...})`</span> |<span dir='rtl'> «پاسخ کامل». </span>|
| <span dir='ltr'>`"percent": int(data.get("percent", 0))`</span> |<span dir='rtl'> «درصد». <span dir='ltr'>`int()`</span> = «به عدد تبدیل کن». <span dir='ltr'>`.get()`</span> = «اگه نبود، پیش‌فرض». </span>|
| <span dir='ltr'>`"done": int(data.get("percent", 0)) >= 100`</span> |<span dir='rtl'> **«آیا تمام شده؟»** <span dir='ltr'>`>= 100`</span> = «بزرگ‌تر یا مساوی ۱۰۰». </span>|

</div>

<div align='right' dir='rtl'>

> 🔍 **مرور مفهوم: <span dir='ltr'>`.delay()`</span>**
>
> <span dir='rtl'>`process_image.delay(obj.id)` = «این تسک رو به صف بفرست، **منتظر اجرا نمون**».</span> <br>
>
> **چرا مهمه؟** چون پردازش عکس ۱۰-۲۰ ثانیه طول می‌کشه. اگه ویو منتظر بمونه، کاربر ۲۰ ثانیه صفحه رو ترک نمی‌کنه. با <span dir='ltr'>`.delay()`</span>، ویو **بلافاصله** redirect می‌کنه به صفحه‌ی پیشرفت، و کاربر نوار پیشرفت رو می‌بینه.

> 🔍 **مرور مفهوم: `hgetall`**
>
> <span dir='rtl'>`r.hgetall(key)` = «همه‌ی فیلد-مقدارهای یه Hash رو بگیر».</span> <br>
>
> توی این پروژه: <span dir='ltr'>`r.hgetall("progress:abc-123")`</span> = <span dir='ltr'>`{"percent": "100", "message": "Done!"}`</span>.
>
> **چرا رشته؟** چون Redis همه‌چیز رو رشته ذخیره می‌کنه. ما با <span dir='ltr'>`int()`</span> به عدد تبدیل می‌کنیم.

> 🔍 **مرور مفهوم: Polling با JavaScript**
>
> <span dir='rtl'>**Polling** = «مدام پرسیدن». مثل بچه‌ای که توی ماشین می‌پرسه «رسیدیم؟ رسیدیم؟». هر ۵۰۰ میلی‌ثانیه.</span> <br>
>
> **چرا؟** چون HTTP یه ارتباط **یک‌طرفه**ست. سرور نمی‌تونه خودش به مرورگر بگه «پیشرفت ۵۰٪ شد». مرورگر باید **مدام بپرسه**.
>
> **جایگزین؟** WebSocket (ارتباط دوطرفه). ولی برای این پروژه، polling ساده‌تر و کافیه.

</div>

---

### 🔹 فایل `imageproc/urls.py`

```python
from django.urls import path
from . import views

urlpatterns = [
    path("", views.upload, name="upload"),
    path("progress/<int:image_id>/", views.progress, name="progress"),
    path("progress/<int:image_id>/json/", views.progress_json, name="progress_json"),
]
```

**خط‌به‌خط:**

<div align='center' dir='rtl'>

| خط | توضیح ساده |
|----|-------------|
| <span dir='ltr'>`from django.urls import path`</span> |<span dir='rtl'> «تابع `path`». </span>|
| <span dir='ltr'>`from . import views`</span> |<span dir='rtl'> «ویوها». </span>|
| <span dir='ltr'>`path("", views.upload, name="upload")`</span> |<span dir='rtl'> «<span dir='ltr'>`/`</span> ← ویو آپلود». </span>|
| <span dir='ltr'>`path("progress/<int:image_id>/", views.progress, name="progress")`</span> |<span dir='rtl'> «<span dir='ltr'>`/progress/<id>/`</span> ← صفحه‌ی پیشرفت». <span dir='ltr'>`<int:image_id>`</span> = «پارامتر عدد صحیح». </span>|
| <span dir='ltr'>`path("progress/<int:image_id>/json/", views.progress_json, name="progress_json")`</span> |<span dir='rtl'> «<span dir='ltr'>`/progress/<id>/json/`</span> ← API JSON». </span>|

</div>

---

### 🔹 فایل `imageproc/templates/imageproc/base.html` — قالب پایه

```html
<!DOCTYPE html>
<html>
<head>
  <title>{% block title %}Image Processing{% endblock %}</title>
  {% load static %}
  <link rel="stylesheet" href="{% static 'imageproc/style.css' %}">
</head>
<body>
  <div class="container">
    <h1>🖼️ Image Processing</h1>
    {% block content %}{% endblock %}
  </div>
</body>
</html>
```

**خط‌به‌خط:**

<div align='center' dir='rtl'>

| خط | توضیح ساده |
|----|-------------|
| <span dir='ltr'>`<!DOCTYPE html>`</span> |<span dir='rtl'> «به مرورگر بگو این HTML5 است». </span>|
| <span dir='ltr'>`<html>`</span> |<span dir='rtl'> «ریشه سند». </span>|
| <span dir='ltr'>`<head><title>...</title></head>`</span> |<span dir='rtl'> «بخش سر». </span>|
| <span dir='ltr'>`{% block title %}...{% endblock %}`</span> |<span dir='rtl'> **«تگ قالب Django».** یعنی «این بخش رو می‌شه از قالب فرزند عوض کرد». `block` = «بلوک». </span>|
| <span dir='ltr'>`{% load static %}`</span> |<span dir='rtl'> **«کتابخونه‌ی `static` رو بارگذاری کن».** بدون این، <span dir='ltr'>`{% static %}`</span> کار نمی‌کنه. </span>|
| <span dir='ltr'>`<link rel="stylesheet" href="{% static 'imageproc/style.css' %}">`</span> |<span dir='rtl'> **«CSS رو لینک کن».** <span dir='ltr'>`{% static '...' %}`</span> به Django می‌گه «این فایل رو توی پوشه‌ی `static` هر اپ بگرد». </span>|
| <span dir='ltr'>`<div class="container">`</span> |<span dir='rtl'> «جعبه با کلاس `container`». </span>|
| <span dir='ltr'>`<h1>🖼️ Image Processing</h1>`</span> |<span dir='rtl'> «عنوان». </span>|
| <span dir='ltr'>`{% block content %}{% endblock %}`</span> |<span dir='rtl'> «بلوک محتوا». قالب فرزند این رو پر می‌کنه. </span>|

</div>

---

### 🔹 فایل `imageproc/templates/imageproc/upload.html` — فرم آپلود

```html
{% extends "imageproc/base.html" %}

{% block title %}Upload Image{% endblock %}

{% block content %}
<p>Choose an image. It will be processed in the background:</p>
<ul>
  <li>Resize to thumbnail (150px)</li>
  <li>Resize to medium (600px)</li>
  <li>Resize to large (1200px)</li>
  <li>Add watermark</li>
</ul>

<form method="post" enctype="multipart/form-data">
  {% csrf_token %}
  {{ form.as_p }}
  <button type="submit">Upload & Process</button>
</form>
{% endblock %}
```

**خط‌به‌خط:**

<div align='center' dir='rtl'>

| خط | توضیح ساده |
|----|-------------|
| <span dir='ltr'>`{% extends "imageproc/base.html" %}`</span> |<span dir='rtl'> **«از قالب پایه ارث ببر».** یعنی همه‌چیز `base.html` رو بگیر، فقط `block`ها رو پر کن. </span>|
| <span dir='ltr'>`{% block title %}Upload Image{% endblock %}`</span> |<span dir='rtl'> «عنوان این صفحه رو بذار `Upload Image`». </span>|
| <span dir='ltr'>`{% block content %}`</span> |<span dir='rtl'> «شروع بلوک محتوا». </span>|
| <span dir='ltr'>`<p>...</p>`</span> |<span dir='rtl'> «یه پاراگراف توضیحی». </span>|
| <span dir='ltr'>`<ul><li>...</li></ul>`</span> |<span dir='rtl'> «لیست». <span dir='ltr'>`<li>`</span> = «آیتم لیست». </span>|
| <span dir='ltr'>`<form method="post" enctype="multipart/form-data">`</span> |<span dir='rtl'> **«فرم POST با آپلود فایل».** <span dir='ltr'>`enctype="multipart/form-data"`</span> **الزامی** برای آپلود فایله. **بدون این، فایل نمی‌رسه.** </span>|
| <span dir='ltr'>`{% csrf_token %}`</span> |<span dir='rtl'> **«توکن امنیتی CSRF».** بدون این، <span dir='ltr'>Django</span> POST رو رد می‌کنه (خطای 403). </span>|
| <span dir='ltr'>`{{ form.as_p }}`</span> |<span dir='rtl'> **«فرم رو با پاراگراف نمایش بده».** Django خودش فیلدها رو می‌سازه. </span>|
| <span dir='ltr'>`<button type="submit">...`</span> |<span dir='rtl'> «دکمه ارسال». </span>|
| <span dir='ltr'>`{% endblock %}`</span> |<span dir='rtl'> «پایان بلوک محتوا». </span>|

</div>

<div align='right' dir='rtl'>

> 🔍 **مرور مفهوم: CSRF Token**
>
> <span dir='rtl'><span dir='ltr'>**CSRF**</span> = Cross-Site Request Forgery = «جعل درخواست از سایت دیگه».</span> <br>
>
> **مثال روزمره:** تصور کن یه سایت مخرب، از مرورگر تو (که توی بانک لاگین هستی) می‌خواد یه انتقال پول انجام بده. بدون CSRF token، بانک فکر می‌کنه تو خودت داری این کار رو می‌کنی.
>
> **راه‌حل:** Django به هر فرم یه **توکن یکتا** اضافه می‌کنه. وقتی فرم ارسال می‌شه، Django چک می‌کنه که این توکن با session تو یکی باشه. **بدون توکن، درخواست رد می‌شه.**
>
> <span dir='rtl'><span dir='ltr'>`{% csrf_token %}`</span> = «توکن رو این‌جا بذار».</span> <br>

</div>

---

### 🔹 فایل `imageproc/templates/imageproc/progress.html` — صفحه‌ی پیشرفت

```html
{% extends "imageproc/base.html" %}

{% block title %}Processing...{% endblock %}

{% block content %}
<p>Processing image #{{ image_obj.id }}. Please wait...</p>

<div class="progress-bar">
  <div class="progress-fill" id="progress-fill"></div>
</div>

<p id="progress-text">Starting...</p>

<div id="result" class="result"></div>

<script>
  const imageId = {{ image_obj.id }};
  const fill = document.getElementById("progress-fill");
  const text = document.getElementById("progress-text");
  const result = document.getElementById("result");

  async function poll() {
    const res = await fetch(`/progress/${imageId}/json/`);
    const data = await res.json();

    fill.style.width = data.percent + "%";
    text.textContent = `${data.percent}% — ${data.message}`;

    if (data.done) {
      result.innerHTML = "<p>✅ Done! Image processed.</p>";
      return;
    }

    setTimeout(poll, 500);
  }

  poll();
</script>
{% endblock %}
```

**خط‌به‌خط:**

<div align='center' dir='rtl'>

| خط | توضیح ساده |
|----|-------------|
| <span dir='ltr'>`{% extends "imageproc/base.html" %}`</span> |<span dir='rtl'> «از قالب پایه ارث ببر». </span>|
| <span dir='ltr'>`{{ image_obj.id }}`</span> |<span dir='rtl'> «شناسه‌ی عکس». </span>|
| <span dir='ltr'>`<div class="progress-bar">`</span> |<span dir='rtl'> «جعبه‌ی نوار پیشرفت». </span>|
| <span dir='ltr'>`<div class="progress-fill" id="progress-fill"></div>`</span> |<span dir='rtl'> «نوار پر شده. `id` برای JS». </span>|
| <span dir='ltr'>`<div id="result" class="result"></div>`</span> |<span dir='rtl'> «محل نمایش نتیجه». </span>|
| <span dir='ltr'>`<script>`</span> |<span dir='rtl'> «شروع JavaScript». </span>|
| <span dir='ltr'>`const imageId = {{ image_obj.id }};`</span> |<span dir='rtl'> «شناسه‌ی عکس رو توی JS بریز». <span dir='ltr'>`{{ ... }}`</span> = «مقدار رو از Django بگیر». </span>|
| <span dir='ltr'>`const fill = document.getElementById("progress-fill");`</span> |<span dir='rtl'> «عنصر با id رو بگیر». </span>|
| <span dir='ltr'>`async function poll() {`</span> |<span dir='rtl'> **«تابع async».** <span dir='ltr'>`async`</span> = «می‌تونه `await` داشته باشه». </span>|
| <span dir='ltr'>`const res = await fetch(``/progress/${imageId}/json/``);`</span> |<span dir='rtl'> **«درخواست HTTP بفرست».** `await` = «صبر کن تا پاسخ بیاد». </span>|
| <span dir='ltr'>`const data = await res.json();`</span> |<span dir='rtl'> «پاسخ رو به شیء JS تبدیل کن». </span>|
| <span dir='ltr'>`fill.style.width = data.percent + "%";`</span> |<span dir='rtl'> **«عرض نوار رو تنظیم کن».** مثلاً <span dir='ltr'>`"50%"`</span>. </span>|
| <span dir='ltr'>`text.textContent = ``${data.percent}% — ${data.message}\``;`</span> |<span dir='rtl'> «متن رو تنظیم کن». </span>|
| <span dir='ltr'>`if (data.done) {`</span> |<span dir='rtl'> «اگه تمام شده...». </span>|
| <span dir='ltr'>`result.innerHTML = "<p>✅ Done!...</p>";`</span> |<span dir='rtl'> «...پیام موفقیت». </span>|
| <span dir='ltr'>`return;`</span> |<span dir='rtl'> «خارج شو (دیگه poll نکن)». </span>|
| <span dir='ltr'>`setTimeout(poll, 500);`</span> |<span dir='rtl'> **«۵۰۰ms صبر کن، بعد دوباره poll».** </span>|
| <span dir='ltr'>`poll();`</span> |<span dir='rtl'> «شروع». </span>|

</div>

---

### 🔹 فایل `imageproc/static/imageproc/style.css`

```css
body {
    font-family: sans-serif;
    max-width: 700px;
    margin: 40px auto;
    padding: 20px;
    background: #f9f9f9;
}

.container {
    background: white;
    padding: 30px;
    border-radius: 8px;
}

.progress-bar {
    width: 100%;
    height: 30px;
    background: #e0e0e0;
    border-radius: 15px;
    overflow: hidden;
}

.progress-fill {
    height: 100%;
    background: linear-gradient(90deg, #0066cc, #00b4d8);
    width: 0%;
    transition: width 0.3s ease;
}
```

**خط‌به‌خط:**

<div align='center' dir='rtl'>

| خط | توضیح ساده |
|----|-------------|
| <span dir='ltr'>`body { ... }`</span> |<span dir='rtl'> «استایل کل صفحه». </span>|
| <span dir='ltr'>`font-family: sans-serif;`</span> |<span dir='rtl'> «فونت ساده». </span>|
| <span dir='ltr'>`max-width: 700px;`</span> |<span dir='rtl'> «حداکثر عرض ۷۰۰ پیکسل». </span>|
| <span dir='ltr'>`margin: 40px auto;`</span> |<span dir='rtl'> «۴۰ پیکسل فاصله از بالا، وسط‌چین افقی». </span>|
| <span dir='ltr'>`padding: 20px;`</span> |<span dir='rtl'> «فاصله داخلی ۲۰ پیکسل». </span>|
| <span dir='ltr'>`background: #f9f9f9;`</span> |<span dir='rtl'> «پس‌زمینه خاکستری کم‌رنگ». </span>|
| <span dir='ltr'>`.container { ... }`</span> |<span dir='rtl'> «جعبه‌ی اصلی». </span>|
| <span dir='ltr'>`background: white;`</span> |<span dir='rtl'> «پس‌زمینه سفید». </span>|
| <span dir='ltr'>`border-radius: 8px;`</span> |<span dir='rtl'> «گوشه‌های گرد». </span>|
| <span dir='ltr'>`.progress-bar { ... }`</span> |<span dir='rtl'> «نوار پس‌زمینه». </span>|
| <span dir='ltr'>`height: 30px;`</span> |<span dir='rtl'> «ارتفاع ۳۰ پیکسل». </span>|
| <span dir='ltr'>`overflow: hidden;`</span> |<span dir='rtl'> «هر چیزی از کادر بیرون زد، مخفی کن». </span>|
| <span dir='ltr'>`.progress-fill { ... }`</span> |<span dir='rtl'> «نوار پر شده». </span>|
| <span dir='ltr'>`background: linear-gradient(...)`</span> |<span dir='rtl'> «گرادیانت آبی». </span>|
| <span dir='ltr'>`width: 0%;`</span> |<span dir='rtl'> «عرض اولیه ۰٪». </span>|
| <span dir='ltr'>`transition: width 0.3s ease;`</span> |<span dir='rtl'> **«تغییر عرض، به‌نرمی در ۰.۳ ثانیه».** بدون این، پرش ناگهانی می‌شه. </span>|

</div>

---

## 🚀 اجرا و تست

### ترمینال ۱ — راه‌اندازی

```powershell
cd projects/16-image-processing-realtime
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
```

### ترمینال ۲ — Django

```powershell
python manage.py runserver 8001
```

### ترمینال ۳ — Worker

```powershell
celery -A config worker --loglevel=info --pool=solo
```

### تست

<div align='right' dir='rtl'>

<span dir='rtl'>1. برو به <span dir='ltr'>`http://127.0.0.1:8001/`</span></span> <br>
<span dir='rtl'>2. یه عکس انتخاب کن، **Upload & Process** بزن</span> <br>
<span dir='rtl'>3. **انتظار:** نوار پیشرفت ۰٪ ← ۵٪ ← ۳۲٪ ← ۵۰٪ ← ۶۷٪ ← ۹۰٪ ← ۱۰۰٪</span> <br>
<span dir='rtl'>4. توی <span dir='ltr'>`media/processed/`</span> فایل‌های <span dir='ltr'>`thumbnail_1.jpg`</span>، <span dir='ltr'>`medium_1.jpg`</span>، <span dir='ltr'>`large_1.jpg`</span>، <span dir='ltr'>`watermarked_1.jpg`</span> رو ببین</span> <br>

</div>

---

## ✅ چک‌لیست موفقیت

<div align='right' dir='rtl'>

<span dir='rtl'>• [ ] <span dir='ltr'>`memurai-cli ping`</span> ← `PONG`</span> <br>
<span dir='rtl'>• [ ] Django روی ۸۰۰۱ بالا میاد</span> <br>
<span dir='rtl'>• [ ] Worker بدون خطا اجرا می‌شه و `imageproc.tasks.process_image` رو کشف می‌کنه</span> <br>
<span dir='rtl'>• [ ] آپلود عکس ← صفحه‌ی پیشرفت</span> <br>
<span dir='rtl'>• [ ] نوار پیشرفت از ۰ به ۱۰۰ می‌ره</span> <br>
<span dir='rtl'>• [ ] فایل‌های پردازش‌شده توی <span dir='ltr'>`media/processed/`</span> ساخته می‌شن</span> <br>

</div>

---

## 🧪 عیب‌یابی

### مشکل ۱: خطای نصب Pillow

**علت:** Python 3.14 با Pillow 10.4 سازگار نیست.

**راه‌حل:** <span dir='ltr'>`requirements.txt`</span> ← <span dir='ltr'>`Pillow>=12.0.0`</span>.

### مشکل ۲: `You don't have permission to access that port`

**علت:** ویندوز پورت ۸۰۰۰ رو رزرو کرده.

**راه‌حل:** `python manage.py runserver 8001`.

### مشکل ۳: عکس آپلود نمی‌شه

**علت:** <span dir='ltr'>`enctype="multipart/form-data"`</span> توی فرم نیست.

**راه‌حل:** مطمئن شو توی `upload.html` هست.

### مشکل ۴: نوار پیشرفت ۰ می‌مونه

**علت:** Worker اجرا نمی‌شه.

**راه‌حل:** <span dir='ltr'>`celery -A config worker --loglevel=info --pool=solo`</span> رو اجرا کن.

### مشکل ۵: <span dir='ltr'>`[Errno 2] No such file or directory: 'media/processed/'`</span>

**علت:** پوشه‌ی <span dir='ltr'>`media/processed/`</span> وجود نداره.

**راه‌حل:** کد ما با <span dir='ltr'>`os.makedirs(..., exist_ok=True)`</span> خودش می‌سازه. اگه خطا داد، دستی بساز:

```powershell
mkdir media\processed
```

---

## 🧠 جمع‌بندی مفاهیم

### این پروژه چه چیزی به ما یاد داد؟

<div align='right' dir='rtl'>

<span dir='rtl'>1. **پردازش پس‌زمینه با Celery** — کاربر منتظر نمی‌مونه.</span> <br>
<span dir='rtl'>2. **ذخیره‌ی پیشرفت در Redis Hash** — <span dir='ltr'>`hset`</span>، <span dir='ltr'>`hgetall`</span>، <span dir='ltr'>`expire`</span>.</span> <br>
<span dir='rtl'>3. **`self.request.id`** — شناسه‌ی تسک، برای کلید پیشرفت.</span> <br>
<span dir='rtl'>4. **Polling با JavaScript** — <span dir='ltr'>`fetch`</span> هر ۵۰۰ms.</span> <br>
<span dir='rtl'>5. <span dir='ltr'>**Pillow**</span> — <span dir='ltr'>`Image.open`</span>، <span dir='ltr'>`thumbnail`</span>، <span dir='ltr'>`ImageDraw`</span>، <span dir='ltr'>`save`</span>.</span> <br>
<span dir='rtl'>6. **`MEDIA_ROOT` و `MEDIA_URL`** — مسیر و آدرس فایل‌های آپلودی.</span> <br>
<span dir='rtl'>7. **<span dir='ltr'>`{% static %}`</span>** — لینک به CSS.</span> <br>
<span dir='rtl'>8. **<span dir='ltr'>`{% csrf_token %}`</span>** — امنیت فرم.</span> <br>
<span dir='rtl'>9. **<span dir='ltr'>`enctype="multipart/form-data"`</span>** — آپلود فایل.</span> <br>
<span dir='rtl'>10. **<span dir='ltr'>`transition: width 0.3s`</span>** — نرمی نوار پیشرفت.</span> <br>

</div>

### چرا این پروژه در بازار کار مهمه؟

هر سایتی که آپلود فایل داره، این الگو رو داره. **حتی تلگرام!** وقتی عکس می‌فرستی، نوار پیشرفت می‌بینی. اون نوار پیشرفت، دقیقاً همین polling با درصد پیشرفته.

---

## ⚠️ نکته امنیتی

این پروژه از مقادیر پیش‌فرض **توسعه** استفاده می‌کنه. برای production:

<div align='center' dir='rtl'>

| تنظیم |<span dir='rtl'> فعلی (dev) </span>|<span dir='rtl'> نیاز production </span>|
|-------|-----------|-----------------|
| <span dir='ltr'>`SECRET_KEY`</span> |<span dir='rtl'> پیش‌فرض </span>|<span dir='rtl'> راز تصادفی در <span dir='ltr'>`.env`</span> </span>|
| <span dir='ltr'>`DEBUG`</span> | <span dir='ltr'>`True`</span> | <span dir='ltr'>`False`</span> |
| <span dir='ltr'>`ALLOWED_HOSTS`</span> |<span dir='rtl'> پیش‌فرض </span>|<span dir='rtl'> دامنه‌ی واقعی </span>|
|<span dir='rtl'> اعتبارسنجی نوع فایل </span>|<span dir='rtl'> ندارد </span>|<span dir='rtl'> فقط jpg/png، حداکثر ۱۰MB </span>|
| <span dir='ltr'>Redis auth</span> |<span dir='rtl'> ندارد </span>|<span dir='rtl'> رمز + <span dir='ltr'>`bind 127.0.0.1`</span> </span>|

</div>

**کجا پوشش می‌دهیم:** درس ۲۸ تا ۳۲ (فصل دیپلوی).

---

## ⏭ جلسه بعد

**درس ۱۷ — سیستم اعلان چندکاناله (ایمیل + پیامک + پوش)**

فایل: `fa/17-multichannel-notifications/README.md`

**قبل از جلسه بعد:** پروژه ۱۶ را یک بار دیگر از صفر بساز و کدها را **خودت تایپ کن** (کپی نکن). تکرار، مطالب را عمیق توی ذهنت جا می‌کند.
