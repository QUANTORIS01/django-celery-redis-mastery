<div align='right' dir='rtl'>

[🇬🇧 English](/en/21-pdf-excel-report-generation/README.md)

</div>

# درس ۲۱ — تولید گزارش PDF/Excel

## 🎯 هدف این درس

<div align='right' dir='rtl'>

<span dir='rtl'>در پایان این درس:</span> <br>
<span dir='rtl'>• می‌فهمی **تولید ناهمگام فایل** (Async File Generation) چیه و چرا برای گزارش‌گیری لازمه.</span> <br>
<span dir='rtl'>• یاد می‌گیری چطور **PDF** با `reportlab` و **Excel** با `openpyxl` و **ZIP** با `zipfile` بسازی.</span> <br>
<span dir='rtl'>• **هر خط از هر فایل** رو کامل، کلمه‌به‌کلمه، با **هدف** هر بخش یاد می‌گیری.</span> <br>
<span dir='rtl'>• هر مفهوم `Celery` و `Redis` رو **همون‌جا** با مثال روزمره از صفر یاد می‌گیری.</span> <br>
<span dir='rtl'>• هر سه پکیج جدید (`reportlab`, `openpyxl`, `zipfile`) رو **از صفر** یاد می‌گیری (چیه؟ چرا؟ چطور؟).</span> <br>
<span dir='rtl'>• یاد می‌گیری چطور **<span dir='ltr'>FileResponse</span>** (پاسخ دانلود) و **<span dir='ltr'>ContentFile</span>** (فایل در حافظه) رو در جنگو استفاده کنی.</span> <br>

</div>

---

## 🧠 بخش ۱: این پروژه چیه؟

<div align='right' dir='rtl'>

### <span dir='rtl'>تصور کن...</span> <br>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>تو یه **داشبورد SaaS Analytics** داری (پلتفرم تحلیل داده‌های فروش). مدیر فروش یه شرکت مشتری می‌خواد **گزارش هفتگی** بگیره. سه کار لازمه:</span> <br>
<span dir='rtl'>۱. **گزارش فروش** — لیست سفارش‌های این هفته به PDF</span> <br>
<span dir='rtl'>۲. **گزارش مشتری‌ها** — لیست مشتری‌ها و مجموع خریدشون به Excel</span> <br>
<span dir='rtl'>۳. **گزارش موجودی** — لیست محصولات پرفروش به PDF + Excel (یه ZIP)</span> <br>

</div>

### مشکل چیه؟ (و چرا Celery/Redis لازمه)

<div align='right' dir='rtl'>

<span dir='rtl'>**۱. کندی:** جمع‌آوری ۱۰,۰۰۰ ردیف از `DB` + تولید `PDF` بین ۵ تا ۱۵ ثانیه طول می‌کشه. اگه توی `request` کاربر انجام بشه، مرورگر ۱۵ ثانیه گیر می‌کنه. ← **Celery** (کار پس‌زمینه).</span> <br>
<span dir='rtl'>**۲. پیشرفت زنده:** کاربر باید ببینه «۲۰٪ (جمع‌آوری داده)» ← «۶۰٪ (رندر فایل)» ← «۹۰٪ (ذخیره)» ← «۱۰۰٪ (آماده)». ← **<span dir='ltr'>Redis Hash</span> + <span dir='ltr'>polling</span>**.</span> <br>
<span dir='rtl'>**۳. جلوگیری از پردازش دوگانه:** اگه کاربر دوبار روی `Generate` بزنه، یا دو `Worker` هم‌زمان تسک رو بردارن، نباید دوبار پردازش بشه. ← **<span dir='ltr'>Distributed Lock</span>** (`SET NX EX`) + **انتقال اتمیک** (<span dir='ltr'>`filter().update()`</span>).</span> <br>
<span dir='rtl'>**۴. پاک‌سازی:** گزارش‌های قدیمی باید خودکار حذف بشن (دیسک پر نشه). ← **Beat** هر ساعت.</span> <br>
<span dir='rtl'>**۵. Idempotency:** اگه تسک `retry` بشه، نباید فایل دوباره ساخته بشه یا ردیف تکراری ثبت بشه. ← **<span dir='ltr'>`unique_together`</span> + <span dir='ltr'>`OneToOneField`</span>**.</span> <br>

</div>

### داستان روزمره

<div align='right' dir='rtl'>

تصور کن یه **داشبورد فروش** داری. مدیر فروش می‌خواد گزارش هفتگی بگیره. **بدون این سیستم:** باید منتظر بمونه تا سرور `PDF` بسازه (۱۵ ثانیه). **با این سیستم:** دکمه رو می‌زنه، صفحه‌ی جدید باز می‌شه، نوار پیشرفت پر می‌شه، دکمه‌ی «دانلود» ظاهر می‌شه. **مثل چی؟** مثل وقتی توی تلگرام فایل بزرگ می‌فرستی: یه نوار پیشرفت می‌بینی، بعد فایل آماده می‌شه.</span> <br>

</div>

### این پروژه در بازار کار چه استفاده‌ای داره؟

<div align='right' dir='rtl'>

هر پلتفرم **SaaS / fintech / CRM** که گزارش قابل دانلود ارائه می‌ده، همین الگو رو داره:</span> <br>
<span dir='rtl'>• **SaaS Analytics** — گزارش هفتگی/ماهانه (`PDF` + `Excel`)</span> <br>
<span dir='rtl'>• **Fintech** — گزارش تراکنش، `VAT`، صورت‌حساب</span> <br>
<span dir='rtl'>• **CRM** — گزارش مشتری، خلاصه‌ی `pipeline`</span> <br>
<span dir='rtl'>• **فروشگاه آنلاین** — گزارش فروش، موجودی، بازگشت وجه</span> <br>
<span dir='rtl'>• **HR** — گزارش حقوق، خلاصه‌ی حضور</span> <br>
<span dir='rtl'>**همه‌شون یه الگو دارن:** «درخواست ← تولید ناهمگام ← ذخیره‌ی فایل ← دانلود».</span> <br>

</div>

---

## 🧰 بخش ۲: پیش‌نیازها

<div align='right' dir='rtl'>

### <span dir='rtl'>۱. `Python 3.10` یا بالاتر</span> <br>

</div>

```powershell
python --version
```

<div align='right' dir='rtl'>

<span dir='rtl'>**انتظار:** چیزی مثل `Python 3.14.0`.</span> <br>

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'>۲. `Redis` در حال اجرا</span> <br>

</div>

```bash
memurai-cli ping
```

<div align='right' dir='rtl'>

<span dir='rtl'>**انتظار:** `PONG`. اگه نه، `Start-Service Memurai`.</span> <br>

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'>۳. `Django 5.2.8` یا بالاتر</span> <br>

</div>

<div align='right' dir='rtl'>

⚠️ اگه از **`Python 3.14`** استفاده می‌کنی، `Django` نسخه <span dir='ltr'>`۵.۰.x`</span> **کرش می‌کنه** (خطای <span dir='ltr'>`AttributeError: 'super' object has no attribute 'dicts'`</span>). <span dir='ltr'>`Django`</span> باید <span dir='ltr'>`>=5.2.8`</span> باشه.

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'>۴. ویندوز: `Worker Celery` با <span dir='ltr'>`--pool=solo`</span></span> <br>

</div>

<div align='right' dir='rtl'>

⚠️ روی ویندوز، `Worker` پیش‌فرض (`prefork`) کار نمی‌کنه. باید <span dir='ltr'>`--pool=solo`</span> استفاده کنی.

</div>

---

## 📦 پکیج‌های موردنیاز (و هدف هرکدوم)

<div align='center' dir='rtl'>

| پکیج | هدف |
|------|------|
| <span dir='ltr'>`Django>=5.2.8,<5.3`</span> |<span dir='rtl'> فریم‌ورک وب. ابزارهای آماده برای ساخت مدل، ویو، قالب، `admin`. </span>|
| <span dir='ltr'>`celery==5.4.0`</span> |<span dir='rtl'> کتابخونه‌ی **صف تسک**. کارها رو به پس‌زمینه می‌فرسته. </span>|
| <span dir='ltr'>`redis>=6.1.0`</span> |<span dir='rtl'> **کلاینت `Redis`** برای پایتون. واسطی که پایتون از طریقش با `Redis` حرف می‌زنه. </span>|
| <span dir='ltr'>`packaging==24.2`</span> |<span dir='rtl'> کتابخونه‌ی کوچیک برای **مقایسه‌ی نسخه‌ها** (`Celery` لازم داره). </span>|
| <span dir='ltr'>`reportlab>=4.0.0`</span> |<span dir='rtl'> **تولید `PDF`**. پایتون خالص، بدون کتابخونه‌ی سیستمی. </span>|
| <span dir='ltr'>`openpyxl>=3.1.2`</span> |<span dir='rtl'> **تولید <span dir='ltr'>`Excel`</span>** (`XLSX`). با هدر استایل‌شده. </span>|

</div>

---

## 📚 آموزش پکیج‌های جدید (از صفر)

<div align='right' dir='rtl'>

### <span dir='rtl'>۱. پکیج `reportlab` — تولید PDF</span> <br>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>**`reportlab`** یه کتابخونه‌ی پایتونه که **فایل `PDF`** می‌سازه — بدون نیاز به **هیچ کتابخونه‌ی سیستمی** (بر خلاف `WeasyPrint` که به <span dir='ltr'>`cairo`</span>، <span dir='ltr'>`pango`</span> و... نیاز داره). همین باعث می‌شه `reportlab` روی **همه‌ی سیستم‌عامل‌ها** بدون دردسر نصب بشه.</span>

</div>

<div align='right' dir='rtl'>

**مفهوم اصلی:** `reportlab` دو روش داره:</span> <br>
<span dir='rtl'>• **`canvas` (سطح پایین):** مختصات `x, y` می‌دی، متن و خط می‌کشی. مثل نقاشی روی بوم.</span> <br>
<span dir='rtl'>• **`platypus` (سطح بالا):** قطعه‌های معنادار می‌دی (<span dir='ltr'>`Paragraph`</span>, <span dir='ltr'>`Table`</span>, <span dir='ltr'>`Spacer`</span>) و `reportlab` خودش صفحه‌بندی می‌کنه. **برای گزارش، این بهتره.**</span> <br>

</div>

<div align='right' dir='rtl'>

**اجزای `platypus` که استفاده می‌کنیم:**</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`SimpleDocTemplate`</span>** — «سند ساده». یه `PDF` با حاشیه‌های استاندارد می‌سازه.</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`Paragraph`</span>** — «پاراگراف». متن با استایل.</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`Table`</span>** — «جدول». داده‌ها رو به‌صورت جدول می‌کشه.</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`TableStyle`</span>** — «استایل جدول». رنگ پس‌زمینه، فونت، خطوط.</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`Spacer`</span>** — «فاصله». یه فضای خالی بین اجزا.</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`getSampleStyleSheet()`</span>** — «استایل‌های آماده». <span dir='ltr'>`Title`</span>, <span dir='ltr'>`Heading1`</span>, <span dir='ltr'>`Normal`</span> و...</span> <br>

</div>

```python
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer
from reportlab.lib import colors

doc = SimpleDocTemplate("output.pdf", pagesize=A4)
styles = getSampleStyleSheet()
elements = [
    Paragraph("My Report", styles["Title"]),
    Spacer(1, 12),
    Table([["A", "B"], ["1", "2"]]),
]
doc.build(elements)
```

<div align='right' dir='rtl'>

### <span dir='rtl'>۲. پکیج `openpyxl` — تولید Excel</span> <br>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>**`openpyxl`** کتابخونه‌ی پایتون برای **خواندن و نوشتن فایل‌های <span dir='ltr'>`Excel`</span> (`XLSX`)**. کاملاً پایتون خالص، بدون نیاز به `Excel` یا `LibreOffice`.</span>

</div>

<div align='right' dir='rtl'>

**اجزای اصلی:**</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`Workbook`</span>** — «کتاب کار». یه فایل `Excel` که می‌تونه چند شیت داشته باشه.</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`wb.active`</span>** — «شیت فعال». اولین شیت.</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`ws.append(row)`</span>** — «اضافه کردن ردیف». یه لیست می‌دی، ردیف اضافه می‌شه.</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`PatternFill`</span>** — «پر کردن با رنگ». پس‌زمینه‌ی سلول.</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`Font`</span>** — «فونت». پررنگ، رنگ، سایز.</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`Alignment`</span>** — «ترازبندی». چپ/وسط/راست.</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`wb.save(path)`</span>** — «ذخیره». فایل رو روی دیسک می‌نویسه.</span> <br>

</div>

```python
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

wb = Workbook()
ws = wb.active
ws.append(["Name", "Age"])
ws.append(["Alice", 30])
ws["A1"].font = Font(bold=True)
ws["A1"].fill = PatternFill("solid", fgColor="000000")
wb.save("output.xlsx")
```

<div align='right' dir='rtl'>

### <span dir='rtl'>۳. پکیج `zipfile` — ساخت ZIP (کتابخونه‌ی استاندارد پایتون)</span> <br>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>**`zipfile`** یه کتابخونه‌ی **استاندارد پایتون** (نیازی به نصب نداره) برای کار با **فایل‌های `ZIP`**. می‌تونه چند فایل رو توی یه فایل فشرده کنه.</span>

</div>

```python
import zipfile

with zipfile.ZipFile("output.zip", "w", zipfile.ZIP_DEFLATED) as zf:
    zf.write("file1.pdf", arcname="report.pdf")
    zf.write("file2.xlsx", arcname="report.xlsx")
```

<div align='right' dir='rtl'>

**پارامترها:**</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`"w"`</span>** — حالت «نوشتن» (اگه فایل بود، بازنویسی کن).</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`zipfile.ZIP_DEFLATED`</span>** — الگوریتم فشرده‌سازی (مثل `gzip`). اگه `ZIP_STORED` باشه، بدون فشرده‌سازی (سریع‌تر، حجم بیشتر).</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`zf.write(path, arcname=...)`</span>** — «فایل رو اضافه کن». `arcname` = «اسمی که توی `ZIP` دیده می‌شه».</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`with`</span>** — «مدیریت خودکار بستن». `zipfile` با `with` خودش فایل رو می‌بنده.</span> <br>

</div>

---

## 📁 ساختار پروژه (و هدف هر فایل)

### ساختار کلی

```
21-pdf-excel-report-generation/
├── requirements.txt
├── manage.py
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

### 🎯 هدف هر فایل

<div align='center' dir='rtl'>

| فایل / پوشه | هدف |
|-------------|-----|
| <span dir='ltr'>`config/`</span> |<span dir='rtl'> تنظیمات پروژه. جاهایی که `Django` و `Celery` ازشون می‌خونن. </span>|
| <span dir='ltr'>`config/__init__.py`</span> |<span dir='rtl'> تضمین می‌کنه **`Celery` به‌محض بالا اومدن `Django` لود بشه**. </span>|
| <span dir='ltr'>`config/celery.py`</span> |<span dir='rtl'> **مغز `Celery`**. تنظیمات، اتصال به <span dir='ltr'>`Redis`</span>، <span dir='ltr'>`autodiscover`</span> تسک‌ها. </span>|
| <span dir='ltr'>`config/settings.py`</span> |<span dir='rtl'> تنظیمات کامل: صف‌ها، <span dir='ltr'>`Routing`</span>، <span dir='ltr'>`MEDIA_ROOT`</span>، <span dir='ltr'>`REPORT_CLEANUP_DAYS`</span>، <span dir='ltr'>`Beat`</span>. </span>|
| <span dir='ltr'>`config/urls.py`</span> |<span dir='rtl'> **نقشه‌ی `URL`های اصلی** + serve کردن `media`. </span>|
| <span dir='ltr'>**`sales/`**</span> |<span dir='rtl'> اپ **داده‌ی منبع** (سفارش‌ها). </span>|
| <span dir='ltr'>`sales/models.py`</span> |<span dir='rtl'> مدل `Order` — منبع داده برای گزارش‌ها. </span>|
| <span dir='ltr'>`sales/admin.py`</span> |<span dir='rtl'> ثبت `Order` در ادمین. </span>|
| <span dir='ltr'>`sales/apps.py`</span> |<span dir='rtl'> تنظیمات اپ. </span>|
| <span dir='ltr'>`sales/management/commands/seed_sales.py`</span> |<span dir='rtl'> **داده‌ی دمو**: ۲۰۰ سفارش تصادفی. </span>|
| <span dir='ltr'>**`reports/`**</span> |<span dir='rtl'> اپ **اصلی**: درخواست گزارش، تولید، دانلود. </span>|
| <span dir='ltr'>`reports/models.py`</span> |<span dir='rtl'> دو مدل: <span dir='ltr'>`ReportRequest`</span>, <span dir='ltr'>`GeneratedReport`</span>. </span>|
| <span dir='ltr'>`reports/admin.py`</span> |<span dir='rtl'> ثبت مدل‌ها در ادمین. </span>|
| <span dir='ltr'>`reports/tasks.py`</span> |<span dir='rtl'> **قلب پروژه**: <span dir='ltr'>`process_report_request`</span> + <span dir='ltr'>`cleanup_old_reports`</span>. </span>|
| <span dir='ltr'>`reports/signals.py`</span> |<span dir='rtl'> پاک‌سازی فایل موقع حذف + `DLQ` برای خطاها. </span>|
| <span dir='ltr'>`reports/apps.py`</span> |<span dir='rtl'> <span dir='ltr'>`ready()`</span> ← <span dir='ltr'>`import signals`</span>. </span>|
| <span dir='ltr'>`reports/forms.py`</span> |<span dir='rtl'> `ReportRequestForm` — فرم درخواست گزارش. </span>|
| <span dir='ltr'>`reports/views.py`</span> |<span dir='rtl'> ویوهای <span dir='ltr'>`UI`</span>: <span dir='ltr'>`dashboard`</span>, <span dir='ltr'>`create`</span>, <span dir='ltr'>`detail`</span>, <span dir='ltr'>`download`</span>. </span>|
| <span dir='ltr'>`reports/api.py`</span> |<span dir='rtl'> <span dir='ltr'>**API endpoint**</span>: <span dir='ltr'>`api_status`</span> برای polling. </span>|
| <span dir='ltr'>`reports/urls.py`</span> |<span dir='rtl'> `URL`های اپ `reports`. </span>|
| <span dir='ltr'>**`reports/services/`**</span> |<span dir='rtl'> **سرویس‌های <span dir='ltr'>`Redis`</span> + <span dir='ltr'>`renderer`</span>**. </span>|
| <span dir='ltr'>`reports/services/redis_client.py`</span> |<span dir='rtl'> کلاینت مشترک `Redis`. </span>|
| <span dir='ltr'>`reports/services/lock.py`</span> |<span dir='rtl'> **Distributed Lock** برای هر درخواست. </span>|
| <span dir='ltr'>`reports/services/progress.py`</span> |<span dir='rtl'> **Redis Hash** برای پیشرفت زنده. </span>|
| <span dir='ltr'>`reports/services/renderer.py`</span> |<span dir='rtl'> **<span dir='ltr'>`collect`</span> + <span dir='ltr'>`render`</span> + <span dir='ltr'>`_render_pdf`</span> + <span dir='ltr'>`_render_excel`</span>**. </span>|
| <span dir='ltr'>**`reports/templates/`**</span> |<span dir='rtl'> قالب‌های `HTML`. </span>|
| <span dir='ltr'>`base.html`</span> |<span dir='rtl'> قالب پایه. </span>|
| <span dir='ltr'>`dashboard.html`</span> |<span dir='rtl'> لیست درخواست‌ها. </span>|
| <span dir='ltr'>`create.html`</span> |<span dir='rtl'> فرم ساخت درخواست. </span>|
| <span dir='ltr'>`detail.html`</span> |<span dir='rtl'> نوار پیشرفت + polling + دانلود. </span>|
| <span dir='ltr'>`registration/login.html`</span> |<span dir='rtl'> فرم لاگین. </span>|
| <span dir='ltr'>**`reports/static/`**</span> |<span dir='rtl'> `CSS` خام. </span>|

</div>

---

## 🛠️ بخش ۳: ساخت پروژه، قدم‌به‌قدم

### قدم ۱: پوشه و venv

```powershell
cd projects
mkdir 21-pdf-excel-report-generation
cd 21-pdf-excel-report-generation
python -m venv .venv
.venv\Scripts\Activate.ps1
```

<div align='center' dir='rtl'>

| دستور | تشریح |
|-------|-------|
| <span dir='ltr'>`cd projects`</span> |<span dir='rtl'> «برو داخل پوشه‌ی <span dir='ltr'>`projects`</span>». <span dir='ltr'>`cd`</span> = <span dir='ltr'>`Change Directory`</span> = «تغییر پوشه». </span>|
| <span dir='ltr'>`mkdir 21-pdf-excel-report-generation`</span> |<span dir='rtl'> «پوشه‌ی جدید بساز». <span dir='ltr'>`mkdir`</span> = <span dir='ltr'>`Make Directory`</span> = «پوشه بساز». </span>|
| <span dir='ltr'>`cd 21-pdf-excel-report-generation`</span> |<span dir='rtl'> «برو داخل پوشه‌ی جدید». </span>|
| <span dir='ltr'>`python -m venv .venv`</span> |<span dir='rtl'> «محیط مجازی بساز». `python` = پایتون. <span dir='ltr'>`-m`</span> = <span dir='ltr'>`module`</span>. <span dir='ltr'>`venv`</span> = <span dir='ltr'>`virtual environment`</span> = «محیط مجازی». <span dir='ltr'>`.venv`</span> = «اسم پوشه». </span>|
| <span dir='ltr'>`.venv\Scripts\Activate.ps1`</span> |<span dir='rtl'> «محیط مجازی رو فعال کن». از این لحظه هر `pip install` توی <span dir='ltr'>`.venv`</span> نصب می‌شه. </span>|

</div>

### قدم ۲: ساخت پروژه و اپ‌ها

```powershell
django-admin startproject config .
python manage.py startapp sales
python manage.py startapp reports
```

<div align='center' dir='rtl'>

| دستور | تشریح |
|-------|-------|
| <span dir='ltr'>`django-admin startproject config .`</span> |<span dir='rtl'> «پروژه‌ی جنگو به اسم `config` توی همین پوشه». نقطه (`.`) = «همین‌جا». </span>|
| <span dir='ltr'>`python manage.py startapp sales`</span> |<span dir='rtl'> «اپ `sales` بساز». مسئول داده‌ی سفارش‌ها. </span>|
| <span dir='ltr'>`python manage.py startapp reports`</span> |<span dir='rtl'> «اپ `reports` بساز». مسئول تولید گزارش. </span>|

</div>

### قدم ۳: پوشه‌های اضافی

```powershell
mkdir sales\management
mkdir sales\management\commands
mkdir reports\services
mkdir reports\templates\reports
mkdir reports\templates\registration
mkdir reports\static\reports

