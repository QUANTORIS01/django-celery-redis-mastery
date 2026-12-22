<div align='right' dir='rtl'>

[🇬🇧 English](/projects/21-pdf-excel-report-generation/README.md)

</div>

# پروژه ۲۱ — تولید گزارش PDF/Excel

## 🎯 هدف این پروژه

یه مینی‌پروژه‌ی **SaaS Analytics** که **گزارش <span dir='ltr'>PDF</span>، <span dir='ltr'>Excel</span>، یا ZIP** رو به‌صورت **ناهمگام** تولید می‌کنه:

<div align='right' dir='rtl'>

<span dir='rtl'>• کاربر **نوع گزارش** (<span dir='ltr'>Sales</span> / <span dir='ltr'>Customers</span> / <span dir='ltr'>Inventory</span>)، **فرمت** (<span dir='ltr'>PDF</span> / <span dir='ltr'>Excel</span> / <span dir='ltr'>ZIP</span>)، و **بازه‌ی زمانی** رو انتخاب می‌کنه.</span> <br>
<span dir='rtl'>• درخواست به‌عنوان یه **تسک <span dir='ltr'>Celery</span>** صف می‌شه — کاربر بلاک نمی‌شه.</span> <br>
<span dir='rtl'>• **نوار پیشرفت** وضعیت زنده رو با **<span dir='ltr'>Redis Hash</span>** + <span dir='ltr'>polling</span> نشون می‌ده.</span> <br>
<span dir='rtl'>• وقتی تموم شد، فایل روی دیسک ذخیره می‌شه و **دکمه‌ی دانلود** ظاهر می‌شه.</span> <br>

</div>

<div align='right' dir='rtl'>

**هر `ReportRequest` از این مراحل می‌گذره:** <span dir='ltr'>`pending`</span> ← <span dir='ltr'>`processing`</span> ← <span dir='ltr'>`ready`</span> (یا `failed`).

</div>

---

## 📚 درسنامه مرتبط

<div align='right' dir='rtl'>

<span dir='rtl'>• 🇮🇷 [**درس ۲۱ — تولید گزارش PDF/Excel**](/fa/21-pdf-excel-report-generation/README.md)</span> <br>
<span dir='rtl'>• 🇬🇧 [<span dir='ltr'>Lesson 21 — PDF/Excel Report Generation</span>](/en/21-pdf-excel-report-generation/README.md)</span> <br>

</div>

---

## 🧠 چرا این پروژه؟

### داستان روزمره

<div align='right' dir='rtl'>

<span dir='rtl'>تصور کن یه **داشبورد <span dir='ltr'>SaaS</span>** داری. مدیر فروش می‌خواد گزارش هفتگی بگیره:</span> <br>
<span dir='rtl'>• «گزارش فروش، ۳۰ روز اخیر، <span dir='ltr'>PDF</span>» رو انتخاب می‌کنه</span> <br>
<span dir='rtl'>• «<span dir='ltr'>Generate</span>» رو می‌زنه</span> <br>
<span dir='rtl'>**بدون <span dir='ltr'>Celery</span>:** مرورگر ۵ تا ۱۵ ثانیه گیر می‌کنه (سرور ۱۰,۰۰۰ ردیف جمع می‌کنه و <span dir='ltr'>PDF</span> می‌سازه).</span> <br>
<span dir='rtl'>**با <span dir='ltr'>Celery</span>:** درخواست فوری برمی‌گرده، نوار پیشرفت پر می‌شه، وقتی آماده شد دکمه‌ی دانلود ظاهر می‌شه.</span> <br>

</div>

### این پروژه در بازار کار چه استفاده‌ای داره؟

<div align='right' dir='rtl'>

<span dir='rtl'>هر پلتفرم <span dir='ltr'>SaaS</span> / <span dir='ltr'>fintech</span> / <span dir='ltr'>CRM</span> که **گزارش قابل دانلود** ارائه می‌ده، همین الگو رو داره:</span> <br>
<span dir='rtl'>• **<span dir='ltr'>SaaS analytics</span>** — گزارش هفتگی/ماهانه (<span dir='ltr'>PDF</span> + <span dir='ltr'>Excel</span>)</span> <br>
<span dir='rtl'>• **<span dir='ltr'>Fintech</span>** — گزارش تراکنش، <span dir='ltr'>VAT</span>، صورت‌حساب</span> <br>
<span dir='rtl'>• **<span dir='ltr'>CRM</span>** — گزارش مشتری، خلاصه‌ی <span dir='ltr'>pipeline</span></span> <br>
<span dir='rtl'>• **فروشگاه آنلاین** — گزارش فروش، موجودی، بازگشت وجه</span> <br>
<span dir='rtl'>• **<span dir='ltr'>HR</span>** — گزارش حقوق، خلاصه‌ی حضور</span> <br>
<span dir='rtl'>**همه‌شون یه الگو دارن:** «درخواست ← تولید ناهمگام ← ذخیره‌ی فایل ← دانلود».</span> <br>

