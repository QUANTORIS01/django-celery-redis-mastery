<div align='right' dir='rtl'>

[🇬🇧 English](/projects/04-pdf-report-generation/README.md)

</div>

# پروژه ۰۴ — تولید گزارش PDF با Celery و Redis

## 🎯 هدف این پروژه

یک اپ جنگو که **گزارش PDF فروش** را در پس‌زمینه تولید می‌کند، **وضعیت لحظه‌ای** تولید را در مرورگر نشان می‌دهد، و **در صورت خطا خودکار retry می‌کند**.

این پروژه **یک الگوی متفاوت** از پروژه ۰۳ است:

<div align='center' dir='rtl'>

|<span dir='rtl'> در پروژه ۰۳ (ایمیل) </span>|<span dir='rtl'> در پروژه ۰۴ (گزارش) </span>|
|----------------------|----------------------|
|<span dir='rtl'> کاربر منتظر نمی‌ماند </span>|<span dir='rtl'> **کاربر منتظر است** تا نتیجه آماده شود </span>|
|<span dir='rtl'> وضعیت تسک اهمیت ندارد </span>|<span dir='rtl'> **وضعیت تسک همه‌چیز است** |
|<span dir='rtl'> هیچ خروجی‌ای به کاربر نمی‌رسد </span>|<span dir='rtl'> **کاربر فایل PDF دانلود می‌کند** </span>|
|<span dir='rtl'> خطا فقط لاگ می‌شود </span>|<span dir='rtl'> **خطا خودکار retry می‌شود** </span>|

</div>

این دقیقاً همان الگویی است که در **داشبوردهای مدیریتی، فروشگاه‌های اینترنتی، SaaS** و **سیستم‌های گزارش‌گیری** استفاده می‌شود: تولید فاکتور، گزارش فروش، خروجی اکسل، و هر چیزی که کاربر باید منتظر آماده شدنش بماند.

---

## 📚 درسنامه مرتبط

این پروژه همراه درس زیر است. **قبل از شروع، درس را بخوان:**

<div align='right' dir='rtl'>

<span dir='rtl'>• 🇮🇷 [**درس ۴ — وضعیت تسک‌ها، نتایج و تلاش مجدد (Retry)**](/fa/04-task-states-and-errors/README.md)</span> <br>

</div>

نسخه انگلیسی:

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>🇬🇧</span> [Lesson 4 — Task States, Results, and Retry](/en/04-task-states-and-errors/README.md)</span> <br>

</div>

> ⚠️ درسنامه توضیح می‌دهد **چرا** به وضعیت تسک، Result Backend و retry نیاز داریم.
> این README توضیح می‌دهد **چطور پروژه را بسازی و اجرا کنی**.

---

## 📁 ساختار پروژه

```
04-pdf-report-generation/
├── .venv/
├── requirements.txt
├── manage.py
├── config/
│   ├── __init__.py          ← Celery را به جنگو وصل می‌کند
│   ├── celery.py            ← تعریف اپ Celery
│   ├── settings.py          ← تنظیمات CELERY_* + MEDIA_ROOT + TRACK_STARTED
│   └── urls.py
├── reports/
│   ├── tasks.py             ← تسک تولید PDF (با retry)
│   ├── views.py             ← ۴ ویو: فرم، وضعیت، JSON وضعیت، دانلود
│   └── urls.py
├── templates/reports/
│   ├── form.html            ← فرم انتخاب بازه تاریخ
│   └── status.html          ← صفحه‌ی وضعیت با polling خودکار
└── media/reports/           ← PDFها اینجا ذخیره می‌شن (gitignored)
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
cd projects/04-pdf-report-generation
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
| <span dir='ltr'>`solo`</span> |<span dir='rtl'> هر سیستم </span>|<span dir='rtl'> ✅ کار می‌کند (روی لینوکس کندتر) </span>|
| <span dir='ltr'>`solo`</span> |<span dir='rtl'> **ویندوز** </span>|<span dir='rtl'> ✅ **الزامی** </span>|

</div>

**اگر روی ویندوز Worker فقط <span dir='ltr'>`Task ... received`</span> نشان می‌دهد و چیزی بعدش نمی‌آید، <span dir='ltr'>`--pool=solo`</span> را اضافه کن.**

---

## 🧪 قدم‌به‌قدم تأیید

### قدم ۱ — Worker تمیز بالا می‌آید

باید ببینی:

```
[tasks]
  . reports.tasks.generate_sales_report
