<div align='right' dir='rtl'>

[🇬🇧 English](/projects/19-lms-email-scheduler/README.md)

</div>

# پروژه ۱۹ — زمان‌بند ایمیل LMS (یادآوری درس/رویداد)

## 🎯 هدف این پروژه

یک مینی‌پروژه‌ی **LMS (سیستم مدیریت آموزش آنلاین)** با **داشبوردهای شخصی‌سازی‌شده‌ی نقش‌محور** و **خط لوله‌ی ایمیل یادآوری زمان‌بندی‌شده**:

<div align='right' dir='rtl'>

<span dir='rtl'>• **مدرس‌ها** دوره و درس با deadline می‌سازن.</span><br>
<span dir='rtl'>• **دانشجوها** توی دوره ثبت‌نام می‌کنن.</span><br>
<span dir='rtl'>• **مدرس‌ها** از **داشبورد خودشون** (نه ادمین پیش‌فرض جنگو) یادآور زمان‌بندی می‌کنن (مثلاً «۷ روز قبل»، «۱ روز قبل»، «۱ ساعت قبل»).</span><br>
<span dir='rtl'>• سیستم **خودکار** در زمان مقرر ایمیل یادآوری می‌فرسته، با <span dir='ltr'>rate limit</span>، <span dir='ltr'>idempotent</span>، با آمار زنده.</span><br>

</div>

**هر `EmailReminder` = یه دسته‌ی ایمیل زمان‌بندی‌شده با `send_at` و لیست گیرنده‌های خودش.**

---

## 📚 درسنامه مرتبط

این پروژه همراه درس زیر است. **قبل از شروع، درس را بخوان:**

<div align='right' dir='rtl'>

<span dir='rtl'>• 🇮🇷 [**درس ۱۹ — زمان‌بند کمپین ایمیلی**](/fa/19-email-campaign-scheduler/README.md)</span><br>

</div>

نسخه انگلیسی:

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>🇬🇧</span> [Lesson 19 — Email Campaign Scheduler](/en/19-email-campaign-scheduler/README.md)</span><br>

</div>

> ⚠️ درسنامه توضیح می‌دهد **چرا** به خط لوله‌ی یادآوری زمان‌بندی‌شده نیاز داریم و **چطور** مفاهیم Celery و <span dir='ltr'>Redis</span> (<span dir='ltr'>Dynamic Beat</span>، <span dir='ltr'>Chord</span>، <span dir='ltr'>Rate Limit</span>، <span dir='ltr'>Distributed Lock</span>، <span dir='ltr'>Live Stats</span>) در کنار هم قرار می‌گیرند. این README توضیح می‌دهد **چطور پروژه را بسازی و اجرا کنی**.

---

## 🧠 چرا این پروژه؟

### داستان روزمره

تصور کن یه **پلتفرم آموزش آنلاین** داری (مثل کورسرا، Udemy، یا یه LMS محلی):

<div align='right' dir='rtl'>

<span dir='rtl'>• یه **مدرس** دوره‌ی «Python Basics» می‌سازه با deadline برای «Lesson 1: Variables»</span><br>
<span dir='rtl'>• **دانشجوها** توی دوره ثبت‌نام می‌کنن</span><br>
<span dir='rtl'>• مدرس می‌خواد به همه‌ی دانشجوها **۷ روز قبل**، **۱ روز قبل**، و **۱ ساعت قبل** از deadline یادآوری بفرسته — **خودکار**، بدون ایمیل دستی به هر نفر</span><br>

</div>

**چالش‌ها:**

<div align='right' dir='rtl'>

<span dir='rtl'>• زمان‌بندی **پویاست** (یادآوری‌های مختلف در زمان‌های مختلف)</span><br>
<span dir='rtl'>• حجم **بالاست** (۱۰۰ تا ۱۰,۰۰۰ دانشجو در هر یادآوری)</span><br>
<span dir='rtl'>• SMTP providerها **محدودیت نرخ** دارن (SendGrid: ۱۰۰ در ثانیه، Gmail: ۵۰۰ در روز)</span><br>
<span dir='rtl'>• ایمیل‌ها **نباید** دوبار فرستاده بشن</span><br>
<span dir='rtl'>• مدرس‌ها به **داشبورد** نیاز دارن، نه ادمین پیش‌فرض</span><br>

