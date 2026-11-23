<div align='right' dir='rtl'>

[🇬🇧 English](/projects/05-idempotent-payment/README.md)

</div>

# پروژه ۰۵ — پرداخت Idempotent (تکرارپذیر امن) با Celery و Redis

## 🎯 هدف این پروژه

یک سیستم پرداخت که **حتی اگر یک تسک چند بار اجرا شود، فقط یک بار پول را از حساب کاربر کم می‌کند**.

این پروژه **مهم‌ترین الگوی بازار کار** برای تسک‌های حیاتی است:

<p dir='rtl'>
• پرداخت و تراکنش مالی <br>
• کم کردن موجودی انبار <br>
• ارسال سفارش به انبار <br>
• ثبت هر عملیاتی که «دوبار انجام شدنش» فاجعه است
</p>

---

## ⚠️ چرا این پروژه حیاتی است؟ (یک داستان واقعی)

تصور کن در یک فروشگاه اینترنتی کار می‌کنی. مشتری سفارش می‌دهد. یک تسک Celery به صف می‌رود تا پول را تأیید کند.

**سه سناریوی کابوس‌وار که می‌تواند رخ دهد:**

<div align='right' dir='rtl'>

<span dir='rtl'>1. **کرش Worker وسط کار (بدون `acks_late`):** Celery قبل از اجرای تسک، پیام را تأیید می‌کند. اگر Worker کرش کند، تسک گم می‌شود. پول کم شده، اما هیچ‌کس نمی‌داند پرداخت تأیید شده یا نه.</span> <br>
<span dir='rtl'>2. **اجرای دوباره (بدون idempotency):** Celery فکر می‌کند تسک شکست خورده و دوباره اجرایش می‌کند. پول **دوبار** از حساب کاربر کم می‌شود.</span> <br>
<span dir='rtl'>3. **همزمانی (race condition):** دو Worker همزمان همان تسک را اجرا می‌کنند. هر دو سعی می‌کنند پول را تأیید کنند. باز پول دوبار کم می‌شود.</span> <br>

</div>

این پروژه هر سه مشکل را حل می‌کند:

<div align='right' dir='rtl'>

<span dir='rtl'>• **`task_acks_late=True`** ← جلوگیری از گم شدن تسک.</span> <br>
<span dir='rtl'>• **<span dir='ltr'>Idempotency Key</span> + `unique=True`** ← جلوگیری از اجرای دوباره.</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`transaction.atomic()`</span> + `get_or_create`** ← جلوگیری از race condition.</span> <br>

</div>

---

## 📚 درسنامه مرتبط

این پروژه همراه درس زیر است. **قبل از شروع، درس را بخوان:**

<div align='right' dir='rtl'>

<span dir='rtl'>• 🇮🇷 [**درس ۵ — Idempotency و task_acks_late**](/fa/05-idempotency-and-acks-late/README.md)</span> <br>

</div>

نسخه انگلیسی:

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>🇬🇧</span> [Lesson 5 — Idempotency and task_acks_late](/en/05-idempotency-and-acks-late/README.md)</span> <br>

</div>

---

## 📁 ساختار پروژه

```
05-idempotent-payment/
├── .venv/
├── requirements.txt
├── manage.py
├── config/
│   ├── __init__.py
│   ├── celery.py
│   ├── settings.py          ← ACKS_LATE, PREFETCH=1, REJECT_ON_LOST
│   └── urls.py
├── orders/
│   ├── models.py            ← Order + PaymentAttempt (idempotency key)
│   ├── tasks.py             ← تسک پرداخت idempotent
│   ├── views.py
│   └── urls.py
└── templates/orders/
    ├── form.html
    └── status.html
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

### ترمینال ۱ — راه‌اندازی

```bash
cd projects/05-idempotent-payment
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

روی ویندوز، pool پیش‌فرض `prefork` سلری **تسک‌ها را دریافت می‌کند ولی هرگز اجرا نمی‌کند**. این یک باگ شناخته‌شده‌ی ویندوز است، نه مشکل کد شما.

<div align='center' dir='rtl'>

