<div align='right' dir='rtl'>

[🇬🇧 English](/en/19-email-campaign-scheduler/README.md)

</div>

# درس ۱۹ — زمان‌بند ایمیل LMS (یادآوری درس)

## 🎯 هدف این درس

<div align='right' dir='rtl'>

<span dir='rtl'>در پایان این درس:</span> <br>
<span dir='rtl'>• می‌فهمی **زمان‌بندی پویا** (<span dir='ltr'>Dynamic Scheduling</span>) چیه و چرا برای ایمیل‌های انبوه لازمه.</span> <br>
<span dir='rtl'>• یاد می‌گیری چطور **داشبورد شخصی‌سازی‌شده‌ی نقش‌محور** بسازی — نه از ادمین پیش‌فرض جنگو.</span> <br>
<span dir='rtl'>• **هر خط از هر فایل** رو کامل، کلمه‌به‌کلمه، با **هدف** هر بخش یاد می‌گیری.</span> <br>
<span dir='rtl'>• هر مفهوم <span dir='ltr'>Celery</span> و <span dir='ltr'>Redis</span> رو **همون‌جا** با مثال روزمره از صفر یاد می‌گیری.</span> <br>
<span dir='rtl'>• یاد می‌گیری چطور <span dir='ltr'>Rate Limit</span>، <span dir='ltr'>Distributed Lock</span>، <span dir='ltr'>Chord</span>، <span dir='ltr'>Beat</span> پویا و <span dir='ltr'>Live Stats</span> رو در یه پروژه‌ی واقعی پیاده کنی.</span> <br>
<span dir='rtl'>• پکیج‌های خارجی (<span dir='ltr'>`celery`</span>، <span dir='ltr'>`redis`</span>، <span dir='ltr'>`kombu`</span>) رو **از صفر** یاد می‌گیری.</span> <br>

</div>

---

## 🧠 بخش ۱: این پروژه چیه؟

<div align='right' dir='rtl'>

### تصور کن...

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>تو یه **پلتفرم آموزش آنلاین** (مثل کورسرا، <span dir='ltr'>Udemy</span>، یا یه <span dir='ltr'>LMS</span> محلی) داری. کلمه‌ی **LMS** مخفف <span dir='ltr'>Learning Management System</span> = «سیستم مدیریت آموزش» هست.</span> <br>
<span dir='rtl'>**سه نقش** توی این پلتفرم هست:</span> <br>
<span dir='rtl'>• **مدیر** (<span dir='ltr'>Admin</span>) — همه‌چیز رو می‌بینه، دسترسی کامل داره.</span> <br>
<span dir='rtl'>• **مدرس** (<span dir='ltr'>Teacher</span>) — دوره می‌سازه، درس تعریف می‌کنه، یادآور زمان‌بندی می‌کنه.</span> <br>
<span dir='rtl'>• **دانشجو** (<span dir='ltr'>Student</span>) — توی دوره ثبت‌نام می‌کنه، درس می‌خونه.</span> <br>

</div>

### داستان روزمره

<div align='right' dir='rtl'>

<span dir='rtl'>یه مدرس دوره‌ی «<span dir='ltr'>Python Basics</span>» رو می‌سازه. «<span dir='ltr'>Lesson 1: Variables</span>» یه **deadline** داره (مهلت تحویل) — مثلاً ۷ روز دیگه.</span> <br>
<span dir='rtl'>مدرس می‌خواد به همه‌ی دانشجوها **یادآوری** (<span dir='ltr'>Reminder</span>) بفرسته:</span> <br>
<span dir='rtl'>• **۷ روز قبل:** «ثبت‌نام هنوز بازه»</span> <br>
<span dir='rtl'>• **۲۴ ساعت قبل:** «فردا درس شروع می‌شه»</span> <br>
<span dir='rtl'>• **۱ ساعت قبل:** «تا یک ساعت دیگه شروع می‌شه»</span> <br>
<span dir='rtl'>**بدون این سیستم:** مدرس باید دستی به هر دانشجو ایمیل بزنه (اگر ۱۰۰۰ دانشجو باشه، غیرممکنه). یا یه اسکریپت ساده بنویسه که همه رو یه‌جا بفرسته — <span dir='ltr'>SMTP</span> server بلاکش می‌کنه چون <span dir='ltr'>rate limit</span> داره.</span> <br>
<span dir='rtl'>**با این سیستم:** مدرس یه بار از **داشبورد خودش** یادآور زمان‌بندی می‌کنه. سیستم **خودکار** در زمان مقرر ایمیل می‌فرسته — با رعایت <span dir='ltr'>rate limit</span>، بدون تکرار، با آمار زنده.</span> <br>

</div>

### مشکل چیه؟ (و چرا Celery/Redis لازمه)

<div align='right' dir='rtl'>

<span dir='rtl'>**۱. زمان‌بندی پویا (<span dir='ltr'>Dynamic Scheduling</span>):** هر یادآور یه <span dir='ltr'>`send_at`</span> متفاوتی داره. باید یه چیزی مدام چک کنه «الان وقت کدوم یادآوریه؟». ← **<span dir='ltr'>Celery Beat</span>** (زمان‌بند خودکار).</span> <br>
<span dir='rtl'>**۲. Fan-out به حجم بالا:** هر یادآور می‌تونه ۱۰۰ تا ۱۰,۰۰۰ دانشجو داشته باشه. باید موازی بره. ← **<span dir='ltr'>Celery Canvas</span>: Chord** (ترکیب <span dir='ltr'>group</span> + <span dir='ltr'>callback</span>).</span> <br>
<span dir='rtl'>**۳. <span dir='ltr'>Rate Limit</span>:** <span dir='ltr'>SMTP</span> providerها (سرویس‌دهنده‌های ایمیل) محدودیت دارن. مثلاً <span dir='ltr'>SendGrid</span>: ۱۰۰ ایمیل در ثانیه. <span dir='ltr'>Gmail</span>: ۵۰۰ ایمیل در روز. باید رعایت کنیم. ← **<span dir='ltr'>Redis Token Bucket</span> با <span dir='ltr'>Lua</span>** (سطل توکن — یه الگوریتم محدودکننده).</span> <br>
<span dir='rtl'>**۴. <span dir='ltr'>Idempotency</span> (عدم ارسال تکراری):** اگه تسک <span dir='ltr'>retry</span> بشه، یا <span dir='ltr'>Beat</span> دوباره اجرا کنه، نباید یه ایمیل **دوبار** بره. ← **<span dir='ltr'>`unique_together`</span> + <span dir='ltr'>`get_or_create`</span>** (قید یکتایی توی <span dir='ltr'>DB</span>).</span> <br>
<span dir='rtl'>**۵. <span dir='ltr'>Lock</span> (قفل توزیع‌شده):** اگه دو <span dir='ltr'>Beat</span> هم‌زمان ببینن «این یادآور <span dir='ltr'>due</span> هست»، هر دو می‌خوان <span dir='ltr'>dispatch</span> کنن. فقط یکی باید برنده بشه. ← **<span dir='ltr'>Redis SET NX EX</span>** (دستور اتمیک <span dir='ltr'>Redis</span>).</span> <br>
<span dir='rtl'>**۶. <span dir='ltr'>Chord callback</span>:** وقتی همه‌ی ایمیل‌ها تموم شد، باید یادآور رو «<span dir='ltr'>finished</span>» علامت بزنیم. ← **<span dir='ltr'>Celery Chord</span>** (گروه + <span dir='ltr'>callback</span>).</span> <br>
<span dir='rtl'>**۷. <span dir='ltr'>DLQ</span> (<span dir='ltr'>Dead-Letter Queue</span> — صف نامه‌های مرده):** یادآورهایی که <span dir='ltr'>permanent fail</span> شدن باید برای بررسی دستی جدا شن. ← **<span dir='ltr'>Celery Signals</span>**.</span> <br>
<span dir='rtl'>**۸. آمار زنده:** مدرس می‌خواد ببینه «۲۰ ایمیل رفت، ۲ تا خطا خورد» به‌صورت زنده حین اجرا. ← **<span dir='ltr'>Redis Hash</span>** (دیکشنری توی <span dir='ltr'>Redis</span>).</span> <br>

</div>

### این پروژه در بازار کار چه استفاده‌ای داره؟

<div align='right' dir='rtl'>

<span dir='rtl'>هر پلتفرمی که **ایمیل انبوه زمان‌بندی‌شده** می‌فرسته، دقیقاً همین الگو رو داره:</span> <br>
<span dir='rtl'>• **پلتفرم‌های <span dir='ltr'>LMS</span>** — یادآوری <span dir='ltr'>deadline</span>، اعلان دوره</span> <br>
<span dir='rtl'>• **پلتفرم‌های رویداد** — یادآوری قبل رویداد، نظرسنجی بعد</span> <br>
<span dir='rtl'>• **محصولات <span dir='ltr'>SaaS</span>** — ایمیل آنبوردینگ، هشدار تمدید</span> <br>
<span dir='rtl'>• **فروشگاه‌های آنلاین** — سبد خرید رهاشده، هشدار موجودی</span> <br>
<span dir='rtl'>• **پلتفرم‌های محتوا** — خبرنامه‌ی هفتگی</span> <br>
<span dir='rtl'>**همه‌شون یه الگوی مشترک دارن:** «دسته‌ی زمان‌بندی‌شده ← <span dir='ltr'>Fan-out</span> به گیرنده‌ها ← <span dir='ltr'>Rate Limit</span> ← آمار زنده».</span> <br>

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

### <span dir='rtl'>۴. ویندوز: <span dir='ltr'>Worker Celery</span> با <span dir='ltr'>`--pool=solo`</span></span> <br>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>⚠️ توی ویندوز، <span dir='ltr'>Worker</span> سلری پیش‌فرض (<span dir='ltr'>`prefork`</span>) کار نمی‌کنه (چون ویندوز فقط <span dir='ltr'>`spawn`</span> داره، نه <span dir='ltr'>`fork`</span>). باید از <span dir='ltr'>`--pool=solo`</span> استفاده کنی.</span> <br>

</div>

---

## 📦 پکیج‌های موردنیاز (و هدف هرکدوم)

<div align='center' dir='rtl'>

| پکیج | هدف |
|------|------|
| <span dir='ltr'>`Django>=5.2.8,<5.3`</span> |<span dir='rtl'> فریم‌ورک وب. ابزارهای آماده برای ساخت مدل، ویو، قالب، <span dir='ltr'>admin</span>. </span>|
| <span dir='ltr'>`celery==5.4.0`</span> |<span dir='rtl'> کتابخونه‌ی **صف تسک**. کارها رو به پس‌زمینه می‌فرسته. </span>|
| <span dir='ltr'>`redis>=6.1.0`</span> |<span dir='rtl'> **کلاینت <span dir='ltr'>Redis</span>** برای پایتون. واسطی که پایتون از طریقش با <span dir='ltr'>Redis</span> حرف می‌زنه. </span>|
| <span dir='ltr'>`packaging==24.2`</span> |<span dir='rtl'> یه کتابخونه‌ی کوچیک که <span dir='ltr'>Celery</span> برای **مقایسه‌ی نسخه‌ها** بهش نیاز داره. </span>|

</div>

---

## 📁 ساختار پروژه (و هدف هر فایل)

### ساختار کلی

```
19-lms-email-scheduler/
├── requirements.txt
├── manage.py
├── config/
│   ├── __init__.py
│   ├── celery.py
│   ├── settings.py
│   └── urls.py
├── accounts/
│   ├── models.py
│   ├── decorators.py
│   ├── admin.py
│   └── migrations/
└── lms/
    ├── models.py
    ├── admin.py
    ├── tasks.py
    ├── signals.py
    ├── apps.py
    ├── forms.py
    ├── views.py
    ├── urls.py
    ├── services/
    │   ├── redis_client.py
    │   ├── rate_limit.py
    │   ├── lock.py
    │   └── stats.py
    ├── management/commands/
    │   └── seed_data.py
    ├── templates/lms/
    │   ├── base.html
    │   ├── student_dashboard.html
    │   ├── teacher_dashboard.html
    │   ├── reminder_form.html
    │   └── course_list.html
    ├── templates/registration/
    │   └── login.html
    └── static/lms/css/lms.css
```

### 🎯 هدف هر فایل

<div align='center' dir='rtl'>

| فایل / پوشه | هدف |
|-------------|-----|
| <span dir='ltr'>**`config/`**</span> |<span dir='rtl'> تنظیمات پروژه. جاهایی که <span dir='ltr'>Django</span> و <span dir='ltr'>Celery</span> ازشون می‌خونن. </span>|
| <span dir='ltr'>`config/__init__.py`</span> |<span dir='rtl'> تضمین می‌کنه **<span dir='ltr'>Celery</span> به‌محض بالا اومدن <span dir='ltr'>Django</span> لود بشه**. </span>|
| <span dir='ltr'>`config/celery.py`</span> |<span dir='rtl'> **مغز <span dir='ltr'>Celery</span>**. تنظیمات، اتصال به <span dir='ltr'>Redis</span>، <span dir='ltr'>autodiscover</span> تسک‌ها. </span>|
| <span dir='ltr'>`config/settings.py`</span> |<span dir='rtl'> تنظیمات کامل پروژه: صف‌ها، <span dir='ltr'>Routing</span>، <span dir='ltr'>Beat</span>، <span dir='ltr'>Rate Limit</span>، <span dir='ltr'>Email</span>. </span>|
| <span dir='ltr'>`config/urls.py`</span> |<span dir='rtl'> **نقشه‌ی <span dir='ltr'>URL</span>های اصلی**. </span>|
| <span dir='ltr'>**`accounts/`**</span> |<span dir='rtl'> اپ **احراز هویت و نقش** (<span dir='ltr'>Authentication & Role</span>). </span>|
| <span dir='ltr'>`accounts/models.py`</span> |<span dir='rtl'> <span dir='ltr'>`UserProfile`</span> — هر کاربر یه **نقش** داره (<span dir='ltr'>admin/teacher/student</span>). </span>|
| <span dir='ltr'>`accounts/decorators.py`</span> |<span dir='rtl'> <span dir='ltr'>`@role_required`</span> — **کنترل دسترسی** بر اساس نقش. </span>|
| <span dir='ltr'>`accounts/admin.py`</span> |<span dir='rtl'> ثبت <span dir='ltr'>`UserProfile`</span> در پنل ادمین (فقط برای دیباگ). </span>|
| <span dir='ltr'>**`lms/`**</span> |<span dir='rtl'> اپ **اصلی دامنه**: دوره، درس، ثبت‌نام، یادآور، ایمیل. </span>|
| <span dir='ltr'>`lms/models.py`</span> |<span dir='rtl'> پنج مدل دامنه: <span dir='ltr'>`Course`</span>, <span dir='ltr'>`Lesson`</span>, <span dir='ltr'>`Enrollment`</span>, <span dir='ltr'>`EmailReminder`</span>, <span dir='ltr'>`SentEmail`</span>. </span>|
| <span dir='ltr'>`lms/admin.py`</span> |<span dir='rtl'> پنل ادمین + اکشن **"<span dir='ltr'>Dispatch reminder now</span>"** (تریگر دستی). </span>|
| <span dir='ltr'>`lms/tasks.py`</span> |<span dir='rtl'> **قلب پروژه**: چهار تسک <span dir='ltr'>Celery</span> اصلی. </span>|
| <span dir='ltr'>`lms/signals.py`</span> |<span dir='rtl'> اتصال به سیگنال <span dir='ltr'>`task_failure`</span> ← <span dir='ltr'>DLQ</span>. </span>|
| <span dir='ltr'>`lms/apps.py`</span> |<span dir='rtl'> <span dir='ltr'>`ready()`</span> ← <span dir='ltr'>import signals</span> تا وصل بشه. </span>|
| <span dir='ltr'>`lms/forms.py`</span> |<span dir='rtl'> <span dir='ltr'>`ReminderForm`</span> — فرم زمان‌بندی یادآور در داشبورد مدرس. </span>|
| <span dir='ltr'>`lms/views.py`</span> |<span dir='rtl'> **داشبوردهای نقش‌محور** (نقش <span dir='ltr'>student/teacher</span>). </span>|
| <span dir='ltr'>`lms/urls.py`</span> |<span dir='rtl'> <span dir='ltr'>URL</span>های اپ <span dir='ltr'>`lms`</span> با <span dir='ltr'>namespace</span> <span dir='ltr'>`lms`</span>. </span>|
| <span dir='ltr'>**`lms/services/`**</span> |<span dir='rtl'> **سرویس‌های <span dir='ltr'>Redis</span>**. منطق خالص <span dir='ltr'>Redis</span>، جدا از تسک‌ها. </span>|
| <span dir='ltr'>`lms/services/redis_client.py`</span> |<span dir='rtl'> **کلاینت مشترک <span dir='ltr'>Redis</span>**. همه‌ی سرویس‌ها از این استفاده می‌کنن. </span>|
| <span dir='ltr'>`lms/services/rate_limit.py`</span> |<span dir='rtl'> **<span dir='ltr'>Token Bucket</span> با <span dir='ltr'>Lua</span>** — محدود کردن نرخ ارسال ایمیل. </span>|
| <span dir='ltr'>`lms/services/lock.py`</span> |<span dir='rtl'> **<span dir='ltr'>Distributed Lock</span>** — جلوگیری از <span dir='ltr'>double-dispatch</span>. </span>|
| <span dir='ltr'>`lms/services/stats.py`</span> |<span dir='rtl'> **<span dir='ltr'>Redis Hash</span>** — شمارنده‌های زنده (<span dir='ltr'>sent/failed/total</span>). </span>|
| <span dir='ltr'>**`lms/management/commands/`**</span> |<span dir='rtl'> **دستورات خط فرمان**. </span>|
| <span dir='ltr'>`seed_data.py`</span> |<span dir='rtl'> **داده‌ی دمو**: ۳ کاربر، ۱ دوره، ۱ درس، ۱ یادآور. </span>|
| <span dir='ltr'>**`lms/templates/`**</span> |<span dir='rtl'> **قالب‌های <span dir='ltr'>HTML</span>** (داخل خود اپ). </span>|
| <span dir='ltr'>`base.html`</span> |<span dir='rtl'> قالب پایه (هدر + منو + <span dir='ltr'>footer</span>). </span>|
| <span dir='ltr'>`student_dashboard.html`</span> |<span dir='rtl'> داشبورد دانشجو. </span>|
| <span dir='ltr'>`teacher_dashboard.html`</span> |<span dir='rtl'> داشبورد مدرس. </span>|
| <span dir='ltr'>`reminder_form.html`</span> |<span dir='rtl'> فرم زمان‌بندی + جدول یادآورها + آمار زنده. </span>|
| <span dir='ltr'>`course_list.html`</span> |<span dir='rtl'> لیست دوره‌ها + دکمه‌ی ثبت‌نام. </span>|
| <span dir='ltr'>`registration/login.html`</span> |<span dir='rtl'> فرم لاگین <span dir='ltr'>Django</span>. </span>|
| <span dir='ltr'>**`lms/static/`**</span> |<span dir='rtl'> **<span dir='ltr'>CSS</span> خام**. </span>|

</div>

---

## 🛠️ بخش ۳: ساخت پروژه، قدم‌به‌قدم

### قدم ۱: پوشه و محیط مجازی

```powershell
cd projects
mkdir 19-lms-email-scheduler
cd 19-lms-email-scheduler
python -m venv .venv
.venv\Scripts\Activate.ps1
```

<div align='center' dir='rtl'>

| دستور | تشریح |
|-------|-------|
| <span dir='ltr'>`cd projects`</span> |<span dir='rtl'> «برو داخل پوشه‌ی <span dir='ltr'>projects</span>». <span dir='ltr'>`cd`</span> = <span dir='ltr'>Change Directory</span> = «تغییر پوشه». </span>|
| <span dir='ltr'>`mkdir 19-lms-email-scheduler`</span> |<span dir='rtl'> «پوشه‌ی جدید بساز». <span dir='ltr'>`mkdir`</span> = <span dir='ltr'>Make Directory</span> = «پوشه بساز». <span dir='ltr'>`lms`</span> = <span dir='ltr'>Learning Management System</span>. </span>|
| <span dir='ltr'>`cd 19-lms-email-scheduler`</span> |<span dir='rtl'> «برو داخل پوشه‌ی جدید». </span>|
| <span dir='ltr'>`python -m venv .venv`</span> |<span dir='rtl'> «محیط مجازی بساز». <span dir='ltr'>`python`</span> = پایتون. <span dir='ltr'>`-m`</span> = <span dir='ltr'>module</span> = «ماژول». <span dir='ltr'>`venv`</span> = <span dir='ltr'>virtual environment</span> = «محیط مجازی». <span dir='ltr'>`.venv`</span> = «اسم پوشه». محیط مجازی = «یه جعبه‌ی جدا که پکیج‌ها توش نصب می‌شن، بدون اینکه با سیستم قاطی بشن». </span>|
| <span dir='ltr'>`.venv\Scripts\Activate.ps1`</span> |<span dir='rtl'> «محیط مجازی رو فعال کن». از این لحظه هر <span dir='ltr'>`pip install`</span> توی <span dir='ltr'>`.venv`</span> نصب می‌شه. </span>|

</div>

### قدم ۲: ساخت پروژه و اپ‌ها

```powershell
django-admin startproject config .
python manage.py startapp accounts
python manage.py startapp lms
```

<div align='center' dir='rtl'>

| دستور | تشریح |
|-------|-------|
| <span dir='ltr'>`django-admin startproject config .`</span> |<span dir='rtl'> «یه پروژه‌ی جنگو به اسم <span dir='ltr'>`config`</span> توی همین پوشه بساز». نقطه (<span dir='ltr'>`.`</span>) = «همین‌جا». </span>|
| <span dir='ltr'>`python manage.py startapp accounts`</span> |<span dir='rtl'> «یه اپ جدید به اسم <span dir='ltr'>`accounts`</span> بساز». <span dir='ltr'>`accounts`</span> = «حساب‌ها» = اپ نقش‌ها و دسترسی. </span>|
| <span dir='ltr'>`python manage.py startapp lms`</span> |<span dir='rtl'> «یه اپ جدید به اسم <span dir='ltr'>`lms`</span> بساز». </span>|

</div>

### قدم ۳: ساخت پوشه‌های اضافی

```powershell
mkdir lms\services
mkdir lms\management
mkdir lms\management\commands
mkdir lms\templates\lms
mkdir lms\templates\registration
mkdir lms\static\lms\css
type nul > lms\services\__init__.py
type nul > lms\management\__init__.py
type nul > lms\management\commands\__init__.py
type nul > lms\urls.py
type nul > lms\views.py
type nul > lms\tasks.py
type nul > lms\signals.py
type nul > lms\forms.py
type nul > accounts\decorators.py
```

<div align='center' dir='rtl'>

| دستور | تشریح |
|-------|-------|
| <span dir='ltr'>`mkdir lms\services`</span> |<span dir='rtl'> «پوشه‌ی سرویس‌ها». منطق خالص <span dir='ltr'>Redis</span>. </span>|
| <span dir='ltr'>`mkdir lms\management`</span> |<span dir='rtl'> «پوشه‌ی مدیریت». برای دستورات خط فرمان. </span>|
| <span dir='ltr'>`mkdir lms\management\commands`</span> |<span dir='rtl'> «زیرپوشه‌ی <span dir='ltr'>commands</span>». هر فایل داخلش یه دستور خط فرمانه. </span>|
| <span dir='ltr'>`mkdir lms\templates\lms`</span> |<span dir='rtl'> «پوشه‌ی قالب‌ها». داخل خود اپ. </span>|
| <span dir='ltr'>`mkdir lms\templates\registration`</span> |<span dir='rtl'> «پوشه‌ی <span dir='ltr'>registration</span>». <span dir='ltr'>Django</span> **خودش** اینجا رو برای فرم لاگین پیش‌فرض نگاه می‌کنه. </span>|
| <span dir='ltr'>`mkdir lms\static\lms\css`</span> |<span dir='rtl'> «پوشه‌ی <span dir='ltr'>CSS</span>». </span>|
| <span dir='ltr'>`type nul > ...\__init__.py`</span> |<span dir='rtl'> «فایل خالی بساز». <span dir='ltr'>`type nul`</span> = «محتوای خالی»، <span dir='ltr'>`>`</span> = «بنویس توی فایل». پایتون نیاز داره هر پوشه یه <span dir='ltr'>`__init__.py`</span> داشته باشه تا «پکیج» شناخته بشه. </span>|
| <span dir='ltr'>`type nul > lms\urls.py`</span> |<span dir='rtl'> «فایل <span dir='ltr'>`urls.py`</span> خالی بساز». </span>|

</div>

---

## 💻 بخش ۴: کدها، خط‌به‌خط

### 🔹 فایل ۱: `requirements.txt`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** لیست پکیج‌هایی که پروژه لازم داره. با <span dir='ltr'>`pip install -r requirements.txt`</span> همه نصب می‌شن.</span> <br>
<span dir='rtl'>**🎯 هدف هر پکیج:**</span> <br>
<span dir='rtl'>• <span dir='ltr'>`Django`</span> — فریم‌ورک وب (ابزارهای ساخت سایت).</span> <br>
<span dir='rtl'>• <span dir='ltr'>`celery`</span> — کتابخونه‌ی صف تسک (کار پس‌زمینه).</span> <br>
<span dir='rtl'>• <span dir='ltr'>`redis`</span> — کلاینت <span dir='ltr'>Redis</span> (واسط پایتون به <span dir='ltr'>Redis</span>).</span> <br>
<span dir='rtl'>• <span dir='ltr'>`packaging`</span> — کتابخونه‌ی مقایسه‌ی نسخه‌ها (<span dir='ltr'>Celery</span> لازم داره).</span> <br>

</div>