type nul > sales\management\__init__.py
type nul > sales\management\commands\__init__.py
type nul > reports\services\__init__.py
type nul > reports\urls.py
type nul > reports\views.py
type nul > reports\api.py
type nul > reports\tasks.py
type nul > reports\signals.py
type nul > reports\forms.py
```

<div align='center' dir='rtl'>

| دستور | تشریح |
|-------|-------|
| <span dir='ltr'>`mkdir sales\management`</span> |<span dir='rtl'> «پوشه‌ی مدیریت». دستورات خط فرمان. </span>|
| <span dir='ltr'>`mkdir sales\management\commands`</span> |<span dir='rtl'> «زیرپوشه‌ی `commands`». هر فایل یه دستور. </span>|
| <span dir='ltr'>`mkdir reports\services`</span> |<span dir='rtl'> «پوشه‌ی سرویس‌ها». منطق <span dir='ltr'>`Redis`</span> + <span dir='ltr'>`renderer`</span>. </span>|
| <span dir='ltr'>`mkdir reports\templates\reports`</span> |<span dir='rtl'> «پوشه‌ی قالب‌ها». داخل خود اپ. </span>|
| <span dir='ltr'>`mkdir reports\templates\registration`</span> |<span dir='rtl'> «پوشه‌ی <span dir='ltr'>`registration`</span>». <span dir='ltr'>`Django`</span> خودش اینجا رو برای فرم لاگین نگاه می‌کنه. </span>|
| <span dir='ltr'>`mkdir reports\static\reports`</span> |<span dir='rtl'> «پوشه‌ی `static`». </span>|
| <span dir='ltr'>`type nul > ...\__init__.py`</span> |<span dir='rtl'> «فایل خالی بساز». پایتون نیاز داره هر پوشه یه <span dir='ltr'>`__init__.py`</span> داشته باشه تا «پکیج» شناخته بشه. </span>|
| <span dir='ltr'>`type nul > reports\urls.py`</span> |<span dir='rtl'> «فایل خالی `urls.py`». </span>|

</div>

---

## 💻 بخش ۴: کدها، خط‌به‌خط

### 🔹 فایل ۱: `requirements.txt`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** لیست پکیج‌هایی که پروژه لازم داره. با `pip install -r requirements.txt` همه نصب می‌شن.</span> <br>

</div>

```text
Django>=5.2.8,<5.3
celery==5.4.0
redis>=6.1.0
packaging==24.2
reportlab>=4.0.0
openpyxl>=3.1.2
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`Django>=5.2.8,<5.3`</span> |<span dir='rtl'> • `Django` = اسم فریم‌ورک.<br> • <span dir='ltr'>`>=`</span> = «بزرگ‌تر یا مساوی».<br> • `5.2.8` = حداقل نسخه.<br> • `,` = «و».<br> • <span dir='ltr'>`<5.3`</span> = «کمتر از ۵.۳».<br> • **چرا بازه؟** چون ۵.۲.۸ با `Python 3.14` سازگاره، ولی ۵.۳ ممکنه رفتارش عوض بشه. </span>|
| <span dir='ltr'>`celery==5.4.0`</span> |<span dir='rtl'> • `celery` = کتابخونه‌ی صف تسک.<br> • `==` = «دقیقاً برابر».<br> • `5.4.0` = نسخه. </span>|
| <span dir='ltr'>`redis>=6.1.0`</span> |<span dir='rtl'> • `redis` = کلاینت `Redis`.<br> • <span dir='ltr'>`>=`</span> = «این یا بالاتر».<br> • **چرا؟** `Celery` از طریق `kombu` به <span dir='ltr'>`Redis ≥ 6.1.0`</span> نیاز داره. </span>|
| <span dir='ltr'>`packaging==24.2`</span> |<span dir='rtl'> • `packaging` = مقایسه‌ی نسخه‌ها (`Celery` نیاز داره). </span>|
| <span dir='ltr'>`reportlab>=4.0.0`</span> |<span dir='rtl'> • **`reportlab`** = کتابخونه‌ی **`PDF`**. پایتون خالص، بدون کتابخونه‌ی سیستمی. </span>|
| <span dir='ltr'>`openpyxl>=3.1.2`</span> |<span dir='rtl'> • **`openpyxl`** = کتابخونه‌ی **<span dir='ltr'>`Excel`</span> (`XLSX`)**. </span>|

</div>

---

### 🔹 فایل ۲: <span dir='ltr'>`config/__init__.py`</span>

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** تضمین می‌کنه **`Celery` به‌محض بالا اومدن `Django` لود بشه**. بدون این، `Celery` نمی‌شناسه تسک‌ها کجان.</span> <br>

</div>

```python
from .celery import app as celery_app

__all__ = ("celery_app",)
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from .celery import app as celery_app`</span> |<span dir='rtl'> • `from .celery` = «از فایل `celery.py` همین پوشه». نقطه (`.`) = «همین پوشه».<br> • `import app` = «شیء `app` رو وارد کن».<br> • `as celery_app` = «با اسم جدید `celery_app` صداش کن». `as` = «به‌عنوان». </span>|
| <span dir='ltr'>`__all__ = ("celery_app",)`</span> |<span dir='rtl'> • <span dir='ltr'>`__all__`</span> = «همه» (متغیر استاندارد پایتون با دو زیرخط قبل و بعد).<br> • <span dir='ltr'>`= (...)`</span> = «برابر یه تاپل».<br> • <span dir='ltr'>`("celery_app",)`</span> = «تاپل تک‌عضوی».<br> • **کاما حیاتیه!** بدون کاما، پایتون فکر می‌کنه فقط پرانتزه. </span>|

</div>

<div align='right' dir='rtl'>

**چرا اینجا؟** `Django` وقتی بالا میاد، **قبل از هر چیز** فایل <span dir='ltr'>`__init__.py`</span> پوشه‌ی `config` رو اجرا می‌کنه. ما از این فرصت استفاده می‌کنیم تا `Celery` رو روشن کنیم.

</div>

---

### 🔹 فایل ۳: `config/celery.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** **مغز `Celery`**. قبل از هر کاری، `Celery` باید بدونه تنظیماتش کجاست، تسک‌هاش کجان، چطور به `Redis` وصل بشه.</span> <br>

</div>

```python
"""Celery app for the Report Generation pipeline."""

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
| <span dir='ltr'>`import os`</span> |<span dir='rtl'> • `import` = «وارد کن».<br> • <span dir='ltr'>`os`</span> = <span dir='ltr'>`Operating System`</span> = «سیستم‌عامل».<br> • **هدف:** دسترسی به **متغیرهای محیطی** سیستم‌عامل. </span>|
| <span dir='ltr'>`from celery import Celery`</span> |<span dir='rtl'> • `from` = «از». `celery` = اسم پکیج.<br> • `import` = «وارد کن». `Celery` = اسم یه **کلاس**. </span>|
| <span dir='ltr'>`os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")`</span> |<span dir='rtl'> • `os.environ` = «متغیرهای محیطی سیستم‌عامل».<br> • <span dir='ltr'>`.setdefault(...)`</span> = «تنظیم کن، ولی اگه از قبل بود، دست نزن».<br> • <span dir='ltr'>`"DJANGO_SETTINGS_MODULE"`</span> = اسم کلید.<br> • `"config.settings"` = مقدار = «فایل `config/settings.py`».<br> • **چرا حیاتیه؟** `Celery` **قبل از** `Django` بالا میاد. `Django` هنوز نیست که بهش بگه تنظیمات کجاست. </span>|
| <span dir='ltr'>`app = Celery("config")`</span> |<span dir='rtl'> • `app` = اسم متغیر.<br> • <span dir='ltr'>`Celery("config")`</span> = «از کلاس `Celery` نمونه بساز، اسمش <span dir='ltr'>`"config"`</span>». </span>|
| <span dir='ltr'>`app.config_from_object("django.conf:settings", namespace="CELERY")`</span> |<span dir='rtl'> • `config_from_object` = «تنظیماتت رو از این منبع بخون».<br> • <span dir='ltr'>`"django.conf:settings"`</span> = «از فایل `settings.py` جنگو».<br> • <span dir='ltr'>`namespace="CELERY"`</span> = «فقط کلیدهایی که با <span dir='ltr'>`CELERY_`</span> شروع می‌شن».<br> • **چرا فقط <span dir='ltr'>`CELERY_`</span>؟** چون `settings.py` کلی تنظیمات دیگه داره (<span dir='ltr'>`SECRET_KEY`</span>, <span dir='ltr'>`DEBUG`</span>). </span>|
| <span dir='ltr'>`app.autodiscover_tasks()`</span> |<span dir='rtl'> • «خودت برو تسک‌ها رو پیدا کن». `Celery` می‌ره توی همه‌ی اپ‌های نصب‌شده، دنبال فایل `tasks.py` می‌گرده.<br> • **بدون این خط:** `Celery` تسک‌ها رو نمی‌شناسه. </span>|
| <span dir='ltr'>`app.conf.broker_connection_retry_on_startup = True`</span> |<span dir='rtl'> • `app.conf` = «تنظیمات `Celery`».<br> • `broker_connection_retry_on_startup` = «تلاش مجدد برای اتصال به `Broker` هنگام شروع».<br> • <span dir='ltr'>`= True`</span> = «فعال کن». </span>|

</div>

<div align='right' dir='rtl'>

> 🔍 **مفهوم: Broker**
>
> <span dir='rtl'>**Broker** = «صف». جایی که تسک‌ها **منتظر اجرا** می‌مونن.</span> <br>
>
> <span dir='rtl'>**مثال روزمره:** صندوق پستی. نامه‌ها توش می‌مونن تا پستچی بیاد.</span> <br>
>
> <span dir='rtl'>**توی این پروژه:** `Redis` دیتابیس ۰ = `Broker`.</span> <br>

</div>

---

### 🔹 فایل ۴: `config/settings.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** تنظیمات کل پروژه. `Django` و `Celery` از اینجا می‌خونن. بخش‌های جدید نسبت به درس‌های قبل: `MEDIA_URL` و `MEDIA_ROOT` (ذخیره‌ی فایل)، `REPORT_CLEANUP_DAYS` (مدت نگه‌داری)، صف `reports`، و `Beat` برای cleanup.</span> <br>

</div>

```python
"""Django settings for Report Generation."""

from pathlib import Path

from kombu import Queue

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = "django-insecure-report-generation-dev-key"
DEBUG = True
ALLOWED_HOSTS = ["127.0.0.1", "localhost"]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "sales",
    "reports",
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

REPORT_CLEANUP_DAYS = 7

CELERY_BROKER_URL = "redis://localhost:6379/0"
CELERY_RESULT_BACKEND = "redis://localhost:6379/1"
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = TIME_ZONE
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True

CELERY_TASK_QUEUES = (
    Queue("reports"),
    Queue("default"),
)
CELERY_TASK_DEFAULT_QUEUE = "default"

CELERY_TASK_ROUTES = {
    "reports.tasks.process_report_request": {"queue": "reports"},
    "reports.tasks.cleanup_old_reports": {"queue": "default"},
}

CELERY_WORKER_PREFETCH_MULTIPLIER = 1
CELERY_TASK_TRACK_STARTED = True
CELERY_TASK_ACKS_LATE = True
CELERY_RESULT_EXPIRES = 3600

CELERY_BEAT_SCHEDULE = {
    "cleanup-old-reports-every-hour": {
        "task": "reports.tasks.cleanup_old_reports",
        "schedule": 3600.0,
    },
}
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from pathlib import Path`</span> |<span dir='rtl'> • `pathlib` = کتابخونه‌ی مسیرها. `Path` = جایگزین مدرن. </span>|
| <span dir='ltr'>`from kombu import Queue`</span> |<span dir='rtl'> • `kombu` = کتابخونه‌ی صف‌های <span dir='ltr'>`Celery`</span>. <span dir='ltr'>`Queue`</span> = کلاس صف. </span>|
| <span dir='ltr'>`BASE_DIR = ...`</span> |<span dir='rtl'> • «پوشه‌ی ریشه‌ی پروژه». </span>|
| <span dir='ltr'>`SECRET_KEY = "..."`</span> |<span dir='rtl'> • «کلید امنیتی». برای امضای `session` و `CSRF`. </span>|
| <span dir='ltr'>`DEBUG = True`</span> |<span dir='rtl'> • «حالت توسعه». </span>|
| <span dir='ltr'>`ALLOWED_HOSTS = [...]`</span> |<span dir='rtl'> • «هاست‌های مجاز». </span>|
| <span dir='ltr'>`INSTALLED_APPS = [...]`</span> |<span dir='rtl'> • «اپ‌های نصب‌شده». شامل `sales` و `reports` (اپ‌های خودمون). </span>|
| <span dir='ltr'>`MIDDLEWARE = [...]`</span> |<span dir='rtl'> • «میان‌افزارها». لایه‌های بین `request` و `response`. </span>|
| <span dir='ltr'>`ROOT_URLCONF`</span> |<span dir='rtl'> • «فایل اصلی `URL`ها». </span>|
| <span dir='ltr'>`TEMPLATES = [...]`</span> |<span dir='rtl'> • «تنظیمات قالب‌های <span dir='ltr'>`HTML`</span>». <span dir='ltr'>`APP_DIRS: True`</span> = «توی پوشه‌ی `templates` هر اپ بگرد». </span>|
| <span dir='ltr'>`WSGI_APPLICATION`</span> |<span dir='rtl'> • «نقطه‌ی ورود `WSGI`». </span>|
| <span dir='ltr'>`DATABASES = {...}`</span> |<span dir='rtl'> • «تنظیمات دیتابیس». `sqlite3` = «دیتابیس فایل». </span>|
| <span dir='ltr'>`AUTH_PASSWORD_VALIDATORS = [...]`</span> |<span dir='rtl'> • «اعتبارسنج‌های پسورد». </span>|
| <span dir='ltr'>`LANGUAGE_CODE = "en-us"`</span> |<span dir='rtl'> • «زبان پیش‌فرض». </span>|
| <span dir='ltr'>`TIME_ZONE = "Asia/Tehran"`</span> |<span dir='rtl'> • «منطقه‌ی زمانی». </span>|
| <span dir='ltr'>`USE_I18N = True`</span> |<span dir='rtl'> • «پشتیبانی چندزبانه». </span>|
| <span dir='ltr'>`USE_TZ = True`</span> |<span dir='rtl'> • «ذخیره‌ی زمان با `timezone`». </span>|
| <span dir='ltr'>`STATIC_URL = "static/"`</span> |<span dir='rtl'> • «آدرس `URL` برای فایل‌های `static`». </span>|
| <span dir='ltr'>`STATIC_ROOT`</span> |<span dir='rtl'> • «مسیر جمع‌آوری `static` در `production`». </span>|
| <span dir='ltr'>`DEFAULT_AUTO_FIELD`</span> |<span dir='rtl'> • «نوع پیش‌فرض کلید اصلی». </span>|
| <span dir='ltr'>`LOGIN_URL = "/accounts/login/"`</span> |<span dir='rtl'> • «`URL` صفحه‌ی لاگین». </span>|
| <span dir='ltr'>`LOGIN_REDIRECT_URL = "/"`</span> |<span dir='rtl'> • «بعد از لاگین، کجا بره». </span>|
| <span dir='ltr'>`LOGOUT_REDIRECT_URL = "/accounts/login/"`</span> |<span dir='rtl'> • «بعد از `logout`، کجا بره». </span>|
| <span dir='ltr'>`MEDIA_URL = "/media/"`</span> |<span dir='rtl'> • **«`URL` برای فایل‌های `media`»**. </span>|
| <span dir='ltr'>`MEDIA_ROOT = BASE_DIR / "media"`</span> |<span dir='rtl'> • **«مسیر فیزیکی روی دیسک»**. فایل‌ها توی <span dir='ltr'>`media/`</span> ذخیره می‌شن. </span>|
| <span dir='ltr'>`REPORT_CLEANUP_DAYS = 7`</span> |<span dir='rtl'> • **«مدت نگه‌داری گزارش»**. ۷ روز. بعد از ۷ روز، `Beat` پاکشون می‌کنه. </span>|
| <span dir='ltr'>`CELERY_BROKER_URL = "redis://localhost:6379/0"`</span> |<span dir='rtl'> • «آدرس `Broker`». دیتابیس ۰. </span>|
| <span dir='ltr'>`CELERY_RESULT_BACKEND = "redis://localhost:6379/1"`</span> |<span dir='rtl'> • «آدرس `Result Backend`». دیتابیس ۱. </span>|
| <span dir='ltr'>`CELERY_ACCEPT_CONTENT = ["json"]`</span> |<span dir='rtl'> • «فقط `JSON` قبول کن». </span>|
| <span dir='ltr'>`CELERY_TASK_SERIALIZER = "json"`</span> |<span dir='rtl'> • «تسک‌ها با `JSON`». </span>|
| <span dir='ltr'>`CELERY_RESULT_SERIALIZER = "json"`</span> |<span dir='rtl'> • «نتایج با `JSON`». </span>|
| <span dir='ltr'>`CELERY_TIMEZONE = TIME_ZONE`</span> |<span dir='rtl'> • «همون منطقه‌ی زمانی `Django`». </span>|
| <span dir='ltr'>`CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True`</span> |<span dir='rtl'> • «اگه در شروع به `Broker` وصل نشد، دوباره تلاش کن». </span>|
| <span dir='ltr'>`CELERY_TASK_QUEUES = (...)`</span> |<span dir='rtl'> • «لیست صف‌ها». </span>|
| <span dir='ltr'>`Queue("reports"),`</span> |<span dir='rtl'> • **«صف گزارش‌ها»**. برای `process_report_request`. </span>|
| <span dir='ltr'>`Queue("default"),`</span> |<span dir='rtl'> • «صف پیش‌فرض». برای `cleanup_old_reports`. </span>|
| <span dir='ltr'>`CELERY_TASK_DEFAULT_QUEUE = "default"`</span> |<span dir='rtl'> • «صف پیش‌فرض». </span>|
| <span dir='ltr'>`CELERY_TASK_ROUTES = {...}`</span> |<span dir='rtl'> • **«مسیریابی»**. </span>|
| <span dir='ltr'>`"reports.tasks.process_report_request": {"queue": "reports"}`</span> |<span dir='rtl'> • «تسک `process_report_request` به صف `reports`». </span>|
| <span dir='ltr'>`"reports.tasks.cleanup_old_reports": {"queue": "default"}`</span> |<span dir='rtl'> • «تسک `cleanup_old_reports` به صف `default`». </span>|
| <span dir='ltr'>`CELERY_WORKER_PREFETCH_MULTIPLIER = 1`</span> |<span dir='rtl'> • «هر `Worker` فقط یه تسک در لحظه». </span>|
| <span dir='ltr'>`CELERY_TASK_TRACK_STARTED = True`</span> |<span dir='rtl'> • «وضعیت `STARTED` ثبت بشه». </span>|
| <span dir='ltr'>`CELERY_TASK_ACKS_LATE = True`</span> |<span dir='rtl'> • **«تأیید تسک بعد از اجرا»**. اگه `Worker` کرش کنه، تسک برمی‌گرده. </span>|
| <span dir='ltr'>`CELERY_RESULT_EXPIRES = 3600`</span> |<span dir='rtl'> • «نتایج بعد از ۱ ساعت پاک بشن». </span>|
| <span dir='ltr'>`CELERY_BEAT_SCHEDULE = {...}`</span> |<span dir='rtl'> • «برنامه‌ی `Beat`». </span>|
| <span dir='ltr'>`"cleanup-old-reports-every-hour": {...}`</span> |<span dir='rtl'> • «اسم این تسک زمان‌بندی‌شده». </span>|
| <span dir='ltr'>`"task": "reports.tasks.cleanup_old_reports"`</span> |<span dir='rtl'> • «تسکی که اجرا بشه». </span>|
| <span dir='ltr'>`"schedule": 3600.0`</span> |<span dir='rtl'> • «هر ۳۶۰۰ ثانیه = ۱ ساعت». </span>|

