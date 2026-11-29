<div align='right' dir='rtl'>

[🇬🇧 English](/en/08-priority-queues/README.md)

</div>

# درس ۸ — صف‌های اولویت‌دار و مسیریابی تسک

## 🎯 هدف این درس

در پایان این درس:

<div align='right' dir='rtl'>

<span dir='rtl'>• می‌فهمی **صف اولویت‌دار (Priority Queue)** چیست و چرا در سیستم‌های واقعی حیاتی است.</span> <br>
<span dir='rtl'>• با `CELERY_TASK_QUEUES` و `CELERY_TASK_ROUTES` آشنا می‌شوی و می‌فهمی چطور تسک‌ها را به صف‌های مختلف بفرستی.</span> <br>
<span dir='rtl'>• یاد می‌گیری چطور به هر صف یک **Worker اختصاصی** بدهی.</span> <br>
<span dir='rtl'>• با پارامتر `priority` و `expires` در `apply_async` آشنا می‌شوی.</span> <br>
<span dir='rtl'>• **خط‌به‌خط** کدهای پروژه ۰۸ را کامل می‌فهمی.</span> <br>

</div>

**پیش‌نیاز:** این درس را بعد از درس ۷ بخوان.

---

## 📖 بخش ۱: صف اولویت‌دار چیست؟ (با یک مثال روزمره)

### داستان بیمارستان

تصور کن در اورژانس یک بیمارستان هستی. سه نوع بیمار می‌آیند:

<div align='right' dir='rtl'>

<span dir='rtl'>• **بیمار قلبی:** هر ثانیه اهمیت دارد. باید **فوراً** دیده شود.</span> <br>
<span dir='rtl'>• **بیمار با استخوان شکسته:** درد دارد، ولی خطر جانی نیست.</span> <br>
<span dir='rtl'>• **بیمار با سرماخوردگی:** می‌تواند کمی صبر کند.</span> <br>

</div>

حالا تصور کن **یک پزشک** داری و همه‌ی بیماران **در یک صف** می‌ایستند. اگر ۵۰ بیمار سرماخوردگی اول صف باشند، بیمار قلبی باید پشت همه‌ی آن‌ها منتظر بماند. **این یعنی مرگ.**

**راه‌حل بیمارستان:** سه صف جداگانه.

<div align='right' dir='rtl'>

<span dir='rtl'>• صف **فوری** (اورژانس) ← پزشک اختصاصی</span> <br>
<span dir='rtl'>• صف **نیمه‌فوری** ← پزشک عمومی</span> <br>
<span dir='rtl'>• صف **عادی** ← پزشک عمومی</span> <br>

</div>

هر صف، پزشک خودش را دارد. بیمار قلبی **هرگز** پشت سرماخوردگی گیر نمی‌کند.

### همین مشکل در نرم‌افزار

سیستم اعلان یک فروشگاه اینترنتی را تصور کن. سه نوع اعلان:

<div align='center' dir='rtl'>

| نوع اعلان | مثال | اهمیت |
|-----------|------|-------|
|<span dir='rtl'> **امنیتی** </span>|<span dir='rtl'> «ورود مشکوک به حساب شما» </span>|<span dir='rtl'> **فوری** — باید در چند ثانیه برسد </span>|
|<span dir='rtl'> **تراکنشی** </span>|<span dir='rtl'> «سفارش شما تأیید شد» </span>|<span dir='rtl'> **متوسط** — باید در چند دقیقه برسد </span>|
|<span dir='rtl'> **تبلیغاتی** </span>|<span dir='rtl'> «تخفیف ویژه آخر هفته» </span>|<span dir='rtl'> **کم** — اگر یک ساعت دیر برسد، مشکلی نیست </span>|

</div>

اگر **همه** در یک صف باشند و ۱۰,۰۰۰ ایمیل تبلیغاتی در صف باشد، اعلان امنیتی باید پشت همه‌ی آن‌ها منتظر بماند. **این یک فاجعه‌ی امنیتی است.**

**راه‌حل:** سه صف جداگانه + Worker اختصاصی برای صف فوری.

---

## 📖 بخش ۲: مفهوم صف (Queue) در Celery

### صف چیست؟

یادت هست در درس ۲ گفتیم Redis یک لیست دارد که می‌شود از یک سرش اضافه کرد و از سر دیگر برداشت؟ آن همان **صف** است.

در Celery، هر صف یک **اسم** دارد. تا الان فقط یک صف داشتیم که اسمش **`celery`** بود (پیش‌فرض). حالا می‌خواهیم **چند صف** داشته باشیم:

<div align='right' dir='rtl'>

<span dir='rtl'>• `high` — اعلان‌های فوری</span> <br>
<span dir='rtl'>• `default` — اعلان‌های معمولی</span> <br>
<span dir='rtl'>• `low` — اعلان‌های کم‌اهمیت</span> <br>

</div>

### چطور یک تسک می‌فهمد به کدام صف برود؟

دو راه داریم:

**راه اول: `task_routes`** — یک نقشه که می‌گوید هر تسک به کدام صف برود. **خودکار.**

**راه دوم: <span dir='ltr'>`apply_async(queue="...")`</span>** — موقع فرستادن تسک، صف را مشخص کنیم. **دستی.**

ما از **هر دو** استفاده می‌کنیم.

---

## 📖 بخش ۳: پیکربندی صف‌ها در `settings.py`

<div align='right' dir='rtl'>

### <span dir='rtl'>`CELERY_TASK_QUEUES` — تعریف صف‌ها</span>

</div>

اول باید بگوییم **چه صف‌هایی داریم**. این کار با `CELERY_TASK_QUEUES` انجام می‌شود.

```python
from kombu import Queue

CELERY_TASK_QUEUES = (
    Queue("high"),
    Queue("default"),
    Queue("low"),
)
CELERY_TASK_DEFAULT_QUEUE = "default"
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from kombu import Queue`</span> |<span dir='rtl'> «ابزار `Queue` را از پکیج `kombu` بیاور». `kombu` یک کتابخانه است که زیرمجموعه‌ی سلری است و کارش مدیریت صف‌هاست. </span>|
| <span dir='ltr'>`CELERY_TASK_QUEUES = (`</span> |<span dir='rtl'> «یک لیست (تاپل) از صف‌ها تعریف کن». اسمش باید دقیقاً همین باشد. </span>|
| <span dir='ltr'>`Queue("high"),`</span> |<span dir='rtl'> «صف اول: به اسم `high` (فوری)». </span>|
| <span dir='ltr'>`Queue("default"),`</span> |<span dir='rtl'> «صف دوم: به اسم `default` (معمولی)». </span>|
| <span dir='ltr'>`Queue("low"),`</span> |<span dir='rtl'> «صف سوم: به اسم `low` (کم‌اهمیت)». </span>|
| <span dir='ltr'>`)`</span> |<span dir='rtl'> پایان لیست. </span>|
| <span dir='ltr'>`CELERY_TASK_DEFAULT_QUEUE = "default"`</span> |<span dir='rtl'> «اگر تسکی صف مشخص نکرده بود، به `default` بفرست». این خط از خطای «صف نامشخص» جلوگیری می‌کند. </span>|

