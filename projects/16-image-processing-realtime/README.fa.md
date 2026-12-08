<div align='right' dir='rtl'>

[🇬🇧 English](/projects/16-image-processing-realtime/README.md)

</div>

# پروژه ۱۶ — پردازش تصویر با نمایش پیشرفت Real-time

## 🎯 هدف این پروژه

یک سیستم آپلود تصویر که در **پس‌زمینه** (با Celery) سه سایز مختلف می‌سازد + واترمارک اضافه می‌کند، و **درصد پیشرفت** را به‌صورت زنده در مرورگر نشان می‌دهد.

**چرا این پروژه مهم است؟** هر سایت واقعی (شبکه اجتماعی، مارکت‌پلیس، بلاگ) وقتی کاربر عکس آپلود می‌کند، باید آن را در پس‌زمینه پردازش کند — نه اینکه کاربر ۱۰ ثانیه منتظر بماند.

---

## 🧠 چرا این پروژه؟

تا درس ۱۵، Celery و Redis را در سناریوهای مختلف دیدیم. این پروژه **اولین مینی‌پروژه‌ی فصل ۴** است و سه مفهوم کلیدی را کنار هم می‌آورد:

<div align='right' dir='rtl'>

<span dir='rtl'>• **Celery** برای پردازش پس‌زمینه</span> <br>
<span dir='rtl'>• **Redis Hash** برای ذخیره‌ی درصد پیشرفت</span> <br>
<span dir='rtl'>• **AJAX Polling** برای نمایش زنده در مرورگر</span> <br>

</div>

**در بازار کار:** این الگو در هر پلتفرمی که آپلود فایل دارد استفاده می‌شود (عکس محصول، آواتار، ویدئو، ...).

---

## 📚 درسنامه مرتبط

<div align='right' dir='rtl'>

<span dir='rtl'>• 🇮🇷 [**درس ۱۶ — پردازش تصویر با پیشرفت Real-time**](/fa/16-image-processing-realtime/README.md)</span> <br>
<span dir='rtl'>• <span dir='ltr'>🇬🇧</span> [Lesson 16 — Image Processing with Real-time Progress](/en/16-image-processing-realtime/README.md)</span> <br>

</div>

---

## 📁 ساختار پروژه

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

## 🧰 پیش‌نیازها

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>**Python 3.14**</span> (یا <span dir='ltr'>3.10+</span>)</span> <br>
<span dir='rtl'>• **<span dir='ltr'>Redis</span> (Memurai) در حال اجرا روی localhost:6379**</span> <br>

</div>

```bash
memurai-cli ping
# Expect: PONG
```

### ⚠️ نکته درباره Pillow و Python 3.14

اگر از Python 3.14 استفاده می‌کنی، **Pillow 10.4 کار نمی‌کند**. باید از <span dir='ltr'>`Pillow>=12.0.0`</span> استفاده کنی:

```text
Pillow>=12.0.0
```

**چرا؟** چون Pillow 10.4 برای Python 3.14 فایل آماده (wheel) ندارد و pip مجبور می‌شود از سورس کامپایل کند — که روی ویندوز شکست می‌خورد.

---

## 🚀 اجرا

### ترمینال ۱ — راه‌اندازی

```bash
cd projects/16-image-processing-realtime
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
```

### ترمینال ۲ — Django

```bash
python manage.py runserver 8001
```

### ترمینال ۳ — Worker

```bash
celery -A config worker --loglevel=info --pool=solo
```

---

## 🧪 تست

<div align='right' dir='rtl'>

<span dir='rtl'>1. برو به <span dir='ltr'>`http://127.0.0.1:8001/`</span></span> <br>
<span dir='rtl'>2. یک عکس انتخاب کن و **Upload & Process** بزن</span> <br>
<span dir='rtl'>3. **انتظار:** صفحه‌ی پیشرفت با نوار ۰٪ ← ۵٪ ← ۱۵٪ ← ۴۰٪ ← ۷۰٪ ← ۹۰٪ ← ۱۰۰٪</span> <br>
<span dir='rtl'>4. در <span dir='ltr'>`media/processed/`</span> سه فایل (<span dir='ltr'>`thumbnail_1.jpg`</span>، <span dir='ltr'>`medium_1.jpg`</span>، <span dir='ltr'>`large_1.jpg`</span>، <span dir='ltr'>`watermarked_1.jpg`</span>) ببین</span> <br>