</div>

<div align='right' dir='rtl'>

> 🔍 **مفهوم: `MEDIA_ROOT` و `MEDIA_URL`**
>
> <span dir='rtl'>**`MEDIA_ROOT`** = مسیر **فیزیکی** روی دیسک که فایل‌های آپلودی/تولیدی توش ذخیره می‌شن.</span> <br>
>
> <span dir='rtl'>**`MEDIA_URL`** = آدرس **`URL`** که مرورگر با اون به فایل‌ها دسترسی داره.</span> <br>
>
> <span dir='rtl'>**مثال روزمره:** `MEDIA_ROOT` = انبار (فیزیکی)، `MEDIA_URL` = آدرس توی نقشه.</span> <br>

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
    path("", include("reports.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from django.conf import settings`</span> |<span dir='rtl'> • «دسترسی به تنظیمات». </span>|
| <span dir='ltr'>`from django.conf.urls.static import static`</span> |<span dir='rtl'> • **«تابع `static`»** برای سرو کردن `media` در `dev`. </span>|
| <span dir='ltr'>`from django.contrib import admin`</span> |<span dir='rtl'> • «پنل مدیریت `Django`». </span>|
| <span dir='ltr'>`from django.urls import include, path`</span> |<span dir='rtl'> • `path` = «تعریف مسیر». `include` = «وارد کردن `URL`های اپ دیگه». </span>|
| <span dir='ltr'>`urlpatterns = [`</span> |<span dir='rtl'> • «لیست الگوهای `URL`». </span>|
| <span dir='ltr'>`path("admin/", admin.site.urls),`</span> |<span dir='rtl'> • «<span dir='ltr'>`/admin/`</span> ← پنل ادمین». </span>|
| <span dir='ltr'>`path("accounts/", include("django.contrib.auth.urls")),`</span> |<span dir='rtl'> • «`URL`های آماده‌ی `auth`» (لاگین، لاگ‌اوت). </span>|
| <span dir='ltr'>`path("", include("reports.urls")),`</span> |<span dir='rtl'> • «بقیه‌ی `URL`ها ← از `reports/urls.py`». </span>|
| <span dir='ltr'>`]`</span> |<span dir='rtl'> • «بستن لیست». </span>|
| <span dir='ltr'>`if settings.DEBUG:`</span> |<span dir='rtl'> • **«فقط توی حالت توسعه»**. </span>|
| <span dir='ltr'>`urlpatterns += static(...)`</span> |<span dir='rtl'> • **«به لیست مسیرها اضافه کن یه مسیر برای فایل‌های `media`»**. </span>|

</div>

---

### 🔹 فایل ۶: `sales/models.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** **داده‌ی منبع**. مدل `Order` — سفارش‌های فروش که گزارش‌ها از اینجا ساخته می‌شن.</span> <br>

</div>

```python
"""Sales domain models — used as source data for reports."""

from django.db import models
from django.utils import timezone


class Order(models.Model):
    """A customer order."""

    class Status(models.TextChoices):
        PAID = "paid", "Paid"
        PENDING = "pending", "Pending"
        REFUNDED = "refunded", "Refunded"

    customer_name = models.CharField(max_length=200)
    customer_email = models.EmailField()
    product_name = models.CharField(max_length=200)
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    total = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.PAID
    )
    created_at = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"#{self.id} {self.customer_name} — {self.product_name}"
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from django.db import models`</span> |<span dir='rtl'> • «ابزار جدول». </span>|
| <span dir='ltr'>`from django.utils import timezone`</span> |<span dir='rtl'> • <span dir='ltr'>`timezone.now()`</span> = «زمان الان با `timezone`». </span>|
| <span dir='ltr'>`class Order(models.Model):`</span> |<span dir='rtl'> • «جدول سفارش‌ها». </span>|
| <span dir='ltr'>`class Status(models.TextChoices):`</span> |<span dir='rtl'> • «enum وضعیت». سه حالت: <span dir='ltr'>`paid`</span>, <span dir='ltr'>`pending`</span>, <span dir='ltr'>`refunded`</span>. </span>|
| <span dir='ltr'>`PAID = "paid", "Paid"`</span> |<span dir='rtl'> • «پرداخت‌شده». </span>|
| <span dir='ltr'>`PENDING = "pending", "Pending"`</span> |<span dir='rtl'> • «در انتظار». </span>|
| <span dir='ltr'>`REFUNDED = "refunded", "Refunded"`</span> |<span dir='rtl'> • «بازگشت وجه». </span>|
| <span dir='ltr'>`customer_name = models.CharField(max_length=200)`</span> |<span dir='rtl'> • «اسم مشتری». `CharField` = «ستون متنی». </span>|
| <span dir='ltr'>`customer_email = models.EmailField()`</span> |<span dir='rtl'> • «ایمیل». `EmailField` = «فیلد ایمیل» (خودش اعتبارسنجی می‌کنه). </span>|
| <span dir='ltr'>`product_name = models.CharField(max_length=200)`</span> |<span dir='rtl'> • «اسم محصول». </span>|
| <span dir='ltr'>`quantity = models.PositiveIntegerField(default=1)`</span> |<span dir='rtl'> • «تعداد». `PositiveIntegerField` = «عدد صحیح مثبت». </span>|
| <span dir='ltr'>`unit_price = models.DecimalField(max_digits=10, decimal_places=2)`</span> |<span dir='rtl'> • «قیمت واحد». `DecimalField` = «عدد اعشاری دقیق» (برای پول). `max_digits=10` = «حداکثر ۱۰ رقم». <span dir='ltr'>`decimal_places=2`</span> = «۲ رقم اعشار». </span>|
| <span dir='ltr'>`total = models.DecimalField(max_digits=12, decimal_places=2)`</span> |<span dir='rtl'> • «مجموع». </span>|
| <span dir='ltr'>`status = models.CharField(..., default=Status.PAID)`</span> |<span dir='rtl'> • «وضعیت». </span>|
| <span dir='ltr'>`created_at = models.DateTimeField(default=timezone.now, db_index=True)`</span> |<span dir='rtl'> • «زمان ساخت». `default=timezone.now` = «پیش‌فرض: زمان الان». `db_index=True` = **«ایندکس»** (برای کوئری‌های بازه‌ی زمانی سریع). </span>|
| <span dir='ltr'>`class Meta: ordering = ["-created_at"]`</span> |<span dir='rtl'> • «جدیدترین اول». </span>|
| <span dir='ltr'>`def __str__(self): return ...`</span> |<span dir='rtl'> • «نمایش». </span>|

</div>

---

### 🔹 فایل ۷: `sales/admin.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** ثبت `Order` در پنل ادمین (برای دیباگ).</span> <br>

</div>

```python
from django.contrib import admin

from .models import Order


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "customer_name", "product_name", "quantity", "total", "status", "created_at")
    list_filter = ("status",)
    search_fields = ("customer_name", "customer_email", "product_name")
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from django.contrib import admin`</span> |<span dir='rtl'> • «ابزار ادمین». </span>|
| <span dir='ltr'>`from .models import Order`</span> |<span dir='rtl'> • «مدل `Order`». </span>|
| <span dir='ltr'>`@admin.register(Order)`</span> |<span dir='rtl'> • «ثبت در ادمین». </span>|
| <span dir='ltr'>`list_display = (...)`</span> |<span dir='rtl'> • «ستون‌های جدول». </span>|
| <span dir='ltr'>`list_filter = ("status",)`</span> |<span dir='rtl'> • «فیلتر». </span>|
| <span dir='ltr'>`search_fields = (...)`</span> |<span dir='rtl'> • «فیلدهای جستجو». </span>|

</div>

---

### 🔹 فایل ۸: `sales/apps.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** تنظیمات اپ `sales`.</span> <br>

</div>

```python
from django.apps import AppConfig


class SalesConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "sales"
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from django.apps import AppConfig`</span> |<span dir='rtl'> • `AppConfig` = «کلاس تنظیمات اپ». </span>|
| <span dir='ltr'>`class SalesConfig(AppConfig):`</span> |<span dir='rtl'> • «کلاس تنظیمات اپ `sales`». </span>|
| <span dir='ltr'>`default_auto_field = ...`</span> |<span dir='rtl'> • «نوع پیش‌فرض کلید اصلی». </span>|
| <span dir='ltr'>`name = "sales"`</span> |<span dir='rtl'> • «اسم اپ». </span>|

</div>

---

### 🔹 فایل ۹: `sales/management/commands/seed_sales.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** **ساخت داده‌ی دمو**. ۲۰۰ سفارش تصادفی برای آزمایش گزارش‌ها.</span> <br>

</div>

```python
"""Seed sample orders for report testing."""

import random
from datetime import timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils import timezone

from sales.models import Order

CUSTOMERS = [
    ("Alice Johnson", "alice@example.com"),
    ("Bob Smith", "bob@example.com"),
    ("Carol Davis", "carol@example.com"),
    ("David Wilson", "david@example.com"),
    ("Eva Martinez", "eva@example.com"),
    ("Frank Brown", "frank@example.com"),
    ("Grace Lee", "grace@example.com"),
    ("Henry Taylor", "henry@example.com"),
    ("Ivy Anderson", "ivy@example.com"),
    ("Jack Thomas", "jack@example.com"),
]

PRODUCTS = [
    ("Widget Pro", "49.99"),
    ("Gadget X", "99.99"),
    ("Super Tool", "149.99"),
    ("Basic Kit", "29.99"),
    ("Deluxe Bundle", "199.99"),
    ("Starter Pack", "19.99"),
    ("Pro Upgrade", "79.99"),
    ("Premium License", "299.99"),
    ("Enterprise Plan", "499.99"),
    ("Starter Plan", "9.99"),
]


class Command(BaseCommand):
    help = "Seed sample sales orders."

    def add_arguments(self, parser):
        parser.add_argument("--count", type=int, default=200)

    def handle(self, *args, **options):
        count = options["count"]
        now = timezone.now()
        created = 0

        for _ in range(count):
            customer = random.choice(CUSTOMERS)
            product = random.choice(PRODUCTS)
            qty = random.randint(1, 5)
            unit_price = Decimal(product[1])
            total = unit_price * qty
            days_ago = random.randint(0, 60)
            created_at = now - timedelta(
                days=days_ago, hours=random.randint(0, 23), minutes=random.randint(0, 59)
            )
            status = random.choices(
                ["paid", "pending", "refunded"], weights=[7, 2, 1], k=1
            )[0]

            Order.objects.create(
                customer_name=customer[0],
                customer_email=customer[1],
                product_name=product[0],
                quantity=qty,
                unit_price=unit_price,
                total=total,
                status=status,
                created_at=created_at,
            )
            created += 1

        self.stdout.write(self.style.SUCCESS(f"Seeded {created} orders."))
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`import random`</span> |<span dir='rtl'> • «تصادفی». <span dir='ltr'>`random.choice`</span>, <span dir='ltr'>`random.randint`</span>, <span dir='ltr'>`random.choices`</span>. </span>|
| <span dir='ltr'>`from datetime import timedelta`</span> |<span dir='rtl'> • `timedelta` = «فاصله‌ی زمانی». </span>|
| <span dir='ltr'>`from decimal import Decimal`</span> |<span dir='rtl'> • `Decimal` = «عدد اعشاری دقیق» (برای پول). </span>|
| <span dir='ltr'>`from django.core.management.base import BaseCommand`</span> |<span dir='rtl'> • **«کلاس پایه‌ی دستور»**. </span>|
| <span dir='ltr'>`from django.utils import timezone`</span> |<span dir='rtl'> • <span dir='ltr'>`timezone.now()`</span>. </span>|
| <span dir='ltr'>`from sales.models import Order`</span> |<span dir='rtl'> • «مدل `Order`». </span>|
| <span dir='ltr'>`CUSTOMERS = [...]`</span> |<span dir='rtl'> • «لیست مشتری‌های دمو». </span>|
| <span dir='ltr'>`PRODUCTS = [...]`</span> |<span dir='rtl'> • «لیست محصولات دمو». </span>|
| <span dir='ltr'>`class Command(BaseCommand):`</span> |<span dir='rtl'> • **«کلاس دستور»**. </span>|
| <span dir='ltr'>`help = "..."`</span> |<span dir='rtl'> • «توضیح دستور». </span>|
| <span dir='ltr'>`def add_arguments(self, parser):`</span> |<span dir='rtl'> • «متد اضافه کردن آرگومان‌های خط فرمان». </span>|
| <span dir='ltr'>`parser.add_argument("--count", type=int, default=200)`</span> |<span dir='rtl'> • «آرگومان <span dir='ltr'>`--count`</span>». پیش‌فرض ۲۰۰. </span>|
| <span dir='ltr'>`def handle(self, *args, **options):`</span> |<span dir='rtl'> • **«متد اصلی»**. </span>|
| <span dir='ltr'>`count = options["count"]`</span> |<span dir='rtl'> • «مقدار <span dir='ltr'>`--count`</span>». </span>|
| <span dir='ltr'>`now = timezone.now()`</span> |<span dir='rtl'> • «زمان الان». </span>|
| <span dir='ltr'>`created = 0`</span> |<span dir='rtl'> • «شمارنده». </span>|
| <span dir='ltr'>`for _ in range(count):`</span> |<span dir='rtl'> • «حلقه». `_` = «متغیر حلقه رو نمی‌خوام». </span>|
| <span dir='ltr'>`customer = random.choice(CUSTOMERS)`</span> |<span dir='rtl'> • «یه مشتری تصادفی». </span>|
| <span dir='ltr'>`product = random.choice(PRODUCTS)`</span> |<span dir='rtl'> • «یه محصول تصادفی». </span>|
| <span dir='ltr'>`qty = random.randint(1, 5)`</span> |<span dir='rtl'> • «تعداد تصادفی بین ۱ و ۵». </span>|
| <span dir='ltr'>`unit_price = Decimal(product[1])`</span> |<span dir='rtl'> • «قیمت واحد به `Decimal`». </span>|
| <span dir='ltr'>`total = unit_price * qty`</span> |<span dir='rtl'> • «مجموع». </span>|
| <span dir='ltr'>`days_ago = random.randint(0, 60)`</span> |<span dir='rtl'> • «چند روز پیش». بین ۰ و ۶۰. </span>|
| <span dir='ltr'>`created_at = now - timedelta(days=..., hours=..., minutes=...)`</span> |<span dir='rtl'> • «زمان ساخت». ترکیب <span dir='ltr'>`days`</span>, <span dir='ltr'>`hours`</span>, <span dir='ltr'>`minutes`</span> تصادفی. </span>|
| <span dir='ltr'>`status = random.choices(["paid", "pending", "refunded"], weights=[7, 2, 1], k=1)[0]`</span> |<span dir='rtl'> • **«انتخاب وزنی»**. <span dir='ltr'>`weights=[7, 2, 1]`</span> = «۷۰٪ <span dir='ltr'>`paid`</span>، ۲۰٪ <span dir='ltr'>`pending`</span>، ۱۰٪ <span dir='ltr'>`refunded`</span>». <span dir='ltr'>`k=1`</span> = «یه انتخاب». <span dir='ltr'>`[0]`</span> = «اولی». </span>|
| <span dir='ltr'>`Order.objects.create(...)`</span> |<span dir='rtl'> • «ساخت ردیف». </span>|
| <span dir='ltr'>`created += 1`</span> |<span dir='rtl'> • «شمارنده». </span>|
| <span dir='ltr'>`self.stdout.write(self.style.SUCCESS(...))`</span> |<span dir='rtl'> • «چاپ پیام سبز». </span>|

</div>

---

### 🔹 فایل ۱۰: `reports/models.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** **قلب داده‌ها**. دو مدل: `ReportRequest` (درخواست) و `GeneratedReport` (فایل تولیدشده).</span> <br>
<span dir='rtl'>**🎯 هدف هر مدل:**</span> <br>
<span dir='rtl'>• **`ReportRequest`** — درخواست کاربر: نوع گزارش، فرمت، بازه‌ی زمانی، وضعیت.</span> <br>
<span dir='rtl'>• **`GeneratedReport`** — فایل تولیدشده: `OneToOneField` به `ReportRequest` (هر درخواست، فقط یه فایل).</span> <br>

</div>

```python
"""Report generation models."""

from django.contrib.auth.models import User
from django.db import models


class ReportRequest(models.Model):
    """A user's request for a report."""

    class ReportType(models.TextChoices):
        SALES = "sales", "Sales"
        CUSTOMERS = "customers", "Customers"
        INVENTORY = "inventory", "Inventory"

    class Format(models.TextChoices):
        PDF = "pdf", "PDF"
        EXCEL = "excel", "Excel"
        BOTH = "both", "PDF + Excel (ZIP)"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        PROCESSING = "processing", "Processing"
        READY = "ready", "Ready"
        FAILED = "failed", "Failed"

    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="report_requests"
    )
    report_type = models.CharField(max_length=16, choices=ReportType.choices)
    format = models.CharField(max_length=16, choices=Format.choices)
    date_from = models.DateField()
    date_to = models.DateField()
    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.PENDING
    )
    error = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Request #{self.id} ({self.report_type}, {self.format})"


class GeneratedReport(models.Model):
    """A generated report file for a completed request."""

    request = models.OneToOneField(
        ReportRequest, on_delete=models.CASCADE, related_name="report"
    )
    file = models.FileField(upload_to="reports/")
    filename = models.CharField(max_length=255)
    file_size = models.BigIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.filename} ({self.file_size} bytes)"
```

<div align='center' dir='rtl'>

| خط / مدل | تشریح |
|----------|-------|
| <span dir='ltr'>`from django.contrib.auth.models import User`</span> |<span dir='rtl'> • «مدل `User`». </span>|
| <span dir='ltr'>`from django.db import models`</span> |<span dir='rtl'> • «ابزار جدول». </span>|
| <span dir='ltr'>**`class ReportRequest(models.Model):`**</span> |<span dir='rtl'> • **«جدول درخواست‌ها»**. </span>|
| <span dir='ltr'>`class ReportType(models.TextChoices):`</span> |<span dir='rtl'> • «enum نوع گزارش». سه نوع: <span dir='ltr'>`sales`</span>, <span dir='ltr'>`customers`</span>, <span dir='ltr'>`inventory`</span>. </span>|
| <span dir='ltr'>`SALES = "sales", "Sales"`</span> |<span dir='rtl'> • «گزارش فروش». </span>|
| <span dir='ltr'>`CUSTOMERS = "customers", "Customers"`</span> |<span dir='rtl'> • «گزارش مشتری‌ها». </span>|
| <span dir='ltr'>`INVENTORY = "inventory", "Inventory"`</span> |<span dir='rtl'> • «گزارش موجودی». </span>|
| <span dir='ltr'>`class Format(models.TextChoices):`</span> |<span dir='rtl'> • «enum فرمت». سه فرمت: <span dir='ltr'>`pdf`</span>, <span dir='ltr'>`excel`</span>, <span dir='ltr'>`both`</span>. </span>|
| <span dir='ltr'>`PDF = "pdf", "PDF"`</span> |<span dir='rtl'> • «`PDF`». </span>|
| <span dir='ltr'>`EXCEL = "excel", "Excel"`</span> |<span dir='rtl'> • «`Excel`». </span>|
| <span dir='ltr'>`BOTH = "both", "PDF + Excel (ZIP)"`</span> |<span dir='rtl'> • «هر دو در یه `ZIP`». </span>|
| <span dir='ltr'>`class Status(models.TextChoices):`</span> |<span dir='rtl'> • «enum وضعیت». چهار حالت: <span dir='ltr'>`pending`</span>, <span dir='ltr'>`processing`</span>, <span dir='ltr'>`ready`</span>, <span dir='ltr'>`failed`</span>. </span>|
| <span dir='ltr'>`PENDING = "pending", "Pending"`</span> |<span dir='rtl'> • «در انتظار». </span>|
| <span dir='ltr'>`PROCESSING = "processing", "Processing"`</span> |<span dir='rtl'> • «در حال پردازش». </span>|
| <span dir='ltr'>`READY = "ready", "Ready"`</span> |<span dir='rtl'> • «آماده». </span>|
| <span dir='ltr'>`FAILED = "failed", "Failed"`</span> |<span dir='rtl'> • «شکست‌خورده». </span>|
| <span dir='ltr'>`user = models.ForeignKey(User, ...)`</span> |<span dir='rtl'> • «صاحب درخواست». `ForeignKey` = «کلید خارجی». <span dir='ltr'>`related_name="report_requests"`</span> = «از سمت کاربر، `user.report_requests`». </span>|
| <span dir='ltr'>`report_type = models.CharField(..., choices=ReportType.choices)`</span> |<span dir='rtl'> • «نوع گزارش». </span>|
| <span dir='ltr'>`format = models.CharField(..., choices=Format.choices)`</span> |<span dir='rtl'> • «فرمت». </span>|
| <span dir='ltr'>`date_from = models.DateField()`</span> |<span dir='rtl'> • «از تاریخ». `DateField` = «فقط تاریخ» (بدون ساعت). </span>|
| <span dir='ltr'>`date_to = models.DateField()`</span> |<span dir='rtl'> • «تا تاریخ». </span>|
| <span dir='ltr'>`status = models.CharField(..., default=Status.PENDING)`</span> |<span dir='rtl'> • «وضعیت». `default=PENDING` = «پیش‌فرض: در انتظار». </span>|
| <span dir='ltr'>`error = models.TextField(blank=True)`</span> |<span dir='rtl'> • «متن خطا». </span>|
| <span dir='ltr'>`created_at = models.DateTimeField(auto_now_add=True)`</span> |<span dir='rtl'> • «زمان ساخت». </span>|
| <span dir='ltr'>`finished_at = models.DateTimeField(null=True, blank=True)`</span> |<span dir='rtl'> • «زمان پایان». </span>|
| <span dir='ltr'>`class Meta: ordering = ["-created_at"]`</span> |<span dir='rtl'> • «جدیدترین اول». </span>|
| <span dir='ltr'>`def __str__(self): return ...`</span> |<span dir='rtl'> • «نمایش». </span>|
| <span dir='ltr'>**`class GeneratedReport(models.Model):`**</span> |<span dir='rtl'> • **«جدول فایل‌های تولیدشده»**. </span>|
| <span dir='ltr'>`request = models.OneToOneField(ReportRequest, ...)`</span> |<span dir='rtl'> • **«`OneToOneField`»** = «یک‌به‌یک». هر درخواست، فقط یه فایل. <span dir='ltr'>`related_name="report"`</span> = «از سمت درخواست، `request.report`». </span>|
| <span dir='ltr'>`file = models.FileField(upload_to="reports/")`</span> |<span dir='rtl'> • **«فایل»**. `FileField` = «مسیر نسبی توی `DB`، فایل روی دیسک». <span dir='ltr'>`upload_to="reports/"`</span> = «پوشه‌ی <span dir='ltr'>`media/reports/`</span>». </span>|
| <span dir='ltr'>`filename = models.CharField(max_length=255)`</span> |<span dir='rtl'> • «اسم اصلی فایل». برای دانلود. </span>|
| <span dir='ltr'>`file_size = models.BigIntegerField(default=0)`</span> |<span dir='rtl'> • «حجم فایل (بایت)». </span>|
| <span dir='ltr'>`created_at = models.DateTimeField(auto_now_add=True)`</span> |<span dir='rtl'> • «زمان ساخت». </span>|
| <span dir='ltr'>`def __str__(self): return ...`</span> |<span dir='rtl'> • «نمایش». </span>|

</div>

<div align='right' dir='rtl'>

> 🔍 **مفهوم: `OneToOneField`**
>
> <span dir='rtl'>**`OneToOneField`** = «کلید خارجی یک‌به‌یک». مثل `ForeignKey` ولی هر ردیف فقط یه بار.</span> <br>
>
> <span dir='rtl'>**مثال روزمره:** هر **پاسپورت** متعلق به یه **نفر** هست. هر نفر فقط یه پاسپورت داره.</span> <br>
>
> <span dir='rtl'>**توی این پروژه:** هر `ReportRequest` فقط یه `GeneratedReport` داره. اگه تسک `retry` بشه، فایل دوباره ساخته نمی‌شه (چون `OneToOne` جلوش رو می‌گیره).</span> <br>

</div>

---

### 🔹 فایل ۱۱: `reports/admin.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** ثبت مدل‌ها در ادمین.</span> <br>

</div>

```python
from django.contrib import admin

from .models import GeneratedReport, ReportRequest


@admin.register(ReportRequest)
class ReportRequestAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "report_type", "format", "status", "created_at", "finished_at")
    list_filter = ("status", "report_type", "format")
    search_fields = ("user__username",)


@admin.register(GeneratedReport)
class GeneratedReportAdmin(admin.ModelAdmin):
    list_display = ("id", "request", "filename", "file_size", "created_at")
    search_fields = ("filename",)
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from django.contrib import admin`</span> |<span dir='rtl'> • «ابزار ادمین». </span>|
| <span dir='ltr'>`from .models import GeneratedReport, ReportRequest`</span> |<span dir='rtl'> • «دو مدل». </span>|
| <span dir='ltr'>`@admin.register(ReportRequest)`</span> |<span dir='rtl'> • «ثبت `ReportRequest`». </span>|
| <span dir='ltr'>`list_display = (...)`</span> |<span dir='rtl'> • «ستون‌های جدول». </span>|
| <span dir='ltr'>`list_filter = (...)`</span> |<span dir='rtl'> • «فیلترها». </span>|
| <span dir='ltr'>`search_fields = (...)`</span> |<span dir='rtl'> • «جستجو». <span dir='ltr'>`user__username`</span> = «از `FK user` به `username`». </span>|
| <span dir='ltr'>`@admin.register(GeneratedReport)`</span> |<span dir='rtl'> • «ثبت `GeneratedReport`». </span>|

</div>

---

### 🔹 فایل ۱۲: `reports/apps.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** **اتصال سیگنال‌ها**. `Django` وقتی آماده شد (<span dir='ltr'>`ready()`</span>), سیگنال‌ها رو import می‌کنه.</span> <br>

</div>

```python
from django.apps import AppConfig


class ReportsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "reports"

    def ready(self):
        from . import signals  # noqa: F401
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from django.apps import AppConfig`</span> |<span dir='rtl'> • `AppConfig` = «کلاس تنظیمات اپ». </span>|
| <span dir='ltr'>`class ReportsConfig(AppConfig):`</span> |<span dir='rtl'> • «کلاس تنظیمات اپ `reports`». </span>|
| <span dir='ltr'>`name = "reports"`</span> |<span dir='rtl'> • «اسم اپ». </span>|
| <span dir='ltr'>`def ready(self):`</span> |<span dir='rtl'> • **«وقتی `Django` آماده شد، این تابع صدا زده می‌شه»**. </span>|
| <span dir='ltr'>`from . import signals  # noqa: F401`</span> |<span dir='rtl'> • **«سیگنال‌ها رو import کن»**. <span dir='ltr'>`# noqa: F401`</span> = «لینتر، این `import` استفاده‌نشده رو نادیده بگیر». </span>|

</div>

---

### 🔹 فایل ۱۳: `reports/signals.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** **دو سیگنال**: (۱) پاک‌سازی فایل موقع حذف ردیف (۲) `DLQ` برای تسک‌های fail شده.</span> <br>

</div>

```python
"""Cleanup files on delete + DLQ for failed tasks."""

from celery.signals import task_failure
from django.db.models.signals import post_delete
from django.dispatch import receiver

from .models import GeneratedReport


@receiver(post_delete, sender=GeneratedReport)
def delete_report_file(sender, instance, **kwargs):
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
| <span dir='ltr'>`from django.db.models.signals import post_delete`</span> |<span dir='rtl'> • **«سیگنال `post_delete`»**. بعد از حذف ردیف از `DB`. </span>|
| <span dir='ltr'>`from django.dispatch import receiver`</span> |<span dir='rtl'> • **«دکوراتور <span dir='ltr'>`@receiver`</span>»**. برای اتصال به سیگنال. </span>|
| <span dir='ltr'>`from .models import GeneratedReport`</span> |<span dir='rtl'> • «مدل `GeneratedReport`». </span>|
| <span dir='ltr'>`@receiver(post_delete, sender=GeneratedReport)`</span> |<span dir='rtl'> • **«اتصال به سیگنال»**. `sender=GeneratedReport` = «فقط برای این مدل». </span>|
| <span dir='ltr'>`def delete_report_file(sender, instance, **kwargs):`</span> |<span dir='rtl'> • «تابع handler». <span dir='ltr'>`instance`</span> = «ردیف حذف‌شده». </span>|
| <span dir='ltr'>`if instance.file:`</span> |<span dir='rtl'> • «اگه فایل داشت». </span>|
| <span dir='ltr'>`try: instance.file.delete(save=False)`</span> |<span dir='rtl'> • «فایل رو پاک کن». `save=False` = «خود ردیف رو دست نزن». </span>|
| <span dir='ltr'>`except Exception: pass`</span> |<span dir='rtl'> • «اگه خطا، نادیده بگیر». </span>|
| <span dir='ltr'>`@task_failure.connect`</span> |<span dir='rtl'> • **«به سیگنال وصل شو»**. </span>|
| <span dir='ltr'>`def on_task_failure(...):`</span> |<span dir='rtl'> • «پارامترهای سیگنال». `sender` = «تسک»، `task_id` = «شناسه»، `exception` = «خطا». </span>|
| <span dir='ltr'>`if sender is None or exception is None: return`</span> |<span dir='rtl'> • «اگه اطلاعات کافی نبود، برگرد». **محافظت**. </span>|
| <span dir='ltr'>`from .tasks import push_failure_to_dlq`</span> |<span dir='rtl'> • «import داخل تابع» — جلوگیری از `circular import`. </span>|
| <span dir='ltr'>`push_failure_to_dlq(sender.name, task_id or "", exception)`</span> |<span dir='rtl'> • «برو به `DLQ`». <span dir='ltr'>`task_id or ""`</span> = «اگه `None` بود، رشته خالی». </span>|

</div>

<div align='right' dir='rtl'>

> 🔍 **مفهوم: Signal (سیگنال)**
>
> <span dir='rtl'>**Signal** = «رویداد». `Django` وقتی یه واقعه رخ بده، یه **سیگنال** می‌فرسته. هر کدی که بهش «گوش بده»، مطلع می‌شه.</span> <br>
>
> <span dir='rtl'>**مثال روزمره:** آژیر آتش‌نشانی. آژیر یه **سیگنال**ه. هر کسی که صداش رو بشنوه واکنش نشون می‌ده.</span> <br>
>
> <span dir='rtl'>**توی این پروژه:** با `post_delete` روی `GeneratedReport`، وقتی ردیف حذف شد، فایل هم پاک می‌شه. با `task_failure`، خطاها به `DLQ` می‌رن.</span> <br>

</div>

---

### 🔹 فایل ۱۴: `reports/forms.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** **فرم درخواست گزارش**. کاربر از این فرم، نوع گزارش، فرمت، و بازه‌ی زمانی رو انتخاب می‌کنه.</span> <br>

</div>

```python
"""Forms for creating report requests."""

from datetime import timedelta

from django import forms
from django.utils import timezone

from .models import ReportRequest


class ReportRequestForm(forms.ModelForm):
    class Meta:
        model = ReportRequest
        fields = ["report_type", "format", "date_from", "date_to"]
        widgets = {
            "date_from": forms.DateInput(attrs={"type": "date"}),
            "date_to": forms.DateInput(attrs={"type": "date"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        today = timezone.now().date()
        self.initial.setdefault("date_to", today)
        self.initial.setdefault("date_from", today - timedelta(days=30))

    def clean(self):
        cleaned = super().clean()
        date_from = cleaned.get("date_from")
        date_to = cleaned.get("date_to")
        if date_from and date_to and date_from > date_to:
            raise forms.ValidationError("date_from must be before date_to")
        return cleaned
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from datetime import timedelta`</span> |<span dir='rtl'> • «فاصله‌ی زمانی». برای «۳۰ روز قبل». </span>|
| <span dir='ltr'>`from django import forms`</span> |<span dir='rtl'> • «ابزار فرم». </span>|
| <span dir='ltr'>`from django.utils import timezone`</span> |<span dir='rtl'> • <span dir='ltr'>`timezone.now()`</span>. </span>|
| <span dir='ltr'>`from .models import ReportRequest`</span> |<span dir='rtl'> • «مدل `ReportRequest`». </span>|
| <span dir='ltr'>`class ReportRequestForm(forms.ModelForm):`</span> |<span dir='rtl'> • **«فرم از روی مدل»**. `ModelForm` = «خودکار فیلدها رو از مدل بساز». </span>|
| <span dir='ltr'>`class Meta:`</span> |<span dir='rtl'> • «تنظیمات فرم». </span>|
| <span dir='ltr'>`model = ReportRequest`</span> |<span dir='rtl'> • «از کدوم مدل؟». </span>|
| <span dir='ltr'>`fields = ["report_type", "format", "date_from", "date_to"]`</span> |<span dir='rtl'> • «کدوم فیلدها توی فرم باشن؟». </span>|
| <span dir='ltr'>`widgets = {...}`</span> |<span dir='rtl'> • «ظاهر فیلدها». </span>|
| <span dir='ltr'>`"date_from": forms.DateInput(attrs={"type": "date"})`</span> |<span dir='rtl'> • «فیلد تاریخ: <span dir='ltr'>`input type="date"`</span>» (تقویم HTML5). </span>|
| <span dir='ltr'>`def __init__(self, *args, **kwargs):`</span> |<span dir='rtl'> • «سازنده». برای تنظیم مقادیر پیش‌فرض. </span>|
| <span dir='ltr'>`super().__init__(*args, **kwargs)`</span> |<span dir='rtl'> • «صدا زدن سازنده‌ی والد». </span>|
| <span dir='ltr'>`today = timezone.now().date()`</span> |<span dir='rtl'> • «تاریخ امروز». <span dir='ltr'>`.date()`</span> = «فقط بخش تاریخ». </span>|
| <span dir='ltr'>`self.initial.setdefault("date_to", today)`</span> |<span dir='rtl'> • «مقدار پیش‌فرض `date_to` = امروز». `setdefault` = «اگه از قبل نبود، بذار». </span>|
| <span dir='ltr'>`self.initial.setdefault("date_from", today - timedelta(days=30))`</span> |<span dir='rtl'> • «پیش‌فرض <span dir='ltr'>`date_from`</span> = ۳۰ روز قبل». </span>|
| <span dir='ltr'>`def clean(self):`</span> |<span dir='rtl'> • **«اعتبارسنجی سراسری»**. بعد از اعتبارسنجی فیلدها صدا زده می‌شه. </span>|
| <span dir='ltr'>`cleaned = super().clean()`</span> |<span dir='rtl'> • «نتیجه‌ی اعتبارسنجی والد». </span>|
| <span dir='ltr'>`date_from = cleaned.get("date_from")`</span> |<span dir='rtl'> • «مقدار `date_from`». </span>|
| <span dir='ltr'>`date_to = cleaned.get("date_to")`</span> |<span dir='rtl'> • «مقدار `date_to`». </span>|
| <span dir='ltr'>`if date_from and date_to and date_from > date_to:`</span> |<span dir='rtl'> • «اگه هر دو بودن و `from` بعد از `to` بود...». </span>|
| <span dir='ltr'>`raise forms.ValidationError(...)`</span> |<span dir='rtl'> • «...خطا». </span>|
| <span dir='ltr'>`return cleaned`</span> |<span dir='rtl'> • «برگردون». </span>|

</div>

---

### 🔹 فایل ۱۵: `reports/services/redis_client.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** **کلاینت مشترک `Redis`**. همه‌ی سرویس‌ها (<span dir='ltr'>`lock`</span>, <span dir='ltr'>`progress`</span>) از این استفاده می‌کنن.</span> <br>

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
| <span dir='ltr'>`import redis`</span> |<span dir='rtl'> • **«کلاینت `Redis`»**. </span>|
| <span dir='ltr'>`from django.conf import settings`</span> |<span dir='rtl'> • «تنظیمات». </span>|
| <span dir='ltr'>`def get_redis() -> redis.Redis:`</span> |<span dir='rtl'> • «تابع برگرداندن کلاینت». </span>|
| <span dir='ltr'>`return redis.Redis.from_url(...)`</span> |<span dir='rtl'> • <span dir='ltr'>`from_url`</span> = «از <span dir='ltr'>`URL`</span>». <span dir='ltr'>`decode_responses=True`</span> = «بایت‌ها رو به متن تبدیل کن». </span>|

</div>

---

### 🔹 فایل ۱۶: `reports/services/lock.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** **Distributed Lock** — جلوگیری از پردازش همزمان یه درخواست توسط دو `Worker`.</span> <br>

</div>

```python
"""Distributed lock per report request."""

from .redis_client import get_redis


def acquire(request_id: int) -> bool:
    client = get_redis()
    return bool(
        client.set(
            f"reports:lock:{request_id}",
            "1",
            nx=True,
            ex=300,
        )
    )


def release(request_id: int) -> None:
    client = get_redis()
    client.delete(f"reports:lock:{request_id}")
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from .redis_client import get_redis`</span> |<span dir='rtl'> • «اتصال `Redis`». </span>|
| <span dir='ltr'>`def acquire(request_id: int) -> bool:`</span> |<span dir='rtl'> • «گرفتن قفل». </span>|
| <span dir='ltr'>`client = get_redis()`</span> |<span dir='rtl'> • «اتصال». </span>|
| <span dir='ltr'>`return bool(client.set(...))`</span> |<span dir='rtl'> • «`SET` با `NX` و `EX`» — اتمیک. `nx=True` = «فقط اگه وجود نداره». <span dir='ltr'>`ex=300`</span> = «<span dir='ltr'>`TTL`</span> ۳۰۰ ثانیه». <span dir='ltr'>`bool()`</span> = «به <span dir='ltr'>`True/False`</span> تبدیل کن». </span>|
| <span dir='ltr'>`f"reports:lock:{request_id}"`</span> |<span dir='rtl'> • «اسم کلید». مثلاً <span dir='ltr'>`reports:lock:1`</span>. </span>|
| <span dir='ltr'>`def release(request_id: int) -> None:`</span> |<span dir='rtl'> • «آزاد کردن قفل». </span>|
| <span dir='ltr'>`client.delete(...)`</span> |<span dir='rtl'> • «حذف کلید». </span>|

</div>

---

### 🔹 فایل ۱۷: `reports/services/progress.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** **Redis Hash برای پیشرفت زنده**. هر درخواست یه `Hash` داره: <span dir='ltr'>`percent`</span>, <span dir='ltr'>`message`</span>, <span dir='ltr'>`status`</span>.</span> <br>

</div>

```python
"""Redis Hash for report progress."""

from .redis_client import get_redis


def _key(request_id: int) -> str:
    return f"reports:progress:{request_id}"


def start(request_id: int) -> None:
    client = get_redis()
    client.hset(
        _key(request_id),
        mapping={"percent": 0, "message": "Starting...", "status": "processing"},
    )
    client.expire(_key(request_id), 3600)


def update(request_id: int, percent: int, message: str) -> None:
    client = get_redis()
    client.hset(
        _key(request_id),
        mapping={"percent": percent, "message": message},
    )


def finish(request_id: int) -> None:
    client = get_redis()
    client.hset(
        _key(request_id),
        mapping={"percent": 100, "message": "Done", "status": "finished"},
    )


def get(request_id: int) -> dict:
    client = get_redis()
    return client.hgetall(_key(request_id))
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from .redis_client import get_redis`</span> |<span dir='rtl'> • «اتصال `Redis`». </span>|
| <span dir='ltr'>`def _key(request_id: int) -> str:`</span> |<span dir='rtl'> • «اسم کلید». `_` = «داخلی». </span>|
| <span dir='ltr'>`return f"reports:progress:{request_id}"`</span> |<span dir='rtl'> • «مثلاً `reports:progress:1`». </span>|
| <span dir='ltr'>`def start(request_id: int) -> None:`</span> |<span dir='rtl'> • «شروع». </span>|
| <span dir='ltr'>`client.hset(_key(request_id), mapping={...})`</span> |<span dir='rtl'> • **«ذخیره‌ی چند فیلد در `Hash`»**. <span dir='ltr'>`percent=0`</span>, <span dir='ltr'>`message="Starting..."`</span>, <span dir='ltr'>`status="processing"`</span>. </span>|
| <span dir='ltr'>`client.expire(_key(request_id), 3600)`</span> |<span dir='rtl'> • «<span dir='ltr'>`TTL`</span> ۱ ساعت». </span>|
| <span dir='ltr'>`def update(request_id: int, percent: int, message: str) -> None:`</span> |<span dir='rtl'> • «به‌روزرسانی». </span>|
| <span dir='ltr'>`client.hset(_key(request_id), mapping={"percent": percent, "message": message})`</span> |<span dir='rtl'> • «ذخیره‌ی درصد و پیام». </span>|
| <span dir='ltr'>`def finish(request_id: int) -> None:`</span> |<span dir='rtl'> • «پایان». </span>|
| <span dir='ltr'>`client.hset(..., mapping={"percent": 100, "message": "Done", "status": "finished"})`</span> |<span dir='rtl'> • «۱۰۰٪ و تمام». </span>|
| <span dir='ltr'>`def get(request_id: int) -> dict:`</span> |<span dir='rtl'> • «گرفتن». </span>|
| <span dir='ltr'>`return client.hgetall(...)`</span> |<span dir='rtl'> • **«همه‌ی فیلدها»**. دیکشنری برمی‌گردونه. </span>|

</div>

---

### 🔹 فایل ۱۸: `reports/services/renderer.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** **داده‌ها رو جمع می‌کنه + فایل می‌سازه**. سه تابع اصلی: `collect` (جمع‌آوری)، `render` (تولید)، <span dir='ltr'>`_render_pdf`</span> / <span dir='ltr'>`_render_excel`</span> (پیاده‌سازی).</span> <br>

</div>

```python
"""Data collection + PDF/Excel/ZIP rendering."""

import zipfile
from datetime import datetime
from pathlib import Path

from django.conf import settings
from django.db.models import Count, Sum

from reports.models import ReportRequest
from sales.models import Order


def collect(request: ReportRequest) -> dict:
    """Collect data from the DB based on the request type."""
    orders = Order.objects.filter(
        created_at__date__gte=request.date_from,
        created_at__date__lte=request.date_to,
    )

    if request.report_type == ReportRequest.ReportType.SALES:
        return _collect_sales(orders, request)
    elif request.report_type == ReportRequest.ReportType.CUSTOMERS:
        return _collect_customers(orders, request)
    elif request.report_type == ReportRequest.ReportType.INVENTORY:
        return _collect_inventory(orders, request)
    else:
        raise ValueError(f"Unknown report type: {request.report_type}")


def _collect_sales(orders, request):
    columns = ["Date", "Customer", "Product", "Qty", "Unit Price", "Total", "Status"]
    rows = [
        [
            o.created_at.strftime("%Y-%m-%d"),
            o.customer_name,
            o.product_name,
            str(o.quantity),
            str(o.unit_price),
            str(o.total),
            o.status,
        ]
        for o in orders[:500]
    ]
    title = f"Sales Report ({request.date_from} to {request.date_to})"
    return {"title": title, "columns": columns, "rows": rows}


def _collect_customers(orders, request):
    columns = ["Customer", "Email", "Orders", "Total Spent"]
    agg = (
        orders.values("customer_name", "customer_email")
        .annotate(order_count=Count("id"), total_spent=Sum("total"))
        .order_by("-total_spent")
    )
    rows = [
        [a["customer_name"], a["customer_email"], str(a["order_count"]), str(a["total_spent"] or 0)]
        for a in agg
    ]
    title = f"Customers Report ({request.date_from} to {request.date_to})"
    return {"title": title, "columns": columns, "rows": rows}


def _collect_inventory(orders, request):
    columns = ["Product", "Units Sold", "Revenue"]
    agg = (
        orders.values("product_name")
        .annotate(units=Sum("quantity"), revenue=Sum("total"))
        .order_by("-units")
    )
    rows = [
        [a["product_name"], str(a["units"]), str(a["revenue"] or 0)]
        for a in agg
    ]
    title = f"Inventory Report ({request.date_from} to {request.date_to})"
    return {"title": title, "columns": columns, "rows": rows}


def render(request: ReportRequest, data: dict) -> tuple[str, str]:
    """Render to PDF, Excel, or ZIP (both). Returns (temp_path, filename)."""
    tmp_dir = Path(settings.MEDIA_ROOT) / "reports" / "tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    if request.format == ReportRequest.Format.PDF:
        path = tmp_dir / f"report_{request.id}.pdf"
        _render_pdf(data, str(path))
        return str(path), f"{request.report_type}_{request.id}.pdf"

    if request.format == ReportRequest.Format.EXCEL:
        path = tmp_dir / f"report_{request.id}.xlsx"
        _render_excel(data, str(path))
        return str(path), f"{request.report_type}_{request.id}.xlsx"

    if request.format == ReportRequest.Format.BOTH:
        pdf_path = tmp_dir / f"report_{request.id}.pdf"
        xlsx_path = tmp_dir / f"report_{request.id}.xlsx"
        zip_path = tmp_dir / f"report_{request.id}.zip"
        _render_pdf(data, str(pdf_path))
        _render_excel(data, str(xlsx_path))
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.write(pdf_path, arcname=f"{request.report_type}_{request.id}.pdf")
            zf.write(xlsx_path, arcname=f"{request.report_type}_{request.id}.xlsx")
        pdf_path.unlink()
        xlsx_path.unlink()
        return str(zip_path), f"{request.report_type}_{request.id}.zip"

    raise ValueError(f"Unknown format: {request.format}")


def _render_pdf(data: dict, output_path: str) -> None:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    doc = SimpleDocTemplate(output_path, pagesize=A4)
    styles = getSampleStyleSheet()
    elements = [
        Paragraph(data["title"], styles["Title"]),
        Spacer(1, 12),
    ]
    table_data = [data["columns"]] + data["rows"]
    table = Table(table_data)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f2330")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("ALIGN", (0, 0), (-1, -1), "LEFT"),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#cccccc")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ]
        )
    )
    elements.append(table)
    doc.build(elements)


def _render_excel(data: dict, output_path: str) -> None:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill

    wb = Workbook()
    ws = wb.active
    ws.title = data["title"][:31]

    ws.append(data["columns"])
    for row in data["rows"]:
        ws.append(row)

    header_fill = PatternFill("solid", fgColor="1F2330")
    header_font = Font(bold=True, color="FFFFFF")
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="left")

    for column in ws.columns:
        max_len = max(len(str(cell.value or "")) for cell in column)
        ws.column_dimensions[column[0].column_letter].width = min(max_len + 2, 50)

    wb.save(output_path)
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`import zipfile`</span> |<span dir='rtl'> • «کتابخونه‌ی `ZIP`» (استاندارد پایتون). </span>|
| <span dir='ltr'>`from datetime import datetime`</span> |<span dir='rtl'> • «کلاس `datetime`». برای `strftime`. </span>|
| <span dir='ltr'>`from pathlib import Path`</span> |<span dir='rtl'> • «کار با مسیرها». </span>|
| <span dir='ltr'>`from django.conf import settings`</span> |<span dir='rtl'> • «تنظیمات». </span>|
| <span dir='ltr'>`from django.db.models import Count, Sum`</span> |<span dir='rtl'> • **«تابع‌های تجمیع `Django`»**. <span dir='ltr'>`Count`</span> = «شمارش»، `Sum` = «جمع». </span>|
| <span dir='ltr'>`from reports.models import ReportRequest`</span> |<span dir='rtl'> • «مدل `ReportRequest`». </span>|
| <span dir='ltr'>`from sales.models import Order`</span> |<span dir='rtl'> • «مدل `Order`». </span>|
| <span dir='ltr'>**`collect`**</span> |<span dir='rtl'> • «جمع‌آوری داده‌ها». </span>|
| <span dir='ltr'>`def collect(request: ReportRequest) -> dict:`</span> |<span dir='rtl'> • «تابع جمع‌آوری». </span>|
| <span dir='ltr'>`orders = Order.objects.filter(created_at__date__gte=request.date_from, created_at__date__lte=request.date_to)`</span> |<span dir='rtl'> • **«فیلتر بازه‌ی زمانی»**. <span dir='ltr'>`__date__gte`</span> = «بخش تاریخ <span dir='ltr'>`>=`</span>». <span dir='ltr'>`__lte`</span> = «<span dir='ltr'>`<=`</span>». </span>|
| <span dir='ltr'>`if request.report_type == ReportRequest.ReportType.SALES:`</span> |<span dir='rtl'> • «اگه نوع گزارش `Sales` بود...». </span>|
| <span dir='ltr'>`return _collect_sales(orders, request)`</span> |<span dir='rtl'> • «...برو به تابع مخصوص `sales`». </span>|
| <span dir='ltr'>`elif ... CUSTOMERS:`</span> |<span dir='rtl'> • «اگه `Customers` بود...». </span>|
| <span dir='ltr'>`elif ... INVENTORY:`</span> |<span dir='rtl'> • «اگه `Inventory` بود...». </span>|
| <span dir='ltr'>`else: raise ValueError(...)`</span> |<span dir='rtl'> • «اگه ناشناخته بود، خطا». </span>|
| <span dir='ltr'>**`_collect_sales`**</span> |<span dir='rtl'> • «جمع‌آوری گزارش فروش». </span>|
| <span dir='ltr'>`columns = [...]`</span> |<span dir='rtl'> • «اسم ستون‌ها». </span>|
| <span dir='ltr'>`rows = [...]`</span> |<span dir='rtl'> • «ردیف‌ها». <span dir='ltr'>`for o in orders[:500]`</span> = «فقط ۵۰۰ تای اول» (جلوگیری از `PDF` خیلی بزرگ). </span>|
| <span dir='ltr'>`o.created_at.strftime("%Y-%m-%d")`</span> |<span dir='rtl'> • «تاریخ به رشته». `strftime` = «فرمت زمان». <span dir='ltr'>`%Y-%m-%d`</span> = «مثلاً <span dir='ltr'>`2026-12-21`</span>». </span>|
| <span dir='ltr'>`title = f"..."`</span> |<span dir='rtl'> • «عنوان گزارش». </span>|
| <span dir='ltr'>`return {"title": ..., "columns": ..., "rows": ...}`</span> |<span dir='rtl'> • «دیکشنری نرمال‌شده». </span>|
| <span dir='ltr'>**`_collect_customers`**</span> |<span dir='rtl'> • «جمع‌آوری گزارش مشتری‌ها». </span>|
| <span dir='ltr'>`orders.values("customer_name", "customer_email")`</span> |<span dir='rtl'> • **«`values`»** = «فقط این ستون‌ها رو بگیر». </span>|
| <span dir='ltr'>`.annotate(order_count=Count("id"), total_spent=Sum("total"))`</span> |<span dir='rtl'> • **«`annotate`»** = «ستون محاسباتی اضافه کن». <span dir='ltr'>`Count("id")`</span> = «تعداد سفارش‌ها». <span dir='ltr'>`Sum("total")`</span> = «جمع کل». </span>|
| <span dir='ltr'>`.order_by("-total_spent")`</span> |<span dir='rtl'> • «مرتب بر اساس `total_spent` نزولی». </span>|
| <span dir='ltr'>**`_collect_inventory`**</span> |<span dir='rtl'> • «جمع‌آوری گزارش موجودی». </span>|
| <span dir='ltr'>`orders.values("product_name")`</span> |<span dir='rtl'> • «فقط `product_name`». </span>|
| <span dir='ltr'>`.annotate(units=Sum("quantity"), revenue=Sum("total"))`</span> |<span dir='rtl'> • «تعداد فروش رفته + درآمد». </span>|
| <span dir='ltr'>**`render`**</span> |<span dir='rtl'> • «تولید فایل». </span>|
| <span dir='ltr'>`def render(request, data) -> tuple[str, str]:`</span> |<span dir='rtl'> • «تابع رندر». خروجی: `(temp_path, filename)`. </span>|
| <span dir='ltr'>`tmp_dir = Path(settings.MEDIA_ROOT) / "reports" / "tmp"`</span> |<span dir='rtl'> • «پوشه‌ی موقت». </span>|
| <span dir='ltr'>`tmp_dir.mkdir(parents=True, exist_ok=True)`</span> |<span dir='rtl'> • «بساز اگه نیست». </span>|
| <span dir='ltr'>`if request.format == ...PDF:`</span> |<span dir='rtl'> • «اگه `PDF` بود...». </span>|
| <span dir='ltr'>`path = tmp_dir / f"report_{request.id}.pdf"`</span> |<span dir='rtl'> • «مسیر خروجی». </span>|
| <span dir='ltr'>`_render_pdf(data, str(path))`</span> |<span dir='rtl'> • «رندر کن». `str(path)` = «به رشته تبدیل کن». </span>|
| <span dir='ltr'>`return str(path), f"{request.report_type}_{request.id}.pdf"`</span> |<span dir='rtl'> • «برگردون: مسیر موقت + اسم نهایی». </span>|
| <span dir='ltr'>`if request.format == ...EXCEL:`</span> |<span dir='rtl'> • «اگه `Excel` بود...». </span>|
| <span dir='ltr'>`_render_excel(data, str(path))`</span> |<span dir='rtl'> • «رندر کن». </span>|
| <span dir='ltr'>`if request.format == ...BOTH:`</span> |<span dir='rtl'> • «اگه هر دو بود...». </span>|
| <span dir='ltr'>`pdf_path = ...; xlsx_path = ...; zip_path = ...`</span> |<span dir='rtl'> • «سه مسیر». </span>|
| <span dir='ltr'>`_render_pdf(data, str(pdf_path))`</span> |<span dir='rtl'> • «`PDF` رو بساز». </span>|
| <span dir='ltr'>`_render_excel(data, str(xlsx_path))`</span> |<span dir='rtl'> • «`Excel` رو بساز». </span>|
| <span dir='ltr'>`with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:`</span> |<span dir='rtl'> • **«ساخت `ZIP`»**. <span dir='ltr'>`"w"`</span> = «نوشتن». `ZIP_DEFLATED` = «فشرده‌سازی». `with` = «خودکار بستن». </span>|
| <span dir='ltr'>`zf.write(pdf_path, arcname=f"...")`</span> |<span dir='rtl'> • «`PDF` رو اضافه کن». `arcname` = «اسم توی `ZIP`». </span>|
| <span dir='ltr'>`zf.write(xlsx_path, arcname=f"...")`</span> |<span dir='rtl'> • «`Excel` رو اضافه کن». </span>|
| <span dir='ltr'>`pdf_path.unlink(); xlsx_path.unlink()`</span> |<span dir='rtl'> • «فایل‌های موقت رو پاک کن». `unlink` = «حذف فایل». </span>|
| <span dir='ltr'>`return str(zip_path), f"{request.report_type}_{request.id}.zip"`</span> |<span dir='rtl'> • «برگردون». </span>|
| <span dir='ltr'>`raise ValueError(...)`</span> |<span dir='rtl'> • «اگه فرمت ناشناخته بود، خطا». </span>|
| <span dir='ltr'>**`_render_pdf`**</span> |<span dir='rtl'> • «رندر `PDF`». </span>|
| <span dir='ltr'>`from reportlab.lib import colors`</span> |<span dir='rtl'> • **«`import` داخل تابع»** — جلوگیری از `circular`. <span dir='ltr'>`colors`</span> = «رنگ‌ها». </span>|
| <span dir='ltr'>`from reportlab.lib.pagesizes import A4`</span> |<span dir='rtl'> • `A4` = «اندازه‌ی کاغذ `A4`». </span>|
| <span dir='ltr'>`from reportlab.lib.styles import getSampleStyleSheet`</span> |<span dir='rtl'> • **«استایل‌های آماده»**. </span>|
| <span dir='ltr'>`from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle`</span> |<span dir='rtl'> • **«اجزای `platypus`»**: <span dir='ltr'>`Paragraph`</span>, <span dir='ltr'>`SimpleDocTemplate`</span>, <span dir='ltr'>`Spacer`</span>, <span dir='ltr'>`Table`</span>, <span dir='ltr'>`TableStyle`</span>. </span>|
| <span dir='ltr'>`doc = SimpleDocTemplate(output_path, pagesize=A4)`</span> |<span dir='rtl'> • **«سند `PDF`»**. <span dir='ltr'>`output_path`</span> = «مسیر خروجی». </span>|
| <span dir='ltr'>`styles = getSampleStyleSheet()`</span> |<span dir='rtl'> • «استایل‌های آماده». </span>|
| <span dir='ltr'>`elements = [Paragraph(data["title"], styles["Title"]), Spacer(1, 12)]`</span> |<span dir='rtl'> • «عنوان + فاصله». <span dir='ltr'>`Spacer(1, 12)`</span> = «۱۲ واحد فاصله». </span>|
| <span dir='ltr'>`table_data = [data["columns"]] + data["rows"]`</span> |<span dir='rtl'> • «داده‌های جدول». ردیف اول = هدر. </span>|
| <span dir='ltr'>`table = Table(table_data)`</span> |<span dir='rtl'> • «ساخت جدول». </span>|
| <span dir='ltr'>`table.setStyle(TableStyle([...]))`</span> |<span dir='rtl'> • **«تنظیم استایل جدول»**. </span>|
| <span dir='ltr'>`("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f2330"))`</span> |<span dir='rtl'> • «پس‌زمینه‌ی هدر». <span dir='ltr'>`(0, 0)`</span> = «سلول اول». <span dir='ltr'>`(-1, 0)`</span> = «سلول آخر ردیف اول». <span dir='ltr'>`-1`</span> = «آخر». </span>|
| <span dir='ltr'>`("TEXTCOLOR", (0, 0), (-1, 0), colors.white)`</span> |<span dir='rtl'> • «رنگ متن هدر: سفید». </span>|
| <span dir='ltr'>`("ALIGN", (0, 0), (-1, -1), "LEFT")`</span> |<span dir='rtl'> • «ترازبندی: چپ». <span dir='ltr'>`(-1, -1)`</span> = «آخرین سلول». </span>|
| <span dir='ltr'>`("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold")`</span> |<span dir='rtl'> • «فونت هدر: `Helvetica-Bold`». </span>|
| <span dir='ltr'>`("FONTSIZE", (0, 0), (-1, -1), 8)`</span> |<span dir='rtl'> • «اندازه‌ی فونت: ۸». </span>|
| <span dir='ltr'>`("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#cccccc"))`</span> |<span dir='rtl'> • «خطوط شبکه: ۰.۲۵ ضخامت، خاکستری روشن». </span>|
| <span dir='ltr'>`("VALIGN", (0, 0), (-1, -1), "MIDDLE")`</span> |<span dir='rtl'> • «ترازبندی عمودی: وسط». </span>|
| <span dir='ltr'>`elements.append(table)`</span> |<span dir='rtl'> • «جدول رو اضافه کن». </span>|
| <span dir='ltr'>`doc.build(elements)`</span> |<span dir='rtl'> • **«ساخت `PDF`»**. <span dir='ltr'>`elements`</span> رو به فایل تبدیل می‌کنه. </span>|
| <span dir='ltr'>**`_render_excel`**</span> |<span dir='rtl'> • «رندر `Excel`». </span>|
| <span dir='ltr'>`from openpyxl import Workbook`</span> |<span dir='rtl'> • **«کتاب کار `Excel`»**. </span>|
| <span dir='ltr'>`from openpyxl.styles import Alignment, Font, PatternFill`</span> |<span dir='rtl'> • **«استایل‌ها»**. </span>|
| <span dir='ltr'>`wb = Workbook()`</span> |<span dir='rtl'> • «کتاب کار جدید». </span>|
| <span dir='ltr'>`ws = wb.active`</span> |<span dir='rtl'> • «شیت فعال». </span>|
| <span dir='ltr'>`ws.title = data["title"][:31]`</span> |<span dir='rtl'> • «اسم شیت». <span dir='ltr'>`[:31]`</span> = «برش ۳۱ کاراکتر» (حد `Excel`). </span>|
| <span dir='ltr'>`ws.append(data["columns"])`</span> |<span dir='rtl'> • «ردیف هدر». `append` = «ردیف اضافه کن». </span>|
| <span dir='ltr'>`for row in data["rows"]: ws.append(row)`</span> |<span dir='rtl'> • «حلقه روی ردیف‌ها». </span>|
| <span dir='ltr'>`header_fill = PatternFill("solid", fgColor="1F2330")`</span> |<span dir='rtl'> • **«پر کردن با رنگ»**. <span dir='ltr'>`"solid"`</span> = «توپر». `fgColor` = «رنگ پیش‌زمینه». </span>|
| <span dir='ltr'>`header_font = Font(bold=True, color="FFFFFF")`</span> |<span dir='rtl'> • **«فونت»**. `bold=True` = «پررنگ». `color` = «سفید». </span>|
| <span dir='ltr'>`for cell in ws[1]:`</span> |<span dir='rtl'> • «روی سلول‌های ردیف اول». <span dir='ltr'>`ws[1]`</span> = «ردیف ۱». </span>|
| <span dir='ltr'>`cell.fill = header_fill`</span> |<span dir='rtl'> • «رنگ پس‌زمینه». </span>|
| <span dir='ltr'>`cell.font = header_font`</span> |<span dir='rtl'> • «فونت». </span>|
| <span dir='ltr'>`cell.alignment = Alignment(horizontal="left")`</span> |<span dir='rtl'> • **«ترازبندی»**. <span dir='ltr'>`horizontal="left"`</span> = «چپ». </span>|
| <span dir='ltr'>`for column in ws.columns:`</span> |<span dir='rtl'> • «حلقه روی ستون‌ها». </span>|
| <span dir='ltr'>`max_len = max(len(str(cell.value or "")) for cell in column)`</span> |<span dir='rtl'> • «بزرگ‌ترین طول سلول توی ستون». </span>|
| <span dir='ltr'>`ws.column_dimensions[column[0].column_letter].width = min(max_len + 2, 50)`</span> |<span dir='rtl'> • **«عرض ستون»**. `column_letter` = «حرف ستون» (<span dir='ltr'>`A`</span>, <span dir='ltr'>`B`</span>, ...). <span dir='ltr'>`min(max_len + 2, 50)`</span> = «حداکثر ۵۰». </span>|
| <span dir='ltr'>`wb.save(output_path)`</span> |<span dir='rtl'> • «ذخیره». </span>|

</div>

---

### 🔹 فایل ۱۹: `reports/tasks.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** **قلب پروژه**. دو تسک: `process_report_request` (تولید) و `cleanup_old_reports` (پاک‌سازی).</span> <br>