</div>

**نکته‌ی مهم:** اگر `CELERY_TASK_DEFAULT_QUEUE` را تعریف نکنی، پیش‌فرض روی `celery` می‌ماند. ولی چون ما صف `celery` را تعریف نکردیم، ممکنه Workerها آن را نبینند و تسک‌ها گم شوند. پس **همیشه** `CELERY_TASK_DEFAULT_QUEUE` را ست کن.

---

<div align='right' dir='rtl'>

### <span dir='rtl'>`CELERY_TASK_ROUTES` — نقشه‌ی مسیریابی</span>

</div>

حالا باید بگوییم **هر تسک به کدام صف برود**. این کار با `CELERY_TASK_ROUTES` انجام می‌شود.

```python
CELERY_TASK_ROUTES = {
    "notifications.tasks.send_security_alert": {"queue": "high"},
    "notifications.tasks.send_transactional": {"queue": "default"},
    "notifications.tasks.send_marketing": {"queue": "low"},
}
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`CELERY_TASK_ROUTES = {`</span> |<span dir='rtl'> «دفترچه‌ی مسیریابی را باز کن». این دفترچه می‌گوید هر تسک کجا برود. </span>|
| <span dir='ltr'>`"notifications.tasks.send_security_alert": {"queue": "high"},`</span> |<span dir='rtl'> «تسکی که در فایل `notifications/tasks.py` است و اسمش `send_security_alert` است ← به صف `high` بفرست». </span>|
| <span dir='ltr'>`"notifications.tasks.send_transactional": {"queue": "default"},`</span> |<span dir='rtl'> «تسک `send_transactional` ← صف `default`». </span>|
| <span dir='ltr'>`"notifications.tasks.send_marketing": {"queue": "low"},`</span> |<span dir='rtl'> «تسک `send_marketing` ← صف `low`». </span>|
| <span dir='ltr'>`}`</span> |<span dir='rtl'> پایان دفترچه. </span>|

</div>

**نام تسک چطور ساخته می‌شود؟** Celery نام کامل تسک را از **مسیر فایل + اسم تابع** می‌سازد:

<div align='right' dir='rtl'>

<span dir='rtl'>• فایل: `notifications/tasks.py` ← می‌شود `notifications.tasks`</span> <br>
<span dir='rtl'>• تابع: `send_security_alert`</span> <br>
<span dir='rtl'>• نام کامل: `notifications.tasks.send_security_alert`</span> <br>

</div>

---

## 📖 بخش ۴: Worker با صف اختصاصی

<div align='right' dir='rtl'>

### <span dir='rtl'><span dir='ltr'>`-Q`</span> — تعیین صف</span>

</div>

حالا که صف‌ها تعریف شدند، باید Workerها را طوری راه بیندازیم که **فقط صف مشخص** را ببینند.

```bash
celery -A config worker -Q high --loglevel=info --pool=solo
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| بخش | معنی به فارسی |
|-----|----------------|
| <span dir='ltr'>`celery`</span> |<span dir='rtl'> «ابزار خط فرمان سلری». </span>|
| <span dir='ltr'>`-A config`</span> |<span dir='rtl'> «شیء `app` را از ماژول `config` پیدا کن». </span>|
| <span dir='ltr'>`worker`</span> |<span dir='rtl'> «یک Worker راه بینداز». </span>|
| <span dir='ltr'>`-Q high`</span> |<span dir='rtl'> **«فقط صف `high` را ببین».** <span dir='ltr'>`-Q`</span> مخفف <span dir='ltr'>`--queues`</span> است. </span>|
| <span dir='ltr'>`--loglevel=info`</span> |<span dir='rtl'> «همه پیام‌های مهم را چاپ کن». </span>|
| <span dir='ltr'>`--pool=solo`</span> |<span dir='rtl'> «روی ویندوز از این حالت استفاده کن (به خاطر باگ شناخته‌شده)». </span>|

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'>Worker برای چند صف</span>

</div>

اگر می‌خواهی یک Worker **چند صف** را ببیند:

```bash
celery -A config worker -Q default,low --loglevel=info --pool=solo
```

این Worker هم صف `default` و هم صف `low` را پردازش می‌کند.

**نکته‌ی مهم:** با کاما (`,`) بین اسم صف‌ها، Worker چند صف را با هم می‌بیند. **ترتیب مهم نیست**، ولی Celery بین صف‌ها اولویت داخلی قائل نیست — به ترتیبی که تسک آمده برمی‌دارد. برای اولویت واقعی باید صف <span dir='ltr'>`high`</span> **Worker جداگانه** داشته باشد.

---

## 📖 بخش ۵: پارامتر `priority` در `apply_async`

### مشکل صف `high` با چند Worker

تصور کن صف `high` **دو Worker** دارد. اگر ده اعلان امنیتی همزمان به این صف بروند، کدام اول اجرا می‌شود؟ **هیچ‌کس نمی‌داند** — Workerها هر کدام یکی برمی‌دارند.

اگر یکی از این ده اعلان **واقعاً فوری** باشد (مثلاً هک حساب)، باید اول اجرا شود. اینجا `priority` به کار می‌آید.

```python
send_security_alert.apply_async(
    args=[notification.id],
    priority=9,
)
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| بخش | معنی به فارسی |
|-----|----------------|
| <span dir='ltr'>`apply_async(`</span> |<span dir='rtl'> «تسک را به صف بفرست». این یک روش دیگر فرستادن است (به‌جای <span dir='ltr'>`.delay()`</span>). تفاوتش این است که می‌شود پارامترهای اضافی داد. </span>|
| <span dir='ltr'>`args=[notification.id],`</span> |<span dir='rtl'> «آرگومان‌های تسک». در <span dir='ltr'>`.delay()`</span> می‌نوشتیم <span dir='ltr'>`send_security_alert.delay(notification.id)`</span>. حالا این‌طوری می‌نویسیم. </span>|
| <span dir='ltr'>`priority=9,`</span> |<span dir='rtl'> **«اولویت ۹ از ۱۰».** عدد بزرگ‌تر = اولویت بالاتر. </span>|
| <span dir='ltr'>`)`</span> |<span dir='rtl'> پایان. </span>|

</div>

**محدوده‌ی `priority`:** از `0` (کم‌ترین) تا `9` (بیشترین). اگر ست نکنی، پیش‌فرض `0` است.

**نکته‌ی مهم:** `priority` **در سطح Redis** کار می‌کند. Redis صف‌ها را به‌صورت لیست نگه می‌دارد و Celery از دستور `LPUSH` استفاده می‌کند. بنابراین `priority` فقط وقتی معنا دارد که **یک صف چند تسک** داشته باشد. اگر برای صف `high` فقط یک Worker داشته باشی، `priority` تقریباً بی‌اثر است.

**پس کِی `priority` را ست کنیم؟** وقتی صف `high` **چند Worker** دارد و می‌خواهیم بین آن‌ها هم اولویت‌بندی کنیم.

---

## 📖 بخش ۶: پارامتر `expires` — انقضای تسک

### مشکل تسک‌های قدیمی

تصور کن یک اعلان تبلیغاتی «تخفیف آخر هفته» فرستادی. اما Worker به دلیل شلوغی، ۳ روز بعد اجرایش می‌کند. مشتری ایمیلی می‌گیرد که می‌گوید «آخر هفته تخفیف داریم» — در حالی که الان دوشنبه است. **ایمیل بی‌معنی شده.**

**راه‌حل:** `expires` — می‌گوید «اگر تسک تا این زمان اجرا نشد، دورش بینداز».

```python
send_marketing.apply_async(
    args=[notification.id],
    expires=3600,   # اگر یک ساعت بعد هم اجرا نشد، منقضی کن
)
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| بخش | معنی به فارسی |
|-----|----------------|
| <span dir='ltr'>`expires=3600,`</span> |<span dir='rtl'> «تسک ۳۶۰۰ ثانیه (یک ساعت) اعتبار دارد. اگر تا آن موقع اجرا نشد، از صف حذفش کن». </span>|
| <span dir='ltr'>`)`</span> |<span dir='rtl'> پایان. </span>|

