<div align='right' dir='rtl'>

[🇬🇧 English](/projects/09-payment-with-dlq/README.md)

</div>

# پروژه ۰۹ — سیستم پرداخت با Dead-Letter Queue

## 🎯 هدف این پروژه

یک سیستم پرداخت که تسک‌های **دائماً شکست‌خورده** را در یک **Dead-Letter Queue (DLQ)** ذخیره می‌کند تا ادمین بتواند آن‌ها را بررسی و **دستی retry** کند.

---

## 🧠 چرا DLQ؟

وقتی یک تسک **دائماً** شکست می‌خورد (نه موقت)، Celery آن را رها می‌کند و نتیجه‌اش `FAILURE` می‌شود. اما در دنیای واقعی، ما نمی‌خواهیم این تسک‌ها **بی‌صدا** ناپدید شوند — باید در جایی ذخیره شوند تا کسی آن‌ها را بررسی کند.

<div align='right' dir='rtl'>

<span dir='rtl'>**DLQ همان «جایی» است.** یک صف/جدول جدا که تسک‌های ناموفق را نگه می‌دارد.</span>

</div>

---

## 📚 درسنامه مرتبط

<div align='right' dir='rtl'>

<span dir='rtl'>• 🇮🇷 [**درس ۰۹ — Dead-Letter Queue و بازیابی خطا**](/fa/09-dead-letter-queue/README.md)</span> <br>
<span dir='rtl'>• <span dir='ltr'>🇬🇧</span> [Lesson 9 — Dead-Letter Queue and Failure Recovery](/en/09-dead-letter-queue/README.md)</span> <br>

</div>

---

## 🧩 دو مفهوم کلیدی

<div align='right' dir='rtl'>

### <span dir='rtl'>۱. `task_failure` Signal</span>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>Celery یک سیستم **Signal** دارد. وقتی هر تسکی شکست می‌خورد، <span dir='ltr'>Signal</span> `task_failure` صدا زده می‌شود. ما به این Signal وصل می‌شویم و تسک ناموفق را در جدول `FailedTask` ذخیره می‌کنیم.</span>

</div>

### ۲. تفکیک خطای دائمی و موقت

<div align='right' dir='rtl'>

<span dir='rtl'>• **خطای موقت (<span dir='ltr'>`ConnectionError`</span>, <span dir='ltr'>`TimeoutError`</span>):** با `autoretry_for` خودکار retry می‌شود.</span> <br>
<span dir='rtl'>• **خطای دائمی (`ValueError`):** retry نمی‌شود و مستقیم به DLQ می‌رود.</span> <br>

</div>

---

## 📁 ساختار

```
09-payment-with-dlq/
├── .venv/
├── requirements.txt
├── manage.py
├── config/
│   ├── __init__.py
│   ├── celery.py
│   ├── settings.py          ← صف‌های payments + dlq
│   └── urls.py
├── payments/
│   ├── apps.py              ← ثبت signal handler
│   ├── models.py            ← Payment + FailedTask
│   ├── tasks.py             ← process_payment + retry_failed_payment + signal
│   ├── views.py
│   └── urls.py
└── templates/payments/
    ├── form.html
    └── dlq_dashboard.html
```

---

## 🧰 پیش‌نیازها

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>**Python 3.10+**</span></span> <br>
<span dir='rtl'>• **<span dir='ltr'>Redis running on localhost</span>:6379**</span> <br>

</div>

```bash
memurai-cli ping
# Expect: PONG
```

---

## 🚀 اجرا (سه ترمینال)

### ترمینال ۱ — راه‌اندازی

```bash
cd projects/09-payment-with-dlq
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

### ترمینال ۲ — Worker صف `payments`

```bash
celery -A config worker -Q payments --loglevel=info --pool=solo
```

### ترمینال ۳ — Worker صف `dlq`

```bash
celery -A config worker -Q dlq --loglevel=info --pool=solo
```

---

## 🧪 سناریوها

### تست ۱ — پرداخت موفق

<div align='right' dir='rtl'>

<span dir='rtl'>1. برو به <span dir='ltr'>`http://127.0.0.1:8000/payments/create/`</span></span> <br>
<span dir='rtl'>2. مبلغ وارد کن، **Create Payment** بزن</span> <br>
<span dir='rtl'>3. **انتظار:** پرداخت `completed` می‌شود</span> <br>

</div>