</div>

---

## 🛠️ چه چیزهایی می‌سازیم؟

### مدل‌های دامنه (<span dir='ltr'>`sales/models.py`</span>, <span dir='ltr'>`reports/models.py`</span>)

<div align='right' dir='rtl'>

<span dir='rtl'>1. **`Order`** (اپ <span dir='ltr'>sales</span>) — داده‌ی منبع: <span dir='ltr'>customer</span>، <span dir='ltr'>product</span>، <span dir='ltr'>quantity</span>، <span dir='ltr'>price</span>، <span dir='ltr'>total</span>، <span dir='ltr'>status</span>، <span dir='ltr'>created_at</span></span> <br>
<span dir='rtl'>2. **`ReportRequest`** — درخواست کاربر: <span dir='ltr'>type</span>، <span dir='ltr'>format</span>، بازه‌ی زمانی، <span dir='ltr'>status</span>، <span dir='ltr'>error</span></span> <br>
<span dir='rtl'>3. **`GeneratedReport`** — فایل تولیدشده: <span dir='ltr'>file</span>، <span dir='ltr'>filename</span>، <span dir='ltr'>file_size</span></span> <br>

</div>

### تسک‌های <span dir='ltr'>Celery</span> (`reports/tasks.py`)

<div align='right' dir='rtl'>

<span dir='rtl'>1. **`process_report_request`** — جمع‌آوری داده ← رندر فایل ← ذخیره ← علامت `ready`</span> <br>
<span dir='rtl'>2. **`cleanup_old_reports`** — <span dir='ltr'>Beat</span> هر ساعت، گزارش‌های قدیمی‌تر از ۷ روز رو پاک می‌کنه</span> <br>

</div>

### سرویس‌های <span dir='ltr'>Redis</span> (<span dir='ltr'>`reports/services/`</span>)

<div align='right' dir='rtl'>

<span dir='rtl'>• **<span dir='ltr'>`lock.py`</span>** — `SET NX EX` برای هر درخواست — جلوگیری از پردازش دوگانه</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`progress.py`</span>** — <span dir='ltr'>Redis Hash</span> برای پیشرفت زنده (<span dir='ltr'>percent</span>، <span dir='ltr'>message</span>، <span dir='ltr'>status</span>)</span> <br>

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'><span dir='ltr'>Renderer</span> (`reports/services/renderer.py`)</span>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>• **<span dir='ltr'>`collect`</span>** — کوئری از <span dir='ltr'>DB</span> و ساخت دیکشنری نرمال‌شده‌ی <span dir='ltr'>`{title, columns, rows}`</span></span> <br>
<span dir='rtl'>• **<span dir='ltr'>`render`</span>** — مسیریابی به <span dir='ltr'>PDF</span> / <span dir='ltr'>Excel</span> / <span dir='ltr'>ZIP</span></span> <br>
<span dir='rtl'>• **<span dir='ltr'>`_render_pdf`</span>** — <span dir='ltr'>`reportlab`</span> (<span dir='ltr'>PDF</span> پایتون خالص، بدون کتابخونه‌ی سیستمی)</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`_render_excel`</span>** — <span dir='ltr'>`openpyxl`</span> (<span dir='ltr'>Excel</span> با هدر استایل‌شده)</span> <br>
<span dir='rtl'>• **<span dir='ltr'>ZIP</span>** — <span dir='ltr'>`zipfile`</span> (ترکیب <span dir='ltr'>PDF</span> + <span dir='ltr'>Excel</span>)</span> <br>

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'><span dir='ltr'>UI</span> (HTML/CSS خام + JS خام)</span>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>• **<span dir='ltr'>`dashboard.html`</span>** — لیست درخواست‌های کاربر</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`create.html`</span>** — فرم: نوع گزارش، فرمت، بازه‌ی زمانی</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`detail.html`</span>** — نوار پیشرفت + <span dir='ltr'>polling</span> + دکمه‌ی دانلود</span> <br>