</div>

**نکته‌ی مهم:** `expires` را می‌شود به‌صورت `datetime` هم داد:

```python
from datetime import datetime, timedelta

send_marketing.apply_async(
    args=[notification.id],
    expires=datetime.now() + timedelta(hours=1),
)
```

هر دو روش درست است. عدد ثانیه ساده‌تر است، `datetime` دقیق‌تر.

**کجا از `expires` استفاده کنیم؟** برای هر تسکی که **محتوایش تاریخ‌دار** است:

<p dir='rtl'>
• اعلان تبلیغاتی («تخفیف آخر هفته») <br>
• یادآوری رویداد («فردا جلسه داری») <br>
• گزارش روزانه («گزارش دیروز») — اگر امروز اجرا نشد، دیگر معنی ندارد
</p>

---

## 📖 بخش ۷: تشریح خط‌به‌خط کدهای پروژه ۰۸

قبل از شروع، یک یادآوری:

> **این بخش، قلب درس است.** هر خط را طوری توضیح می‌دهم که انگار هیچ چیزی از پایتون نمی‌دانی.

---

### فایل `requirements.txt`

```text
Django==5.0.6
celery==5.4.0
redis>=6.1.0
packaging==24.2
```

**تشریح خط به خط:** (تکرار عمدی از درس‌های قبل — این لیست را همه‌ی پروژه‌ها دارند.)

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`Django==5.0.6`</span> |<span dir='rtl'> «جنگو، دقیقاً نسخه ۵.۰.۶». </span>|
| <span dir='ltr'>`celery==5.4.0`</span> |<span dir='rtl'> «سلری، دقیقاً ۵.۴.۰». </span>|
| <span dir='ltr'>`redis>=6.1.0`</span> |<span dir='rtl'> «کلاینت ردیس، حداقل ۶.۱.۰». </span>|
| <span dir='ltr'>`packaging==24.2`</span> |<span dir='rtl'> «پکیج کمکی برای مقایسه‌ی نسخه‌ها». </span>|

</div>

---

### فایل `config/celery.py`

```python
import os
from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

app = Celery("config")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

app.conf.broker_connection_retry_on_startup = True
```

**تشریح خط به خط:** (تکرار عمدی از درس ۳)

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`import os`</span> |<span dir='rtl'> «ابزار سیستم‌عامل را بیاور». </span>|
| <span dir='ltr'>`from celery import Celery`</span> |<span dir='rtl'> «کلاس `Celery` را از پکیج `celery` بیاور». </span>|
| <span dir='ltr'>`os.environ.setdefault(...)`</span> |<span dir='rtl'> **«اگر کسی نگفته تنظیمات جنگو کجاست، از `config.settings` استفاده کن».** حیاتی است. </span>|
| <span dir='ltr'>`app = Celery("config")`</span> |<span dir='rtl'> «یک نمونه سلری بساز، اسمش `app`». </span>|
| <span dir='ltr'>`app.config_from_object(...)`</span> |<span dir='rtl'> «تنظیماتت را از `settings.py` جنگو بخوان، فقط کلیدهای <span dir='ltr'>`CELERY_*`</span>». </span>|
| <span dir='ltr'>`app.autodiscover_tasks()`</span> |<span dir='rtl'> «برو در همه اپ‌ها دنبال `tasks.py` بگرد». </span>|
| <span dir='ltr'>`app.conf.broker_connection_retry_on_startup = True`</span> |<span dir='rtl'> «اگر در شروع نتونستی وصل شی، دوباره تلاش کن». </span>|

</div>

---

### فایل `config/__init__.py`

```python
from .celery import app as celery_app

__all__ = ("celery_app",)
```

**تشریح:** (تکرار عمدی از درس ۳)

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from .celery import app as celery_app`</span> |<span dir='rtl'> «از `celery.py`، شیء `app` را بیاور و اسمش را `celery_app` بگذار». </span>|
| <span dir='ltr'>`__all__ = ("celery_app",)`</span> |<span dir='rtl'> «جنگو این فایل را همان اول اجرا کند تا سلری لود شود». </span>|

</div>

---

### فایل `config/settings.py` — تغییرات

**تغییر ۱:** <span dir='ltr'>`"notifications",`</span> را به `INSTALLED_APPS` اضافه کن.

**تغییر ۲:** در انتهای فایل:

```python
from kombu import Queue

# ===== Celery Base Config =====
CELERY_BROKER_URL = "redis://localhost:6379/0"
CELERY_RESULT_BACKEND = "redis://localhost:6379/1"
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = "Asia/Tehran"
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True

# ===== Queue Configuration =====
CELERY_TASK_QUEUES = (
    Queue("high"),
    Queue("default"),
    Queue("low"),
)
CELERY_TASK_DEFAULT_QUEUE = "default"

# ===== Task Routing =====
CELERY_TASK_ROUTES = {
    "notifications.tasks.send_security_alert": {"queue": "high"},
    "notifications.tasks.send_transactional": {"queue": "default"},
    "notifications.tasks.send_marketing": {"queue": "low"},
}