```text
Django>=5.2.8,<5.3
celery==5.4.0
redis>=6.1.0
packaging==24.2
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`Django>=5.2.8,<5.3`</span> |<span dir='rtl'> <span dir='rtl'>• `Django` = اسم فریم‌ورک.</span><br> <span dir='rtl'>• <span dir='ltr'>`>=`</span> = «بزرگ‌تر یا مساوی».</span><br> <span dir='rtl'>• `5.2.8` = حداقل نسخه.</span><br> <span dir='rtl'>• `,` = «و».</span><br> <span dir='rtl'>• <span dir='ltr'>`<5.3`</span> = «کمتر از ۵.۳».</span><br> <span dir='rtl'>• **چرا بازه؟** چون ۵.۲.۸ با <span dir='ltr'>Python 3.14</span> سازگاره، ولی ۵.۳ ممکنه رفتارش عوض بشه.</span> </span>|
| <span dir='ltr'>`celery==5.4.0`</span> |<span dir='rtl'> <span dir='rtl'>• `celery` = کتابخونه‌ی صف تسک.</span><br> <span dir='rtl'>• `==` = «دقیقاً برابر».</span><br> <span dir='rtl'>• `5.4.0` = شماره نسخه.</span> </span>|
| <span dir='ltr'>`redis>=6.1.0`</span> |<span dir='rtl'> <span dir='rtl'>• `redis` = کلاینت <span dir='ltr'>Redis</span>.</span><br> <span dir='rtl'>• <span dir='ltr'>`>=`</span> = «این یا بالاتر».</span><br> <span dir='rtl'>• **چرا؟** <span dir='ltr'>Celery</span> از طریق <span dir='ltr'>`kombu`</span> به <span dir='ltr'>Redis</span> نسخه ۶.۱.۰ یا بالاتر نیاز داره.</span> </span>|
| <span dir='ltr'>`packaging==24.2`</span> |<span dir='rtl'> <span dir='rtl'>• `packaging` = کتابخونه‌ی کوچیک که <span dir='ltr'>Celery</span> برای مقایسه‌ی نسخه‌ها استفاده می‌کنه.</span> </span>|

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
| <span dir='ltr'>`from .celery import app as celery_app`</span> |<span dir='rtl'> <span dir='rtl'>• `from .celery` = «از فایل `celery.py` همین پوشه». نقطه (`.`) = «همین پوشه».</span><br> <span dir='rtl'>• `import app` = «شیء `app` رو وارد کن».</span><br> <span dir='rtl'>• `as celery_app` = «با اسم جدید `celery_app` صداش کن». `as` = «به‌عنوان».</span> </span>|
| <span dir='ltr'>`__all__ = ("celery_app",)`</span> |<span dir='rtl'> <span dir='rtl'>• <span dir='ltr'>`__all__`</span> = «همه» (یه متغیر استاندارد پایتون با دو زیرخط قبل و بعد).</span><br> <span dir='rtl'>• <span dir='ltr'>`= (...)`</span> = «برابر یه تاپل».</span><br> <span dir='rtl'>• <span dir='ltr'>`("celery_app",)`</span> = «تاپل تک‌عضوی».</span><br> <span dir='rtl'>• **کاما حیاتیه!** بدون کاما، پایتون فکر می‌کنه فقط پرانتزه.</span><br> <span dir='rtl'>• **چی کار می‌کنه؟** می‌گه «وقتی کسی <span dir='ltr'>`import *`</span> کرد، فقط `celery_app` رو بیار».</span> </span>|

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>**چرا اینجا؟** <span dir='ltr'>Django</span> وقتی بالا میاد، **قبل از هر چیز** فایل <span dir='ltr'>`__init__.py`</span> پوشه‌ی <span dir='ltr'>`config`</span> رو اجرا می‌کنه. ما از این فرصت استفاده می‌کنیم تا <span dir='ltr'>Celery</span> رو روشن کنیم.</span> <br>

</div>

---

### 🔹 فایل ۳: `config/celery.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** **مغز <span dir='ltr'>Celery</span>**. قبل از هر کاری، <span dir='ltr'>Celery</span> باید بدونه تنظیماتش کجاست، تسک‌هاش کجان، چطور به <span dir='ltr'>Redis</span> وصل بشه.</span> <br>

</div>

```python
"""Celery app for the LMS Email Scheduler."""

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
| <span dir='ltr'>`"""Celery app for..."""`</span> |<span dir='rtl'> <span dir='rtl'>• Docstring. متن توضیحی که پایتون نادیده می‌گیره ولی برای مستندسازی خوبه.</span> </span>|
| <span dir='ltr'>`import os`</span> |<span dir='rtl'> <span dir='rtl'>• `import` = «وارد کن».</span><br> <span dir='rtl'>• <span dir='ltr'>`os`</span> = Operating System = «سیستم‌عامل».</span><br> <span dir='rtl'>• **هدف:** دسترسی به **متغیرهای محیطی** سیستم‌عامل. متغیر محیطی = «یه یادداشت که همه‌ی برنامه‌ها می‌تونن بخوننش».</span> </span>|
| <span dir='ltr'>`from celery import Celery`</span> |<span dir='rtl'> <span dir='rtl'>• `from` = «از». `celery` = اسم پکیج.</span><br> <span dir='rtl'>• `import` = «وارد کن». `Celery` = اسم یه **کلاس**. کلاس = «یه قالب یا نقشه که ازش نمونه می‌سازیم».</span><br> <span dir='rtl'>• **هدف:** فقط کلاس `Celery` رو وارد می‌کنه (نه همه‌چیز رو).</span> </span>|
| <span dir='ltr'>`os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")`</span> |<span dir='rtl'> <span dir='rtl'>• `os.environ` = «متغیرهای محیطی سیستم‌عامل». یه دیکشنری (کشو) که کلید-مقدار نگه می‌داره.</span><br> <span dir='rtl'>• <span dir='ltr'>`.setdefault(...)`</span> = «تنظیم کن، ولی اگه از قبل بود، دست نزن». `set` = «بذار»، `default` = «پیش‌فرض».</span><br> <span dir='rtl'>• <span dir='ltr'>`"DJANGO_SETTINGS_MODULE"`</span> = اسم کلید. یعنی «ماژول تنظیمات جنگو».</span><br> <span dir='rtl'>• <span dir='ltr'>`"config.settings"`</span> = مقدار. یعنی «فایل `config/settings.py`».</span><br> <span dir='rtl'>• **چرا حیاتیه؟** `Celery` **قبل از** `Django` بالا میاد. `Django` هنوز نیست که بهش بگه تنظیمات کجاست.</span> </span>|
| <span dir='ltr'>`app = Celery("config")`</span> |<span dir='rtl'> <span dir='rtl'>• `app` = اسم متغیری که می‌خوایم بسازیم.</span><br> <span dir='rtl'>• <span dir='ltr'>`Celery("config")`</span> = «از کلاس `Celery` یه نمونه بساز، اسمش رو <span dir='ltr'>`"config"`</span> بذار».</span> </span>|
| <span dir='ltr'>`app.config_from_object("django.conf:settings", namespace="CELERY")`</span> |<span dir='rtl'> <span dir='rtl'>• <span dir='ltr'>`app.config_from_object(...)`</span> = «تنظیماتت رو از این منبع بخون».</span><br> <span dir='rtl'>• <span dir='ltr'>`"django.conf:settings"`</span> = «از فایل `settings.py` جنگو».</span><br> <span dir='rtl'>• <span dir='ltr'>`namespace="CELERY"`</span> = «فقط کلیدهایی که با <span dir='ltr'>`CELERY_`</span> شروع می‌شن».</span><br> <span dir='rtl'>• **چرا فقط <span dir='ltr'>`CELERY_`</span>؟** چون `settings.py` کلی تنظیمات دیگه داره (`SECRET_KEY`, `DEBUG`). ما نمی‌خوایم `Celery` همه‌شون رو بخونه.</span> </span>|
| <span dir='ltr'>`app.autodiscover_tasks()`</span> |<span dir='rtl'> <span dir='rtl'>• «خودت برو تسک‌ها رو پیدا کن». `Celery` می‌ره توی همه‌ی اپ‌های نصب‌شده، دنبال فایل `tasks.py` می‌گرده.</span><br> <span dir='rtl'>• **بدون این خط:** `Celery` تسک‌ها رو نمی‌شناسه. `Worker` نمی‌تونه اجراشون کنه.</span> </span>|
| <span dir='ltr'>`app.conf.broker_connection_retry_on_startup = True`</span> |<span dir='rtl'> <span dir='rtl'>• `app.conf` = «تنظیمات `Celery`».</span><br> <span dir='rtl'>• `broker_connection_retry_on_startup` = «تلاش مجدد برای اتصال به `Broker` هنگام شروع».</span><br> <span dir='rtl'>• <span dir='ltr'>`= True`</span> = «فعال کن».</span><br> <span dir='rtl'>• **چی کار می‌کنه؟** اگه `Worker` در شروع نتونست به `Redis` وصل بشه، به جای کرش، دوباره تلاش می‌کنه.</span> </span>|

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

<span dir='rtl'>**🎯 هدف فایل:** تنظیمات کل پروژه. <span dir='ltr'>Django</span> و <span dir='ltr'>Celery</span> از اینجا می‌خونن. بخش‌های اصلی: تنظیمات پایه‌ی <span dir='ltr'>Django</span>، اپ‌ها، دیتابیس، <span dir='ltr'>Email</span>، <span dir='ltr'>Celery</span>، صف‌ها، <span dir='ltr'>Routing</span>، <span dir='ltr'>Beat</span>، <span dir='ltr'>Rate Limit</span>.</span> <br>

</div>

```python
"""Django settings for LMS Email Scheduler."""

from pathlib import Path

from kombu import Queue

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = "django-insecure-lms-email-scheduler-dev-key"
DEBUG = True
ALLOWED_HOSTS = ["127.0.0.1", "localhost"]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "accounts",
    "lms",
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

EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
DEFAULT_FROM_EMAIL = "noreply@lms.local"

CELERY_BROKER_URL = "redis://localhost:6379/0"
CELERY_RESULT_BACKEND = "redis://localhost:6379/1"
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = TIME_ZONE
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True

CELERY_TASK_QUEUES = (
    Queue("scheduling"),
    Queue("emailing"),
    Queue("default"),
)
CELERY_TASK_DEFAULT_QUEUE = "default"

CELERY_TASK_ROUTES = {
    "lms.tasks.dispatch_due_reminders": {"queue": "scheduling"},
    "lms.tasks.dispatch_reminder": {"queue": "scheduling"},
    "lms.tasks.send_email_to_student": {"queue": "emailing"},
    "lms.tasks.finalize_reminder": {"queue": "emailing"},
}

CELERY_WORKER_PREFETCH_MULTIPLIER = 1
CELERY_TASK_TRACK_STARTED = True
CELERY_TASK_ACKS_LATE = True
CELERY_RESULT_EXPIRES = 3600

CELERY_BEAT_SCHEDULE = {
    "dispatch-due-reminders-every-minute": {
        "task": "lms.tasks.dispatch_due_reminders",
        "schedule": 60.0,
    },
}

LMS_EMAIL_RATE_LIMIT_PER_SEC = 5
LMS_EMAIL_RATE_BUCKET_SIZE = 5
LMS_LOCK_TTL = 60
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from pathlib import Path`</span> |<span dir='rtl'> <span dir='rtl'>• `pathlib` = کتابخونه‌ی کار با مسیرها. `Path` = جایگزین مدرن پایتون برای مسیرها.</span> </span>|
| <span dir='ltr'>`from kombu import Queue`</span> |<span dir='rtl'> <span dir='rtl'>• `kombu` = کتابخونه‌ی زیرمجموعه‌ی `Celery` که صف‌ها رو مدیریت می‌کنه. `Queue` = کلاس صف.</span> </span>|
| <span dir='ltr'>`BASE_DIR = Path(__file__).resolve().parent.parent`</span> |<span dir='rtl'> <span dir='rtl'>• **«پوشه‌ی ریشه‌ی پروژه»**. <span dir='ltr'>`__file__`</span> = «این فایل تنظیمات». <span dir='ltr'>`.resolve()`</span> = «مسیر کامل». <span dir='ltr'>`.parent.parent`</span> = «دو پله برو بالا» (از <span dir='ltr'>`config/settings.py`</span> ← <span dir='ltr'>`config/`</span> ← ریشه).</span> </span>|
| <span dir='ltr'>`SECRET_KEY = "..."`</span> |<span dir='rtl'> <span dir='rtl'>• «کلید امنیتی». برای امضای `session` و `CSRF`. در `production` باید راز باشه.</span> </span>|
| <span dir='ltr'>`DEBUG = True`</span> |<span dir='rtl'> <span dir='rtl'>• «حالت توسعه». اگه `True`، خطاها با جزئیات نشون داده می‌شن. در `production` باید `False`.</span> </span>|
| <span dir='ltr'>`ALLOWED_HOSTS = ["127.0.0.1", "localhost"]`</span> |<span dir='rtl'> <span dir='rtl'>• «هاست‌های مجاز». یعنی از این آدرس‌ها می‌شه به سایت وصل شد.</span> </span>|
| <span dir='ltr'>`INSTALLED_APPS = [...]`</span> |<span dir='rtl'> <span dir='rtl'>• «اپ‌های نصب‌شده». لیستی از همه‌ی اپ‌هایی که `Django` باید بشناسه.</span><br> <span dir='rtl'>• `django.contrib.admin` = «پنل مدیریت».</span><br> <span dir='rtl'>• `django.contrib.auth` = «احراز هویت» (کاربر، لاگین، پسورد).</span><br> <span dir='rtl'>• `django.contrib.contenttypes` = «نوع محتوا» (پایه‌ی مدل‌ها).</span><br> <span dir='rtl'>• `django.contrib.sessions` = «نشست‌ها» (`session`).</span><br> <span dir='rtl'>• `django.contrib.messages` = «پیام‌ها» (پیام‌های `flash`).</span><br> <span dir='rtl'>• `django.contrib.staticfiles` = «فایل‌های `static`» (`CSS`, `JS`, عکس).</span><br> <span dir='rtl'>• `accounts` = «اپ خودمون» (نقش‌ها).</span><br> <span dir='rtl'>• `lms` = «اپ خودمون» (دوره، درس، یادآور).</span><br> <span dir='rtl'>• **بدون `accounts` و <span dir='ltr'>`lms`</span>:** `Django` اپ ما رو نمی‌شناسه، مدل‌ها ساخته نمی‌شن.</span> </span>|
| <span dir='ltr'>`MIDDLEWARE = [...]`</span> |<span dir='rtl'> <span dir='rtl'>• «میان‌افزارها». لایه‌های بین `request` و `response`. هر `middleware` یه کار خاص می‌کنه (<span dir='ltr'>`session`</span>، <span dir='ltr'>`CSRF`</span>، <span dir='ltr'>`auth`</span>، ...).</span> </span>|
| <span dir='ltr'>`ROOT_URLCONF = "config.urls"`</span> |<span dir='rtl'> <span dir='rtl'>• «فایل اصلی `URL`ها».</span> </span>|
| <span dir='ltr'>`TEMPLATES = [...]`</span> |<span dir='rtl'> <span dir='rtl'>• «تنظیمات قالب‌های `HTML`». <span dir='ltr'>`APP_DIRS: True`</span> = «توی پوشه‌ی `templates` هر اپ بگرد».</span> </span>|
| <span dir='ltr'>`WSGI_APPLICATION = "config.wsgi.application"`</span> |<span dir='rtl'> <span dir='rtl'>• «نقطه‌ی ورود `WSGI`» (واسط سرور).</span> </span>|
| <span dir='ltr'>`DATABASES = {...}`</span> |<span dir='rtl'> <span dir='rtl'>• «تنظیمات دیتابیس». `sqlite3` = «دیتابیس فایل». `db.sqlite3` = «اسم فایل». `sqlite` برای `dev` خوبه، <span dir='ltr'>`production`</span> ← <span dir='ltr'>`PostgreSQL`</span>.</span> </span>|
| <span dir='ltr'>`AUTH_PASSWORD_VALIDATORS = [...]`</span> |<span dir='rtl'> <span dir='rtl'>• «اعتبارسنج‌های پسورد». چهار قانون: شبیه نبودن به `username`، حداقل طول، نه پسورد رایج، نه فقط عدد.</span> </span>|
| <span dir='ltr'>`LANGUAGE_CODE = "en-us"`</span> |<span dir='rtl'> <span dir='rtl'>• «زبان پیش‌فرض».</span> </span>|
| <span dir='ltr'>`TIME_ZONE = "Asia/Tehran"`</span> |<span dir='rtl'> <span dir='rtl'>• «منطقه‌ی زمانی».</span> </span>|
| <span dir='ltr'>`USE_I18N = True`</span> |<span dir='rtl'> <span dir='rtl'>• «پشتیبانی چندزبانه».</span> </span>|
| <span dir='ltr'>`USE_TZ = True`</span> |<span dir='rtl'> <span dir='rtl'>• «ذخیره‌ی زمان با `timezone`».</span> </span>|
| <span dir='ltr'>`STATIC_URL = "static/"`</span> |<span dir='rtl'> <span dir='rtl'>• «آدرس `URL` برای فایل‌های `static`».</span> </span>|
| <span dir='ltr'>`STATIC_ROOT = BASE_DIR / "staticfiles"`</span> |<span dir='rtl'> <span dir='rtl'>• «مسیر جمع‌آوری `static` در `production`».</span> </span>|
| <span dir='ltr'>`DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"`</span> |<span dir='rtl'> <span dir='rtl'>• «نوع پیش‌فرض کلید اصلی». `BigAutoField` = «عدد صحیح بزرگ، خودکار».</span> </span>|
| <span dir='ltr'>`LOGIN_URL = "/accounts/login/"`</span> |<span dir='rtl'> <span dir='rtl'>• «`URL` صفحه‌ی لاگین». <span dir='ltr'>`@login_required`</span> کاربر رو به این می‌فرسته.</span> </span>|
| <span dir='ltr'>`LOGIN_REDIRECT_URL = "/"`</span> |<span dir='rtl'> <span dir='rtl'>• «بعد از لاگین، کجا بره». <span dir='ltr'>`/`</span> = داشبورد.</span> </span>|
| <span dir='ltr'>`LOGOUT_REDIRECT_URL = "/accounts/login/"`</span> |<span dir='rtl'> <span dir='rtl'>• «بعد از `logout`، کجا بره».</span> </span>|
| <span dir='ltr'>`EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"`</span> |<span dir='rtl'> <span dir='rtl'>• «ایمیل‌ها رو به‌جای فرستادن واقعی، توی ترمینال `Worker` چاپ کن». برای <span dir='ltr'>`dev`</span>. <span dir='ltr'>`production`</span> ← <span dir='ltr'>`SMTP`</span>.</span> </span>|
| <span dir='ltr'>`DEFAULT_FROM_EMAIL = "noreply@lms.local"`</span> |<span dir='rtl'> <span dir='rtl'>• «آدرس پیش‌فرض فرستنده». وقتی `from_email=None` باشه، از این می‌خونه.</span> </span>|
| <span dir='ltr'>`CELERY_BROKER_URL = "redis://localhost:6379/0"`</span> |<span dir='rtl'> <span dir='rtl'>• «آدرس `Broker`». <span dir='ltr'>`redis://`</span> = پروتکل، `localhost` = همین کامپیوتر، `6379` = پورت، <span dir='ltr'>`/0`</span> = دیتابیس ۰.</span> </span>|
| <span dir='ltr'>`CELERY_RESULT_BACKEND = "redis://localhost:6379/1"`</span> |<span dir='rtl'> <span dir='rtl'>• «آدرس `Result Backend`». <span dir='ltr'>`/1`</span> = دیتابیس ۱ (جدا از صف).</span> </span>|
| <span dir='ltr'>`CELERY_ACCEPT_CONTENT = ["json"]`</span> |<span dir='rtl'> <span dir='rtl'>• «فقط `JSON` قبول کن». `JSON` یه فرمت متنی امنه.</span> </span>|
| <span dir='ltr'>`CELERY_TASK_SERIALIZER = "json"`</span> |<span dir='rtl'> <span dir='rtl'>• «تسک‌ها با `JSON` بسته‌بندی بشن».</span> </span>|
| <span dir='ltr'>`CELERY_RESULT_SERIALIZER = "json"`</span> |<span dir='rtl'> <span dir='rtl'>• «نتایج با `JSON` ذخیره بشن».</span> </span>|
| <span dir='ltr'>`CELERY_TIMEZONE = TIME_ZONE`</span> |<span dir='rtl'> <span dir='rtl'>• «همون منطقه‌ی زمانی `Django`» = «<span dir='ltr'>`Asia/Tehran`</span>».</span> </span>|
| <span dir='ltr'>`CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True`</span> |<span dir='rtl'> <span dir='rtl'>• «اگه در شروع به `Broker` وصل نشد، دوباره تلاش کن».</span> </span>|
| <span dir='ltr'>`CELERY_TASK_QUEUES = (...)`</span> |<span dir='rtl'> <span dir='rtl'>• «لیست صف‌ها». پرانتز + کاما = «تاپل».</span> </span>|
| <span dir='ltr'>`Queue("scheduling"),`</span> |<span dir='rtl'> <span dir='rtl'>• «صف زمان‌بندی». برای تسک‌های سبک (فقط چک `DB`).</span> </span>|
| <span dir='ltr'>`Queue("emailing"),`</span> |<span dir='rtl'> <span dir='rtl'>• «صف ارسال ایمیل». برای تسک‌های `I/O-bound` (منتظر `SMTP`).</span> </span>|
| <span dir='ltr'>`Queue("default"),`</span> |<span dir='rtl'> <span dir='rtl'>• «صف پیش‌فرض».</span> </span>|
| <span dir='ltr'>`CELERY_TASK_DEFAULT_QUEUE = "default"`</span> |<span dir='rtl'> <span dir='rtl'>• «اگه تسکی صف مشخص نکرد، به `default` بفرست».</span> </span>|
| <span dir='ltr'>`CELERY_TASK_ROUTES = {...}`</span> |<span dir='rtl'> <span dir='rtl'>• **«مسیریابی»**. دیکشنری: کلید = اسم تسک، مقدار = <span dir='ltr'>`{"queue": "..."}`</span>.</span> </span>|
| <span dir='ltr'>`"lms.tasks.dispatch_due_reminders": {"queue": "scheduling"}`</span> |<span dir='rtl'> <span dir='rtl'>• «تسک `dispatch_due_reminders` به صف `scheduling`».</span> </span>|
| <span dir='ltr'>`"lms.tasks.dispatch_reminder": {"queue": "scheduling"}`</span> |<span dir='rtl'> <span dir='rtl'>• «تسک `dispatch_reminder` به صف `scheduling`».</span> </span>|
| <span dir='ltr'>`"lms.tasks.send_email_to_student": {"queue": "emailing"}`</span> |<span dir='rtl'> <span dir='rtl'>• «تسک `send_email_to_student` به صف `emailing`».</span> </span>|
| <span dir='ltr'>`"lms.tasks.finalize_reminder": {"queue": "emailing"}`</span> |<span dir='rtl'> <span dir='rtl'>• «تسک `finalize_reminder` به صف `emailing`».</span> </span>|
| <span dir='ltr'>`CELERY_WORKER_PREFETCH_MULTIPLIER = 1`</span> |<span dir='rtl'> <span dir='rtl'>• «هر `Worker` فقط یه تسک در لحظه برداره». جلوگیری از گم شدن تسک در صورت کرش.</span> </span>|
| <span dir='ltr'>`CELERY_TASK_TRACK_STARTED = True`</span> |<span dir='rtl'> <span dir='rtl'>• «وضعیت `STARTED` (در حال اجرا) رو هم ثبت کن».</span> </span>|
| <span dir='ltr'>`CELERY_TASK_ACKS_LATE = True`</span> |<span dir='rtl'> <span dir='rtl'>• **«تأیید تسک بعد از اجرا»**. اگه `Worker` کرش کنه، تسک به صف برمی‌گرده و دوباره اجرا می‌شه.</span> </span>|
| <span dir='ltr'>`CELERY_RESULT_EXPIRES = 3600`</span> |<span dir='rtl'> <span dir='rtl'>• «نتایج بعد از ۱ ساعت (۳۶۰۰ ثانیه) پاک بشن».</span> </span>|
| <span dir='ltr'>`CELERY_BEAT_SCHEDULE = {...}`</span> |<span dir='rtl'> <span dir='rtl'>• «برنامه‌ی `Beat`». دیکشنری: کلید = اسم، مقدار = تنظیمات.</span> </span>|
| <span dir='ltr'>`"dispatch-due-reminders-every-minute": {...}`</span> |<span dir='rtl'> <span dir='rtl'>• «اسم این تسک زمان‌بندی‌شده».</span> </span>|
| <span dir='ltr'>`"task": "lms.tasks.dispatch_due_reminders"`</span> |<span dir='rtl'> <span dir='rtl'>• «تسکی که هر بار اجرا بشه».</span> </span>|
| <span dir='ltr'>`"schedule": 60.0`</span> |<span dir='rtl'> <span dir='rtl'>• «هر ۶۰ ثانیه = ۱ دقیقه».</span> </span>|
| <span dir='ltr'>`LMS_EMAIL_RATE_LIMIT_PER_SEC = 5`</span> |<span dir='rtl'> <span dir='rtl'>• «۵ ایمیل در ثانیه».</span> </span>|
| <span dir='ltr'>`LMS_EMAIL_RATE_BUCKET_SIZE = 5`</span> |<span dir='rtl'> <span dir='rtl'>• «ظرفیت سطل: ۵ توکن» (می‌تونه ۵ ایمیل پشت سر هم بفرسته، بعد صبر کنه).</span> </span>|
| <span dir='ltr'>`LMS_LOCK_TTL = 60`</span> |<span dir='rtl'> <span dir='rtl'>• «قفل هر یادآور ۶۰ ثانیه».</span> </span>|

</div>

<div align='right' dir='rtl'>

> 🔍 **مفهوم: Task Routing (مسیریابی تسک)**
>
> <span dir='rtl'>**Routing** = «هر تسک به کدوم صف بره».</span> <br>
>
> <span dir='rtl'>**مثال روزمره:** توی یه رستوران، سفارش «پیتزا» به آشپزخانه‌ی پیتزا می‌ره، «نوشیدنی» به بار، «دسر» به بخش دسر. **هر نوع سفارش، صف خودش رو داره.**</span> <br>
>
> <span dir='rtl'>**توی این پروژه:** `scheduling` (سبک) و `emailing` (سنگین) جدا. **چرا؟** چون تسک‌های سبک نباید پشت تسک‌های سنگین گیر کنن.</span> <br>

> 🔍 **مفهوم: `acks_late`**
>
> <span dir='rtl'>**`acks_late=True`** = «تسک رو بعد از اجرا تأیید کن، نه قبلش».</span> <br>
>
> <span dir='rtl'>**مثال روزمره:** پستچی نامه رو **بعد از تحویل** علامت «تحویل شد» می‌زنه، نه قبلش. اگه وسط راه گم شد، نامه دوباره فرستاده می‌شه.</span> <br>
>
> <span dir='rtl'>**چرا مهمه؟** اگه `Worker` وسط اجرا کرش کنه، تسک به صف برمی‌گرده و **دوباره اجرا می‌شه**.</span> <br>

> 🔍 **مفهوم: Beat (زمان‌بند)**
>
> <span dir='rtl'>**Beat** = «زمان‌بند». مثل ساعت زنگ‌دار که هر ۶۰ ثانیه یه تسک رو صدا می‌زنه.</span> <br>
>
> <span dir='rtl'>**مثال روزمره:** «هر روز صبح ساعت ۷ بیدارم کن».</span> <br>

</div>

---