| Pool | سیستم‌عامل | رفتار |
|------|-----------|--------|
|<span dir='rtl'> <span dir='ltr'>`prefork`</span> (پیش‌فرض) </span>|<span dir='rtl'> لینوکس / مک </span>|<span dir='rtl'> ✅ بی‌نقص </span>|
| <span dir='ltr'>`prefork`</span> |<span dir='rtl'> **ویندوز** </span>|<span dir='rtl'> ❌ تسک‌ها روی `received` گیر می‌کنند </span>|
| <span dir='ltr'>`solo`</span> |<span dir='rtl'> هر سیستم </span>|<span dir='rtl'> ✅ کار می‌کند (روی لینوکس کندتر) </span>|
| <span dir='ltr'>`solo`</span> |<span dir='rtl'> **ویندوز** </span>|<span dir='rtl'> ✅ **الزامی** </span>|

</div>

---

## 🧪 قدم‌به‌قدم تأیید

### قدم ۱ — Worker تمیز بالا می‌آید

باید ببینی:

```
[tasks]
  . orders.tasks.process_payment
  . orders.tasks.process_payment_without_acks_late_demo
```

---

### قدم ۲ — تست سناریوی عادی (Happy Path)

<div align='right' dir='rtl'>

<span dir='rtl'>1. برو به <span dir='ltr'>`http://127.0.0.1:8000/orders/`</span></span> <br>
<span dir='rtl'>2. مبلغ را وارد کن (مثلاً `99.99`)</span> <br>
<span dir='rtl'>3. **Create Order & Pay** را بزن</span> <br>

</div>

**انتظار:** وضعیت <span dir='ltr'>`PENDING`</span> ← <span dir='ltr'>`STARTED`</span> ← <span dir='ltr'>`SUCCESS`</span> (یا `RETRY` اگر درگاه شبیه‌سازی‌شده خطا داد).

---

### قدم ۳ — تست Idempotency (مهم‌ترین تست این پروژه)

**یک ترمینال سوم باز کن** (غیر از `runserver` و `celery worker`):

```bash
python manage.py shell
```

داخل shell این خطوط را تایپ کن (یا کپی کن):

```python
import uuid
from orders.models import Order
from orders.tasks import process_payment

order = Order.objects.create(order_number=f"TEST-{uuid.uuid4().hex[:6]}", amount=10)

key = str(uuid.uuid4())

r1 = process_payment.delay(order.order_number, key)
r2 = process_payment.delay(order.order_number, key)

print("Task 1:", r1.id)
print("Task 2:", r2.id)
```

**انتظار در ترمینال Worker:**

<div align='right' dir='rtl'>

<span dir='rtl'>**برای تسک اول:**</span> <br>
<span dir='rtl'>&nbsp;&nbsp;• `received`</span> <br>
<span dir='rtl'>&nbsp;&nbsp;• <span dir='ltr'>`[Attempt 1] Processing payment for TEST-...`</span></span> <br>
<span dir='rtl'>&nbsp;&nbsp;• `succeeded` با پیام <span dir='ltr'>`Order TEST-... paid successfully`</span></span> <br>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>**برای تسک دوم (همان key):**</span> <br>
<span dir='rtl'>&nbsp;&nbsp;• `received`</span> <br>
<span dir='rtl'>&nbsp;&nbsp;• ⚠️ **هیچ خط <span dir='ltr'>`[Attempt 1]`</span> چاپ نمی‌شود**</span> <br>
<span dir='rtl'>&nbsp;&nbsp;• `succeeded` **بلافاصله** (در چند میلی‌ثانیه) با پیام <span dir='ltr'>`Order TEST-... already paid - skipping (idempotent)`</span></span> <br>

</div>

**این یعنی چه؟** با اینکه دو تسک با یک `idempotency_key` فرستادیم، فقط یک بار پول کم شد. **تسک دوم تشخیص داد که کار قبلاً انجام شده و بدون هیچ عملیاتی برگشت.**

