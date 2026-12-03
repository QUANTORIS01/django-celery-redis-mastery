<div align='right' dir='rtl'>

[🇬🇧 English](/projects/11-redis-vs-rabbitmq/README.md)

</div>

# پروژه ۱۱ — سیستم هشدار زیرساخت با قابلیت سوییچ بروکر

## 🎯 هدف این پروژه

یک سیستم هشدار زیرساخت که هر هشدار را بر اساس شدت به یک صف متفاوت می‌فرستد. سپس با یک **متغیر محیطی** (`BROKER`) بین **Redis** و **RabbitMQ** سوییچ می‌کنیم و عملکرد هر دو را مقایسه می‌کنیم.

---

## 🧠 چرا این پروژه؟

در درس ۱۰ و قبل‌تر، همیشه از Redis به عنوان Broker استفاده کردیم. اما **RabbitMQ** هم یکی از محبوب‌ترین Brokerهاست. در این پروژه:

<div align='right' dir='rtl'>

<span dir='rtl'>• **سه صف** با اولویت متفاوت (<span dir='ltr'>`critical`</span>، <span dir='ltr'>`warning`</span>، <span dir='ltr'>`info`</span>)</span> <br>
<span dir='rtl'>• **دو Broker** قابل سوییچ با یک متغیر</span> <br>
<span dir='rtl'>• **Benchmark** برای اندازه‌گیری سرعت enqueue</span> <br>
<span dir='rtl'>• تجربه‌ی **دوام (Durability)** واقعی</span> <br>

</div>

---

## 📚 درسنامه مرتبط

<div align='right' dir='rtl'>

<span dir='rtl'>• 🇮🇷 [**درس ۱۱ — مقایسه Redis و RabbitMQ**](/fa/11-redis-vs-rabbitmq/README.md)</span> <br>
<span dir='rtl'>• <span dir='ltr'>🇬🇧</span> [Lesson 11 — Redis vs RabbitMQ](/en/11-redis-vs-rabbitmq/README.md)</span> <br>

</div>

---

## 📁 ساختار پروژه

```
11-redis-vs-rabbitmq/
├── .venv/
├── requirements.txt
├── manage.py
├── config/
│   ├── __init__.py
│   ├── celery.py
│   ├── settings.py          ← انتخاب بروکر با BROKER env var
│   └── urls.py
├── alerts/
│   ├── apps.py
│   ├── models.py            ← Alert
│   ├── tasks.py             ← ۳ تسک با صف‌های مختلف
│   ├── views.py
│   └── urls.py
└── templates/alerts/
    └── dashboard.html
```

---

## 🧰 پیش‌نیازها

<div align='right' dir='rtl'>

<span dir='rtl'>• **<span dir='ltr'>Python 3.10+</span>**</span> <br>
<span dir='rtl'>• **Redis** (برای Result Backend و به عنوان Broker پیش‌فرض)</span> <br>
<span dir='rtl'>• **RabbitMQ** (اختیاری، برای مقایسه)</span> <br>

</div>

---

## 🚀 اجرا

### مرحله ۱ — راه‌اندازی

```bash
cd projects/11-redis-vs-rabbitmq
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
```

### مرحله ۲ — اجرا با Redis (پیش‌فرض)

```powershell
python manage.py runserver       # ترمینال ۱

celery -A config worker -Q critical,warning,info --loglevel=info --pool=solo     # ترمینال ۲
```

در ترمینال Worker باید ببینی:

```
transport: redis://:**@localhost:6379/0
Connected to redis://:**@localhost:6379/0
```

### مرحله ۳ — اجرا با RabbitMQ

```powershell
$env:BROKER="rabbitmq"
python manage.py runserver
# ترمینال ۱

$env:BROKER="rabbitmq"
celery -A config worker -Q critical,warning,info --loglevel=info --pool=solo
# ترمینال ۲
```

در ترمینال Worker باید ببینی:

```
transport: amqp://guest:**@localhost:5672//
Connected to amqp://guest:**@127.0.0.1:5672//
```

**نکته:** روی ویندوز، برای پاک کردن متغیر محیطی:
```powershell
Remove-Item Env:BROKER
```

---

## ⚠️ نکته مهم: سازگاری <span dir='ltr'>Celery 5.4</span> با <span dir='ltr'>RabbitMQ 4.4+</span>