# ===== Reliability =====
CELERY_WORKER_PREFETCH_MULTIPLIER = 1
CELERY_TASK_TRACK_STARTED = True
CELERY_RESULT_EXPIRES = 3600
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from kombu import Queue`</span> |<span dir='rtl'> «ابزار `Queue` را از `kombu` بیاور». برای تعریف صف‌ها لازم است. </span>|
| <span dir='ltr'>`CELERY_BROKER_URL = "..."`</span> |<span dir='rtl'> «آدرس صف: ردیس، دیتابیس ۰». </span>|
| <span dir='ltr'>`CELERY_RESULT_BACKEND = "..."`</span> |<span dir='rtl'> «آدرس نتیجه: ردیس، دیتابیس ۱». </span>|
| <span dir='ltr'>`CELERY_ACCEPT_CONTENT = ["json"]`</span> |<span dir='rtl'> «فقط JSON». </span>|
| <span dir='ltr'>`CELERY_TASK_SERIALIZER = "json"`</span> |<span dir='rtl'> «تسک‌ها با JSON». </span>|
| <span dir='ltr'>`CELERY_RESULT_SERIALIZER = "json"`</span> |<span dir='rtl'> «نتایج با JSON». </span>|
| <span dir='ltr'>`CELERY_TIMEZONE = "Asia/Tehran"`</span> |<span dir='rtl'> «منطقه زمانی». </span>|
| <span dir='ltr'>`CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True`</span> |<span dir='rtl'> «تلاش مجدد اتصال». </span>|
| <span dir='ltr'>**`CELERY_TASK_QUEUES = (`**</span> |<span dir='rtl'> **«لیست صف‌ها را تعریف کن».** </span>|
| <span dir='ltr'>`Queue("high"),`</span> |<span dir='rtl'> «صف `high`». </span>|
| <span dir='ltr'>`Queue("default"),`</span> |<span dir='rtl'> «صف `default`». </span>|
| <span dir='ltr'>`Queue("low"),`</span> |<span dir='rtl'> «صف `low`». </span>|
| <span dir='ltr'>`)`</span> |<span dir='rtl'> پایان لیست. </span>|
| <span dir='ltr'>`CELERY_TASK_DEFAULT_QUEUE = "default"`</span> |<span dir='rtl'> «اگر تسکی صف مشخص نکرد، به `default` بفرست». </span>|
| <span dir='ltr'>**`CELERY_TASK_ROUTES = {`**</span> |<span dir='rtl'> **«دفترچه‌ی مسیریابی را باز کن».** </span>|
| <span dir='ltr'>`"notifications.tasks.send_security_alert": {"queue": "high"},`</span> |<span dir='rtl'> «تسک `send_security_alert` ← صف `high`». </span>|
| <span dir='ltr'>`"notifications.tasks.send_transactional": {"queue": "default"},`</span> |<span dir='rtl'> «تسک `send_transactional` ← صف `default`». </span>|
| <span dir='ltr'>`"notifications.tasks.send_marketing": {"queue": "low"},`</span> |<span dir='rtl'> «تسک `send_marketing` ← صف `low`». </span>|
| <span dir='ltr'>`}`</span> |<span dir='rtl'> پایان دفترچه. </span>|
| <span dir='ltr'>`CELERY_WORKER_PREFETCH_MULTIPLIER = 1`</span> |<span dir='rtl'> «هر Worker فقط یک تسک در لحظه بردارد» (برای اطمینان از عدم تداخل). </span>|
| <span dir='ltr'>`CELERY_TASK_TRACK_STARTED = True`</span> |<span dir='rtl'> «وضعیت `STARTED` را فعال کن». </span>|
| <span dir='ltr'>`CELERY_RESULT_EXPIRES = 3600`</span> |<span dir='rtl'> «نتایج بعد از ۱ ساعت منقضی شوند». </span>|

</div>

---

### فایل `config/urls.py`

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("notifications/", include("notifications.urls")),
]
```

**تشریح:** (تکرار عمدی)

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from django.contrib import admin`</span> |<span dir='rtl'> «پنل ادمین جنگو را بیاور». </span>|
| <span dir='ltr'>`from django.urls import path, include`</span> |<span dir='rtl'> «`path` برای مسیر، `include` برای وارد کردن URLهای اپ دیگر». </span>|
| <span dir='ltr'>`path("admin/", admin.site.urls),`</span> |<span dir='rtl'> «<span dir='ltr'>`/admin/`</span> ← پنل ادمین». </span>|
| <span dir='ltr'>`path("notifications/", include("notifications.urls")),`</span> |<span dir='rtl'> «<span dir='ltr'>`/notifications/`</span> ← URLهای اپ notifications». </span>|

</div>

---

### فایل `notifications/models.py`

```python
from django.db import models


class Notification(models.Model):
    class Type(models.TextChoices):
        SECURITY = "security", "Security"
        TRANSACTIONAL = "transactional", "Transactional"
        MARKETING = "marketing", "Marketing"

    class Status(models.TextChoices):
        QUEUED = "queued", "Queued"
        SENT = "sent", "Sent"
        EXPIRED = "expired", "Expired"

    notification_type = models.CharField(max_length=20, choices=Type.choices)
    user_id = models.IntegerField()
    message = models.TextField()
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.QUEUED
    )
    created_at = models.DateTimeField(auto_now_add=True)
    sent_at = models.DateTimeField(null=True, blank=True)

    @property
    def queue_name(self):
        return {
            self.Type.SECURITY: "high",
            self.Type.TRANSACTIONAL: "default",
            self.Type.MARKETING: "low",
        }[self.notification_type]

    def __str__(self):
        return f"[{self.notification_type}] user {self.user_id} - {self.status}"
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from django.db import models`</span> |<span dir='rtl'> «ابزار ساخت جدول دیتابیس». </span>|
| <span dir='ltr'>`class Notification(models.Model):`</span> |<span dir='rtl'> «یک جدول به اسم `Notification` بساز». </span>|
| <span dir='ltr'>`class Type(models.TextChoices):`</span> |<span dir='rtl'> «یک enum (شمارش) برای نوع اعلان». </span>|
| <span dir='ltr'>`SECURITY = "security", "Security"`</span> |<span dir='rtl'> «نوع امنیتی. مقدار دیتابیس: `security`، برچسب نمایش: `Security`». </span>|
| <span dir='ltr'>`TRANSACTIONAL = "transactional", "Transactional"`</span> |<span dir='rtl'> «نوع تراکنشی». </span>|
| <span dir='ltr'>`MARKETING = "marketing", "Marketing"`</span> |<span dir='rtl'> «نوع تبلیغاتی». </span>|
| <span dir='ltr'>`class Status(models.TextChoices):`</span> |<span dir='rtl'> «یک enum برای وضعیت اعلان». </span>|
| <span dir='ltr'>`QUEUED = "queued", "Queued"`</span> |<span dir='rtl'> «در صف». </span>|
| <span dir='ltr'>`SENT = "sent", "Sent"`</span> |<span dir='rtl'> «ارسال شد». </span>|
| <span dir='ltr'>`EXPIRED = "expired", "Expired"`</span> |<span dir='rtl'> «منقضی شد». </span>|
| <span dir='ltr'>`notification_type = models.CharField(max_length=20, choices=Type.choices)`</span> |<span dir='rtl'> «نوع اعلان. فقط مقادیر enum مجازند». </span>|
| <span dir='ltr'>`user_id = models.IntegerField()`</span> |<span dir='rtl'> «شماره کاربر. یک عدد صحیح». </span>|
| <span dir='ltr'>`message = models.TextField()`</span> |<span dir='rtl'> «متن اعلان. `TextField` برای متن بلند». </span>|
| <span dir='ltr'>`status = models.CharField(max_length=10, choices=Status.choices, default=Status.QUEUED)`</span> |<span dir='rtl'> «وضعیت. پیش‌فرض `queued`». </span>|
| <span dir='ltr'>`created_at = models.DateTimeField(auto_now_add=True)`</span> |<span dir='rtl'> «زمان ساخت. خودکار پر می‌شود». </span>|
| <span dir='ltr'>`sent_at = models.DateTimeField(null=True, blank=True)`</span> |<span dir='rtl'> «زمان ارسال. الان خالی است؛ بعداً پر می‌شود». </span>|
| <span dir='ltr'>**`@property`**</span> |<span dir='rtl'> **دکوراتور.** یعنی «این متد را مثل یک ویژگی (attribute) صدا بزن». یعنی به‌جای <span dir='ltr'>`notification.queue_name()`</span>، می‌نویسیم `notification.queue_name`. </span>|
| <span dir='ltr'>`def queue_name(self):`</span> |<span dir='rtl'> «یک متد تعریف کن که اسم صف را برمی‌گرداند». </span>|
| <span dir='ltr'>`return {`</span> |<span dir='rtl'> «یک دیکشنری برگردان». </span>|
| <span dir='ltr'>`self.Type.SECURITY: "high",`</span> |<span dir='rtl'> «اگر نوع امنیتی بود ← `high`». </span>|
| <span dir='ltr'>`self.Type.TRANSACTIONAL: "default",`</span> |<span dir='rtl'> «اگر تراکنشی بود ← `default`». </span>|
| <span dir='ltr'>`self.Type.MARKETING: "low",`</span> |<span dir='rtl'> «اگر تبلیغاتی بود ← `low`». </span>|
| <span dir='ltr'>`}[self.notification_type]`</span> |<span dir='rtl'> «دیکشنری را با کلید `notification_type` جستجو کن». </span>|
| <span dir='ltr'>`def __str__(self):`</span> |<span dir='rtl'> «متد نمایش». </span>|
| <span dir='ltr'>`return f"[{self.notification_type}] user {self.user_id} - {self.status}"`</span> |<span dir='rtl'> «مثلاً <span dir='ltr'>`[security] user 1 - sent`</span>». </span>|

</div>

**نکته‌ی مهم:** <span dir='ltr'>`@property`</span> به ما اجازه می‌دهد در قالب HTML بنویسیم <span dir='ltr'>`{{ n.queue_name }}`</span> بدون پرانتز. اگر <span dir='ltr'>`@property`</span> نبود، باید <span dir='ltr'>`{{ n.queue_name() }}`</span> می‌نوشتیم که در قالب جنگو کار نمی‌کند.

---

### فایل `notifications/tasks.py`

```python
import time
from datetime import datetime