### 🔹 فایل ۵: `config/urls.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** نقشه‌ی `URL`های اصلی پروژه. می‌گه هر `URL` به کدوم ویو بره.</span> <br>

</div>

```python
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("django.contrib.auth.urls")),
    path("", include("lms.urls")),
]
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from django.contrib import admin`</span> |<span dir='rtl'> <span dir='rtl'>• `admin` = «پنل مدیریت `Django`».</span> </span>|
| <span dir='ltr'>`from django.urls import include, path`</span> |<span dir='rtl'> <span dir='rtl'>• `path` = «تعریف مسیر». تابعی که یه `URL` رو به یه ویو وصل می‌کنه.</span><br> <span dir='rtl'>• `include` = «وارد کردن `URL`های اپ دیگه».</span> </span>|
| <span dir='ltr'>`urlpatterns = [`</span> |<span dir='rtl'> <span dir='rtl'>• «لیست الگوهای `URL`».</span> </span>|
| <span dir='ltr'>`path("admin/", admin.site.urls),`</span> |<span dir='rtl'> <span dir='rtl'>• «<span dir='ltr'>`/admin/`</span> ← پنل ادمین».</span> </span>|
| <span dir='ltr'>`path("accounts/", include("django.contrib.auth.urls")),`</span> |<span dir='rtl'> <span dir='rtl'>• **«`URL`های آماده‌ی `auth`»**. <span dir='ltr'>`Django`</span> **خودش** این `URL`ها رو می‌سازه: <span dir='ltr'>`/accounts/login/`</span>, <span dir='ltr'>`/accounts/logout/`</span>, <span dir='ltr'>`/accounts/password_change/`</span> و... **بدون نوشتن حتی یه خط ویو!**</span> </span>|
| <span dir='ltr'>`path("", include("lms.urls")),`</span> |<span dir='rtl'> <span dir='rtl'>• «بقیه‌ی `URL`ها ← از <span dir='ltr'>`lms/urls.py`</span>». <span dir='ltr'>`""`</span> = «از ریشه».</span> </span>|
| <span dir='ltr'>`]`</span> |<span dir='rtl'> <span dir='rtl'>• «بستن لیست».</span> </span>|

</div>

---

### 🔹 فایل ۶: `accounts/models.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** اضافه کردن **نقش (role)** به کاربر `Django`. کاربر آماده‌ی `Django` نقش نداره. ما با `UserProfile` بهش نقش می‌دیم. **این فایل ستون فقرات سیستم نقش‌محوره.**</span> <br>
<span dir='rtl'>**🎯 هدف کلاس `UserProfile`:** هر کاربر `Django` یه **پروفایل** داره که **نقشش** رو نگه می‌داره. از این نقش برای کنترل دسترسی استفاده می‌کنیم.</span> <br>
<span dir='rtl'>**🎯 هدف `Role(TextChoices)`:** یه **enum** (شمارش) از نقش‌ها. سه نقش: <span dir='ltr'>`admin`</span>, <span dir='ltr'>`teacher`</span>, <span dir='ltr'>`student`</span>. enum = «لیست بسته‌ای از مقادیر ثابت» (مثل چراغ راهنمایی که فقط سه حالت داره).</span> <br>

</div>

```python
"""Role-based user profile."""

from django.contrib.auth.models import User
from django.db import models


class UserProfile(models.Model):
    """Attach a role to every Django user."""

    class Role(models.TextChoices):
        ADMIN = "admin", "Admin"
        TEACHER = "teacher", "Teacher"
        STUDENT = "student", "Student"

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(
        max_length=16, choices=Role.choices, default=Role.STUDENT
    )

    def __str__(self):
        return f"{self.user.username} ({self.role})"
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from django.contrib.auth.models import User`</span> |<span dir='rtl'> <span dir='rtl'>• «مدل `User` آماده‌ی <span dir='ltr'>`Django`</span>». `Django` خودش یه جدول کاربر داره با <span dir='ltr'>`username`</span>, <span dir='ltr'>`password`</span>, <span dir='ltr'>`email`</span>, <span dir='ltr'>`first_name`</span>, <span dir='ltr'>`last_name`</span>.</span> </span>|
| <span dir='ltr'>`from django.db import models`</span> |<span dir='rtl'> <span dir='rtl'>• «ابزار ساخت جدول». `models` = «مدل‌ها» (ابزارهای جدول).</span> </span>|
| <span dir='ltr'>`class UserProfile(models.Model):`</span> |<span dir='rtl'> <span dir='rtl'>• «یه جدول به اسم `UserProfile` بساز». `models.Model` = «این کلاس یه جدول دیتابیسه».</span> </span>|
| <span dir='ltr'>`class Role(models.TextChoices):`</span> |<span dir='rtl'> <span dir='rtl'>• **«enum نقش‌ها»**. <span dir='ltr'>`TextChoices`</span> = «enum متنی». کلاس تو در تو (داخل `UserProfile`).</span> </span>|
| <span dir='ltr'>`ADMIN = "admin", "Admin"`</span> |<span dir='rtl'> <span dir='rtl'>• «مقدار `DB` <span dir='ltr'>`"admin"`</span>، برچسب نمایش <span dir='ltr'>`"Admin"`</span>».</span><br> <span dir='rtl'>• **چرا دو مقدار؟** <span dir='ltr'>`"admin"`</span> (کوچیک) توی دیتابیس ذخیره می‌شه، <span dir='ltr'>`"Admin"`</span> (بزرگ) توی `UI` نشون داده می‌شه.</span> </span>|
| <span dir='ltr'>`TEACHER = "teacher", "Teacher"`</span> |<span dir='rtl'> <span dir='rtl'>• «همون الگو».</span> </span>|
| <span dir='ltr'>`STUDENT = "student", "Student"`</span> |<span dir='rtl'> <span dir='rtl'>• «همون الگو».</span> </span>|
| <span dir='ltr'>`user = models.OneToOneField(User, ...)`</span> |<span dir='rtl'> <span dir='rtl'>• **«هر پروفایل، دقیقاً یک کاربر»**.</span><br> <span dir='rtl'>• `OneToOneField` = «کلید خارجی یک‌به‌یک». اتصال به جدول دیگه ولی هر ردیف فقط یه بار.</span><br> <span dir='rtl'>• `on_delete=models.CASCADE` = «اگه کاربر حذف شد، پروفایلش هم حذف بشه». `CASCADE` = «آبشاری».</span><br> <span dir='rtl'>• <span dir='ltr'>`related_name="profile"`</span> = «از سمت کاربر، با اسم `profile` دسترسی داشته باش». یعنی `user.profile`.</span> </span>|
| <span dir='ltr'>`role = models.CharField(max_length=16, choices=Role.choices, default=Role.STUDENT)`</span> |<span dir='rtl'> <span dir='rtl'>• «نقش».</span><br> <span dir='rtl'>• `CharField` = «ستون متنی».</span><br> <span dir='rtl'>• `max_length=16` = «حداکثر ۱۶ کاراکتر».</span><br> <span dir='rtl'>• `choices=Role.choices` = «فقط مقادیر enum مجازن».</span><br> <span dir='rtl'>• `default=Role.STUDENT` = «پیش‌فرض: دانشجو».</span> </span>|
| <span dir='ltr'>`def __str__(self):`</span> |<span dir='rtl'> <span dir='rtl'>• «تابع نمایش». <span dir='ltr'>`__str__`</span> = اسم خاص (دو زیرخط قبل و بعد). `Django` وقتی می‌خواد این ردیف رو نشون بده، از این تابع استفاده می‌کنه.</span> </span>|
| <span dir='ltr'>`return f"{self.user.username} ({self.role})"`</span> |<span dir='rtl'> <span dir='rtl'>• «f-string». نتیجه: مثلاً <span dir='ltr'>`"student1 (student)"`</span>.</span> </span>|

</div>

<div align='right' dir='rtl'>

> 🔍 **مفهوم: `OneToOneField` (کلید یک‌به‌یک)**
>
> <span dir='rtl'>**OneToOneField** = «اتصال یک‌به‌یک بین دو جدول».</span> <br>
>
> <span dir='rtl'>**مثال روزمره:** هر **پاسپورت** (جدول پاسپورت) متعلق به یه **نفر** (جدول شخص) هست. هر نفر فقط یه پاسپورت داره، هر پاسپورت فقط یه صاحب داره.</span> <br>
>
> <span dir='rtl'>**چرا `OneToOne` و نه `ForeignKey`؟** چون `ForeignKey` اجازه می‌ده چند پروفایل برای یه کاربر بسازیم. `OneToOne` جلوش رو می‌گیره.</span> <br>

> 🔍 **مفهوم: `TextChoices` (enum متنی)**
>
> <span dir='rtl'>**enum** = «لیست بسته‌ای از مقادیر ثابت».</span> <br>
>
> <span dir='rtl'>**مثال روزمره:** چراغ راهنمایی. فقط سه حالت داره: قرمز، زرد، سبز. نمی‌شه حالت چهارم ساخت.</span> <br>
>
> <span dir='rtl'>**چرا خوبه؟** جلوگیری از غلط املایی. اگه فقط `CharField` باشه، ممکنه کاربر `"students"` (با s) یا `"Teacher"` (با T بزرگ) وارد کنه. با enum، فقط مقادیر مجاز قبول می‌شن.</span> <br>

</div>

---

### 🔹 فایل ۷: `accounts/decorators.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** **دکوراتور <span dir='ltr'>`@role_required`</span>** — کنترل دسترسی بر اساس نقش. **این فایل مسئول «چه کسی به چه ویویی دسترسی داره».**</span> <br>
<span dir='rtl'>**🎯 هدف تابع <span dir='ltr'>`role_required(*roles)`</span>:** یه «کارخانه‌ی دکوراتور». وقتی <span dir='ltr'>`@role_required("teacher")`</span> صدا زده می‌شه، یه دکوراتور برمی‌گردونه که فقط مدرس‌ها رو اجازه می‌ده.</span> <br>

</div>

```python
"""Role-based access decorators for custom dashboards."""

from functools import wraps

from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect


def role_required(*roles):
    """Allow access only to users with one of the given roles (superuser bypasses)."""

    def decorator(view_func):
        @wraps(view_func)
        def _wrapped(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect("login")

            if request.user.is_superuser:
                return view_func(request, *args, **kwargs)

            profile = getattr(request.user, "profile", None)
            role = profile.role if profile else None

            if role not in roles:
                raise PermissionDenied

            return view_func(request, *args, **kwargs)

        return _wrapped

    return decorator
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from functools import wraps`</span> |<span dir='rtl'> <span dir='rtl'>• `functools` = کتابخونه‌ی ابزارهای تابعی. `wraps` = دکوراتوری که **اطلاعات تابع اصلی** (<span dir='ltr'>`__name__`</span>, <span dir='ltr'>`__doc__`</span>) رو حفظ می‌کنه. برای دکوراتورها ضروریه.</span> </span>|
| <span dir='ltr'>`from django.core.exceptions import PermissionDenied`</span> |<span dir='rtl'> <span dir='rtl'>• `PermissionDenied` = استثنایی که `Django` به **کد 403** تبدیلش می‌کنه.</span> </span>|
| <span dir='ltr'>`from django.shortcuts import redirect`</span> |<span dir='rtl'> <span dir='rtl'>• `redirect` = تابعی که کاربر رو به `URL` دیگه می‌فرسته.</span> </span>|
| <span dir='ltr'>`def role_required(*roles):`</span> |<span dir='rtl'> <span dir='rtl'>• «تابع کارخانه‌ی دکوراتور». <span dir='ltr'>`*roles`</span> = «هر تعداد نقش». مثلاً <span dir='ltr'>`role_required("teacher")`</span> یا <span dir='ltr'>`role_required("teacher", "admin")`</span>.</span> </span>|
| <span dir='ltr'>`def decorator(view_func):`</span> |<span dir='rtl'> <span dir='rtl'>• «دکوراتور واقعی». `view_func` = «ویویی که می‌خوایم محدود کنیم».</span> </span>|
| <span dir='ltr'>`@wraps(view_func)`</span> |<span dir='rtl'> <span dir='rtl'>• «اطلاعات تابع اصلی رو حفظ کن». بدون این، <span dir='ltr'>`__name__`</span> ویو عوض می‌شه.</span> </span>|
| <span dir='ltr'>`def _wrapped(request, *args, **kwargs):`</span> |<span dir='rtl'> <span dir='rtl'>• «تابع جایگزین». `_` = «داخلی». `request` = «درخواست `HTTP`». <span dir='ltr'>`*args`</span> = «آرگومان‌های اضافی». <span dir='ltr'>`**kwargs`</span> = «پارامترهای کلیدواژه‌ای».</span> </span>|
| <span dir='ltr'>`if not request.user.is_authenticated:`</span> |<span dir='rtl'> <span dir='rtl'>• «اگه کاربر لاگین نکرده...». `is_authenticated` = «آیا لاگین کرده؟».</span> </span>|
| <span dir='ltr'>`return redirect("login")`</span> |<span dir='rtl'> <span dir='rtl'>• «...برو به صفحه‌ی لاگین». <span dir='ltr'>`"login"`</span> = <span dir='ltr'>`name`</span> <span dir='ltr'>`URL`</span> آماده‌ی `Django`.</span> </span>|
| <span dir='ltr'>`if request.user.is_superuser:`</span> |<span dir='rtl'> <span dir='rtl'>• «اگه کاربر سوپریوزر باشه...». `is_superuser` = «آیا ادمین ارشده؟».</span> </span>|
| <span dir='ltr'>`return view_func(request, *args, **kwargs)`</span> |<span dir='rtl'> <span dir='rtl'>• «...ویو رو صدا بزن». سوپریوزر همیشه مجازه.</span> </span>|
| <span dir='ltr'>`profile = getattr(request.user, "profile", None)`</span> |<span dir='rtl'> <span dir='rtl'>• «پروفایل کاربر». `getattr` = «گرفتن صفت با احتیاط» (اگه نبود، `None` بده، خطا نده).</span> </span>|
| <span dir='ltr'>`role = profile.role if profile else None`</span> |<span dir='rtl'> <span dir='rtl'>• «نقش». اگه پروفایل نبود، `None`.</span> </span>|
| <span dir='ltr'>`if role not in roles:`</span> |<span dir='rtl'> <span dir='rtl'>• «اگه نقش توی لیست نبود...». `in` = «عضو».</span> </span>|
| <span dir='ltr'>`raise PermissionDenied`</span> |<span dir='rtl'> <span dir='rtl'>• «...403 بنداز».</span> </span>|
| <span dir='ltr'>`return view_func(request, *args, **kwargs)`</span> |<span dir='rtl'> <span dir='rtl'>• «اگه اجازه داشتی، ویو رو صدا بزن».</span> </span>|
| <span dir='ltr'>`return _wrapped`</span> |<span dir='rtl'> <span dir='rtl'>• «دکوراتور رو برگردون».</span> </span>|
| <span dir='ltr'>`return decorator`</span> |<span dir='rtl'> <span dir='rtl'>• «تابع کارخانه رو برگردون».</span> </span>|

</div>

<div align='right' dir='rtl'>

> 🔍 **مفهوم: دکوراتور (Decorator)**
>
> <span dir='rtl'>**دکوراتور** = «یه تابع که یه تابع دیگه رو می‌گیره و یه تابع جدید برمی‌گردونه».</span> <br>
>
> <span dir='rtl'>**مثال روزمره:** «کادو». یه شیء رو می‌گیری، کادوش می‌کنی، برمی‌گردونی. شکل ظاهری عوض شده ولی محتوا همونه.</span> <br>
>
> <span dir='rtl'>**توی این پروژه:** <span dir='ltr'>`@role_required("teacher")`</span> = «ویو رو کادو کن با چک نقش».</span> <br>
>
> <span dir='rtl'>**معادل بدون دکوراتور:**</span> <br>
>
>
> <div align='left' dir='ltr'>
>
> ```python
> def teacher_dashboard(request):
>     if not user_is_teacher(request.user):
>         raise PermissionDenied
>     ...
> ```
>
> </div>
>
> <span dir='rtl'>دکوراتور تمیزتره و **تکرار کد** رو حذف می‌کنه.</span> <br>

</div>

---

### 🔹 فایل ۸: `accounts/admin.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** ثبت `UserProfile` در **پنل ادمین جنگو** (برای دیباگ). کاربر نهایی از این پنل استفاده نمی‌کنه — از داشبورد شخصی‌سازی‌شده استفاده می‌کنه.</span> <br>

</div>

```python
from django.contrib import admin

from .models import UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "role")
    list_filter = ("role",)
    search_fields = ("user__username",)
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from django.contrib import admin`</span> |<span dir='rtl'> <span dir='rtl'>• «ابزار ادمین».</span> </span>|
| <span dir='ltr'>`from .models import UserProfile`</span> |<span dir='rtl'> <span dir='rtl'>• «مدل `UserProfile` از `models.py` همین پوشه». نقطه (`.`) = «همین پوشه».</span> </span>|
| <span dir='ltr'>`@admin.register(UserProfile)`</span> |<span dir='rtl'> <span dir='rtl'>• **«این کلاس رو به پنل ادمین ثبت کن»**. جایگزین مدرن <span dir='ltr'>`admin.site.register(UserProfile, UserProfileAdmin)`</span>.</span> </span>|
| <span dir='ltr'>`class UserProfileAdmin(admin.ModelAdmin):`</span> |<span dir='rtl'> <span dir='rtl'>• «کلاس تنظیمات ادمین برای `UserProfile`».</span> </span>|
| <span dir='ltr'>`list_display = ("user", "role")`</span> |<span dir='rtl'> <span dir='rtl'>• «ستون‌های جدول توی پنل ادمین».</span> </span>|
| <span dir='ltr'>`list_filter = ("role",)`</span> |<span dir='rtl'> <span dir='rtl'>• «فیلترهای کنار جدول».</span> </span>|
| <span dir='ltr'>`search_fields = ("user__username",)`</span> |<span dir='rtl'> <span dir='rtl'>• «فیلدهای جستجو». <span dir='ltr'>`user__username`</span> = «از FK <span dir='ltr'>`user`</span>، فیلد `username`».</span> </span>|

</div>

---

### 🔹 فایل ۹: `lms/models.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** **قلب داده‌ها**. پنج مدل برای دامنه‌ی `LMS`.</span> <br>
<span dir='rtl'>**🎯 هدف هر مدل:**</span> <br>
<span dir='rtl'>• **`Course`** — دوره. هر دوره یه مدرس داره.</span> <br>
<span dir='rtl'>• **`Enrollment`** — ثبت‌نام دانشجو در دوره. `unique_together` جلوی ثبت‌نام تکراری رو می‌گیره.</span> <br>
<span dir='rtl'>• **`Lesson`** — درس داخل دوره، با `deadline_at` (که یادآورها بهش وابسته‌ان).</span> <br>
<span dir='rtl'>• **`EmailReminder`** — یادآور زمان‌بندی‌شده برای یه درس. **ورودی اصلی `pipeline`**.</span> <br>
<span dir='rtl'>• **`SentEmail`** — رکورد ارسال به هر دانشجو. <span  dir='ltr'>`unique_together(reminder, student)`</span> = **Idempotency در سطح `DB`**.</span> <br>

</div>

```python
"""LMS domain models: courses, enrollments, lessons, reminders."""

from django.contrib.auth.models import User
from django.db import models


class Course(models.Model):
    """A course taught by a teacher."""

    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    description = models.TextField(blank=True)
    instructor = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="courses"
    )
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class Enrollment(models.Model):
    """A student enrolled in a course."""

    student = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="enrollments"
    )
    course = models.ForeignKey(
        Course, on_delete=models.CASCADE, related_name="enrollments"
    )
    enrolled_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("student", "course")

    def __str__(self):
        return f"{self.student.username} → {self.course.title}"


class Lesson(models.Model):
    """A lesson inside a course, with a deadline (used for reminders)."""

    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="lessons")
    title = models.CharField(max_length=200)
    deadline_at = models.DateTimeField()
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ["deadline_at"]

    def __str__(self):
        return f"{self.course.title} — {self.title}"


class EmailReminder(models.Model):
    """A scheduled reminder email for a lesson (one per timing)."""

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        DISPATCHED = "dispatched", "Dispatched"
        FINISHED = "finished", "Finished"
        FAILED = "failed", "Failed"

    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="reminders")
    name = models.CharField(max_length=128)
    send_at = models.DateTimeField()
    subject = models.CharField(max_length=200)
    body_template = models.TextField(
        help_text="Supports: {{student_name}}, {{lesson_title}}, "
                  "{{course_title}}, {{deadline}}"
    )
    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.PENDING
    )
    dispatched_at = models.DateTimeField(null=True, blank=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["send_at"]

    def __str__(self):
        return f"{self.name} ({self.lesson.title})"


class SentEmail(models.Model):
    """Per-student delivery record (idempotent via unique_together)."""

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        SENT = "sent", "Sent"
        FAILED = "failed", "Failed"

    reminder = models.ForeignKey(
        EmailReminder, on_delete=models.CASCADE, related_name="sent_emails"
    )
    student = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="received_emails"
    )
    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.PENDING
    )
    sent_at = models.DateTimeField(null=True, blank=True)
    error = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("reminder", "student")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.reminder_id} → {self.student.username} [{self.status}]"
```

<div align='center' dir='rtl'>