</div>

### این پروژه در بازار کار چه استفاده‌ای داره؟

هر پلتفرمی که **ایمیل انبوه زمان‌بندی‌شده** می‌فرسته، دقیقاً همین الگو رو داره:

<div align='right' dir='rtl'>

<span dir='rtl'>• **پلتفرم‌های LMS** — یادآوری deadline، اعلان دوره</span><br>
<span dir='rtl'>• **پلتفرم‌های رویداد** — یادآوری قبل رویداد، نظرسنجی بعد</span><br>
<span dir='rtl'>• **محصولات SaaS** — ایمیل آنبوردینگ، هشدار تمدید</span><br>
<span dir='rtl'>• **فروشگاه‌های آنلاین** — سبد خرید رهاشده، هشدار موجودی</span><br>
<span dir='rtl'>• **پلتفرم‌های محتوا** — خبرنامه‌ی هفتگی</span><br>

</div>

**همه‌شون یه الگوی مشترک دارن:** «دسته‌ی زمان‌بندی‌شده ← Fan-out به گیرنده‌ها ← Rate Limit ← آمار زنده».

---

## 🛠️ چه چیزهایی می‌سازیم؟

### مدل‌های دامنه (<span dir='ltr'>`lms/models.py`</span>)

<div align='right' dir='rtl'>

<span dir='rtl'>1. **<span dir='ltr'>`Course`</span>** — <span dir='ltr'>title</span>، <span dir='ltr'>slug</span>، <span dir='ltr'>instructor</span>، <span dir='ltr'>is_published</span></span><br>
<span dir='rtl'>2. **<span dir='ltr'>`Lesson`</span>** — <span dir='ltr'>title</span>، <span dir='ltr'>deadline_at</span>، <span dir='ltr'>course</span></span><br>
<span dir='rtl'>3. **<span dir='ltr'>`Enrollment`</span>** — <span dir='ltr'>student</span> + <span dir='ltr'>course</span> (یکتا)</span><br>
<span dir='rtl'>4. **<span dir='ltr'>`EmailReminder`</span>** — یادآور زمان‌بندی‌شده (<span dir='ltr'>name</span>، <span dir='ltr'>send_at</span>، <span dir='ltr'>subject</span>، <span dir='ltr'>body_template</span>، <span dir='ltr'>status</span>)</span><br>
<span dir='rtl'>5. **<span dir='ltr'>`SentEmail`</span>** — رکورد ارسال به هر دانشجو (unique_together با reminder)</span><br>

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'>Auth نقش‌محور (<span dir='ltr'>`accounts/`</span>)

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>• **<span dir='ltr'>`UserProfile`</span>** — یک‌به‌یک با `User`، فیلد <span dir='ltr'>`role`</span> (<span dir='ltr'>admin</span> / <span dir='ltr'>teacher</span> / <span dir='ltr'>student</span>)</span><br>
<span dir='rtl'>• **<span dir='ltr'>`@role_required("teacher")`</span>** — دکوراتور برای ویوهای محدود به نقش (سوپریوزر bypass می‌شه)</span><br>

</div>

### داشبوردهای شخصی‌سازی‌شده (نه ادمین!)

<div align='right' dir='rtl'>

<span dir='rtl'>• **داشبورد دانشجو** (<span dir='ltr'>`/`</span>) — دوره‌های ثبت‌نام‌شده + deadlineهای آینده</span><br>
<span dir='rtl'>• **داشبورد مدرس** (<span dir='ltr'>`/teacher/`</span>) — دوره‌های خودش + همه‌ی یادآورها</span><br>
<span dir='rtl'>• **صفحه‌ی یادآورهای درس** (<span dir='ltr'>`/teacher/lessons/<id>/reminders/`</span>) — زمان‌بندی + آمار زنده</span><br>
<span dir='rtl'>• **لیست دوره‌ها** (<span dir='ltr'>`/courses/`</span>) — لیست عمومی + دکمه‌ی ثبت‌نام</span><br>

</div>

### تسک‌های Celery (<span dir='ltr'>`lms/tasks.py`</span>)

<div align='right' dir='rtl'>