from celery import shared_task
from django.utils import timezone

from .models import Notification


def _log(prefix, notif):
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"\n>>> [{ts}] [{prefix}] Processing notification #{notif.id} "
          f"(user {notif.user_id}): {notif.message}")


def _mark_sent(notif):
    notif.status = Notification.Status.SENT
    notif.sent_at = timezone.now()
    notif.save()
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"<<<span [{ts}] [{notif.queue_name.upper()}] Notification #{notif.id} SENT\n")


@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3)
def send_security_alert(self, notification_id):
    notif = Notification.objects.get(id=notification_id)
    _log("HIGH", notif)
    time.sleep(2)
    _mark_sent(notif)
    return f"Security alert sent to user {notif.user_id}"


@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3)
def send_transactional(self, notification_id):
    notif = Notification.objects.get(id=notification_id)
    _log("DEFAULT", notif)
    time.sleep(2)
    _mark_sent(notif)
    return f"Transactional notification sent to user {notif.user_id}"


@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3)
def send_marketing(self, notification_id):
    notif = Notification.objects.get(id=notification_id)
    _log("LOW", notif)
    time.sleep(3)
    _mark_sent(notif)
    return f"Marketing notification sent to user {notif.user_id}"
```

**تشریح خط به خط:**

**قسمت importها:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`import time`</span> |<span dir='rtl'> «ابزار `time` برای `sleep`». </span>|
| <span dir='ltr'>`from datetime import datetime`</span> |<span dir='rtl'> «ابزار `datetime` برای گرفتن زمان فعلی». </span>|
| <span dir='ltr'>`from celery import shared_task`</span> |<span dir='rtl'> «دکوراتور تسک». </span>|
| <span dir='ltr'>`from django.utils import timezone`</span> |<span dir='rtl'> «زمان با منطقه‌ی زمانی». </span>|
| <span dir='ltr'>`from .models import Notification`</span> |<span dir='rtl'> «مدل اعلان». </span>|

</div>

**تابع <span dir='ltr'>`_log`</span> (خط تیره در اول اسم یعنی «تابع داخلی، از بیرون صدا نزن»):**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`def _log(prefix, notif):`</span> |<span dir='rtl'> «یک تابع تعریف کن به اسم <span dir='ltr'>`_log`</span> که یک `prefix` (پیشوند مثل `HIGH`) و یک `notif` (اعلان) می‌گیرد». </span>|
| <span dir='ltr'>`ts = datetime.now().strftime("%H:%M:%S")`</span> |<span dir='rtl'> «زمان فعلی را به فرمت <span dir='ltr'>`HH:MM:SS`</span> بگیر». مثلاً <span dir='ltr'>`18:15:13`</span>. </span>|
| <span dir='ltr'>`print(f"\n>>> [{ts}] [{prefix}] Processing notification #{notif.id} (user {notif.user_id}): {notif.message}")`</span> |<span dir='rtl'> «چاپ کن: خط جدید + <span dir='ltr'>`>>>`</span> + زمان + پیشوند + شماره اعلان + کاربر + متن اعلان». این فقط برای دیدن در ترمینال است. </span>|

</div>

**تابع <span dir='ltr'>`_mark_sent`</span>:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`def _mark_sent(notif):`</span> |<span dir='rtl'> «تابع کمکی: اعلان را به‌عنوان ارسال‌شده علامت بزن». </span>|
| <span dir='ltr'>`notif.status = Notification.Status.SENT`</span> |<span dir='rtl'> «وضعیت را `sent` کن». </span>|
| <span dir='ltr'>`notif.sent_at = timezone.now()`</span> |<span dir='rtl'> «زمان ارسال را الان بگذار». </span>|
| <span dir='ltr'>`notif.save()`</span> |<span dir='rtl'> «ذخیره در دیتابیس». </span>|
| <span dir='ltr'>`ts = ...`</span> |<span dir='rtl'> «زمان فعلی». </span>|
| <span dir='ltr'>`print(f"<<<span [{ts}] [{notif.queue_name.upper()}] Notification #{notif.id} SENT\n")`</span> |<span dir='rtl'> «چاپ کن: <span dir='ltr'>`<<<`</span> (یعنی تمام شد) + زمان + اسم صف (بزرگ) + شماره اعلان + SENT». </span>|

</div>

**سه تسک:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3)`</span> |<span dir='rtl'> **دکوراتور تسک.** <span dir='ltr'>`bind=True`</span> ← <span dir='ltr'>`self`</span> به `self.request` دسترسی دارد. <span dir='ltr'>`autoretry_for=(Exception,)`</span> ← هر خطایی ← <span dir='ltr'>retry</span>. <span dir='ltr'>`max_retries=3`</span> ← حداکثر ۳ بار. **(تکرار عمدی از درس ۴ و ۵.)** </span>|
| <span dir='ltr'>`def send_security_alert(self, notification_id):`</span> |<span dir='rtl'> «تسک امنیتی. ورودی: `notification_id`». </span>|
| <span dir='ltr'>`notif = Notification.objects.get(id=notification_id)`</span> |<span dir='rtl'> «اعلان را از دیتابیس بگیر». </span>|
| <span dir='ltr'>`_log("HIGH", notif)` </span>|<span dir='rtl'> «چاپ: <span dir='ltr'>`[HIGH] Processing...`</span>». </span>|
| <span dir='ltr'>`time.sleep(2)` </span>|<span dir='rtl'> «۲ ثانیه صبر کن (شبیه‌سازی ارسال واقعی)». </span>|
| <span dir='ltr'>`_mark_sent(notif)` </span>|<span dir='rtl'> «علامت بزن که ارسال شد». </span>|
| <span dir='ltr'>`return f"..."` </span>|<span dir='rtl'> «نتیجه را برگردان». </span>|