</div>

```python
"""Celery tasks for the report pipeline."""

import logging
import os
from datetime import timedelta

from celery import shared_task
from django.conf import settings
from django.core.files.base import ContentFile
from django.utils import timezone

from .models import GeneratedReport, ReportRequest
from .services import lock, progress, renderer

logger = logging.getLogger(__name__)


@shared_task(bind=True, acks_late=True)
def process_report_request(self, request_id: int) -> str:
    """Collect data, render file, save, mark ready."""
    if not lock.acquire(request_id):
        return f"Report {request_id}: already processing"

    try:
        updated = ReportRequest.objects.filter(
            pk=request_id, status=ReportRequest.Status.PENDING
        ).update(status=ReportRequest.Status.PROCESSING)
        if not updated:
            return f"Report {request_id}: not pending"

        request = ReportRequest.objects.get(pk=request_id)
        progress.start(request_id)

        progress.update(request_id, 20, "Collecting data...")
        data = renderer.collect(request)

        progress.update(request_id, 60, "Rendering file...")
        output_path, filename = renderer.render(request, data)

        progress.update(request_id, 90, "Saving file...")
        with open(output_path, "rb") as f:
            content = ContentFile(f.read())

        try:
            os.remove(output_path)
        except OSError:
            pass

        generated = GeneratedReport(
            request=request,
            filename=filename,
            file_size=len(content),
        )
        generated.file.save(filename, content, save=True)

        request.status = ReportRequest.Status.READY
        request.finished_at = timezone.now()
        request.save(update_fields=["status", "finished_at"])

        progress.finish(request_id)
        return f"Report {request_id} ready: {filename}"

    except Exception as exc:
        ReportRequest.objects.filter(pk=request_id).update(
            status=ReportRequest.Status.FAILED,
            error=str(exc)[:500],
        )
        raise
    finally:
        lock.release(request_id)


@shared_task
def cleanup_old_reports() -> str:
    """Delete report files older than REPORT_CLEANUP_DAYS."""
    cutoff = timezone.now() - timedelta(days=settings.REPORT_CLEANUP_DAYS)
    old = GeneratedReport.objects.filter(created_at__lt=cutoff)
    count = old.count()
    for report in old:
        if report.file:
            try:
                report.file.delete(save=False)
            except Exception:
                pass
    old.delete()
    return f"Cleaned up {count} old reports"


def push_failure_to_dlq(task_name: str, task_id: str, exc: Exception) -> None:
    """Push failed tasks to the DLQ."""
    from .services.redis_client import get_redis

    try:
        client = get_redis()
        client.lpush(
            "reports:dlq",
            f"{task_name}|{task_id}|{type(exc).__name__}: {exc}",
        )
        client.ltrim("reports:dlq", 0, 499)
    except Exception:
        logger.exception("Failed to push to DLQ")
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`import logging`</span> |<span dir='rtl'> • «ابزار لاگ». </span>|
| <span dir='ltr'>`import os`</span> |<span dir='rtl'> • «سیستم‌عامل». `os.remove` = «حذف فایل». </span>|
| <span dir='ltr'>`from datetime import timedelta`</span> |<span dir='rtl'> • «فاصله‌ی زمانی». برای `cleanup_old_reports`. </span>|
| <span dir='ltr'>`from celery import shared_task`</span> |<span dir='rtl'> • «دکوراتور تسک». </span>|
| <span dir='ltr'>`from django.conf import settings`</span> |<span dir='rtl'> • «تنظیمات». </span>|
| <span dir='ltr'>`from django.core.files.base import ContentFile`</span> |<span dir='rtl'> • **«`ContentFile`»** = «فایل در حافظه». برای ذخیره‌ی فایل توی `FileField` بدون دیسک. </span>|
| <span dir='ltr'>`from django.utils import timezone`</span> |<span dir='rtl'> • <span dir='ltr'>`timezone.now()`</span>. </span>|
| <span dir='ltr'>`from .models import GeneratedReport, ReportRequest`</span> |<span dir='rtl'> • «دو مدل». </span>|
| <span dir='ltr'>`from .services import lock, progress, renderer`</span> |<span dir='rtl'> • «سه سرویس». </span>|
| <span dir='ltr'>`logger = logging.getLogger(__name__)`</span> |<span dir='rtl'> • «لاگر». </span>|
| <span dir='ltr'>**`process_report_request`**</span> |<span dir='rtl'> • «تسک تولید گزارش». </span>|
| <span dir='ltr'>`@shared_task(bind=True, acks_late=True)`</span> |<span dir='rtl'> • «دکوراتور». <span dir='ltr'>`bind=True`</span> = «<span dir='ltr'>`self`</span> برای <span dir='ltr'>`request`</span>». <span dir='ltr'>`acks_late=True`</span> = «تأیید بعد از اجرا». </span>|
| <span dir='ltr'>`def process_report_request(self, request_id: int) -> str:`</span> |<span dir='rtl'> • «تابع تسک». </span>|
| <span dir='ltr'>`if not lock.acquire(request_id): return ...`</span> |<span dir='rtl'> • **«اگه قفل گرفته شده، برگرد»**. جلوگیری از `double-processing`. </span>|
| <span dir='ltr'>`try:`</span> |<span dir='rtl'> • «سعی کن». </span>|
| <span dir='ltr'>`updated = ReportRequest.objects.filter(pk=request_id, status=ReportRequest.Status.PENDING).update(status=ReportRequest.Status.PROCESSING)`</span> |<span dir='rtl'> • **«انتقال اتمیک»**. فقط اگه `status` الان `PENDING` باشه، به `PROCESSING` تغییر می‌ده. `updated` = «تعداد ردیف‌های آپدیت‌شده». اگه `0` بود، یکی دیگه زودتر این کار رو کرده. </span>|
| <span dir='ltr'>`if not updated: return ...`</span> |<span dir='rtl'> • **«اگه یکی دیگه زودتر برنده شد، برگرد»**. </span>|
| <span dir='ltr'>`request = ReportRequest.objects.get(pk=request_id)`</span> |<span dir='rtl'> • «درخواست رو بگیر». </span>|
| <span dir='ltr'>`progress.start(request_id)`</span> |<span dir='rtl'> • **«شروع آمار»**. `Redis Hash`. </span>|
| <span dir='ltr'>`progress.update(request_id, 20, "Collecting data...")`</span> |<span dir='rtl'> • «۲۰٪ — جمع‌آوری داده». </span>|
| <span dir='ltr'>`data = renderer.collect(request)`</span> |<span dir='rtl'> • «جمع‌آوری داده‌ها». </span>|
| <span dir='ltr'>`progress.update(request_id, 60, "Rendering file...")`</span> |<span dir='rtl'> • «۶۰٪ — رندر». </span>|
| <span dir='ltr'>`output_path, filename = renderer.render(request, data)`</span> |<span dir='rtl'> • «تولید فایل». `output_path` = «مسیر موقت». `filename` = «اسم نهایی». </span>|
| <span dir='ltr'>`progress.update(request_id, 90, "Saving file...")`</span> |<span dir='rtl'> • «۹۰٪ — ذخیره». </span>|
| <span dir='ltr'>`with open(output_path, "rb") as f:`</span> |<span dir='rtl'> • «فایل رو باز کن». <span dir='ltr'>`"rb"`</span> = «خواندن باینری». </span>|
| <span dir='ltr'>`content = ContentFile(f.read())`</span> |<span dir='rtl'> • **«فایل در حافظه»**. <span dir='ltr'>`f.read()`</span> = «کل محتوا». </span>|
| <span dir='ltr'>`try: os.remove(output_path) except OSError: pass`</span> |<span dir='rtl'> • «فایل موقت رو پاک کن». </span>|
| <span dir='ltr'>`generated = GeneratedReport(...)`</span> |<span dir='rtl'> • «ساخت شیء رکورد». </span>|
| <span dir='ltr'>`generated.file.save(filename, content, save=True)`</span> |<span dir='rtl'> • **«ذخیره‌ی فایل توی <span dir='ltr'>`FileField`</span>»**. <span dir='ltr'>`FileField.save`</span> خودش فایل رو روی دیسک می‌نویسه + ردیف رو ذخیره می‌کنه. </span>|
| <span dir='ltr'>`request.status = ReportRequest.Status.READY`</span> |<span dir='rtl'> • «وضعیت: `ready`». </span>|
| <span dir='ltr'>`request.finished_at = timezone.now()`</span> |<span dir='rtl'> • «زمان پایان». </span>|
| <span dir='ltr'>`request.save(update_fields=["status", "finished_at"])`</span> |<span dir='rtl'> • «ذخیره. فقط این دو فیلد». </span>|
| <span dir='ltr'>`progress.finish(request_id)`</span> |<span dir='rtl'> • «پایان آمار». </span>|
| <span dir='ltr'>`return f"Report {request_id} ready: {filename}"`</span> |<span dir='rtl'> • «پیام». </span>|
| <span dir='ltr'>`except Exception as exc:`</span> |<span dir='rtl'> • «اگه خطا...». </span>|
| <span dir='ltr'>`ReportRequest.objects.filter(pk=request_id).update(status=FAILED, error=...)`</span> |<span dir='rtl'> • «...وضعیت `failed` + متن خطا». <span dir='ltr'>`[:500]`</span> = «برش ۵۰۰ کاراکتر». </span>|
| <span dir='ltr'>`raise`</span> |<span dir='rtl'> • «باز `raise` کن». </span>|
| <span dir='ltr'>`finally: lock.release(request_id)`</span> |<span dir='rtl'> • **«همیشه قفل رو آزاد کن»**. </span>|
| <span dir='ltr'>**`cleanup_old_reports`**</span> |<span dir='rtl'> • «تسک پاک‌سازی». </span>|
| <span dir='ltr'>`@shared_task def cleanup_old_reports() -> str:`</span> |<span dir='rtl'> • «تسک». </span>|
| <span dir='ltr'>`cutoff = timezone.now() - timedelta(days=settings.REPORT_CLEANUP_DAYS)`</span> |<span dir='rtl'> • «مرز زمانی». قبل از این تاریخ = قدیمی. </span>|
| <span dir='ltr'>`old = GeneratedReport.objects.filter(created_at__lt=cutoff)`</span> |<span dir='rtl'> • «گزارش‌های قدیمی». <span dir='ltr'>`__lt`</span> = «کمتر از». </span>|
| <span dir='ltr'>`count = old.count()`</span> |<span dir='rtl'> • «تعداد». </span>|
| <span dir='ltr'>`for report in old:`</span> |<span dir='rtl'> • «حلقه». </span>|
| <span dir='ltr'>`if report.file: try: report.file.delete(save=False) except Exception: pass`</span> |<span dir='rtl'> • «فایل رو پاک کن». </span>|
| <span dir='ltr'>`old.delete()`</span> |<span dir='rtl'> • «ردیف‌ها رو پاک کن». </span>|
| <span dir='ltr'>`return f"Cleaned up {count} old reports"`</span> |<span dir='rtl'> • «پیام». </span>|
| <span dir='ltr'>**`push_failure_to_dlq`**</span> |<span dir='rtl'> • «تابع `DLQ`». </span>|
| <span dir='ltr'>`from .services.redis_client import get_redis`</span> |<span dir='rtl'> • «import داخل تابع». </span>|
| <span dir='ltr'>`client.lpush("reports:dlq", ...)`</span> |<span dir='rtl'> • **«`LPUSH` = اضافه به ابتدای لیست»**. </span>|
| <span dir='ltr'>`client.ltrim("reports:dlq", 0, 499)`</span> |<span dir='rtl'> • «فقط ۵۰۰ تای آخر». </span>|

</div>

<div align='right' dir='rtl'>

> 🔍 **مفهوم: `ContentFile`**
>
> <span dir='rtl'>**`ContentFile`** = «فایل در حافظه». یه بسته‌بند برای داده‌ی بایتی که به `FileField` می‌دی.</span> <br>
>
> <span dir='rtl'>**چرا؟** وقتی `renderer.render` یه فایل موقت روی دیسک می‌سازه، ما نمی‌خوایم اون فایل رو دو بار روی دیسک داشته باشیم. پس محتواش رو می‌خونیم توی `ContentFile` (توی حافظه)، فایل موقت رو پاک می‌کنیم، و `ContentFile` رو به `FileField.save` می‌دیم که خودش یه بار روی دیسک بنویسه.</span> <br>

> 🔍 **مفهوم: انتقال اتمیک**
>
> <span dir='rtl'>**«انتقال اتمیک»** = «فقط اگه الان توی وضعیت درست باشه، تغییر بده».</span> <br>
>
> <span dir='rtl'>**کد:** <span dir='ltr'>`filter(pk=..., status=PENDING).update(status=PROCESSING)`</span>.</span> <br>
>
> <span dir='rtl'>**چرا؟** اگه دو `Worker` هم‌زمان `process_report_request` رو صدا بزنن، فقط **اولی** `UPDATE` رو می‌بره (چون `status` هنوز `PENDING` بود). دومی `updated=0` می‌گیره و early برمی‌گرده. **بدون `double-processing`.**</span> <br>

</div>

---

### 🔹 فایل ۲۰: `reports/views.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** **ویوهای <span dir='ltr'>`UI`</span>**: `dashboard` (لیست)، `create` (فرم)، `detail` (پیشرفت)، `download` (دانلود).</span> <br>