**نکته‌ی کلیدی برای اطمینان:** سرعت تسک دوم را ببین. حدود **۴-۵ میلی‌ثانیه** طول می‌کشد — نه ۲ ثانیه. این یعنی از <span dir='ltr'>`time.sleep(2)`</span> و منطق پرداخت **رد شده**.

---

## ✅ چک‌لیست موفقیت

<div align='right' dir='rtl'>

<span dir='rtl'>• [ ] `redis-cli ping` مقدار `PONG` برمی‌گرداند</span> <br>
<span dir='rtl'>• [ ] Worker بالا می‌آید و هر دو تسک را کشف می‌کند</span> <br>
<span dir='rtl'>• [ ] تست ۱ (سفارش جدید از فرم): وضعیت <span dir='ltr'>`PENDING`</span> ← <span dir='ltr'>`STARTED`</span> ← <span dir='ltr'>`SUCCESS`</span></span> <br>
<span dir='rtl'>• [ ] تست ۲ (idempotency): تسک دوم **بدون `[Attempt 1]`** و **در چند میلی‌ثانیه** برمی‌گردد</span> <br>
<span dir='rtl'>• [ ] تسک دوم پیام `already paid - skipping` برمی‌گرداند</span> <br>
<span dir='rtl'>• [ ] در <span dir='ltr'>`settings.py`</span>، `CELERY_TASK_ACKS_LATE=True` و `CELERY_WORKER_PREFETCH_MULTIPLIER=1` تنظیم شده</span> <br>
<span dir='rtl'>• [ ] در دیتابیس، برای سفارش تست فقط **یک** رکورد `PaymentAttempt` وجود دارد</span> <br>

</div>

اگر همه تیک خورد ← ✅ **پروژه کار می‌کند**.

---

## 🧠 مفاهیم کلیدی (تکرار برای تثبیت)

<div align='right' dir='rtl'>

<span dir='rtl'>1. **Idempotency یعنی:** اجرای دوباره‌ی یک عملیات، همان نتیجه‌ی اجرای یک‌باره را بدهد. مثل «روی ۱۰۰۰ تنظیم کن» نه «۱۰۰۰ اضافه کن».</span> <br>
<span dir='rtl'>2. **Idempotency Key** یک شناسه‌ی یکتاست که به هر تلاش پرداخت داده می‌شود. اگر دو تلاش با یک key بیایند، فقط یکی اجرا می‌شود.</span> <br>
<span dir='rtl'>3. **`unique=True` روی `idempotency_key`** تضمین دیتابیسی است: حتی اگر دو Worker همزمان تلاش کنند، یکی موفق می‌شود و دیگری با خطا مواجه می‌شود.</span> <br>
<span dir='rtl'>4. **`get_or_create`** یک ابزار atomic است: یا رکورد را پیدا می‌کند، یا می‌سازد — بدون race condition.</span> <br>
<span dir='rtl'>5. **`task_acks_late=True`** پیام را بعد از موفقیت تسک تأیید می‌کند. اگر Worker کرش کند، تسک دوباره تحویل داده می‌شود (گم نمی‌شود).</span> <br>
<span dir='rtl'>6. **`worker_prefetch_multiplier=1`** هر Worker فقط یک تسک در لحظه برمی‌دارد. از پیش‌واکشی چندتایی که ممکن است هنگام کرش گم شوند جلوگیری می‌کند.</span> <br>
<span dir='rtl'>7. **<span dir='ltr'>`transaction.atomic()`</span>** تضمین می‌کند چند عملیات دیتابیس همه‌یا‌هیچ اجرا شوند.</span> <br>
<span dir='rtl'>8. **`CELERY_TASK_REJECT_ON_WORKER_LOST=True`** اگر Worker به‌طور ناگهانی از بین رفت، تسک را به صف برگردان.</span> <br>
<span dir='rtl'>9. **این الگو در بازار کار استاندارد است** — هر سیستم پرداخت واقعی (<span dir='ltr'>Stripe</span>، PayPal، درگاه‌های ایرانی) از همین مکانیزم استفاده می‌کند.</span> <br>
<span dir='rtl'>10. **بدون <span dir='ltr'>idempotency</span>، Celery خطرناک است:** تسک‌های تکراری می‌توانند پول دوبار کم کنند، موجودی دوبار کاهش دهند، و فاجعه بسازند.</span> <br>

