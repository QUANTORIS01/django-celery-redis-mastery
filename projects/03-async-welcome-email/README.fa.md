<div align='right' dir='rtl'>

[🇬🇧 English](/projects/03-async-welcome-email/README.md)

</div>

# پروژه ۰۳ — ارسال ایمیل خوش‌آمدگویی غیرهمزمان با Celery و Redis

## 🎯 هدف این پروژه

یک اپ جنگو **به سبک production** که ایمیل خوش‌آمدگویی را **بدون مسدود کردن پاسخ HTTP** می‌فرستد.

وقتی کاربر ثبت‌نام می‌کند، ویو کاربر را می‌سازد، **یک تسک Celery را در صف می‌گذارد**
و بلافاصله برمی‌گردد. یک **پروسه‌ی Worker جداگانه** تسک را از Redis برمی‌دارد و
ایمیل را در پس‌زمینه می‌فرستد.

دقیقاً همین الگو را اپ‌های واقعی (SaaS، فروشگاه اینترنتی، شبکه‌های اجتماعی)
برای ایمیل‌های تراکنشی استفاده می‌کنند.

---

## 📚 درسنامه مرتبط

این پروژه همراه درس زیر است. **قبل از شروع، درس را بخوان:**

<div align='right' dir='rtl'>

<span dir='rtl'>• 🇮🇷 [**درس ۳ — راه‌اندازی Celery در پروژه جنگو**](/fa/03-celery-setup-in-django/README.md)</span> <br>

</div>

نسخه انگلیسی:

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='rtl'>🇬🇧</span> [Lesson 3 — Setting Up Celery in a Django Project](/en/03-celery-setup-in-django/README.md)</span> <br>

</div>

> ⚠️ درسنامه توضیح می‌دهد **چرا** به Celery در جنگو نیاز داریم و **چطور**
> قطعات کنار هم قرار می‌گیرند. این README توضیح می‌دهد **چطور پروژه را بسازی و اجرا کنی**.

---

## 📁 ساختار پروژه

```
03-async-welcome-email/
├── .venv/
├── requirements.txt
├── manage.py
├── config/
│   ├── __init__.py          ← Celery را به جنگو وصل می‌کند
│   ├── celery.py            ← تعریف اپ Celery
│   ├── settings.py          ← تنظیمات CELERY_* + EMAIL_BACKEND
│   └── urls.py
├── accounts/
│   ├── tasks.py             ← تسک Celery
│   ├── views.py             ← ویو ثبت‌نام (با چک تکراری بودن)
│   └── urls.py
└── templates/
    └── accounts/
        ├── signup.html      ← فرم با نمایش خطا
        └── success.html
```

---

## 🧰 پیش‌نیازها

<div align='right' dir='rtl'>

<span dir='rtl'>1. **پایتون ۳.۱۰ یا بالاتر**</span> <br>
<span dir='rtl'>2. **Redis در حال اجرا روی localhost:6379** (از درس ۲)</span> <br>
<span dir='rtl'>3. **فقط کاربران ویندوز:** بخش «Pool ویندوز» را پایین‌تر بخوانید — ساعت‌ها وقتتان را نجات می‌دهد.</span> <br>

</div>

> ✅ **قبل از شروع،** مطمئن شو Redis زنده است:

```bash
redis-cli ping
# انتظار: PONG
```

---

## 🚀 چطور پروژه را اجرا کنم؟

### ترمینال ۱ — راه‌اندازی (یک‌بار)

```bash
cd projects/03-async-welcome-email
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
```

### ترمینال ۲ — سرور جنگو

```bash
python manage.py runserver
```

### ترمینال ۳ — Worker سلری

**لینوکس / مک:**

```bash
celery -A config worker --loglevel=info
```

**ویندوز (⚠️ الزامی):**

```bash
celery -A config worker --loglevel=info --pool=solo
```

---

<div align='right' dir='rtl'>

## <span dir='rtl'>⚠️ Pool ویندوز — این را بخوان</span>

</div>

روی ویندوز، pool پیش‌فرض `prefork` سلری **تسک‌ها را دریافت می‌کند ولی هرگز اجرا نمی‌کند**.
این یک باگ شناخته‌شده‌ی ویندوز است، نه مشکل کد شما.

<div align='center' dir='rtl'>