</div>

```python
"""UI views: dashboard, create, detail, download."""

from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ReportRequestForm
from .models import GeneratedReport, ReportRequest
from .tasks import process_report_request


@login_required
def dashboard(request):
    requests = ReportRequest.objects.filter(user=request.user).select_related("report")
    return render(request, "reports/dashboard.html", {"requests": requests})


@login_required
def create(request):
    if request.method == "POST":
        form = ReportRequestForm(request.POST)
        if form.is_valid():
            report_request = form.save(commit=False)
            report_request.user = request.user
            report_request.save()
            process_report_request.delay(report_request.id)
            return redirect("reports:detail", request_id=report_request.id)
    else:
        form = ReportRequestForm()
    return render(request, "reports/create.html", {"form": form})


@login_required
def detail(request, request_id):
    report_request = get_object_or_404(
        ReportRequest, pk=request_id, user=request.user
    )
    return render(
        request,
        "reports/detail.html",
        {"report_request": report_request},
    )


@login_required
def download(request, request_id):
    report = get_object_or_404(
        GeneratedReport,
        request_id=request_id,
        request__user=request.user,
    )
    try:
        file_handle = open(report.file.path, "rb")
    except FileNotFoundError:
        raise Http404("File not found on disk")
    return FileResponse(
        file_handle,
        as_attachment=True,
        filename=report.filename,
    )
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from django.contrib.auth.decorators import login_required`</span> |<span dir='rtl'> • «دکوراتور <span dir='ltr'>`@login_required`</span>». </span>|
| <span dir='ltr'>`from django.http import FileResponse, Http404`</span> |<span dir='rtl'> • **`FileResponse`** = «پاسخ استریم فایل». برای دانلود. <br> • <span dir='ltr'>`Http404`</span> = «استثنای ۴۰۴». </span>|
| <span dir='ltr'>`from django.shortcuts import get_object_or_404, redirect, render`</span> |<span dir='rtl'> • <span dir='ltr'>`get_object_or_404`</span>, <span dir='ltr'>`redirect`</span>, <span dir='ltr'>`render`</span>. </span>|
| <span dir='ltr'>`from .forms import ReportRequestForm`</span> |<span dir='rtl'> • «فرم». </span>|
| <span dir='ltr'>`from .models import GeneratedReport, ReportRequest`</span> |<span dir='rtl'> • «دو مدل». </span>|
| <span dir='ltr'>`from .tasks import process_report_request`</span> |<span dir='rtl'> • «تسک». </span>|
| <span dir='ltr'>**`dashboard`**</span> |<span dir='rtl'> • «ویو داشبورد». </span>|
| <span dir='ltr'>`requests = ReportRequest.objects.filter(user=request.user).select_related("report")`</span> |<span dir='rtl'> • «درخواست‌های این کاربر». <span dir='ltr'>`select_related("report")`</span> = «<span dir='ltr'>`JOIN`</span> برای `OneToOne`». بهینه‌سازی. </span>|
| <span dir='ltr'>`return render(request, "reports/dashboard.html", {"requests": requests})`</span> |<span dir='rtl'> • «نمایش قالب». </span>|
| <span dir='ltr'>**`create`**</span> |<span dir='rtl'> • «ویو ساخت». </span>|
| <span dir='ltr'>`if request.method == "POST":`</span> |<span dir='rtl'> • «اگه فرم فرستاده». </span>|
| <span dir='ltr'>`form = ReportRequestForm(request.POST)`</span> |<span dir='rtl'> • «فرم از داده‌ها». </span>|
| <span dir='ltr'>`if form.is_valid():`</span> |<span dir='rtl'> • «اگه معتبر». </span>|
| <span dir='ltr'>`report_request = form.save(commit=False)`</span> |<span dir='rtl'> • «ذخیره نکن، شیء بساز». `commit=False` = «بدون ذخیره». </span>|
| <span dir='ltr'>`report_request.user = request.user`</span> |<span dir='rtl'> • «کاربر رو تنظیم کن». چون توی فرم نبود. </span>|
| <span dir='ltr'>`report_request.save()`</span> |<span dir='rtl'> • «حالا ذخیره». </span>|
| <span dir='ltr'>`process_report_request.delay(report_request.id)`</span> |<span dir='rtl'> • **«تسک رو به صف بفرست»**. <span dir='ltr'>`.delay()`</span> = «بفرست و برگرد». </span>|
| <span dir='ltr'>`return redirect("reports:detail", request_id=report_request.id)`</span> |<span dir='rtl'> • «برو به صفحه‌ی جزئیات». </span>|
| <span dir='ltr'>`else: form = ReportRequestForm()`</span> |<span dir='rtl'> • «`GET`: فرم خالی». </span>|
| <span dir='ltr'>`return render(request, "reports/create.html", {"form": form})`</span> |<span dir='rtl'> • «نمایش قالب». </span>|
| <span dir='ltr'>**`detail`**</span> |<span dir='rtl'> • «ویو جزئیات». </span>|
| <span dir='ltr'>`report_request = get_object_or_404(ReportRequest, pk=request_id, user=request.user)`</span> |<span dir='rtl'> • «درخواست رو بگیر، فقط اگه مال کاربر باشه». </span>|
| <span dir='ltr'>`return render(...)`</span> |<span dir='rtl'> • «نمایش». </span>|
| <span dir='ltr'>**`download`**</span> |<span dir='rtl'> • «ویو دانلود». </span>|
| <span dir='ltr'>`report = get_object_or_404(GeneratedReport, request_id=request_id, request__user=request.user)`</span> |<span dir='rtl'> • «گزارش رو بگیر، فقط اگه مال کاربر باشه». `request__user` = «از `request` به `user`». </span>|
| <span dir='ltr'>`try: file_handle = open(report.file.path, "rb") except FileNotFoundError: raise Http404(...)`</span> |<span dir='rtl'> • «فایل رو باز کن. اگه نبود، ۴۰۴». </span>|
| <span dir='ltr'>`return FileResponse(file_handle, as_attachment=True, filename=report.filename)`</span> |<span dir='rtl'> • **«پاسخ دانلود»**. `as_attachment=True` = «دانلود به‌جای نمایش». `filename` = «اسم فایل». </span>|