</div>

---

## ⚠️ امنیت — این پروژه چه چیزهایی را انجام نمی‌دهد

این پروژه عمداً از مقادیر پیش‌فرض توسعه استفاده می‌کند:

<div align='center' dir='rtl'>

| تنظیم |<span dir='rtl'> فعلی (dev) </span>|<span dir='rtl'> نیاز production </span>|
|-------|-----------|-----------------|
| <span dir='ltr'>`SECRET_KEY`</span> |<span dir='rtl'> پیش‌فرض جنگو </span>|<span dir='rtl'> راز تصادفی در <span dir='ltr'>`.env`</span> </span>|
| <span dir='ltr'>`DEBUG`</span> | <span dir='ltr'>`True`</span> | <span dir='ltr'>`False`</span> |
| <span dir='ltr'>`ALLOWED_HOSTS`</span> |<span dir='rtl'> پیش‌فرض </span>|<span dir='rtl'> دامنه‌ی واقعی </span>|
|<span dir='rtl'> احراز هویت Redis </span>|<span dir='rtl'> ندارد </span>|<span dir='rtl'> رمز + <span dir='ltr'>`bind 127.0.0.1`</span> </span>|
|<span dir='rtl'> درگاه پرداخت </span>|<span dir='rtl'> شبیه‌سازی با <span dir='ltr'>`random.random()`</span> </span>|<span dir='rtl'> درگاه واقعی (Stripe، زرین‌پال، …) </span>|
|<span dir='rtl'> احراز هویت کاربر </span>|<span dir='rtl'> ندارد </span>|<span dir='rtl'> چک کنید کاربر مالک سفارش است </span>|

</div>

**کجا پوشش می‌دهیم:** **درس ۲۸ تا ۳۲ (فصل دیپلوی)**.

**از قبل محافظت شده:** <span dir='ltr'>`.gitignore`</span> ریشه شامل <span dir='ltr'>`.env`</span> است.

---

## 🔴 این پروژه هنوز چه چیزهایی را پوشش نمی‌دهد

<div align='center' dir='rtl'>

| ویژگی | پوشش؟ |
|-------|--------|
|<span dir='rtl'> تسک idempotent پایه </span>| ✅ |
|<span dir='rtl'> `acks_late` و prefetch=1 </span>| ✅ |
|<span dir='rtl'> جلوگیری از race condition </span>| ✅ |
|<span dir='rtl'> Webhook واقعی درگاه پرداخت </span>|<span dir='rtl'> ❌ (خارج از محدوده دوره) </span>|
|<span dir='rtl'> الگوی Saga برای تراکنش‌های چندمرحله‌ای </span>|<span dir='rtl'> ❌ (درس ۶) </span>|
|<span dir='rtl'> تسک‌های زمان‌بندی‌شده </span>|<span dir='rtl'> ❌ (درس ۷) </span>|
|<span dir='rtl'> صف‌های اولویت‌دار </span>|<span dir='rtl'> ❌ (درس ۸) </span>|
|<span dir='rtl'> Dead-Letter Queue </span>|<span dir='rtl'> ❌ (درس ۹) </span>|
|<span dir='rtl'> کش کردن نتیجه با Redis </span>|<span dir='rtl'> ❌ (فصل ۳) </span>|

</div>

---

## ⏭ جلسه بعد

**درس ۶ — <span dir='ltr'>Canvas</span>: <span dir='ltr'>Chain</span>, <span dir='ltr'>Group</span> و <span dir='ltr'>Chord</span> (جریان‌های پیچیده)**

فایل: `fa/06-canvas-chains-groups-chords/README.md`

در درس بعد یاد می‌گیریم چطور چند تسک را **پشت سر هم** (Chain)، **موازی** (Group)، و **با یک callback نهایی** (Chord) ترکیب کنیم — دقیقاً همان چیزی که برای پردازش سفارش‌های چندمرحله‌ای لازم است.