```

**یعنی چه؟** Celery همه اپ‌های نصب‌شده جنگو را اسکن کرد، فایل `reports/tasks.py` را پیدا کرد، و `generate_sales_report` را ثبت کرد.

---

### قدم ۲ — تست سناریوی موفق (Happy Path)

<div align='right' dir='rtl'>

<span dir='rtl'>1. برو به <span dir='ltr'>`http://127.0.0.1:8000/reports/`</span></span> <br>
<span dir='rtl'>2. <span dir='ltr'>**Start Date**</span>: `2026-11-01`</span> <br>
<span dir='rtl'>3. <span dir='ltr'>**End Date**</span>: `2026-11-30`</span> <br>
<span dir='rtl'>4. تیک **Simulate failure** را **نزن**</span> <br>
<span dir='rtl'>5. **Generate Report** را بزن</span> <br>

</div>

**چه اتفاقی می‌افتد؟**

صفحه به <span dir='ltr'>`/reports/status/<task_id>/`</span> منتقل می‌شود و **به‌طور خودکار هر ۱.۵ ثانیه** وضعیت را از سرور می‌پرسد.

انتظار در مرورگر:

<div align='center' dir='rtl'>

| زمان | وضعیت | رنگ |
|------|-------|-----|
|<span dir='rtl'> ۰-۱ ثانیه </span>|<span dir='rtl'> `PENDING` — <span dir='ltr'>«Waiting in the queue...»</span> </span>|<span dir='rtl'> زرد </span>|
|<span dir='rtl'> ۱-۲ ثانیه </span>|<span dir='rtl'> `STARTED` — <span dir='ltr'>«Processing...»</span> </span>|<span dir='rtl'> زرد </span>|
|<span dir='rtl'> ۳-۵ ثانیه </span>|<span dir='rtl'> `SUCCESS` — <span dir='ltr'>«Done!»</span> + لینک دانلود </span>|<span dir='rtl'> سبز </span>|

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>6. روی **⬇️ Download PDF** کلیک کن ← فایل PDF باز می‌شود.</span>

</div>

**انتظار در ترمینال Worker:**

```
[INFO/MainProcess] Task reports.tasks.generate_sales_report[...] received
[WARNING/MainProcess] [Attempt 1] Generating report: 2026-11-01 to 2026-11-30
[INFO/MainProcess] Task reports.tasks.generate_sales_report[...] succeeded in 5.04s:
{'filename': 'sales_report_20261121_150354.pdf', 'size_bytes': 1729}
```

---

### قدم ۳ — تست سناریوی Retry

<div align='right' dir='rtl'>

<span dir='rtl'>1. دوباره برو به `/reports/`</span> <br>
<span dir='rtl'>2. تیک **Simulate failure** را **بزن**</span> <br>
<span dir='rtl'>3. **Generate Report** را بزن</span> <br>

</div>

**چه اتفاقی می‌افتد؟**

تسک عمداً دو بار شکست می‌خورد، هر بار Celery خودکار retry می‌کند، و بار سوم موفق می‌شود.

انتظار در مرورگر:

<div align='center' dir='rtl'>

| زمان | وضعیت | رنگ |
|------|-------|-----|
|<span dir='rtl'> ۰-۱ ثانیه </span>|<span dir='rtl'> `PENDING` </span>|<span dir='rtl'> زرد </span>|
|<span dir='rtl'> ۱-۲ ثانیه </span>|<span dir='rtl'> <span dir='ltr'>`STARTED`</span> ← `RETRY` (بار اول) </span>|<span dir='rtl'> نارنجی </span>|
|<span dir='rtl'> ۲-۳ ثانیه </span>|<span dir='rtl'> <span dir='ltr'>`STARTED`</span> ← `RETRY` (بار دوم) </span>|<span dir='rtl'> نارنجی </span>|
|<span dir='rtl'> ۴-۸ ثانیه </span>|<span dir='rtl'> <span dir='ltr'>`STARTED`</span> ← `SUCCESS` </span>|<span dir='rtl'> سبز </span>|

</div>

**انتظار در ترمینال Worker:**