### تست ۲ — پرداخت ناموفق (دائمی) ← DLQ

چندین پرداخت بساز تا یکی `ValueError` بدهد (۳۰٪ احتمال):

<div align='right' dir='rtl'>

<span dir='rtl'>• **ترمینال ۲:** خطای `ValueError`، بدون retry</span> <br>
<span dir='rtl'>• **داشبورد:** پرداخت `failed`، ردیف جدید در بخش DLQ</span> <br>

</div>

### تست ۳ — پرداخت با خطای موقت

گاهی (۱۰٪) خطای `ConnectionError` رخ می‌دهد:

<div align='right' dir='rtl'>

<span dir='rtl'>• **ترمینال ۲:** `retry: Retry in Xs`، دوباره تلاش می‌کند</span> <br>
<span dir='rtl'>• اگر باز شکست خورد ← DLQ</span> <br>

</div>

### تست ۴ — Retry دستی

<div align='right' dir='rtl'>

<span dir='rtl'>1. روی **Retry** برای یک تسک ناموفق کلیک کن</span> <br>
<span dir='rtl'>2. **ترمینال ۳ (dlq):** `retry_failed_payment` اجرا می‌شود</span> <br>
<span dir='rtl'>3. **ترمینال ۲ (payments):** `process_payment` دوباره اجرا می‌شود</span> <br>
<span dir='rtl'>4. **داشبورد:** ردیف DLQ ناپدید می‌شود</span> <br>

</div>

---

## ✅ چک‌لیست موفقیت

<div align='right' dir='rtl'>

<span dir='rtl'>• [ ] <span dir='ltr'>`memurai-cli ping`</span> ← `PONG`</span> <br>
<span dir='rtl'>• [ ] سه ترمینال روشن (<span dir='ltr'>Django</span> + <span dir='ltr'>worker payments</span> + <span dir='ltr'>worker dlq</span>)</span> <br>
<span dir='rtl'>• [ ] پرداخت موفق ← `completed`</span> <br>
<span dir='rtl'>• [ ] پرداخت با <span dir='ltr'>`ValueError`</span> ← `failed` + ردیف در DLQ</span> <br>
<span dir='rtl'>• [ ] پرداخت با <span dir='ltr'>`ConnectionError`</span> ← `retry` خودکار</span> <br>
<span dir='rtl'>• [ ] کلیک **Retry** در DLQ ← تسک دوباره صف می‌شود</span> <br>
<span dir='rtl'>• [ ] بعد از retry موفق ← ردیف DLQ حذف می‌شود</span> <br>

</div>

---

## 🧠 مفاهیم کلیدی

<div align='right' dir='rtl'>

<span dir='rtl'>1. **`task_failure` signal** — وقتی هر تسکی شکست می‌خورد، Celery این Signal را صدا می‌زند. ما به آن وصل می‌شویم.</span> <br>
<span dir='rtl'>2. **<span dir='ltr'>`@task_failure.connect`</span>** — دکوراتور اتصال یک تابع به Signal.</span> <br>
<span dir='rtl'>3. **`get_or_create`** — جلوگیری از ذخیره‌ی تکراری همان تسک.</span> <br>
<span dir='rtl'>4. **تفکیک خطا** — `autoretry_for=(ConnectionError, TimeoutError)` فقط خطاهای موقت را retry می‌کند.</span> <br>
<span dir='rtl'>5. **`apps.py` <span dir='ltr'>ready()</span>** — جایی که signal handler را import می‌کنیم تا Celery آن را ثبت کند.</span> <br>

</div>

---

## ⚠️ امنیت

<div align='center' dir='rtl'>

| تنظیم | فعلی | production |
|-------|------|------------|
| <span dir='ltr'>`SECRET_KEY`</span> |<span dir='rtl'> پیش‌فرض </span>|<span dir='rtl'> در <span dir='ltr'>`.env`</span> </span>|
| <span dir='ltr'>`DEBUG`</span> | <span dir='ltr'>`True`</span> | <span dir='ltr'>`False`</span> |
| <span dir='ltr'>Redis auth</span> |<span dir='rtl'> ندارد </span>|<span dir='rtl'> رمز + <span dir='ltr'>bind 127.0.0.1</span> </span>|

</div>

**پوشش در فصل دیپلوی.**

---

## ⏭ جلسه بعد

**درس ۱۰ — مانیتورینگ با Flower**

فایل: `fa/10-flower-monitoring/README.md`