<span dir='rtl'>1. **<span dir='ltr'>`dispatch_due_reminders`</span>** — Beat هر دقیقه صداش می‌زنه؛ یادآورهای due رو پیدا می‌کنه</span><br>
<span dir='rtl'>2. **<span dir='ltr'>`dispatch_reminder`</span>** — <span dir='ltr'>Lock</span> + <span dir='ltr'>chord fan-out</span> به همه‌ی دانشجوهای ثبت‌نام‌شده</span><br>
<span dir='rtl'>3. **<span dir='ltr'>`send_email_to_student`</span>** — یه ایمیل (<span dir='ltr'>idempotent</span> + <span dir='ltr'>rate-limited</span> + <span dir='ltr'>retry</span> + <span dir='ltr'>acks_late</span>)</span><br>
<span dir='rtl'>4. **<span dir='ltr'>`finalize_reminder`</span>** — <span dir='ltr'>chord callback</span>: علامت `finished`</span><br>

</div>

### سرویس‌های Redis (<span dir='ltr'>`lms/services/`</span>)

<div align='right' dir='rtl'>

<span dir='rtl'>• **<span dir='ltr'>`rate_limit.py`</span>** — <span dir='ltr'>Token Bucket</span> (<span dir='ltr'>Lua</span>، <span dir='ltr'>atomic</span>) — محافظت از SMTP providerها</span><br>
<span dir='rtl'>• **<span dir='ltr'>`lock.py`</span>** — <span dir='ltr'>`SET NX EX`</span> روی هر یادآور — جلوگیری از double-dispatch</span><br>
<span dir='rtl'>• **<span dir='ltr'>`stats.py`</span>** — Redis Hash برای شمارنده‌های زنده (sent/failed/total)</span><br>

</div>

---

## 📁 ساختار پروژه