```
[Attempt 1] Generating report: 2026-11-01 to 2026-11-30
[Attempt 1] Simulated failure - will retry
Task ... retry: Retry in 0s

[Attempt 2] Generating report: 2026-11-01 to 2026-11-30
[Attempt 2] Simulated failure - will retry
Task ... retry: Retry in 2s

[Attempt 3] Generating report: 2026-11-01 to 2026-11-30
Task ... succeeded in 5.08s: {...}
```

**نکته‌ی جالب:** بین تلاش‌ها فاصله‌ی افزایشی وجود دارد (۰ ثانیه ← ۲ ثانیه). این همان **exponential backoff** است که در درس ۴ توضیح می‌دهیم.

---

## ✅ چک‌لیست موفقیت

<div align='right' dir='rtl'>

<span dir='rtl'>• [ ] `redis-cli ping` مقدار `PONG` برمی‌گرداند</span> <br>
<span dir='rtl'>• [ ] Worker بالا می‌آید و `generate_sales_report` را کشف می‌کند</span> <br>
<span dir='rtl'>• [ ] **تست ۱ (بدون Simulate)**: وضعیت از <span dir='ltr'>`PENDING`</span> ← <span dir='ltr'>`STARTED`</span> ← <span dir='ltr'>`SUCCESS`</span> می‌رود</span> <br>
<span dir='rtl'>• [ ] **تست ۱**: PDF دانلود می‌شود و محتوایش درست است</span> <br>
<span dir='rtl'>• [ ] **تست ۲ (با Simulate)**: وضعیت دو بار به `RETRY` می‌رود</span> <br>
<span dir='rtl'>• [ ] **تست ۲**: بار سوم `SUCCESS` می‌شود</span> <br>
<span dir='rtl'>• [ ] روی ویندوز از <span dir='ltr'>`--pool=solo`</span> استفاده شده</span> <br>
<span dir='rtl'>• [ ] فایل PDF در <span dir='ltr'>`media/reports/`</span> ذخیره شده</span> <br>

</div>

اگر همه تیک خورد ← ✅ **پروژه کار می‌کند**.

---

## 🧠 مفاهیم کلیدی (تکرار برای تثبیت)

<div align='right' dir='rtl'>

<span dir='rtl'>1. **<span dir='ltr'>`.delay()`</span> تسک را در صف می‌گذارد و فوراً task_id برمی‌گرداند.** ویو از این task_id برای پیگیری استفاده می‌کند.</span> <br>
<span dir='rtl'>2. **<span dir='ltr'>`AsyncResult(task_id)`</span> وضعیت تسک را از Result Backend می‌خواند.** بدون این، ما نمی‌دانستیم تسک کجاست.</span> <br>
<span dir='rtl'>3. **<span dir='ltr'>`@shared_task(bind=True, ...)`</span> به تابع اجازه می‌دهد به <span dir='ltr'>`self.request`</span> دسترسی داشته باشد** — یعنی بداند این چندمین تلاش است.</span> <br>
<span dir='rtl'>4. **<span dir='ltr'>`autoretry_for=(Exception,)`</span> یعنی هر خطایی را خودکار retry کن.**</span> <br>
<span dir='rtl'>5. **<span dir='ltr'>`retry_backoff=True`</span> یعنی بین تلاش‌ها فاصله بگذار** (<span dir='ltr'>۰s</span> ← <span dir='ltr'>۲s</span> ← <span dir='ltr'>۴s</span> ← ...).</span> <br>
<span dir='rtl'>6. **<span dir='ltr'>`max_retries=3`</span> یعنی حداکثر ۳ بار تلاش.** بعد از آن، تسک `FAILURE` می‌شود.</span> <br>
<span dir='rtl'>7. **<span dir='ltr'>`CELERY_TASK_TRACK_STARTED = True`</span>** باعث می‌شود وضعیت `STARTED` نمایش داده شود (نه فقط `PENDING`).</span> <br>
<span dir='rtl'>8. **Polling با JavaScript** — صفحه هر ۱.۵ ثانیه یک درخواست JSON به سرور می‌فرستد و UI را به‌روز می‌کند.</span> <br>
<span dir='rtl'>9. **<span dir='ltr'>`FileResponse`</span>** فایل PDF را از دیسک می‌خواند و به مرورگر کاربر می‌فرستد.</span> <br>
<span dir='rtl'>10. **این الگو در بازار کار استاندارد است** — هر داشبوردی که «گزارش بساز و دانلود کن» دارد، همین الگو را دارد.</span> <br>

