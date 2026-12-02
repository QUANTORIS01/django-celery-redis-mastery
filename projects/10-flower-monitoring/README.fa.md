<div align='right' dir='rtl'>

[🇬🇧 English](/projects/10-flower-monitoring/README.md)

</div>

# پروژه ۱۰ — مانیتورینگ تسک‌ها با Flower

## 🎯 هدف این پروژه

یک سیستم مدیریت وظایف ساده که چند نوع تسک دارد (پردازش سفارش، ارسال ایمیل، تولید گزارش). سپس **Flower** را راه‌اندازی می‌کنیم تا همه‌ی صف‌ها، Workerها، و تسک‌ها را به‌صورت **زنده** در یک داشبورد وب ببینیم.

---

## 🧠 چرا Flower؟

تا درس ۹، برای دیدن وضعیت تسک‌ها فقط به **لاگ ترمینال** و **دیتابیس** دسترسی داشتیم. این برای محیط production کافی نیست — تیم فنی باید در یک نگاه ببیند:

<p dir='rtl'>
• چه Workerهایی آنلاین‌اند؟ <br>
• چه صف‌هایی وجود دارند و چقدر شلوغ‌اند؟ <br>
• کدام تسک‌ها در حال اجرا، موفق، یا ناموفق‌اند؟ <br>
• هر تسک چقدر طول کشیده و نتیجه‌اش چه بوده؟

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>**Flower** یک داشبورد وب است که همه‌ی این‌ها را در زمان واقعی نمایش می‌دهد.</span>

</div>

---

## 📚 درسنامه مرتبط

<div align='right' dir='rtl'>

<span dir='rtl'>• 🇮🇷 [**درس ۱۰ — مانیتورینگ با Flower**](/fa/10-flower-monitoring/README.md)</span> <br>
<span dir='rtl'>• <span dir='ltr'>🇬🇧</span> [Lesson 10 — Monitoring with Flower](/en/10-flower-monitoring/README.md)</span> <br>

</div>

---

## 📁 ساختار پروژه

```
10-flower-monitoring/
├── .venv/
├── requirements.txt          ← اضافه شدن flower==2.0.1
├── manage.py
├── config/
│   ├── __init__.py
│   ├── celery.py
│   ├── settings.py          ← صف‌ها: default + reports
│   └── urls.py
├── tasks/
│   ├── apps.py
│   ├── tasks.py             ← ۳ تسک: process_order, send_email, generate_report
│   ├── views.py
│   └── urls.py
└── templates/tasks/
    └── dashboard.html
```

---

## 🧰 پیش‌نیازها

<div align='right' dir='rtl'>

<span dir='rtl'>• **<span dir='ltr'>Python 3.10+</span>**</span> <br>
<span dir='rtl'>• **<span dir='ltr'>Redis running on localhost</span>:6379**</span> <br>

</div>

```bash
memurai-cli ping
# Expect: PONG
```

---

## 🚀 اجرا (پنج ترمینال)

### ترمینال ۱ — راه‌اندازی

```bash
cd projects/10-flower-monitoring
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
```

### ترمینال ۲ — Django

```bash
python manage.py runserver
```

### ترمینال ۳ — Worker صف `default`

```bash
celery -A config worker -Q default --loglevel=info --pool=solo -n worker_default@%h
```

### ترمینال ۴ — Worker صف `reports`

```bash
celery -A config worker -Q reports --loglevel=info --pool=solo -n worker_reports@%h
```

### ترمینال ۵ — Flower

```bash
celery -A config flower --port=5555 --basic_auth=admin:admin123
```

**انتظار:** Flower روی `http://localhost:5555` بالا می‌آید.

---

## 🧪 تست

### ورود به Flower

در مرورگر، آدرس زیر را وارد کن (نام کاربری و رمز در URL):

```text
http://admin:admin123@localhost:5555/
```

> **نکته‌ی مهم:** اگر فقط <span dir='ltr'>`http://localhost:5555/`</span> را بزنی، ممکن است مرورگر پنجره‌ی ورود را نشان ندهد و پیام `Access denied` ببینی. با URL بالا، مرورگر مجبور می‌شود هدر `Authorization` را ارسال کند.

### تست ۱ — مشاهده‌ی Workerها

<div align='right' dir='rtl'>

<span dir='rtl'>1. در Flower، تب **Workers** را باز کن</span> <br>
<span dir='rtl'>2. باید دو Worker ببینی: `worker_default` و `worker_reports` (هر دو با وضعیت `Online`)</span> <br>

</div>

### تست ۲ — مشاهده‌ی صف‌ها

> **نکته:** در Flower 2.x، تب جداگانه‌ای به اسم «Queues» **وجود ندارد**. صف‌ها در تب **Workers**، در جزئیات هر Worker، زیر بخش **Active Queues** دیده می‌شوند.
>
> برای دیدن صف‌ها: تب Workers ← روی نام Worker کلیک کن ← بخش `Active Queues` را ببین.

### تست ۳ — مشاهده‌ی تسک‌های زنده

<div align='right' dir='rtl'>

<span dir='rtl'>1. برو به <span dir='ltr'>`http://127.0.0.1:8000/tasks/`</span></span> <br>
<span dir='rtl'>2. روی **Bulk 10 Orders** کلیک کن</span> <br>
<span dir='rtl'>3. سریع به Flower برگرد و تب **Tasks** را باز کن</span> <br>
<span dir='rtl'>4. باید ۱۰ تسک را ببینی: بعضی `STARTED`، بعضی `SUCCESS`، بعضی `RETRY`</span> <br>

</div>

### تست ۴ — مشاهده‌ی جزئیات یک تسک