```
19-lms-email-scheduler/
├── config/
│   ├── __init__.py
│   ├── celery.py
│   ├── settings.py
│   └── urls.py
├── accounts/
│   ├── models.py              # UserProfile (role)
│   ├── decorators.py          # @role_required
│   ├── admin.py
│   └── migrations/
└── lms/
    ├── models.py              # Course, Lesson, Enrollment, EmailReminder, SentEmail
    ├── admin.py               # + اکشن "Dispatch reminder now"
    ├── tasks.py               # ۴ تسک
    ├── signals.py             # task_failure → DLQ
    ├── apps.py                # wire signals
    ├── forms.py               # ReminderForm
    ├── views.py               # داشبوردهای نقش‌محور
    ├── urls.py
    ├── services/
    │   ├── redis_client.py
    │   ├── rate_limit.py      # Lua token bucket
    │   ├── lock.py            # SET NX EX
    │   └── stats.py           # Redis Hash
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

---

## 🧰 پیش‌نیازها

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>**Python 3.10+**</span></span><br>
<span dir='rtl'>• <span dir='ltr'>**Django 5.2.8+**</span> (<span dir='ltr'>5.0.x</span> با Python 3.14 کرش می‌کنه)</span><br>
<span dir='rtl'>• **<span dir='ltr'>Redis</span> (Memurai) در حال اجرا روی localhost:6379**</span><br>

</div>

```bash
memurai-cli ping
# Expect: PONG
```

---

## 🚀 اجرا (سه ترمینال)

### ترمینال ۱ — راه‌اندازی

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

> **نکته:** `seed_data` سه کاربر دمو می‌سازه (<span dir='ltr'>admin</span>، <span dir='ltr'>teacher1</span>، <span dir='ltr'>student1</span>)، دوره‌ی «Python Basics»، درس «Lesson 1: Variables»، یه ثبت‌نام، و یه یادآور due در ۲ دقیقه بعد.

### ترمینال ۲ — Worker (⚠️ ویندوز: <span dir='ltr'>`--pool=solo`</span>)

```powershell
celery -A config worker -l info -Q scheduling,emailing,default --pool=solo
```

### ترمینال ۳ — Beat

```powershell
celery -A config beat -l info
```

---

## 🧪 تست

### تست ۱ — داشبوردهای نقش‌محور

**به‌عنوان student1** (<span dir='ltr'>`student1`</span> / <span dir='ltr'>`student1234`</span>):

<div align='right' dir='rtl'>

<span dir='rtl'>1. لاگین در <span dir='ltr'>`/accounts/login/`</span></span><br>
<span dir='rtl'>2. **انتظار:** داشبورد شخصی با «<span dir='ltr'>My Courses</span>» + «<span dir='ltr'>Upcoming Deadlines</span>»</span><br>
<span dir='rtl'>3. لینک **Teacher** توی هدر **نیست**</span><br>
<span dir='rtl'>4. برو <span dir='ltr'>`/teacher/`</span> ← **403 Forbidden** ✅</span><br>

</div>

**به‌عنوان teacher1** (<span dir='ltr'>`teacher1`</span> / <span dir='ltr'>`teacher1234`</span>):

<div align='right' dir='rtl'>

<span dir='rtl'>1. لاگین</span><br>
<span dir='rtl'>2. **انتظار:** داشبورد + لینک **Teacher** توی هدر</span><br>
<span dir='rtl'>3. برو <span dir='ltr'>`/teacher/`</span> ← دوره‌های خودش + همه‌ی یادآورها</span><br>
<span dir='rtl'>4. روی **Reminders** یه دوره کلیک کن ← فرم زمان‌بندی + یادآورهای موجود</span><br>

</div>

**به‌عنوان admin** (<span dir='ltr'>`admin`</span> / <span dir='ltr'>`admin1234`</span>):

<div align='right' dir='rtl'>

<span dir='rtl'>• دسترسی کامل همه‌جا (سوپریوزر <span dir='ltr'>`@role_required`</span> رو bypass می‌کنه)</span><br>

</div>

### تست ۲ — زمان‌بندی یادآور جدید (از داشبورد مدرس)

<div align='right' dir='rtl'>

<span dir='rtl'>1. لاگین با <span dir='ltr'>`teacher1`</span></span></span><br>
<span dir='rtl'>2. برو <span dir='ltr'>`/teacher/lessons/1/reminders/`</span></span></span><br>
<span dir='rtl'>3. فرم رو پر کن:</span><br>
   <span dir='rtl' style='margin-right:32px;'>⁌ **<span dir='ltr'>Name</span>:** <span dir='ltr'>`1 day before`</span></span><br>
   <span dir='rtl' style='margin-right:32px;'>⁌ **<span dir='ltr'>Send at</span>:** زمانی ۲ دقیقه بعد از الان</span><br>
   <span dir='rtl' style='margin-right:32px;'>⁌ **<span dir='ltr'>Subject</span>:** <span dir='ltr'>`Soon: {{lesson_title}}`</span></span><br>
   <span dir='rtl' style='margin-right:32px;'>⁌ **<span dir='ltr'>Body template</span>:** <span dir='ltr'>`Hi {{student_name}}, lesson "{{lesson_title}}" starts soon. Deadline: {{deadline}}.`</span></span><br>
<span dir='rtl'>4. **Schedule** بزن</span><br>
<span dir='rtl'>5. **انتظار:** یادآور توی جدول «Existing reminders» با badge <span dir='ltr'>`pending`</span> ظاهر می‌شه</span><br>

</div>

### تست ۳ — تریگر دستی از ادمین

<div align='right' dir='rtl'>

<span dir='rtl'>1. لاگین با `admin`</span><br>
<span dir='rtl'>2. برو <span dir='ltr'>`/admin/lms/emailreminder/`</span></span><br>
<span dir='rtl'>3. یه یادآور **pending** رو تیک بزن ← <span dir='ltr'>Action</span> ← <span dir='ltr'>**«Dispatch reminder now»**</span> ← <span dir='ltr'>Go</span></span><br>
<span dir='rtl'>4. **انتظار در ترمینال Worker:**</span><br>

</div>

```
Task lms.tasks.dispatch_reminder[...] succeeded: 'Dispatched reminder X to 1 students'
Task lms.tasks.send_email_to_student[...] succeeded: 'Sent to student1@lms.local'
Task lms.tasks.finalize_reminder[...] succeeded: 'Reminder X finished'
```

<div align='right' dir='rtl'>

<span dir='rtl'>5. **متن ایمیل رندرشده** توی ترمینال Worker چاپ می‌شه (چون `EMAIL_BACKEND = console`).</span><br>
<span dir='rtl'>6. <span dir='ltr'>`Subject:`</span> باید مقدار رندرشده رو نشون بده (بدون <span dir='ltr'>`{{...}}`</span>).</span><br>

</div>

### تست ۴ — چک نتایج در ادمین

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`/admin/lms/emailreminder/`</span> ← یادآور <span dir='ltr'>`finished`</span>، <span dir='ltr'>`dispatched_at`</span> و <span dir='ltr'>`finished_at`</span> پر</span><br>
<span dir='rtl'>• <span dir='ltr'>`/admin/lms/sentemail/`</span> ← یه ردیف با `status=sent`</span><br>

</div>

### تست ۵ — آمار زنده (Redis Hash)

<div align='right' dir='rtl'>

<span dir='rtl'>1. لاگین با <span dir='ltr'>`teacher1`</span></span><br>
<span dir='rtl'>2. برو <span dir='ltr'>`/teacher/lessons/1/reminders/`</span></span><br>
<span dir='rtl'>3. جدول «Existing reminders» نشون می‌ده: <span dir='ltr'>`sent=1 / failed=0 / total=1`</span></span><br>

</div>

### تست ۶ — Beat خودکار

<div align='right' dir='rtl'>

<span dir='rtl'>1. ترمینال Beat رو نگاه کن — هر ۶۰ ثانیه:</span><br>

</div>

```
Scheduler: Sending due task dispatch-due-reminders-every-minute
```

<div align='right' dir='rtl'>

<span dir='rtl'>2. هر یادآور <span dir='ltr'>`pending`</span> که <span dir='ltr'>`send_at <= now`</span> باشه، تا ۶۰ ثانیه‌ی بعد dispatch می‌شه.</span><br>

</div>

### تست ۷ — Idempotency

<div align='right' dir='rtl'>

<span dir='rtl'>1. یه یادآور که قبلاً finished شده رو دوباره تریگر کن</span><br>
<span dir='rtl'>2. **انتظار:** اکشن ادمین گزارش می‌ده «Dispatched 0 reminder(s).» (فقط `pending`ها dispatch می‌شن)</span><br>
<span dir='rtl'>3. حتی اگه همون یادآور دوبار dispatch بشه، `SentEmail.get_or_create` جلوی تکراری رو می‌گیره</span><br>

</div>

### تست ۸ — Rate Limit (پیشرفته)

<div align='right' dir='rtl'>

<span dir='rtl'>1. چند دانشجوی دیگه بساز + توی همون دوره enroll کن</span><br>
<span dir='rtl'>2. یه یادآور با `send_at` <span dir='ltr'>~۲</span> دقیقه بعد بساز</span><br>
<span dir='rtl'>3. صبر کن تا Beat فایر کنه</span><br>
<span dir='rtl'>4. Worker حداکثر **`LMS_EMAIL_RATE_LIMIT_PER_SEC` ایمیل در ثانیه** می‌فرسته (پیش‌فرض: ۵). اگه به rate limit بخوره، `autoretry_for` می‌گیره‌ش و با backoff دوباره تلاش می‌کنه.</span><br>

</div>

---

## ⚠️ نکته‌های مهم

### ۱. ویندوز: Worker باید <span dir='ltr'>`--pool=solo`</span> داشته باشه

پیش‌فرض <span dir='ltr'>Celery</span> (`prefork`) روی ویندوز کار نمی‌کنه (ویندوز فقط `spawn` داره، نه `fork`). <span dir='ltr'>`--pool=solo`</span> رو به دستور Worker اضافه کن. برای توقف، <span dir='ltr'>`Ctrl+Break`</span> یا <span dir='ltr'>`taskkill /F /IM celery.exe`</span>.

<div align='right' dir='rtl'>

### ۲. <span dir='ltr'>Django 5.0.x</span> + <span dir='ltr'>Python 3.14</span> = کرش ادمین

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>Python 3.14 رفتار <span dir='ltr'>`super()`</span> رو تغییر داد، و <span dir='ltr'>Django < 5.2.8</span> می‌شکنه:</span>

</div>

```
AttributeError: 'super' object has no attribute 'dicts'
```
**راه‌حل:** Django رو به <span dir='ltr'>`>=5.2.8`</span> ارتقاء بده.

<div align='right' dir='rtl'>

### <span dir='rtl'>۳. DB منبع حقیقته، نه Redis</span>

</div>

**درسی که به‌سختی گرفتیم:** نوشتن توی DB رو به چک Redis وابسته نکن. Redis می‌تونه با DB ناهماهنگ بشه، و اون‌وقت داده‌ها **برای همیشه** گم می‌شن.

**الگوی درست:** همیشه `get_or_create` بزن. `unique_together` توی DB، تضمین واقعی Idempotency‌ه. <span dir='ltr'>Redis</span> فقط برای <span dir='ltr'>observability</span> (`stats`) و بهینه‌سازی (<span dir='ltr'>`rate_limit`</span>, <span dir='ltr'>`lock`</span>).

### ۴. داشبورد شخصی‌سازی‌شده، نه ادمین

ادمین پیش‌فرض جنگو یه **ابزار توسعه‌دهنده‌ست** — برای ویرایش سریع خوبه ولی برای کاربر نهایی محدوده. توی production، کاربرا (مدرس‌ها، دانشجوها) به **داشبورد هدفمند** نیاز دارن با:

<div align='right' dir='rtl'>

<span dir='rtl'>• کنترل دسترسی نقش‌محور (<span dir='ltr'>`@role_required`</span>)</span><br>
<span dir='rtl'>• فقط اکشن‌هایی که لازم دارن (زمان‌بندی یادآور، ثبت‌نام، ...)</span><br>
<span dir='rtl'>• بازخورد زنده (polling، آمار لحظه‌ای)</span><br>

</div>

برای همین <span dir='ltr'>`/teacher/`</span> و <span dir='ltr'>`/teacher/lessons/<id>/reminders/`</span> رو ساختیم — حتی اگه ادمین هم می‌تونه همین کار رو بکنه، کاربر نهایی **نباید** به <span dir='ltr'>`/admin/`</span> دست بزنه.

<div align='right' dir='rtl'>

### <span dir='rtl'>۵. Email backend = <span dir='ltr'>console</span> (برای dev)</span>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'><span dir='ltr'>`EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"`</span> متن ایمیل رو توی **ترمینال Worker** چاپ می‌کنه (نه ترمینال Django). این عمدیه — یه فیچر <span dir='ltr'>dev-only</span>. <span dir='ltr'>Production</span> (SMTP) توی درس‌های ۲۸ تا ۳۲ پوشش داده می‌شه.</span>

