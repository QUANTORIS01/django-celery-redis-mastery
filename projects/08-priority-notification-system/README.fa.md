<div align='right' dir='rtl'>

[🇬🇧 English](/projects/08-priority-notification-system/README.md)

</div>

# پروژه ۰۸ — سیستم اعلان با صف‌های اولویت‌دار

## 🎯 هدف این پروژه

یک سیستم اعلان که سه نوع اعلان را به **سه صف جداگانه** می‌فرستد و به هر صف یک **Worker اختصاصی** می‌دهد. نتیجه: اعلان امنیتی **هرگز** پشت ایمیل‌های تبلیغاتی گیر نمی‌کند.

---

## 🧠 چرا این پروژه؟

تصور کن یک فروشگاه اینترنتی داری. سه نوع اعلان داری:

<div align='right' dir='rtl'>

<span dir='rtl'>• **امنیتی:** «ورود مشکوک به حساب شما»</span> <br>
<span dir='rtl'>• **تراکنشی:** «سفارش شما تأیید شد»</span> <br>
<span dir='rtl'>• **تبلیغاتی:** «تخفیف ویژه آخر هفته»</span> <br>

</div>

اگر همه به **یک صف** برن، اعلان امنیتی باید پشت ۱۰,۰۰۰ ایمیل تبلیغاتی منتظر بماند. **این فاجعه‌ست.**

**راه‌حل:** صف جداگانه برای هر اولویت + Worker اختصاصی برای صف `high`.

---

## 📚 درسنامه مرتبط

<div align='right' dir='rtl'>

<span dir='rtl'>• 🇮🇷 [**درس ۸ — صف‌های اولویت‌دار و مسیریابی تسک**](/fa/08-priority-queues/README.md)</span> <br>
<span dir='rtl'>• <span dir='ltr'>🇬🇧</span> [Lesson 8 — Priority Queues and Task Routing](/en/08-priority-queues/README.md)</span> <br>

</div>

---

## 📁 ساختار پروژه

```
08-priority-notification-system/
├── .venv/
├── requirements.txt
├── manage.py
├── config/
│   ├── __init__.py
│   ├── celery.py
│   ├── settings.py          ← CELERY_TASK_QUEUES + CELERY_TASK_ROUTES
│   └── urls.py
├── notifications/
│   ├── models.py            ← Notification
│   ├── tasks.py             ← ۳ تسک (security, transactional, marketing)
│   ├── views.py
│   └── urls.py
└── templates/notifications/
    └── dashboard.html
```

---

## 🧰 پیش‌نیازها

<div align='right' dir='rtl'>

<span dir='rtl'>• **<span dir='ltr'>Python 3.10+</span>**</span> <br>
<span dir='rtl'>• **<span dir='ltr'>Redis running on localhost</span>:6379**</span> <br>
<span dir='rtl'>• **<span dir='ltr'>Windows</span>:** must use <span dir='ltr'>`--pool=solo`</span> for every Worker.</span> <br>

</div>

```bash
memurai-cli ping
# Expect: PONG
```

---

## 🚀 اجرا (سه ترمینال)

### ترمینال ۱ — راه‌اندازی

```bash
cd projects/08-priority-notification-system
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

### ترمینال ۲ — Worker صف `high` (اختصاصی)

```bash
celery -A config worker -Q high --loglevel=info --pool=solo -n worker_high@%h
```

> اگر <span dir='ltr'>`-n`</span> روی ویندوز خطا داد، حذفش کن.

### ترمینال ۳ — Worker صف <span dir='ltr'>`default,low`</span>

```bash
celery -A config worker -Q default,low --loglevel=info --pool=solo -n worker_low@%h
```

---

## 🧪 تست

### تست ۱ — اعلان امنیتی

<div align='right' dir='rtl'>

<span dir='rtl'>1. برو به <span dir='ltr'>`http://127.0.0.1:8000/notifications/`</span></span> <br>
<span dir='rtl'>2. روی **Send Security Alert** کلیک کن</span> <br>
<span dir='rtl'>3. **ترمینال ۲ (worker_high):** فوراً پردازش می‌شود</span> <br>
<span dir='rtl'>4. **ترمینال ۳ (worker_low):** هیچ اتفاقی نمی‌افتد (چون فقط صف‌های <span dir='ltr'>`default,low`</span> را می‌بیند)</span> <br>

</div>

### تست ۲ — ۵ ایمیل تبلیغاتی

