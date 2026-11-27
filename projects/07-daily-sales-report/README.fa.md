<div align='right' dir='rtl'>

[🇬🇧 English](/projects/07-daily-sales-report/README.md)

</div>

# پروژه ۰۷ — گزارش شبانه‌ی فروش با Celery Beat

## 🎯 هدف این پروژه

یک سیستم فروشگاه کوچک که **هر شب ساعت ۲ صبح، خودکار** گزارش فروش دیروز را می‌سازد و برای مدیر ایمیل می‌کند — **بدون اینکه کسی دستی کاری بکند**.

این همان الگویی است که در **فروشگاه‌های اینترنتی، SaaS، و سیستم‌های گزارش‌گیری** برای تولید گزارش‌های دوره‌ای استفاده می‌شود.

---

## 🧠 چرا این پروژه؟

تا درس ۶، هر وقت می‌خواستیم تسکی اجرا شود، **خودمان** دستی صدا می‌زدیم. اما در دنیای واقعی خیلی از کارها باید **خودکار در زمان مشخص** اجرا شوند:

<p dir='rtl'>
• گزارش فروش شبانه <br>
• پاک‌سازی داده‌های قدیمی <br>
• ارسال ایمیل دوره‌ای به کاربران <br>
• همگام‌سازی با سرویس‌های خارجی
</p>

<div align='right' dir='rtl'>

<span dir='rtl'>**Celery Beat** دقیقاً برای همین ساخته شده: یک **زمان‌بند (Scheduler)** که تسک‌ها را در زمان مشخص به صف می‌فرستد.</span>

</div>

---

## 📚 درسنامه مرتبط

<div align='right' dir='rtl'>

<span dir='rtl'>• 🇮🇷 [**درس ۷ — Celery Beat: تسک‌های زمان‌بندی‌شده**](/fa/07-celery-beat-scheduling/README.md)</span> <br>
<span dir='rtl'>• <span dir='ltr'>🇬🇧</span> [Lesson 7 — Celery Beat: Scheduled Tasks](/en/07-celery-beat-scheduling/README.md)</span> <br>

</div>

---

## 🧩 دو پروسه، نه یکی!

برخلاف درس‌های قبل، این پروژه **سه پروسه‌ی همزمان** لازم دارد:

<div align='center' dir='rtl'>

| پروسه | نقش | دستور |
|-------|-----|-------|
| <span dir='ltr'>**Django server** </span>|<span dir='rtl'> سایت و API </span>| <span dir='ltr'>`python manage.py runserver`</span> |
| <span dir='ltr'>**Celery Worker**</span> |<span dir='rtl'> اجرای تسک‌ها </span>| <span dir='ltr'>`celery -A config worker --pool=solo`</span> |
| <span dir='ltr'>**Celery Beat**</span> |<span dir='rtl'> زمان‌بندی تسک‌ها </span>| <span dir='ltr'>`celery -A config beat`</span> |

</div>

<div align='right' dir='rtl'>

> <span dir='rtl'>⚠️ **Worker بدون Beat:** تسک‌ها هرگز به صف نمی‌روند.</span> <br>
> <span dir='rtl'>**Beat بدون Worker:** تسک‌ها به صف می‌روند ولی اجرا نمی‌شوند.</span> <br>
> <span dir='rtl'>**هر دو لازم‌اند.**</span> <br>

</div>

---

## 📁 ساختار پروژه

```
07-daily-sales-report/
├── .venv/
├── requirements.txt
├── manage.py
├── config/
│   ├── __init__.py
│   ├── celery.py
│   ├── settings.py          ← CELERY_BEAT_SCHEDULE
│   └── urls.py
├── sales/
│   ├── models.py            ← Sale
│   ├── tasks.py             ← generate_daily_report
│   ├── views.py
│   └── urls.py
└── templates/sales/
    └── dashboard.html
```

---

## 🧰 پیش‌نیازها

<div align='right' dir='rtl'>

<span dir='rtl'>1. **<span dir='ltr'>Python</span> 3.10+**</span> <br>
<span dir='rtl'>2. **<span dir='ltr'>Redis running on localhost</span>:6379**</span> <br>
<span dir='rtl'>3. **<span dir='ltr'>Windows users</span>:** must use `--pool=solo` for the Worker.</span> <br>

