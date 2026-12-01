<div align='right' dir='rtl'>

[🇬🇧 English](/en/09-dead-letter-queue/README.md)

</div>

# درس ۹ — Dead-Letter Queue و بازیابی تسک‌های شکست‌خورده

## 🎯 هدف این درس

در پایان این درس:

<div align='right' dir='rtl'>

<span dir='rtl'>• می‌فهمی **Dead-Letter Queue <span dir='ltr'>(DLQ)</span>** چیست و چرا حیاتی است.</span> <br>
<span dir='rtl'>• تفاوت **خطای موقت** و **خطای دائمی** را کامل درک می‌کنی.</span> <br>
<span dir='rtl'>• با **`task_failure` signal** آشنا می‌شوی.</span> <br>
<span dir='rtl'>• با **<span dir='ltr'>`@task_failure.connect`</span>** و **`apps.py`** آشنا می‌شوی.</span> <br>
<span dir='rtl'>• با **`task_revoke`** (لغو تسک) آشنا می‌شوی.</span> <br>
<span dir='rtl'>• **خط‌به‌خط** کدهای پروژه ۰۹ را کامل می‌فهمی.</span> <br>

</div>

**پیش‌نیاز:** این درس را بعد از درس ۸ بخوان.

---

## 📖 بخش ۱: Dead-Letter Queue چیست؟ (با یک مثال روزمره)

### داستان پستخانه

تصور کن یک پستخانه‌ی بزرگ داری. روزی هزاران نامه می‌رسد. کارمندها نامه‌ها را مرتب می‌کنند:

<div align='right' dir='rtl'>

<span dir='rtl'>• **نامه‌های سالم:** به مقصد می‌روند.</span> <br>
<span dir='rtl'>• **نامه‌های با آدرس ناقص:** نمی‌شود فرستاد.</span> <br>
<span dir='rtl'>• **نامه‌های با تمبر نامعتبر:** نمی‌شود فرستاد.</span> <br>

</div>

حالا تصور کن **نامه‌های مشکل‌دار** را دور می‌ریزی. چه اتفاقی می‌افتد؟ مشتری هرگز نمی‌فهمد نامه‌اش گم شده، پستخانه هم نمی‌داند چقدر نامه‌ی مشکل‌دار داشته، و هیچ‌کس نمی‌تواند آن نامه‌ها را نجات دهد.

**راه‌حل پستخانه‌ی حرفه‌ای:** یک **اتاق مخصوص** برای نامه‌های مشکل‌دار. اسمش را می‌گذارند **Dead-Letter Room** (اتاق نامه‌های مرده). هر نامه‌ای که نتوانست ارسال شود، به این اتاق می‌رود. هر روز، یک کارمند مسئول این اتاق، نامه‌ها را بررسی می‌کند:

<div align='right' dir='rtl'>

<span dir='rtl'>• شاید آدرس را بتواند کامل کند ← دوباره به صف ارسال.</span> <br>
<span dir='rtl'>• شاید تمبر را بتواند عوض کند ← دوباره به صف ارسال.</span> <br>
<span dir='rtl'>• شاید نامه واقعاً دورانداختنی باشد ← امضا می‌کند و دور می‌اندازد.</span> <br>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>**Dead-Letter Queue در Celery دقیقاً همین اتاق است.** هر تسکی که **دائماً شکست بخورد**، به این صف (یا در این پروژه، به یک جدول جداگانه) می‌رود. ادمین می‌تواند بررسی کند و دوباره بفرستد.</span>

</div>

### چرا این مفهوم حیاتی است؟

بدون DLQ، تسکی که شکست می‌خورد فقط یک خطا در لاگ می‌نویسد و **ناپدید می‌شود**. هیچ‌کس نمی‌فهمد چه اتفاقی افتاد، چرا، و چطور باید حلش کرد. با DLQ، هر شکست یک **ردیف قابل بررسی** می‌شود که ادمین می‌تواند ببیند، تحلیل کند، و دوباره بفرستد.

---

## 📖 بخش ۲: خطای موقت و خطای دائمی — تفاوت حیاتی

### دو نوع خطا در دنیای واقعی

**خطای موقت (Transient Error):** قطعی اینترنت، سرور موقتاً در دسترس نیست، درگاه پرداخت کند شده، Timeout. **این خطاها خودبه‌خود برطرف می‌شوند.** اگر چند دقیقه بعد دوباره تلاش کنی، شاید موفق شوی.

**خطای دائمی (Permanent Error):** داده‌ی ورودی نامعتبر، حساب کاربر مسدود است، فایل مورد نظر حذف شده، درگاه پرداخت درخواست را رد کرده. **این خطاها هر چقدر هم retry کنی، باز شکست می‌خورند.**

### چرا باید تفکیک کنیم؟

تصور کن همه‌ی خطاها را retry می‌کنی. یک کاربر با **حساب مسدود** تلاش می‌کند پرداخت کند. درگاه <span dir='ltr'>`ValueError("Account blocked")`</span> برمی‌گرداند. سیستم تو ۵ بار retry می‌کند: ۵ بار به درگاه فشار آوردی، ۵ بار لاگ نوشتی، ۵ بار کاربر منتظر ماند. **همه بیهوده.**

**راه‌حل:** فقط خطاهای **موقت** را retry کن. خطاهای **دائمی** را به DLQ بفرست.

### در Celery چطور تفکیک می‌کنیم؟

```python
@shared_task(
    autoretry_for=(ConnectionError, TimeoutError),
    max_retries=3,
)
def process_payment(self, payment_id):
    ...
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`@shared_task(`</span> |<span dir='rtl'> «دکوراتور تسک را باز کن». دکوراتور یعنی «ابزاری که روی تابع سوار می‌شود و رفتارش را تغییر می‌دهد». </span>|
| <span dir='ltr'>`autoretry_for=(ConnectionError, TimeoutError),`</span> |<span dir='rtl'> **«فقط برای این دو نوع خطا retry کن».** `ConnectionError` (خطای اتصال) و `TimeoutError` (خطای timeout) دو نوع خطای موقت هستند. خطاهای دیگر (مثل `ValueError`) retry نمی‌شوند و مستقیم به DLQ می‌روند. **نکته:** آخرش یک کاما (` ,`) گذاشتیم — وگرنه پایتون فکر می‌کند فقط یک پرانتز است. </span>|
| <span dir='ltr'>`max_retries=3,`</span> |<span dir='rtl'> «حداکثر ۳ بار تلاش کن». بعد از آن، تسک `FAILURE` می‌شود. </span>|
| <span dir='ltr'>`)`</span> |<span dir='rtl'> پایان دکوراتور. </span>|
| <span dir='ltr'>`def process_payment(self, payment_id):`</span> |<span dir='rtl'> «یک تابع به اسم `process_payment` تعریف کن». `self` به خاطر `bind=True` است. `payment_id` ورودی تابع. </span>|

</div>

### چه اتفاقی می‌افتد؟

<div align='right' dir='rtl'>

<span dir='rtl'>• اگر <span dir='ltr'>`ValueError`</span> raise شود ← retry **نمی‌شود** ← مستقیم <span dir='ltr'>`FAILURE`</span> ← <span dir='ltr'>Signal `task_failure`</span> ← <span dir='ltr'>DLQ</span>.</span> <br>
<span dir='rtl'>• اگر <span dir='ltr'>`ConnectionError`</span> raise شود ← retry **می‌شود** ← اگر بعد از ۳ بار هم شکست خورد ← <span dir='ltr'>`FAILURE`</span> ← <span dir='ltr'>Signal `task_failure`</span> ← <span dir='ltr'>DLQ</span>.</span> <br>

</div>

---

## 📖 بخش ۳: `task_failure` Signal چیست؟

<div align='right' dir='rtl'>

### <span dir='rtl'>Signal — سیستم اطلاع‌رسانی Celery</span>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>Celery یک سیستم **Signal** (سیگنال) دارد. Signal یعنی «یک اتفاق افتاد، هر کسی می‌خواهد بداند، بشنود». مثل **آژیر آتش‌نشانی** در یک ساختمان. وقتی آتش‌سوزی می‌شود، آژیر به صدا درمی‌آید. هر کسی که در ساختمان است می‌شنود.</span>

</div>

<p dir='rtl'>
<span dir='ltr'>Celery</span> Signalهای زیادی دارد:
</p>

<div align='center' dir='rtl'>

| Signal | کِی صدا زده می‌شود؟ |
|--------|---------------------|
| <span dir='ltr'>`task_prerun`</span> |<span dir='rtl'> قبل از اجرای هر تسک </span>|
| <span dir='ltr'>`task_postrun`</span> |<span dir='rtl'> بعد از اجرای هر تسک </span>|
| <span dir='ltr'>`task_success`</span> |<span dir='rtl'> وقتی تسک با موفقیت تمام می‌شود </span>|
| <span dir='ltr'>**`task_failure`**</span> |<span dir='rtl'> **وقتی تسک شکست می‌خورد** </span>|
| <span dir='ltr'>`task_retry`</span> |<span dir='rtl'> وقتی تسک در حال retry است </span>|
| <span dir='ltr'>`task_revoked`</span> |<span dir='rtl'> وقتی تسک لغو می‌شود </span>|

</div>

### کِی `task_failure` صدا زده می‌شود؟

فقط وقتی تسک **کاملاً شکست خورده** — یعنی:

<div align='right' dir='rtl'>

<span dir='rtl'>• خطایی رخ داده که در `autoretry_for` نبوده ← بلافاصله.</span> <br>
<span dir='rtl'>• خطایی رخ داده که در `autoretry_for` بوده، ولی `max_retries` تمام شده ← بعد از آخرین retry.</span> <br>

</div>

### چطور به Signal وصل شویم؟

با دکوراتور <span dir='ltr'>`@task_failure.connect`</span>:

```python
from celery.signals import task_failure