</div>

---

## ✅ چک‌لیست موفقیت

<div align='right' dir='rtl'>

<span dir='rtl'>• [ ] <span dir='ltr'>`memurai-cli ping`</span> ← `PONG`</span><br>
<span dir='rtl'>• [ ] <span dir='ltr'>`python manage.py migrate`</span> بدون خطا</span><br>
<span dir='rtl'>• [ ] <span dir='ltr'>`seed_data`</span> ← ۳ کاربر، ۱ دوره، ۱ درس، ۱ یادآور due در ۲ دقیقه</span><br>
<span dir='rtl'>• [ ] Worker با <span dir='ltr'>`--pool=solo`</span> (ویندوز)</span><br>
<span dir='rtl'>• [ ] Beat اجرا می‌شه و هر ۶۰ ثانیه لاگ می‌زنه</span><br>
<span dir='rtl'>• [ ] تست ۱: <span dir='ltr'>student1</span> ← <span dir='ltr'>`/teacher/`</span> ← 403</span><br>
<span dir='rtl'>• [ ] تست ۲: teacher1 ← یادآور جدید زمان‌بندی شد</span><br>
<span dir='rtl'>• [ ] تست ۳: اکشن ادمین ← ایمیل رندر + فرستاده (subject هم رندر شده)</span><br>
<span dir='rtl'>• [ ] تست ۴: یادآور = <span dir='ltr'>finished</span>، <span dir='ltr'>`SentEmail`</span> = sent</span><br>
<span dir='rtl'>• [ ] تست ۵: آمار زنده <span dir='ltr'>`sent=1 / total=1`</span></span><br>
<span dir='rtl'>• [ ] تست ۶: Beat خودکار یادآورهای due رو dispatch می‌کنه</span><br>
<span dir='rtl'>• [ ] تست ۷: idempotency بعد از re-dispatch حفظ می‌شه</span><br>