</div>

```bash
redis-cli ping
# or on Windows: memurai-cli ping
# Expect: PONG
```

---

## 🚀 چطور اجرا کنم؟

### ترمینال ۱ — راه‌اندازی

```bash
cd projects/07-daily-sales-report
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
```

### ترمینال ۲ — Django

```bash
python manage.py runserver
```

### ترمینال ۳ — Celery Worker

<div align='right' dir='rtl'>

<span dir='rtl'>**Linux / macOS:**</span>

</div>

```bash
celery -A config worker --loglevel=info
```

<div align='right' dir='rtl'>

<span dir='rtl'>**Windows (required):**</span>

</div>

```bash
celery -A config worker --loglevel=info --pool=solo
```

### ترمینال ۴ — Celery Beat

```bash
celery -A config beat --loglevel=info
```

---

## 🧪 قدم‌به‌قدم تأیید

### قدم ۱ — Worker تسک را کشف می‌کند

در ترمینال Worker باید ببینی:

```
[tasks]
  . sales.tasks.generate_daily_report
```

### قدم ۲ — Beat شروع می‌کند

در ترمینال Beat باید ببینی:

```
beat: Starting...
Scheduler: Sending due task daily-sales-report (sales.tasks.generate_daily_report)
```

> **نکته:** پیام `Sending due task` فقط وقتی ظاهر می‌شود که به زمان مقرر رسیده باشیم (۲ صبح). برای تست، از روش قدم ۳ استفاده کن.

### قدم ۳ — تست دستی (بدون صبر تا ۲ صبح)

<div align='right' dir='rtl'>

<span dir='rtl'>1. برو به <span dir='ltr'>`http://127.0.0.1:8000/sales/`</span></span> <br>
<span dir='rtl'>2. چند فروش ثبت کن (مثلاً <span dir='ltr'>`Book: $25`</span>, <span dir='ltr'>`Notebook: $10`</span>)</span> <br>
<span dir='rtl'>3. روی دکمه‌ی **Generate Report Now** کلیک کن</span> <br>
<span dir='rtl'>4. در ترمینال Worker باید ببینی:</span> <br>

</div>

```
[INFO/MainProcess] Task sales.tasks.generate_daily_report[...] received
[WARNING/MainProcess] 
==================================================
Yesterday's Sales Report
=================
Number of sales: 2
Total income: $35

List of sales:
  - Book: $25.00
  - Notebook: $10.00
==================================================

[INFO/MainProcess] Task ... succeeded in 2.07s: '2 Sales, Total $35'
```

<div align='right' dir='rtl'>

<span dir='rtl'>5. در ترمینال Django باید متن ایمیل چاپ شده باشد.</span> <br>

</div>

### قدم ۴ — تست خودکار (اختیاری)

برای دیدن رفتار واقعی Beat بدون صبر تا ۲ صبح، در `settings.py` موقتاً عوض کن:

```python
"schedule": crontab(hour=2, minute=0),   # → "schedule": 60.0,
```

<div align='right' dir='rtl'>

<span dir='rtl'>Beat را ری‌استارت کن. هر ۶۰ ثانیه یک‌بار، Worker یک گزارش جدید می‌سازد. بعد از تست، `60.0` را به `crontab(hour=2, minute=0)` برگردان.</span>

</div>

---

## ✅ چک‌لیست موفقیت

<div align='right' dir='rtl'>

<span dir='rtl'>• [ ] `memurai-cli ping` (یا `redis-cli ping`) ← `PONG`</span> <br>
<span dir='rtl'>• [ ] **سه ترمینال** همزمان روشن (<span dir='ltr'>Django</span>، <span dir='ltr'>Worker</span>، <span dir='ltr'>Beat</span>)</span> <br>
<span dir='rtl'>• [ ] Worker تسک `sales.tasks.generate_daily_report` را کشف کرده</span> <br>
<span dir='rtl'>• [ ] Beat پیام <span dir='ltr'>`beat: Starting...`</span> را داده</span> <br>
<span dir='rtl'>• [ ] با دکمه‌ی Generate Report Now، گزارش در Worker چاپ می‌شود</span> <br>
<span dir='rtl'>• [ ] ایمیل گزارش در ترمینال Django چاپ می‌شود</span> <br>