<div align='right' dir='rtl'>

<span dir='rtl'>1. روی **Send 5 Marketing** کلیک کن</span> <br>
<span dir='rtl'>2. **ترمینال ۳ (worker_low):** پنج اعلان یکی‌یکی، هر کدام ۳ ثانیه</span> <br>
<span dir='rtl'>3. **ترمینال ۲ (worker_high):** هیچ اتفاقی</span> <br>

</div>

### 🎯 تست ۳ — دموی اصلی (اولویت)

<div align='right' dir='rtl'>

<span dir='rtl'>1. روی **Send 5 Marketing** کلیک کن (worker_low شروع می‌کند)</span> <br>
<span dir='rtl'>2. **بلافاصله** روی **Send Security Alert** کلیک کن</span> <br>
<span dir='rtl'>3. **نتیجه:**</span> <br>
   <span dir='rtl' style='margin-right:32px'>⁌ worker_low هنوز مشغول marketing #1 است</span> <br>
   <span dir='rtl' style='margin-right:32px'>⁌ worker_high **فوراً** security را پردازش می‌کند</span> <br>
   <span dir='rtl' style='margin-right:32px'>⁌ security **قبل از** پایان marketing‌ها ارسال شد</span> <br>

</div>

**این ثابت می‌کند صف اولویت‌دار کار می‌کند.** ✅

---

## ✅ چک‌لیست موفقیت

<div align='right' dir='rtl'>

<span dir='rtl'>• [ ] <span dir='ltr'>`memurai-cli ping`</span> ← `PONG`</span> <br>
<span dir='rtl'>• [ ] سه ترمینال روشن (<span dir='ltr'>Django</span> + <span dir='ltr'>worker_high</span> + <span dir='ltr'>worker_low</span>)</span> <br>
<span dir='rtl'>• [ ] worker_high فقط `high` را می‌بیند</span> <br>
<span dir='rtl'>• [ ] worker_low فقط `default,low` را می‌بیند</span> <br>
<span dir='rtl'>• [ ] `Send Security Alert` ← فقط در worker_high</span> <br>
<span dir='rtl'>• [ ] `Send 5 Marketing` ← فقط در worker_low</span> <br>
<span dir='rtl'>• [ ] **تست ۳:** security قبل از اتمام marketing ارسال می‌شود</span> <br>

</div>

---

## 🧠 مفاهیم کلیدی

<div align='right' dir='rtl'>

<span dir='rtl'>1. **<span dir='ltr'>`CELERY_TASK_QUEUES`</span>** صف‌ها را تعریف می‌کند.</span> <br>
<span dir='rtl'>2. **<span dir='ltr'>`CELERY_TASK_ROUTES`</span>** می‌گوید هر تسک به کدام صف برود.</span> <br>
<span dir='rtl'>3. **<span dir='ltr'>`worker -Q high`</span>** فقط یک صف را پردازش می‌کند.</span> <br>
<span dir='rtl'>4. **<span dir='ltr'>`worker -Q default,low`</span>** چند صف را با هم پردازش می‌کند.</span> <br>
<span dir='rtl'>5. **<span dir='ltr'>`expires=3600`</span>** در `apply_async` یعنی «اگر تا یک ساعت اجرا نشد، منقضی کن».</span> <br>
<span dir='rtl'>6. **این الگو استاندارد صنعت است** — هر سیستم اعلانی با ترافیک بالا از آن استفاده می‌کند.</span> <br>

</div>

---

## ⚠️ امنیت (dev)

<div align='center' dir='rtl'>

| تنظیم | فعلی | production |
|-------|------|------------|
| <span dir='ltr'>`SECRET_KEY`</span> |<span dir='rtl'> پیش‌فرض </span>|<span dir='rtl'> در <span dir='ltr'>`.env`</span> </span>|
| <span dir='ltr'>`DEBUG`</span> | <span dir='ltr'>`True`</span> | <span dir='ltr'>`False`</span> |
| <span dir='ltr'>Redis auth</span> |<span dir='rtl'> ندارد </span>|<span dir='rtl'> رمز + <span dir='ltr'>bind 127.0.0.1</span> </span>|

</div>

**پوشش در فصل دیپلوی (درس ۲۸–۳۲).**

---

## ⏭ جلسه بعد

**درس ۰۹ — Dead-Letter Queue و بازیابی تسک‌های شکست‌خورده**

فایل: `fa/09-dead-letter-queue/README.md`
