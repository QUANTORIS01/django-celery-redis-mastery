<div align='right' dir='rtl'>

[🇬🇧 English](/en/05-idempotency-and-acks-late/README.md)

</div>

# درس ۵ — Idempotency و task_acks_late
# (تکرارپذیری امن و اجرای مطمئن)

## 🎯 هدف این درس

در پایان این درس:

<div align='right' dir='rtl'>

<span dir='rtl'>• می‌فهمی **Idempotency** چیست — با مثال‌های روزمره، نه فقط فنی.</span> <br>
<span dir='rtl'>• می‌فهمی چرا در سیستم‌های پرداخت، یک اجرای دوباره یعنی **فاجعه**.</span> <br>
<span dir='rtl'>• با **`task_acks_late`** آشنا می‌شوی و می‌فهمی چطور از گم شدن تسک جلوگیری می‌کند.</span> <br>
<span dir='rtl'>• می‌فهمی **`worker_prefetch_multiplier=1`** چیست و چرا برای پرداخت الزامی است.</span> <br>
<span dir='rtl'>• با **سه لایه‌ی محافظت** در برابر اجرای دوباره آشنا می‌شوی: کلید <span dir='ltr'>idempotency</span>، <span dir='ltr'>`unique constraint`</span>، و `get_or_create`.</span> <br>
<span dir='rtl'>• **خط‌به‌خط** کدهای پروژه ۰۵ را کامل می‌فهمی.</span> <br>
<span dir='rtl'>• می‌فهمی در بازار کار، کجا باید از این الگو استفاده کنی و کجا نه.</span> <br>

</div>

**پیش‌نیاز:** این درس را بعد از درس ۴ بخوان. اگر پروژه ۰۴ را نساختی، برگرد و اول آن را کامل کن.

---

## 📖 بخش ۱: Idempotency چیست؟ (با مثال روزمره)

### یک داستان ساده

تصور کن داری با تلفن همراهت به دوستت پیام می‌دهی: «ساعت ۷ بیا دنبالم». پیام ارسال می‌شود، اما گوشی تو هشدار می‌دهد «ارسال نشد». دوباره می‌فرستی. حالا دوستت **دو پیام یکسان** دریافت می‌کند.

برای پیام متنی، این مشکل بزرگی نیست. اما تصور کن به جای پیام، می‌گفتی: «۱۰۰ هزار تومان برام شارژ کن». اگر پیام دو بار برسد و دو بار اجرا شود، **۲۰۰ هزار تومان** از حسابت کم می‌شود. فاجعه!

<div align='right' dir='rtl'>

<span dir='rtl'>**Idempotency یعنی:** هر عملیات، **مهم نیست چند بار فرستاده شود**، باید **فقط یک بار اثر بگذارد**.</span>

</div>

### تفاوت یک عملیات idempotent و غیر idempotent

<div align='center' dir='rtl'>

| عملیات | Idempotent؟ | چرا؟ |
|--------|-------------|------|
|<span dir='rtl'> «حساب من را روی ۱,۰۰۰,۰۰۰ تومان تنظیم کن» </span>|<span dir='rtl'> ✅ بله </span>|<span dir='rtl'> دو بار اجرا کنی، باز هم ۱,۰۰۰,۰۰۰ است </span>|
|<span dir='rtl'> «۱۰۰,۰۰۰ تومان به حساب من اضافه کن» </span>|<span dir='rtl'> ❌ نه </span>|<span dir='rtl'> دو بار اجرا کنی، ۲۰۰,۰۰۰ اضافه می‌شود </span>|
|<span dir='rtl'> «در را باز کن» </span>|<span dir='rtl'> ✅ بله </span>|<span dir='rtl'> دو بار باز کنی، باز هم باز است </span>|
|<span dir='rtl'> «در را ۱۰ درجه باز کن» </span>|<span dir='rtl'> ❌ نه </span>|<span dir='rtl'> دو بار اجرا کنی، ۲۰ درجه باز می‌شود </span>|
|<span dir='rtl'> «این فایل را با این محتوا ذخیره کن» </span>|<span dir='rtl'> ✅ بله </span>|<span dir='rtl'> دو بار ذخیره، محتوا یکی است </span>|
|<span dir='rtl'> «این خط را به فایل اضافه کن» </span>|<span dir='rtl'> ❌ نه </span>|<span dir='rtl'> دو بار اضافه می‌شود، دو خط می‌شود </span>|

</div>

### چرا این مفهوم در Celery حیاتی است؟

خود Celery **تضمین نمی‌کند** که تسک دقیقاً یک بار اجرا شود. دلایل متعدد:

<div align='right' dir='rtl'>

<span dir='rtl'>1. **Retry بعد از خطا:** اگر تسک شکست بخورد، Celery دوباره اجرایش می‌کند. شاید تلاش اول **واقعاً انجام شده بود** ولی نتیجه ذخیره نشد.</span> <br>
<span dir='rtl'>2. **کرش Worker:** اگر Worker وسط کار کرش کند، پیام ممکن است به Worker دیگری تحویل داده شود.</span> <br>
<span dir='rtl'>3. **`visibility_timeout`:** اگر تسک بیشتر از این زمان طول بکشد، Redis فرض می‌کند Worker مرده و تسک را دوباره تحویل می‌دهد.</span> <br>
<span dir='rtl'>4. **پیش‌واکشی (prefetch):** Worker چند تسک را از قبل می‌گیرد. اگر کرش کند، همه دوباره تحویل داده می‌شوند.</span> <br>

</div>

**نتیجه:** ما باید تسک‌ها را طوری بنویسیم که **حتی اگر چند بار اجرا شوند، فقط یک اثر بگذارند**. این همان idempotency است.

---

## 📖 بخش ۲: سه لایه‌ی محافظت در برابر اجرای دوباره

در سیستم‌های واقعی، ما از **سه لایه** به‌طور همزمان استفاده می‌کنیم. هر لایه به‌تنهایی ناقص است، ولی با هم یک سپر قوی می‌سازند.

### لایه ۱: Idempotency Key (کلید یکتا برای هر تلاش)

تصور کن یک کد پیگیری برای هر پرداخت. اگر همان کد دوباره بیاید، سیستم می‌فهمد این تکرار است.

در پروژه ۰۵، ما یک `UUID` تولید می‌کنیم و به هر تلاش پرداخت می‌دهیم:

```python
idempotency_key = str(uuid.uuid4())
```

این کلید در دیتابیس ذخیره می‌شود. قبل از هر پردازش، چک می‌کنیم که آیا این کلید قبلاً دیده شده یا نه.

### لایه ۲: `unique=True` (تضمین دیتابیسی)

حتی اگر منطق پایتون ما باگ داشته باشد و اشتباهاً دو بار چک کند، **دیتابیس** به‌عنوان آخرین خط دفاع عمل می‌کند:

```python
idempotency_key = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
```

<div align='right' dir='rtl'>

<span dir='rtl'>`unique=True` یعنی حتی اگر دو Worker **همزمان** تلاش کنند دو رکورد با یک کلید بسازند، دیتابیس یکی را رد می‌کند. این **تضمین اتمیک** است.</span>

</div>

### لایه ۳: `get_or_create` (عملیات atomic)

<div align='right' dir='rtl'>

<span dir='rtl'>`get_or_create` یک ابزار جنگوئه که **همه‌یا‌هیچ** عمل می‌کند: یا رکورد موجود را برمی‌گرداند، یا یکی جدید می‌سازد — بدون race condition.</span>

</div>

```python
attempt, created = PaymentAttempt.objects.get_or_create(
    idempotency_key=idempotency_key,
    defaults={"order": order, "success": True},
)
```

اگر `created=True` باشد، رکورد جدید ساخته شد. اگر `False` باشد، رکورد قبلاً وجود داشته.

### چرا هر سه لایه؟

<div align='center' dir='rtl'>

| لایه | چه چیزی را حل می‌کند | اگر نباشد چه می‌شود؟ |
|------|----------------------|----------------------|
| <span dir='ltr'>Idempotency Key</span> |<span dir='rtl'> منطق برنامه تشخیص تکرار </span>|<span dir='rtl'> هر بار پردازش کامل انجام می‌شود </span>|
| <span dir='ltr'>`unique=True`</span> |<span dir='rtl'> تضمین در سطح دیتابیس </span>|<span dir='rtl'> اگر race condition پیش بیاید، دو رکورد ساخته می‌شود </span>|
| <span dir='ltr'>`get_or_create`</span> |<span dir='rtl'> عملیات atomic بدون race </span>|<span dir='rtl'> دو Worker همزمان، یکی خطای Integrity می‌گیرد </span>|

</div>

---

## 📖 بخش ۳: `task_acks_late` — جلوگیری از گم شدن تسک

<div align='right' dir='rtl'>

### <span dir='rtl'>ACK چیست؟ (به زبان خیلی ساده)</span>

</div>

وقتی Worker یک تسک را از صف برمی‌دارد، باید به صف بگوید «تسک را گرفتم». این پیام را <span dir='ltr'>**ACK**</span> (Acknowledge) می‌گویند.

تصور کن پیک یک بسته را از انبار می‌گیرد. انباردار دو راه دارد:

**راه اول (ACK زودهنگام):** پیک همان لحظه که بسته را گرفت، امضا می‌زند «گرفتم، از انبار حذف کن». حالا اگر پیک در راه تصادف کند، بسته گم می‌شود. **انبار هم دیگر نسخه‌ای ندارد.**

**راه دوم (ACK دیرهنگام):** پیک بسته را می‌گیرد، به مقصد می‌رساند، و **بعد** امضا می‌زند «تحویل دادم». اگر پیک در راه تصادف کند، انبار می‌داند بسته تحویل نشده و یکی دیگر می‌فرستد.

<div align='right' dir='rtl'>