| Pool | سیستم‌عامل | رفتار |
|------|-----------|--------|
|<span dir='rtl'> <span dir='ltr'>`prefork`</span> (پیش‌فرض) </span>|<span dir='rtl'> لینوکس / مک </span>|<span dir='rtl'> ✅ بی‌نقص </span>|
| <span dir='ltr'>`prefork`</span> |<span dir='rtl'> **ویندوز** </span>|<span dir='rtl'> ❌ تسک‌ها روی `received` گیر می‌کنند </span>|
| <span dir='ltr'>`solo`</span> |<span dir='rtl'> هر سیستم </span>|<span dir='rtl'> ✅ همه‌جا کار می‌کند (روی لینوکس کندتر) </span>|
| <span dir='ltr'>`solo`</span> |<span dir='rtl'> **ویندوز** </span>|<span dir='rtl'> ✅ **الزامی** </span>|

</div>

**اگر روی ویندوز Worker فقط <span dir='ltr'>`Task ... received`</span> نشان می‌دهد و چیزی بعدش نمی‌آید، <span dir='ltr'>`--pool=solo`</span> را اضافه کن.**

---

## 🧪 قدم‌به‌قدم تأیید

### قدم ۱ — Worker تمیز بالا می‌آید

باید ببینی:

```
[tasks]
  . accounts.tasks.send_welcome_email
```

**یعنی چه؟** Celery همه اپ‌های نصب‌شده جنگو را اسکن کرد، فایل `accounts/tasks.py` را پیدا کرد،
و `send_welcome_email` را ثبت کرد.

### قدم ۲ — اجرای ثبت‌نام

<div align='right' dir='rtl'>

<span dir='rtl'>1. برو به <span dir='ltr'>`http://127.0.0.1:8000/accounts/signup/`</span></span> <br>
<span dir='rtl'>2. یک ایمیل تازه وارد کن (مثلاً <span dir='ltr'>`test5@example.com`</span>)</span> <br>
<span dir='rtl'>3. **Sign Up** را بزن</span> <br>

</div>

**باید فوراً به صفحه موفقیت redirect شوی.** بدون منتظر ماندن برای ایمیل.

### قدم ۳ — ترمینال Worker را نگاه کن

باید به ترتیب ببینی:

```
[INFO/MainProcess] Task accounts.tasks.send_welcome_email[...] received
[WARNING/MainProcess] Content-Type: text/plain; charset="utf-8"
...
Subject: Welcome to Our Platform!
From: noreply@example.com
To: test5@example.com
...
Hi test5@example.com, thanks for joining us!
[INFO/MainProcess] Task accounts.tasks.send_welcome_email[...] succeeded in 2.10s:
'Welcome email sent to test5@example.com'
```

**سه نشانه‌ی موفقیت:**

<div align='right' dir='rtl'>

<span dir='rtl'>1. <span dir='ltr'>`received`</span> — Worker تسک را گرفت</span> <br>
<span dir='rtl'>2. متن ایمیل — تسک واقعاً اجرا شد</span> <br>
<span dir='rtl'>3. <span dir='ltr'>`succeeded in ...`</span> — تسک نتیجه برگرداند</span> <br>

</div>

### قدم ۴ — تست ایمیل تکراری

همان ایمیل را دوباره وارد کن. باید یک **پیام قرمز** ببینی:

> This email is already registered. Please use another one.

**بدون خطای 500، بدون کرش.** این کار چک تکراری بودن است.

---

## ✅ چک‌لیست موفقیت

<div align='right' dir='rtl'>

<span dir='rtl'>• [ ] <span dir='ltr'>`redis-cli ping`</span> مقدار `PONG` برمی‌گرداند</span> <br>
<span dir='rtl'>• [ ] Worker بالا می‌آید و <span dir='ltr'>`send_welcome_email`</span> را کشف می‌کند</span> <br>
<span dir='rtl'>• [ ] ثبت‌نام **فوراً** به صفحه موفقیت redirect می‌شود</span> <br>
<span dir='rtl'>• [ ] لاگ Worker متن ایمیل و `succeeded` را نشان می‌دهد</span> <br>
<span dir='rtl'>• [ ] ایمیل تکراری پیام خطای دوستانه نشان می‌دهد (بدون 500)</span> <br>
<span dir='rtl'>• [ ] روی ویندوز از <span dir='ltr'>`--pool=solo`</span> استفاده شده</span> <br>

</div>

اگر همه تیک خورد ← ✅ **پروژه کار می‌کند**.

---

## 🧠 مفاهیم کلیدی (تکرار برای تثبیت)

<div align='right' dir='rtl'>