</div>

**چرا زمان‌ها فرق دارند؟**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`send_security_alert`</span>: ۲ ثانیه (سریع، چون فوری)</span> <br>
<span dir='rtl'>• <span dir='ltr'>`send_transactional`</span>: ۲ ثانیه (معمولی)</span> <br>
<span dir='rtl'>• <span dir='ltr'>`send_marketing`</span>: ۳ ثانیه (کندتر، چون کم‌اهمیت)</span> <br>

</div>

این تفاوت زمان، **مصنوعی** است تا در تست بتوانیم نشان دهیم که marketing کندتر از security است و اولویت‌بندی چه اثری دارد.

---

### فایل `notifications/views.py`

```python
from celery.result import AsyncResult
from django.http import JsonResponse
from django.shortcuts import render, redirect

from .models import Notification
from .tasks import send_security_alert, send_transactional, send_marketing


def dashboard(request):
    if request.method == "POST":
        action = request.POST.get("action")

        if action == "security":
            notif = Notification.objects.create(
                notification_type=Notification.Type.SECURITY,
                user_id=1,
                message="Suspicious login detected",
            )
            send_security_alert.delay(notif.id)

        elif action == "transactional":
            notif = Notification.objects.create(
                notification_type=Notification.Type.TRANSACTIONAL,
                user_id=1,
                message="Your order #1234 is confirmed",
            )
            send_transactional.delay(notif.id)

        elif action == "marketing":
            for i in range(5):
                notif = Notification.objects.create(
                    notification_type=Notification.Type.MARKETING,
                    user_id=i + 1,
                    message=f"Special offer #{i + 1}",
                )
                send_marketing.apply_async(args=[notif.id], expires=3600)

        return redirect("dashboard")

    notifications = Notification.objects.all().order_by("-created_at")[:20]
    return render(request, "notifications/dashboard.html", {
        "notifications": notifications
    })


def notifications_json(request):
    notifications = list(
        Notification.objects.all()
        .order_by("-created_at")[:20]
        .values("id", "notification_type", "user_id", "status", "created_at")
    )
    return JsonResponse({"notifications": notifications})
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from celery.result import AsyncResult`</span> |<span dir='rtl'> «برای خواندن وضعیت تسک (اینجا استفاده نمی‌شود ولی برای کامل بودن)». </span>|
| <span dir='ltr'>`from django.http import JsonResponse`</span> |<span dir='rtl'> «پاسخ JSON به مرورگر». </span>|
| <span dir='ltr'>`from django.shortcuts import render, redirect`</span> |<span dir='rtl'> «`render` = نمایش قالب، `redirect` = انتقال». </span>|
| <span dir='ltr'>`from .models import Notification`</span> |<span dir='rtl'> «مدل اعلان». </span>|
| <span dir='ltr'>`from .tasks import send_security_alert, ...`</span> |<span dir='rtl'> «سه تسک». </span>|
| <span dir='ltr'>`def dashboard(request):`</span> |<span dir='rtl'> «ویو داشبورد». </span>|
| <span dir='ltr'>`if request.method == "POST":`</span> |<span dir='rtl'> «اگر فرم submit شده». </span>|
| <span dir='ltr'>`action = request.POST.get("action")`</span> |<span dir='rtl'> «ببین کدام دکمه کلیک شده (<span dir='ltr'>`security`</span>، <span dir='ltr'>`transactional`</span>، یا `marketing`)». </span>|
| <span dir='ltr'>`if action == "security":`</span> |<span dir='rtl'> «اگر دکمه‌ی امنیتی». </span>|
| <span dir='ltr'>`notif = Notification.objects.create(...)`</span> |<span dir='rtl'> «یک اعلان امنیتی در دیتابیس بساز». </span>|
| <span dir='ltr'>`send_security_alert.delay(notif.id)`</span> |<span dir='rtl'> **«تسک را به صف بفرست».** به‌خاطر `task_routes`، به‌طور خودکار به صف `high` می‌رود. </span>|
| <span dir='ltr'>`elif action == "transactional":`</span> |<span dir='rtl'> «اگر تراکنشی». </span>|
| <span dir='ltr'>`notif = Notification.objects.create(...)`</span> |<span dir='rtl'> «اعلان بساز». </span>|
| <span dir='ltr'>`send_transactional.delay(notif.id)`</span> |<span dir='rtl'> «به صف بفرست ← صف `default`». </span>|
| <span dir='ltr'>`elif action == "marketing":`</span> |<span dir='rtl'> «اگر تبلیغاتی». </span>|
| <span dir='ltr'>`for i in range(5):`</span> |<span dir='rtl'> «۵ بار حلقه بزن (یعنی ۵ اعلان تبلیغاتی)». </span>|
| <span dir='ltr'>`notif = Notification.objects.create(...)`</span> |<span dir='rtl'> «اعلان بساز». </span>|
| <span dir='ltr'>`send_marketing.apply_async(args=[notif.id], expires=3600)`</span> |<span dir='rtl'> **«به صف بفرست با `expires=3600`».** یعنی اگر تا یک ساعت اجرا نشد، منقضی شود. **چرا `apply_async` و نه <span dir='ltr'>`.delay()`</span>؟** چون `expires` را باید پاس بدهیم. </span>|
| <span dir='ltr'>`return redirect("dashboard")`</span> |<span dir='rtl'> «داشبورد را دوباره بارگذاری کن». </span>|
| <span dir='ltr'>`notifications = ...`</span> |<span dir='rtl'> «۲۰ اعلان آخر را بگیر، جدیدترین اول». </span>|
| <span dir='ltr'>`return render(...)`</span> |<span dir='rtl'> «داشبورد را با لیست نمایش بده». </span>|
| <span dir='ltr'>`def notifications_json(request):`</span> |<span dir='rtl'> «ویوی JSON برای polling خودکار (هر ۲ ثانیه صفحه به‌روز می‌شود)». </span>|
| <span dir='ltr'>`notifications = list(...)`</span> |<span dir='rtl'> «لیست اعلان‌ها را به شکل دیکشنری بگیر». <span dir='ltr'>`.values(...)`</span> فقط ستون‌های مشخص را برمی‌گرداند. </span>|
| <span dir='ltr'>`return JsonResponse(...)`</span> |<span dir='rtl'> «به JSON تبدیل و برگردان». </span>|

</div>

---

### فایل `notifications/urls.py`