<span dir='rtl'>Celery به‌طور پیش‌فرض **راه اول** را انتخاب می‌کند (`acks_early`). برای پرداخت و موجودی، ما **راه دوم** را می‌خواهیم.</span>

</div>

### فعال‌سازی `acks_late`

در `settings.py`:

```python
CELERY_TASK_ACKS_LATE = True
```

**حالا چه اتفاقی می‌افتد؟**

<div align='right' dir='rtl'>

<span dir='rtl'>1. Worker تسک را از صف می‌گیرد، ولی **پیام ACK نمی‌فرستد**.</span> <br>
<span dir='rtl'>2. تسک را اجرا می‌کند.</span> <br>
<span dir='rtl'>3. اگر موفق شد، **حالا** ACK می‌فرستد و پیام از صف حذف می‌شود.</span> <br>
<span dir='rtl'>4. اگر Worker کرش کرد **قبل از ACK**، صف پیام را نگه می‌دارد و به Worker دیگری می‌دهد.</span> <br>

</div>

### ⚠️ هشدار مهم

<div align='right' dir='rtl'>

<span dir='rtl'>`acks_late` به‌تنهایی **کافی نیست**! اگر تسک بیشتر از <span dir='ltr'>`visibility_timeout`</span> Redis طول بکشد، Redis فرض می‌کند Worker مرده و تسک را **دوباره تحویل می‌دهد** — در حالی که Worker اول هنوز در حال اجراست. نتیجه: **دو اجرای همزمان**.</span>

</div>

**راه‌حل:** همیشه `acks_late` را با **idempotency** ترکیب کن. اگر تسک دوباره اجرا شد، به لطف idempotency فقط یک بار اثر می‌گذارد.

---

## 📖 بخش ۴: `worker_prefetch_multiplier=1` — جلوگیری از پیش‌واکشی خطرناک

### پیش‌واکشی (Prefetch) چیست؟

به‌طور پیش‌فرض، هر Worker در لحظه **چندین تسک** را از صف می‌گیرد تا اگر یکی تمام شد، سریع سراغ بعدی برود. این برای کارایی خوب است.

اما برای پرداخت، این **خطرناک** است:

تصور کن یک <span dir='ltr'>Worker</span> ۱۰ تسک پرداخت را پیش‌واکشی می‌کند. ناگهان کرش می‌کند. هر ۱۰ تسک باید دوباره تحویل داده شوند. حالا اگر هر ۱۰ تسک **قبلاً شروع شده بودند** (ولی هنوز ACK نشده بودند)، ممکن است ۱۰ پرداخت تکراری انجام شود.

**راه‌حل:** `worker_prefetch_multiplier=1`

```python
CELERY_WORKER_PREFETCH_MULTIPLIER = 1
```

**معنی:** هر Worker **فقط یک تسک در لحظه** برمی‌دارد. صبر می‌کند تا تسک فعلی تمام شود، بعد سراغ بعدی می‌رود.

**هزینه:** کارایی کمی کمتر (چون Worker بین تسک‌ها کمی بیکار است). اما برای پرداخت، این هزینه ارزشش را دارد.

<div align='right' dir='rtl'>

### <span dir='rtl'>`task_reject_on_worker_lost`</span>

</div>

```python
CELERY_TASK_REJECT_ON_WORKER_LOST = True
```

**معنی:** اگر Worker به‌طور ناگهانی از بین رفت (مثلاً برق قطع شد)، تسک را **رد کن** و به صف برگردان. این با `acks_late` هماهنگ است.

---

## 📖 بخش ۵: <span dir='ltr'>`transaction.atomic()`</span> — همه‌یا‌هیچ

### مفهوم تراکنش

تصور کن می‌خواهی از حساب A به حساب B پول منتقل کنی. این دو مرحله دارد:

<div align='right' dir='rtl'>

<span dir='rtl'>1. از حساب A کم کن.</span> <br>
<span dir='rtl'>2. به حساب B اضافه کن.</span> <br>

</div>

اگر مرحله ۱ انجام شد ولی مرحله ۲ خطا داد، **پول از حساب A کم شده اما به حساب B نرسیده**. پول در هوا گم شده!

**تراکنش (Transaction)** یعنی: یا **هر دو** مرحله انجام شوند، یا **هیچ‌کدام**.

در جنگو، با <span dir='ltr'>`transaction.atomic()`</span> این کار را می‌کنیم:

```python
with transaction.atomic():
    attempt, created = PaymentAttempt.objects.get_or_create(...)
    order.status = Order.Status.PAID
    order.save(update_fields=["status"])
```

هر عملیات داخل `with`، یا همه‌شان موفق می‌شوند، یا همه rollback می‌شوند. اگر خطایی رخ دهد، دیتابیس به حالت قبل برمی‌گردد.

---

## 📖 بخش ۶: کِی از این الگو استفاده کنیم؟

این الگو (<span dir='ltr'>Idempotency</span> + <span dir='ltr'>`acks_late`</span> + <span dir='ltr'>`prefetch=1`</span> + <span dir='ltr'>`transaction.atomic`</span>) برای **همه‌ی تسک‌ها** لازم نیست. فقط برای تسک‌هایی که **اجرای دوباره‌شان فاجعه است**.

### 🟢 موارد الزامی

<div align='center' dir='rtl'>

| کاربرد | چرا؟ |
|--------|------|
|<span dir='rtl'> **پرداخت** </span>|<span dir='rtl'> دو بار کم شدن پول = فاجعه |
|<span dir='rtl'> **کاهش موجودی انبار** </span>|<span dir='rtl'> دو بار کم شدن موجودی = فروش یک کالا به دو نفر </span>|
|<span dir='rtl'> **ارسال سفارش به انبار** </span>|<span dir='rtl'> دو بار ارسال = دو بسته به یک مشتری </span>|
|<span dir='rtl'> **انتقال پول بین حساب‌ها** </span>|<span dir='rtl'> دو بار انتقال = دو برابر پول جابه‌جا شده </span>|
|<span dir='rtl'> **ثبت امتیاز وفاداری** </span>|<span dir='rtl'> دو بار امتیاز = تقلب </span>|
|<span dir='rtl'> **ارسال ایمیل تأییدیه** </span>|<span dir='rtl'> دو بار ایمیل = کاربر گیج می‌شود </span>|
|<span dir='rtl'> **فراخوانی API خارجی که هزینه دارد** </span>|<span dir='rtl'> دو بار فراخوانی = دو بار هزینه </span>|

</div>

### 🔴 مواردی که idempotency ساده کافی است (بدون `acks_late`)

<div align='center' dir='rtl'>

| کاربرد | چرا؟ |
|--------|------|
|<span dir='rtl'> **تولید گزارش PDF** </span>|<span dir='rtl'> دو بار فایل ساختن فقط کمی فضای دیسک مصرف می‌کند </span>|
|<span dir='rtl'> **پردازش تصویر** </span>|<span dir='rtl'> دو بار تغییر اندازه، همان نتیجه </span>|
|<span dir='rtl'> **پاک کردن cache** </span>|<span dir='rtl'> دو بار پاک کردن = یک بار پاک کردن </span>|
|<span dir='rtl'> **لاگ کردن** </span>|<span dir='rtl'> دو لاگ به جای یکی، مشکل جدی نیست </span>|

</div>

### قاعده‌ی طلایی

**اگر اجرای دوباره‌ی تسک باعث «از دست رفتن پول، موجودی، یا اعتبار» می‌شود ← از این الگو استفاده کن.**

اگر فقط «کار اضافه» یا «فایل اضافه» تولید می‌شود ← idempotency ساده کافی است.

---

## 🧪 بخش ۷: تشریح خط‌به‌خط کد پروژه ۰۵

حالا بریم سراغ کد. هر فایل، هر خط، با جزئیات کامل.

### فایل `requirements.txt`

```text
Django==5.0.6
celery==5.4.0
redis>=6.1.0
packaging==24.2
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | توضیح کامل |
|----|------------|
| <span dir='ltr'>`Django==5.0.6`</span> |<span dir='rtl'> فریم‌ورک جنگو، **دقیقاً** نسخه ۵.۰.۶. دو مساوی یعنی «دقیقاً این نسخه، نه کمتر نه بیشتر». چرا دقیق؟ چون اگر نسخه بالاتر نصب شود ممکن است رفتار عوض شود و پروژه خراب شود. </span>|
| <span dir='ltr'>`celery==5.4.0`</span> |<span dir='rtl'> کتابخانه‌ی صف تسک، دقیقاً نسخه ۵.۴.۰. </span>|
| <span dir='ltr'>`redis>=6.1.0`</span> |<span dir='rtl'> کلاینت Redis برای پایتون، **حداقل** نسخه ۶.۱.۰. علامت <span dir='ltr'>`>=`</span> یعنی «۶.۱.۰ یا بالاتر». چرا حداقل و نه دقیق؟ چون Celery (به‌طور دقیق‌تر `kombu` که زیرمجموعه‌اش است) اعلام کرده به نسخه ۶.۱.۰ یا بالاتر نیاز دارد، ولی با نسخه‌های بالاتر هم کار می‌کند. </span>|
| <span dir='ltr'>`packaging==24.2`</span> |<span dir='rtl'> یک کتابخانه‌ی کوچک که `kombu` برای مقایسه‌ی نسخه‌ها استفاده می‌کند. بدون آن، Celery در برخی محیط‌ها بالا نمی‌آید. </span>|

</div>

---

### فایل `config/celery.py` (جدید)

```python
import os
from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

app = Celery("config")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