| خط / مدل | تشریح |
|----------|-------|
| <span dir='ltr'>`from django.contrib.auth.models import User`</span> |<span dir='rtl'> <span dir='rtl'>• «مدل `User`».</span> </span>|
| <span dir='ltr'>`from django.db import models`</span> |<span dir='rtl'> <span dir='rtl'>• «ابزار جدول».</span> </span>|
| <span dir='ltr'>**`class Course(models.Model):`**</span> |<span dir='rtl'> <span dir='rtl'>• **«جدول دوره‌ها»**.</span> </span>|
| <span dir='ltr'>`title = models.CharField(max_length=200)`</span> |<span dir='rtl'> <span dir='rtl'>• «عنوان دوره». `CharField` = «ستون متنی». `max_length=200` = «حداکثر ۲۰۰ کاراکتر».</span> </span>|
| <span dir='ltr'>`slug = models.SlugField(max_length=200, unique=True)`</span> |<span dir='rtl'> <span dir='rtl'>• «شناسه‌ی <span dir='ltr'>`URL-friendly`</span>». `SlugField` = «فقط حروف کوچیک، اعداد، خط تیره». `unique=True` = «یکتا» = «هیچ دو دوره‌ای با یه `slug` نباشن».</span> </span>|
| <span dir='ltr'>`description = models.TextField(blank=True)`</span> |<span dir='rtl'> <span dir='rtl'>• «توضیحات». `TextField` = «متن بلند چندخطی». `blank=True` = «می‌تونه خالی باشه».</span> </span>|
| <span dir='ltr'>`instructor = models.ForeignKey(User, on_delete=models.CASCADE, related_name="courses")`</span> |<span dir='rtl'> <span dir='rtl'>• **«مدرس»**. `ForeignKey` = «کلید خارجی» (اتصال به جدول دیگه). `on_delete=CASCADE` = «اگه مدرس حذف شد، دوره‌هاش هم حذف بشن». <span dir='ltr'>`related_name="courses"`</span> = «از سمت مدرس، `user.courses`».</span> </span>|
| <span dir='ltr'>`is_published = models.BooleanField(default=False)`</span> |<span dir='rtl'> <span dir='rtl'>• «منتشرشده؟». `BooleanField` = «درست/غلط». `default=False` = «پیش‌فرض: درفت». مدرس اول درفت می‌سازه، بعد منتشر می‌کنه.</span> </span>|
| <span dir='ltr'>`created_at = models.DateTimeField(auto_now_add=True)`</span> |<span dir='rtl'> <span dir='rtl'>• «زمان ساخت». `auto_now_add=True` = «هنگام ساخت ردیف، زمان الان رو بذار».</span> </span>|
| <span dir='ltr'>`class Meta: ordering = ["-created_at"]`</span> |<span dir='rtl'> <span dir='rtl'>• «جدیدترین اول». `-` = «نزولی».</span> </span>|
| <span dir='ltr'>`def __str__(self): return self.title`</span> |<span dir='rtl'> <span dir='rtl'>• «نمایش: عنوان».</span> </span>|
| <span dir='ltr'>**`class Enrollment(models.Model):`**</span> |<span dir='rtl'> <span dir='rtl'>• **«جدول ثبت‌نام‌ها»**.</span> </span>|
| <span dir='ltr'>`student = models.ForeignKey(User, ...)`</span> |<span dir='rtl'> <span dir='rtl'>• «دانشجو». <span dir='ltr'>`related_name="enrollments"`</span> = «از سمت دانشجو، `user.enrollments`».</span> </span>|
| <span dir='ltr'>`course = models.ForeignKey(Course, ...)`</span> |<span dir='rtl'> <span dir='rtl'>• «دوره». <span dir='ltr'>`related_name="enrollments"`</span> = «از سمت دوره، `course.enrollments`».</span> </span>|
| <span dir='ltr'>`enrolled_at = models.DateTimeField(auto_now_add=True)`</span> |<span dir='rtl'> <span dir='rtl'>• «زمان ثبت‌نام».</span> </span>|
| <span dir='ltr'>`class Meta: unique_together = ("student", "course")`</span> |<span dir='rtl'> <span dir='rtl'>• **«قید یکتایی ترکیبی»**. یعنی «یه دانشجو نتونه دوبار توی یه دوره ثبت‌نام کنه».</span> </span>|
| <span dir='ltr'>`def __str__(self): return f"{self.student.username} → {self.course.title}"`</span> |<span dir='rtl'> <span dir='rtl'>• «نمایش: مثلاً `"student1 → Python Basics"`». `→` = فلش یونیکد.</span> </span>|
| <span dir='ltr'>**`class Lesson(models.Model):`**</span> |<span dir='rtl'> <span dir='rtl'>• **«جدول درس‌ها»**.</span> </span>|
| <span dir='ltr'>`course = models.ForeignKey(Course, ...)`</span> |<span dir='rtl'> <span dir='rtl'>• «دوره‌ای که این درس توشه». <span dir='ltr'>`related_name="lessons"`</span> = «از سمت دوره، `course.lessons`».</span> </span>|
| <span dir='ltr'>`title = models.CharField(max_length=200)`</span> |<span dir='rtl'> <span dir='rtl'>• «عنوان درس».</span> </span>|
| <span dir='ltr'>`deadline_at = models.DateTimeField()`</span> |<span dir='rtl'> <span dir='rtl'>• **«زمان `deadline`»**. <span dir='ltr'>`null=False`</span> ضمنی ← حتماً باید مقدار داشته باشه.</span> </span>|
| <span dir='ltr'>`is_published = models.BooleanField(default=True)`</span> |<span dir='rtl'> <span dir='rtl'>• «منتشرشده؟». `default=True` = «پیش‌فرض: منتشرشده».</span> </span>|
| <span dir='ltr'>`class Meta: ordering = ["deadline_at"]`</span> |<span dir='rtl'> <span dir='rtl'>• «مرتب بر اساس `deadline`».</span> </span>|
| <span dir='ltr'>`def __str__(self): return f"{self.course.title} — {self.title}"`</span> |<span dir='rtl'> <span dir='rtl'>• «نمایش».</span> </span>|
| <span dir='ltr'>**`class EmailReminder(models.Model):`**</span> |<span dir='rtl'> <span dir='rtl'>• **«جدول یادآورها»** — ورودی اصلی `pipeline`.</span> </span>|
| <span dir='ltr'>`class Status(models.TextChoices):`</span> |<span dir='rtl'> <span dir='rtl'>• «enum وضعیت». چهار حالت: <span dir='ltr'>`pending`</span>, <span dir='ltr'>`dispatched`</span>, <span dir='ltr'>`finished`</span>, <span dir='ltr'>`failed`</span>.</span> </span>|
| <span dir='ltr'>`PENDING = "pending", "Pending"`</span> |<span dir='rtl'> <span dir='rtl'>• «در انتظار».</span> </span>|
| <span dir='ltr'>`DISPATCHED = "dispatched", "Dispatched"`</span> |<span dir='rtl'> <span dir='rtl'>• «`dispatch` شده» (به صف فرستاده شده).</span> </span>|
| <span dir='ltr'>`FINISHED = "finished", "Finished"`</span> |<span dir='rtl'> <span dir='rtl'>• «تمام‌شده».</span> </span>|
| <span dir='ltr'>`FAILED = "failed", "Failed"`</span> |<span dir='rtl'> <span dir='rtl'>• «شکست‌خورده».</span> </span>|
| <span dir='ltr'>`lesson = models.ForeignKey(Lesson, ...)`</span> |<span dir='rtl'> <span dir='rtl'>• «درسی که این یادآور براشه». <span dir='ltr'>`related_name="reminders"`</span> = «از سمت درس، `lesson.reminders`».</span> </span>|
| <span dir='ltr'>`name = models.CharField(max_length=128)`</span> |<span dir='rtl'> <span dir='rtl'>• «اسم یادآور» (مثلاً «7 days before»).</span> </span>|
| <span dir='ltr'>`send_at = models.DateTimeField()`</span> |<span dir='rtl'> <span dir='rtl'>• **«زمان ارسال»**. `Beat` این رو با `now` مقایسه می‌کنه.</span> </span>|
| <span dir='ltr'>`subject = models.CharField(max_length=200)`</span> |<span dir='rtl'> <span dir='rtl'>• «موضوع ایمیل».</span> </span>|
| <span dir='ltr'>`body_template = models.TextField(...)`</span> |<span dir='rtl'> <span dir='rtl'>• «قالب متن ایمیل». با <span dir='ltr'>`{{...}}`</span> <span dir='ltr'>`placeholder`</span>. <span dir='ltr'>`help_text`</span> = توضیح توی فرم.</span> </span>|
| <span dir='ltr'>`status = models.CharField(..., default=Status.PENDING)`</span> |<span dir='rtl'> <span dir='rtl'>• «وضعیت». <span dir='ltr'>`default=Status.PENDING`</span> = «پیش‌فرض: در انتظار».</span> </span>|
| <span dir='ltr'>`dispatched_at = models.DateTimeField(null=True, blank=True)`</span> |<span dir='rtl'> <span dir='rtl'>• «زمان `dispatch`». <span dir='ltr'>`null=True`</span> = «توی <span dir='ltr'>`DB`</span> <span dir='ltr'>`NULL`</span> مجازه». `blank=True` = «توی فرم خالی مجازه». اول خالیه.</span> </span>|
| <span dir='ltr'>`finished_at = models.DateTimeField(null=True, blank=True)`</span> |<span dir='rtl'> <span dir='rtl'>• «زمان پایان».</span> </span>|
| <span dir='ltr'>`created_at = models.DateTimeField(auto_now_add=True)`</span> |<span dir='rtl'> <span dir='rtl'>• «زمان ساخت».</span> </span>|
| <span dir='ltr'>`class Meta: ordering = ["send_at"]`</span> |<span dir='rtl'> <span dir='rtl'>• «مرتب بر اساس `send_at`».</span> </span>|
| <span dir='ltr'>`def __str__(self): return f"{self.name} ({self.lesson.title})"`</span> |<span dir='rtl'> <span dir='rtl'>• «نمایش: مثلاً <span dir='ltr'>`"7 days before (Lesson 1: Variables)"`</span>».</span> </span>|
| <span dir='ltr'>**`class SentEmail(models.Model):`**</span> |<span dir='rtl'> <span dir='rtl'>• **«جدول ایمیل‌های ارسال‌شده»**.</span> </span>|
| <span dir='ltr'>`class Status(models.TextChoices):`</span> |<span dir='rtl'> <span dir='rtl'>• «enum وضعیت». <span dir='ltr'>`pending`</span>, <span dir='ltr'>`sent`</span>, <span dir='ltr'>`failed`</span>.</span> </span>|
| <span dir='ltr'>`PENDING = "pending", "Pending"`</span> |<span dir='rtl'> <span dir='rtl'>• «در انتظار».</span> </span>|
| <span dir='ltr'>`SENT = "sent", "Sent"`</span> |<span dir='rtl'> <span dir='rtl'>• «ارسال‌شده».</span> </span>|
| <span dir='ltr'>`FAILED = "failed", "Failed"`</span> |<span dir='rtl'> <span dir='rtl'>• «شکست‌خورده».</span> </span>|
| <span dir='ltr'>`reminder = models.ForeignKey(EmailReminder, ...)`</span> |<span dir='rtl'> <span dir='rtl'>• «یادآور مربوطه». <span dir='ltr'>`related_name="sent_emails"`</span> = «از سمت یادآور، `reminder.sent_emails`».</span> </span>|
| <span dir='ltr'>`student = models.ForeignKey(User, ...)`</span> |<span dir='rtl'> <span dir='rtl'>• «دانشجو». <span dir='ltr'>`related_name="received_emails"`</span> = «از سمت دانشجو، `user.received_emails`».</span> </span>|
| <span dir='ltr'>`status = models.CharField(..., default=Status.PENDING)`</span> |<span dir='rtl'> <span dir='rtl'>• «وضعیت».</span> </span>|
| <span dir='ltr'>`sent_at = models.DateTimeField(null=True, blank=True)`</span> |<span dir='rtl'> <span dir='rtl'>• «زمان ارسال موفق».</span> </span>|
| <span dir='ltr'>`error = models.TextField(blank=True)`</span> |<span dir='rtl'> <span dir='rtl'>• «متن خطا اگه `fail` شد». `blank=True` = «می‌تونه خالی باشه».</span> </span>|
| <span dir='ltr'>`created_at = models.DateTimeField(auto_now_add=True)`</span> |<span dir='rtl'> <span dir='rtl'>• «زمان ساخت».</span> </span>|
| <span dir='ltr'>`class Meta: unique_together = ("reminder", "student")`</span> |<span dir='rtl'> <span dir='rtl'>• **«Idempotency در سطح `DB`»**. یعنی «هر یادآور، برای هر دانشجو، فقط یه `SentEmail`». اگه تسک دوبار اجرا بشه، فقط یه ردیف ساخته می‌شه.</span> </span>|
| <span dir='ltr'>`ordering = ["-created_at"]`</span> |<span dir='rtl'> <span dir='rtl'>• «جدیدترین اول».</span> </span>|
| <span dir='ltr'>`def __str__(self): return f"{self.reminder_id} → {self.student.username} [{self.status}]"`</span> |<span dir='rtl'> <span dir='rtl'>• «نمایش: مثلاً <span dir='ltr'>`"1 → student1 [sent]"`</span>».</span> </span>|

</div>

<div align='right' dir='rtl'>

> 🔍 **مفهوم: Idempotency (تکرارپذیری امن)**
>
> <span dir='rtl'>**Idempotency** = «اگه یه عملیات چند بار اجرا بشه، همون نتیجه‌ی یک بار رو بده».</span> <br>
>
> <span dir='rtl'>**مثال روزمره:** «حساب من رو روی ۱۰۰۰ بذار» = `idempotent` (دو بار اجرا کنی، باز ۱۰۰۰). ولی «۱۰۰۰ به حساب من اضافه کن» = غیر `idempotent` (دو بار اجرا کنی، ۲۰۰۰).</span> <br>
>
> <span dir='rtl'>**توی این پروژه:** با <span dir='ltr'>`unique_together = ("reminder", "student")`</span> + <span dir='ltr'>`get_or_create`</span>، اگه `send_email_to_student` دوبار اجرا بشه، فقط **یه** `SentEmail` ساخته می‌شه ← ایمیل دوباره نمی‌ره.</span> <br>

</div>

---

### 🔹 فایل ۱۰: `lms/admin.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** ثبت مدل‌ها در پنل ادمین + **اکشن «Dispatch reminder now»**. این اکشن به ادمین اجازه می‌ده یه یادآور `pending` رو **دستی** تریگر کنه (بدون انتظار برای `Beat`). **برای تست و دیباگ.**</span> <br>

</div>

```python
from django.contrib import admin, messages
from django.utils import timezone

from .models import Course, EmailReminder, Enrollment, Lesson, SentEmail


@admin.action(description="Dispatch reminder now")
def dispatch_reminder_now(modeladmin, request, queryset):
    """Mark selected pending reminders as DISPATCHED and enqueue their tasks."""
    from .tasks import dispatch_reminder

    count = 0
    for reminder in queryset.filter(status=EmailReminder.Status.PENDING):
        reminder.status = EmailReminder.Status.DISPATCHED
        reminder.dispatched_at = timezone.now()
        reminder.save(update_fields=["status", "dispatched_at"])
        dispatch_reminder.delay(reminder.id)
        count += 1
    messages.success(request, f"Dispatched {count} reminder(s).")


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("title", "instructor", "is_published", "created_at")
    list_filter = ("is_published",)
    search_fields = ("title", "instructor__username")
    prepopulated_fields = {"slug": ("title",)}


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ("student", "course", "enrolled_at")
    list_filter = ("course",)
    search_fields = ("student__username", "course__title")


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ("title", "course", "deadline_at", "is_published")
    list_filter = ("is_published", "course")
    search_fields = ("title",)


@admin.register(EmailReminder)
class EmailReminderAdmin(admin.ModelAdmin):
    list_display = ("name", "lesson", "send_at", "status", "dispatched_at")
    list_filter = ("status",)
    search_fields = ("name", "lesson__title")
    actions = [dispatch_reminder_now]


@admin.register(SentEmail)
class SentEmailAdmin(admin.ModelAdmin):
    list_display = ("reminder", "student", "status", "sent_at")
    list_filter = ("status", "reminder")
    search_fields = ("student__username",)
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from django.contrib import admin, messages`</span> |<span dir='rtl'> <span dir='rtl'>• `admin` = «ابزار ادمین».</span><br> <span dir='rtl'>• `messages` = «پیام‌های `flash`» (پیام‌های سبز/زرد بالای صفحه).</span> </span>|
| <span dir='ltr'>`from django.utils import timezone`</span> |<span dir='rtl'> <span dir='rtl'>• `timezone` = «ماژول منطقه‌ی زمانی». <span dir='ltr'>`timezone.now()`</span> = «زمان الان با `timezone`».</span> </span>|
| <span dir='ltr'>`from .models import Course, EmailReminder, Enrollment, Lesson, SentEmail`</span> |<span dir='rtl'> <span dir='rtl'>• «پنج مدل از `models.py`».</span> </span>|
| <span dir='ltr'>`@admin.action(description="Dispatch reminder now")`</span> |<span dir='rtl'> <span dir='rtl'>• **«این تابع یه اکشن ادمینه»**. `description` = «اسمی که توی منوی `Action` می‌آد».</span> </span>|
| <span dir='ltr'>`def dispatch_reminder_now(modeladmin, request, queryset):`</span> |<span dir='rtl'> <span dir='rtl'>• «سه پارامتر استاندارد اکشن».</span><br> <span dir='rtl'>• `modeladmin` = «خود `ModelAdmin`».</span><br> <span dir='rtl'>• `request` = «درخواست `HTTP`».</span><br> <span dir='rtl'>• `queryset` = «آیتم‌هایی که کاربر تیک زده».</span> </span>|
| <span dir='ltr'>`from .tasks import dispatch_reminder`</span> |<span dir='rtl'> <span dir='rtl'>• «import داخل تابع» — جلوگیری از `circular import` (وقتی دو فایل همدیگه رو import می‌کنن).</span> </span>|
| <span dir='ltr'>`count = 0`</span> |<span dir='rtl'> <span dir='rtl'>• «شمارنده».</span> </span>|
| <span dir='ltr'>`for reminder in queryset.filter(status=EmailReminder.Status.PENDING):`</span> |<span dir='rtl'> <span dir='rtl'>• **«فقط `pending`ها»**. `filter` = «فیلتر». اگه یادآور `finished` باشه، کاری نمی‌کنه.</span> </span>|
| <span dir='ltr'>`reminder.status = EmailReminder.Status.DISPATCHED`</span> |<span dir='rtl'> <span dir='rtl'>• «علامت `dispatched`».</span> </span>|
| <span dir='ltr'>`reminder.dispatched_at = timezone.now()`</span> |<span dir='rtl'> <span dir='rtl'>• «زمان `dispatch`».</span> </span>|
| <span dir='ltr'>`reminder.save(update_fields=["status", "dispatched_at"])`</span> |<span dir='rtl'> <span dir='rtl'>• «ذخیره. فقط این دو فیلد». `update_fields` = «فقط این فیلدها». **بهینه‌تر.**</span> </span>|
| <span dir='ltr'>`dispatch_reminder.delay(reminder.id)`</span> |<span dir='rtl'> <span dir='rtl'>• **«تسک رو به صف بفرست»**. <span dir='ltr'>`.delay()`</span> = «بفرست و برگرد، منتظر اجرا نمون».</span> </span>|
| <span dir='ltr'>`count += 1`</span> |<span dir='rtl'> <span dir='rtl'>• «شمارنده +۱».</span> </span>|
| <span dir='ltr'>`messages.success(request, f"Dispatched {count} reminder(s).")`</span> |<span dir='rtl'> <span dir='rtl'>• «پیام سبز».</span> </span>|
| <span dir='ltr'>`@admin.register(Course)`</span> |<span dir='rtl'> <span dir='rtl'>• «ثبت `Course`».</span> </span>|
| <span dir='ltr'>`list_display = ("title", "instructor", "is_published", "created_at")`</span> |<span dir='rtl'> <span dir='rtl'>• «ستون‌های جدول».</span> </span>|
| <span dir='ltr'>`list_filter = ("is_published",)`</span> |<span dir='rtl'> <span dir='rtl'>• «فیلتر».</span> </span>|
| <span dir='ltr'>`search_fields = ("title", "instructor__username")`</span> |<span dir='rtl'> <span dir='rtl'>• «جستجو بر اساس عنوان و `username` مدرس». `instructor__username` = «از <span dir='ltr'>FK</span> `instructor` به فیلد `username`».</span> </span>|
| <span dir='ltr'>`prepopulated_fields = {"slug": ("title",)}`</span> |<span dir='rtl'> <span dir='rtl'>• «موقع تایپ <span dir='ltr'>`title`</span>، <span dir='ltr'>`slug`</span> خودکار پر بشه».</span> </span>|
| <span dir='ltr'>`actions = [dispatch_reminder_now]`</span> |<span dir='rtl'> <span dir='rtl'>• **«اکشن رو به این `ModelAdmin` وصل کن»**. از این به بعد، توی صفحه‌ی `EmailReminder` یه منوی `Action` می‌بینی.</span> </span>|

</div>

---

### 🔹 فایل ۱۱: `lms/apps.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** **اتصال سیگنال‌ها**. `Django` وقتی آماده شد (<span dir='ltr'>`ready()`</span>), سیگنال‌ها رو import می‌کنه تا وصل بشن.</span> <br>

</div>

```python
from django.apps import AppConfig


class LmsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "lms"

    def ready(self):
        from . import signals  # noqa: F401
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from django.apps import AppConfig`</span> |<span dir='rtl'> <span dir='rtl'>• `AppConfig` = «کلاس تنظیمات اپ».</span> </span>|
| <span dir='ltr'>`class LmsConfig(AppConfig):`</span> |<span dir='rtl'> <span dir='rtl'>• «کلاس تنظیمات اپ `lms`».</span> </span>|
| <span dir='ltr'>`default_auto_field = "django.db.models.BigAutoField"`</span> |<span dir='rtl'> <span dir='rtl'>• «نوع پیش‌فرض کلید اصلی». `BigAutoField` = «عدد صحیح بزرگ، خودکار».</span> </span>|
| <span dir='ltr'>`name = "lms"`</span> |<span dir='rtl'> <span dir='rtl'>• «اسم اپ». باید با اسم پوشه یکی باشه.</span> </span>|
| <span dir='ltr'>`def ready(self):`</span> |<span dir='rtl'> <span dir='rtl'>• **«وقتی `Django` آماده شد، این تابع صدا زده می‌شه»**. `ready` = «آماده».</span> </span>|
| <span dir='ltr'>`from . import signals  # noqa: F401`</span> |<span dir='rtl'> <span dir='rtl'>• **«سیگنال‌ها رو import کن»**. این خط <span dir='ltr'>`@task_failure.connect`</span> رو اجرا می‌کنه.</span><br> <span dir='rtl'>• <span dir='ltr'>`# noqa: F401`</span> = «لینتر (ابزار بررسی کد)، این import استفاده‌نشده رو نادیده بگیر».</span> </span>|

</div>

---

### 🔹 فایل ۱۲: `lms/signals.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** **<span dir='ltr'>DLQ</span> (Dead-Letter Queue — صف نامه‌های مرده)**. هر بار یه تسک <span dir='ltr'>`Celery`</span> fail شد، خطاش رو به یه لیست `Redis` می‌فرستیم برای بررسی دستی.</span> <br>

</div>

```python
"""Celery signal handlers → DLQ."""

from celery.signals import task_failure

from .tasks import push_failure_to_dlq


@task_failure.connect
def on_task_failure(sender=None, task_id=None, exception=None, **kwargs):
    if sender is None or exception is None:
        return
    push_failure_to_dlq(sender.name, task_id or "", exception)
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from celery.signals import task_failure`</span> |<span dir='rtl'> <span dir='rtl'>• **«سیگنال `task_failure`»**. هر بار تسکی `fail` شد، این سیگنال ارسال می‌شه.</span> </span>|
| <span dir='ltr'>`from .tasks import push_failure_to_dlq`</span> |<span dir='rtl'> <span dir='rtl'>• «تابع `DLQ`».</span> </span>|
| <span dir='ltr'>`@task_failure.connect`</span> |<span dir='rtl'> <span dir='rtl'>• **«به سیگنال وصل شو»**. هر بار تسکی `fail` شد، این تابع صدا زده می‌شه.</span> </span>|
| <span dir='ltr'>`def on_task_failure(sender=None, task_id=None, exception=None, **kwargs):`</span> |<span dir='rtl'> <span dir='rtl'>• «پارامترهای سیگنال».</span><br> <span dir='rtl'>• `sender` = «تسک».</span><br> <span dir='rtl'>• `task_id` = «شناسه».</span><br> <span dir='rtl'>• `exception` = «خطا».</span><br> <span dir='rtl'>• <span dir='ltr'>`**kwargs`</span> = «بقیه‌ی پارامترها».</span> </span>|
| <span dir='ltr'>`if sender is None or exception is None: return`</span> |<span dir='rtl'> <span dir='rtl'>• «اگه اطلاعات کافی نبود، برگرد». **محافظت**.</span> </span>|
| <span dir='ltr'>`push_failure_to_dlq(sender.name, task_id or "", exception)`</span> |<span dir='rtl'> <span dir='rtl'>• «برو به `DLQ`». <span dir='ltr'>`task_id or ""`</span> = «اگه `None` بود، رشته خالی».</span> </span>|

</div>

---

### 🔹 فایل ۱۳: `lms/services/redis_client.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** **کلاینت مشترک `Redis`**. همه‌ی سرویس‌ها (<span dir='ltr'>`rate_limit`</span>، <span dir='ltr'>`lock`</span>، <span dir='ltr'>`stats`</span>) از این استفاده می‌کنن تا کلاینت تکراری نسازن.</span> <br>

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
| <span dir='ltr'>`import redis`</span> |<span dir='rtl'> <span dir='rtl'>• **«کلاینت `Redis` برای پایتون»**.</span> </span>|
| <span dir='ltr'>`from django.conf import settings`</span> |<span dir='rtl'> <span dir='rtl'>• «تنظیمات پروژه».</span> </span>|
| <span dir='ltr'>`def get_redis() -> redis.Redis:`</span> |<span dir='rtl'> <span dir='rtl'>• «تابع برگرداندن کلاینت». <span dir='ltr'>`-> redis.Redis`</span> = «خروجی: کلاینت `Redis`».</span> </span>|
| <span dir='ltr'>`return redis.Redis.from_url(settings.CELERY_BROKER_URL, decode_responses=True)`</span> |<span dir='rtl'> <span dir='rtl'>• `from_url` = «از `URL`».</span><br> <span dir='rtl'>• <span dir='ltr'>`settings.CELERY_BROKER_URL`</span> = «<span dir='ltr'>`redis://localhost:6379/0`</span>».</span><br> <span dir='rtl'>• `decode_responses=True` = «بایت‌ها رو خودکار به متن تبدیل کن». بدون این، <span dir='ltr'>`r.get("k")`</span> می‌ده <span dir='ltr'>`b"v"`</span> نه <span dir='ltr'>`"v"`</span>.</span> </span>|

</div>

<div align='right' dir='rtl'>

> 🔍 **مفهوم: Redis (از صفر)**
>
> <span dir='rtl'>**Redis** = یه دیتابیس `key-value` در حافظه (`in-memory`). فوق‌سریع.</span> <br>
>
> <span dir='rtl'>**مثال روزمره:** `Redis` = یه **یخچال** خیلی سریع. هر چی توش بذاری، فوری پس می‌گیری.</span> <br>
>
> <span dir='rtl'>**دستورات مهم:**</span> <br>
>
> <span dir='rtl'>• <span dir='ltr'>`r.set("key", "value")`</span> — ذخیره کن.</span> <br>
> <span dir='rtl'>• <span dir='ltr'>`r.get("key")`</span> — بخون.</span> <br>
> <span dir='rtl'>• <span dir='ltr'>`r.delete("key")`</span> — حذف کن.</span> <br>
> <span dir='rtl'>• <span dir='ltr'>`r.expire("key", 60)`</span> — `TTL`: بعد از ۶۰ ثانیه پاک کن.</span> <br>
> <span dir='rtl'>• <span dir='ltr'>`r.sadd("set", "a")`</span> — اضافه به `Set` (مجموعه‌ی بدون تکرار).</span> <br>
> <span dir='rtl'>• <span dir='ltr'>`r.sismember("set", "a")`</span> — آیا "a" توی `Set` هست؟</span> <br>
> <span dir='rtl'>• <span dir='ltr'>`r.hset("hash", mapping={"a": 1})`</span> — ذخیره‌ی چند فیلد.</span> <br>
> <span dir='rtl'>• <span dir='ltr'>`r.hgetall("hash")`</span> — همه‌ی فیلدها.</span> <br>
> <span dir='rtl'>• <span dir='ltr'>`r.lpush("list", "item")`</span> — اضافه به ابتدای لیست.</span> <br>
> <span dir='rtl'>• <span dir='ltr'>`r.set("lock", "1", nx=True, ex=60)`</span> — «فقط اگه نبود» + <span dir='ltr'>`TTL`</span> ۶۰ ثانیه = **قفل توزیع‌شده**.</span> <br>

</div>

---

### 🔹 فایل ۱۴: `lms/services/rate_limit.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** **Rate Limiter با <span dir='ltr'>Lua</span> (Token Bucket)**. محافظت از <span dir='ltr'>`SMTP`</span> providerها از حمله‌ی ناخواسته.</span> <br>
<span dir='rtl'>**🎯 چرا Lua؟** برای **اتمیک بودن**. اگه با پایتون انجام می‌دادیم، بین «چک کن» و «کم کن» یه پنجره بود که یه `Worker` دیگه هم می‌تونست وارد بشه (`race condition`). <span dir='ltr'>`Lua`</span> کل عملیات رو یه تراکنش اتمیک می‌کنه.</span> <br>

</div>