</div>

<div align='right' dir='rtl'>

> 🔍 **مفهوم: `FileResponse`**
>
> <span dir='rtl'>**<span dir='ltr'>`FileResponse`</span>** = «پاسخ استریم فایل». `Django` فایل رو تیکه‌تیکه می‌فرسته (به‌جای خوندن کل توی حافظه). برای فایل‌های بزرگ عالیه.</span> <br>
>
> <span dir='rtl'>**<span dir='ltr'>`as_attachment=True`</span>** = «به‌عنوان پیوست». یعنی مرورگر دانلود می‌کنه (نه نمایش).</span> <br>
>
> <span dir='rtl'>**<span dir='ltr'>`filename=...`</span>** = «اسم فایلی که کاربر می‌بینه».</span> <br>

</div>

---

### 🔹 فایل ۲۱: `reports/api.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** **API endpoint برای `polling`**. مرورگر هر ۲ ثانیه این رو صدا می‌زنه تا وضعیت گزارش رو ببینه.</span> <br>

</div>

```python
"""JSON API for polling report status."""

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_GET

from .models import ReportRequest
from .services import progress


@login_required
@require_GET
def api_status(request, request_id: int):
    report_request = get_object_or_404(
        ReportRequest, pk=request_id, user=request.user
    )

    download_url = None
    if report_request.status == ReportRequest.Status.READY:
        download_url = f"/requests/{report_request.id}/download/"

    return JsonResponse(
        {
            "status": report_request.status,
            "progress": progress.get(report_request.id),
            "download_url": download_url,
            "error": report_request.error if report_request.status == "failed" else None,
        }
    )
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from django.contrib.auth.decorators import login_required`</span> |<span dir='rtl'> • «دکوراتور». </span>|
| <span dir='ltr'>`from django.http import JsonResponse`</span> |<span dir='rtl'> • «پاسخ `JSON`». </span>|
| <span dir='ltr'>`from django.shortcuts import get_object_or_404`</span> |<span dir='rtl'> • «گرفتن یا ۴۰۴». </span>|
| <span dir='ltr'>`from django.views.decorators.http import require_GET`</span> |<span dir='rtl'> • «دکوراتور `require_GET`». </span>|
| <span dir='ltr'>`from .models import ReportRequest`</span> |<span dir='rtl'> • «مدل». </span>|
| <span dir='ltr'>`from .services import progress`</span> |<span dir='rtl'> • «سرویس پیشرفت `Redis`». </span>|
| <span dir='ltr'>`@login_required @require_GET`</span> |<span dir='rtl'> • «فقط کاربر لاگین‌کرده» + «فقط `GET`». </span>|
| <span dir='ltr'>`def api_status(request, request_id: int):`</span> |<span dir='rtl'> • «تابع ویو». </span>|
| <span dir='ltr'>`report_request = get_object_or_404(ReportRequest, pk=request_id, user=request.user)`</span> |<span dir='rtl'> • «درخواست رو بگیر». </span>|
| <span dir='ltr'>`download_url = None`</span> |<span dir='rtl'> • «پیش‌فرض: لینک نداره». </span>|
| <span dir='ltr'>`if report_request.status == ReportRequest.Status.READY:`</span> |<span dir='rtl'> • «اگه `ready` بود...». </span>|
| <span dir='ltr'>`download_url = f"/requests/{report_request.id}/download/"`</span> |<span dir='rtl'> • «...لینک دانلود». </span>|
| <span dir='ltr'>`return JsonResponse({...})`</span> |<span dir='rtl'> • «پاسخ `JSON`». <span dir='ltr'>`progress.get()`</span> = «آمار از `Redis Hash`». <span dir='ltr'>`error`</span> = «اگه `failed` بود، متن خطا». </span>|