app.conf.broker_connection_retry_on_startup = True
```

**تشریح خط به خط (کامل، با تکرار عمدی):**

<div align='center' dir='rtl'>

| خط | توضیح کامل |
|----|------------|
| <span dir='ltr'>`import os`</span> |<span dir='rtl'> ماژول `os` را وارد می‌کنیم. `os` مخفف Operating System (سیستم‌عامل) است. کارش دسترسی به **متغیرهای محیطی سیستم‌عامل** است. ما فقط از `os.environ.setdefault` استفاده می‌کنیم. (تکرار: این را در درس ۳ هم گفتیم، اما تکرار می‌کنیم تا در ذهن جا بگیرد.) </span>|
| <span dir='ltr'>`from celery import Celery`</span> |<span dir='rtl'> از پکیج `celery`، فقط کلاس `Celery` را وارد می‌کنیم. `from X import Y` یعنی «از پکیج X، چیز Y را بیاور». این کلاس «مغز» سیستم صف تسک ماست. </span>|
| <span dir='ltr'>`os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")`</span> |<span dir='rtl'> **خط حیاتی.** به پایتون می‌گوییم: «اگر کسی از قبل نگفته فایل تنظیمات جنگو کدام است، از `config.settings` استفاده کن». چرا لازم است؟ چون Celery **قبل از** جنگو بالا می‌آید و باید بداند تنظیمات کجاست. `setdefault` یعنی «اگر این کلید از قبل تنظیم شده، دست نزن. اگر نشده، این مقدار را بگذار». </span>|
| <span dir='ltr'>`app = Celery("config")`</span> |<span dir='rtl'> یک **نمونه** از کلاس Celery می‌سازیم و اسمش را `app` می‌گذاریم. <span dir='ltr'>`"config"`</span> اسم اختیاری است (معمولاً اسم پوشه‌ی پروژه). از این به بعد، هر جا Celery لازم است، از همین `app` استفاده می‌کنیم. </span>|
| <span dir='ltr'>`app.config_from_object("django.conf:settings", namespace="CELERY")`</span> |<span dir='rtl'> به Celery می‌گوییم: «تنظیماتت را از فایل تنظیمات جنگو (`django.conf:settings`) بخوان، ولی فقط آن‌هایی که با پیشوند <span dir='ltr'>`CELERY_`</span> شروع می‌شوند». <span dir='ltr'>`namespace="CELERY"`</span> یعنی این فیلتر. مثلاً `CELERY_BROKER_URL` دیده می‌شود، ولی `MY_VAR` نه. </span>|
| <span dir='ltr'>`app.autodiscover_tasks()`</span> |<span dir='rtl'> **بدون این خط، Celery تسک‌ها را نمی‌شناسد.** به Celery می‌گوییم: «خودت برو در همه‌ی اپ‌های نصب‌شده (مثل `orders`)، دنبال فایل `tasks.py` بگرد و تسک‌های داخلش را ثبت کن». </span>|
| <span dir='ltr'>`app.conf.broker_connection_retry_on_startup = True`</span> |<span dir='rtl'> اگر Worker در شروع نتوانست به <span dir='ltr'>Broker</span> (Redis) وصل شود، به جای کرش کردن، دوباره تلاش کند. این از هشدار `CPendingDeprecationWarning` هم جلوگیری می‌کند. </span>|

</div>

---

### فایل `config/__init__.py` (تغییر فایل موجود)

```python
from .celery import app as celery_app

__all__ = ("celery_app",)
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | توضیح کامل |
|----|------------|
| <span dir='ltr'>`from .celery import app as celery_app`</span> |<span dir='rtl'> از فایل `celery.py` در همین پوشه، شیء `app` را وارد می‌کنیم و در همین‌جا اسمش را `celery_app` می‌گذاریم. نقطه (`.`) یعنی «همین پوشه». `as` یعنی «با این اسم جدید صدایش کن» (به‌جای `app` که خیلی کلی است). </span>|
| <span dir='ltr'>`__all__ = ("celery_app",)`</span> |<span dir='rtl'> یک متغیر استاندارد پایتون. می‌گوید: «وقتی کسی از این ماژول <span dir='ltr'>`import *`</span> کرد، فقط این اسم‌ها را بیاور». **این خط تضمین می‌کند جنگو در همان لحظه‌ی اول بالا آمدن، این فایل را اجرا کند و Celery لود شود.** بدون این خط، Celery هرگز لود نمی‌شود و Worker تسک‌ها را نمی‌شناسد. </span>|

</div>

---

### فایل `config/settings.py` (تغییرات)

**تغییر ۱:** در `INSTALLED_APPS`، این خط را اضافه کن:

```python
"orders",
```

**تشریح:** اپ `orders` را به لیست اپ‌های نصب‌شده اضافه می‌کنیم. بدون این خط، جنگو اپ را نمی‌شناسد، مدل‌ها ساخته نمی‌شوند، و Celery فایل `tasks.py` داخلش را پیدا نمی‌کند.

**تغییر ۲:** در انتهای فایل، این خطوط را اضافه کن:

```python
# ===== Celery Configuration =====
CELERY_BROKER_URL = "redis://localhost:6379/0"
CELERY_RESULT_BACKEND = "redis://localhost:6379/1"
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = "Asia/Tehran"
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True

# ===== Reliability (critical for payments) =====
CELERY_TASK_ACKS_LATE = True
CELERY_WORKER_PREFETCH_MULTIPLIER = 1
CELERY_TASK_REJECT_ON_WORKER_LOST = True

# ===== Task state tracking =====
CELERY_TASK_TRACK_STARTED = True
```

**تشریح خط به خط (کامل):**

<div align='center' dir='rtl'>

| خط | توضیح کامل |
|----|------------|
| <span dir='ltr'>`CELERY_BROKER_URL = "redis://localhost:6379/0"`</span> |<span dir='rtl'> آدرس Broker (صف). <span dir='ltr'>`redis://`</span> یعنی پروتکل (از Redis استفاده می‌کنیم). `localhost` یعنی Redis روی همین کامپیوتر اجراست. `6379` پورت پیش‌فرض Redis. <span dir='ltr'>`/0`</span> یعنی **دیتابیس شماره ۰** (صف تسک‌ها این‌جا نگه‌داری می‌شود). (تکرار از درس ۳ — چون این‌ها پایه‌های حیاتی هستند.) </span>|
| <span dir='ltr'>`CELERY_RESULT_BACKEND = "redis://localhost:6379/1"`</span> |<span dir='rtl'> آدرس Result Backend. مثل بالا، ولی <span dir='ltr'>`/1`</span> یعنی **دیتابیس شماره ۱** (نتیجه تسک‌ها). **جدا از صف** تا قاطی نشوند. </span>|
| <span dir='ltr'>`CELERY_ACCEPT_CONTENT = ["json"]`</span> |<span dir='rtl'> Celery فقط محتوای **JSON** را قبول کند. JSON یک فرمت متنی ساده و امن است. این خط از حملات امنیتی (مثل `pickle` که در پایتون خطرناک است) جلوگیری می‌کند. </span>|
| <span dir='ltr'>`CELERY_TASK_SERIALIZER = "json"`</span> |<span dir='rtl'> تسک‌ها (پیام‌هایی که به صف می‌روند) با فرمت JSON بسته‌بندی شوند. </span>|
| <span dir='ltr'>`CELERY_RESULT_SERIALIZER = "json"`</span> |<span dir='rtl'> نتایج تسک‌ها هم با فرمت JSON ذخیره شوند. </span>|
| <span dir='ltr'>`CELERY_TIMEZONE = "Asia/Tehran"`</span> |<span dir='rtl'> منطقه زمانی Celery. برای تسک‌های زمان‌بندی‌شده (که در درس ۷ می‌بینیم) مهم است. </span>|
| <span dir='ltr'>`CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True`</span> |<span dir='rtl'> اگر Worker در شروع نتوانست به Broker وصل شود، دوباره تلاش کند. </span>|
| <span dir='ltr'>`CELERY_TASK_ACKS_LATE = True`</span> |<span dir='rtl'> **مهم‌ترین خط این پروژه.** تسک را **بعد از موفقیت** تأیید کن، نه قبل از اجرا. اگر Worker کرش کند، تسک گم نمی‌شود و دوباره تحویل داده می‌شود. </span>|
| <span dir='ltr'>`CELERY_WORKER_PREFETCH_MULTIPLIER = 1`</span> |<span dir='rtl'> هر Worker فقط **یک تسک در لحظه** بردارد. از پیش‌واکشی چندتایی که ممکن است هنگام کرش دوباره تحویل شوند جلوگیری می‌کند. برای پرداخت الزامی است. </span>|
| <span dir='ltr'>`CELERY_TASK_REJECT_ON_WORKER_LOST = True`</span> |<span dir='rtl'> اگر Worker به‌طور ناگهانی از بین رفت (برق قطع، کرش سخت)، تسک را **رد کن** و به صف برگردان. این با `acks_late` هماهنگ است. </span>|
| <span dir='ltr'>`CELERY_TASK_TRACK_STARTED = True`</span> |<span dir='rtl'> وضعیت `STARTED` را فعال می‌کند. بدون این، کاربر هیچ‌وقت نمی‌فهمد تسک در حال اجراست یا هنوز در صف است. </span>|

</div>

---

### فایل `config/urls.py` (تغییر فایل موجود)

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("orders/", include("orders.urls")),
]
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | توضیح کامل |
|----|------------|
| <span dir='ltr'>`from django.contrib import admin`</span> |<span dir='rtl'> پنل مدیریت جنگو را وارد می‌کنیم. </span>|
| <span dir='ltr'>`from django.urls import path, include`</span> |<span dir='rtl'> `path` برای تعریف مسیر URL، <span dir='ltr'>`include`</span> برای «وارد کردن» URLهای یک اپ دیگر. </span>|
| <span dir='ltr'>`path("admin/", admin.site.urls),`</span> |<span dir='rtl'> آدرس <span dir='ltr'>`/admin/`</span> را به پنل مدیریت جنگو وصل کن. </span>|
| <span dir='ltr'>`path("orders/", include("orders.urls")),`</span> |<span dir='rtl'> هر آدرسی که با <span dir='ltr'>`orders/`</span> شروع شود، به فایل `orders/urls.py` هدایت شود. نتیجه: آدرس‌هایی که در اپ تعریف می‌کنیم، با پیشوند <span dir='ltr'>`/orders/`</span> در دسترس‌اند. مثلاً <span dir='ltr'>`/orders/`</span>. </span>|