@task_failure.connect
def handle_failed_task(sender=None, task_id=None, exception=None, **kwargs):
    ...
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from celery.signals import task_failure`</span> |<span dir='rtl'> «<span dir='ltr'>Signal</span> `task_failure` را از پکیج `celery.signals` بیاور». </span>|
| <span dir='ltr'>`@task_failure.connect`</span> |<span dir='rtl'> **«به <span dir='ltr'>Signal</span> `task_failure` وصل شو».** یعنی «هر وقت <span dir='ltr'>Signal</span> `task_failure` صدا زده شد، تابع زیرش را اجرا کن». </span>|
| <span dir='ltr'>`def handle_failed_task(sender=None, task_id=None, exception=None, **kwargs):`</span> |<span dir='rtl'> «تابع مدیریت تسک شکست‌خورده». پارامترها از Signal می‌آیند: `sender` (شیء تسکی که شکست خورد)، `task_id` (شناسه‌ی تسک)، `exception` (شیء خطا). <span dir='ltr'>`**kwargs`</span> یک تور امنیتی است — اگر Signal پارامتر بیشتری فرستاد، ما کرش نمی‌کنیم. </span>|
| <span dir='ltr'>`...`</span> |<span dir='rtl'> «بدنه‌ی تابع اینجا نوشته می‌شود». </span>|

</div>

---

## 📖 بخش ۴: `apps.py` و <span dir='ltr'>`ready()`</span> — چرا اینجا؟

### مشکل: کجا signal handler را ثبت کنیم؟

<div align='right' dir='rtl'>

<span dir='rtl'><span dir='ltr'>`@task_failure.connect`</span> یک دکوراتور است. وقتی تابع با این دکوراتور تعریف می‌شود، Celery بلافاصله آن را به Signal وصل می‌کند. **اما** — این اتصال فقط وقتی اتفاق می‌افتد که **این فایل import شود**. اگر فایل `tasks.py` هیچ‌وقت import نشود، signal handler هرگز ثبت نمی‌شود.</span>

</div>

### راه‌حل: `apps.py` و <span dir='ltr'>`ready()`</span>

<div align='right' dir='rtl'>

<span dir='rtl'>Django یک متد خاص به نام <span dir='ltr'>`ready()`</span> در `apps.py` دارد. این متد **یک بار**، وقتی Django کاملاً بالا آمد، اجرا می‌شود. اینجا بهترین جا برای ثبت signal handler است.</span>

</div>

```python
from django.apps import AppConfig


class PaymentsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "payments"

    def ready(self):
        from . import tasks  # noqa: F401
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from django.apps import AppConfig`</span> |<span dir='rtl'> «کلاس پایه‌ی تنظیمات اپ را از جنگو بیاور». </span>|
| <span dir='ltr'>`class PaymentsConfig(AppConfig):`</span> |<span dir='rtl'> «یک کلاس تنظیمات برای اپ `payments` تعریف کن». `(AppConfig)` یعنی «از AppConfig ارث می‌برد». </span>|
| <span dir='ltr'>`default_auto_field = "django.db.models.BigAutoField"`</span> |<span dir='rtl'> «نوع پیش‌فرض کلید اصلی جدول‌ها: عدد بزرگ خودکار». استاندارد جنگوی ۳.۲ به بعد. </span>|
| <span dir='ltr'>`name = "payments"`</span> |<span dir='rtl'> «اسم این اپ `payments` است». باید با اسم پوشه یکی باشد. </span>|
| <span dir='ltr'>`def ready(self):`</span> |<span dir='rtl'> **«متدی که جنگو یک بار، بعد از بالا آمدن کامل، صدا می‌زند».** اینجا بهترین جا برای ثبت signal handler است. </span>|
| <span dir='ltr'>`from . import tasks  # noqa: F401`</span> |<span dir='rtl'> **«فایل `tasks.py` را import کن».** همین import باعث می‌شود دکوراتور <span dir='ltr'>`@task_failure.connect`</span> اجرا شود و signal handler ثبت شود. <span dir='ltr'>`# noqa: F401`</span> یک کامنت است که به linter می‌گوید «این import استفاده نشده ولی عمدی است». **بدون این خط، هر تسکی که شکست بخورد ناپدید می‌شود و در DLQ ذخیره نمی‌شود.** </span>|

</div>

**چرا داخل <span dir='ltr'>`ready()`</span> و نه بالای فایل؟** چون اگر بالای فایل بنویسی، ممکن است قبل از اینکه Django آماده شود، `tasks.py` لود شود و خطا بدهد.

---

## 📖 بخش ۵: `task_revoke` — لغو تسک

### کِی تسک را لغو کنیم؟

<div align='right' dir='rtl'>

<span dir='rtl'>`task_revoke` یعنی «این تسک را لغو کن». سه کاربرد دارد:</span>

</div>

**کاربرد ۱:** لغو تسکی که هنوز در صف است. مثلاً کاربر سفارشی ثبت کرد، بعد پشیمان شد. با `revoke`، تسک از صف حذف می‌شود.

**کاربرد ۲:** لغو تسکی که در حال اجراست. با <span dir='ltr'>`revoke(terminate=True)`</span>، Worker متوقفش می‌کند.

**کاربرد ۳:** لغو گروهی با `revoke_by_stamped_header`.

### مثال

```python
from celery.result import AsyncResult

AsyncResult(task_id).revoke()
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from celery.result import AsyncResult`</span> |<span dir='rtl'> «کلاس `AsyncResult` را از `celery.result` بیاور». این کلاس وضعیت یک تسک را نگه می‌دارد و می‌تواند کنترلش کند. </span>|
| <span dir='ltr'>`AsyncResult(task_id).revoke()`</span> |<span dir='rtl'> «یک نمونه با شناسه‌ی تسک بساز، بعد متد <span dir='ltr'>`revoke()`</span> را صدا بزن». اگر تسک در صف باشد، حذف می‌شود. اگر در حال اجرا باشد، اتمامش را صبر می‌کند. </span>|
| <span dir='ltr'>`AsyncResult(task_id).revoke(terminate=True)`</span> |<span dir='rtl'> «لغو و متوقف کن». اگر در حال اجرا باشد، Worker با سیگنال سیستم‌عامل متوقفش می‌کند. </span>|