</div>

---

### 🔹 فایل ۲۲: `reports/urls.py`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** نقشه‌ی `URL`های اپ `reports` با **<span dir='ltr'>`namespace`</span> <span dir='ltr'>`reports`</span>**.</span> <br>

</div>

```python
from django.urls import path

from . import api, views

app_name = "reports"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("requests/create/", views.create, name="create"),
    path("requests/<int:request_id>/", views.detail, name="detail"),
    path("requests/<int:request_id>/download/", views.download, name="download"),
    path("api/requests/<int:request_id>/status/", api.api_status, name="api_status"),
]
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from django.urls import path`</span> |<span dir='rtl'> • «تابع `path`». </span>|
| <span dir='ltr'>`from . import api, views`</span> |<span dir='rtl'> • «ماژول‌ها». </span>|
| <span dir='ltr'>`app_name = "reports"`</span> |<span dir='rtl'> • **«`namespace`»**. برای <span dir='ltr'>`{% url 'reports:dashboard' %}`</span>. </span>|
| <span dir='ltr'>`path("", views.dashboard, name="dashboard")`</span> |<span dir='rtl'> • «<span dir='ltr'>`/`</span> ← داشبورد». </span>|
| <span dir='ltr'>`path("requests/create/", views.create, name="create")`</span> |<span dir='rtl'> • «<span dir='ltr'>`/requests/create/`</span> ← فرم». </span>|
| <span dir='ltr'>`path("requests/<int:request_id>/", views.detail, name="detail")`</span> |<span dir='rtl'> • «<span dir='ltr'>`/requests/<id>/`</span> ← جزئیات». </span>|
| <span dir='ltr'>`path("requests/<int:request_id>/download/", views.download, name="download")`</span> |<span dir='rtl'> • «<span dir='ltr'>`/requests/<id>/download/`</span> ← دانلود». </span>|
| <span dir='ltr'>`path("api/requests/<int:request_id>/status/", api.api_status, name="api_status")`</span> |<span dir='rtl'> • «<span dir='ltr'>`/api/requests/<id>/status/`</span> ← API وضعیت». </span>|

</div>

---

### 🔹 فایل ۲۳: `reports/templates/reports/base.html`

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
  <title>{% block title %}Reports{% endblock %}</title>
  <link rel="stylesheet" href="{% static 'reports/reports.css' %}">
</head>
<body>
  <header class="topbar">
    <a href="{% url 'reports:dashboard' %}" class="brand">Reports</a>
    <nav>
      {% if user.is_authenticated %}
        <a href="{% url 'reports:create' %}">New report</a>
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
  <footer class="footer"><small>Lesson 21 — Report Generation</small></footer>
</body>
</html>
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`{% load static %}`</span> |<span dir='rtl'> • «کتابخونه‌ی `static`». </span>|
| <span dir='ltr'>`<!doctype html>`</span> |<span dir='rtl'> • «`HTML5`». </span>|
| <span dir='ltr'>`<html lang="en">`</span> |<span dir='rtl'> • «ریشه سند». </span>|
| <span dir='ltr'>`<meta charset="utf-8">`</span> |<span dir='rtl'> • «`UTF-8`». </span>|
| <span dir='ltr'>`<title>{% block title %}...{% endblock %}</title>`</span> |<span dir='rtl'> • «عنوان». `block` = «قابل جایگزینی». </span>|
| <span dir='ltr'>`{% static 'reports/reports.css' %}`</span> |<span dir='rtl'> • «مسیر `CSS`». </span>|
| <span dir='ltr'>`{% url 'reports:dashboard' %}`</span> |<span dir='rtl'> • «`URL` معکوس». </span>|
| <span dir='ltr'>`{% if user.is_authenticated %}`</span> |<span dir='rtl'> • «اگه لاگین کرده». </span>|
| <span dir='ltr'>`<a href="{% url 'reports:create' %}">New report</a>`</span> |<span dir='rtl'> • «لینک ساخت». </span>|
| <span dir='ltr'>`<form method="post" action="{% url 'logout' %}">`</span> |<span dir='rtl'> • «فرم `logout`». </span>|
| <span dir='ltr'>`{% csrf_token %}`</span> |<span dir='rtl'> • «توکن `CSRF`». </span>|
| <span dir='ltr'>`{% block content %}{% endblock %}`</span> |<span dir='rtl'> • «بلوک محتوا». </span>|

</div>

---

### 🔹 فایل ۲۴: `reports/templates/reports/dashboard.html`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** نمایش لیست درخواست‌های کاربر.</span> <br>

</div>

```html
{% extends "reports/base.html" %}
{% block title %}My Reports{% endblock %}
{% block content %}
<h1>My Reports</h1>
<p><a href="{% url 'reports:create' %}" class="btn">+ New report</a></p>

{% if requests %}
<table class="table">
  <thead>
    <tr><th>Type</th><th>Format</th><th>Range</th><th>Status</th><th>Created</th><th></th></tr>
  </thead>
  <tbody>
    {% for r in requests %}
    <tr>
      <td>{{ r.get_report_type_display }}</td>
      <td>{{ r.get_format_display }}</td>
      <td>{{ r.date_from }} → {{ r.date_to }}</td>
      <td><span class="badge badge-{{ r.status }}">{{ r.status }}</span></td>
      <td>{{ r.created_at|date:"Y-m-d H:i" }}</td>
      <td><a href="{% url 'reports:detail' r.id %}" class="btn">View</a></td>
    </tr>
    {% endfor %}
  </tbody>
</table>
{% else %}
<p class="empty">No reports yet. Create your first one!</p>
{% endif %}
{% endblock %}
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`{% extends "reports/base.html" %}`</span> |<span dir='rtl'> • «ارث‌بری». </span>|
| <span dir='ltr'>`{% block content %}`</span> |<span dir='rtl'> • «شروع بلوک». </span>|
| <span dir='ltr'>`{% for r in requests %}`</span> |<span dir='rtl'> • «حلقه». </span>|
| <span dir='ltr'>`{{ r.get_report_type_display }}`</span> |<span dir='rtl'> • **«برچسب نمایش enum»**. <span dir='ltr'>`Django`</span> خودش `get_<field>_display` رو می‌سازه. مثلاً `get_report_type_display` = <span dir='ltr'>`"Sales"`</span> (برچسب <span dir='ltr'>`"sales"`</span>). </span>|
| <span dir='ltr'>`{{ r.get_format_display }}`</span> |<span dir='rtl'> • «برچسب فرمت». </span>|
| <span dir='ltr'>`{{ r.date_from }} → {{ r.date_to }}`</span> |<span dir='rtl'> • «بازه‌ی زمانی». <span dir='ltr'>`→`</span> = فلش. </span>|
| <span dir='ltr'>`<span class="badge badge-{{ r.status }}">{{ r.status }}</span>`</span> |<span dir='rtl'> • «`badge` با کلاس پویا». </span>|
| <span dir='ltr'>`{{ r.created_at\|date:"Y-m-d H:i" }}`</span> |<span dir='rtl'> • **«فرمت زمان»**. <span dir='ltr'>`\|date`</span> = فیلتر `Django`. </span>|
| <span dir='ltr'>`<a href="{% url 'reports:detail' r.id %}" class="btn">View</a>`</span> |<span dir='rtl'> • «لینک جزئیات». </span>|
| <span dir='ltr'>`{% else %}<p class="empty">No reports yet...</p>{% endif %}`</span> |<span dir='rtl'> • «اگه خالی بود». </span>|

</div>

---

### 🔹 فایل ۲۵: `reports/templates/reports/create.html`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** فرم ساخت درخواست.</span> <br>

</div>

```html
{% extends "reports/base.html" %}
{% block title %}New Report{% endblock %}
{% block content %}
<h1>Create a Report</h1>
<form method="post" class="form">
  {% csrf_token %}
  {{ form.as_p }}
  <button type="submit" class="btn">Generate</button>
</form>
{% endblock %}
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`{% csrf_token %}`</span> |<span dir='rtl'> • «توکن `CSRF`». </span>|
| <span dir='ltr'>`{{ form.as_p }}`</span> |<span dir='rtl'> • **«فرم با پاراگراف»**. `Django` خودش فیلدها رو می‌سازه. </span>|
| <span dir='ltr'>`<button type="submit" class="btn">Generate</button>`</span> |<span dir='rtl'> • «دکمه». </span>|

</div>

---

### 🔹 فایل ۲۶: `reports/templates/reports/detail.html`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** **صفحه‌ی جزئیات + نوار پیشرفت + `polling` + دانلود**. مهم‌ترین صفحه‌ی پروژه.</span> <br>

</div>