<span dir='rtl'>1. **<span dir='ltr'>`.delay()`</span> تسک را در صف می‌گذارد و فوراً برمی‌گردد.** ویو هرگز منتظر ایمیل نمی‌ماند.</span> <br>
<span dir='rtl'>2. **Celery به <span dir='ltr'>Broker</span> (Redis DB 0) و <span dir='ltr'>Result Backend</span> (Redis DB 1) نیاز دارد.**</span> <br>
<span dir='rtl'>3. **<span dir='ltr'>`@shared_task`</span> یک تابع معمولی را به تسک Celery تبدیل می‌کند.**</span> <br>
<span dir='rtl'>4. **Worker یک پروسه‌ی جداگانه است.** جنگو نمی‌فهمد کی تسک تمام می‌شود.</span> <br>
<span dir='rtl'>5. **تسک‌ها حتی وقتی Worker خاموش است در Redis دوام می‌آورند** — این همان پایداری است.</span> <br>
<span dir='rtl'>6. **این الگو استاندارد production** برای ایمیل‌های تراکنشی است.</span> <br>

</div>

---

## ⚠️ امنیت — این پروژه چه چیزهایی را انجام نمی‌دهد

این پروژه عمداً از مقادیر پیش‌فرض توسعه استفاده می‌کند:

<div align='center' dir='rtl'>

| تنظیم |<span dir='rtl'> فعلی (dev) </span>|<span dir='rtl'> نیاز production </span>|
|-------|-----------|-----------------|
| <span dir='ltr'>`SECRET_KEY`</span> |<span dir='rtl'> پیش‌فرض جنگو </span>|<span dir='rtl'> یک راز تصادفی در <span dir='ltr'>`.env`</span> </span>|
| <span dir='ltr'>`DEBUG`</span> | <span dir='ltr'>`True`</span> | <span dir='ltr'>`False`</span> |
| <span dir='ltr'>`EMAIL_BACKEND`</span> | <span dir='ltr'>`console`</span> |<span dir='rtl'> SMTP واقعی (<span dir='ltr'>Gmail</span>، <span dir='ltr'>Mailgun</span>، …) </span>|
|<span dir='rtl'> احراز هویت Redis </span>|<span dir='rtl'> ندارد </span>|<span dir='rtl'> رمز + <span dir='ltr'>`bind 127.0.0.1`</span> </span>|
| <span dir='ltr'>`ALLOWED_HOSTS`</span> | <span dir='ltr'>`["*"]`</span> |<span dir='rtl'> دامنه‌ی واقعی </span>|

</div>

**چرا فعلاً نادیده می‌گیریم:** تمرکز این پروژه روی Celery و Redis است. تنظیمات امنیتی
حواس را از مفهوم اصلی پرت می‌کند.

**کجا پوشش می‌دهیم:** **درس ۲۸–۳۲ (فصل دیپلوی)** — وقتی اپ روی سرور عمومی می‌رود و
این موارد به ریسک واقعی تبدیل می‌شوند.

**از قبل محافظت شده:** فایل <span dir='ltr'>`.gitignore`</span> ریشه شامل <span dir='ltr'>`.env`</span> است، پس حتی اگر
بعداً یکی ساختی، گیت هرگز کامیتش نمی‌کند.

---

## 🔴 این پروژه هنوز چه چیزهایی را پوشش نمی‌دهد

<div align='center' dir='rtl'>

| ویژگی | پوشش؟ |
|-------|--------|
|<span dir='rtl'> تسک غیرهمزمان پایه </span>| ✅ |
|<span dir='rtl'> مدیریت ورودی تکراری </span>| ✅ |
|<span dir='rtl'> Retry در صورت خطا </span>|<span dir='rtl'> ❌ (درس ۴) </span>|
|<span dir='rtl'> پیگیری پیشرفت تسک </span>|<span dir='rtl'> ❌ (درس ۴) </span>|
|<span dir='rtl'> تسک‌های زمان‌بندی‌شده </span>|<span dir='rtl'> ❌ (درس ۷) </span>|
|<span dir='rtl'> صف‌های اولویت‌دار </span>|<span dir='rtl'> ❌ (درس ۸) </span>|
|<span dir='rtl'> دیپلوی با Docker </span>|<span dir='rtl'> ❌ (درس ۲۹) </span>|

</div>

---

## ⏭ جلسه بعد

**درس ۴ — وضعیت‌های وظیفه، نتایج و تلاش مجدد**

فایل: `fa/04-task-states-and-errors/README.md`