</div>

<div align='right' dir='rtl'>

### `task_revoked` Signal

</div>

وقتی تسکی لغو می‌شود، <span dir='ltr'>Signal</span> `task_revoked` صدا زده می‌شود:

```python
from celery.signals import task_revoked

@task_revoked.connect
def handle_revoked(sender=None, request=None, **kwargs):
    print(f"Task {request.id} was revoked")
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from celery.signals import task_revoked`</span> |<span dir='rtl'> «<span dir='ltr'>Signal</span> `task_revoked` را بیاور». </span>|
| <span dir='ltr'>`@task_revoked.connect`</span> |<span dir='rtl'> «به <span dir='ltr'>Signal</span> `task_revoked` وصل شو». هر بار تسکی لغو شد، تابع زیرین اجرا می‌شود. </span>|
| <span dir='ltr'>`def handle_revoked(sender=None, request=None, **kwargs):`</span> |<span dir='rtl'> «تابع مدیریت لغو». `request` اطلاعات تسک لغوشده را دارد. </span>|
| <span dir='ltr'>`print(f"Task {request.id} was revoked")`</span> |<span dir='rtl'> «چاپ کن: تسک با شناسه‌ی `request.id` لغو شد». </span>|

</div>

---

## 🧪 بخش ۶: تشریح خط‌به‌خط کدهای پروژه ۰۹

قبل از شروع:

> **این بخش، قلب درس است.** هر خط را با دقت توضیح می‌دهیم.

---

### فایل `requirements.txt` — لیست پکیج‌ها

```text
Django==5.0.6
celery==5.4.0
redis>=6.1.0
packaging==24.2
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`Django==5.0.6`</span> |<span dir='rtl'> «جنگو، دقیقاً نسخه ۵.۰.۶ نصب کن». دو مساوی (`==`) یعنی «این نسخه و نه نسخه‌ی دیگر». </span>|
| <span dir='ltr'>`celery==5.4.0`</span> |<span dir='rtl'> «سلری، دقیقاً نسخه ۵.۴.۰». </span>|
| <span dir='ltr'>`redis>=6.1.0`</span> |<span dir='rtl'> «کلاینت ردیس، حداقل نسخه ۶.۱.۰». علامت <span dir='ltr'>`>=`</span> یعنی «این نسخه یا بالاتر». چرا دقیق نیست؟ چون `kombu` (زیرمجموعه‌ی سلری) گفته «من به ۶.۱.۰ یا بالاتر نیاز دارم». </span>|
| <span dir='ltr'>`packaging==24.2`</span> |<span dir='rtl'> «کتابخانه‌ی کوچکی که سلری برای مقایسه‌ی نسخه‌ها به آن نیاز دارد». </span>|

</div>

---

### فایل `config/celery.py` — مغز سلری

```python
import os
from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

app = Celery("config")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

app.conf.broker_connection_retry_on_startup = True
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`import os`</span> |<span dir='rtl'> «ابزار `os` را بیاور». <span dir='ltr'>`os`</span> = Operating System. کارش دسترسی به متغیرهای محیطی است. </span>|
| <span dir='ltr'>`from celery import Celery`</span> |<span dir='rtl'> «از پکیج `celery`، فقط کلاس `Celery` را بیاور». </span>|
| <span dir='ltr'>`os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")`</span> |<span dir='rtl'> **حیاتی‌ترین خط.** «اگر کسی از قبل نگفته فایل تنظیمات جنگو کجاست، از `config.settings` استفاده کن». چرا؟ چون سلری قبل از جنگو بالا می‌آید و نمی‌داند تنظیمات کجاست. `setdefault` یعنی «اگر تنظیم شده، دست نزن». </span>|
| <span dir='ltr'>`app = Celery("config")`</span> |<span dir='rtl'> «یک نمونه از سلری بساز و اسمش را بگذار `app`». </span>|
| <span dir='ltr'>`app.config_from_object("django.conf:settings", namespace="CELERY")`</span> |<span dir='rtl'> «تنظیماتت را از فایل تنظیمات جنگو بخوان، ولی فقط کلیدهایی که با <span dir='ltr'>`CELERY_`</span> شروع می‌شوند». یعنی `CELERY_BROKER_URL` را می‌بیند، ولی `SECRET_KEY` را نه. </span>|
| <span dir='ltr'>`app.autodiscover_tasks()`</span> |<span dir='rtl'> «خودت برو در همه اپ‌های نصب‌شده، دنبال `tasks.py` بگرد و تسک‌های داخلش را ثبت کن». **بدون این خط، سلری تسک‌ها را نمی‌شناسد.** </span>|
| <span dir='ltr'>`app.conf.broker_connection_retry_on_startup = True`</span> |<span dir='rtl'> «اگر Worker در شروع نتوانست به Redis وصل شود، دوباره تلاش کن». </span>|

</div>

---

### فایل `config/__init__.py` — کلید روشن کردن سلری

```python
from .celery import app as celery_app

__all__ = ("celery_app",)
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from .celery import app as celery_app`</span> |<span dir='rtl'> «از فایل `celery.py` در همین پوشه، شیء `app` را بیاور و اسمش را بگذار `celery_app`». نقطه (`.`) یعنی «همین پوشه». `as` یعنی «با این اسم جدید صدایش کن». </span>|
| <span dir='ltr'>`__all__ = ("celery_app",)`</span> |<span dir='rtl'> «این خط تضمین می‌کند جنگو در همان لحظه‌ی اول بالا آمدن، این فایل را اجرا کند و سلری لود شود». **بدون این خط، سلری هرگز لود نمی‌شود.** </span>|

</div>

---

### فایل `config/settings.py` — تنظیمات سلری و صف‌ها

**تغییر ۱:** <span dir='ltr'>`"payments",`</span> را به `INSTALLED_APPS` اضافه کن.

**تغییر ۲:** در انتهای فایل:

```python
from kombu import Queue

CELERY_BROKER_URL = "redis://localhost:6379/0"
CELERY_RESULT_BACKEND = "redis://localhost:6379/1"
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = "Asia/Tehran"
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True

CELERY_TASK_QUEUES = (
    Queue("payments"),
    Queue("dlq"),
)
CELERY_TASK_DEFAULT_QUEUE = "payments"

CELERY_TASK_ROUTES = {
    "payments.tasks.process_payment": {"queue": "payments"},
    "payments.tasks.retry_failed_payment": {"queue": "dlq"},
}

CELERY_WORKER_PREFETCH_MULTIPLIER = 1
CELERY_TASK_TRACK_STARTED = True
CELERY_RESULT_EXPIRES = 3600
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from kombu import Queue`</span> |<span dir='rtl'> «ابزار `Queue` را از `kombu` بیاور». برای تعریف صف‌ها لازم است. </span>|
| <span dir='ltr'>`CELERY_BROKER_URL = "..."`</span> |<span dir='rtl'> «آدرس صف: ردیس، همین کامپیوتر، پورت ۶۳۷۹، دیتابیس ۰». </span>|
| <span dir='ltr'>`CELERY_RESULT_BACKEND = "..."`</span> |<span dir='rtl'> «آدرس نتیجه: همان ردیس، دیتابیس ۱». جدا از صف. </span>|
| <span dir='ltr'>`CELERY_ACCEPT_CONTENT = ["json"]`</span> |<span dir='rtl'> «فقط JSON قبول کن». امن‌تر از `pickle`. </span>|
| <span dir='ltr'>`CELERY_TASK_SERIALIZER = "json"`</span> |<span dir='rtl'> «تسک‌ها با JSON بسته‌بندی شوند». </span>|
| <span dir='ltr'>`CELERY_RESULT_SERIALIZER = "json"`</span> |<span dir='rtl'> «نتایج با JSON ذخیره شوند». </span>|
| <span dir='ltr'>`CELERY_TIMEZONE = "Asia/Tehran"`</span> |<span dir='rtl'> «منطقه‌ی زمانی: تهران». </span>|
| <span dir='ltr'>`CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True`</span> |<span dir='rtl'> «اگر در شروع به Redis وصل نشدی، دوباره تلاش کن». </span>|
| <span dir='ltr'>**`CELERY_TASK_QUEUES = (`**</span> |<span dir='rtl'> **«لیست صف‌ها».** </span>|
| <span dir='ltr'>`Queue("payments"),`</span> |<span dir='rtl'> «صف `payments` — برای تسک‌های عادی پرداخت». </span>|
| <span dir='ltr'>`Queue("dlq"),`</span> |<span dir='rtl'> **«صف `dlq` — برای تسک‌های DLQ».** </span>|
| <span dir='ltr'>`)`</span> |<span dir='rtl'> پایان لیست. </span>|
| <span dir='ltr'>`CELERY_TASK_DEFAULT_QUEUE = "payments"`</span> |<span dir='rtl'> «اگر تسکی صف مشخص نکرد، به `payments` بفرست». </span>|
| <span dir='ltr'>**`CELERY_TASK_ROUTES = {`**</span> |<span dir='rtl'> **«دفترچه‌ی مسیریابی».** </span>|
| <span dir='ltr'>`"payments.tasks.process_payment": {"queue": "payments"},`</span> |<span dir='rtl'> «تسک `process_payment` ← صف `payments`». </span>|
| <span dir='ltr'>`"payments.tasks.retry_failed_payment": {"queue": "dlq"},`</span> |<span dir='rtl'> **«تسک `retry_failed_payment` ← صف `dlq`».** </span>|
| <span dir='ltr'>`}`</span> |<span dir='rtl'> پایان دفترچه. </span>|
| <span dir='ltr'>`CELERY_WORKER_PREFETCH_MULTIPLIER = 1`</span> |<span dir='rtl'> «هر Worker فقط یک تسک در لحظه». برای پرداخت الزامی. </span>|
| <span dir='ltr'>`CELERY_TASK_TRACK_STARTED = True`</span> |<span dir='rtl'> «وضعیت `STARTED` فعال». </span>|
| <span dir='ltr'>`CELERY_RESULT_EXPIRES = 3600`</span> |<span dir='rtl'> «نتایج بعد از ۱ ساعت منقضی شوند». </span>|

</div>

---

### فایل `config/urls.py` — مسیرهای اصلی

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("payments/", include("payments.urls")),
]
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from django.contrib import admin`</span> |<span dir='rtl'> «پنل مدیریت جنگو». </span>|
| <span dir='ltr'>`from django.urls import path, include`</span> |<span dir='rtl'> «`path` برای مسیر، `include` برای وارد کردن URLهای اپ دیگر». </span>|
| <span dir='ltr'>`path("admin/", admin.site.urls),`</span> |<span dir='rtl'> «<span dir='ltr'>`/admin/`</span> ← پنل مدیریت». </span>|
| <span dir='ltr'>`path("payments/", include("payments.urls")),`</span> |<span dir='rtl'> «<span dir='ltr'>`/payments/`</span> ← URLهای اپ payments». </span>|

</div>

---

### فایل `payments/apps.py` — ثبت signal handler

```python
from django.apps import AppConfig


class PaymentsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "payments"

    def ready(self):
        from . import tasks  # noqa: F401
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from django.apps import AppConfig`</span> |<span dir='rtl'> «کلاس پایه‌ی تنظیمات اپ». </span>|
| <span dir='ltr'>`class PaymentsConfig(AppConfig):`</span> |<span dir='rtl'> «کلاس تنظیمات اپ `payments`». </span>|
| <span dir='ltr'>`default_auto_field = "django.db.models.BigAutoField"`</span> |<span dir='rtl'> «نوع پیش‌فرض کلید اصلی: عدد بزرگ خودکار». </span>|
| <span dir='ltr'>`name = "payments"`</span> |<span dir='rtl'> «اسم اپ». </span>|
| <span dir='ltr'>`def ready(self):`</span> |<span dir='rtl'> **«متدی که جنگو یک بار، بعد از بالا آمدن کامل، صدا می‌زند».** </span>|
| <span dir='ltr'>`from . import tasks  # noqa: F401`</span> |<span dir='rtl'> **«فایل `tasks.py` را import کن».** همین import باعث می‌شود دکوراتور <span dir='ltr'>`@task_failure.connect`</span> اجرا شود. **بدون این خط، signal handler ثبت نمی‌شود و DLQ کار نمی‌کند.** </span>|

</div>

---

### فایل `payments/models.py` — جداول دیتابیس

```python
from django.db import models


class Payment(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        PROCESSING = "processing", "Processing"
        COMPLETED = "completed", "Completed"
        FAILED = "failed", "Failed"

    order_number = models.CharField(max_length=32, unique=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(
        max_length=12, choices=Status.choices, default=Status.PENDING
    )
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Payment {self.order_number} - {self.status}"


class FailedTask(models.Model):
    task_id = models.CharField(max_length=255, unique=True)
    task_name = models.CharField(max_length=255)
    payment_id = models.IntegerField()
    exception_type = models.CharField(max_length=100)
    exception_message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    resolved = models.BooleanField(default=False)
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Failed {self.task_name} - {self.exception_type}"
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from django.db import models`</span> |<span dir='rtl'> «ابزار ساخت جدول دیتابیس». </span>|
| <span dir='ltr'>`class Payment(models.Model):`</span> |<span dir='rtl'> «جدول `Payment` (پرداخت)». </span>|
| <span dir='ltr'>`class Status(models.TextChoices):`</span> |<span dir='rtl'> «enum (شمارش) برای وضعیت». مثل چراغ راهنمایی که فقط چند حالت دارد. </span>|
| <span dir='ltr'>`PENDING = "pending", "Pending"`</span> |<span dir='rtl'> «وضعیت در انتظار. مقدار دیتابیس: `pending`. برچسب نمایش: `Pending`.» </span>|
| <span dir='ltr'>`PROCESSING = "processing", "Processing"`</span> |<span dir='rtl'> «در حال پردازش». </span>|
| <span dir='ltr'>`COMPLETED = "completed", "Completed"`</span> |<span dir='rtl'> «تکمیل شد». </span>|
| <span dir='ltr'>`FAILED = "failed", "Failed"`</span> |<span dir='rtl'> «ناموفق». </span>|
| <span dir='ltr'>`order_number = models.CharField(max_length=32, unique=True)`</span> |<span dir='rtl'> «ستون شماره سفارش، متن حداکثر ۳۲ کاراکتر، یکتا». </span>|
| <span dir='ltr'>`amount = models.DecimalField(max_digits=10, decimal_places=2)`</span> |<span dir='rtl'> «مبلغ. `DecimalField` برای پول (دقیق، بدون خطای گرد کردن)». </span>|
| <span dir='ltr'>`status = models.CharField(...)`</span> |<span dir='rtl'> «وضعیت. `choices` فقط مقادیر enum را مجاز می‌کند. `default=PENDING`». </span>|
| <span dir='ltr'>`created_at = models.DateTimeField(auto_now_add=True)`</span> |<span dir='rtl'> «زمان ساخت، خودکار». </span>|
| <span dir='ltr'>`completed_at = models.DateTimeField(null=True, blank=True)`</span> |<span dir='rtl'> «زمان تکمیل، الان خالی، بعداً پر». </span>|
| <span dir='ltr'>`def __str__(self): ...`</span> |<span dir='rtl'> «متد نمایش ردیف». </span>|
| <span dir='ltr'>**`class FailedTask(models.Model):`**</span> |<span dir='rtl'> **«جدول DLQ».** </span>|
| <span dir='ltr'>`task_id = models.CharField(max_length=255, unique=True)`</span> |<span dir='rtl'> **«شناسه‌ی تسک شکست‌خورده، یکتا».** `unique=True` جلوگیری از ذخیره‌ی تکراری. </span>|
| <span dir='ltr'>`task_name = models.CharField(max_length=255)`</span> |<span dir='rtl'> «نام تسک». </span>|
| <span dir='ltr'>`payment_id = models.IntegerField()`</span> |<span dir='rtl'> «شناسه‌ی پرداختی که شکست خورد». </span>|
| <span dir='ltr'>`exception_type = models.CharField(max_length=100)`</span> |<span dir='rtl'> «نوع خطا (مثلاً `ValueError`)». </span>|
| <span dir='ltr'>`exception_message = models.TextField()`</span> |<span dir='rtl'> «متن خطا». </span>|
| <span dir='ltr'>`created_at = models.DateTimeField(auto_now_add=True)`</span> |<span dir='rtl'> «زمان ثبت». </span>|
| <span dir='ltr'>`resolved = models.BooleanField(default=False)`</span> |<span dir='rtl'> **«آیا ادمین بررسی کرده؟»** پیش‌فرض `False`. </span>|
| <span dir='ltr'>`resolved_at = models.DateTimeField(null=True, blank=True)`</span> |<span dir='rtl'> «زمان بررسی». </span>|
| <span dir='ltr'>`class Meta: ordering = ["-created_at"]`</span> |<span dir='rtl'> «ترتیب پیش‌فرض: جدیدترین اول». علامت `-` یعنی نزولی. </span>|