```html
{% extends "reports/base.html" %}
{% block title %}Report #{{ report_request.id }}{% endblock %}
{% block content %}
<h1>Report #{{ report_request.id }}</h1>
<p class="muted">
  {{ report_request.get_report_type_display }} · {{ report_request.get_format_display }} · {{ report_request.date_from }} → {{ report_request.date_to }}
</p>

<p id="status-badge"><span class="badge badge-{{ report_request.status }}">{{ report_request.status }}</span></p>

<div id="progress-block" class="progress-block" {% if report_request.status != "processing" %}style="display:none"{% endif %}>
  <p id="progress-text">Starting...</p>
  <div class="progress-bar"><div class="progress-fill" id="progress-fill"></div></div>
</div>

<div id="result-block" {% if report_request.status != "ready" %}style="display:none"{% endif %}>
  <p>✅ Your report is ready!</p>
  <a id="download-link" href="{% url 'reports:download' report_request.id %}" class="btn">Download</a>
</div>

<div id="error-block" {% if report_request.status != "failed" %}style="display:none"{% endif %}>
  <p>❌ Report generation failed.</p>
  <p id="error-text" class="muted"></p>
</div>

<script>
  const requestId = {{ report_request.id }};

  function updateUI(data) {
    const statusBadge = document.getElementById("status-badge");
    statusBadge.innerHTML = '<span class="badge badge-' + data.status + '">' + data.status + '</span>';

    const progressBlock = document.getElementById("progress-block");
    const resultBlock = document.getElementById("result-block");
    const errorBlock = document.getElementById("error-block");

    if (data.status === "ready") {
      progressBlock.style.display = "none";
      resultBlock.style.display = "block";
      errorBlock.style.display = "none";
      if (data.download_url) {
        document.getElementById("download-link").href = data.download_url;
      }
      return true;
    }

    if (data.status === "failed") {
      progressBlock.style.display = "none";
      resultBlock.style.display = "none";
      errorBlock.style.display = "block";
      if (data.error) {
        document.getElementById("error-text").textContent = data.error;
      }
      return true;
    }

    progressBlock.style.display = "block";
    resultBlock.style.display = "none";
    errorBlock.style.display = "none";

    if (data.progress && data.progress.percent) {
      const percent = parseInt(data.progress.percent);
      document.getElementById("progress-fill").style.width = percent + "%";
      document.getElementById("progress-text").textContent =
        percent + "% — " + (data.progress.message || "");
    }
    return false;
  }

  async function poll() {
    try {
      const res = await fetch("/api/requests/" + requestId + "/status/");
      const data = await res.json();
      if (updateUI(data)) return;
    } catch (e) {
      console.error(e);
    }
    setTimeout(poll, 2000);
  }

  poll();
</script>
{% endblock %}
```

<div align='center' dir='rtl'>

| بخش | تشریح |
|-----|-------|
| <span dir='ltr'>`{{ report_request.get_report_type_display }}`</span> |<span dir='rtl'> • «برچسب نوع گزارش». </span>|
| <span dir='ltr'>`<div id="progress-block" ... {% if report_request.status != "processing" %}style="display:none"{% endif %}>`</span> |<span dir='rtl'> • **«بخش پیشرفت»**. اگه <span dir='ltr'>`status`</span> <span dir='ltr'>`processing`</span> نبود، مخفی. </span>|
| <span dir='ltr'>`<div class="progress-bar"><div class="progress-fill" id="progress-fill"></div></div>`</span> |<span dir='rtl'> • «نوار پیشرفت». </span>|
| <span dir='ltr'>`<div id="result-block" ...>`</span> |<span dir='rtl'> • «بخش نتیجه». اگه `ready` نبود، مخفی. </span>|
| <span dir='ltr'>`<div id="error-block" ...>`</span> |<span dir='rtl'> • «بخش خطا». </span>|
| <span dir='ltr'>`const requestId = {{ report_request.id }};`</span> |<span dir='rtl'> • «شناسه‌ی درخواست توی `JS`». </span>|
| <span dir='ltr'>`function updateUI(data) { ... }`</span> |<span dir='rtl'> • «تابع <span dir='ltr'>`updateUI`</span>». UI رو بر اساس `data` آپدیت می‌کنه. </span>|
| <span dir='ltr'>`if (data.status === "ready") { ... return true; }`</span> |<span dir='rtl'> • «اگه `ready`، نتیجه رو نشون بده». `return true` = «تمام شد». </span>|
| <span dir='ltr'>`if (data.status === "failed") { ... return true; }`</span> |<span dir='rtl'> • «اگه `failed`، خطا نشون بده». </span>|
| <span dir='ltr'>`progressBlock.style.display = "block"`</span> |<span dir='rtl'> • «نمایش بخش پیشرفت». </span>|
| <span dir='ltr'>`if (data.progress && data.progress.percent)`</span> |<span dir='rtl'> • «اگه درصد داشت...». </span>|
| <span dir='ltr'>`const percent = parseInt(data.progress.percent)`</span> |<span dir='rtl'> • «به عدد صحیح». </span>|
| <span dir='ltr'>`document.getElementById("progress-fill").style.width = percent + "%"`</span> |<span dir='rtl'> • **«تنظیم عرض نوار»**. </span>|
| <span dir='ltr'>`document.getElementById("progress-text").textContent = ...`</span> |<span dir='rtl'> • «متن پیشرفت». </span>|
| <span dir='ltr'>`async function poll() { ... }`</span> |<span dir='rtl'> • **«تابع `polling`»**. هر ۲ ثانیه صدا زده می‌شه. </span>|
| <span dir='ltr'>`const res = await fetch("/api/requests/" + requestId + "/status/")`</span> |<span dir='rtl'> • «`GET` به API وضعیت». </span>|
| <span dir='ltr'>`const data = await res.json()`</span> |<span dir='rtl'> • «پاسخ `JSON`». </span>|
| <span dir='ltr'>`if (updateUI(data)) return;`</span> |<span dir='rtl'> • «اگه تموم شد، `return`». </span>|
| <span dir='ltr'>`setTimeout(poll, 2000)`</span> |<span dir='rtl'> • **«۲ ثانیه صبر، دوباره `poll`»**. </span>|
| <span dir='ltr'>`poll();`</span> |<span dir='rtl'> • «شروع». </span>|

</div>

---

### 🔹 فایل ۲۷: `reports/templates/registration/login.html`

<div align='right' dir='rtl'>

<span dir='rtl'>**🎯 هدف فایل:** قالب لاگین ساده (`Django` خودش فرم رو می‌سازه).</span> <br>

</div>

```html
{% extends "reports/base.html" %}
{% block title %}Log in{% endblock %}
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

### 🔹 فایل ۲۸: `reports/static/reports/reports.css`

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
.badge-pending { background: #fff2cc; color: #8a6100; }
.badge-processing { background: #e0e7ff; color: #3730a3; }
.badge-ready { background: #d4f5d5; color: #146b2c; }
.badge-failed { background: #fbd5d5; color: #7a1f1f; }
.btn { display: inline-block; padding: 6px 12px; border-radius: 6px; background: #1f2330; color: #fff; text-decoration: none; font-size: 0.9rem; border: none; cursor: pointer; }
.btn:hover { background: #363c52; }
.form { background: #fff; padding: 20px; border-radius: 8px; max-width: 560px; box-shadow: 0 1px 3px rgba(0,0,0,0.06); }
.form p { margin: 0 0 12px; }
.form input[type="text"], .form input[type="date"], .form input[type="password"], .form select, .form textarea { width: 100%; padding: 8px 10px; border: 1px solid #ccd2dd; border-radius: 6px; font: inherit; }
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
| <span dir='ltr'>`.container { flex: 1; ... }`</span> |<span dir='rtl'> • «`container` فضای باقی‌مونده رو پر کنه». </span>|
| <span dir='ltr'>`.badge-pending { background: #fff2cc; ... }`</span> |<span dir='rtl'> • «زرد». </span>|
| <span dir='ltr'>`.badge-processing { background: #e0e7ff; ... }`</span> |<span dir='rtl'> • «آبی». </span>|
| <span dir='ltr'>`.badge-ready { background: #d4f5d5; ... }`</span> |<span dir='rtl'> • «سبز». </span>|
| <span dir='ltr'>`.badge-failed { background: #fbd5d5; ... }`</span> |<span dir='rtl'> • «قرمز». </span>|
| <span dir='ltr'>`.progress-bar { ... }`</span> |<span dir='rtl'> • «نوار پیشرفت». </span>|
| <span dir='ltr'>`.progress-fill { width: 0%; transition: width 0.3s ease; }`</span> |<span dir='rtl'> • **«بخش پرشده»**. `transition` = «تغییر نرم». </span>|

</div>

---

## 🚀 بخش ۵: اجرا و تست

<div align='right' dir='rtl'>

### <span dir='rtl'>ترمینال ۱ — راه‌اندازی</span> <br>

</div>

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

<div align='right' dir='rtl'>

### <span dir='rtl'>ترمینال ۲ — Worker (ویندوز: <span dir='ltr'>`--pool=solo`</span>)</span> <br>

</div>

```powershell
celery -A config worker -l info -Q reports,default --pool=solo
```

<div align='right' dir='rtl'>

### <span dir='rtl'>ترمینال ۳ — Beat (اختیاری، برای cleanup)</span> <br>

</div>

```powershell
celery -A config beat -l info
```

<div align='right' dir='rtl'>

### <span dir='rtl'>تست ۱ — گزارش فروش (PDF)</span> <br>
<span dir='rtl'>۱. لاگین کن، برو <span dir='ltr'>`/requests/create/`</span></span> <br>
<span dir='rtl'>۲. انتخاب کن: <span dir='ltr'>`Report type=Sales`</span>, <span dir='ltr'>`Format=PDF`</span>, بازه‌ی پیش‌فرض</span> <br>
<span dir='rtl'>۳. `Generate` بزن</span> <br>
<span dir='rtl'>۴. **انتظار:** صفحه‌ی جزئیات، نوار پیشرفت <span dir='ltr'>`20% → 60% → 90% → 100%`</span></span> <br>
<span dir='rtl'>۵. Worker: <span dir='ltr'>`Task reports.tasks.process_report_request[...] succeeded: 'Report 1 ready: sales_1.pdf'`</span></span> <br>
<span dir='rtl'>۶. دکمه‌ی **Download** ظاهر می‌شه</span> <br>

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'>تست ۲ — گزارش مشتری‌ها (Excel)</span> <br>
<span dir='rtl'>همون روند: <span dir='ltr'>`Customers`</span> + <span dir='ltr'>`Excel`</span>. <span dir='ltr'>Worker</span>: <span dir='ltr'>`Report 2 ready: customers_2.xlsx`</span>.</span> <br>
<span dir='rtl'>دانلود ← `Excel` با ستون‌های: <span dir='ltr'>`Customer`</span>, <span dir='ltr'>`Email`</span>, <span dir='ltr'>`Orders`</span>, <span dir='ltr'>`Total Spent`</span>.</span> <br>

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'> تست ۳ — گزارش موجودی (ZIP)</span> <br>
<span dir='rtl'><span dir='ltr'>`Inventory`</span> + <span dir='ltr'>`PDF + Excel (ZIP)`</span>. <span dir='ltr'>Worker</span>: <span dir='ltr'>`Report 3 ready: inventory_3.zip`</span>.</span> <br>
<span dir='rtl'>دانلود ← `ZIP` با دو فایل <span dir='ltr'>`PDF`</span> + <span dir='ltr'>`Excel`</span>.</span> <br>

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'>تست ۴ — فایل‌ها روی دیسک</span> <br>
<span dir='rtl'><span dir='ltr'>`media/reports/`</span> رو چک کن: <span dir='ltr'>`sales_1.pdf`</span>, <span dir='ltr'>`customers_2.xlsx`</span>, <span dir='ltr'>`inventory_3.zip`</span>.</span> <br>

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'>تست ۵ — ادمین</span> <br>
<span dir='rtl'><span dir='ltr'>`/admin/reports/reportrequest/`</span> ← <span dir='ltr'>`status=ready`</span>, <span dir='ltr'>`finished_at`</span> پر.</span> <br>
<span dir='rtl'><span dir='ltr'>`/admin/reports/generatedreport/`</span> ← ۳ ردیف با `filename`.</span> <br>

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'>تست ۶ — <span dir='ltr'>Cleanup</span> (Beat، اختیاری)</span> <br>
<span dir='rtl'>صبر کن برای تسک ساعتی <span dir='ltr'>`Beat`</span>: <span dir='ltr'>`Scheduler: Sending due task cleanup-old-reports-every-hour`</span>.</span> <br>
<span dir='rtl'>هر گزارش قدیمی‌تر از ۷ روز (`REPORT_CLEANUP_DAYS`) پاک می‌شه.</span> <br>

</div>

---

## ✅ چک‌لیست موفقیت

<div align='right' dir='rtl'>

<span dir='rtl'>• [ ] <span dir='ltr'>`memurai-cli ping`</span> ← `PONG`</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>`python manage.py migrate`</span> بدون خطا</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>`seed_sales --count 200`</span> ← ۲۰۰ سفارش</span> <br>
<span dir='rtl'>• [ ] Worker با <span dir='ltr'>`--pool=solo`</span></span> <br>
<span dir='rtl'>• [ ] تست ۱: <span dir='ltr'>Sales PDF</span> ← دانلود</span> <br>
<span dir='rtl'>• [ ] تست ۲: <span dir='ltr'>Customers Excel</span> ← دانلود</span> <br>
<span dir='rtl'>• [ ] تست ۳: <span dir='ltr'>Inventory ZIP</span> ← دانلود (۲ فایل)</span> <br>
<span dir='rtl'>• [ ] تست ۴: <span dir='ltr'>`media/reports/`</span> پر</span> <br>
<span dir='rtl'>• [ ] تست ۵: <span dir='ltr'>Admin</span>: <span dir='ltr'>`ready`</span> + فایل‌ها</span> <br>
<span dir='rtl'>• [ ] تست ۶: <span dir='ltr'>Beat cleanup</span> (اختیاری)</span> <br>

</div>

---

## ⚠️ نکته‌های مهم

<div align='right' dir='rtl'>

### <span dir='rtl'>۱. ویندوز: Worker با <span dir='ltr'>`--pool=solo`</span></span> <br>
<span dir='rtl'>پیش‌فرض `prefork` روی ویندوز کار نمی‌کنه. <span dir='ltr'>`--pool=solo`</span> اضافه کن.</span> <br>

### <span dir='rtl'>۲. <span dir='ltr'>Django 5.0.x</span> + <span dir='ltr'>Python 3.14</span> = کرش ادمین</span> <br>
<span dir='rtl'><span dir='ltr'>`Django < 5.2.8`</span> روی <span dir='ltr'>`Python 3.14`</span> کرش می‌کنه. ارتقاء بده به <span dir='ltr'>`>=5.2.8`</span>.</span> <br>

### <span dir='rtl'>۳. DB منبع حقیقته، نه Redis</span> <br>
<span dir='rtl'>`unique_together` توی `DB`، تضمین واقعی `Idempotency`ه. `Redis` فقط برای `lock` و `progress`.</span> <br>

### <span dir='rtl'>۴. انتقال اتمیک</span> <br>
<span dir='rtl'><span dir='ltr'>`filter(pk=..., status=PENDING).update(status=PROCESSING)`</span> — فقط یه worker برنده. جلوگیری از `double-processing`.</span> <br>

### <span dir='rtl'>۵. `ContentFile` برای ذخیره‌ی فایل</span> <br>
<span dir='rtl'>`renderer.render` فایل موقت رو روی دیسک می‌سازه. ما `ContentFile` می‌سازیم، فایل موقت رو پاک می‌کنیم، و `FileField.save` یه بار روی دیسک می‌نویسه. **جلوگیری از دو بار نوشتن.**</span> <br>

### <span dir='rtl'>۶. Signal پاک‌سازی فایل</span> <br>
<span dir='rtl'>`post_delete` روی `GeneratedReport` فایل رو از دیسک پاک می‌کنه. **بدون signal، فایل‌ها برای همیشه می‌مونن.**</span> <br>

</div>

---

## 🧠 جمع‌بندی مفاهیم

<div align='right' dir='rtl'>

### <span dir='rtl'>این پروژه چه چیزی به ما یاد داد؟</span> <br>
<span dir='rtl'>۱. **تولید ناهمگام فایل** — کاربر بلاک نمی‌شه.</span> <br>
<span dir='rtl'>۲. **<span dir='ltr'>Progress</span> در <span dir='ltr'>Redis Hash</span>** — <span dir='ltr'>`HSET`</span> + <span dir='ltr'>`HINCRBY`</span>.</span> <br>
<span dir='rtl'>۳. **انتقال اتمیک** — <span dir='ltr'>`filter().update()`</span>.</span> <br>
<span dir='rtl'>۴. **<span dir='ltr'>Distributed Lock</span>** — <span dir='ltr'>`SET NX EX`</span>.</span> <br>
<span dir='rtl'>۵. **<span dir='ltr'>DLQ</span> با <span dir='ltr'>signals</span>** — <span dir='ltr'>`task_failure`</span> ← <span dir='ltr'>`reports:dlq`</span>.</span> <br>
<span dir='rtl'>۶. **<span dir='ltr'>Beat cleanup</span>** — حذف خودکار گزارش‌های قدیمی.</span> <br>
<span dir='rtl'>۷. **<span dir='ltr'>`FileResponse`</span>** — پاسخ استریم دانلود.</span> <br>
<span dir='rtl'>۸. **<span dir='ltr'>`ContentFile`</span>** — فایل در حافظه.</span> <br>
<span dir='rtl'>۹. **<span dir='ltr'>`reportlab`</span>** — <span dir='ltr'>`PDF`</span> خالص پایتون.</span> <br>
<span dir='rtl'>۱۰. **<span dir='ltr'>`openpyxl`</span>** — <span dir='ltr'>`XLSX`</span> با استایل.</span> <br>
<span dir='rtl'>۱۱. **<span dir='ltr'>`zipfile`</span>** — ترکیب فایل‌ها در `ZIP`.</span> <br>
<span dir='rtl'>۱۲. **<span dir='ltr'>`post_delete`</span> <span dir='ltr'>signal</span>** — پاک‌سازی فایل.</span> <br>

</div>

---

## ⚠️ نکته امنیتی

<div align='center' dir='rtl'>

| تنظیم |<span dir='rtl'> فعلی (dev) </span>|<span dir='rtl'> نیاز production </span>|
|-------|-----------|-----------------|
| <span dir='ltr'>`SECRET_KEY`</span> | <span dir='ltr'>Hard-coded</span> |<span dir='rtl'> راز تصادفی در <span dir='ltr'>`.env`</span> </span>|
| <span dir='ltr'>`DEBUG`</span> | <span dir='ltr'>`True`</span> | <span dir='ltr'>`False`</span> |
| <span dir='ltr'>Redis auth</span> |<span dir='rtl'> ندارد </span>|<span dir='rtl'> رمز + <span dir='ltr'>`bind 127.0.0.1`</span> </span>|
| <span dir='ltr'>`MEDIA_ROOT`</span> |<span dir='rtl'> دیسک محلی </span>|<span dir='ltr'> S3 / MinIO </span>|
|<span dir='rtl'> دسترسی گزارش </span>| <span dir='ltr'>`owner`-scoped</span> | <span dir='ltr'>Signed URLs</span> + <span dir='ltr'>audit log</span> |
| <span dir='ltr'>Cleanup</span> |<span dir='rtl'> <span dir='ltr'>Beat</span> ۱ساعت، ۷ روز </span>|<span dir='rtl'> قابل تنظیم per tenant </span>|

</div>

<div align='right' dir='rtl'>

**کجا پوشش می‌دهیم:** درس ۲۸ تا ۳۲ (فصل دیپلوی).

</div>

---

## ⏭ جلسه بعد

<div align='right' dir='rtl'>

<span dir='rtl'>**درس ۲۲ — <span dir='ltr'>Rate Limiting</span> + <span dir='ltr'>Locks</span> + <span dir='ltr'>Ad Serving</span>**</span> <br>
<span dir='rtl'>فایل: `fa/22-rate-limiting-locks-ad-serving/README.md`</span> <br>
<span dir='rtl'>**قبل از جلسه بعد:** پروژه ۲۱ را یک بار دیگر از صفر بساز و کدها را **خودت تایپ کن** (کپی نکن). تکرار، مطالب را عمیق توی ذهنت جا می‌کند.</span> <br>

</div>