اگر از **RabbitMQ 4.3 یا بالاتر** استفاده می‌کنی، ممکنه با این خطا مواجه شی:

```
INTERNAL_ERROR - Feature `transient_nonexcl_queues` is deprecated.
```

**علت:** Celery 5.4 (به‌طور دقیق‌تر `kombu`) برای صف pidbox از صف‌های `transient_nonexcl` استفاده می‌کنه که <span dir='ltr'>RabbitMQ 4.3+</span> به‌طور پیش‌فرض رد می‌کنه.

**راه‌حل موقت:** فایل <span dir='ltr'>`%APPDATA%\RabbitMQ\rabbitmq.conf`</span> رو بساز و این خط رو اضافه کن:

```ini
deprecated_features.permit.transient_nonexcl_queues = true
```

بعد سرویس رو ری‌استارت کن:

```powershell
net stop RabbitMQ
net start RabbitMQ
```

**راه‌حل دائمی:** ارتقا به <span dir='ltr'>Celery 5.7+</span> که `kombu` رو با صف‌های durable سازگار می‌کنه.

---

## 🧪 تست

### تست ۱ — ارسال هشدار از داشبورد

<div align='right' dir='rtl'>

<span dir='rtl'>1. برو به <span dir='ltr'>`http://127.0.0.1:8000/alerts/`</span> <br>
<span dir='rtl'>2. یک هشدار با شدت `Critical` بفرست <br>
<span dir='rtl'>3. در ترمینال Worker ببین: <span dir='ltr'>`[SMS+EMAIL] Delivering alert #...`</span> <br>
<span dir='rtl'>4. یک هشدار `Warning` بفرست ← <span dir='ltr'>`[EMAIL]`</span> <br>
<span dir='rtl'>5. یک هشدار `Info` بفرست ← <span dir='ltr'>`[LOG]`</span> <br>

</div>

### تست ۲ — Benchmark

<div align='right' dir='rtl'>

<span dir='rtl'>1. روی **Run Benchmark** کلیک کن</span> <br>
<span dir='rtl'>2. نتیجه در صفحه نمایش داده می‌شه: <span dir='ltr'>`Sent 20 alerts in X.XXXXs (broker: ...)`</span></span> <br>
<span dir='rtl'>3. در ترمینال Worker باید ۲۰ تسک پشت‌سرهم اجرا بشن</span> <br>

</div>

### تست ۳ — مقایسه‌ی Redis و RabbitMQ

<div align='right' dir='rtl'>

<span dir='rtl'>1. با Redis اجرا کن، Benchmark بزن، زمان رو یادداشت کن</span> <br>
<span dir='rtl'>2. با <span dir='ltr'>`$env:BROKER="rabbitmq"`</span> دوباره اجرا کن، Benchmark بزن، زمان رو یادداشت کن</span> <br>
<span dir='rtl'>3. **مقایسه کن:** Redis معمولاً سریع‌تره (چون in-memory ساده‌ست)، RabbitMQ کمی کندتر ولی قابلیت‌های بیشتری داره</span> <br>

</div>

### تست ۴ — دوام (Durability) با RabbitMQ

**این تست رو حتماً انجام بده — بهترین درس این پروژه‌ست:**

<div align='right' dir='rtl'>

<span dir='rtl'>1. Worker رو خاموش کن (`Ctrl+C`)</span> <br>
<span dir='rtl'>2. از داشبورد ۱۰ هشدار بفرست (با RabbitMQ)</span> <br>
<span dir='rtl'>3. تسک‌ها در صف RabbitMQ می‌مونن (چون Worker نیست)</span> <br>
<span dir='rtl'>4. Worker رو دوباره روشن کن</span> <br>
<span dir='rtl'>5. **ببین:** همه‌ی ۱۰ تسک از صف برداشته می‌شن و اجرا می‌شن — بدون از دست رفتن حتی یکی</span> <br>

</div>

**اگه همین تست رو با Redis انجام بدی:** تسک‌ها هم در صف می‌مونن (چون Redis هم صف داره)، ولی **اگه Redis ری‌استارت بشه یا کرش کنه**، ممکنه داده‌ها از دست برن. RabbitMQ دوام بیشتری داره.

---

## ✅ چک‌لیست موفقیت