<div align='right' dir='rtl'>

<span dir='rtl'>1. در تب **Tasks**، روی یکی از تسک‌ها کلیک کن</span> <br>
<span dir='rtl'>2. جزئیات کامل: <span dir='ltr'>`State`</span>، <span dir='ltr'>`args`</span>، <span dir='ltr'>`Result`</span>، <span dir='ltr'>`Received`</span>، <span dir='ltr'>`Started`</span>، <span dir='ltr'>`Succeeded`</span>، <span dir='ltr'>`Runtime`</span>، <span dir='ltr'>`Worker`</span></span> <br>

</div>

### تست ۵ — `celery inspect` (خط فرمان)

```powershell
celery -A config inspect active
celery -A config inspect stats
celery -A config inspect registered
```

**انتظار:**

<div align='right' dir='rtl'>

<span dir='rtl'>• `inspect active`: تسک‌های در حال اجرا (اگر در لحظه‌ی اجرا بزنی)</span> <br>
<span dir='rtl'>• `inspect stats`: آمار کامل هر Worker</span> <br>
<span dir='rtl'>• `inspect registered`: تسک‌های ثبت‌شده</span> <br>

</div>

### تست ۶ — `celery control shutdown`

```powershell
celery -A config control shutdown
```

**انتظار روی ویندوز:** ممکن است پیام `No nodes replied within time constraint` بگیری. **این طبیعی است** — روی ویندوز با <span dir='ltr'>`solo`</span> pool، پاسخ broadcast به موقع برنمی‌گردد. **ولی دستور رسیده است** — در لاگ Worker می‌بینی:

```
Got shutdown from remote
```

یعنی Workerها خاموش می‌شوند.

---

## ✅ چک‌لیست موفقیت

<div align='right' dir='rtl'>

<span dir='rtl'>• [ ] <span dir='ltr'>`memurai-cli ping`</span> ← `PONG`</span> <br>
<span dir='rtl'>• [ ] پنج ترمینال روشن</span> <br>
<span dir='rtl'>• [ ] Flower روی `http://localhost:5555` بالا می‌آید</span> <br>
<span dir='rtl'>• [ ] با <span dir='ltr'>`http://admin:admin123@localhost:5555/`</span> وارد می‌شود</span> <br>
<span dir='rtl'>• [ ] تب **Workers** هر دو Worker را آنلاین نشان می‌دهد</span> <br>
<span dir='rtl'>• [ ] در جزئیات هر Worker، بخش **Active Queues** صف مربوطه را نشان می‌دهد</span> <br>
<span dir='rtl'>• [ ] کلیک <span dir='ltr'>**Bulk 10 Orders**</span> ← ۱۰ تسک در تب **Tasks** ظاهر می‌شوند</span> <br>
<span dir='rtl'>• [ ] کلیک روی یک تسک ← جزئیات کامل نمایش داده می‌شود</span> <br>
<span dir='rtl'>• [ ] `celery inspect stats` آمار Workerها را برمی‌گرداند</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>`celery control shutdown`</span> Workerها را خاموش می‌کند (حتی اگر پیام `No nodes replied` بدهد)</span> <br>

</div>

---

## 🧠 مفاهیم کلیدی

<div align='right' dir='rtl'>

<span dir='rtl'>1. **Flower** یک داشبورد وب برای مانیتورینگ زنده‌ی Celery است.</span> <br>
<span dir='rtl'>2. **<span dir='ltr'>`--basic_auth`</span>** برای احراز هویت. در production باید رمز قوی و HTTPS داشته باشی.</span> <br>
<span dir='rtl'>3. **در Flower 2.x** تب جداگانه‌ای به اسم «Queues» نیست — صف‌ها در جزئیات Worker دیده می‌شوند.</span> <br>
<span dir='rtl'>4. **`celery inspect`** ابزار خط فرمان برای پرسیدن وضعیت Workerها.</span> <br>
<span dir='rtl'>5. **`celery control`** ابزار خط فرمان برای ارسال دستور به Workerها (<span dir='ltr'>shutdown</span>، <span dir='ltr'>rate_limit</span>، ...).</span> <br>
<span dir='rtl'>6. **روی ویندوز با solo pool**، <span dir='ltr'>`celery control shutdown`</span> ممکن است پیام `No nodes replied within time constraint` بدهد، ولی دستور می‌رسد.</span> <br>

</div>

---

## ⚠️ امنیت

<div align='center' dir='rtl'>

| تنظیم |<span dir='rtl'> فعلی (dev) </span>|<span dir='rtl'> نیاز production </span>|
|-------|-----------|-----------------|
| <span dir='ltr'>Flower auth</span> | <span dir='ltr'>`admin:admin123`</span> |<span dir='rtl'> رمز قوی + HTTPS </span>|
| <span dir='ltr'>`SECRET_KEY`</span> |<span dir='rtl'> پیش‌فرض </span>|<span dir='rtl'> راز تصادفی در <span dir='ltr'>`.env`</span> </span>|
| <span dir='ltr'>`DEBUG`</span> | <span dir='ltr'>`True`</span> | <span dir='ltr'>`False`</span> |
| <span dir='ltr'>Redis auth</span> |<span dir='rtl'> ندارد </span>|<span dir='rtl'> رمز + <span dir='ltr'>`bind 127.0.0.1`</span> </span>|

</div>

**کجا پوشش می‌دهیم:** درس ۲۸ تا ۳۲ (فصل دیپلوی).

---

## ⏭ جلسه بعد

**درس ۱۱ — مقایسه‌ی Redis و RabbitMQ**

فایل: `fa/11-redis-vs-rabbitmq/README.md`