</div>

---

### فایل `payments/tasks.py` — قلب پروژه

```python
import random
import time

from celery import shared_task
from celery.signals import task_failure
from django.utils import timezone

from .models import Payment, FailedTask
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`import random`</span> |<span dir='rtl'> «برای شبیه‌سازی خطای تصادفی». </span>|
| <span dir='ltr'>`import time`</span> |<span dir='rtl'> «برای `sleep` (توقف)». </span>|
| <span dir='ltr'>`from celery import shared_task`</span> |<span dir='rtl'> «دکوراتور تسک». </span>|
| <span dir='ltr'>`from celery.signals import task_failure`</span> |<span dir='rtl'> **«<span dir='ltr'>Signal</span> `task_failure` را بیاور».** </span>|
| <span dir='ltr'>`from django.utils import timezone`</span> |<span dir='rtl'> «زمان با منطقه‌ی زمانی». </span>|
| <span dir='ltr'>`from .models import Payment, FailedTask`</span> |<span dir='rtl'> «دو مدل». </span>|

</div>

```python
@shared_task(
    bind=True,
    autoretry_for=(ConnectionError, TimeoutError),
    retry_backoff=True,
    max_retries=2,
)
def process_payment(self, payment_id):
    payment = Payment.objects.get(id=payment_id)
    payment.status = Payment.Status.PROCESSING
    payment.save(update_fields=["status"])

    time.sleep(2)

    if random.random() < 0.3:
        raise ValueError("Payment gateway rejected: insufficient funds")

    if random.random() < 0.1:
        raise ConnectionError("Payment gateway timeout")

    payment.status = Payment.Status.COMPLETED
    payment.completed_at = timezone.now()
    payment.save(update_fields=["status", "completed_at"])
    return f"Payment {payment.order_number} completed"
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`@shared_task(`</span> |<span dir='rtl'> «دکوراتور تسک». </span>|
| <span dir='ltr'>`bind=True,`</span> |<span dir='rtl'> «اولین پارامتر تابع `self` می‌شود». به `self.request` دسترسی می‌دهد. </span>|
| <span dir='ltr'>`autoretry_for=(ConnectionError, TimeoutError),`</span> |<span dir='rtl'> **«فقط این دو نوع خطا retry شوند».** <span dir='ltr'>`ValueError`</span> retry نمی‌شود. </span>|
| <span dir='ltr'>`retry_backoff=True,`</span> |<span dir='rtl'> «بین تلاش‌ها فاصله بگذار». </span>|
| <span dir='ltr'>`max_retries=2,`</span> |<span dir='rtl'> «حداکثر ۲ بار retry». </span>|
| <span dir='ltr'>`)`</span> |<span dir='rtl'> پایان دکوراتور. </span>|
| <span dir='ltr'>`def process_payment(self, payment_id):`</span> |<span dir='rtl'> «تابع پردازش پرداخت». </span>|
| <span dir='ltr'>`payment = Payment.objects.get(id=payment_id)`</span> |<span dir='rtl'> «پرداخت را از دیتابیس بگیر». `get` دقیقاً یک ردیف برمی‌گرداند. </span>|
| <span dir='ltr'>`payment.status = Payment.Status.PROCESSING`</span> |<span dir='rtl'> «وضعیت ← `processing`». </span>|
| <span dir='ltr'>`payment.save(update_fields=["status"])`</span> |<span dir='rtl'> «ذخیره. فقط ستون `status`». </span>|
| <span dir='ltr'>`time.sleep(2)`</span> |<span dir='rtl'> «۲ ثانیه صبر (شبیه‌سازی)». </span>|
| <span dir='ltr'>`if random.random() < 0.3:`</span> |<span dir='rtl'> «۳۰٪ احتمال». </span>|
| <span dir='ltr'>`raise ValueError("...")`</span> |<span dir='rtl'> **«خطای دائمی raise کن».** retry نمی‌شود ← DLQ. </span>|
| <span dir='ltr'>`if random.random() < 0.1:`</span> |<span dir='rtl'> «۱۰٪ احتمال». </span>|
| <span dir='ltr'>`raise ConnectionError("...")`</span> |<span dir='rtl'> **«خطای موقت raise کن».** retry می‌شود. </span>|
| <span dir='ltr'>`payment.status = Payment.Status.COMPLETED`</span> |<span dir='rtl'> «اگر موفق شد، وضعیت ← `completed`». </span>|
| <span dir='ltr'>`payment.completed_at = timezone.now()`</span> |<span dir='rtl'> «زمان تکمیل را بگذار». </span>|
| <span dir='ltr'>`payment.save(update_fields=["status", "completed_at"])`</span> |<span dir='rtl'> «ذخیره». </span>|
| <span dir='ltr'>`return f"..."`</span> |<span dir='rtl'> «نتیجه را برگردان». </span>|

</div>