</div>

---

## 📁 ساختار پروژه

```
21-pdf-excel-report-generation/
├── config/
│   ├── __init__.py
│   ├── celery.py
│   ├── settings.py
│   └── urls.py
├── sales/
│   ├── models.py
│   ├── admin.py
│   ├── apps.py
│   ├── management/commands/seed_sales.py
│   └── migrations/
└── reports/
    ├── models.py
    ├── admin.py
    ├── tasks.py
    ├── signals.py
    ├── apps.py
    ├── forms.py
    ├── views.py
    ├── api.py
    ├── urls.py
    ├── services/
    │   ├── redis_client.py
    │   ├── lock.py
    │   ├── progress.py
    │   └── renderer.py
    ├── templates/reports/
    │   ├── base.html
    │   ├── dashboard.html
    │   ├── create.html
    │   └── detail.html
    ├── templates/registration/
    │   └── login.html
    └── static/reports/
        └── reports.css
```

---

## 🧰 پیش‌نیازها

<div align='right' dir='rtl'>

<span dir='rtl'>• **<span dir='ltr'>Python 3.10+</span>**</span> <br>
<span dir='rtl'>• **<span dir='ltr'>Django 5.2.8+</span>** (<span dir='ltr'>5.0.x</span> با <span dir='ltr'>Python 3.14</span> کرش می‌کنه)</span> <br>
<span dir='rtl'>• **<span dir='ltr'>Redis</span> (Memurai) در حال اجرا روی <span dir='ltr'>localhost:6379</span>**</span> <br>

</div>

```bash
memurai-cli ping
# Expect: PONG
```

---

## 📦 پکیج‌ها

<div align='center' dir='rtl'>

| پکیج | هدف |
|------|------|
| <span dir='ltr'>`Django>=5.2.8,<5.3`</span> |<span dir='rtl'> فریم‌ورک وب </span>|
| <span dir='ltr'>`celery==5.4.0`</span> |<span dir='rtl'> صف تسک </span>|
| <span dir='ltr'>`redis>=6.1.0`</span> |<span dir='rtl'> کلاینت <span dir='ltr'>Redis</span> </span>|
| <span dir='ltr'>`packaging==24.2`</span> |<span dir='rtl'> مقایسه‌ی نسخه (نیاز <span dir='ltr'>Celery</span>) </span>|
| <span dir='ltr'>`reportlab>=4.0.0`</span> |<span dir='rtl'> **تولید <span dir='ltr'>PDF</span>** (پایتون خالص) </span>|
| <span dir='ltr'>`openpyxl>=3.1.2`</span> |<span dir='rtl'> **تولید <span dir='ltr'>Excel</span>** (<span dir='ltr'>XLSX</span>) </span>|

</div>

---

## 🚀 اجرا

### ترمینال ۱ — راه‌اندازی

```powershell
cd projects/21-pdf-excel-report-generation
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py makemigrations sales reports
python manage.py migrate
python manage.py seed_sales --count 200
python manage.py createsuperuser
python manage.py runserver
```

### ترمینال ۲ — Worker (⚠️ ویندوز: <span dir='ltr'>`--pool=solo`</span>)

```powershell
celery -A config worker -l info -Q reports,default --pool=solo
```

### ترمینال ۳ — Beat (اختیاری، برای cleanup)

```powershell
celery -A config beat -l info
```

---

## 🧪 تست

### تست ۱ — گزارش فروش (PDF)

<div align='right' dir='rtl'>

<span dir='rtl'>۱. لاگین کن، برو <span dir='ltr'>`/requests/create/`</span></span> <br>
<span dir='rtl'>۲. انتخاب کن:</span> <br>
<span dir='rtl' style='margin-right:32px;'>⁌ **<span dir='ltr'>Report type</span>:** <span dir='ltr'>Sales</span></span> <br>
<span dir='rtl' style='margin-right:32px;'>⁌ **<span dir='ltr'>Format</span>:** <span dir='ltr'>PDF</span></span> <br>
<span dir='rtl' style='margin-right:32px;'>⁌ **<span dir='ltr'>Date from / to</span>:** ۳۰ روز اخیر (پیش‌فرض)</span> <br>
<span dir='rtl'>۳. **<span dir='ltr'>Generate</span>** بزن</span> <br>
<span dir='rtl'>۴. **انتظار:** صفحه‌ی جزئیات، نوار پیشرفت <span dir='ltr'>`20% → 60% → 90% → 100%`</span></span> <br>
<span dir='rtl'>۵. Worker لاگ: <span dir='ltr'>`Task reports.tasks.process_report_request[...] succeeded: 'Report 1 ready: sales_1.pdf'`</span></span> <br>
<span dir='rtl'>۶. دکمه‌ی **<span dir='ltr'>Download</span>** ظاهر می‌شه</span> <br>