<div align='right' dir='rtl'>

<span dir='rtl'>• [ ] <span dir='ltr'>`memurai-cli ping`</span> ← `PONG`</span> <br>
<span dir='rtl'>• [ ] اجرا با Redis: سه صف (<span dir='ltr'>`critical`</span>، <span dir='ltr'>`warning`</span>، <span dir='ltr'>`info`</span>) در Worker دیده می‌شن</span> <br>
<span dir='rtl'>• [ ] هشدار Critical ← کانال `SMS+EMAIL`</span> <br>
<span dir='rtl'>• [ ] هشدار Warning ← کانال `EMAIL`</span> <br>
<span dir='rtl'>• [ ] هشدار Info ← کانال `LOG`</span> <br>
<span dir='rtl'>• [ ] Benchmark با Redis: زمان ثبت می‌شه</span> <br>
<span dir='rtl'>• [ ] RabbitMQ نصب و در حال اجرا</span> <br>
<span dir='rtl'>• [ ] اجرا با RabbitMQ: <span dir='ltr'>`$env:BROKER="rabbitmq"`</span> قبل از اجرای Django و Worker</span> <br>
<span dir='rtl'>• [ ] در Worker با RabbitMQ: <span dir='ltr'>`Connected to amqp://guest:**@127.0.0.1:5672//`</span></span> <br>
<span dir='rtl'>• [ ] Benchmark با RabbitMQ: زمان ثبت می‌شه</span> <br>
<span dir='rtl'>• [ ] **تست دوام:** با Worker خاموش، تسک‌ها در RabbitMQ می‌مونن و بعد از روشن شدن Worker همه اجرا می‌شن</span> <br>

</div>

---

## 🧠 مفاهیم کلیدی

<div align='right' dir='rtl'>

<span dir='rtl'>1. **سوییچ Broker با متغیر محیطی** — `BROKER=redis` یا `BROKER=rabbitmq`</span> <br>
<span dir='rtl'>2. **Result Backend همیشه Redis می‌مونه** — حتی وقتی Broker عوض می‌شه</span> <br>
<span dir='rtl'>3. **Redis سریع‌تره** برای <span dir='ltr'>enqueue</span> (in-memory، ساده)</span> <br>
<span dir='rtl'>4. **RabbitMQ دوام بیشتری داره** — پیام‌ها در صف می‌مونن حتی وقتی Worker خاموشه و RabbitMQ ری‌استارت می‌شه</span> <br>
<span dir='rtl'>5. **RabbitMQ قابلیت‌های پیشرفته‌تری داره** — <span dir='ltr'>routing</span> (exchange)، <span dir='ltr'>dead-letter</span>، <span dir='ltr'>priority queue</span>، <span dir='ltr'>transactions</span></span> <br>
<span dir='rtl'>6. **معماری پروژه** با `CELERY_TASK_QUEUES` و `CELERY_TASK_ROUTES` برای هر دو Broker یکسان کار می‌کنه</span> <br>

</div>

---

## ⚠️ امنیت

<div align='center' dir='rtl'>

| تنظیم |<span dir='rtl'> فعلی (dev) </span>|<span dir='rtl'> نیاز production </span>|
|-------|-----------|-----------------|
| <span dir='ltr'>`SECRET_KEY`</span> |<span dir='rtl'> پیش‌فرض </span>|<span dir='rtl'> راز تصادفی در <span dir='ltr'>`.env`</span> </span>|
| <span dir='ltr'>`DEBUG`</span> | <span dir='ltr'>`True`</span> | <span dir='ltr'>`False`</span> |
| <span dir='ltr'>Redis auth</span> |<span dir='rtl'> ندارد </span>|<span dir='rtl'> رمز + <span dir='ltr'>`bind 127.0.0.1`</span> </span>|
| <span dir='ltr'>RabbitMQ auth</span> | <span dir='ltr'>`guest/guest`</span> |<span dir='rtl'> کاربر اختصاصی + TLS </span>|

</div>

**کجا پوشش می‌دهیم:** درس ۲۸ تا ۳۲ (فصل دیپلوی).

---

## ⏭ جلسه بعد

**درس ۱۲ — کش چیست و چه چیزهایی را کش کنیم؟**

فایل: `fa/12-what-is-caching/README.md`