```python
from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("json/", views.notifications_json, name="notifications_json"),
]
```

**تشریح:** (تکرار عمدی)

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from django.urls import path`</span> |<span dir='rtl'> «تابع `path`». </span>|
| <span dir='ltr'>`from . import views`</span> |<span dir='rtl'> «ویوها». </span>|
| <span dir='ltr'>`path("", views.dashboard, name="dashboard")`</span> |<span dir='rtl'> «<span dir='ltr'>`/notifications/`</span> ← داشبورد». </span>|
| <span dir='ltr'>`path("json/", views.notifications_json, name="notifications_json")`</span> |<span dir='rtl'> «<span dir='ltr'>`/notifications/json/`</span> ← API JSON». </span>|

</div>

---

### فایل `templates/notifications/dashboard.html`

```html
<!DOCTYPE html>
<html>
<head>
  <title>Priority Notifications</title>
  <style>
    body { font-family: sans-serif; max-width: 900px; margin: 40px auto; padding: 20px; }
    .actions { display: flex; gap: 15px; margin-bottom: 30px; flex-wrap: wrap; }
    .action-card { flex: 1; min-width: 200px; padding: 20px; border-radius: 8px; }
    .security { background: #f8d7da; }
    .transactional { background: #fff3cd; }
    .marketing { background: #d4edda; }
    button { padding: 12px 24px; border: none; border-radius: 4px; cursor: pointer; font-size: 1em; margin-top: 10px; width: 100%; color: white; }
    .security button { background: #dc3545; }
    .transactional button { background: #f0ad4e; }
    .marketing button { background: #28a745; }
    table { width: 100%; border-collapse: collapse; margin-top: 20px; }
    th, td { padding: 10px; border-bottom: 1px solid #ddd; text-align: left; }
    th { background: #f5f5f5; }
    .badge { padding: 2px 8px; border-radius: 12px; font-size: 0.85em; }
    .badge.security { background: #dc3545; color: white; }
    .badge.transactional { background: #f0ad4e; color: white; }
    .badge.marketing { background: #28a745; color: white; }
    .badge.queued { background: #6c757d; color: white; }
    .badge.sent { background: #28a745; color: white; }
    code { background: #f0f0f0; padding: 2px 6px; border-radius: 3px; }
  </style>
</head>
<body>
  <h1>Priority Notification System</h1>
  <p>Each notification type goes to a different queue. Watch the terminals.</p>

  <div class="actions">
    <div class="action-card security">
      <strong>🚨 Security Alert</strong>
      <p>Queue: <code>high</code></p>
      <form method="post">
        {% csrf_token %}
        <input type="hidden" name="action" value="security">
        <button type="submit">Send Security Alert</button>
      </form>
    </div>

    <div class="action-card transactional">
      <strong>📦 Transactional</strong>
      <p>Queue: <code>default</code></p>
      <form method="post">
        {% csrf_token %}
        <input type="hidden" name="action" value="transactional">
        <button type="submit">Send Transactional</button>
      </form>
    </div>

    <div class="action-card marketing">
      <strong>📢 Marketing (×5)</strong>
      <p>Queue: <code>low</code></p>
      <form method="post">
        {% csrf_token %}
        <input type="hidden" name="action" value="marketing">
        <button type="submit">Send 5 Marketing</button>
      </form>
    </div>
  </div>

  <h2>Recent Notifications</h2>
  <table>
    <thead>
      <tr><th>ID</th><th>Type</th><th>Queue</th><th>User</th><th>Status</th><th>Created</th></tr>
    </thead>
    <tbody id="notif-body">
      {% for n in notifications %}
        <tr>
          <td>{{ n.id }}</td>
          <td><span class="badge {{ n.notification_type }}">{{ n.notification_type }}</span></td>
          <td><code>{{ n.queue_name }}</code></td>
          <td>{{ n.user_id }}</td>
          <td><span class="badge {{ n.status }}">{{ n.status }}</span></td>
          <td>{{ n.created_at|date:"H:i:s" }}</td>
        </tr>
      {% endfor %}
    </tbody>
  </table>

  <script>
    setInterval(async () => {
      const res = await fetch("/notifications/json/");
      const data = await res.json();
      const tbody = document.getElementById("notif-body");
      tbody.innerHTML = data.notifications.map(n => `
        <tr>
          <td>${n.id}</td>
          <td><span class="badge ${n.notification_type}">${n.notification_type}</span></td>
          <td><code>${n.notification_type === 'security' ? 'high' : n.notification_type === 'transactional' ? 'default' : 'low'}</code></td>
          <td>${n.user_id}</td>
          <td><span class="badge ${n.status}">${n.status}</span></td>
          <td>${new Date(n.created_at).toLocaleTimeString()}</td>
        </tr>
      `).join("");
    }, 2000);
  </script>
</body>
</html>
```

**تشریح خط به خط (فقط بخش‌های مهم):**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`<style>...</style>`</span> |<span dir='rtl'> «CSS برای ظاهر». </span>|
| <span dir='ltr'>`.security { background: #f8d7da; }`</span> |<span dir='rtl'> «کارت امنیتی: پس‌زمینه‌ی قرمز کم‌رنگ». </span>|
| <span dir='ltr'>`.transactional { background: #fff3cd; }`</span> |<span dir='rtl'> «کارت تراکنشی: زرد کم‌رنگ». </span>|
| <span dir='ltr'>`.marketing { background: #d4edda; }`</span> |<span dir='rtl'> «کارت تبلیغاتی: سبز کم‌رنگ». </span>|
| <span dir='ltr'>`<div class="actions">`</span> |<span dir='rtl'> «جعبه‌ی سه دکمه». </span>|
| <span dir='ltr'>`<form method="post">`</span> |<span dir='rtl'> «فرم POST». </span>|
| <span dir='ltr'>`{% csrf_token %}`</span> |<span dir='rtl'> «توکن امنیتی — بدون این، جنگو POST را رد می‌کند». </span>|
| <span dir='ltr'>`<input type="hidden" name="action" value="security">`</span> |<span dir='rtl'> «یک فیلد مخفی که می‌گوید کدام دکمه کلیک شده». </span>|
| <span dir='ltr'>`<button type="submit">Send Security Alert</button>`</span> |<span dir='rtl'> «دکمه‌ی ارسال». </span>|
| <span dir='ltr'>`{% for n in notifications %}`</span> |<span dir='rtl'> «حلقه روی اعلان‌ها». </span>|
| <span dir='ltr'>`<span class="badge {{ n.notification_type }}">`</span> |<span dir='rtl'> «برچسب رنگی بر اساس نوع». </span>|
| <span dir='ltr'>`<code>{{ n.queue_name }}</code>`</span> |<span dir='rtl'> «اسم صف: با <span dir='ltr'>`@property`</span>، بدون پرانتز». </span>|
| <span dir='ltr'>`<script>`</span> |<span dir='rtl'> «جاوااسکریپت برای به‌روزرسانی خودکار». </span>|
| <span dir='ltr'>`setInterval(async () => { ... }, 2000)`</span> |<span dir='rtl'> «هر ۲۰۰۰ میلی‌ثانیه (۲ ثانیه) یک‌بار تابع را اجرا کن». </span>|
| <span dir='ltr'>`fetch("/notifications/json/")`</span> |<span dir='rtl'> «درخواست به API». </span>|
| <span dir='ltr'>`tbody.innerHTML = data.notifications.map(...).join("")`</span> |<span dir='rtl'> «جدول را با داده‌های جدید بازسازی کن». </span>|
| <span dir='ltr'>`${n.notification_type === 'security' ? 'high' : ...}`</span> |<span dir='rtl'> «اگر نوع <span dir='ltr'>security</span> ← <span dir='ltr'>high</span>، اگر <span dir='ltr'>transactional</span> ← <span dir='ltr'>default</span>، وگرنه low». این یک **عملگر سه‌تایی** است: `شرط ? اگر_درست : اگر_غلط`. </span>|

</div>

---

## 🧪 بخش ۸: عیب‌یابی

### مشکل ۱: Worker فقط <span dir='ltr'>`[queues] .> celery`</span> را نشان می‌دهد

**علت:** `CELERY_TASK_QUEUES` را تعریف نکرده‌ای، یا <span dir='ltr'>`-Q`</span> را در دستور Worker نداده‌ای.

**راه‌حل:** مطمئن شو `CELERY_TASK_QUEUES` در `settings.py` هست. دستور Worker را با <span dir='ltr'>`-Q high`</span> (یا هر صف) بزن.

### مشکل ۲: تسک به صف اشتباه می‌رود

**علت:** `CELERY_TASK_ROUTES` اشتباه است، یا نام تسک اشتباه نوشته شده.

**راه‌حل:** مطمئن شو نام تسک **دقیقاً** با مسیر فایل + اسم تابع یکی است. مثلاً `notifications.tasks.send_security_alert`.

### مشکل ۳: `Send Security Alert` در worker_low هم اجرا می‌شود

**علت:** Worker را با <span dir='ltr'>`-Q high,default,low`</span> راه انداختی، یا <span dir='ltr'>`-Q`</span> را نداد.

**راه‌حل:** worker_low را با <span dir='ltr'>`-Q default,low`</span> بزن (بدون `high`).

### مشکل ۴: خطای <span dir='ltr'>`Error 10061 connecting to localhost:6379`</span>

**علت:** Redis خاموش است.

**راه‌حل:** <span dir='ltr'>`memurai-cli ping`</span> ← اگر `PONG` نداد، Redis را روشن کن.

---

## 🧠 بخش ۹: جمع‌بندی و مفاهیم کلیدی

<div align='right' dir='rtl'>

<span dir='rtl'>1. **صف اولویت‌دار** = جدا کردن کارهای فوری از کارهای معمولی، تا فوری‌ها پشت معمولی‌ها گیر نکنند.</span> <br>
<span dir='rtl'>2. **<span dir='ltr'>`CELERY_TASK_QUEUES`</span>** صف‌ها را تعریف می‌کند.</span> <br>
<span dir='rtl'>3. **<span dir='ltr'>`CELERY_TASK_DEFAULT_QUEUE`</span>** صف پیش‌فرض را ست می‌کند.</span> <br>
<span dir='rtl'>4. **<span dir='ltr'>`CELERY_TASK_ROUTES`</span>** نقشه‌ی مسیریابی است: هر تسک ← کدام صف.</span> <br>
<span dir='rtl'>5. **<span dir='ltr'>`worker -Q high`</span>** فقط صف `high` را می‌بیند.</span> <br>
<span dir='rtl'>6. **<span dir='ltr'>`worker -Q default,low`</span>** چند صف را با هم می‌بیند.</span> <br>
<span dir='rtl'>7. **<span dir='ltr'>`priority`</span> در `apply_async`** اولویت داخلی صف را تعیین می‌کند (0 تا 9). فقط وقتی معنا دارد که یک صف چند Worker داشته باشد.</span> <br>
<span dir='rtl'>8. **<span dir='ltr'>`expires`</span> در `apply_async`** می‌گوید «اگر تا این زمان اجرا نشد، منقضی کن». برای تسک‌های تاریخ‌دار (تبلیغات، یادآوری) حیاتی است.</span> <br>
<span dir='rtl'>9. **<span dir='ltr'>`@property`</span>** به ما اجازه می‌دهد یک متد را مثل ویژگی صدا بزنیم: <span dir='ltr'>`n.queue_name`</span> (بدون پرانتز).</span> <br>
<span dir='rtl'>10. **این الگو استاندارد صنعت است** — هر سیستم اعلانی با ترافیک بالا از صف‌های اولویت‌دار استفاده می‌کند.</span> <br>

</div>

---

## ⚠️ بخش ۱۰: نکته‌ی امنیتی

این پروژه از مقادیر پیش‌فرض **توسعه** استفاده می‌کند. برای production:

<div align='center' dir='rtl'>

| تنظیم |<span dir='rtl'> فعلی (dev) </span>|<span dir='rtl'> نیاز production </span>|
|-------|-----------|-----------------|
| <span dir='ltr'>`SECRET_KEY`</span> |<span dir='rtl'> پیش‌فرض </span>|<span dir='rtl'> در <span dir='ltr'>`.env`</span> </span>|
| <span dir='ltr'>`DEBUG`</span> | <span dir='ltr'>`True` | <span dir='ltr'>`False`</span> |
| <span dir='ltr'>`ALLOWED_HOSTS`</span> |<span dir='rtl'> پیش‌فرض </span>|<span dir='rtl'> دامنه‌ی واقعی </span>|
|<span dir='rtl'> احراز هویت Redis </span>|<span dir='rtl'> ندارد </span>|<span dir='rtl'> رمز + <span dir='ltr'>`bind 127.0.0.1`</span> </span>|
|<span dir='rtl'> احراز هویت کاربر </span>|<span dir='rtl'> ندارد </span>| <span dir='ltr'>`login_required`</span> |

</div>

**کجا پوشش می‌دهیم:** درس ۲۸ تا ۳۲ (فصل دیپلوی).

---

## ⏭ بخش ۱۱: جلسه بعد

**درس ۰۹ — Dead-Letter Queue و بازیابی تسک‌های شکست‌خورده**

فایل: `fa/09-dead-letter-queue/README.md`

در درس بعد:

<div align='right' dir='rtl'>

<span dir='rtl'>• می‌فهمی <span dir='ltr'>**Dead-Letter Queue (DLQ)**</span> چیست و چرا حیاتی است.</span> <br>
<span dir='rtl'>• یاد می‌گیری چطور تسک‌های شکست‌خورده را در یک صف جدا ذخیره کنی تا بعداً بررسی و retry کنی.</span> <br>
<span dir='rtl'>• با `task_revoke` و Task Signals آشنا می‌شوی.</span> <br>
<span dir='rtl'>• یک پروژه‌ی واقعی: **سیستم پرداخت با DLQ** (تسک‌های ناموفق در DLQ ذخیره می‌شوند تا ادمین بررسی کند).</span> <br>

</div>

**قبل از جلسه بعد:** پروژه `projects/08-priority-notification-system` را یک بار دیگر از صفر بساز و کدها را **خودت تایپ کن** (کپی نکن).