</div>

### تست ۲ — گزارش مشتری‌ها (Excel)

<div align='right' dir='rtl'>

<span dir='rtl'>همون روند، ولی **<span dir='ltr'>Customers</span>** + **<span dir='ltr'>Excel</span>** انتخاب کن.</span> <br>
<span dir='rtl'>• Worker: <span dir='ltr'>`Report 2 ready: customers_2.xlsx`</span></span> <br>
<span dir='rtl'>• دانلود ← <span dir='ltr'>Excel</span> با ستون‌های: <span dir='ltr'>Customer</span>, <span dir='ltr'>Email</span>, <span dir='ltr'>Orders</span>, <span dir='ltr'>Total Spent</span></span> <br>

</div>

### تست ۳ — گزارش موجودی (ZIP)

<div align='right' dir='rtl'>

<span dir='rtl'>**<span dir='ltr'>Inventory</span>** + **<span dir='ltr'>PDF + Excel (ZIP)</span>** انتخاب کن.</span> <br>
<span dir='rtl'>• Worker: <span dir='ltr'>`Report 3 ready: inventory_3.zip`</span></span> <br>
<span dir='rtl'>• دانلود ← <span dir='ltr'>ZIP</span> با دو فایل <span dir='ltr'>PDF</span> + <span dir='ltr'>Excel</span></span> <br>

</div>

### تست ۴ — فایل‌ها روی دیسک

<div align='right' dir='rtl'>

<span dir='rtl'><span dir='ltr'>`media/reports/`</span> رو چک کن:</span> <br>
<span dir='rtl'>• <span dir='ltr'>`sales_1.pdf`</span>، <span dir='ltr'>`customers_2.xlsx`</span>، <span dir='ltr'>`inventory_3.zip`</span></span> <br>

</div>

### تست ۵ — ادمین

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`/admin/reports/reportrequest/`</span> ← <span dir='ltr'>`status=ready`</span>، <span dir='ltr'>`finished_at`</span> پر</span> <br>
<span dir='rtl'>• <span dir='ltr'>`/admin/reports/generatedreport/`</span> ← ۳ ردیف با <span dir='ltr'>filename</span></span> <br>

</div>

### تست ۶ — <span dir='ltr'>Cleanup</span> (Beat، اختیاری)

<div align='right' dir='rtl'>

<span dir='rtl'>صبر کن برای تسک ساعتی <span dir='ltr'>Beat</span>:</span> <br>

</div>

```
Scheduler: Sending due task cleanup-old-reports-every-hour
```

<div align='right' dir='rtl'>

<span dir='rtl'>هر گزارش قدیمی‌تر از ۷ روز (<span dir='ltr'>`REPORT_CLEANUP_DAYS`</span>) پاک می‌شه (فایل + ردیف).</span> <br>

</div>

---

## ✅ چک‌لیست موفقیت

<div align='right' dir='rtl'>

<span dir='rtl'>• [ ] <span dir='ltr'>`memurai-cli ping`</span> ← `PONG`</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>`python manage.py migrate`</span> بدون خطا</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>`seed_sales --count 200`</span> ← ۲۰۰ <span dir='ltr'>order</span></span> <br>
<span dir='rtl'>• [ ] Worker با <span dir='ltr'>`--pool=solo`</span></span> <br>
<span dir='rtl'>• [ ] تست ۱: <span dir='ltr'>Sales</span> <span dir='ltr'>PDF</span> ← دانلود</span> <br>
<span dir='rtl'>• [ ] تست ۲: <span dir='ltr'>Customers</span> <span dir='ltr'>Excel</span> ← دانلود</span> <br>
<span dir='rtl'>• [ ] تست ۳: <span dir='ltr'>Inventory</span> <span dir='ltr'>ZIP</span> ← دانلود (۲ فایل)</span> <br>
<span dir='rtl'>• [ ] تست ۴: <span dir='ltr'>`media/reports/`</span> پر</span> <br>
<span dir='rtl'>• [ ] تست ۵: Admin: <span dir='ltr'>`ready`</span> + فایل‌ها</span> <br>
<span dir='rtl'>• [ ] تست ۶: <span dir='ltr'>Beat</span> <span dir='ltr'>cleanup</span> (اختیاری)</span> <br>