</div>

---

## 🧠 مفاهیم کلیدی

<div align='right' dir='rtl'>

<span dir='rtl'>1. **Celery Beat** یک **زمان‌بند** است که تسک‌ها را در زمان مشخص به صف می‌فرستد.</span> <br>
<span dir='rtl'>2. **Beat و Worker دو پروسه‌ی جداگانه‌اند.** هر دو باید روشن باشند.</span> <br>
<span dir='rtl'>3. **`CELERY_BEAT_SCHEDULE`** تعریف می‌کند چه تسکی، کِی اجرا شود.</span> <br>
<span dir='rtl'>4. **`crontab(hour=2, minute=0)`** = هر روز ساعت ۲:۰۰ صبح.</span> <br>
<span dir='rtl'>5. **`crontab`** فرمت استانداردی برای زمان‌بندی است (ساعت، دقیقه، روز، ماه، روز هفته).</span> <br>
<span dir='rtl'>6. **برای تست:** می‌توان با `schedule=60.0` هر ۶۰ ثانیه اجرا کرد.</span> <br>
<span dir='rtl'>7. **این الگو استاندارد صنعت است** — هر سیستمی که گزارش شبانه، پاک‌سازی، یا ایمیل دوره‌ای دارد.</span> <br>

</div>

---

## ⚠️ امنیت — این پروژه چه چیزهایی را انجام نمی‌دهد

<div align='center' dir='rtl'>

| تنظیم |<span dir='rtl'> فعلی (dev) </span>|<span dir='rtl'> نیاز production </span>|
|-------|-----------|-----------------|
| <span dir='ltr'>`SECRET_KEY`</span> |<span dir='rtl'> پیش‌فرض جنگو </span>|<span dir='rtl'> راز تصادفی در <span dir='ltr'>`.env`</span> </span>|
| <span dir='ltr'>`DEBUG`</span> | <span dir='ltr'>`True`</span> | <span dir='ltr'>`False`</span> |
| <span dir='ltr'>`ALLOWED_HOSTS`</span> |<span dir='rtl'> پیش‌فرض </span>|<span dir='rtl'> دامنه‌ی واقعی </span>|
| <span dir='ltr'>Redis auth</span> |<span dir='rtl'> ندارد </span>|<span dir='rtl'> رمز + <span dir='ltr'>`bind 127.0.0.1`</span> </span>|
| <span dir='ltr'>EMAIL_BACKEND</span> | <span dir='ltr'>console</span> |<span dir='rtl'> SMTP واقعی </span>|
|<span dir='rtl'> احراز هویت کاربر </span>|<span dir='rtl'> ندارد </span>|<span dir='rtl'> <span dir='ltr'>login required</span> |

</div>

**کجا پوشش می‌دهیم:** درس ۲۸ تا ۳۲ (فصل دیپلوی).

---

## 🔴 این پروژه هنوز چه چیزهایی را پوشش نمی‌دهد

<div align='center' dir='rtl'>

| ویژگی | پوشش؟ |
|-------|--------|
|<span dir='rtl'> Beat با crontab </span>| ✅ |
|<span dir='rtl'> اجرای دستی برای تست </span>| ✅ |
|<span dir='rtl'> گزارش خودکار </span>| ✅ |
|<span dir='rtl'> Beat با interval (هر N ثانیه) </span>|<span dir='rtl'> ❌ (درس ۸) </span>|
|<span dir='rtl'> Beat با timezone‌های مختلف </span>|<span dir='rtl'> ❌ (درس ۸) </span>|
|<span dir='rtl'> صف‌های اولویت‌دار </span>|<span dir='rtl'> ❌ (درس ۸) </span>|
|<span dir='ltr'> Dead-Letter Queue </span>|<span dir='rtl'> ❌ (درس ۹) </span>|
|<span dir='rtl'> مانیتورینگ Beat </span>|<span dir='rtl'> ❌ (درس ۱۰) </span>|

</div>

---

## ⏭ جلسه بعد

**درس ۸ — صف‌های اولویت‌دار و مسیریابی تسک**

فایل: `fa/08-priority-queues/README.md`