</div>

---

## ⚠️ امنیت — این پروژه چه چیزهایی را انجام نمی‌دهد

این پروژه عمداً از مقادیر پیش‌فرض توسعه استفاده می‌کند:

<div align='center' dir='rtl'>

| تنظیم |<span dir='rtl'> فعلی (dev) </span>|<span dir='rtl'> نیاز production </span>|
|-------|-----------|-----------------|
| <span dir='ltr'>`SECRET_KEY`</span> |<span dir='rtl'> پیش‌فرض جنگو </span>|<span dir='rtl'> یک راز تصادفی در <span dir='ltr'>`.env`</span> </span>|
| <span dir='ltr'>`DEBUG`</span> | <span dir='ltr'>`True`</span> | <span dir='ltr'>`False`</span> |
| <span dir='ltr'>`ALLOWED_HOSTS`</span> |<span dir='rtl'> پیش‌فرض </span>|<span dir='rtl'> دامنه‌ی واقعی </span>|
|<span dir='rtl'> احراز هویت Redis </span>|<span dir='rtl'> ندارد </span>|<span dir='rtl'> رمز + <span dir='ltr'>`bind 127.0.0.1`</span> </span>|
|<span dir='rtl'> احراز هویت دانلود PDF </span>|<span dir='rtl'> ندارد (هر کسی با URL دانلود می‌کند) </span>|<span dir='rtl'> چک کنید کاربر مالک فایل است </span>|

</div>

**چرا فعلاً نادیده می‌گیریم:** تمرکز این پروژه روی Celery، وضعیت تسک و retry است. تنظیمات امنیتی حواس را پرت می‌کند.

**کجا پوشش می‌دهیم:** **درس ۲۸ تا ۳۲ (فصل دیپلوی)** — وقتی اپ روی سرور عمومی می‌رود و این موارد ریسک واقعی می‌شوند.

**از قبل محافظت شده:** فایل <span dir='ltr'>`.gitignore`</span> ریشه شامل <span dir='ltr'>`.env`</span> و <span dir='ltr'>`media/`</span> است، پس نه فایل حساس و نه فایل PDF در گیت کامیت نمی‌شوند.

---

## 🔴 این پروژه هنوز چه چیزهایی را پوشش نمی‌دهد

<div align='center' dir='rtl'>

| ویژگی | پوشش؟ |
|-------|--------|
|<span dir='rtl'> تسک غیرهمزمان پایه </span>| ✅ |
|<span dir='rtl'> نمایش وضعیت لحظه‌ای </span>| ✅ |
|<span dir='rtl'> Retry خودکار با backoff </span>| ✅ |
|<span dir='rtl'> دانلود خروجی </span>| ✅ |
|<span dir='rtl'> تسک‌های زمان‌بندی‌شده (Celery Beat) </span>|<span dir='rtl'> ❌ (درس ۷) </span>|
|<span dir='rtl'> صف‌های اولویت‌دار </span>|<span dir='rtl'> ❌ (درس ۸) </span>|
|<span dir='rtl'> Dead-Letter Queue (صف شکست‌ها) </span>|<span dir='rtl'> ❌ (درس ۹) </span>|
|<span dir='rtl'> Canvas: Chain, Group, Chord </span>|<span dir='rtl'> ❌ (درس ۶) </span>|
|<span dir='rtl'> مانیتورینگ با Flower </span>|<span dir='rtl'> ❌ (درس ۱۰) </span>|
|<span dir='rtl'> کش کردن نتیجه با Redis </span>|<span dir='rtl'> ❌ (فصل ۳) </span>|
|<span dir='rtl'> دیپلوی با Docker </span>|<span dir='rtl'> ❌ (درس ۲۹) </span>|

</div>

---

## ⏭ جلسه بعد

**درس ۵ — اجرای مطمئن: Idempotency و task_acks_late**

فایل: `fa/05-idempotency-and-acks-late/README.md`

در درس بعد یاد می‌گیریم چطور مطمئن شویم یک تسک **دقیقاً یک بار** اجرا می‌شود — حتی اگر Worker وسط کار کرش کند.