</div>

---

## 🧠 مفاهیم کلیدی

<div align='right' dir='rtl'>

<span dir='rtl'>1. **تولید ناهمگام فایل** — کاربر بلاک نمی‌شه</span> <br>
<span dir='rtl'>2. **<span dir='ltr'>Progress</span> در <span dir='ltr'>Redis Hash</span>** — <span dir='ltr'>`HSET`</span> + <span dir='ltr'>`HINCRBY`</span> برای وضعیت زنده</span> <br>
<span dir='rtl'>3. **انتقال اتمیک** — <span dir='ltr'>`filter(pk=..., status=PENDING).update(status=PROCESSING)`</span> — فقط یه worker برنده</span> <br>
<span dir='rtl'>4. **<span dir='ltr'>Distributed Lock</span>** — <span dir='ltr'>`SET NX EX`</span> برای هر درخواست</span> <br>
<span dir='rtl'>5. **<span dir='ltr'>DLQ</span> با <span dir='ltr'>signals</span>** — <span dir='ltr'>`task_failure`</span> ← <span dir='ltr'>`reports:dlq`</span></span> <br>
<span dir='rtl'>6. **<span dir='ltr'>Beat cleanup</span>** — حذف خودکار گزارش‌های قدیمی</span> <br>
<span dir='rtl'>7. **<span dir='ltr'>`FileResponse`</span>** — پاسخ استریم دانلود جنگو</span> <br>
<span dir='rtl'>8. **<span dir='ltr'>signal `post_delete`</span>** — پاک‌سازی فایل موقع حذف ردیف</span> <br>
<span dir='rtl'>9. **<span dir='ltr'>`reportlab`</span>** — تولید PDF خالص پایتون</span> <br>
<span dir='rtl'>10. **<span dir='ltr'>`openpyxl`</span>** — <span dir='ltr'>XLSX</span> با هدر استایل‌شده</span> <br>
<span dir='rtl'>11. **<span dir='ltr'>`zipfile`</span>** — ترکیب <span dir='ltr'>PDF</span> + <span dir='ltr'>Excel</span> در یه ZIP</span> <br>
<span dir='rtl'>12. **<span dir='ltr'>Retry</span> + <span dir='ltr'>`acks_late`</span>** — <span dir='ltr'>`autoretry_for=(Exception,)`</span></span> <br>

</div>

---

## ⚠️ امنیت

<div align='center' dir='rtl'>

| تنظیم |<span dir='rtl'> فعلی (dev) </span>|<span dir='rtl'> نیاز production </span>|
|-------|-----------|-----------------|
| <span dir='ltr'>`SECRET_KEY`</span> |<span dir='rtl'> Hard-coded </span>|<span dir='rtl'> راز تصادفی در <span dir='ltr'>`.env`</span> </span>|
| <span dir='ltr'>`DEBUG`</span> | <span dir='ltr'>`True`</span> | <span dir='ltr'>`False`</span> |
| <span dir='ltr'>Redis auth</span> |<span dir='rtl'> ندارد </span>|<span dir='rtl'> رمز + <span dir='ltr'>`bind 127.0.0.1`</span> </span>|
| <span dir='ltr'>`MEDIA_ROOT`</span> |<span dir='rtl'> دیسک محلی </span>|<span dir='rtl'> S3 / MinIO </span>|
| <span dir='rtl'>دسترسی گزارش </span>|<span dir='rtl'> `owner`-scoped </span>|<span dir='rtl'> Signed URLs + audit log </span>|
| <span dir='ltr'>Cleanup</span> |<span dir='rtl'> Beat ۱ساعت، ۷ روز </span>|<span dir='rtl'> قابل تنظیم per tenant </span>|

</div>

<div align='right' dir='rtl'>

**کجا پوشش می‌دهیم:** درس ۲۸ تا ۳۲ (فصل دیپلوی).

</div>

---

## ⏭ جلسه بعد

<div align='right' dir='rtl'>

<span dir='rtl'>**درس ۲۲ — <span dir='ltr'>Rate Limiting</span> + <span dir='ltr'>Locks</span> + <span dir='ltr'>Ad Serving</span>**</span> <br>
<span dir='rtl'>فایل: `fa/22-rate-limiting-locks-ad-serving/README.md`</span> <br>

</div>