</div>

---

### فایل `orders/models.py` (جدید)

```python
import uuid

from django.db import models


class Order(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        PAID = "paid", "Paid"
        FAILED = "failed", "Failed"

    order_number = models.CharField(max_length=32, unique=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.PENDING
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order {self.order_number} - {self.status}"


class PaymentAttempt(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="attempts")
    idempotency_key = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    success = models.BooleanField(default=False)
    error_message = models.TextField(blank=True)
    attempted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Attempt for {self.order.order_number} - success={self.success}"
```

**تشریح خط به خط (کامل):**

<div align='center' dir='rtl'>

| خط | توضیح کامل |
|----|------------|
| <span dir='ltr'>`import uuid`</span> |<span dir='rtl'> ماژول `uuid` برای تولید شناسه‌های یکتا. <span dir='ltr'>UUID</span> = Universally Unique Identifier. یک رشته‌ی تصادفی مثل <span dir='ltr'>`a1b2c3d4-e5f6-7890-abcd-ef1234567890`</span> که احتمال تکرارش تقریباً صفر است. </span>|
| <span dir='ltr'>`from django.db import models`</span> |<span dir='rtl'> ماژول مدل‌های جنگو. هر مدلی که تعریف می‌کنیم، یک جدول دیتابیس می‌شود. </span>|
| <span dir='ltr'>`class Order(models.Model):`</span> |<span dir='rtl'> مدل سفارش. `models.Model` یعنی «این کلاس یک جدول دیتابیس است». </span>|
| <span dir='ltr'>`class Status(models.TextChoices):`</span> |<span dir='rtl'> یک **enum** (شمارش) برای وضعیت سفارش. `TextChoices` یک کلاس کمکی جنگو است. این الگو باعث می‌شود به‌جای نوشتن رشته‌های خام مثل `"paid"` در کد، از `Order.Status.PAID` استفاده کنیم. مزیت: اگر اشتباه تایپ کنیم، پایتون خطا می‌دهد. </span>|
| <span dir='ltr'>`PENDING = "pending", "Pending"`</span> |<span dir='rtl'> یک جفت <span dir='ltr'>`(value, label)`</span>. `value` چیزی است که در دیتابیس ذخیره می‌شود. `label` چیزی است که در پنل ادمین نشان داده می‌شود. </span>|
| <span dir='ltr'>`PAID = "paid", "Paid"`</span> |<span dir='rtl'> وضعیت «پرداخت شده». </span>|
| <span dir='ltr'>`FAILED = "failed", "Failed"`</span> |<span dir='rtl'> وضعیت «ناموفق». </span>|
| <span dir='ltr'>`order_number = models.CharField(max_length=32, unique=True)`</span> |<span dir='rtl'> شماره سفارش. `CharField` یعنی رشته‌ی متنی. `max_length=32` حداکثر ۳۲ کاراکتر. `unique=True` یعنی دو سفارش نمی‌توانند شماره‌ی یکسان داشته باشند. </span>|
| <span dir='ltr'>`amount = models.DecimalField(max_digits=10, decimal_places=2)`</span> |<span dir='rtl'> مبلغ سفارش. **چرا `DecimalField` و نه `FloatField`؟** چون `FloatField` برای پول مناسب نیست (خطای گرد کردن دارد). مثلاً `0.1 + 0.2` در float می‌شود `0.30000000000000004`. `DecimalField` این مشکل را ندارد. `max_digits=10` حداکثر ۱۰ رقم. `decimal_places=2` دو رقم اعشار. </span>|
| <span dir='ltr'>`status = models.CharField(max_length=16, choices=Status.choices, default=Status.PENDING)`</span> |<span dir='rtl'> وضعیت سفارش. `choices=Status.choices` یعنی فقط مقادیر enum مجاز هستند. `default=Status.PENDING` یعنی سفارش جدید با «در انتظار» شروع می‌شود. </span>|
| <span dir='ltr'>`created_at = models.DateTimeField(auto_now_add=True)`</span> |<span dir='rtl'> زمان ساخت. `auto_now_add=True` یعنی هنگام `create` خودکار پر می‌شود و دیگر قابل تغییر نیست. </span>|
| <span dir='ltr'>`def __str__(self): return f"Order {self.order_number} - {self.status}"`</span> |<span dir='rtl'> **متد نمایش.** وقتی در پنل ادمین یا shell چاپ می‌شود، این متن نمایش داده می‌شود (به‌جای چیزی مثل <span dir='ltr'>`<Order: Order object (1)>`</span>). </span>|
| <span dir='ltr'>`class PaymentAttempt(models.Model):`</span> |<span dir='rtl'> **قلب idempotency.** هر بار که تلاش پرداخت انجام می‌شود، یک رکورد اینجا ثبت می‌شود. </span>|
| <span dir='ltr'>`order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="attempts")`</span> |<span dir='rtl'> اتصال به سفارش. `ForeignKey` یعنی «هر تلاش متعلق به یک سفارش است». `on_delete=CASCADE` یعنی اگر سفارش حذف شد، تلاش‌ها هم حذف شوند. <span dir='ltr'>`related_name="attempts"`</span> یعنی از سمت سفارش می‌توانی <span dir='ltr'>`order.attempts.all()`</span> بزنی. </span>|
| <span dir='ltr'>`idempotency_key = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)`</span> |<span dir='rtl'> **کلید <span dir='ltr'>idempotency</span>.** `UUIDField` یعنی نوع داده <span dir='ltr'>UUID</span>. `default=uuid.uuid4` یعنی هر رکورد جدید، یک UUID یکتا می‌گیرد. `unique=True` **تضمین دیتابیسی** است: حتی اگر دو Worker همزمان تلاش کنند دو رکورد با یک کلید بسازند، دیتابیس یکی را رد می‌کند. `editable=False` یعنی در فرم ادمین قابل ویرایش نیست (چون باید همیشه یکتا باشد و کاربر نباید تغییرش دهد). </span>|
| <span dir='ltr'>`success = models.BooleanField(default=False)`</span> |<span dir='rtl'> آیا این تلاش موفق بود؟ `BooleanField` یعنی <span dir='ltr'>`True/False`</span>. `default=False` یعنی پیش‌فرض ناموفق. </span>|
| <span dir='ltr'>`error_message = models.TextField(blank=True)`</span> |<span dir='rtl'> اگر شکست خورد، پیام خطا. `TextField` برای متن بلند. `blank=True` یعنی می‌تواند خالی باشد (در فرم‌ها). </span>|
| <span dir='ltr'>`attempted_at = models.DateTimeField(auto_now_add=True)`</span> |<span dir='rtl'> زمان تلاش. </span>|

</div>

---

### فایل `orders/tasks.py` (جدید)

```python
import random
import time

from celery import shared_task
from django.db import transaction

from .models import Order, PaymentAttempt


@shared_task(
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_backoff_max=10,
    max_retries=5,
    acks_late=True,
)
def process_payment(self, order_number: str, idempotency_key: str) -> str:
    try:
        order = Order.objects.get(order_number=order_number)
    except Order.DoesNotExist:
        return f"Order {order_number} not found - skipping"

    if order.status == Order.Status.PAID:
        return f"Order {order_number} already paid - skipping (idempotent)"

    existing = PaymentAttempt.objects.filter(idempotency_key=idempotency_key).first()
    if existing and existing.success:
        return f"PaymentAttempt {idempotency_key} already successful - skipping (idempotent)"

    print(f"[Attempt {self.request.retries + 1}] Processing payment for {order_number}")

    time.sleep(2)

    if random.random() < 0.4:
        print(f"[Attempt {self.request.retries + 1}] Simulated gateway failure - will retry")
        raise Exception("Payment gateway temporarily unavailable")

    with transaction.atomic():
        attempt, created = PaymentAttempt.objects.get_or_create(
            idempotency_key=idempotency_key,
            defaults={"order": order, "success": True},
        )
        if not created and attempt.success:
            return f"PaymentAttempt {idempotency_key} already recorded - skipping"

        order.status = Order.Status.PAID
        order.save(update_fields=["status"])

    return f"Order {order_number} paid successfully"
```

**تشریح خط به خط (کامل، با تکرار عمدی):**

<div align='center' dir='rtl'>