```python
@task_failure.connect
def handle_failed_task(
    sender=None, task_id=None, exception=None, args=None, **kwargs
):
    if sender.name != "payments.tasks.process_payment":
        return
    if not args:
        return

    payment_id = args[0]

    Payment.objects.filter(id=payment_id).update(status=Payment.Status.FAILED)

    FailedTask.objects.get_or_create(
        task_id=task_id,
        defaults={
            "task_name": sender.name,
            "payment_id": payment_id,
            "exception_type": type(exception).__name__,
            "exception_message": str(exception),
        },
    )
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`@task_failure.connect`</span> |<span dir='rtl'> **«به <span dir='ltr'>Signal</span> `task_failure` وصل شو».** هر بار تسکی شکست خورد، این تابع صدا زده می‌شود. </span>|
| <span dir='ltr'>`def handle_failed_task(sender=None, task_id=None, exception=None, args=None, **kwargs):`</span> |<span dir='rtl'> «تابع مدیریت». `sender` تسکی که شکست خورد، `task_id` شناسه‌اش، `exception` خطا، `args` آرگومان‌های تسک. </span>|
| <span dir='ltr'>`if sender.name != "payments.tasks.process_payment":`</span> |<span dir='rtl'> **«فقط به تسک `process_payment` کار داشته باش».** تسک‌های دیگر را نادیده بگیر. </span>|
| <span dir='ltr'>`return`</span> |<span dir='rtl'> «اگر تسک ما نبود، خارج شو». </span>|
| <span dir='ltr'>`if not args:`</span> |<span dir='rtl'> «اگر آرگومانی نبود». </span>|
| <span dir='ltr'>`return`</span> |<span dir='rtl'> «خارج شو». </span>|
| <span dir='ltr'>`payment_id = args[0]`</span> |<span dir='rtl'> **«اولین آرگومان تسک = `payment_id`».** </span>|
| <span dir='ltr'>`Payment.objects.filter(id=payment_id).update(status=Payment.Status.FAILED)`</span> |<span dir='rtl'> «وضعیت پرداخت را `failed` کن». </span>|
| <span dir='ltr'>`FailedTask.objects.get_or_create(`</span> |<span dir='rtl'> **«در DLQ ثبت کن. اگر قبلاً بود، دوباره نساز».** </span>|
| <span dir='ltr'>`task_id=task_id,`</span> |<span dir='rtl'> «شناسه‌ی تسک». </span>|
| <span dir='ltr'>`defaults={`</span> |<span dir='rtl'> «اگر ساختی، این مقادیر را بگذار». </span>|
| <span dir='ltr'>`"task_name": sender.name,`</span> |<span dir='rtl'> «نام تسک». </span>|
| <span dir='ltr'>`"payment_id": payment_id,`</span> |<span dir='rtl'> «شناسه‌ی پرداخت». </span>|
| <span dir='ltr'>`"exception_type": type(exception).__name__,`</span> |<span dir='rtl'> «نوع خطا». `type(exception)` کلاس را برمی‌گرداند، <span dir='ltr'>`__name__`</span> اسمش را. </span>|
| <span dir='ltr'>`"exception_message": str(exception),`</span> |<span dir='rtl'> «متن خطا». </span>|
| <span dir='ltr'>`},`</span> |<span dir='rtl'> پایان defaults. </span>|
| <span dir='ltr'>`)`</span> |<span dir='rtl'> پایان get_or_create. </span>|

</div>

```python
@shared_task
def retry_failed_payment(failed_task_id):
    failed = FailedTask.objects.get(id=failed_task_id)
    failed.resolved = True
    failed.resolved_at = timezone.now()
    failed.save(update_fields=["resolved", "resolved_at"])

    process_payment.delay(failed.payment_id)
    return f"Re-queued payment {failed.payment_id}"
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`@shared_task`</span> |<span dir='rtl'> «دکوراتور تسک». </span>|
| <span dir='ltr'>`def retry_failed_payment(failed_task_id):`</span> |<span dir='rtl'> «تسک retry دستی». </span>|
| <span dir='ltr'>`failed = FailedTask.objects.get(id=failed_task_id)`</span> |<span dir='rtl'> «ردیف DLQ را بگیر». </span>|
| <span dir='ltr'>`failed.resolved = True`</span> |<span dir='rtl'> «علامت بزن که بررسی شد». </span>|
| <span dir='ltr'>`failed.resolved_at = timezone.now()`</span> |<span dir='rtl'> «زمان بررسی». </span>|
| <span dir='ltr'>`failed.save(update_fields=["resolved", "resolved_at"])`</span> |<span dir='rtl'> «ذخیره». </span>|
| <span dir='ltr'>`process_payment.delay(failed.payment_id)`</span> |<span dir='rtl'> **«پرداخت را دوباره به صف بفرست».** به‌خاطر `task_routes`، به صف `payments` می‌رود. </span>|
| <span dir='ltr'>`return f"..."`</span> |<span dir='rtl'> «نتیجه را برگردان». </span>|

</div>

---

### فایل `payments/views.py` — ویوها

```python
import uuid

from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.views.decorators.csrf import ensure_csrf_cookie

from .models import Payment, FailedTask
from .tasks import process_payment, retry_failed_payment


def create_payment(request):
    if request.method == "POST":
        amount = request.POST.get("amount", "").strip()
        if not amount:
            return render(request, "payments/form.html", {
                "error": "Amount is required."
            })

        order_number = f"ORD-{uuid.uuid4().hex[:8].upper()}"
        payment = Payment.objects.create(order_number=order_number, amount=amount)
        process_payment.delay(payment.id)
        return redirect("payment_list")

    return render(request, "payments/form.html")


@ensure_csrf_cookie
def payment_list(request):
    payments = Payment.objects.all().order_by("-created_at")[:20]
    failed_tasks = FailedTask.objects.filter(resolved=False)
    return render(request, "payments/dlq_dashboard.html", {
        "payments": payments,
        "failed_tasks": failed_tasks,
    })


def payments_json(request):
    payments = list(
        Payment.objects.all().order_by("-created_at")[:20].values(
            "id", "order_number", "amount", "status"
        )
    )
    failed_tasks = list(
        FailedTask.objects.filter(resolved=False).values(
            "id", "task_name", "payment_id",
            "exception_type", "exception_message"
        )
    )
    return JsonResponse({"payments": payments, "failed_tasks": failed_tasks})


def retry_task(request, failed_task_id):
    if request.method == "POST":
        retry_failed_payment.delay(failed_task_id)
    return redirect("payment_list")
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`import uuid`</span> |<span dir='rtl'> «برای تولید شماره سفارش». </span>|
| <span dir='ltr'>`from django.http import JsonResponse`</span> |<span dir='rtl'> «پاسخ JSON». </span>|
| <span dir='ltr'>`from django.shortcuts import render, redirect`</span> |<span dir='rtl'> «`render` = نمایش قالب، `redirect` = انتقال». </span>|
| <span dir='ltr'>`from django.views.decorators.csrf import ensure_csrf_cookie`</span> |<span dir='rtl'> **«دکوراتور `ensure_csrf_cookie`».** تضمین می‌کند کوکی CSRF همیشه ست شود. </span>|
| <span dir='ltr'>`from .models import Payment, FailedTask`</span> |<span dir='rtl'> «دو مدل». </span>|
| <span dir='ltr'>`from .tasks import process_payment, retry_failed_payment`</span> |<span dir='rtl'> «دو تسک». </span>|
| <span dir='ltr'>`def create_payment(request):`</span> |<span dir='rtl'> «ویو ساخت پرداخت». </span>|
| <span dir='ltr'>`if request.method == "POST":`</span> |<span dir='rtl'> «اگر کاربر فرم فرستاده». </span>|
| <span dir='ltr'>`amount = request.POST.get("amount", "").strip()`</span> |<span dir='rtl'> «مبلغ را از فرم بخوان». </span>|
| <span dir='ltr'>`if not amount: return render(...)`</span> |<span dir='rtl'> «اگر خالی بود، خطا». </span>|
| <span dir='ltr'>`order_number = f"ORD-{uuid.uuid4().hex[:8].upper()}"`</span> |<span dir='rtl'> «شماره یکتا مثل `ORD-A1B2C3D4`». </span>|
| <span dir='ltr'>`payment = Payment.objects.create(...)`</span> |<span dir='rtl'> «پرداخت را در دیتابیس بساز». </span>|
| <span dir='ltr'>`process_payment.delay(payment.id)`</span> |<span dir='rtl'> **«تسک را به صف بفرست».** ← صف `payments`. </span>|
| <span dir='ltr'>`return redirect("payment_list")`</span> |<span dir='rtl'> «به لیست برو». </span>|
| <span dir='ltr'>**`@ensure_csrf_cookie`**</span> |<span dir='rtl'> **«همیشه کوکی CSRF را ست کن».** چون دکمه‌ی Retry با JS ساخته می‌شود و به توکن نیاز دارد. </span>|
| <span dir='ltr'>`def payment_list(request):`</span> |<span dir='rtl'> «ویو داشبورد». </span>|
| <span dir='ltr'>`payments = Payment.objects.all().order_by("-created_at")[:20]`</span> |<span dir='rtl'> «۲۰ پرداخت آخر». </span>|
| <span dir='ltr'>`failed_tasks = FailedTask.objects.filter(resolved=False)`</span> |<span dir='rtl'> **«تسک‌های ناموفق حل‌نشده».** </span>|
| <span dir='ltr'>`return render(...)`</span> |<span dir='rtl'> «قالب را با داده‌ها رندر کن». </span>|
| <span dir='ltr'>`def payments_json(request):`</span> |<span dir='rtl'> «ویو JSON برای polling». </span>|
| <span dir='ltr'>`payments = list(...values(...))`</span> |<span dir='rtl'> «لیست پرداخت‌ها به‌شکل دیکشنری». </span>|
| <span dir='ltr'>`failed_tasks = list(...values(...))`</span> |<span dir='rtl'> «لیست تسک‌های ناموفق». </span>|
| <span dir='ltr'>`return JsonResponse(...)`</span> |<span dir='rtl'> «برگردان به JSON». </span>|
| <span dir='ltr'>`def retry_task(request, failed_task_id):`</span> |<span dir='rtl'> «ویو retry». </span>|
| <span dir='ltr'>`if request.method == "POST":`</span> |<span dir='rtl'> «اگر دکمه کلیک شد». </span>|
| <span dir='ltr'>`retry_failed_payment.delay(failed_task_id)`</span> |<span dir='rtl'> **«تسک retry را به صف بفرست».** ← صف `dlq`. </span>|
| <span dir='ltr'>`return redirect("payment_list")`</span> |<span dir='rtl'> «به داشبورد برگرد». </span>|

</div>

---

### فایل `payments/urls.py` — مسیرهای اپ

```python
from django.urls import path
from . import views