</div>

---

## 🧠 مفاهیم کلیدی

<div align='right' dir='rtl'>

<span dir='rtl'>1. **<span dir='ltr'>Beat</span> پویا** — Beat هر دقیقه `dispatch_due_reminders` رو صدا می‌زنه؛ `send_at` هر یادآور تعیین می‌کنه کِی فایر بشه.</span><br>
<span dir='rtl'>2. **<span dir='ltr'>Chord</span>** — <span dir='ltr'>`dispatch_reminder`</span> به همه‌ی دانشجوها fan-out می‌کنه، بعد `finalize_reminder` بعد از همه اجرا می‌شه.</span><br>
<span dir='rtl'>3. **<span dir='ltr'>Idempotency</span>** — <span dir='ltr'>`unique_together(reminder, student)`</span> + <span dir='ltr'>`get_or_create`</span> ← هیچ‌وقت دوبار فرستاده نمی‌شه.</span><br>
<span dir='rtl'>4. **<span dir='ltr'>Retry</span> با <span dir='ltr'>backoff</span>** — <span dir='ltr'>`autoretry_for=(Exception,)`</span>، <span dir='ltr'>`max_retries=3`</span>، <span dir='ltr'>`retry_backoff=True`</span>.</span><br>
<span dir='rtl'>5. **<span dir='ltr'>acks_late</span>** — تسک بعد از اتمام ack می‌شه، پس کرش ایمیل رو گم نمی‌کنه.</span><br>
<span dir='rtl'>6. **<span dir='ltr'>Rate Limit</span> (Lua)** — <span dir='ltr'>Token bucket</span> از SMTP providerها محافظت می‌کنه.</span><br>
<span dir='rtl'>7. **<span dir='ltr'>Distributed Lock</span>** — <span dir='ltr'>`SET NX EX`</span> روی هر یادآور، جلوگیری از double-dispatch وقتی چند Beat هم‌زمان race می‌کنن.</span><br>
<span dir='rtl'>8. **<span dir='ltr'>Live Stats</span> (Redis Hash)** — <span dir='ltr'>`HSET`</span> + <span dir='ltr'>`HINCRBY`</span> برای شمارنده‌های <span dir='ltr'>`sent`</span>/<span dir='ltr'>`failed`</span>/<span dir='ltr'>`total`</span>.</span><br>
<span dir='rtl'>9. **داشبورد نقش‌محور** — دکوراتور <span dir='ltr'>`@role_required("teacher")`</span> + <span dir='ltr'>`UserProfile.role`</span>.</span><br>
<span dir='rtl'>10. **<span dir='ltr'>DLQ</span>** — سیگنال `task_failure` ← لیست <span dir='ltr'>`lms:dlq`</span> توی Redis.</span><br>