| خط | توضیح کامل |
|----|------------|
| <span dir='ltr'>`import random`</span> |<span dir='rtl'> برای شبیه‌سازی خطای تصادفی درگاه پرداخت. <span dir='ltr'>`random.random()`</span> عددی بین ۰ و ۱ برمی‌گرداند. </span>|
| <span dir='ltr'>`import time`</span> |<span dir='rtl'> برای `sleep` کردن (شبیه‌سازی زمان پردازش). <span dir='ltr'>`time.sleep(2)`</span> برنامه را ۲ ثانیه متوقف می‌کند. </span>|
| <span dir='ltr'>`from celery import shared_task`</span> |<span dir='rtl'> دکوراتور `shared_task` برای تبدیل تابع پایتون به تسک Celery. <span dir='ltr'>«shared»</span> یعنی این تسک با هر نمونه‌ای از Celery قابل استفاده است. (تکرار از درس ۳.) </span>|
| <span dir='ltr'>`from django.db import transaction`</span> |<span dir='rtl'> <span dir='ltr'>`transaction.atomic()`</span> برای اطمینان از اینکه چند عملیات دیتابیس **همه‌یا‌هیچ** اجرا شوند. اگر یکی خطا داد، همه rollback می‌شوند. </span>|
| <span dir='ltr'>`from .models import Order, PaymentAttempt`</span> |<span dir='rtl'> مدل‌های سفارش و تلاش پرداخت. نقطه (`.`) یعنی «همین پوشه». </span>|
| <span dir='ltr'>`@shared_task(`</span> |<span dir='rtl'> شروع دکوراتور تسک. </span>|
| <span dir='ltr'>`bind=True,`</span> |<span dir='rtl'> اولین پارامتر تابع `self` می‌شود و به `self.request` دسترسی دارد. `self.request.retries` تعداد retry های انجام‌شده است. (تکرار از درس ۴ — حیاتی برای شماره‌ی تلاش.) </span>|
| <span dir='ltr'>`autoretry_for=(Exception,),`</span> |<span dir='rtl'> هر خطایی رخ دهد، خودکار retry کن. <span dir='ltr'>`(Exception,)`</span> یک تاپل تک‌عضوی است — **کاما حیاتی است**، وگرنه پایتون فکر می‌کند فقط یک پرانتز است. (تکرار از درس ۴.) </span>|
| <span dir='ltr'>`retry_backoff=True,`</span> |<span dir='rtl'> بین تلاش‌ها فاصله‌ی افزایشی بگذار (exponential backoff). فاصله‌ها: <span dir='ltr'>۰s</span> ← <span dir='ltr'>۲s</span> ← <span dir='ltr'>۴s</span> ← <span dir='ltr'>۸s</span> ← <span dir='ltr'>۱۰s</span> (تا سقف `retry_backoff_max`). (تکرار از درس ۴.) </span>|
| <span dir='ltr'>`retry_backoff_max=10,`</span> |<span dir='rtl'> حداکثر فاصله ۱۰ ثانیه باشد. بدون این، فاصله‌ها می‌توانند بی‌نهایت بزرگ شوند. </span>|
| <span dir='ltr'>`max_retries=5,`</span> |<span dir='rtl'> حداکثر ۵ بار تلاش. بعد از آن، تسک `FAILURE` می‌شود. </span>|
| <span dir='ltr'>`acks_late=True,`</span> |<span dir='rtl'> **کلیدی برای این پروژه.** این تنظیم را در سطح تسک هم می‌گذاریم (علاوه بر تنظیمات global). این کار برای مستندسازی و اطمینان است: هر کسی این تسک را می‌خواند، می‌فهمد که idempotency و acks_late عمدی هستند. </span>|
| <span dir='ltr'>`def process_payment(self, order_number: str, idempotency_key: str) -> str:`</span> |<span dir='rtl'> تعریف تسک. `self` به خاطر `bind=True`. دو ورودی: `order_number` (رشته) و `idempotency_key` (رشته). <span dir='ltr'>`-> str`</span> یعنی خروجی یک رشته است. </span>|
| <span dir='ltr'>`try: order = Order.objects.get(order_number=order_number)`</span> |<span dir='rtl'> سفارش را از دیتابیس پیدا کن. <span dir='ltr'>`Order.objects.get(...)`</span> دقیقاً یک رکورد برمی‌گرداند. اگر پیدا نشد، خطا می‌دهد. </span>|
| <span dir='ltr'>`except Order.DoesNotExist: return f"Order {order_number} not found - skipping"`</span> |<span dir='rtl'> اگر سفارش وجود ندارد، پیام بده و خارج شو. **این خودش یک لایه idempotency است:** اگر تسک دوباره اجرا شود و سفارش حذف شده باشد، خطا نمی‌دهد. </span>|
| <span dir='ltr'>`if order.status == Order.Status.PAID: return f"Order {order_number} already paid - skipping (idempotent)"`</span> |<span dir='rtl'> **لایه idempotency اول.** اگر سفارش قبلاً پرداخت شده، هیچ کاری نکن. این همان چیزی است که در تست ما باعث شد تسک دوم در ۴ میلی‌ثانیه برگردد. </span>|
| <span dir='ltr'>`existing = PaymentAttempt.objects.filter(idempotency_key=idempotency_key).first()`</span> |<span dir='rtl'> **لایه idempotency دوم.** چک کن آیا تلاشی با این کلید قبلاً وجود دارد. <span dir='ltr'>`filter()`</span> همه رکوردهای مطابق را برمی‌گرداند. <span dir='ltr'>`.first()`</span> اولین را برمی‌گرداند (یا `None` اگر هیچ نبود). </span>|
| <span dir='ltr'>`if existing and existing.success: return f"PaymentAttempt {idempotency_key} already successful - skipping (idempotent)"`</span> |<span dir='rtl'> اگر تلاش قبلی بود و موفق بود، خارج شو. </span>|
| <span dir='ltr'>`print(f"[Attempt {self.request.retries + 1}] Processing payment for {order_number}")`</span> |<span dir='rtl'> پیام به لاگ <span dir='ltr'>Worker</span>. `self.request.retries` تعداد retry های انجام‌شده است. در اولین اجرا `0` است، پس <span dir='ltr'>`+1`</span> می‌شود `1`. این خط **فقط وقتی اجرا می‌شود که تسک جدید باشد** — یعنی لایه‌های قبلی idempotency جلوی اجرای دوباره را نگرفته باشند. </span>|
| <span dir='rtl'>`time.sleep(2)`</span> |<span dir='rtl'> ۲ ثانیه صبر کن (شبیه‌سازی زمان پردازش، مثلاً فراخوانی درگاه پرداخت). </span>|
| <span dir='ltr'>`if random.random() < 0.4:`</span> |<span dir='rtl'> با احتمال ۴۰٪، خطای درگاه را شبیه‌سازی کن. <span dir='ltr'>`random.random()`</span> عددی بین ۰ و ۱ برمی‌گرداند. اگر کمتر از ۰.۴ باشد (یعنی ۴۰٪ مواقع)، شرط برقرار است. </span>|
| <span dir='ltr'>`print(f"[Attempt {self.request.retries + 1}] Simulated gateway failure - will retry")`</span> |<span dir='rtl'> پیام شکست شبیه‌سازی‌شده. </span>|
| <span dir='ltr'>`raise Exception("Payment gateway temporarily unavailable")`</span> |<span dir='rtl'> یک خطا raise کن. Celery (به خاطر `autoretry_for`) این خطا را می‌گیرد و retry می‌کند. </span>|
| <span dir='ltr'>`with transaction.atomic():`</span> |<span dir='rtl'> **شروع یک تراکنش دیتابیس.** هر عملیات داخل این بلوک، یا همه موفق می‌شوند یا همه rollback می‌شوند. اگر بین‌شان خطایی رخ دهد، دیتابیس به حالت قبل برمی‌گردد. </span>|
| <span dir='ltr'>`attempt, created = PaymentAttempt.objects.get_or_create(`</span> |<span dir='rtl'> **قلب idempotency در سطح دیتابیس.** `get_or_create` اول سعی می‌کند رکوردی با این `idempotency_key` پیدا کند. اگر پیدا شد، `created=False` و همان رکورد برگردانده می‌شود. اگر پیدا نشد، یکی می‌سازد و `created=True`. **نکته‌ی حیاتی:** اگر دو Worker همزمان این خط را اجرا کنند، دیتابیس به لطف `unique=True` فقط یکی را می‌پذیرد و دیگری خطای `IntegrityError` می‌گیرد. </span>|
| <span dir='ltr'>`idempotency_key=idempotency_key,`</span> |<span dir='rtl'> کلید idempotency برای جستجو/ساخت. </span>|
| <span dir='ltr'>`defaults={"order": order, "success": True},`</span> |<span dir='rtl'> اگر رکورد ساخته شد، این مقادیر را بگذار. اگر قبلاً بود، این‌ها نادیده گرفته می‌شوند. </span>|
| <span dir='ltr'>`if not created and attempt.success: return f"PaymentAttempt {idempotency_key} already recorded - skipping"`</span> |<span dir='rtl'> **لایه سوم idempotency.** اگر رکورد قبلاً بود و موفق بود، خارج شو. (توجه: این خط معمولاً اجرا نمی‌شود، چون لایه‌ی قبلی بالاتر جلویش را گرفته. ولی برای اطمینان کامل است.) </span>|
| <span dir='ltr'>`order.status = Order.Status.PAID`</span> |<span dir='rtl'> سفارش را به «پرداخت شده» تغییر بده. </span>|
| <span dir='ltr'>`order.save(update_fields=["status"])`</span> |<span dir='rtl'> فقط فیلد `status` را ذخیره کن. این بهینه‌تر از <span dir='ltr'>`order.save()`</span> است که کل رکورد را می‌نویسد. </span>|
| <span dir='ltr'>`return f"Order {order_number} paid successfully"`</span> |<span dir='rtl'> پیام موفقیت. Celery آن را در Result Backend ذخیره می‌کند. </span>|

</div>

---

### فایل `orders/views.py` (جدید)

```python
import uuid

from celery.result import AsyncResult
from django.http import JsonResponse
from django.shortcuts import render, redirect

from .models import Order
from .tasks import process_payment


def create_order(request):
    if request.method == "POST":
        amount = request.POST.get("amount", "").strip()
        if not amount:
            return render(request, "orders/form.html", {"error": "Amount is required."})

        order_number = f"ORD-{uuid.uuid4().hex[:8].upper()}"
        order = Order.objects.create(order_number=order_number, amount=amount)

        idempotency_key = str(uuid.uuid4())

        task = process_payment.delay(order.order_number, idempotency_key)
        return redirect("order_status", task_id=task.id)

    return render(request, "orders/form.html")


def order_status(request, task_id):
    return render(request, "orders/status.html", {"task_id": task_id})


def task_status_json(request, task_id):
    result = AsyncResult(task_id)
    state = result.state

    payload = {"state": state, "ready": result.ready()}

    if state == "PENDING":
        payload["message"] = "Payment task queued..."
    elif state == "STARTED":
        payload["message"] = "Processing payment..."
    elif state == "RETRY":
        payload["message"] = "Gateway unavailable, retrying..."
    elif state == "SUCCESS":
        payload["message"] = result.result
    elif state == "FAILURE":
        payload["message"] = "Payment failed."
        payload["error"] = str(result.info)
    else:
        payload["message"] = f"State: {state}"

    return JsonResponse(payload)
```