```python
"""Token bucket rate limiter (Lua, atomic) — protects SMTP providers."""

import time

from django.conf import settings

from .redis_client import get_redis

TOKEN_BUCKET_LUA = """
local key = KEYS[1]
local refill_rate = tonumber(ARGV[1])
local capacity = tonumber(ARGV[2])
local now = tonumber(ARGV[3])

local bucket = redis.call('HMGET', key, 'tokens', 'last')
local tokens = tonumber(bucket[1]) or capacity
local last = tonumber(bucket[2]) or now

local elapsed = math.max(0, now - last)
tokens = math.min(capacity, tokens + elapsed * refill_rate)
last = now

local allowed = 0
if tokens >= 1 then
  tokens = tokens - 1
  allowed = 1
end

redis.call('HMSET', key, 'tokens', tokens, 'last', last)
redis.call('EXPIRE', key, 120)
return allowed
"""


def allow_request(bucket_name: str = "email") -> bool:
    """Return True if one email send is allowed right now."""
    client = get_redis()
    refill_rate = settings.LMS_EMAIL_RATE_LIMIT_PER_SEC
    capacity = settings.LMS_EMAIL_RATE_BUCKET_SIZE
    now = int(time.time())
    key = f"lms:rate:{bucket_name}"
    allowed = client.eval(TOKEN_BUCKET_LUA, 1, key, refill_rate, capacity, now)
    return bool(allowed)
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`import time`</span> |<span dir='rtl'> <span dir='rtl'>• «ماژول زمان». <span dir='ltr'>`time.time()`</span> = «ثانیه‌های از <span dir='ltr'>`epoch`</span> (۱۹۷۰)».</span> </span>|
| <span dir='ltr'>`from django.conf import settings`</span> |<span dir='rtl'> <span dir='rtl'>• «تنظیمات».</span> </span>|
| <span dir='ltr'>`from .redis_client import get_redis`</span> |<span dir='rtl'> <span dir='rtl'>• «اتصال `Redis`».</span> </span>|
| <span dir='ltr'>`TOKEN_BUCKET_LUA = """..."""`</span> |<span dir='rtl'> <span dir='rtl'>• **«کد `Lua`»**. <span  dir='ltr'>`Lua`</span> یه زبان اسکریپت سبکه که `Redis` می‌فهمه. سه‌گانه‌ی <span  dir='ltr'>`"""`</span> = «رشته‌ی چندخطی».</span> </span>|
| <span dir='ltr'>`local key = KEYS[1]`</span> |<span dir='rtl'> <span dir='rtl'>• «کلید `Redis` (آرگومان اول)». `local` = «متغیر محلی». `KEYS` = «آرگومان‌های کلید».</span> </span>|
| <span dir='ltr'>`local refill_rate = tonumber(ARGV[1])`</span> |<span dir='rtl'> <span dir='rtl'>• «نرخ پر شدن» (توکن در ثانیه). `tonumber` = «به عدد تبدیل کن». `ARGV` = «آرگومان‌های متنی».</span> </span>|
| <span dir='ltr'>`local capacity = tonumber(ARGV[2])`</span> |<span dir='rtl'> <span dir='rtl'>• «ظرفیت سطل».</span> </span>|
| <span dir='ltr'>`local now = tonumber(ARGV[3])`</span> |<span dir='rtl'> <span dir='rtl'>• «زمان الان».</span> </span>|
| <span dir='ltr'>`local bucket = redis.call('HMGET', key, 'tokens', 'last')`</span> |<span dir='rtl'> <span dir='rtl'>• **«خوندن دو فیلد از `Hash`»**. <span  dir='ltr'>`HMGET`</span> = «چند فیلد بگیر». `redis.call` = «دستور `Redis` رو صدا بزن».</span> </span>|
| <span dir='ltr'>`local tokens = tonumber(bucket[1]) or capacity`</span> |<span dir='rtl'> <span dir='rtl'>• «توکن‌های فعلی». `or capacity` = «اگه نبود، پر».</span> </span>|
| <span dir='ltr'>`local last = tonumber(bucket[2]) or now`</span> |<span dir='rtl'> <span dir='rtl'>• «آخرین زمان».</span> </span>|
| <span dir='ltr'>`local elapsed = math.max(0, now - last)`</span> |<span dir='rtl'> <span dir='rtl'>• «چقدر زمان گذشته». <span dir='ltr'>`math.max(0, ...)`</span> = «حداقل صفر» (اگه زمان عقب رفته باشه، منفی نشه).</span> </span>|
| <span dir='ltr'>`tokens = math.min(capacity, tokens + elapsed * refill_rate)`</span> |<span dir='rtl'> <span dir='rtl'>• **«توکن‌های جدید»**. <span dir='ltr'>`elapsed * refill_rate`</span> = «توکن‌های اضافه‌شده». <span dir='ltr'>`math.min(capacity, ...)`</span> = «از ظرفیت بیشتر نشه».</span> </span>|
| <span dir='ltr'>`last = now`</span> |<span dir='rtl'> <span dir='rtl'>• «به‌روزرسانی زمان».</span> </span>|
| <span dir='ltr'>`local allowed = 0`</span> |<span dir='rtl'> <span dir='rtl'>• «مقدار اولیه».</span> </span>|
| <span dir='ltr'>`if tokens >= 1 then tokens = tokens - 1; allowed = 1 end`</span> |<span dir='rtl'> <span dir='rtl'>• «اگه حداقل ۱ توکن داری، یکی خرج کن».</span> </span>|
| <span dir='ltr'>`redis.call('HMSET', key, 'tokens', tokens, 'last', last)`</span> |<span dir='rtl'> <span dir='rtl'>• «ذخیره‌ی جدید». `HMSET` = «چند فیلد ذخیره کن».</span> </span>|
| <span dir='ltr'>`redis.call('EXPIRE', key, 120)`</span> |<span dir='rtl'> <span dir='rtl'>• «<span dir='ltr'>`TTL`</span> ۱۲۰ ثانیه». اگه دیگه استفاده نشد، پاک بشه.</span> </span>|
| <span dir='ltr'>`return allowed`</span> |<span dir='rtl'> <span dir='rtl'>• «۱ = اجازه، ۰ = نه».</span> </span>|
| <span dir='ltr'>`def allow_request(bucket_name: str = "email") -> bool:`</span> |<span dir='rtl'> <span dir='rtl'>• «تابع اصلی». `bucket_name` = «اسم سطل» (پیش‌فرض <span dir='ltr'>`"email"`</span>).</span> </span>|
| <span dir='ltr'>`client = get_redis()`</span> |<span dir='rtl'> <span dir='rtl'>• «اتصال».</span> </span>|
| <span dir='ltr'>`refill_rate = settings.LMS_EMAIL_RATE_LIMIT_PER_SEC`</span> |<span dir='rtl'> <span dir='rtl'>• «نرخ = ۵».</span> </span>|
| <span dir='ltr'>`capacity = settings.LMS_EMAIL_RATE_BUCKET_SIZE`</span> |<span dir='rtl'> <span dir='rtl'>• «ظرفیت = ۵».</span> </span>|
| <span dir='ltr'>`now = int(time.time())`</span> |<span dir='rtl'> <span dir='rtl'>• «زمان الان به عدد صحیح».</span> </span>|
| <span dir='ltr'>`key = f"lms:rate:{bucket_name}"`</span> |<span dir='rtl'> <span dir='rtl'>• «اسم کلید».</span> </span>|
| <span dir='ltr'>`allowed = client.eval(TOKEN_BUCKET_LUA, 1, key, refill_rate, capacity, now)`</span> |<span dir='rtl'> <span dir='rtl'>• **«اجرای `Lua`»**. <span dir='ltr'>`eval`</span> = «اجرا کن». <span dir='ltr'>`1`</span> = «تعداد `KEYS`». <span dir='ltr'>`key`</span> = «کلید». <span dir='ltr'>`refill_rate, capacity, now`</span> = «`ARGV`ها». **همه‌ی این عملیات اتمیک‌ه.**</span> </span>|
| <span dir='ltr'>`return bool(allowed)`</span> |<span dir='rtl'> <span dir='rtl'>• «به `bool` تبدیل کن».</span> </span>|

</div>

<div align='right' dir='rtl'>

> 🔍 **مفهوم: Token Bucket (سطل توکن)**
>
> <span dir='rtl'>**Token Bucket** = «سطل توکن».</span> <br>
>
> <span dir='rtl'>**مثال روزمره:** تصور کن یه سطل داری که هر ثانیه N تا توکن توش می‌ریزه. هر بار که درخواست می‌دی، ۱ توکن از سطل برمی‌داری. اگه سطل خالی باشه، درخواستت رد می‌شه.</span> <br>
>
> <span dir='rtl'>**در این پروژه:** <span dir='ltr'>`refill_rate = 5`</span>, <span dir='ltr'>`capacity = 5`</span>. یعنی حداکثر ۵ ایمیل در ثانیه. اگه ۱۰ ایمیل پشت سر هم بخوای بفرستی، ۵ تا می‌رن، ۵ تا رد می‌شن ← `retry` ← بعد از ۱ ثانیه، ۵ تای دیگه.</span> <br>
>
> <span dir='rtl'>**چرا؟** <span dir='ltr'>`SMTP`</span> providerها `rate limit` دارن. اگه بهشون حمله کنیم، بن می‌شیم.</span> <br>

> 🔍 **مفهوم: Lua Scripting در Redis**
>
> <span dir='rtl'>**Lua** = زبانی که `Redis` می‌فهمه. چرا؟</span> <br>
>
> <span dir='rtl'>**مشکل:** اگه بخوای «چک کن، اگه بود بذار» رو با پایتون انجام بدی، سه تا `roundtrip` شبکه لازمه. بین این‌ها، یه `Worker` دیگه هم می‌تونه همون کار رو بکنه ← **`race condition`**.</span> <br>
>
> <span dir='rtl'>**راه‌حل:** `Lua` رو **`Redis` خودش** اجرا می‌کنه. کل عملیات، یه تراکنش اتمیک‌ه.</span> <br>
>
> <span dir='rtl'>**مثال روزمره:** به‌جای این‌که تو و رفیقت هر کدوم جدا برید مغازه و آخرین بلیت رو بگیرید، یه نفر مسئول بلیت‌هاست که همه‌چیز رو می‌بینه.</span> <br>

</div>

---

### 🔹 فایل ۱۵: `lms/services/lock.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** **Distributed Lock (قفل توزیع‌شده)** — جلوگیری از `double-dispatch`. اگه دو `Beat` هم‌زمان ببینن «این یادآور `due` هست»، فقط یکی باید برنده بشه.</span> <br>

</div>

```python
"""Distributed lock per reminder (prevents double-dispatch)."""

from django.conf import settings

from .redis_client import get_redis


def acquire(name: str) -> bool:
    client = get_redis()
    key = f"lms:lock:{name}"
    return bool(client.set(key, "1", nx=True, ex=settings.LMS_LOCK_TTL))


def release(name: str) -> None:
    client = get_redis()
    client.delete(f"lms:lock:{name}")
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from django.conf import settings`</span> |<span dir='rtl'> <span dir='rtl'>• «تنظیمات».</span> </span>|
| <span dir='ltr'>`from .redis_client import get_redis`</span> |<span dir='rtl'> <span dir='rtl'>• «اتصال `Redis`».</span> </span>|
| <span dir='ltr'>`def acquire(name: str) -> bool:`</span> |<span dir='rtl'> <span dir='rtl'>• «گرفتن قفل». `name` = «اسم قفل» (مثلاً <span dir='ltr'>`"reminder:1"`</span>).</span> </span>|
| <span dir='ltr'>`client = get_redis()`</span> |<span dir='rtl'> <span dir='rtl'>• «اتصال».</span> </span>|
| <span dir='ltr'>`key = f"lms:lock:{name}"`</span> |<span dir='rtl'> <span dir='rtl'>• «اسم کلید».</span> </span>|
| <span dir='ltr'>`client.set(key, "1", nx=True, ex=settings.LMS_LOCK_TTL)`</span> |<span dir='rtl'> <span dir='rtl'>• **«`SET` با `NX` و `EX`»**.</span><br> <span dir='rtl'>• <span dir='ltr'>`nx=True`</span> = **«<span dir='ltr'>`NX`</span> = <span dir='ltr'>Only if Not eXists</span>»** = «فقط اگه وجود نداره».</span><br> <span dir='rtl'>• <span dir='ltr'>`ex=60`</span> = «<span dir='ltr'>`TTL`</span> ۶۰ ثانیه».</span><br> <span dir='rtl'>• **این یه دستور اتمیک‌ه.** یعنی «فقط اگه کسی نگرفتش، بگیرش».</span><br> <span dir='rtl'>• <span dir='ltr'>`bool()`</span> = «به `True/False` تبدیل کن».</span> </span>|
| <span dir='ltr'>`def release(name: str) -> None:`</span> |<span dir='rtl'> <span dir='rtl'>• «آزاد کردن قفل». <span dir='ltr'>`-> None`</span> = «خروجی نداره».</span> </span>|
| <span dir='ltr'>`client.delete(f"lms:lock:{name}")`</span> |<span dir='rtl'> <span dir='rtl'>• «حذف».</span> </span>|

</div>

<div align='right' dir='rtl'>

> 🔍 **مفهوم: Distributed Lock**
>
> <span dir='rtl'>**قفل توزیع‌شده** = «قفلی که همه‌ی `Worker`ها می‌بیننش».</span> <br>
>
> <span dir='rtl'>**مشکل:** دو تا `Worker` هم‌زمان سعی می‌کنن یه یادآور رو `dispatch` کنن. هر دو `send_email_to_student` رو صدا می‌زنن. **کدوم یکی برنده می‌شه؟**</span> <br>
>
> <span dir='rtl'>**راه‌حل:** قبل از `dispatch`، هر `Worker` سعی می‌کنه قفل بگیره. **فقط یکی موفق می‌شه.**</span> <br>
>
> <span dir='rtl'>**مثال روزمره:** یه اتاق کنفرانس. قبل از جلسه، چک می‌کنی «در قفله؟». اگه نبود، تو قفل می‌کنی. بقیه باید صبر کنن.</span> <br>
>
> <span dir='rtl'>**چرا `TTL`؟** اگه `Worker` کرش کنه و قفل رو آزاد نکنه، **برای همیشه قفل می‌مونه**. با `ex=60`، بعد از ۶۰ ثانیه خودکار باز می‌شه.</span> <br>

</div>

---

### 🔹 فایل ۱۶: `lms/services/stats.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** **Redis Hash برای آمار زنده**. هر یادآور یه `Hash` داره: <span dir='ltr'>`total`</span>, <span dir='ltr'>`sent`</span>, <span dir='ltr'>`failed`</span>, <span dir='ltr'>`status`</span>. مدرس توی داشبوردش این‌ها رو می‌بینه.</span> <br>
<span dir='rtl'>**🎯 هدف هر تابع:**</span> <br>
<span dir='rtl'>• **`start`** — شروع: `Hash` رو با <span dir='ltr'>`total`</span>, <span dir='ltr'>`sent=0`</span>, <span dir='ltr'>`failed=0`</span>, <span dir='ltr'>`status="running"`</span> مقداردهی می‌کنه.</span> <br>
<span dir='rtl'>• **`increment`** — افزایش یه فیلد (`sent` یا `failed`). **اتمیک** با `HINCRBY`.</span> <br>
<span dir='rtl'>• **`finish`** — علامت پایان: <span dir='ltr'>`status="finished"`</span>.</span> <br>
<span dir='rtl'>• **`get`** — خوندن همه‌ی فیلدها. برای داشبورد.</span> <br>

</div>

```python
"""Live counters per reminder (Redis Hash)."""

from .redis_client import get_redis


def _key(reminder_id: int) -> str:
    return f"lms:stats:{reminder_id}"


def start(reminder_id: int, total: int) -> None:
    client = get_redis()
    client.hset(
        _key(reminder_id),
        mapping={"total": total, "sent": 0, "failed": 0, "status": "running"},
    )
    client.expire(_key(reminder_id), 86400)


def increment(reminder_id: int, field: str) -> None:
    client = get_redis()
    client.hincrby(_key(reminder_id), field, 1)


def finish(reminder_id: int) -> None:
    client = get_redis()
    client.hset(_key(reminder_id), "status", "finished")


def get(reminder_id: int) -> dict:
    client = get_redis()
    return client.hgetall(_key(reminder_id))
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from .redis_client import get_redis`</span> |<span dir='rtl'> <span dir='rtl'>• «اتصال `Redis`».</span> </span>|
| <span dir='ltr'>`def _key(reminder_id: int) -> str:`</span> |<span dir='rtl'> <span dir='rtl'>• «اسم کلید». `_` = «داخلی، از بیرون صداش نزن».</span> </span>|
| <span dir='ltr'>`return f"lms:stats:{reminder_id}"`</span> |<span dir='rtl'> <span dir='rtl'>• «مثلاً `lms:stats:1`».</span> </span>|
| <span dir='ltr'>`def start(reminder_id: int, total: int) -> None:`</span> |<span dir='rtl'> <span dir='rtl'>• «شروع آمار».</span> </span>|
| <span dir='ltr'>`client = get_redis()`</span> |<span dir='rtl'> <span dir='rtl'>• «اتصال».</span> </span>|
| <span dir='ltr'>`client.hset(_key(reminder_id), mapping={...})`</span> |<span dir='rtl'> <span dir='rtl'>• **«ذخیره‌ی چند فیلد در `Hash`»**.</span><br> <span dir='rtl'>• `hset` = «چند فیلد ذخیره کن».</span><br> <span dir='rtl'>• `mapping` = «دیکشنری».</span><br> <span dir='rtl'>• `total` = «کل دانشجوها».</span><br> <span dir='rtl'>• `sent` = «ارسال‌شده: ۰».</span><br> <span dir='rtl'>• `failed` = «شکست‌خورده: ۰».</span><br> <span dir='rtl'>• `status` = «در حال اجرا».</span> </span>|
| <span dir='ltr'>`client.expire(_key(reminder_id), 86400)`</span> |<span dir='rtl'> <span dir='rtl'>• «<span dir='ltr'>`TTL`</span> ۲۴ ساعت». `86400` ثانیه = ۱ روز.</span> </span>|
| <span dir='ltr'>`def increment(reminder_id: int, field: str) -> None:`</span> |<span dir='rtl'> <span dir='rtl'>• «افزایش یه فیلد». `field` = «اسم فیلد» (`sent` یا `failed`).</span> </span>|
| <span dir='ltr'>`client.hincrby(_key(reminder_id), field, 1)`</span> |<span dir='rtl'> <span dir='rtl'>• **«`HINCRBY` = افزایش فیلد»**. `+1` روی `sent` یا `failed`. **اتمیک** — دو `Worker` هم‌زمان، تداخل نمی‌کنن.</span> </span>|
| <span dir='ltr'>`def finish(reminder_id: int) -> None:`</span> |<span dir='rtl'> <span dir='rtl'>• «پایان».</span> </span>|
| <span dir='ltr'>`client.hset(_key(reminder_id), "status", "finished")`</span> |<span dir='rtl'> <span dir='rtl'>• «تنظیم وضعیت».</span> </span>|
| <span dir='ltr'>`def get(reminder_id: int) -> dict:`</span> |<span dir='rtl'> <span dir='rtl'>• «گرفتن آمار».</span> </span>|
| <span dir='ltr'>`return client.hgetall(_key(reminder_id))`</span> |<span dir='rtl'> <span dir='rtl'>• **«همه‌ی فیلدها»**. دیکشنری برمی‌گردونه.</span> </span>|

</div>

---

### 🔹 فایل ۱۷: `lms/tasks.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** **قلب پروژه**. چهار تسک اصلی که کل `pipeline` رو می‌سازن.</span> <br>
<span dir='rtl'>**🎯 هدف هر تسک:**</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`dispatch_due_reminders`</span>** — `Beat` هر دقیقه صداش می‌زنه. یادآورهای `pending` که <span dir='ltr'>`send_at <= now`</span> رو پیدا می‌کنه، `Lock` می‌گیره، علامت `dispatched` می‌زنه، و `dispatch_reminder` رو صدا می‌زنه.</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`dispatch_reminder`</span>** — <span dir='ltr'>`Chord`</span>: <span dir='ltr'>`fan-out`</span> به همه‌ی دانشجوهای ثبت‌نام‌شده + <span dir='ltr'>`finalize_reminder`</span> callback. <span dir='ltr'>`Stats`</span> رو هم `start` می‌کنه.</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`send_email_to_student`</span>** — تسک اصلی ارسال: `Rate Limit` چک، `Idempotency` با <span dir='ltr'>`get_or_create`</span>، <span dir='ltr'>`personalization`</span>، <span dir='ltr'>`send_mail`</span>، <span dir='ltr'>`retry`</span> در صورت خطا.</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`finalize_reminder`</span>** — <span dir='ltr'>`Chord callback`</span>: علامت <span dir='ltr'>`finished`</span> + <span dir='ltr'>`Stats finish`</span>.</span> <br>
<span dir='rtl'>**تابع کمکی <span dir='ltr'>`_render_template`</span>:** جایگزینی `placeholder`ها (<span dir='ltr'>`{{student_name}}`</span> و...) با مقادیر واقعی.</span> <br>

</div>

```python
"""Celery tasks for the LMS reminder pipeline."""

import logging

from celery import chord, shared_task
from django.core.mail import send_mail
from django.utils import timezone

from .models import EmailReminder, SentEmail
from .services import lock, rate_limit, stats

logger = logging.getLogger(__name__)


def _render_template(text: str, student, reminder: EmailReminder) -> str:
    """Replace placeholders in a reminder text with per-student values."""
    return (
        text.replace("{{student_name}}", student.get_full_name() or student.username)
            .replace("{{lesson_title}}", reminder.lesson.title)
            .replace("{{course_title}}", reminder.lesson.course.title)
            .replace("{{deadline}}", reminder.lesson.deadline_at.strftime("%Y-%m-%d %H:%M"))
    )


@shared_task
def dispatch_due_reminders() -> str:
    """Beat calls this every minute. Finds due reminders and dispatches them."""
    now = timezone.now()
    due = EmailReminder.objects.filter(
        status=EmailReminder.Status.PENDING, send_at__lte=now
    )

    count = 0
    for reminder in due:
        if not lock.acquire(f"reminder:{reminder.id}"):
            continue
        reminder.status = EmailReminder.Status.DISPATCHED
        reminder.dispatched_at = now
        reminder.save(update_fields=["status", "dispatched_at"])
        dispatch_reminder.delay(reminder.id)
        count += 1

    return f"Dispatched {count} due reminder(s)"


@shared_task(bind=True)
def dispatch_reminder(self, reminder_id: int) -> str:
    """Chord: fan out to every enrolled student, then finalize."""
    from django.contrib.auth.models import User

    try:
        reminder = EmailReminder.objects.select_related("lesson__course").get(
            pk=reminder_id
        )
    except EmailReminder.DoesNotExist:
        return f"Reminder {reminder_id} not found"

    students = list(
        User.objects.filter(enrollments__course=reminder.lesson.course).distinct()
    )

    if not students:
        reminder.status = EmailReminder.Status.FINISHED
        reminder.finished_at = timezone.now()
        reminder.save(update_fields=["status", "finished_at"])
        return f"No students for reminder {reminder_id}"

    stats.start(reminder_id, total=len(students))

    header = [send_email_to_student.s(reminder_id, s.id) for s in students]
    chord(header)(finalize_reminder.s(reminder_id))

    return f"Dispatched reminder {reminder_id} to {len(students)} students"


@shared_task
def finalize_reminder(results, reminder_id: int) -> str:
    """Chord callback. Mark reminder as FINISHED."""
    try:
        reminder = EmailReminder.objects.get(pk=reminder_id)
    except EmailReminder.DoesNotExist:
        return f"Reminder {reminder_id} not found"

    reminder.status = EmailReminder.Status.FINISHED
    reminder.finished_at = timezone.now()
    reminder.save(update_fields=["status", "finished_at"])
    stats.finish(reminder_id)

    return f"Reminder {reminder_id} finished"


@shared_task(
    bind=True,
    autoretry_for=(Exception,),
    max_retries=3,
    retry_backoff=True,
    acks_late=True,
)
def send_email_to_student(self, reminder_id: int, student_id: int) -> str:
    """Send one email to one student (idempotent, rate-limited, personalized)."""
    from django.contrib.auth.models import User

    if not rate_limit.allow_request("email"):
        raise Exception("Rate limit hit — will retry")

    try:
        reminder = EmailReminder.objects.select_related("lesson__course").get(
            pk=reminder_id
        )
        student = User.objects.get(pk=student_id)
    except (EmailReminder.DoesNotExist, User.DoesNotExist):
        return f"Missing reminder={reminder_id} or student={student_id}"

    sent_email, _ = SentEmail.objects.get_or_create(
        reminder=reminder,
        student=student,
        defaults={"status": SentEmail.Status.PENDING},
    )

    if sent_email.status == SentEmail.Status.SENT:
        return f"Already sent to {student.email}"

    body = _render_template(reminder.body_template, student, reminder)
    subject = _render_template(reminder.subject, student, reminder)

    try:
        send_mail(
            subject=subject,
            message=body,
            from_email=None,
            recipient_list=[student.email],
            fail_silently=False,
        )
        sent_email.status = SentEmail.Status.SENT
        sent_email.sent_at = timezone.now()
        sent_email.save(update_fields=["status", "sent_at"])
        stats.increment(reminder_id, "sent")
        return f"Sent to {student.email}"
    except Exception as exc:
        sent_email.status = SentEmail.Status.FAILED
        sent_email.error = str(exc)[:500]
        sent_email.save(update_fields=["status", "error"])
        stats.increment(reminder_id, "failed")
        raise


def push_failure_to_dlq(task_name: str, task_id: str, exc: Exception) -> None:
    """Append a failed task to the DLQ list."""
    from .services.redis_client import get_redis

    try:
        client = get_redis()
        client.lpush(
            "lms:dlq",
            f"{task_name}|{task_id}|{type(exc).__name__}: {exc}",
        )
        client.ltrim("lms:dlq", 0, 499)
    except Exception:
        logger.exception("Failed to push to DLQ")
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`import logging`</span> |<span dir='rtl'> <span dir='rtl'>• «ابزار لاگ». برای ثبت پیام‌های دیباگ.</span> </span>|
| <span dir='ltr'>`from celery import chord, shared_task`</span> |<span dir='rtl'> <span dir='rtl'>• <span dir='ltr'>`chord`</span> = «ترکیب <span dir='ltr'>`group`</span> + <span dir='ltr'>`callback`</span>».</span><br> <span dir='rtl'>• `shared_task` = «دکوراتور تسک».</span> </span>|
| <span dir='ltr'>`from django.core.mail import send_mail`</span> |<span dir='rtl'> <span dir='rtl'>• `send_mail` = «تابع ارسال ایمیل».</span> </span>|
| <span dir='ltr'>`from django.utils import timezone`</span> |<span dir='rtl'> <span dir='rtl'>• <span dir='ltr'>`timezone.now()`</span> = «زمان الان با `timezone`».</span> </span>|
| <span dir='ltr'>`from .models import EmailReminder, SentEmail`</span> |<span dir='rtl'> <span dir='rtl'>• «دو مدل».</span> </span>|
| <span dir='ltr'>`from .services import lock, rate_limit, stats`</span> |<span dir='rtl'> <span dir='rtl'>• «سه سرویس».</span> </span>|
| <span dir='ltr'>`logger = logging.getLogger(__name__)`</span> |<span dir='rtl'> <span dir='rtl'>• «لاگر». <span dir='ltr'>`__name__`</span> = «اسم این ماژول».</span> </span>|
| <span dir='ltr'>**`_render_template`**</span> |<span dir='rtl'> <span dir='rtl'>• «تابع کمکی جایگزینی `placeholder`ها».</span> </span>|
| <span dir='ltr'>`def _render_template(text: str, student, reminder: EmailReminder) -> str:`</span> |<span dir='rtl'> <span dir='rtl'>• «جایگزینی `placeholder`ها».</span> </span>|
| <span dir='ltr'>`text.replace("{{student_name}}", student.get_full_name() or student.username)`</span> |<span dir='rtl'> <span dir='rtl'>• «جایگزین <span dir='ltr'>`{{student_name}}`</span>». <span dir='ltr'>`get_full_name()`</span> = «<span dir='ltr'>`first_name + last_name`</span>». <span dir='ltr'>`or student.username`</span> = «اگه خالی بود، `username`».</span> </span>|
| <span dir='ltr'>`.replace("{{lesson_title}}", reminder.lesson.title)`</span> |<span dir='rtl'> <span dir='rtl'>• «عنوان درس».</span> </span>|
| <span dir='ltr'>`.replace("{{course_title}}", reminder.lesson.course.title)`</span> |<span dir='rtl'> <span dir='rtl'>• «عنوان دوره».</span> </span>|
| <span dir='ltr'>`.replace("{{deadline}}", reminder.lesson.deadline_at.strftime("%Y-%m-%d %H:%M"))`</span> |<span dir='rtl'> <span dir='rtl'>• «زمان `deadline` فرمت‌شده». `strftime` = «فرمت زمان به رشته». <span dir='ltr'>`%Y-%m-%d %H:%M`</span> = «مثلاً <span dir='ltr'>`2026-12-24 18:37`</span>».</span> </span>|
| <span dir='ltr'>**`dispatch_due_reminders`**</span> |<span dir='rtl'> <span dir='rtl'>• «تسک اصلی زمان‌بندی».</span> </span>|
| <span dir='ltr'>`@shared_task`</span> |<span dir='rtl'> <span dir='rtl'>• «دکوراتور تسک».</span> </span>|
| <span dir='ltr'>`def dispatch_due_reminders() -> str:`</span> |<span dir='rtl'> <span dir='rtl'>• «تسک اصلی زمان‌بندی».</span> </span>|
| <span dir='ltr'>`now = timezone.now()`</span> |<span dir='rtl'> <span dir='rtl'>• «زمان الان با `timezone`».</span> </span>|
| <span dir='ltr'>`due = EmailReminder.objects.filter(status=EmailReminder.Status.PENDING, send_at__lte=now)`</span> |<span dir='rtl'> <span dir='rtl'>• **«فیلتر: <span dir='ltr'>`pending`</span> + <span dir='ltr'>`send_at <= now`</span>»**. <span dir='ltr'>`send_at__lte`</span> = «کمتر یا مساوی». <span dir='ltr'>`lte`</span> = Less Than or Equal.</span> </span>|
| <span dir='ltr'>`count = 0`</span> |<span dir='rtl'> <span dir='rtl'>• «شمارنده».</span> </span>|
| <span dir='ltr'>`for reminder in due:`</span> |<span dir='rtl'> <span dir='rtl'>• «حلقه».</span> </span>|
| <span dir='ltr'>`if not lock.acquire(f"reminder:{reminder.id}"): continue`</span> |<span dir='rtl'> <span dir='rtl'>• **«اگه قفل گرفته شده، `skip`»**. <span dir='ltr'>`continue`</span> = «برو بعدی».</span> </span>|
| <span dir='ltr'>`reminder.status = EmailReminder.Status.DISPATCHED`</span> |<span dir='rtl'> <span dir='rtl'>• «علامت `dispatched`».</span> </span>|
| <span dir='ltr'>`reminder.dispatched_at = now`</span> |<span dir='rtl'> <span dir='rtl'>• «زمان `dispatch`».</span> </span>|
| <span dir='ltr'>`reminder.save(update_fields=["status", "dispatched_at"])`</span> |<span dir='rtl'> <span dir='rtl'>• «ذخیره. فقط این دو فیلد».</span> </span>|
| <span dir='ltr'>`dispatch_reminder.delay(reminder.id)`</span> |<span dir='rtl'> <span dir='rtl'>• **«`Fan-out`: تسک بعدی»**. <span dir='ltr'>`.delay()`</span> = «بفرست و برگرد».</span> </span>|
| <span dir='ltr'>`count += 1`</span> |<span dir='rtl'> <span dir='rtl'>• «شمارنده».</span> </span>|
| <span dir='ltr'>`return f"Dispatched {count} due reminder(s)"`</span> |<span dir='rtl'> <span dir='rtl'>• «پیام».</span> </span>|
| <span dir='ltr'>**`dispatch_reminder`**</span> |<span dir='rtl'> <span dir='rtl'>• «تسک `Fan-out`».</span> </span>|
| <span dir='ltr'>`@shared_task(bind=True)`</span> |<span dir='rtl'> <span dir='rtl'>• «دکوراتور». <span dir='ltr'>`bind=True`</span> = «`self` برای دسترسی به `request`».</span> </span>|
| <span dir='ltr'>`def dispatch_reminder(self, reminder_id: int) -> str:`</span> |<span dir='rtl'> <span dir='rtl'>• «تسک `Fan-out`».</span> </span>|
| <span dir='ltr'>`from django.contrib.auth.models import User`</span> |<span dir='rtl'> <span dir='rtl'>• «import داخل تابع» — جلوگیری از `circular import`.</span> </span>|
| <span dir='ltr'>`try: reminder = EmailReminder.objects.select_related("lesson__course").get(pk=reminder_id)`</span> |<span dir='rtl'> <span dir='rtl'>• «یادآور رو بگیر». <span dir='ltr'>`select_related("lesson__course")`</span> = «`JOIN` برای FKها» (بهینه‌سازی کوئری).</span> </span>|
| <span dir='ltr'>`except EmailReminder.DoesNotExist: return ...`</span> |<span dir='rtl'> <span dir='rtl'>• «اگه نبود، برگرد».</span> </span>|
| <span dir='ltr'>`students = list(User.objects.filter(enrollments__course=reminder.lesson.course).distinct())`</span> |<span dir='rtl'> <span dir='rtl'>• **«دانشجوهای ثبت‌نام‌شده توی این دوره»**. `enrollments__course` = «از طریق `Enrollment` به `Course`». <span dir='ltr'>`distinct()`</span> = «حذف تکراری‌ها».</span> </span>|
| <span dir='ltr'>`if not students:`</span> |<span dir='rtl'> <span dir='rtl'>• «اگه هیچ دانشجویی نبود...».</span> </span>|
| <span dir='ltr'>`reminder.status = EmailReminder.Status.FINISHED`</span> |<span dir='rtl'> <span dir='rtl'>• «...مستقیم `finished`».</span> </span>|
| <span dir='ltr'>`stats.start(reminder_id, total=len(students))`</span> |<span dir='rtl'> <span dir='rtl'>• **«شروع آمار»**. `Redis Hash`.</span> </span>|
| <span dir='ltr'>`header = [send_email_to_student.s(reminder_id, s.id) for s in students]`</span> |<span dir='rtl'> <span dir='rtl'>• **«<span dir='ltr'>`.s`</span> = signature»**. لیست تسک‌های بدون اجرا.</span> </span>|
| <span dir='ltr'>`chord(header)(finalize_reminder.s(reminder_id))`</span> |<span dir='rtl'> <span dir='rtl'>• **«`Chord`: همه‌ی `header`، بعد `callback`»**. <span dir='ltr'>`finalize_reminder`</span> بعد از همه اجرا می‌شه. `results` = لیست خروجی‌ها.</span> </span>|
| <span dir='ltr'>`return f"Dispatched reminder {reminder_id} to {len(students)} students"`</span> |<span dir='rtl'> <span dir='rtl'>• «پیام».</span> </span>|
| <span dir='ltr'>**`finalize_reminder`**</span> |<span dir='rtl'> <span dir='rtl'>• «<span dir='ltr'>`callback`</span> <span dir='ltr'>`chord`</span>». <span dir='ltr'>`results`</span> = «لیست خروجی همه‌ی `send_email_to_student`ها».</span> </span>|
| <span dir='ltr'>`@shared_task def finalize_reminder(results, reminder_id: int) -> str:`</span> |<span dir='rtl'> <span dir='rtl'>• «<span dir='ltr'>`callback`</span> <span dir='ltr'>`chord`</span>».</span> </span>|
| <span dir='ltr'>`try: reminder = EmailReminder.objects.get(pk=reminder_id)`</span> |<span dir='rtl'> <span dir='rtl'>• «یادآور رو بگیر».</span> </span>|
| <span dir='ltr'>`except EmailReminder.DoesNotExist: return ...`</span> |<span dir='rtl'> <span dir='rtl'>• «اگه نبود، برگرد».</span> </span>|
| <span dir='ltr'>`reminder.status = EmailReminder.Status.FINISHED`</span> |<span dir='rtl'> <span dir='rtl'>• «علامت `finished`».</span> </span>|
| <span dir='ltr'>`reminder.finished_at = timezone.now()`</span> |<span dir='rtl'> <span dir='rtl'>• «زمان پایان».</span> </span>|
| <span dir='ltr'>`reminder.save(update_fields=["status", "finished_at"])`</span> |<span dir='rtl'> <span dir='rtl'>• «ذخیره».</span> </span>|
| <span dir='ltr'>`stats.finish(reminder_id)`</span> |<span dir='rtl'> <span dir='rtl'>• «پایان آمار».</span> </span>|
| <span dir='ltr'>`return f"Reminder {reminder_id} finished"`</span> |<span dir='rtl'> <span dir='rtl'>• «پیام».</span> </span>|
| <span dir='ltr'>**`send_email_to_student`**</span> |<span dir='rtl'> <span dir='rtl'>• «تسک ارسال».</span> </span>|
| <span dir='ltr'>`@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3, retry_backoff=True, acks_late=True)`</span> |<span dir='rtl'> <span dir='rtl'>• **«دکوراتور تسک»**.</span><br> <span dir='rtl'>• <span dir='ltr'>`bind=True`</span> = «`self` برای دسترسی به `request`».</span><br> <span dir='rtl'>• <span dir='ltr'>`autoretry_for=(Exception,)`</span> = «اگه هر خطایی، `retry`».</span><br> <span dir='rtl'>• `max_retries=3` = «حداکثر ۳ بار».</span><br> <span dir='rtl'>• `retry_backoff=True` = «بین تلاش‌ها فاصله».</span><br> <span dir='rtl'>• `acks_late=True` = «تأیید بعد از اجرا».</span> </span>|
| <span dir='ltr'>`def send_email_to_student(self, reminder_id: int, student_id: int) -> str:`</span> |<span dir='rtl'> <span dir='rtl'>• «تسک ارسال».</span> </span>|
| <span dir='ltr'>`from django.contrib.auth.models import User`</span> |<span dir='rtl'> <span dir='rtl'>• «import داخل تابع».</span> </span>|
| <span dir='ltr'>`if not rate_limit.allow_request("email"): raise Exception("Rate limit hit — will retry")`</span> |<span dir='rtl'> <span dir='rtl'>• **«اگه `Rate Limit` خورد، `exception`»**. <span dir='ltr'>`autoretry_for`</span> می‌گیره‌ش و `retry` می‌کنه.</span> </span>|
| <span dir='ltr'>`try: reminder = ...; student = ...`</span> |<span dir='rtl'> <span dir='rtl'>• «هر دو رو بگیر».</span> </span>|
| <span dir='ltr'>`except (EmailReminder.DoesNotExist, User.DoesNotExist): return ...`</span> |<span dir='rtl'> <span dir='rtl'>• «اگه هرکدوم نبود، برگرد».</span> </span>|
| <span dir='ltr'>`sent_email, _ = SentEmail.objects.get_or_create(reminder=reminder, student=student, defaults={"status": SentEmail.Status.PENDING})`</span> |<span dir='rtl'> <span dir='rtl'>• **«Idempotency»**. اگه بود، بگیر. اگه نبود، بساز. `_` = «<span dir='ltr'>`created`</span> رو نمی‌خوام».</span> </span>|
| <span dir='ltr'>`if sent_email.status == SentEmail.Status.SENT: return ...`</span> |<span dir='rtl'> <span dir='rtl'>• **«اگه قبلاً فرستاده شده، `skip`»**. ایمیل دوباره نمی‌ره.</span> </span>|
| <span dir='ltr'>`body = _render_template(reminder.body_template, student, reminder)`</span> |<span dir='rtl'> <span dir='rtl'>• «متن ایمیل رندرشده».</span> </span>|
| <span dir='ltr'>`subject = _render_template(reminder.subject, student, reminder)`</span> |<span dir='rtl'> <span dir='rtl'>• «موضوع رندرشده».</span> </span>|
| <span dir='ltr'>`send_mail(subject=subject, message=body, from_email=None, recipient_list=[student.email], fail_silently=False)`</span> |<span dir='rtl'> <span dir='rtl'>• **«ارسال ایمیل»**.</span><br> <span dir='rtl'>• `from_email=None` = «از `DEFAULT_FROM_EMAIL`».</span><br> <span dir='rtl'>• `fail_silently=False` = «اگه خطا، `exception` بنداز».</span> </span>|
| <span dir='ltr'>`sent_email.status = SentEmail.Status.SENT`</span> |<span dir='rtl'> <span dir='rtl'>• «موفق».</span> </span>|
| <span dir='ltr'>`sent_email.sent_at = timezone.now()`</span> |<span dir='rtl'> <span dir='rtl'>• «زمان».</span> </span>|
| <span dir='ltr'>`sent_email.save(update_fields=["status", "sent_at"])`</span> |<span dir='rtl'> <span dir='rtl'>• «ذخیره».</span> </span>|
| <span dir='ltr'>`stats.increment(reminder_id, "sent")`</span> |<span dir='rtl'> <span dir='rtl'>• «شمارنده‌ی `sent` +۱».</span> </span>|
| <span dir='ltr'>`return f"Sent to {student.email}"`</span> |<span dir='rtl'> <span dir='rtl'>• «پیام».</span> </span>|
| <span dir='ltr'>`except Exception as exc:`</span> |<span dir='rtl'> <span dir='rtl'>• «اگه خطا...».</span> </span>|
| <span dir='ltr'>`sent_email.status = SentEmail.Status.FAILED`</span> |<span dir='rtl'> <span dir='rtl'>• «...ناموفق».</span> </span>|
| <span dir='ltr'>`sent_email.error = str(exc)[:500]`</span> |<span dir='rtl'> <span dir='rtl'>• «...متن خطا (برش ۵۰۰ کاراکتر)».</span> </span>|
| <span dir='ltr'>`sent_email.save(update_fields=["status", "error"])`</span> |<span dir='rtl'> <span dir='rtl'>• «ذخیره».</span> </span>|
| <span dir='ltr'>`stats.increment(reminder_id, "failed")`</span> |<span dir='rtl'> <span dir='rtl'>• «شمارنده‌ی `failed` +۱».</span> </span>|
| <span dir='ltr'>`raise`</span> |<span dir='rtl'> <span dir='rtl'>• «باز `raise` کن» — `autoretry` می‌گیره‌ش.</span> </span>|
| <span dir='ltr'>**`push_failure_to_dlq`**</span> |<span dir='rtl'> <span dir='rtl'>• «تابع `DLQ`».</span> </span>|
| <span dir='ltr'>`def push_failure_to_dlq(task_name: str, task_id: str, exc: Exception) -> None:`</span> |<span dir='rtl'> <span dir='rtl'>• «تابع `DLQ`».</span> </span>|
| <span dir='ltr'>`from .services.redis_client import get_redis`</span> |<span dir='rtl'> <span dir='rtl'>• «import داخل تابع» — جلوگیری از `circular`.</span> </span>|
| <span dir='ltr'>`client = get_redis()`</span> |<span dir='rtl'> <span dir='rtl'>• «اتصال».</span> </span>|
| <span dir='ltr'>`client.lpush("lms:dlq", f"{task_name}\|{task_id}\|{type(exc).__name__}: {exc}")`</span> |<span dir='rtl'> <span dir='rtl'>• **«`LPUSH` = اضافه به ابتدای لیست»**. `dlq` = «صف نامه‌های مرده». `\|` = «جداکننده». <span dir='ltr'>`type(exc).__name__`</span> = «اسم کلاس خطا».</span> </span>|
| <span dir='ltr'>`client.ltrim("lms:dlq", 0, 499)`</span> |<span dir='rtl'> <span dir='rtl'>• **«فقط ۵۰۰ تای آخر»**. جلوگیری از پر شدن `Redis`.</span> </span>|
| <span dir='ltr'>`except Exception: logger.exception(...)`</span> |<span dir='rtl'> <span dir='rtl'>• «اگه خطا، لاگ کن». `logger.exception` = «لاگ + `traceback`».</span> </span>|

</div>

<div align='right' dir='rtl'>

> 🔍 **مفهوم: Chord**
>
> <span dir='rtl'>**<span dir='ltr'>Chord</span>** = «<span dir='ltr'>`group`</span> + <span dir='ltr'>`callback`</span>».</span> <br>
>
> <span dir='rtl'>**مثال روزمره:** هم‌زمان ۳ تا ماشین لباس‌شویی رو روشن کن، وقتی همه تموم شد، خشک کن.</span> <br>

> 🔍 **مفهوم: <span dir='ltr'>`.s()`</span> = signature**
>
> <span dir='rtl'>**<span dir='ltr'>`.s()`</span>** = «ساخت امضا» = «ساخت تسک **بدون** اجرا».</span> <br>
>
> <span dir='rtl'>**<span dir='ltr'>`.delay()`</span>** = «هم بساز، هم به صف بفرست».</span> <br>
> <span dir='rtl'>**<span dir='ltr'>`.s()`</span>** = «فقط بساز» (برای `Canvas`).</span> <br>

> 🔍 **مفهوم: `select_related` و `prefetch_related`**
>
> <span dir='rtl'>**مشکل N+1:** اگه ۱۰۰ پروفایل داشته باشی و برای هرکدوم `profile.user` رو بخونی، **۱۰۱ کوئری** به `DB` می‌زنی.</span> <br>
>
> <span dir='rtl'>**راه‌حل:** `select_related` برای FK، <span dir='ltr'>`prefetch_related`</span> برای <span dir='ltr'>M2M</span>. **۱-۲ کوئری به‌جای ۱۰۱.**</span> <br>

</div>

---

### 🔹 فایل ۱۸: `lms/forms.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** **فرم زمان‌بندی یادآور**. مدرس از داشبورد خودش این فرم رو پر می‌کنه.</span> <br>

</div>

```python
"""Forms for the LMS dashboards."""

from django import forms

from .models import EmailReminder


class ReminderForm(forms.ModelForm):
    """Teacher form to schedule a reminder for one of their lessons."""

    class Meta:
        model = EmailReminder
        fields = ["name", "send_at", "subject", "body_template"]
        widgets = {
            "send_at": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "body_template": forms.Textarea(attrs={"rows": 6}),
        }
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from django import forms`</span> |<span dir='rtl'> <span dir='rtl'>• «ابزار فرم».</span> </span>|
| <span dir='ltr'>`from .models import EmailReminder`</span> |<span dir='rtl'> <span dir='rtl'>• «مدل `EmailReminder`».</span> </span>|
| <span dir='ltr'>`class ReminderForm(forms.ModelForm):`</span> |<span dir='rtl'> <span dir='rtl'>• **«فرم از روی مدل»**. `ModelForm` = «خودکار فیلدها رو از مدل بساز».</span> </span>|
| <span dir='ltr'>`class Meta:`</span> |<span dir='rtl'> <span dir='rtl'>• «تنظیمات فرم».</span> </span>|
| <span dir='ltr'>`model = EmailReminder`</span> |<span dir='rtl'> <span dir='rtl'>• «از کدوم مدل؟».</span> </span>|
| <span dir='ltr'>`fields = ["name", "send_at", "subject", "body_template"]`</span> |<span dir='rtl'> <span dir='rtl'>• «کدوم فیلدها توی فرم باشن؟».</span> </span>|
| <span dir='ltr'>`widgets = {"send_at": forms.DateTimeInput(attrs={"type": "datetime-local"})}`</span> |<span dir='rtl'> <span dir='rtl'>• «ظاهر فیلد تاریخ: `datetime-local`» (یه <span dir='ltr'>`input`</span> <span dir='ltr'>`HTML5`</span>).</span> </span>|
| <span dir='ltr'>`"body_template": forms.Textarea(attrs={"rows": 6})`</span> |<span dir='rtl'> <span dir='rtl'>• «ظاهر فیلد متن: `textarea` با ۶ ردیف».</span> </span>|

</div>

---

### 🔹 فایل ۱۹: `lms/views.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** **داشبوردهای شخصی‌سازی‌شده‌ی نقش‌محور**. این فایل مسئول «کاربر نهایی چه چیزی می‌بینه و چه کاری می‌تونه بکنه».</span> <br>
<span dir='rtl'>**🎯 هدف هر ویو:**</span> <br>
<span dir='rtl'>• **`dashboard`** — داشبورد دانشجو: دوره‌های ثبت‌نام‌شده + `deadline`های آینده.</span> <br>
<span dir='rtl'>• **`teacher_dashboard`** — داشبورد مدرس: دوره‌های خودش + همه‌ی یادآورها.</span> <br>
<span dir='rtl'>• **`lesson_reminders`** — فرم زمان‌بندی + لیست یادآورهای یه درس + آمار زنده.</span> <br>
<span dir='rtl'>• **`course_list`** — لیست دوره‌های `published` + دکمه‌ی ثبت‌نام.</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`enroll`</span>** — `POST`: ثبت‌نام در دوره.</span> <br>

</div>

```python
"""Custom dashboards: student, teacher, course detail, enrollment."""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.decorators import role_required

from .forms import ReminderForm
from .models import Course, EmailReminder, Enrollment, Lesson
from .services import stats


@role_required("student", "teacher")
def dashboard(request):
    """Student dashboard: enrolled courses + upcoming deadlines."""
    enrollments = Enrollment.objects.filter(student=request.user).select_related("course")
    upcoming_lessons = Lesson.objects.filter(
        course__in=[e.course for e in enrollments],
        deadline_at__gte=timezone.now(),
        is_published=True,
    ).select_related("course").order_by("deadline_at")[:10]

    return render(
        request,
        "lms/student_dashboard.html",
        {"enrollments": enrollments, "upcoming_lessons": upcoming_lessons},
    )


@role_required("teacher")
def teacher_dashboard(request):
    """Teacher dashboard: own courses + all reminders across them."""
    courses = Course.objects.filter(instructor=request.user)
    reminders = EmailReminder.objects.filter(
        lesson__course__instructor=request.user
    ).select_related("lesson__course").order_by("send_at")

    return render(
        request,
        "lms/teacher_dashboard.html",
        {"courses": courses, "reminders": reminders},
    )


@role_required("teacher")
def lesson_reminders(request, lesson_id: int):
    """Create + list reminders for a specific lesson (only own lessons)."""
    lesson = get_object_or_404(Lesson, pk=lesson_id, course__instructor=request.user)

    if request.method == "POST":
        form = ReminderForm(request.POST)
        if form.is_valid():
            reminder = form.save(commit=False)
            reminder.lesson = lesson
            reminder.save()
            messages.success(request, "Reminder scheduled.")
            return redirect("lms:lesson_reminders", lesson_id=lesson.id)
    else:
        form = ReminderForm()

    reminders = lesson.reminders.select_related("lesson").all()
    live_stats = {r.id: stats.get(r.id) for r in reminders if r.status != "pending"}

    return render(
        request,
        "lms/reminder_form.html",
        {
            "lesson": lesson,
            "form": form,
            "reminders": reminders,
            "live_stats": live_stats,
        },
    )


@role_required("student", "teacher")
def course_list(request):
    """Public list of published courses."""
    courses = Course.objects.filter(is_published=True).select_related("instructor")
    enrolled_ids = set(
        Enrollment.objects.filter(student=request.user).values_list("course_id", flat=True)
    )
    return render(
        request,
        "lms/course_list.html",
        {"courses": courses, "enrolled_ids": enrolled_ids},
    )


@role_required("student", "teacher")
def enroll(request, course_id: int):
    """POST: enroll the current student in a course."""
    if request.method != "POST":
        return redirect("lms:course_list")

    course = get_object_or_404(Course, pk=course_id, is_published=True)
    _, created = Enrollment.objects.get_or_create(student=request.user, course=course)
    if created:
        messages.success(request, f"Enrolled in {course.title}")
    else:
        messages.info(request, "Already enrolled.")
    return redirect("lms:course_list")
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from django.contrib import messages`</span> |<span dir='rtl'> <span dir='rtl'>• «پیام‌های `flash`» (پیام‌های سبز/آبی بالای صفحه).</span> </span>|
| <span dir='ltr'>`from django.contrib.auth.decorators import login_required`</span> |<span dir='rtl'> <span dir='rtl'>• «دکوراتور <span dir='ltr'>`@login_required`</span>» (اگرچه ما از <span dir='ltr'>`@role_required`</span> استفاده می‌کنیم که خودش این رو هم چک می‌کنه).</span> </span>|
| <span dir='ltr'>`from django.shortcuts import get_object_or_404, redirect, render`</span> |<span dir='rtl'> <span dir='rtl'>• <span dir='ltr'>`get_object_or_404`</span> = «گرفتن یا 404».</span><br> <span dir='rtl'>• `redirect` = «انتقال».</span><br> <span dir='rtl'>• `render` = «نمایش قالب».</span> </span>|
| <span dir='ltr'>`from django.utils import timezone`</span> |<span dir='rtl'> <span dir='rtl'>• «<span dir='ltr'>`timezone.now()`</span>».</span> </span>|
| <span dir='ltr'>`from accounts.decorators import role_required`</span> |<span dir='rtl'> <span dir='rtl'>• «دکوراتور نقش‌محور».</span> </span>|
| <span dir='ltr'>`from .forms import ReminderForm`</span> |<span dir='rtl'> <span dir='rtl'>• «فرم زمان‌بندی».</span> </span>|
| <span dir='ltr'>`from .models import Course, EmailReminder, Enrollment, Lesson`</span> |<span dir='rtl'> <span dir='rtl'>• «چهار مدل».</span> </span>|
| <span dir='ltr'>`from .services import stats`</span> |<span dir='rtl'> <span dir='rtl'>• «سرویس آمار `Redis`».</span> </span>|
| <span dir='ltr'>**`dashboard`**</span> |<span dir='rtl'> <span dir='rtl'>• «ویو داشبورد».</span> </span>|
| <span dir='ltr'>`@role_required("student", "teacher")`</span> |<span dir='rtl'> <span dir='rtl'>• «فقط دانشجو یا مدرس» (سوپریوزر `bypass`).</span> </span>|
| <span dir='ltr'>`def dashboard(request):`</span> |<span dir='rtl'> <span dir='rtl'>• «ویو داشبورد».</span> </span>|
| <span dir='ltr'>`enrollments = Enrollment.objects.filter(student=request.user).select_related("course")`</span> |<span dir='rtl'> <span dir='rtl'>• **«ثبت‌نام‌های این کاربر»**. <span dir='ltr'>`select_related("course")`</span> = «`JOIN` برای FK <span dir='ltr'>`course`</span>».</span> </span>|
| <span dir='ltr'>`upcoming_lessons = Lesson.objects.filter(...)`</span> |<span dir='rtl'> <span dir='rtl'>• «درس‌های آینده».</span> </span>|
| <span dir='ltr'>`course__in=[e.course for e in enrollments]`</span> |<span dir='rtl'> <span dir='rtl'>• «فقط درس‌های دوره‌هایی که کاربر توشونه». <span dir='ltr'>`__in`</span> = «توی این لیست».</span> </span>|
| <span dir='ltr'>`deadline_at__gte=timezone.now()`</span> |<span dir='rtl'> <span dir='rtl'>• «فقط آینده». `gte` = «بزرگ‌تر یا مساوی».</span> </span>|
| <span dir='ltr'>`is_published=True`</span> |<span dir='rtl'> <span dir='rtl'>• «فقط منتشرشده».</span> </span>|
| <span dir='ltr'>`.order_by("deadline_at")[:10]`</span> |<span dir='rtl'> <span dir='rtl'>• «مرتب بر اساس `deadline`، فقط ۱۰ تای اول».</span> </span>|
| <span dir='ltr'>`return render(request, "lms/student_dashboard.html", {...})`</span> |<span dir='rtl'> <span dir='rtl'>• «نمایش قالب با `context`».</span> </span>|
| <span dir='ltr'>**`teacher_dashboard`**</span> |<span dir='rtl'> <span dir='rtl'>• «داشبورد مدرس».</span> </span>|
| <span dir='ltr'>`@role_required("teacher")`</span> |<span dir='rtl'> <span dir='rtl'>• «فقط مدرس».</span> </span>|
| <span dir='ltr'>`courses = Course.objects.filter(instructor=request.user)`</span> |<span dir='rtl'> <span dir='rtl'>• «دوره‌های خود مدرس».</span> </span>|
| <span dir='ltr'>`reminders = EmailReminder.objects.filter(lesson__course__instructor=request.user).select_related("lesson__course").order_by("send_at")`</span> |<span dir='rtl'> <span dir='rtl'>• **«همه‌ی یادآورهای دوره‌های این مدرس»**. <span dir='ltr'>`lesson__course__instructor`</span> = «از طریق <span dir='ltr'>`Lesson`</span> ← <span dir='ltr'>`Course`</span> ← <span dir='ltr'>`instructor`</span>».</span> </span>|
| <span dir='ltr'>**`lesson_reminders`**</span> |<span dir='rtl'> <span dir='rtl'>• «ویو فرم یادآور». `lesson_id` = «شناسه‌ی درس از `URL`».</span> </span>|
| <span dir='ltr'>`@role_required("teacher")`</span> |<span dir='rtl'> <span dir='rtl'>• «فقط مدرس».</span> </span>|
| <span dir='ltr'>`def lesson_reminders(request, lesson_id: int):`</span> |<span dir='rtl'> <span dir='rtl'>• «ویو فرم یادآور».</span> </span>|
| <span dir='ltr'>`lesson = get_object_or_404(Lesson, pk=lesson_id, course__instructor=request.user)`</span> |<span dir='rtl'> <span dir='rtl'>• **«درس رو بگیر، ولی فقط اگه مدرسش خود کاربر باشه»**. این محافظت مهمه — مدرس A نباید بتونه یادآور درس مدرس B رو ببینه.</span> </span>|
| <span dir='ltr'>`if request.method == "POST":`</span> |<span dir='rtl'> <span dir='rtl'>• «اگه فرم فرستاده».</span> </span>|
| <span dir='ltr'>`form = ReminderForm(request.POST)`</span> |<span dir='rtl'> <span dir='rtl'>• «فرم رو از داده‌ها بساز».</span> </span>|
| <span dir='ltr'>`if form.is_valid():`</span> |<span dir='rtl'> <span dir='rtl'>• «اگه معتبر».</span> </span>|
| <span dir='ltr'>`reminder = form.save(commit=False)`</span> |<span dir='rtl'> <span dir='rtl'>• **«ذخیره نکن، فقط شیء رو بساز»**. `commit=False` = «بدون ذخیره».</span> </span>|
| <span dir='ltr'>`reminder.lesson = lesson`</span> |<span dir='rtl'> <span dir='rtl'>• **«درس رو تنظیم کن»**. چون توی فرم نبود (باید خودکار پر می‌شد).</span> </span>|
| <span dir='ltr'>`reminder.save()`</span> |<span dir='rtl'> <span dir='rtl'>• «حالا ذخیره کن».</span> </span>|
| <span dir='ltr'>`messages.success(request, "Reminder scheduled.")`</span> |<span dir='rtl'> <span dir='rtl'>• «پیام سبز».</span> </span>|
| <span dir='ltr'>`return redirect("lms:lesson_reminders", lesson_id=lesson.id)`</span> |<span dir='rtl'> <span dir='rtl'>• «برگرد به همین صفحه».</span> </span>|
| <span dir='ltr'>`else: form = ReminderForm()`</span> |<span dir='rtl'> <span dir='rtl'>• «`GET`: فرم خالی».</span> </span>|
| <span dir='ltr'>`reminders = lesson.reminders.select_related("lesson").all()`</span> |<span dir='rtl'> <span dir='rtl'>• «همه‌ی یادآورهای این درس». `lesson.reminders` = «<span dir='ltr'>`related_name`</span>».</span> </span>|
| <span dir='ltr'>`live_stats = {r.id: stats.get(r.id) for r in reminders if r.status != "pending"}`</span> |<span dir='rtl'> <span dir='rtl'>• **«آمار زنده»**. برای هر یادآوری که شروع شده، از `Redis Hash` بخون.</span> </span>|
| <span dir='ltr'>**`course_list`**</span> |<span dir='rtl'> <span dir='rtl'>• «فقط دانشجو یا مدرس».</span> </span>|
| <span dir='ltr'>`@role_required("student", "teacher")`</span> |<span dir='rtl'> <span dir='rtl'>• «فقط دانشجو یا مدرس».</span> </span>|
| <span dir='ltr'>`courses = Course.objects.filter(is_published=True).select_related("instructor")`</span> |<span dir='rtl'> <span dir='rtl'>• «دوره‌های منتشرشده».</span> </span>|
| <span dir='ltr'>`enrolled_ids = set(Enrollment.objects.filter(student=request.user).values_list("course_id", flat=True))`</span> |<span dir='rtl'> <span dir='rtl'>• **«ID دوره‌هایی که کاربر توشونه»**. <span dir='ltr'>`values_list("course_id", flat=True)`</span> = «فقط ستون `course_id`». <span dir='ltr'>`set()`</span> = «بدون تکرار».</span> </span>|
| <span dir='ltr'>**`enroll`**</span> |<span dir='rtl'> <span dir='rtl'>• «ویو ثبت‌نام».</span> </span>|
| <span dir='ltr'>`@role_required("student", "teacher")`</span> |<span dir='rtl'> <span dir='rtl'>• «فقط دانشجو یا مدرس».</span> </span>|
| <span dir='ltr'>`def enroll(request, course_id: int):`</span> |<span dir='rtl'> <span dir='rtl'>• «ویو ثبت‌نام».</span> </span>|
| <span dir='ltr'>`if request.method != "POST": return redirect("lms:course_list")`</span> |<span dir='rtl'> <span dir='rtl'>• «فقط `POST`». <span dir='ltr'>`!=`</span> = «نابرابر».</span> </span>|
| <span dir='ltr'>`course = get_object_or_404(Course, pk=course_id, is_published=True)`</span> |<span dir='rtl'> <span dir='rtl'>• «دوره رو بگیر».</span> </span>|
| <span dir='ltr'>`_, created = Enrollment.objects.get_or_create(student=request.user, course=course)`</span> |<span dir='rtl'> <span dir='rtl'>• **«Idempotent ثبت‌نام»**. اگه بود، بگیر. اگه نبود، بساز. `_` = «شیء رو نمی‌خوام».</span> </span>|
| <span dir='ltr'>`if created: messages.success(request, f"Enrolled in {course.title}")`</span> |<span dir='rtl'> <span dir='rtl'>• «اگه تازه ثبت‌نام کرد، پیام سبز».</span> </span>|
| <span dir='ltr'>`else: messages.info(request, "Already enrolled.")`</span> |<span dir='rtl'> <span dir='rtl'>• «اگه قبلاً بود، پیام آبی».</span> </span>|
| <span dir='ltr'>`return redirect("lms:course_list")`</span> |<span dir='rtl'> <span dir='rtl'>• «برگرد به لیست».</span> </span>|

</div>

---

### 🔹 فایل ۲۰: `lms/urls.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** نقشه‌ی `URL`های اپ `lms` با **<span dir='ltr'>`namespace`</span> <span dir='ltr'>`lms`</span>**.</span> <br>

</div>

```python
from django.urls import path

from . import views

app_name = "lms"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("teacher/", views.teacher_dashboard, name="teacher_dashboard"),
    path("teacher/lessons/<int:lesson_id>/reminders/", views.lesson_reminders, name="lesson_reminders"),
    path("courses/", views.course_list, name="course_list"),
    path("courses/<int:course_id>/enroll/", views.enroll, name="enroll"),
]
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from django.urls import path`</span> |<span dir='rtl'> <span dir='rtl'>• «تابع `path`».</span> </span>|
| <span dir='ltr'>`from . import views`</span> |<span dir='rtl'> <span dir='rtl'>• «ویوها».</span> </span>|
| <span dir='ltr'>`app_name = "lms"`</span> |<span dir='rtl'> <span dir='rtl'>• **«`namespace`»**. برای <span dir='ltr'>`{% url 'lms:dashboard' %}`</span>.</span> </span>|
| <span dir='ltr'>`path("", views.dashboard, name="dashboard")`</span> |<span dir='rtl'> <span dir='rtl'>• «<span dir='ltr'>`/`</span> ← داشبورد دانشجو».</span> </span>|
| <span dir='ltr'>`path("teacher/", views.teacher_dashboard, name="teacher_dashboard")`</span> |<span dir='rtl'> <span dir='rtl'>• «<span dir='ltr'>`/teacher/`</span> ← داشبورد مدرس».</span> </span>|
| <span dir='ltr'>`path("teacher/lessons/<int:lesson_id>/reminders/", views.lesson_reminders, name="lesson_reminders")`</span> |<span dir='rtl'> <span dir='rtl'>• «<span dir='ltr'>`/teacher/lessons/<id>/reminders/`</span> ← فرم یادآور». <span dir='ltr'>`<int:lesson_id>`</span> = «پارامتر عدد صحیح».</span> </span>|
| <span dir='ltr'>`path("courses/", views.course_list, name="course_list")`</span> |<span dir='rtl'> <span dir='rtl'>• «<span dir='ltr'>`/courses/`</span> ← لیست دوره‌ها».</span> </span>|
| <span dir='ltr'>`path("courses/<int:course_id>/enroll/", views.enroll, name="enroll")`</span> |<span dir='rtl'> <span dir='rtl'>• «<span dir='ltr'>`/courses/<id>/enroll/`</span> ← ثبت‌نام».</span> </span>|

</div>

---

### 🔹 فایل ۲۱: `lms/templates/lms/base.html`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** **قالب پایه**. هدر + ناوبری + `footer`. **لینک‌های نقش‌محور:** اگه کاربر مدرس یا سوپریوزر باشه، لینک «Teacher» نشون داده می‌شه.</span> <br>

</div>

```html
{% load static %}
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{% block title %}LMS{% endblock %}</title>
  <link rel="stylesheet" href="{% static 'lms/css/lms.css' %}">
</head>
<body>
  <header class="topbar">
    <a href="{% url 'lms:dashboard' %}" class="brand">LMS</a>
    <nav>
      {% if user.is_authenticated %}
        <a href="{% url 'lms:course_list' %}">Courses</a>
        {% if user.profile.role == "teacher" or user.is_superuser %}
          <a href="{% url 'lms:teacher_dashboard' %}">Teacher</a>
        {% endif %}
        <span class="muted">{{ user.username }} ({{ user.profile.role|default:"?" }})</span>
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
  <footer class="footer"><small>Lesson 19 — LMS Email Scheduler</small></footer>
</body>
</html>
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`{% load static %}`</span> |<span dir='rtl'> <span dir='rtl'>• «کتابخونه‌ی `static`». برای <span dir='ltr'>`{% static %}`</span>.</span> </span>|
| <span dir='ltr'>`<!doctype html>`</span> |<span dir='rtl'> <span dir='rtl'>• «به مرورگر بگو `HTML5` است».</span> </span>|
| <span dir='ltr'>`<html lang="en">`</span> |<span dir='rtl'> <span dir='rtl'>• «ریشه سند، زبان انگلیسی».</span> </span>|
| <span dir='ltr'>`<meta charset="utf-8">`</span> |<span dir='rtl'> <span dir='rtl'>• «کدگذاری `UTF-8`».</span> </span>|
| <span dir='ltr'>`<meta name="viewport" ...>`</span> |<span dir='rtl'> <span dir='rtl'>• «تنظیمات نمایش موبایل».</span> </span>|
| <span dir='ltr'>`<title>{% block title %}LMS{% endblock %}</title>`</span> |<span dir='rtl'> <span dir='rtl'>• «عنوان صفحه». `block` = «بلوک قابل جایگزینی».</span> </span>|
| <span dir='ltr'>`{% static 'lms/css/lms.css' %}`</span> |<span dir='rtl'> <span dir='rtl'>• **«مسیر فایل `CSS`»**. <span dir='ltr'>`Django`</span> به پوشه‌ی `static` هر اپ نگاه می‌کنه.</span> </span>|
| <span dir='ltr'>`<header class="topbar">`</span> |<span dir='rtl'> <span dir='rtl'>• «هدر».</span> </span>|
| <span dir='ltr'>`{% url 'lms:dashboard' %}`</span> |<span dir='rtl'> <span dir='rtl'>• **«`URL` معکوس»**. <span dir='ltr'>`namespace`</span> <span dir='ltr'>`lms`</span>، <span dir='ltr'>`name`</span> <span dir='ltr'>`dashboard`</span>.</span> </span>|
| <span dir='ltr'>`{% if user.is_authenticated %}`</span> |<span dir='rtl'> <span dir='rtl'>• «اگه کاربر لاگین کرده».</span> </span>|
| <span dir='ltr'>`{% if user.profile.role == "teacher" or user.is_superuser %}`</span> |<span dir='rtl'> <span dir='rtl'>• **«اگه نقش مدرسه یا سوپریوزره»**. لینک Teacher نشون داده می‌شه.</span> </span>|
| <span dir='ltr'>`{{ user.username }}`</span> |<span dir='rtl'> <span dir='rtl'>• «یوزرنیم».</span> </span>|
| <span dir='ltr'>`{{ user.profile.role\|default:"?" }}`</span> |<span dir='rtl'> <span dir='rtl'>• **«نقش کاربر»**. <span dir='ltr'>`\|default:"?"`</span> = «اگه پروفایل نداشت، <span dir='ltr'>`?`</span>».</span> </span>|
| <span dir='ltr'>`<form method="post" action="{% url 'logout' %}" class="inline">`</span> |<span dir='rtl'> <span dir='rtl'>• **«فرم `POST` برای `logout`»**. <span dir='ltr'>`Django 5+`</span> فقط `POST` قبول می‌کنه. <span dir='ltr'>`{% url 'logout' %}`</span> = «`URL` آماده‌ی `django.contrib.auth.urls`».</span> </span>|
| <span dir='ltr'>`{% csrf_token %}`</span> |<span dir='rtl'> <span dir='rtl'>• «توکن `CSRF`».</span> </span>|
| <span dir='ltr'>`<main class="container">`</span> |<span dir='rtl'> <span dir='rtl'>• «بخش محتوا».</span> </span>|
| <span dir='ltr'>`{% block content %}{% endblock %}`</span> |<span dir='rtl'> <span dir='rtl'>• «بلوک محتوا». قالب فرزند این رو پر می‌کنه.</span> </span>|
| <span dir='ltr'>`<footer class="footer">`</span> |<span dir='rtl'> <span dir='rtl'>• «پاورقی».</span> </span>|

</div>

---

### 🔹 فایل ۲۲: `lms/templates/lms/student_dashboard.html`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** نمایش دوره‌های ثبت‌نام‌شده + `deadline`های آینده.</span> <br>

</div>

```html
{% extends "lms/base.html" %}
{% block title %}Dashboard — LMS{% endblock %}
{% block content %}
<h1>My Courses</h1>
{% if enrollments %}
<ul class="list">
  {% for e in enrollments %}
    <li><strong>{{ e.course.title }}</strong> — by {{ e.course.instructor.username }}</li>
  {% endfor %}
</ul>
{% else %}
<p class="empty">No enrollments yet. <a href="{% url 'lms:course_list' %}">Browse courses</a>.</p>
{% endif %}

<h2>Upcoming Deadlines</h2>
{% if upcoming_lessons %}
<table class="table">
  <thead><tr><th>Lesson</th><th>Course</th><th>Deadline</th></tr></thead>
  <tbody>
    {% for l in upcoming_lessons %}
      <tr>
        <td>{{ l.title }}</td>
        <td>{{ l.course.title }}</td>
        <td>{{ l.deadline_at|date:"Y-m-d H:i" }}</td>
      </tr>
    {% endfor %}
  </tbody>
</table>
{% else %}
<p class="empty">No upcoming deadlines.</p>
{% endif %}
{% endblock %}
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`{% extends "lms/base.html" %}`</span> |<span dir='rtl'> <span dir='rtl'>• «از قالب پایه ارث ببر».</span> </span>|
| <span dir='ltr'>`{% block title %}Dashboard — LMS{% endblock %}`</span> |<span dir='rtl'> <span dir='rtl'>• «عنوان».</span> </span>|
| <span dir='ltr'>`{% block content %}`</span> |<span dir='rtl'> <span dir='rtl'>• «شروع بلوک محتوا».</span> </span>|
| <span dir='ltr'>`<h1>My Courses</h1>`</span> |<span dir='rtl'> <span dir='rtl'>• «عنوان اصلی».</span> </span>|
| <span dir='ltr'>`{% if enrollments %}`</span> |<span dir='rtl'> <span dir='rtl'>• «اگه ثبت‌نام داره».</span> </span>|
| <span dir='ltr'>`{% for e in enrollments %}`</span> |<span dir='rtl'> <span dir='rtl'>• «حلقه روی ثبت‌نام‌ها».</span> </span>|
| <span dir='ltr'>`{{ e.course.title }}`</span> |<span dir='rtl'> <span dir='rtl'>• «عنوان دوره».</span> </span>|
| <span dir='ltr'>`{{ e.course.instructor.username }}`</span> |<span dir='rtl'> <span dir='rtl'>• «نام مدرس».</span> </span>|
| <span dir='ltr'>`{% else %}`</span> |<span dir='rtl'> <span dir='rtl'>• «اگه نه».</span> </span>|
| <span dir='ltr'>`<p class="empty">...`</span> |<span dir='rtl'> <span dir='rtl'>• «پیام خالی».</span> </span>|
| <span dir='ltr'>`<a href="{% url 'lms:course_list' %}">Browse courses</a>`</span> |<span dir='rtl'> <span dir='rtl'>• «لینک به لیست دوره‌ها».</span> </span>|
| <span dir='ltr'>`<h2>Upcoming Deadlines</h2>`</span> |<span dir='rtl'> <span dir='rtl'>• «عنوان بخش `deadline`ها».</span> </span>|
| <span dir='ltr'>`{% for l in upcoming_lessons %}`</span> |<span dir='rtl'> <span dir='rtl'>• «حلقه روی درس‌های آینده».</span> </span>|
| <span dir='ltr'>`{{ l.deadline_at\|date:"Y-m-d H:i" }}`</span> |<span dir='rtl'> <span dir='rtl'>• **«فرمت زمان»**. <span dir='ltr'>`\|date`</span> = فیلتر `Django`. خروجی: مثلاً <span dir='ltr'>`2026-12-24 18:37`</span>.</span> </span>|

</div>

---

### 🔹 فایل ۲۳: `lms/templates/lms/teacher_dashboard.html`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** دوره‌های مدرس + همه‌ی یادآورها.</span> <br>

</div>

```html
{% extends "lms/base.html" %}
{% block title %}Teacher — LMS{% endblock %}
{% block content %}
<h1>My Courses</h1>
{% if courses %}
<ul class="list">
  {% for c in courses %}
    <li>
      <strong>{{ c.title }}</strong> {% if not c.is_published %}<span class="badge">draft</span>{% endif %}
      — <a href="{% url 'lms:lesson_reminders' c.lessons.first.id %}">Reminders</a>
      {% if not c.lessons.first %} (no lessons yet){% endif %}
    </li>
  {% endfor %}
</ul>
{% else %}
<p class="empty">No courses yet. Create one in the admin.</p>
{% endif %}

<h2>All Reminders</h2>
{% if reminders %}
<table class="table">
  <thead><tr><th>Name</th><th>Lesson</th><th>Send at</th><th>Status</th></tr></thead>
  <tbody>
    {% for r in reminders %}
      <tr>
        <td>{{ r.name }}</td>
        <td>{{ r.lesson.title }}</td>
        <td>{{ r.send_at|date:"Y-m-d H:i" }}</td>
        <td><span class="badge badge-{{ r.status }}">{{ r.status }}</span></td>
      </tr>
    {% endfor %}
  </tbody>
</table>
{% else %}
<p class="empty">No reminders scheduled.</p>
{% endif %}
{% endblock %}
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`{% if not c.is_published %}`</span> |<span dir='rtl'> <span dir='rtl'>• «اگه منتشر نشده، `badge` درفت نشون بده».</span> </span>|
| <span dir='ltr'>`{% url 'lms:lesson_reminders' c.lessons.first.id %}`</span> |<span dir='rtl'> <span dir='rtl'>• **«لینک به یادآورهای اولین درس این دوره»**. <span dir='ltr'>`c.lessons.first`</span> = «اولین درس».</span> </span>|
| <span dir='ltr'>`{% if not c.lessons.first %}`</span> |<span dir='rtl'> <span dir='rtl'>• «اگه دوره درس نداره، پیام».</span> </span>|
| <span dir='ltr'>`badge badge-{{ r.status }}`</span> |<span dir='rtl'> <span dir='rtl'>• **«کلاس `CSS` پویا»**. مثلاً <span dir='ltr'>`badge-pending`</span>، <span dir='ltr'>`badge-finished`</span>.</span> </span>|

</div>

---

### 🔹 فایل ۲۴: `lms/templates/lms/reminder_form.html`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** **فرم زمان‌بندی + جدول یادآورها + آمار زنده**. مهم‌ترین صفحه‌ی داشبورد مدرس.</span> <br>

</div>

```html
{% extends "lms/base.html" %}
{% block title %}Reminders — {{ lesson.title }}{% endblock %}
{% block content %}
<h1>Reminders for “{{ lesson.title }}”</h1>
<p class="muted">Deadline: {{ lesson.deadline_at|date:"Y-m-d H:i" }}</p>

<h2>Schedule a new reminder</h2>
<form method="post" class="form">
  {% csrf_token %}
  {{ form.as_p }}
  <button type="submit" class="btn">Schedule</button>
</form>

<h2>Existing reminders</h2>
{% if reminders %}
<table class="table">
  <thead><tr><th>Name</th><th>Send at</th><th>Status</th><th>Stats</th></tr></thead>
  <tbody>
    {% for r in reminders %}
      <tr>
        <td>{{ r.name }}</td>
        <td>{{ r.send_at|date:"Y-m-d H:i" }}</td>
        <td><span class="badge badge-{{ r.status }}">{{ r.status }}</span></td>
        <td>
          {% with s=live_stats|default_if_none:"" %}
            {% for k, v in live_stats.items %}{% if k == r.id %}
              sent={{ v.sent|default:"0" }} / failed={{ v.failed|default:"0" }} / total={{ v.total|default:"?" }}
            {% endif %}{% endfor %}
          {% endwith %}
        </td>
      </tr>
    {% endfor %}
  </tbody>
</table>
{% else %}
<p class="empty">No reminders yet.</p>
{% endif %}
{% endblock %}
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`{% block title %}Reminders — {{ lesson.title }}{% endblock %}`</span> |<span dir='rtl'> <span dir='rtl'>• «عنوان پویا».</span> </span>|
| <span dir='ltr'>`<p class="muted">Deadline: {{ lesson.deadline_at\|date:"Y-m-d H:i" }}</p>`</span> |<span dir='rtl'> <span dir='rtl'>• «نمایش `deadline` با فرمت».</span> </span>|
| <span dir='ltr'>`<form method="post" class="form">`</span> |<span dir='rtl'> <span dir='rtl'>• «فرم `POST`».</span> </span>|
| <span dir='ltr'>`{% csrf_token %}`</span> |<span dir='rtl'> <span dir='rtl'>• «توکن `CSRF`».</span> </span>|
| <span dir='ltr'>`{{ form.as_p }}`</span> |<span dir='rtl'> <span dir='rtl'>• **«فرم با پاراگراف»**. `Django` خودش فیلدها رو می‌سازه.</span> </span>|
| <span dir='ltr'>`{% with s=live_stats\|default_if_none:"" %}`</span> |<span dir='rtl'> <span dir='rtl'>• **«متغیر موقت <span dir='ltr'>`s`</span>»**. `with` = «تعریف متغیر توی قالب». `default_if_none` = «اگه `None` بود، رشته خالی».</span> </span>|
| <span dir='ltr'>`{% for k, v in live_stats.items %}`</span> |<span dir='rtl'> <span dir='rtl'>• «حلقه روی `dict`». <span dir='ltr'>`k`</span> = «کلید» (ID یادآور)، `v` = «مقدار» (`dict` آمار).</span> </span>|
| <span dir='ltr'>`{% if k == r.id %}`</span> |<span dir='rtl'> <span dir='rtl'>• «اگه ID یادآور با کلید یکی بود».</span> </span>|
| <span dir='ltr'>`sent={{ v.sent\|default:"0" }}`</span> |<span dir='rtl'> <span dir='rtl'>• **«مقدار `sent`»**. <span dir='ltr'>`default`</span> = «اگه خالی، `0`».</span> </span>|

</div>

---

### 🔹 فایل ۲۵: `lms/templates/lms/course_list.html`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** لیست دوره‌های `published` + دکمه‌ی `Enroll`.</span> <br>

</div>

```html
{% extends "lms/base.html" %}
{% block title %}Courses — LMS{% endblock %}
{% block content %}
<h1>Courses</h1>
{% if courses %}
<table class="table">
  <thead><tr><th>Title</th><th>Instructor</th><th></th></tr></thead>
  <tbody>
    {% for c in courses %}
      <tr>
        <td>{{ c.title }}</td>
        <td>{{ c.instructor.username }}</td>
        <td>
          {% if c.id in enrolled_ids %}
            <span class="badge badge-sent">enrolled</span>
          {% else %}
            <form method="post" action="{% url 'lms:enroll' c.id %}" class="inline">
              {% csrf_token %}
              <button type="submit" class="btn">Enroll</button>
            </form>
          {% endif %}
        </td>
      </tr>
    {% endfor %}
  </tbody>
</table>
{% else %}
<p class="empty">No published courses.</p>
{% endif %}
{% endblock %}
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`{% if c.id in enrolled_ids %}`</span> |<span dir='rtl'> <span dir='rtl'>• **«اگه کاربر توی این دوره ثبت‌نام کرده»**. `in` = «عضو» (توی `set`).</span> </span>|
| <span dir='ltr'>`{% else %}`</span> |<span dir='rtl'> <span dir='rtl'>• «اگه نه».</span> </span>|
| <span dir='ltr'>`<form method="post" action="{% url 'lms:enroll' c.id %}">`</span> |<span dir='rtl'> <span dir='rtl'>• «فرم `POST` برای ثبت‌نام». <span dir='ltr'>`{% url 'lms:enroll' c.id %}`</span> = «`URL` با پارامتر».</span> </span>|

</div>

---

### 🔹 فایل ۲۶: `lms/templates/registration/login.html`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** قالب لاگین ساده (`Django` خودش فرم رو می‌سازه).</span> <br>

</div>

```html
{% extends "lms/base.html" %}
{% block title %}Log in — LMS{% endblock %}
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
| <span dir='ltr'>`{{ form.as_p }}`</span> |<span dir='rtl'> <span dir='rtl'>• **«فرم با پاراگراف»**. `Django` خودش فرم لاگین رو از `django.contrib.auth.urls` می‌سازه.</span> </span>|
| <span dir='ltr'>`{% csrf_token %}`</span> |<span dir='rtl'> <span dir='rtl'>• «توکن `CSRF`».</span> </span>|

</div>

---

### 🔹 فایل ۲۷: `lms/static/lms/css/lms.css`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** `CSS` خام برای استایل‌دهی. بدون `Bootstrap`، بدون `Tailwind`.</span> <br>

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
h1 { margin-top: 0; }
h2 { margin-top: 32px; }
.list { list-style: none; padding: 0; }
.list li { padding: 10px 14px; background: #fff; margin-bottom: 8px; border-radius: 6px; box-shadow: 0 1px 2px rgba(0,0,0,0.04); }
.table { width: 100%; border-collapse: collapse; background: #fff; border-radius: 8px; overflow: hidden; box-shadow: 0 1px 3px rgba(0,0,0,0.06); }
.table th, .table td { padding: 10px 14px; text-align: left; border-bottom: 1px solid #eef0f4; }
.table th { background: #f1f3f9; font-size: 0.85rem; text-transform: uppercase; color: #4a5060; }
.badge { display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 0.75rem; background: #e6f0ff; color: #1e40af; }
.badge-pending { background: #fff2cc; color: #8a6100; }
.badge-dispatched { background: #e0e7ff; color: #3730a3; }
.badge-finished, .badge-sent { background: #d4f5d5; color: #146b2c; }
.badge-failed { background: #fbd5d5; color: #7a1f1f; }
.btn { display: inline-block; padding: 6px 12px; border-radius: 6px; background: #1f2330; color: #fff; text-decoration: none; font-size: 0.9rem; border: none; cursor: pointer; }
.btn:hover { background: #363c52; }
.form { background: #fff; padding: 20px; border-radius: 8px; max-width: 560px; box-shadow: 0 1px 3px rgba(0,0,0,0.06); }
.form p { margin: 0 0 12px; }
.form input[type="text"], .form input[type="password"], .form input[type="datetime-local"], .form textarea { width: 100%; padding: 8px 10px; border: 1px solid #ccd2dd; border-radius: 6px; font: inherit; }
.empty { padding: 16px; background: #fff; border-radius: 8px; text-align: center; color: #6b7280; }
.footer { padding: 16px 24px; text-align: center; color: #6b7280; }
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`* { box-sizing: border-box; }`</span> |<span dir='rtl'> <span dir='rtl'>• «`border` و `padding` داخل `width` حساب».</span> </span>|
| <span dir='ltr'>`body { display: flex; flex-direction: column; min-height: 100vh; }`</span> |<span dir='rtl'> <span dir='rtl'>• «صفحه‌ی چسبناک به پایین».</span> </span>|
| <span dir='ltr'>`.container { flex: 1; ... }`</span> |<span dir='rtl'> <span dir='rtl'>• «`container` فضای باقی‌مونده رو پر کنه». `footer` می‌چسبه به پایین.</span> </span>|
| <span dir='ltr'>`.badge-pending { background: #fff2cc; ... }`</span> |<span dir='rtl'> <span dir='rtl'>• «زرد برای `pending`».</span> </span>|
| <span dir='ltr'>`.badge-finished { background: #d4f5d5; ... }`</span> |<span dir='rtl'> <span dir='rtl'>• «سبز برای `finished`».</span> </span>|
| <span dir='ltr'>`.badge-failed { background: #fbd5d5; ... }`</span> |<span dir='rtl'> <span dir='rtl'>• «قرمز برای `failed`».</span> </span>|
| <span dir='ltr'>`.btn:hover { ... }`</span> |<span dir='rtl'> <span dir='rtl'>• «رنگ دکمه وقتی موس روشه».</span> </span>|

</div>

---

### 🔹 فایل ۲۸: `lms/management/commands/seed_data.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** **داده‌ی دمو**. ۳ کاربر (<span dir='ltr'>`admin`</span>, <span dir='ltr'>`teacher1`</span>, <span dir='ltr'>`student1`</span>) + ۱ دوره + ۱ درس + ۱ ثبت‌نام + ۱ یادآور `due` در ۲ دقیقه.</span> <br>
<span dir='rtl'>**🎯 چرا ۲ دقیقه؟** برای تست `Beat` — کاربر ۲ دقیقه صبر می‌کنه تا `Beat` خودکار اجراش کنه.</span> <br>

</div>

```python
"""Seed demo data: users, course, enrollment, lesson, a reminder due soon."""

from datetime import timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from accounts.models import UserProfile
from lms.models import Course, EmailReminder, Enrollment, Lesson


class Command(BaseCommand):
    help = "Seed LMS demo data."

    def handle(self, *args, **options):
        admin, _ = User.objects.get_or_create(
            username="admin", defaults={"email": "admin@lms.local", "is_superuser": True, "is_staff": True}
        )
        admin.set_password("admin1234")
        admin.save()
        UserProfile.objects.update_or_create(user=admin, defaults={"role": "admin"})

        teacher, _ = User.objects.get_or_create(
            username="teacher1", defaults={"email": "teacher1@lms.local"}
        )
        teacher.set_password("teacher1234")
        teacher.save()
        UserProfile.objects.update_or_create(user=teacher, defaults={"role": "teacher"})

        student, _ = User.objects.get_or_create(
            username="student1", defaults={"email": "student1@lms.local"}
        )
        student.set_password("student1234")
        student.save()
        UserProfile.objects.update_or_create(user=student, defaults={"role": "student"})

        course, _ = Course.objects.update_or_create(
            slug="python-basics",
            defaults={
                "title": "Python Basics",
                "description": "Intro to Python",
                "instructor": teacher,
                "is_published": True,
            },
        )

        deadline = timezone.now() + timedelta(days=7)
        lesson, _ = Lesson.objects.get_or_create(
            course=course,
            title="Lesson 1: Variables",
            defaults={"deadline_at": deadline, "is_published": True},
        )

        Enrollment.objects.get_or_create(student=student, course=course)

        EmailReminder.objects.get_or_create(
            lesson=lesson,
            name="7 days before",
            defaults={
                "send_at": timezone.now() + timedelta(minutes=2),
                "subject": "Reminder: {{lesson_title}}",
                "body_template": (
                    "Hi {{student_name}},\n\n"
                    "This is a reminder for '{{lesson_title}}' in '{{course_title}}'. "
                    "Deadline: {{deadline}}.\n\nGood luck!"
                ),
                "status": EmailReminder.Status.PENDING,
            },
        )

        self.stdout.write(
            self.style.SUCCESS(
                "Seeded. Logins: admin/admin1234, teacher1/teacher1234, student1/student1234"
            )
        )
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from datetime import timedelta`</span> |<span dir='rtl'> <span dir='rtl'>• `timedelta` = «فاصله‌ی زمانی». برای <span dir='
ltr'>`now + 7 days`</span>.</span> </span>|
| <span dir='ltr'>`from django.contrib.auth.models import User`</span> |<span dir='rtl'> <span dir='rtl'>• «مدل `User`».</span> </span>|
| <span dir='ltr'>`from django.core.management.base import BaseCommand`</span> |<span dir='rtl'> <span dir='rtl'>• **«کلاس پایه‌ی دستور»**. `Django` خودش فایل‌های <span dir='ltr'>`commands/*.py`</span> رو پیدا می‌کنه.</span> </span>|
| <span dir='ltr'>`from django.utils import timezone`</span> |<span dir='rtl'> <span dir='rtl'>• «<span dir='ltr'>`timezone.now()`</span>».</span> </span>|
| <span dir='ltr'>`from accounts.models import UserProfile`</span> |<span dir='rtl'> <span dir='rtl'>• «مدل `UserProfile`».</span> </span>|
| <span dir='ltr'>`from lms.models import Course, EmailReminder, Enrollment, Lesson`</span> |<span dir='rtl'> <span dir='rtl'>• «چهار مدل».</span> </span>|
| <span dir='ltr'>`class Command(BaseCommand):`</span> |<span dir='rtl'> <span dir='rtl'>• **«کلاس دستور»**. `BaseCommand` = «کلاس پایه».</span> </span>|
| <span dir='ltr'>`help = "Seed LMS demo data."`</span> |<span dir='rtl'> <span dir='rtl'>• «توضیح دستور». با `python manage.py help seed_data` دیده می‌شه.</span> </span>|
| <span dir='ltr'>`def handle(self, *args, **options):`</span> |<span dir='rtl'> <span dir='rtl'>• **«متد اصلی»**. `Django` وقتی `python manage.py seed_data` بزنی، این صدا زده می‌شه.</span> </span>|
| <span dir='ltr'>`admin, _ = User.objects.get_or_create(username="admin", defaults={...})`</span> |<span dir='rtl'> <span dir='rtl'>• «کاربر ادمین». `get_or_create` = «اگه بود بگیر، نبود بساز». `_` = «<span dir='ltr'>`created`</span> رو نمی‌خوام».</span> </span>|
| <span dir='ltr'>`admin.set_password("admin1234")`</span> |<span dir='rtl'> <span dir='rtl'>• **«تنظیم پسورد»**. `create_user` خودش هش می‌کرد، ولی `get_or_create` نمی‌کنه. پس دستی `set_password` (که هش می‌کنه).</span> </span>|
| <span dir='ltr'>`admin.save()`</span> |<span dir='rtl'> <span dir='rtl'>• «ذخیره».</span> </span>|
| <span dir='ltr'>`UserProfile.objects.update_or_create(user=admin, defaults={"role": "admin"})`</span> |<span dir='rtl'> <span dir='rtl'>• **«پروفایل با نقش `admin`»**. <span dir='ltr'>`update_or_create`</span> = «اگه بود آپدیت، نبود بساز».</span> </span>|
| <span dir='ltr'>`teacher, _ = User.objects.get_or_create(...)`</span> |<span dir='rtl'> <span dir='rtl'>• «کاربر مدرس».</span> </span>|
| <span dir='ltr'>`UserProfile.objects.update_or_create(user=teacher, defaults={"role": "teacher"})`</span> |<span dir='rtl'> <span dir='rtl'>• «پروفایل با نقش `teacher`».</span> </span>|
| <span dir='ltr'>`student, _ = User.objects.get_or_create(...)`</span> |<span dir='rtl'> <span dir='rtl'>• «کاربر دانشجو».</span> </span>|
| <span dir='ltr'>`UserProfile.objects.update_or_create(user=student, defaults={"role": "student"})`</span> |<span dir='rtl'> <span dir='rtl'>• «پروفایل با نقش `student`».</span> </span>|
| <span dir='ltr'>`course, _ = Course.objects.update_or_create(slug="python-basics", defaults={...})`</span> |<span dir='rtl'> <span dir='rtl'>• «دوره‌ی `Python Basics`».</span> </span>|
| <span dir='ltr'>`deadline = timezone.now() + timedelta(days=7)`</span> |<span dir='rtl'> <span dir='rtl'>• «الان + ۷ روز». `deadline`.</span> </span>|
| <span dir='ltr'>`lesson, _ = Lesson.objects.get_or_create(course=course, title="Lesson 1: Variables", defaults={"deadline_at": deadline, "is_published": True})`</span> |<span dir='rtl'> <span dir='rtl'>• «درس».</span> </span>|
| <span dir='ltr'>`Enrollment.objects.get_or_create(student=student, course=course)`</span> |<span dir='rtl'> <span dir='rtl'>• «ثبت‌نام دانشجو در دوره».</span> </span>|
| <span dir='ltr'>`EmailReminder.objects.get_or_create(lesson=lesson, name="7 days before", defaults={...})`</span> |<span dir='rtl'> <span dir='rtl'>• «یادآور».</span> </span>|
| <span dir='ltr'>`"send_at": timezone.now() + timedelta(minutes=2)`</span> |<span dir='rtl'> <span dir='rtl'>• «الان + ۲ دقیقه». برای تست `Beat`.</span> </span>|
| <span dir='ltr'>`"subject": "Reminder: {{lesson_title}}"`</span> |<span dir='rtl'> <span dir='rtl'>• «موضوع با `placeholder`».</span> </span>|
| <span dir='ltr'>`"body_template": "Hi {{student_name}}, ..."`</span> |<span dir='rtl'> <span dir='rtl'>• «متن با `placeholder`».</span> </span>|
| <span dir='ltr'>`self.stdout.write(self.style.SUCCESS(...))`</span> |<span dir='rtl'> <span dir='rtl'>• «چاپ پیام سبز».</span> </span>|

</div>

---

## 🚀 بخش ۵: اجرا و تست

<div align='right' dir='rtl'>

### ترمینال ۱ — راه‌اندازی

</div>

```powershell
cd projects/19-lms-email-scheduler
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py makemigrations accounts lms
python manage.py migrate
python manage.py seed_data
python manage.py runserver
```

<div align='right' dir='rtl'>

### ترمینال ۲ — Worker (ویندوز: <span dir='ltr'>`--pool=solo`</span>)

</div>

```powershell
celery -A config worker -l info -Q scheduling,emailing,default --pool=solo
```

<div align='right' dir='rtl'>

### ترمینال ۳ — Beat

</div>

```powershell
celery -A config beat -l info
```

<div align='right' dir='rtl'>

### <span dir='rtl'>تست ۱ — ورود به داشبورد (نقش‌محور)</span> <br>
<span dir='rtl'>**به‌عنوان <span dir='ltr'>`student1`</span>** (<span dir='ltr'>`student1`</span> / <span dir='ltr'>`student1234`</span>):</span> <br>
<span dir='rtl'>1. لاگین در <span dir='ltr'>`http://127.0.0.1:8000/accounts/login/`</span></span> <br>
<span dir='rtl'>2. **انتظار:** داشبورد با <span dir='ltr'>«My Courses»</span> + <span dir='ltr'>«Upcoming Deadlines»</span></span> <br>
<span dir='rtl'>3. لینک **Teacher** توی هدر **نیست**</span> <br>
<span dir='rtl'>4. برو <span dir='ltr'>`/teacher/`</span> ← <span dir='ltr'>**403 Forbidden**</span></span> <br>
<span dir='rtl'>**به‌عنوان <span dir='ltr'>`teacher1`</span>** (<span dir='ltr'>`teacher1`</span> / <span dir='ltr'>`teacher1234`</span>):</span> <br>
<span dir='rtl'>1. لاگین</span> <br>
<span dir='rtl'>2. **انتظار:** داشبورد + لینک **Teacher**</span> <br>
<span dir='rtl'>3. برو <span dir='ltr'>`/teacher/`</span> ← دوره‌های خودش + یادآورها</span> <br>

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'>تست ۲ — زمان‌بندی یادآور جدید</span> <br>
<span dir='rtl'>1. لاگین با `teacher1`</span> <br>
<span dir='rtl'>2. برو <span dir='ltr'>`/teacher/lessons/1/reminders/`</span></span> <br>
<span dir='rtl'>3. فرم رو پر کن:</span> <br>
<span dir='rtl' style='margin-right:32px'>   ⁌ **<span dir='ltr'>Name</span>:** <span dir='ltr'>`1 day before`</span></span> <br>
<span dir='rtl' style='margin-right:32px'>   ⁌ **<span dir='ltr'>Send at</span>:** ۲ دقیقه بعد از الان</span> <br>
<span dir='rtl' style='margin-right:32px'>   ⁌ **<span dir='ltr'>Subject</span>:** <span dir='ltr'>`Soon: {{lesson_title}}`</span></span> <br>
<span dir='rtl' style='margin-right:32px'>   ⁌ **<span dir='ltr'>Body</span>:** <span dir='ltr'>`Hi {{student_name}}, "{{lesson_title}}" starts soon.`</span></span> <br>
<span dir='rtl'>4. **Schedule** بزن</span> <br>
<span dir='rtl'>5. **انتظار:** یادآور با <span dir='ltr'>`badge`</span> <span dir='ltr'>`pending`</span></span> <br>

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'>تست ۳ — تریگر دستی از admin</span> <br>
<span dir='rtl'>1. لاگین با `admin`</span> <br>
<span dir='rtl'>2. برو <span dir='ltr'>`/admin/lms/emailreminder/`</span></span> <br>
<span dir='rtl'>3. یه یادآور **pending** تیک بزن ← <span dir='ltr'>Action</span> ← <span dir='ltr'>**«Dispatch reminder now»**</span> ← <span dir='ltr'>Go</span></span> <br>
<span dir='rtl'>4. **انتظار در Worker:**</span> <br>

</div>

```
Task lms.tasks.dispatch_reminder[...] succeeded: 'Dispatched reminder X to 1 students'
Task lms.tasks.send_email_to_student[...] succeeded: 'Sent to student1@lms.local'
Task lms.tasks.finalize_reminder[...] succeeded: 'Reminder X finished'
```

<div align='right' dir='rtl'>

<span dir='rtl'>5. **متن ایمیل توی ترمینال Worker** چاپ می‌شه (با `subject` رندرشده).</span> <br>

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'>تست ۴ — چک نتایج در admin</span> <br>
<span dir='rtl'>• <span dir='ltr'>`/admin/lms/emailreminder/`</span> ← <span dir='ltr'>`status=finished`</span>, <span dir='ltr'>`dispatched_at`</span> پر</span> <br>
<span dir='rtl'>• <span dir='ltr'>`/admin/lms/sentemail/`</span> ← یه ردیف `status=sent`</span> <br>

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'>تست ۵ — آمار زنده</span> <br>
<span dir='rtl'>1. لاگین با `teacher1`</span> <br>
<span dir='rtl'>2. برو <span dir='ltr'>`/teacher/lessons/1/reminders/`</span></span> <br>
<span dir='rtl'>3. جدول: <span dir='ltr'>`sent=1 / failed=0 / total=1`</span></span> <br>

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'>تست ۶ — Beat خودکار</span> <br>
<span dir='rtl'>1. ترمینال Beat رو نگاه کن — هر ۶۰ ثانیه:</span> <br>

</div>

```
Scheduler: Sending due task dispatch-due-reminders-every-minute
```

<div align='right' dir='rtl'>

### <span dir='rtl'>تست ۷ — Idempotency</span> <br>
<span dir='rtl'>1. یه یادآور که `finished` شده رو دوباره تریگر کن</span> <br>
<span dir='rtl'>2. **انتظار:** «Dispatched 0 reminder(s).» (فقط `pending`ها)</span> <br>

</div>

---

## ✅ چک‌لیست موفقیت

<div align='right' dir='rtl'>

<span dir='rtl'>• [ ] <span dir='ltr'>`memurai-cli ping`</span> ← `PONG`</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>`python manage.py migrate`</span> بدون خطا</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>`seed_data`</span> ← ۳ کاربر، ۱ دوره، ۱ درس، ۱ یادآور</span> <br>
<span dir='rtl'>• [ ] Worker با <span dir='ltr'>`--pool=solo`</span></span> <br>
<span dir='rtl'>• [ ] Beat هر ۶۰ ثانیه لاگ</span> <br>
<span dir='rtl'>• [ ] تست ۱: <span dir='ltr'>`student1`</span> ← <span dir='ltr'>`/teacher/`</span> ← 403</span> <br>
<span dir='rtl'>• [ ] تست ۲: <span dir='ltr'>`teacher1`</span> ← یادآور جدید</span> <br>
<span dir='rtl'>• [ ] تست ۳: اکشن ادمین ← ایمیل رندر + فرستاده</span> <br>
<span dir='rtl'>• [ ] تست ۴: <span dir='ltr'>`SentEmail`</span> = sent، یادآور = finished</span> <br>
<span dir='rtl'>• [ ] تست ۵: آمار زنده <span dir='ltr'>`sent=1 / total=1`</span></span> <br>
<span dir='rtl'>• [ ] تست ۶: Beat خودکار</span> <br>
<span dir='rtl'>• [ ] تست ۷: idempotency</span> <br>

</div>

---

## ⚠️ نکته‌های مهم

<div align='right' dir='rtl'>

### <span dir='rtl'>۱. ویندوز: Worker با <span dir='ltr'>`--pool=solo`</span></span> <br>
<span dir='rtl'>پیش‌فرض `prefork` روی ویندوز کار نمی‌کنه. <span dir='ltr'>`--pool=solo`</span> اضافه کن. توقف: <span dir='ltr'>`Ctrl+Break`</span> یا <span dir='ltr'>`taskkill /F /IM celery.exe`</span>.</span> <br>

### <span dir='rtl'>۲. <span dir='ltr'>Django 5.0.x</span> + <span dir='ltr'>Python 3.14</span> = کرش ادمین</span> <br>
<span dir='rtl'><span dir='ltr'>`Django < 5.2.8`</span> روی <span dir='ltr'>`Python 3.14`</span> کرش می‌کنه. ارتقاء بده به <span dir='ltr'>`>=5.2.8`</span>.</span> <br>

### <span dir='rtl'>۳. DB منبع حقیقته، نه Redis</span> <br>
<span dir='rtl'>نوشتن توی `DB` رو به چک `Redis` وابسته نکن. همیشه `get_or_create` بزن. `unique_together` توی `DB`، تضمین واقعی `Idempotency`ه.</span> <br>

### <span dir='rtl'>۴. داشبورد شخصی‌سازی‌شده، نه ادمین</span> <br>
<span dir='rtl'>ادمین پیش‌فرض برای توسعه‌دهنده‌ست. کاربر نهایی به داشبورد هدفمند نیاز داره با کنترل دسترسی نقش‌محور.</span> <br>

### <span dir='rtl'>۵. <span dir='ltr'>EMAIL_BACKEND</span> = console (برای dev)</span> <br>
<span dir='rtl'>متن ایمیل توی ترمینال `Worker` چاپ می‌شه. <span dir='ltr'>`production`</span> ← <span dir='ltr'>`SMTP`</span>.</span> <br>

</div>

---

## 🧠 جمع‌بندی مفاهیم

<div align='right' dir='rtl'>

### <span dir='rtl'>این پروژه چه چیزی به ما یاد داد؟</span> <br>
<span dir='rtl'>1. **داشبورد نقش‌محور** — <span dir='ltr'>`@role_required`</span> + <span dir='ltr'>`UserProfile.role`</span></span> <br>
<span dir='rtl'>2. **<span dir='ltr'>Dynamic Scheduling</span>** — `send_at` متغیر، Beat پویا</span> <br>
<span dir='rtl'>3. **<span dir='ltr'>Chord</span>** — <span dir='ltr'>`fan-out`</span> + <span dir='ltr'>`finalize_reminder`</span> callback</span> <br>
<span dir='rtl'>4. **<span dir='ltr'>Rate Limit</span> (Lua)** — <span dir='ltr'>Token Bucket</span> اتمیک</span> <br>
<span dir='rtl'>5. **<span dir='ltr'>Distributed Lock</span>** — <span dir='ltr'>`SET NX EX`</span></span> <br>
<span dir='rtl'>6. **<span dir='ltr'>Live Stats</span> (Redis Hash)** — <span dir='ltr'>`HSET`</span> + <span dir='ltr'>`HINCRBY`</span></span> <br>
<span dir='rtl'>7. **<span dir='ltr'>Idempotency</span>** — <span dir='ltr'>`unique_together`</span> + <span dir='ltr'>`get_or_create`</span></span> <br>
<span dir='rtl'>8. **<span dir='ltr'>Personalization</span>** — <span dir='ltr'>`str.replace`</span> با `placeholder`</span></span> <br>
<span dir='rtl'>9. **<span dir='ltr'>DLQ</span> با <span dir='ltr'>Signals</span>** — <span dir='ltr'>`task_failure.connect`</span></span> <br>
<span dir='rtl'>10. **<span dir='ltr'>`acks_late`</span>** — تأیید بعد از اجرا</span> <br>
<span dir='rtl'>11. **<span dir='ltr'>Routing</span>** — صف <span dir='ltr'>`scheduling`</span> vs <span dir='ltr'>`emailing`</span></span> <br>
<span dir='rtl'>12. **<span dir='ltr'>`select_related`</span> / <span dir='ltr'>`prefetch_related`</span>** — بهینه‌سازی</span> <br>

</div>

---

## ⚠️ نکته امنیتی

<div align='center' dir='rtl'>

| تنظیم |<span dir='rtl'> فعلی (dev) </span>|<span dir='rtl'> نیاز production </span>|
|-------|-----------|-----------------|
| <span dir='ltr'>`SECRET_KEY`</span> |<span dir='rtl'> Hard-coded </span>|<span dir='rtl'> راز تصادفی در <span dir='ltr'>`.env`</span> </span>|
| <span dir='ltr'>`DEBUG`</span> | <span dir='ltr'>`True`</span> | <span dir='ltr'>`False`</span> |
| <span dir='ltr'>Redis auth</span> |<span dir='rtl'> ندارد </span>|<span dir='rtl'> رمز + <span dir='ltr'>`bind 127.0.0.1`</span> </span>|
| <span dir='ltr'>`EMAIL_BACKEND`</span> | <span dir='ltr'>`console`</span> |<span dir='rtl'> SMTP (SendGrid/Mailgun) </span>|
| <span dir='ltr'>Django version</span> | <span dir='ltr'>5.2.8+</span> | <span dir='ltr'>5.2.8+ (Python 3.14)</span> |

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>**کجا پوشش می‌دهیم:** درس ۲۸ تا ۳۲ (فصل دیپلوی).</span> <br>

</div>

---

## ⏭ جلسه بعد

<div align='right' dir='rtl'>

<span dir='rtl'>**درس ۲۰ — صف ترنسکد ویدئو + Chunked Upload**</span> <br>
<span dir='rtl'>فایل: `fa/20-video-transcode-chunked-upload/README.md`</span> <br>
<span dir='rtl'>**قبل از جلسه بعد:** پروژه ۱۹ را یک بار دیگر از صفر بساز و کدها را **خودت تایپ کن** (کپی نکن). تکرار، مطالب را عمیق توی ذهنت جا می‌کند.</span> <br>

</div>