</div>

---

## ⚠️ امنیت

<div align='center' dir='rtl'>

| تنظیم |<span dir='rtl'> فعلی (dev) </span>|<span dir='rtl'> نیاز production </span>|
|-------|-----------|-----------------|
| <span dir='ltr'>`SECRET_KEY`</span> | <span dir='ltr'>Hard-coded</span> |<span dir='rtl'> راز تصادفی در <span dir='ltr'>`.env`</span> </span>|
| <span dir='ltr'>`DEBUG`</span> | <span dir='ltr'>`True`</span> | <span dir='ltr'>`False`</span> |
| <span dir='ltr'>Redis auth</span> |<span dir='rtl'> ندارد </span>|<span dir='rtl'> رمز + <span dir='ltr'>`bind 127.0.0.1`</span> </span>|
| <span dir='ltr'>`EMAIL_BACKEND`</span> | <span dir='ltr'>`console`</span> | <span dir='ltr'>SMTP</span> (SendGrid/Mailgun) |
| <span dir='ltr'>Django version</span> | <span dir='ltr'>5.2.8+</span> | <span dir='ltr'>5.2.8+</span> (Python 3.14) |

</div>

**کجا پوشش می‌دهیم:** درس ۲۸ تا ۳۲ (فصل دیپلوی).

---

## ⏭ جلسه بعد

**درس ۲۰ — صف ترنسکد ویدئو + Chunked Upload**

فایل: `fa/20-video-transcode-chunked-upload/README.md`