</div>

---

## ✅ چک‌لیست موفقیت

<div align='right' dir='rtl'>

<span dir='rtl'>• [ ] <span dir='ltr'>`memurai-cli ping`</span> ← `PONG`</span> <br>
<span dir='rtl'>• [ ] Django روی ۸۰۰۱ بالا می‌آید</span> <br>
<span dir='rtl'>• [ ] Worker بدون خطا اجرا می‌شود و `imageproc.tasks.process_image` را کشف می‌کند</span> <br>
<span dir='rtl'>• [ ] آپلود عکس ← صفحه‌ی پیشرفت</span> <br>
<span dir='rtl'>• [ ] نوار پیشرفت از ۰ به ۱۰۰ می‌رود</span> <br>
<span dir='rtl'>• [ ] فایل‌های پردازش‌شده در <span dir='ltr'>`media/processed/`</span> ساخته می‌شوند</span> <br>
<span dir='rtl'>• [ ] Worker لاگ `succeeded` نشان می‌دهد</span> <br>

</div>

---

## 🧠 مفاهیم کلیدی

<div align='right' dir='rtl'>

<span dir='rtl'>1. **پردازش پس‌زمینه:** کاربر منتظر نمی‌ماند، Celery در پس‌زمینه کار می‌کند</span> <br>
<span dir='rtl'>2. **<span dir='ltr'>Redis Hash</span>:** برای ذخیره‌ی `percent` و `message` در یک کلید</span> <br>
<span dir='rtl'>3. **<span dir='ltr'>`hset`</span> و <span dir='ltr'>`hgetall`</span>:** ذخیره و خواندن همه‌ی فیلدهای Hash</span> <br>
<span dir='rtl'>4. **<span dir='ltr'>`expire`</span>:** TTL روی کلید پیشرفت (۱ ساعت)</span> <br>
<span dir='rtl'>5. **<span dir='ltr'>AJAX Polling</span>:** مرورگر هر ۵۰۰ms سؤال می‌پرسد «چقدر پیشرفت؟»</span> <br>
<span dir='rtl'>6. **<span dir='ltr'>`self.request.id`</span>:** شناسه‌ی تسک، برای کلید پیشرفت</span> <br>
<span dir='rtl'>7. **<span dir='ltr'>Pillow</span>:** کتابخانه‌ی پردازش تصویر در پایتون</span> <br>
<span dir='rtl'>8. **<span dir='ltr'>`Image.thumbnail`</span>:** تغییر اندازه با حفظ نسبت</span> <br>
<span dir='rtl'>9. **<span dir='ltr'>`ImageDraw`</span>:** نقاشی روی عکس (واترمارک)</span> <br>
<span dir='rtl'>10. **<span dir='ltr'>`MEDIA_ROOT`</span>:** مسیر ذخیره‌ی فایل‌های آپلودی</span> <br>

</div>

---

## ⚠️ امنیت

<div align='center' dir='rtl'>

| تنظیم |<span dir='rtl'> فعلی (dev) </span>|<span dir='rtl'> نیاز production </span>|
|-------|-----------|-----------------|
| <span dir='ltr'>`SECRET_KEY`</span> |<span dir='rtl'> پیش‌فرض </span>|<span dir='rtl'> راز تصادفی در <span dir='ltr'>`.env`</span> </span>|
| <span dir='ltr'>`DEBUG`</span> | <span dir='ltr'>`True`</span> | <span dir='ltr'>`False`</span> |
| <span dir='ltr'>Redis auth</span> |<span dir='rtl'> ندارد </span>|<span dir='rtl'> رمز + <span dir='ltr'>`bind 127.0.0.1`</span> </span>|
|<span dir='rtl'> اعتبارسنجی نوع فایل </span>|<span dir='rtl'> ندارد </span>|<span dir='rtl'> فقط jpg/png، حداکثر ۱۰MB </span>|

</div>

**کجا پوشش می‌دهیم:** درس ۲۸ تا ۳۲ (فصل دیپلوی).

---

## ⏭ جلسه بعد

**درس ۱۷ — سیستم اعلان چندکاناله (ایمیل + پیامک + پوش)**

فایل: `fa/17-multichannel-notifications/README.md`