urlpatterns = [
    path("", views.payment_list, name="payment_list"),
    path("create/", views.create_payment, name="create_payment"),
    path("json/", views.payments_json, name="payments_json"),
    path("retry/<int:failed_task_id>/", views.retry_task, name="retry_task"),
]
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from django.urls import path`</span> |<span dir='rtl'> «تابع `path`». </span>|
| <span dir='ltr'>`from . import views`</span> |<span dir='rtl'> «ویوها». </span>|
| <span dir='ltr'>`path("", views.payment_list, name="payment_list")`</span> |<span dir='rtl'> «<span dir='ltr'>`/payments/`</span> ← داشبورد». </span>|
| <span dir='ltr'>`path("create/", views.create_payment, name="create_payment")`</span> |<span dir='rtl'> «<span dir='ltr'>`/payments/create/`</span> ← فرم پرداخت». </span>|
| <span dir='ltr'>`path("json/", views.payments_json, name="payments_json")`</span> |<span dir='rtl'> «<span dir='ltr'>`/payments/json/`</span> ← API JSON». </span>|
| <span dir='ltr'>`path("retry/<int:failed_task_id>/", views.retry_task, name="retry_task")`</span> |<span dir='rtl'> «<span dir='ltr'>`/payments/retry/<id>/`</span> ← retry». <span dir='ltr'>`<int:failed_task_id>`</span> یعنی پارامتر عدد صحیح. </span>|

</div>

---

### فایل `templates/payments/form.html` — قالب فرم

```html
<!DOCTYPE html>
<html>
<head>
  <title>Create Payment</title>
  <style>...</style>
</head>
<body>
  <h1>Create Payment</h1>
  <p>Enter an amount. The payment will be processed in the background.</p>

  {% if error %}
    <div class="error">{{ error }}</div>
  {% endif %}

  <form method="post">
    {% csrf_token %}
    <label>Amount (USD): <input type="number" step="0.01" name="amount" required></label>
    <button type="submit">Create Payment</button>
  </form>

  <p><a href="{% url 'payment_list' %}">← Back to dashboard</a></p>
</body>
</html>
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`<!DOCTYPE html>`</span> |<span dir='rtl'> «این فایل HTML5 است». </span>|
| <span dir='ltr'>`<style>...</style>`</span> |<span dir='rtl'> «CSS داخلی برای ظاهر». </span>|
| <span dir='ltr'>`<h1>Create Payment</h1>`</span> |<span dir='rtl'> «عنوان بزرگ». </span>|
| <span dir='ltr'>`{% if error %}`</span> |<span dir='rtl'> «اگر `error` پاس داده شد...». </span>|
| <span dir='ltr'>`<div class="error">{{ error }}</div>`</span> |<span dir='rtl'> «...نمایش بده». </span>|
| <span dir='ltr'>`{% endif %}`</span> |<span dir='rtl'> «پایان if». </span>|
| <span dir='ltr'>`<form method="post">`</span> |<span dir='rtl'> «فرم POST». </span>|
| <span dir='ltr'>`{% csrf_token %}`</span> |<span dir='rtl'> **«توکن CSRF».** بدون این، جنگو POST را رد می‌کند. </span>|
| <span dir='ltr'>`<input type="number" step="0.01" name="amount" required>`</span> |<span dir='rtl'> «فیلد مبلغ، عدد اعشاری، اجباری». </span>|
| <span dir='ltr'>`<button type="submit">Create Payment</button>`</span> |<span dir='rtl'> «دکمه‌ی ارسال». </span>|
| <span dir='ltr'>`<a href="{% url 'payment_list' %}">...</a>`</span> |<span dir='rtl'> «لینک بازگشت». <span dir='ltr'>`{% url 'payment_list' %}`</span> آدرس را از نام URL می‌سازد. </span>|

</div>

---

### فایل `templates/payments/dlq_dashboard.html` — قالب داشبورد

```html
{% csrf_token %}

<h1>Payments & Dead-Letter Queue</h1>

<h2>Recent Payments</h2>
<table>
  <thead><tr><th>ID</th><th>Order</th><th>Amount</th><th>Status</th></tr></thead>
  <tbody id="payments-body">
    {% for p in payments %}
      <tr>
        <td>{{ p.id }}</td>
        <td>{{ p.order_number }}</td>
        <td>${{ p.amount }}</td>
        <td><span class="badge {{ p.status }}">{{ p.status }}</span></td>
      </tr>
    {% empty %}
      <tr><td colspan="4" class="empty">No payments yet.</td></tr>
    {% endfor %}
  </tbody>
</table>

<div class="dlq-box">
  <h2>🪦 Dead-Letter Queue (Unresolved Failures)</h2>
  <table>
    <thead><tr><th>Payment ID</th><th>Error Type</th><th>Message</th><th>Action</th></tr></thead>
    <tbody id="dlq-body">
      {% for f in failed_tasks %}
        <tr>
          <td>{{ f.payment_id }}</td>
          <td>{{ f.exception_type }}</td>
          <td>{{ f.exception_message }}</td>
          <td><button onclick="retryTask({{ f.id }})">Retry</button></td>
        </tr>
      {% empty %}
        <tr><td colspan="4" class="empty">No unresolved failures.</td></tr>
      {% endfor %}
    </tbody>
  </table>
</div>

<script>
  const csrftoken = document.querySelector('[name=csrfmiddlewaretoken]').value;

  async function retryTask(id) {
    try {
      const res = await fetch(`/payments/retry/${id}/`, {
        method: "POST",
        headers: { "X-CSRFToken": csrftoken },
      });
      if (res.ok) {
        location.reload();
      } else {
        alert("Retry failed: " + res.status);
      }
    } catch (err) {
      alert("Error: " + err.message);
    }
  }

  setInterval(async () => {
    const res = await fetch("/payments/json/");
    const data = await res.json();

    document.getElementById("payments-body").innerHTML =
      data.payments.length === 0
        ? '<tr><td colspan="4" class="empty">No payments yet.</td></tr>'
        : data.payments.map(p => `
            <tr>
              <td>${p.id}</td>
              <td>${p.order_number}</td>
              <td>$${p.amount}</td>
              <td><span class="badge ${p.status}">${p.status}</span></td>
            </tr>`).join("");

    document.getElementById("dlq-body").innerHTML =
      data.failed_tasks.length === 0
        ? '<tr><td colspan="4" class="empty">No unresolved failures.</td></tr>'
        : data.failed_tasks.map(f => `
            <tr>
              <td>${f.payment_id}</td>
              <td>${f.exception_type}</td>
              <td>${f.exception_message}</td>
              <td><button onclick="retryTask(${f.id})">Retry</button></td>
            </tr>`).join("");
  }, 2000);
</script>
```