**تشریح خط به خط (کامل):**

<div align='center' dir='rtl'>

| خط | توضیح کامل |
|----|------------|
| <span dir='ltr'>`import uuid`</span> |<span dir='rtl'> برای تولید `order_number` و `idempotency_key`. </span>|
| <span dir='ltr'>`from celery.result import AsyncResult`</span> |<span dir='rtl'> کلاس `AsyncResult` برای خواندن وضعیت تسک از Result Backend. </span>|
| <span dir='ltr'>`from django.http import JsonResponse`</span> |<span dir='rtl'> برای برگرداندن پاسخ JSON به مرورگر (که JavaScript می‌خواند). </span>|
| <span dir='ltr'>`from django.shortcuts import render, redirect`</span> |<span dir='rtl'> `render` برای نمایش قالب <span dir='ltr'>HTML</span>، `redirect` برای انتقال به آدرس دیگر. </span>|
| <span dir='ltr'>`from .models import Order`</span> |<span dir='rtl'> مدل سفارش. </span>|
| <span dir='ltr'>`from .tasks import process_payment`</span> |<span dir='rtl'> تسک پرداخت. </span>|
| <span dir='ltr'>`def create_order(request):`</span> |<span dir='rtl'> ویو ساخت سفارش. `request` اطلاعات درخواست HTTP را دارد. </span>|
| <span dir='ltr'>`if request.method == "POST":`</span> |<span dir='rtl'> اگر کاربر فرم را submit کرده (POST). </span>|
| <span dir='ltr'>`amount = request.POST.get("amount", "").strip()`</span> |<span dir='rtl'> مبلغ را از فرم بگیر. <span dir='ltr'>`get("amount", "")`</span> یعنی «مقدار amount را بده، اگر نبود رشته خالی». <span dir='ltr'>`.strip()`</span> فاصله‌های اضافی را حذف می‌کند. </span>|
| <span dir='ltr'>`if not amount: return render(..., {"error": ...})`</span> |<span dir='rtl'> اگر خالی بود، فرم را با خطا دوباره نشان بده. `return` یعنی بقیه کد اجرا نشود. </span>|
| <span dir='ltr'>`order_number = f"ORD-{uuid.uuid4().hex[:8].upper()}"`</span> |<span dir='rtl'> شماره سفارش تصادفی. <span dir='ltr'>`uuid.uuid4()`</span> یک UUID جدید می‌سازد. <span dir='ltr'>`.hex`</span> آن را به رشته‌ی هگز (۳۲ کاراکتر) تبدیل می‌کند. <span dir='ltr'>`[:8]`</span> هشت کاراکتر اول را برمی‌دارد. <span dir='ltr'>`.upper()`</span> حروف را بزرگ می‌کند. نتیجه: چیزی مثل `ORD-A1B2C3D4`. </span>|
| <span dir='ltr'>`order = Order.objects.create(order_number=order_number, amount=amount)`</span> |<span dir='rtl'> سفارش را در دیتابیس بساز. <span dir='ltr'>`create()`</span> یک رکورد جدید می‌سازد و آن را برمی‌گرداند. </span>|
| <span dir='ltr'>`idempotency_key = str(uuid.uuid4())`</span> |<span dir='rtl'> **کلید idempotency یکتا** برای این تلاش پرداخت. آن را به رشته تبدیل می‌کنیم تا در تسک راحت پاس دهیم. </span>|
| <span dir='ltr'>`task = process_payment.delay(order.order_number, idempotency_key)`</span> |<span dir='rtl'> تسک را به صف بفرست. <span dir='ltr'>`.delay()`</span> یک شیء `AsyncResult` برمی‌گرداند که <span dir='ltr'>`.id`</span> آن `task_id` است. `task.id` را نگه می‌داریم تا وضعیت را پیگیری کنیم. </span>|
| <span dir='ltr'>`return redirect("order_status", task_id=task.id)`</span> |<span dir='rtl'> به صفحه‌ی وضعیت منتقل کن، با `task_id` در <span dir='ltr'>URL</span>. `redirect` با نام URL و پارامترها کار می‌کند. </span>|
| <span dir='ltr'>`return render(request, "orders/form.html")`</span> |<span dir='rtl'> اگر GET بود (کاربر تازه صفحه را باز کرده)، فرم خالی را نشان بده. </span>|
| <span dir='ltr'>`def order_status(request, task_id):`</span> |<span dir='rtl'> ویو صفحه‌ی وضعیت. `task_id` از URL می‌آید. </span>|
| <span dir='ltr'>`return render(request, "orders/status.html", {"task_id": task_id})`</span> |<span dir='rtl'> قالب `status.html` را با `task_id` رندر کن. </span>|
| <span dir='ltr'>`def task_status_json(request, task_id):`</span> |<span dir='rtl'> ویوی JSON که مرورگر هر ۱.۵ ثانیه صدا می‌زند. </span>|
| <span dir='ltr'>`result = AsyncResult(task_id)`</span> |<span dir='rtl'> یک شیء `AsyncResult` بساز تا وضعیت را از Result Backend بخوانیم. </span>|
| <span dir='ltr'>`state = result.state`</span> |<span dir='rtl'> وضعیت را بخوان: یکی از <span dir='ltr'>`PENDING`</span>, <span dir='ltr'>`STARTED`</span>, <span dir='ltr'>`RETRY`</span>, <span dir='ltr'>`SUCCESS`</span>, <span dir='ltr'>`FAILURE`</span>. </span>|
| <span dir='ltr'>`payload = {"state": state, "ready": result.ready()}`</span> |<span dir='rtl'> دیکشنری اولیه. <span dir='ltr'>`ready()`</span> می‌گوید تسک تمام شده یا نه. </span>|
| <span dir='ltr'>`if state == "PENDING": payload["message"] = "Payment task queued..."`</span> |<span dir='rtl'> اگر در صف است، پیام مناسب بگذار. </span>|
| <span dir='ltr'>`elif state == "STARTED": payload["message"] = "Processing payment..."`</span> |<span dir='rtl'> اگر در حال اجراست، پیام. </span>|
| <span dir='ltr'>`elif state == "RETRY": payload["message"] = "Gateway unavailable, retrying..."`</span> |<span dir='rtl'> اگر در حال retry است، پیام. </span>|
| <span dir='ltr'>`elif state == "SUCCESS": payload["message"] = result.result`</span> |<span dir='rtl'> اگر موفق شد، پیام موفقیت (که از تسک برگشته). </span>|
| <span dir='ltr'>`elif state == "FAILURE": payload["message"] = "Payment failed."; payload["error"] = str(result.info)`</span> |<span dir='rtl'> اگر شکست خورد، پیام و متن خطا. `result.info` شیء Exception است، <span dir='ltr'>`str()`</span> آن را به رشته تبدیل می‌کند. </span>|
| <span dir='ltr'>`return JsonResponse(payload)`</span> |<span dir='rtl'> دیکشنری را به JSON تبدیل و برگردان. مرورگر آن را می‌خواند. </span>|

</div>

---

### فایل `orders/urls.py` (جدید)

```python
from django.urls import path
from . import views

urlpatterns = [
    path("", views.create_order, name="create_order"),
    path("status/<str:task_id>/", views.order_status, name="order_status"),
    path("status/<str:task_id>/json/", views.task_status_json, name="task_status_json"),
]
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | توضیح کامل |
|----|------------|
| <span dir='ltr'>`from django.urls import path`</span> |<span dir='rtl'> تابع `path` برای تعریف مسیر. </span>|
| <span dir='ltr'>`from . import views`</span> |<span dir='rtl'> ماژول `views` (همین پوشه). </span>|
| <span dir='ltr'>`path("", views.create_order, name="create_order"),`</span> |<span dir='rtl'> آدرس <span dir='ltr'>`/orders/`</span> (خالی) به ویو ساخت سفارش. <span dir='ltr'>`name="create_order"`</span> نام داخلی برای استفاده در `redirect` و <span dir='ltr'>`{% url %}`</span>. </span>|
| <span dir='ltr'>`path("status/<str:task_id>/", views.order_status, name="order_status"),`</span> |<span dir='rtl'> آدرس <span dir='ltr'>`/orders/status/<task_id>/`</span> به صفحه‌ی وضعیت. <span dir='ltr'>`<str:task_id>`</span> یک پارامتر URL است که هر رشته‌ای می‌تواند باشد. </span>|
| <span dir='ltr'>`path("status/<str:task_id>/json/", views.task_status_json, name="task_status_json"),`</span> |<span dir='rtl'> آدرس JSON که مرورگر صدا می‌زند. </span>|

</div>

---

### فایل `templates/orders/form.html` (جدید)

پوشه بساز: <span dir='ltr'>`templates/orders/`</span>

```html
<!DOCTYPE html>
<html>
<head>
  <title>Create Order</title>
  <style>
    body { font-family: sans-serif; max-width: 500px; margin: 50px auto; padding: 20px; }
    label { display: block; margin-top: 15px; font-weight: bold; }
    input { padding: 8px; width: 100%; box-sizing: border-box; }
    button { margin-top: 20px; padding: 10px 20px; background: #0066cc; color: white; border: none; border-radius: 4px; cursor: pointer; font-size: 1em; }
    button:hover { background: #0055aa; }
    .error { color: red; padding: 10px; background: #fdd; border-radius: 4px; margin-bottom: 20px; }
  </style>
</head>
<body>
  <h1>Create Order</h1>
  <p>Enter an amount. The payment will be processed in the background with idempotency protection.</p>

  {% if error %}
    <div class="error">{{ error }}</div>
  {% endif %}

  <form method="post">
    {% csrf_token %}
    <label>Amount (USD): <input type="number" step="0.01" name="amount" required></label>
    <button type="submit">Create Order & Pay</button>
  </form>
</body>
</html>
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | توضیح کامل |
|----|------------|
| <span dir='ltr'>`<!DOCTYPE html>`</span> |<span dir='rtl'> به مرورگر می‌گوید این یک فایل HTML5 است. </span>|
| <span dir='ltr'>`<html>`</span> |<span dir='rtl'> ریشه‌ی سند HTML. </span>|
| <span dir='ltr'>`<head><title>Create Order</title></head>`</span> |<span dir='rtl'> بخش «سر» صفحه. <span dir='ltr'>`<title>`</span> متن تب مرورگر. </span>|
| <span dir='ltr'>`<style>...</style>`</span> |<span dir='rtl'> CSS داخلی برای ظاهر بهتر. <span dir='ltr'>`body { max-width: 500px; margin: 50px auto; }`</span> صفحه را وسط‌چین می‌کند. </span>|
| <span dir='ltr'>`<h1>Create Order</h1>`</span> |<span dir='rtl'> عنوان بزرگ. </span>|
| <span dir='ltr'>`{% if error %}`</span> |<span dir='rtl'> **تگ قالب جنگو.** اگر `error` پاس داده شده، بلوک را اجرا کن. </span>|
| <span dir='ltr'>`<div class="error">{{ error }}</div>`</span> |<span dir='rtl'> نمایش پیام خطا. <span dir='ltr'>`{{ error }}`</span> مقدار متغیر را چاپ می‌کند. </span>|
| <span dir='ltr'>`{% endif %}`</span> |<span dir='rtl'> پایان بلوک `if`. </span>|
| <span dir='ltr'>`<form method="post">`</span> |<span dir='rtl'> فرم با متد POST. </span>|
| <span dir='ltr'>`{% csrf_token %}`</span> |<span dir='rtl'> **توکن امنیتی CSRF.** بدون این، جنگو POST را رد می‌کند (برای جلوگیری از حملات CSRF). </span>|
| <span dir='ltr'>`<label>Amount (USD): <input type="number" step="0.01" name="amount" required></label>`</span> |<span dir='rtl'> فیلد ورودی عدد. <span dir='ltr'>`type="number"`</span> کیبورد عددی. <span dir='ltr'>`step="0.01"`</span> اجازه‌ی دو رقم اعشار. <span dir='ltr'>`name="amount"`</span> کلید داده در <span dir='ltr'>`request.POST`</span>. `required` اجباری. </span>|
| <span dir='ltr'>`<button type="submit">Create Order & Pay</button>`</span> |<span dir='rtl'> دکمه‌ی ارسال. </span>|
| <span dir='ltr'>`</form>`</span> |<span dir='rtl'> پایان فرم. </span>|

</div>

---

### فایل `templates/orders/status.html` (جدید)

```html
<!DOCTYPE html>
<html>
<head>
  <title>Payment Status</title>
  <style>
    body { font-family: sans-serif; max-width: 600px; margin: 50px auto; padding: 20px; }
    .status-box { padding: 20px; border-radius: 5px; margin-bottom: 20px; font-size: 1.1em; }
    .pending { background: #fff3cd; color: #856404; }
    .retry { background: #ffe5cc; color: #b35c00; }
    .success { background: #d4edda; color: #155724; }
    .failure { background: #f8d7da; color: #721c24; }
    code { background: #f0f0f0; padding: 2px 6px; border-radius: 3px; }
  </style>
</head>
<body>
  <h1>Payment Status</h1>
  <p>Task ID: <code>{{ task_id }}</code></p>

  <div id="status" class="status-box pending">Connecting...</div>

  <p style="margin-top: 30px;"><a href="{% url 'create_order' %}">← Create another order</a></p>

  <script>
    const taskId = "{{ task_id }}";
    const statusDiv = document.getElementById("status");

    function setStatus(state, message) {
      statusDiv.className = "status-box " + (
        state === "SUCCESS" ? "success" :
        state === "FAILURE" ? "failure" :
        state === "RETRY" ? "retry" : "pending"
      );
      statusDiv.textContent = `State: ${state} — ${message}`;
    }

    async function poll() {
      try {
        const response = await fetch(`/orders/status/${taskId}/json/`);
        const data = await response.json();
        setStatus(data.state, data.message);

        if (data.ready) return;
        setTimeout(poll, 1500);
      } catch (err) {
        statusDiv.textContent = `Error: ${err.message}`;
        setTimeout(poll, 3000);
      }
    }
    poll();
  </script>
</body>
</html>
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | توضیح کامل |
|----|------------|
| <span dir='ltr'>`.status-box { ... }`</span> |<span dir='rtl'> کلاس پایه برای جعبه‌ی وضعیت. </span>|
| <span dir='ltr'>`.pending { background: #fff3cd; color: #856404; }`</span> |<span dir='rtl'> رنگ زرد برای `PENDING` و `STARTED`. </span>|
| <span dir='ltr'>`.retry { background: #ffe5cc; color: #b35c00; }`</span> |<span dir='rtl'> رنگ نارنجی برای `RETRY`. </span>|
| <span dir='ltr'>`.success { background: #d4edda; color: #155724; }`</span> |<span dir='rtl'> رنگ سبز برای `SUCCESS`. </span>|
| <span dir='ltr'>`.failure { background: #f8d7da; color: #721c24; }`</span> |<span dir='rtl'> رنگ قرمز برای `FAILURE`. </span>|
| <span dir='ltr'>`<div id="status" class="status-box pending">Connecting...</div>`</span> |<span dir='rtl'> جعبه‌ی وضعیت با پیام اولیه. </span>|
| <span dir='ltr'>`<a href="{% url 'create_order' %}">← Create another order</a>`</span> |<span dir='rtl'> لینک به فرم جدید. <span dir='ltr'>`{% url 'create_order' %}`</span> آدرس را از نام URL می‌سازد (نه دستی). </span>|
| <span dir='ltr'>`const taskId = "{{ task_id }}"`</span> |<span dir='rtl'> `task_id` از قالب جنگو به JavaScript می‌آید. </span>|
| <span dir='ltr'>`const statusDiv = document.getElementById("status")`</span> |<span dir='rtl'> به عنصر `status` دسترسی پیدا می‌کنیم. </span>|
| <span dir='ltr'>`function setStatus(state, message) { ... }`</span> |<span dir='rtl'> تابع کمکی برای به‌روزرسانی UI. </span>|
| <span dir='ltr'>`statusDiv.className = "status-box " + (...)`</span> |<span dir='rtl'> کلاس CSS را بر اساس state تنظیم می‌کند. </span>|
| <span dir='ltr'>`statusDiv.textContent = ...`</span> |<span dir='rtl'> متن جعبه را به‌روز می‌کند. </span>|
| <span dir='ltr'>`async function poll() { ... }`</span> |<span dir='rtl'> تابع async که هر ۱.۵ ثانیه وضعیت را می‌پرسد. </span>|
| <span dir='ltr'>`const response = await fetch(...)`</span> |<span dir='rtl'> درخواست HTTP به ویوی <span dir='ltr'>JSON</span>. `await` یعنی «منتظر پاسخ بمان». </span>|
| <span dir='ltr'>`const data = await response.json()`</span> |<span dir='rtl'> پاسخ را به شیء JavaScript تبدیل می‌کند. </span>|
| <span dir='ltr'>`setStatus(data.state, data.message)`</span> |<span dir='rtl'> UI را به‌روز کن. </span>|
| <span dir='ltr'>`if (data.ready) return;`</span> |<span dir='rtl'> اگر تسک تمام شده، دیگه poll نکن. </span>|
| <span dir='ltr'>`setTimeout(poll, 1500);`</span> |<span dir='rtl'> ۱.۵ ثانیه صبر کن و دوباره `poll` را صدا بزن. </span>|
| <span dir='ltr'>`poll();`</span> |<span dir='rtl'> شروع فوری polling. </span>|

</div>

---

## 🚀 بخش ۸: اجرا و تست

### قدم ۱: نصب و مایگریشن

```powershell
cd projects/05-idempotent-payment
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
```

### قدم ۲: سرور جنگو (ترمینال ۱)

```powershell
python manage.py runserver
```

### قدم ۳: Worker (ترمینال ۲)

```powershell
celery -A config worker --loglevel=info --pool=solo
```

**انتظار:**

```
[tasks]
  . orders.tasks.process_payment
  . orders.tasks.process_payment_without_acks_late_demo
```

### قدم ۴: تست سناریوی عادی

<div align='right' dir='rtl'>

<span dir='rtl'>1. برو به <span dir='ltr'>`http://127.0.0.1:8000/orders/`</span></span> <br>
<span dir='rtl'>2. مبلغ را وارد کن (مثلاً `99.99`)</span> <br>
<span dir='rtl'>3. **Create Order & Pay** را بزن</span> <br>

</div>

**انتظار:** وضعیت <span dir='ltr'>`PENDING`</span> ← <span dir='ltr'>`STARTED`</span> ← <span dir='ltr'>`SUCCESS`</span> (یا `RETRY` اگر درگاه شبیه‌سازی‌شده خطا داد).

### قدم ۵: تست Idempotency (مهم‌ترین تست)

**ترمینال سوم** باز کن و بزن:

```bash
python manage.py shell
```

داخل shell:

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

<span dir='rtl'>**تسک اول:**</span> <br>
<span dir='rtl'>&nbsp;&nbsp;• <span dir='ltr'>`received`</span></span> <br>
<span dir='rtl'>&nbsp;&nbsp;• <span dir='ltr'>`[Attempt 1] Processing payment for TEST-...`</span></span> <br>
<span dir='rtl'>&nbsp;&nbsp;• <span dir='ltr'>`succeeded in ~4s: 'Order TEST-... paid successfully'`</span></span> <br>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>**تسک دوم (همان key):**</span> <br>
<span dir='rtl'>&nbsp;&nbsp;• <span dir='ltr'>`received`</span></span> <br>
<span dir='rtl'>&nbsp;&nbsp;• ⚠️ **هیچ خط <span dir='ltr'>`[Attempt 1]`</span> چاپ نمی‌شود**</span> <br>
<span dir='rtl'>&nbsp;&nbsp;• <span dir='ltr'>`succeeded in ~0.005s: 'Order TEST-... already paid - skipping (idempotent)'`</span></span> <br>

</div>

**چه چیزی این را ثابت می‌کند؟**

<div align='right' dir='rtl'>

<span dir='rtl'>1. **تسک دوم در چند میلی‌ثانیه برگشت** — یعنی از <span dir='ltr'>`time.sleep(2)`</span> و منطق پرداخت رد شد.</span> <br>
<span dir='rtl'>2. **هیچ <span dir='ltr'>`[Attempt 1]`</span> چاپ نشد** — یعنی لایه‌های idempotency جلوی اجرا را گرفتند.</span> <br>
<span dir='rtl'>3. **پیام <span dir='ltr'>`already paid - skipping`</span>** — یعنی منطق تشخیص داد کار قبلاً انجام شده.</span> <br>

</div>

---

## ✅ بخش ۹: چک‌لیست موفقیت

<div align='right' dir='rtl'>

<span dir='rtl'>• [ ] <span dir='ltr'>`redis-cli ping`</span> ← `PONG`</span> <br>
<span dir='rtl'>• [ ] Worker بدون خطا بالا می‌آید و هر دو تسک را کشف می‌کند</span> <br>
<span dir='rtl'>• [ ] تست ۱ (سفارش جدید): <span dir='ltr'>`PENDING`</span> ← <span dir='ltr'>`STARTED`</span> ← <span dir='ltr'>`SUCCESS`</span></span> <br>
<span dir='rtl'>• [ ] تست ۲ (idempotency): تسک دوم **بدون `[Attempt 1]`** و **در چند میلی‌ثانیه** برمی‌گردد</span> <br>
<span dir='rtl'>• [ ] تسک دوم پیام <span dir='ltr'>`already paid - skipping`</span> برمی‌گرداند</span> <br>
<span dir='rtl'>• [ ] `CELERY_TASK_ACKS_LATE=True` و `CELERY_WORKER_PREFETCH_MULTIPLIER=1` در `settings.py`</span> <br>
<span dir='rtl'>• [ ] در دیتابیس، برای سفارش تست فقط **یک** رکورد `PaymentAttempt` هست</span> <br>

</div>

---

## 🧪 بخش ۱۰: عیب‌یابی

### مشکل ۱: Worker فقط `received` نشان می‌دهد

**پلتفرم:** ویندوز  
**راه‌حل:** <span dir='ltr'>`--pool=solo`</span> را اضافه کن.

### مشکل ۲: <span dir='ltr'>`[Attempt 1]`</span> در تسک دوم هم چاپ می‌شود

**علت:** idempotency key درست پاس داده نشده، یا مقدارش برای دو تسک فرق دارد.

**راه‌حل:** مطمئن شو در <span dir='ltr'>shell</span>، `key` را یک بار می‌سازی و برای هر دو تسک از همان استفاده می‌کنی.

### مشکل ۳: خطای `IntegrityError: duplicate key value violates unique constraint`

**علت:** این خطا در حالت عادی نباید رخ دهد. یعنی `get_or_create` نتوانسته race condition را هندل کند.

**راه‌حل:** این خطا نشان می‌دهد `unique=True` درست تنظیم نشده. `migrate` را دوباره اجرا کن.

### مشکل ۴: `CELERY_TASK_ACKS_LATE` اعمال نمی‌شود

**علت:** Worker قدیمی هنوز در حال اجراست.

**راه‌حل:** Worker را با `Ctrl+C` ببند و دوباره اجرا کن.

---

## 🧠 بخش ۱۱: جمع‌بندی و مفاهیم کلیدی

<div align='right' dir='rtl'>

<span dir='rtl'>1. **Idempotency یعنی:** اجرای دوباره‌ی یک عملیات، همان نتیجه‌ی اجرای یک‌باره را بدهد. «روی ۱۰۰۰ تنظیم کن» نه «۱۰۰۰ اضافه کن».</span> <br>
<span dir='rtl'>2. **Celery تضمین نمی‌کند تسک دقیقاً یک بار اجرا شود.** به خاطر retry، کرش <span dir='ltr'>Worker</span>، <span dir='ltr'>`visibility_timeout`</span> و prefetch.</span> <br>
<span dir='rtl'>3. **سه لایه‌ی محافظت:**</span> <br>
<span dir='rtl'>&nbsp;&nbsp;&nbsp;&nbsp;• Idempotency Key (تشخیص تکرار در منطق)</span> <br>
<span dir='rtl'>&nbsp;&nbsp;&nbsp;&nbsp;• `unique=True` (تضمین دیتابیسی)</span> <br>
<span dir='rtl'>&nbsp;&nbsp;&nbsp;&nbsp;• `get_or_create` (عملیات atomic)</span> <br>
<span dir='rtl'>4. **`task_acks_late=True`:** پیام را بعد از موفقیت تأیید کن، نه قبل از اجرا.</span> <br>
<span dir='rtl'>5. **`worker_prefetch_multiplier=1`:** هر Worker فقط یک تسک در لحظه.</span> <br>
<span dir='rtl'>6. **`task_reject_on_worker_lost=True`:** اگر Worker مرد، تسک را به صف برگردان.</span> <br>
<span dir='rtl'>7. **<span dir='ltr'>`transaction.atomic()`</span>:** چند عملیات دیتابیس، همه‌یا‌هیچ.</span> <br>
<span dir='rtl'>8. **این الگو برای تسک‌های حیاتی الزامی است:** پرداخت، موجودی، انتقال پول، ارسال سفارش.</span> <br>
<span dir='rtl'>9. **برای تسک‌های غیرحیاتی، idempotency ساده کافی است:** گزارش PDF، پردازش تصویر، پاک کردن cache.</span> <br>
<span dir='rtl'>10. **<span dir='ltr'>Stripe</span>، <span dir='ltr'>PayPal</span> و همه‌ی درگاه‌های پرداخت از همین الگو استفاده می‌کنند.**</span> <br>

</div>

---

## ⚠️ بخش ۱۲: نکته‌ی امنیتی

این پروژه از مقادیر پیش‌فرض **توسعه** استفاده می‌کند. برای production:

<div align='center' dir='rtl'>

| تنظیم |<span dir='rtl'> فعلی (dev) </span>|<span dir='rtl'> نیاز production </span>|
|-------|-----------|-----------------|
|<span dir='ltr'> `SECRET_KEY`</span> |<span dir='rtl'> پیش‌فرض جنگو </span>|<span dir='rtl'> راز تصادفی در <span dir='ltr'>`.env`</span> </span>|
|<span dir='ltr'> `DEBUG`</span> |<span dir='ltr'> `True`</span> |<span dir='ltr'> `False`</span> |
|<span dir='ltr'> `ALLOWED_HOSTS`</span> |<span dir='rtl'> پیش‌فرض </span>|<span dir='rtl'> دامنه‌ی واقعی </span>|
|<span dir='rtl'> احراز هویت Redis </span>|<span dir='rtl'> ندارد </span>|<span dir='rtl'> رمز + <span dir='ltr'>`bind 127.0.0.1`</span> </span>|
|<span dir='rtl'> درگاه پرداخت </span>|<span dir='rtl'> شبیه‌سازی با <span dir='ltr'>`random.random()`</span> </span>|<span dir='rtl'> درگاه واقعی (Stripe، زرین‌پال، …) </span>|
|<span dir='rtl'> احراز هویت کاربر </span>|<span dir='rtl'> ندارد </span>|<span dir='rtl'> چک کنید کاربر مالک سفارش است </span>|

</div>

**نکته‌ی امنیتی مهم:** در این پروژه، هر کسی می‌تواند با هر `task_id` وضعیت پرداخت را بخواند. در production، باید چک کنی که کاربر واقعاً به آن سفارش دسترسی دارد.

**کجا پوشش می‌دهیم:** **درس ۲۸ تا ۳۲ (فصل دیپلوی)**.

**از قبل محافظت شده:** <span dir='ltr'>`.gitignore`</span> ریشه شامل <span dir='ltr'>`.env`</span> است.

---

## ⏭ بخش ۱۳: جلسه بعد

**درس ۶ — <span dir='ltr'>Canvas</span>: <span dir='ltr'>Chain</span>, <span dir='ltr'>Group</span> و Chord (جریان‌های پیچیده)**

فایل: `fa/06-canvas-chains-groups-chords/README.md`

در درس بعد:

<div align='right' dir='rtl'>

<span dir='rtl'>• می‌فهمی چطور چند تسک را **پشت سر هم** (Chain) اجرا کنی.</span> <br>
<span dir='rtl'>• می‌فهمی چطور چند تسک را **موازی** (Group) اجرا کنی.</span> <br>
<span dir='rtl'>• می‌فهمی چطور یک **callback نهایی** (Chord) بعد از اتمام همه‌ی تسک‌ها اجرا کنی.</span> <br>
<span dir='rtl'>• یک پروژه‌ی واقعی می‌سازیم: **پردازش سفارش چندمرحله‌ای** (بررسی موجودی ← رزرو ← پرداخت ← ارسال ایمیل).</span> <br>

</div>

**قبل از جلسه بعد:** یک بار دیگر پروژه `projects/05-idempotent-payment` را از صفر بساز و کدها را **خودت تایپ کن** (کپی نکن). تکرار، مطالب را عمیق جا می‌اندازد.