**تشریح خط به خط (فقط بخش‌های کلیدی):**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`{% csrf_token %}`</span> |<span dir='rtl'> **«توکن CSRF را همیشه رندر کن».** بالای body، خارج از هر فرم. برای JS لازم است. </span>|
| <span dir='ltr'>`{% for p in payments %}`</span> |<span dir='rtl'> «حلقه روی پرداخت‌ها». </span>|
| <span dir='ltr'>`{% empty %}`</span> |<span dir='rtl'> «اگر لیست خالی بود». </span>|
| <span dir='ltr'>`<button onclick="retryTask({{ f.id }})">Retry</button>`</span> |<span dir='rtl'> «دکمه‌ی <span dir='ltr'>Retry</span>. `onclick` یعنی «وقتی کلیک شد، تابع `retryTask` را با این id صدا بزن». </span>|
| <span dir='ltr'>`const csrftoken = document.querySelector('[name=csrfmiddlewaretoken]').value;`</span> |<span dir='rtl'> «توکن CSRF را از hidden input بخوان». </span>|
| <span dir='ltr'>`fetch(..., { method: "POST", headers: { "X-CSRFToken": csrftoken } })`</span> |<span dir='rtl'> **«درخواست POST با توکن CSRF در هدر».** روش استاندارد AJAX در جنگو. </span>|
| <span dir='ltr'>`setInterval(async () => { ... }, 2000)`</span> |<span dir='rtl'> «هر ۲ ثانیه یک‌بار». </span>|
| <span dir='ltr'>`fetch("/payments/json/")`</span> |<span dir='rtl'> «API JSON را صدا بزن». </span>|
| <span dir='ltr'>`data.payments.map(p => ...).join("")`</span> |<span dir='rtl'> «هر پرداخت را به یک <span dir='ltr'>`<tr>`</span> تبدیل و به هم بچسبان». </span>|

</div>

---

## 🧪 بخش ۷: عیب‌یابی

### مشکل ۱: تسک شکست می‌خورد ولی در DLQ ظاهر نمی‌شود

**علت:** `apps.py` درست تنظیم نشده، یا signal handler ثبت نشده.

**راه‌حل:** مطمئن شو در `payments/apps.py`، متد <span dir='ltr'>`ready()`</span>، خط `from . import tasks` هست.

### مشکل ۲: خطای 403 CSRF در دکمه Retry

**علت:** توکن CSRF ارسال نمی‌شود.

**راه‌حل:** مطمئن شو <span dir='ltr'>`{% csrf_token %}`</span> در قالب هست، و JavaScript آن را در هدر `X-CSRFToken` می‌فرستد.

### مشکل ۳: Worker dlq تسکی دریافت نمی‌کند

**علت:** `CELERY_TASK_ROUTES` درست تنظیم نشده.

**راه‌حل:** مطمئن شو <span dir='ltr'>`"payments.tasks.retry_failed_payment": {"queue": "dlq"}`</span> در `settings.py` هست.

### مشکل ۴: `Error 10061 connecting to localhost:6379`

**علت:** Redis خاموش است.

**راه‌حل:** `memurai-cli ping` را بزن. اگر `PONG` نداد، Redis را روشن کن.

---

## 🧠 بخش ۸: جمع‌بندی

<div align='right' dir='rtl'>

<span dir='rtl'>1. **DLQ** = صف تسک‌های شکست‌خورده‌ی دائمی.</span> <br>
<span dir='rtl'>2. **خطای موقت** = با retry حل می‌شود (<span dir='ltr'>`ConnectionError`</span>, <span dir='ltr'>`TimeoutError`</span>).</span> <br>
<span dir='rtl'>3. **خطای دائمی** = با retry حل نمی‌شود (`ValueError`). مستقیم به DLQ.</span> <br>
<span dir='rtl'>4. **<span dir='ltr'>`autoretry_for=(ConnectionError, TimeoutError)`</span>** = فقط این‌ها retry شوند.</span> <br>
<span dir='rtl'>5. <span dir='ltr'>**`task_failure` signal**</span> = وقتی تسکی شکست می‌خورد، Celery این Signal را صدا می‌زند.</span> <br>
<span dir='rtl'>6. **<span dir='ltr'>`@task_failure.connect`</span>** = دکوراتور اتصال تابع به Signal.</span> <br>
<span dir='rtl'>7. **<span dir='ltr'>`apps.py`</span> و <span dir='ltr'>`ready()`</span>** = جای ثبت <span dir='ltr'>signal handler</span>. <span dir='ltr'>`from . import tasks`</span> اینجا الزامی است.</span> <br>
<span dir='rtl'>8. **<span dir='ltr'>`get_or_create`</span>** = جلوگیری از ذخیره‌ی تکراری در DLQ.</span> <br>
<span dir='rtl'>9. **<span dir='ltr'>`task_revoke`</span>** = لغو تسک. <span dir='ltr'>`revoke()`</span> برای صف، <span dir='ltr'>`revoke(terminate=True)`</span> برای توقف اجرا.</span> <br>
<span dir='rtl'>10. **این الگو استاندارد صنعت است** — هر سیستم پرداخت، ارسال ایمیل، یا پردازش حساس از DLQ استفاده می‌کند.</span> <br>

</div>

---

## ⚠️ بخش ۹: نکته‌ی امنیتی

این پروژه از مقادیر پیش‌فرض **توسعه** استفاده می‌کند. برای production:

<div align='center' dir='rtl'>

| تنظیم | فعلی (dev) | نیاز production |
|-------|-----------|-----------------|
| <span dir='ltr'>`SECRET_KEY`</span> |<span dir='rtl'> پیش‌فرض جنگو </span>|<span dir='rtl'> راز تصادفی در <span dir='ltr'>`.env`</span> </span>|
| <span dir='ltr'>`DEBUG`</span> | <span dir='ltr'>`True`</span> | <span dir='ltr'>`False`</span> |
| <span dir='ltr'>`ALLOWED_HOSTS`</span> |<span dir='rtl'> پیش‌فرض </span>|<span dir='rtl'> دامنه‌ی واقعی </span>|
| <span dir='rtl'> احراز هویت Redis </span>|<span dir='rtl'> ندارد </span>|<span dir='rtl'> رمز + <span dir='ltr'>`bind 127.0.0.1`</span> </span>|
| <span dir='rtl'> احراز هویت کاربر </span>|<span dir='rtl'> ندارد </span>|<span dir='rtl'> <span dir='ltr'>`login_required`</span> </span>|

</div>

**کجا پوشش می‌دهیم:** درس ۲۸ تا ۳۲ (فصل دیپلوی).

---

## ⏭ بخش ۱۰: جلسه بعد

**درس ۱۰ — مانیتورینگ با Flower**

فایل: `fa/10-flower-monitoring/README.md`

**قبل از جلسه بعد:** پروژه ۰۹ را یک بار دیگر از صفر بساز و کدها را **خودت تایپ کن**.
