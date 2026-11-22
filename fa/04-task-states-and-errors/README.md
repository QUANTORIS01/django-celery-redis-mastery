<div align='right' dir='rtl'>

[🇬🇧 English](/en/04-task-states-and-errors/README.md)

</div>

# درس ۴ — وضعیت تسک‌ها، نتایج و تلاش مجدد (Retry)

## 🎯 هدف این درس

در پایان این درس:

<div align='right' dir='rtl'>

<span dir='rtl'>• می‌فهمی **وضعیت تسک (Task State)** چیست و چرا اهمیت دارد.</span> <br>
<span dir='rtl'>• با ۶ وضعیت اصلی تسک آشنا می‌شوی: <span dir='ltr'>`PENDING`</span>، <span dir='ltr'>`STARTED`</span>، <span dir='ltr'>`RETRY`</span>، <span dir='ltr'>`SUCCESS`</span>، <span dir='ltr'>`FAILURE`</span>، <span dir='ltr'>`REVOKED`</span>.</span> <br>
<span dir='rtl'>• یاد می‌گیری چطور وضعیت یک تسک را از Result Backend بخوانی (<span dir='ltr'>`AsyncResult`</span>).</span> <br>
<span dir='rtl'>• با **Retry خودکار** آشنا می‌شوی: <span dir='ltr'>`autoretry_for`</span>، <span dir='ltr'>`retry_backoff`</span>، <span dir='ltr'>`max_retries`</span>.</span> <br>
<span dir='rtl'>• می‌فهمی <span dir='ltr'>`bind=True`</span> و <span dir='ltr'>`self.request`</span> چه کار می‌کنند.</span> <br>
<span dir='rtl'>• **مهم‌ترین بخش این درس:** می‌فهمی **کِی از Celery استفاده کنیم و کِی نه** — با ۱۲ مثال واقعی از بازار کار.</span> <br>
<span dir='rtl'>• **خط‌به‌خط** کدهای پروژه ۰۴ را می‌فهمی.</span> <br>

</div>

**پیش‌نیاز:** این درس را بعد از درس ۳ بخوان. اگر پروژه ۰۳ را نساختی، برگرد و اول آن را کامل کن.

---

## 📖 بخش ۱: وضعیت تسک چیست؟

### یک تعریف ساده

**وضعیت تسک یعنی «این تسک الان کجای مسیر است؟»**

تصور کن یک پیک می‌خواهی بفرستی. از لحظه‌ای که سفارش می‌دهی تا لحظه‌ای که به دست گیرنده می‌رسد، این مراحل را طی می‌کند:

<div align='right' dir='rtl'>

<span dir='rtl'>1. **در انتظار**: سفارش ثبت شده، ولی پیک هنوز آن را برنداشته.</span> <br>
<span dir='rtl'>2. **در حال ارسال**: پیک آن را برداشته و در راه است.</span> <br>
<span dir='rtl'>3. **تحویل شد**: بسته به دست گیرنده رسید.</span> <br>
<span dir='rtl'>4. **ناموفق**: پیک نتوانست آدرس را پیدا کند.</span> <br>

</div>

در Celery دقیقاً همین مفهوم وجود دارد. هر تسک از لحظه‌ای که به صف می‌رود تا لحظه‌ای که نتیجه می‌دهد (یا شکست می‌خورد)، یکی از چند **وضعیت مشخص** را دارد.

### چرا وضعیت مهم است؟

تصور کن یک داشبورد مدیریتی داری که به مدیر فروشگاه اجازه می‌دهد گزارش فروش ماهانه را دانلود کند. مدیر روی دکمه «تولید گزارش» می‌زند. حالا سه سؤال:

<div align='right' dir='rtl'>

<span dir='rtl'>1. **گزارش آماده است یا هنوز ساخته می‌شود؟** ← بدون وضعیت، نمی‌دانیم.</span> <br>
<span dir='rtl'>2. **اگر ساخت، فایلش کجاست؟** ← بدون نتیجه، نمی‌دانیم.</span> <br>
<span dir='rtl'>3. **اگر شکست خورد، چرا؟** ← بدون خطا، نمی‌دانیم.</span> <br>

</div>

**وضعیت تسک، جواب هر سه سؤال است.** بدون آن، Celery مثل یک جعبه‌ی سیاه است که فقط می‌دانی تسکی فرستادی، ولی نمی‌دانی چه شد.

---

## 📖 بخش ۲: شش وضعیت اصلی تسک

<div align='right' dir='rtl'>

<span dir='rtl'>Celery وضعیت‌های مختلفی دارد، ولی ۶ تای اصلی که در ۹۹٪ پروژه‌ها می‌بینی این‌هاست:

</div>

<div align='center' dir='rtl'>

| وضعیت | معنی | کِی اتفاق می‌افتد؟ |
|-------|------|---------------------|
| <span dir='ltr'>`PENDING`</span> |<span dir='rtl'> در انتظار </span>|<span dir='rtl'> تسک در صف است، ولی Worker هنوز آن را برنداشته. **همچنین** اگر Celery تسک را نشناسد، همین وضعیت را برمی‌گرداند. </span>|
| <span dir='ltr'>`STARTED`</span> |<span dir='rtl'> در حال اجرا </span>|<span dir='rtl'> Worker تسک را برداشته و مشغول اجراست. (فقط اگر <span dir='ltr'>`CELERY_TASK_TRACK_STARTED=True`</span> باشد.) </span>|
| <span dir='ltr'>`RETRY`</span> |<span dir='rtl'> در حال تلاش مجدد </span>|<span dir='rtl'> تسک شکست خورد، ولی Celery تصمیم گرفت دوباره تلاش کند. </span>|
| <span dir='ltr'>`SUCCESS`</span> |<span dir='rtl'> موفق </span>|<span dir='rtl'> تسک با موفقیت تمام شد و نتیجه دارد. </span>|
| <span dir='ltr'>`FAILURE`</span> |<span dir='rtl'> ناموفق </span>|<span dir='rtl'> تسک با خطا تمام شد و retry دیگر وجود ندارد (یا تمام شد). </span>|
| <span dir='ltr'>`REVOKED`</span> |<span dir='rtl'> لغو شده </span>|<span dir='rtl'> کسی به‌طور دستی تسک را لغو کرد (نادر است). </span>|

</div>

### وضعیت‌های اضافی (برای موارد خاص)

این‌ها را کمتر می‌بینی، ولی بد نیست بدانی:

<div align='center' dir='rtl'>

| وضعیت | معنی |
|-------|------|
| <span dir='ltr'>`RECEIVED`</span> |<span dir='rtl'> Worker تسک را دریافت کرد ولی هنوز اجرا نکرده. </span>|
| <span dir='ltr'>`REJECTED`</span> |<span dir='rtl'> تسک رد شد (مثلاً به خاطر memory limit). </span>|
| <span dir='ltr'>`IGNORED`</span> |<span dir='rtl'> تسک نادیده گرفته شد (نادر). </span>|

</div>

### چرا `STARTED` به‌طور پیش‌فرض نمایش داده نمی‌شود؟

<div align='right' dir='rtl'>

<span dir='rtl'>Celery به‌طور پیش‌فرض فقط وضعیت شروع و پایان را ثبت می‌کند (نه شروع اجرا). برای اینکه `STARTED` را هم ببینی، باید این تنظیم را در `settings.py` اضافه کنی:</span>

</div>

```python
CELERY_TASK_TRACK_STARTED = True
```

**چرا پیش‌فرض خاموش است؟** چون هر بار که وضعیت تغییر می‌کند، Celery یک پیام به Result Backend می‌فرستد. اگر تعداد تسک‌ها زیاد باشد، این یک بار اضافی روی Redis است. برای پروژه‌های کوچک، روشن کردنش مشکلی ندارد. برای پروژه‌های بزرگ، باید هزینه‌اش را حساب کنی.

---

## 📖 بخش ۳: چطور وضعیت یک تسک را بخوانیم؟

<div align='right' dir='rtl'>

### <span dir='rtl'>`AsyncResult` — پنجره‌ای به وضعیت تسک</span>

</div>

فرض کن یک تسک به صف فرستادی و `task_id` آن را داری. چطور بفهمی وضعیتش چیست؟

**جواب: `AsyncResult`.**

```python
from celery.result import AsyncResult

result = AsyncResult(task_id)
print(result.state)   # مثلاً "SUCCESS" یا "PENDING"
print(result.ready()) # True اگر تسک تمام شده باشد (موفق یا ناموفق)
print(result.result)  # نتیجه (فقط اگر SUCCESS باشد)
print(result.info)    # اطلاعات (خطا اگر FAILURE، نتیجه اگر SUCCESS)
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | توضیح کامل |
|----|------------|
| <span dir='ltr'>`from celery.result import AsyncResult`</span> |<span dir='rtl'> کلاس `AsyncResult` را از Celery وارد می‌کنیم. این کلاس وظیفه‌اش **خواندن وضعیت یک تسک** از Result Backend است. </span>|
| <span dir='ltr'>`result = AsyncResult(task_id)`</span> |<span dir='rtl'> یک شیء `AsyncResult` می‌سازیم و `task_id` را بهش می‌دهیم. Celery از این id استفاده می‌کند تا در <span dir='ltr'>Redis</span> <span dir='ltr'>DB 1</span> (Result Backend) دنبال وضعیت آن تسک بگردد. </span>|
| <span dir='ltr'>`print(result.state)`</span> |<span dir='rtl'> وضعیت فعلی تسک را چاپ می‌کند. یکی از ۶ وضعیتی که در بخش ۲ دیدیم. </span>|
| <span dir='ltr'>`print(result.ready())`</span> |<span dir='rtl'> یک `True/False` برمی‌گرداند: `True` اگر تسک **تمام** شده باشد (چه موفق چه ناموفق)، `False` اگر هنوز در جریان باشد. </span>|
| <span dir='ltr'>`print(result.result)`</span> |<span dir='rtl'> **نتیجه‌ی برگشتی تسک** را برمی‌گرداند (اگر `SUCCESS` باشد). اگر تسک هنوز تمام نشده یا شکست خورده، `None` برمی‌گرداند. </span>|
| <span dir='ltr'>`print(result.info)`</span> |<span dir='rtl'> اطلاعات کامل‌تر: اگر `SUCCESS` باشد، همان نتیجه؛ اگر `FAILURE` باشد، شیء خطا (Exception) را برمی‌گرداند. </span>|

</div>

### نکته‌ی مهم: `task_id` از کجا می‌آید؟

وقتی <span dir='ltr'>`.delay()`</span> را صدا می‌زنی، Celery یک `AsyncResult` برمی‌گرداند که ویژگی `id` آن همان `task_id` است:

```python
task = generate_sales_report.delay("2026-11-01", "2026-11-30")
print(task.id)  # مثلاً "8bca8621-caa3-407e-a5aa-6952c487a192"
```

این `task.id` را می‌توانی در دیتابیس ذخیره کنی یا در URL بگذاری تا بعداً وضعیتش را بخوانی. **دقیقاً کاری که در پروژه ۰۴ می‌کنیم.**

---

## 📖 بخش ۴: چرا Retry مهم است؟

### داستان واقعی

فرض کن یک فروشگاه اینترنتی داری. هر شب ساعت ۲، یک تسک گزارش فروش روزانه را تولید می‌کند. یک شب، سرور فایل‌ها (S3 یا هر فضای ذخیره‌سازی) به مدت ۵ دقیقه قطع می‌شود. تسک شروع می‌کند، ولی موقع ذخیره‌ی PDF، با خطا مواجه می‌شود.

بدون retry چه اتفاقی می‌افتد؟

<div align='right' dir='rtl'>

<span dir='rtl'>1. تسک شکست می‌خورد.</span> <br>
<span dir='rtl'>2. گزارش تولید نمی‌شود.</span> <br>
<span dir='rtl'>3. مدیر صبح می‌آید و گزارش را نمی‌بیند.</span> <br>
<span dir='rtl'>4. **هیچ‌کس نمی‌داند چرا.** فقط یک خطای نامفهوم در لاگ است.</span> <br>

</div>

با retry چه اتفاقی می‌افتد؟

<div align='right' dir='rtl'>

<span dir='rtl'>1. تسک شکست می‌خورد.</span> <br>
<span dir='rtl'>2. Celery خودکار ۲ ثانیه صبر می‌کند و دوباره تلاش می‌کند.</span> <br>
<span dir='rtl'>3. باز شکست می‌خورد، ۴ ثانیه صبر می‌کند، باز تلاش می‌کند.</span> <br>
<span dir='rtl'>4. در تلاش سوم، سرور S3 برگشته و **تسک موفق می‌شود**.</span> <br>
<span dir='rtl'>5. مدیر صبح گزارش را می‌بیند و نمی‌فهمد که چه اتفاقی افتاده بود.</span> <br>

</div>

**این جادوی retry است:** خطاهای موقت (transient errors) خودکار حل می‌شوند، بدون اینکه کسی متوجه شود.

### خطاهای موقت vs خطاهای دائمی

<div align='center' dir='rtl'>

| نوع خطا | مثال |<span dir='rtl'> Retry مفید است؟ </span>|
|---------|------|------------------|
|<span dir='rtl'> **موقت (Transient)** </span>|<span dir='rtl'> قطعی شبکه، سرور موقتاً در دسترس نیست، rate limit </span>|<span dir='rtl'> ✅ بله، قطعاً </span>|
|<span dir='rtl'> **دائمی (Permanent)** </span>|<span dir='rtl'> داده‌ی ورودی نامعتبر، خطای منطقی، فایل حذف شده </span>|<span dir='rtl'> ❌ نه، retry فقط وقت تلف می‌کند </span>|

</div>

**نکته‌ی مهم:** retry برای خطاهای **موقت** ساخته شده. اگر خطا **دائمی** است، retry بی‌فایده است. باید طوری پیکربندی کنی که فقط خطاهای موقت retry شوند (در بخش ۵ می‌بینیم چطور).

---

## 📖 بخش ۵: مکانیزم Retry در Celery

<div align='right' dir='rtl'>

<span dir='rtl'>Celery سه راه برای retry دارد. به ترتیب سادگی:</span>

</div>

### راه ۱: `autoretry_for` — ساده‌ترین و توصیه‌شده

```python
@shared_task(autoretry_for=(Exception,), max_retries=3)
def my_task():
    ...
```

**معنی:** «اگر هر خطایی (`Exception`) رخ داد، خودکار retry کن. حداکثر ۳ بار.»

### راه ۲: `retry_backoff` — با فاصله‌ی افزایشی

```python
@shared_task(autoretry_for=(Exception,), retry_backoff=True, max_retries=3)
def my_task():
    ...
```

**معنی:** «همون بالا، ولی بین تلاش‌ها فاصله بگذار.» فاصله‌ها: **<span dir='ltr'>۰s</span> ← <span dir='ltr'>۲s</span> ← <span dir='ltr'>۴s</span> ← <span dir='ltr'>۸s</span> ← ...** (هر بار دو برابر).

**چرا این‌طوری؟** تصور کن ۱۰۰۰ تسک همزمان با خطا مواجه می‌شن. اگر همه بلافاصله retry کنن، دوباره به سرور فشار می‌آرن و باز خطا می‌دن. با backoff، هر تسک صبر می‌کند و فشار پخش می‌شود.

**نکته:** Celery برای جلوگیری از «thundering herd» (همه همزمان) یک **jitter تصادفی** هم اضافه می‌کند.

### راه ۳: <span dir='ltr'>`self.retry()`</span> — کنترل کامل دستی

```python
@shared_task(bind=True, max_retries=3)
def my_task(self):
    try:
        do_something()
    except SomeError as exc:
        raise self.retry(exc=exc, countdown=5)
```

**معنی:** «دستی retry کن، ۵ ثانیه صبر کن.»

### کدام را انتخاب کنیم؟

برای ۹۰٪ موارد، **راه ۱ یا ۲** کافی است. راه ۳ فقط وقتی لازم است که بخواهی منطق پیچیده داشته باشی (مثلاً فقط خطاهای خاصی retry شوند).

<div align='right' dir='rtl'>

### <span dir='rtl'>`max_retries=3` یعنی چه؟</span>

</div>

یعنی **حداکثر ۳ بار تلاش**. اگر تلاش سوم هم شکست خورد، تسک به وضعیت `FAILURE` می‌رود و دیگر تلاشی نمی‌شود.

**نکته‌ی مهم:** `max_retries=3` یعنی **کل تلاش‌ها ۴ بار است** (۱ بار اولیه + ۳ retry)؟ **نه!** `max_retries=3` یعنی **کل تلاش‌ها ۳ بار**. اولی + دو retry.

> 🎯 **نکته‌ی حرفه‌ای:** برای تسک‌های حیاتی، `max_retries` را بیشتر بگذار (مثلاً ۵ یا ۱۰). برای تسک‌های غیرحیاتی، کمتر (۲ یا ۳) تا صف شلوغ نشود.

---

## 📖 بخش ۶: `bind=True` و `self.request`

<div align='right' dir='rtl'>

### <span dir='rtl'>`bind=True` چیست؟</span>

</div>

به‌طور پیش‌فرض، تسک به شیء خودش دسترسی ندارد. با `bind=True`، اولین پارامتر تابع `self` می‌شود و به اطلاعات تسک دسترسی پیدا می‌کند.

**بدون `bind=True`:**

```python
@shared_task
def my_task(x, y):
    # هیچ راهی برای فهمیدن "چندمین تلاش" یا "چی شد" وجود ندارد
    pass
```

**با `bind=True`:**

```python
@shared_task(bind=True, max_retries=3)
def my_task(self, x, y):
    # self.request.retries = تعداد retry های انجام‌شده
    # self.request.id = task_id
    # self.request.retries + 1 = شماره‌ی تلاش فعلی
    print(f"Attempt {self.request.retries + 1}")
```

<div align='right' dir='rtl'>

### <span dir='rtl'>`self.request` چیست؟</span>

</div>

یک شیء است که اطلاعات تسک جاری را نگه می‌دارد:

<div align='center' dir='rtl'>

| ویژگی | معنی |
|-------|------|
| <span dir='ltr'>`self.request.id`</span> |<span dir='rtl'> شناسه‌ی تسک (همان <span dir='ltr'>`task_id`</span>) </span>|
| <span dir='ltr'>`self.request.retries`</span> |<span dir='rtl'> تعداد retry های انجام‌شده (شروع از ۰) </span>|
| <span dir='ltr'>`self.request.args`</span> |<span dir='rtl'> آرگومان‌های تسک (همان‌هایی که در <span dir='ltr'>`.delay()`</span> پاس دادی) </span>|
| <span dir='ltr'>`self.request.kwargs`</span> |<span dir='rtl'> آرگومان‌های کلیدواژه‌ای </span>|
| <span dir='ltr'>`self.request.hostname`</span> |<span dir='rtl'> نام Worker که تسک را اجرا می‌کند </span>|

</div>

**چرا `bind=True` مهم است؟** چون به تو اجازه می‌دهد **منطق شرطی** داشته باشی:

```python
@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3)
def my_task(self):
    if self.request.retries == 0:
        # این اولین تلاش است
        pass
    else:
        # این یک retry است
        pass
```

---

## 📖 بخش ۷ (مهم‌ترین بخش): کِی از Celery استفاده کنیم و کِی نه؟

تا اینجا یاد گرفتیم **چطور** از Celery استفاده کنیم. حالا مهم‌تر از آن: **کِی** استفاده کنیم؟

این بخش، خیلی از دوره‌های Celery را از هم جدا می‌کند. اکثر دوره‌ها فقط یاد می‌دهند چطور Celery را راه بیندازی، ولی نمی‌گویند **کجا به کار می‌آید و کجا نه**. نتیجه: دانشجو بعد از دوره شروع می‌کند همه‌چیز را با Celery انجام دهد — حتی جاهایی که لازم نیست.

### قاعده‌ی طلایی

**هر کاری که بیش از ۱ ثانیه طول می‌کشد و نتیجه‌اش فوری لازم نیست ← Celery.**

همین. بقیه‌اش جزئیات است.

### 🟢 ۱۲ کاربرد واقعی Celery (بازار کار)

**۱. ارسال ایمیل‌های تراکنشی**

<div align='right' dir='rtl'>

<span dir='rtl'>• ثبت‌نام، فراموشی رمز، فاکتور خرید، تأیید سفارش.</span> <br>
<span dir='rtl'>• چرا Celery؟ ارسال ایمیل ۲-۵ ثانیه طول می‌کشد و اگر SMTP قطع شود، retry ضروری است.</span> <br>
<span dir='rtl'>• **مثال بازار:** هر فروشگاه اینترنتی، SaaS، و اپ موبایل.</span> <br>

</div>

**۲. ارسال پیامک و اعلان پوش (Push Notification)**

<div align='right' dir='rtl'>

<span dir='rtl'>• تأیید شماره، اعلان سفارش، هشدارهای امنیتی.</span> <br>
<span dir='rtl'>• چرا <span dir='ltr'>Celery</span>؟ APIهای SMS و FCM کند و ناپایدارند.</span> <br>

</div>

**۳. پردازش تصویر**

<div align='right' dir='rtl'>

<span dir='rtl'>• تغییر اندازه، اضافه کردن واترمارک، تبدیل فرمت، استخراج متادیتا.</span> <br>
<span dir='rtl'>• چرا Celery؟ پردازش تصویر حجیم CPU-intensive است و می‌تواند ثانیه‌ها طول بکشد.</span> <br>
<span dir='rtl'>• **مثال بازار:** شبکه‌های اجتماعی (آپلود پروفایل)، مارکت‌پلیس‌ها (آپلود محصول).</span> <br>

</div>

**۴. پردازش ویدئو**

<div align='right' dir='rtl'>

<span dir='rtl'>• تبدیل فرمت، تولید thumbnail، پخش آنلاین (transcoding).</span> <br>
<span dir='rtl'>• چرا Celery؟ ویدئو می‌تواند دقیقه‌ها یا ساعت‌ها طول بکشد.</span> <br>
<span dir='rtl'>• **مثال بازار:** YouTube، آپارات، هر سیستم LMS.</span> <br>

</div>

**۵. تولید گزارش**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>PDF</span>، <span dir='ltr'>Excel</span>، <span dir='ltr'>CSV</span> از داده‌های حجیم.</span> <br>
<span dir='rtl'>• چرا Celery؟ گزارش از ۱۰۰,۰۰۰ رکورد می‌تواند دقیقه‌ها طول بکشد.</span> <br>
<span dir='rtl'>• **مثال بازار:** داشبوردهای مدیریتی، سیستم‌های حسابداری، CRM.</span> <br>
<span dir='rtl'>• **دقیقاً پروژه ۰۴ همین بود.**</span> <br>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>**۶. Web Scraping و جمع‌آوری داده**</span>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>• گرفتن قیمت از رقبا، جمع‌آوری اخبار، رصد شبکه‌های اجتماعی.</span> <br>
<span dir='rtl'>• چرا Celery؟ اسکرپینگ کند است (به خاطر rate limit سایت‌ها) و باید زمان‌بندی شود.</span> <br>
<span dir='rtl'>• **مثال بازار:** مقایسه‌گرهای قیمت، پلتفرم‌های تحلیل بازار.</span> <br>

</div>

**۷. واردات/صادرات داده**

<div align='right' dir='rtl'>

<span dir='rtl'>• آپلود فایل Excel با ۵۰,۰۰۰ ردیف، خروجی گرفتن از دیتابیس.</span> <br>
<span dir='rtl'>• چرا Celery؟ پردازش ردیف‌به‌ردیف کند است و کاربر نمی‌تواند منتظر بماند.</span> <br>
<span dir='rtl'>• **مثال بازار:** هر داشبوردی که «واردات از Excel» دارد.</span> <br>

</div>

**۸. پردازش سفارش‌های فروشگاهی**

<div align='right' dir='rtl'>

<span dir='rtl'>• کم کردن موجودی، صدور فاکتور، ارسال اعلان، به‌روزرسانی انبار.</span> <br>
<span dir='rtl'>• چرا Celery؟ این‌ها تراکنش‌های چندمرحله‌ای هستند و باید پایدار باشند.</span> <br>
<span dir='rtl'>• **مثال بازار:** دیجی‌کالا، آمازون، هر فروشگاه آنلاین.</span> <br>

</div>

**۹. همگام‌سازی با سرویس‌های خارجی**

<div align='right' dir='rtl'>

<span dir='rtl'>• ارسال داده به CRM، دریافت داده از ERP، همگام‌سازی با Google Calendar.</span> <br>
<span dir='rtl'>• چرا Celery؟ APIهای خارجی ممکن است کند یا قطع باشند.</span> <br>

</div>

**۱۰. تسک‌های زمان‌بندی‌شده (Cron-like)**

<div align='right' dir='rtl'>

<span dir='rtl'>• گزارش شبانه، پاک‌سازی داده‌های قدیمی، ارسال ایمیل هفتگی.</span> <br>
<span dir='rtl'>• چرا Celery؟ با **Celery Beat** می‌شود زمان‌بندی کرد (درس ۷).</span> <br>
<span dir='rtl'>• **مثال بازار:** هر سیستمی که «هر شب ساعت ۲» کاری انجام می‌دهد.</span> <br>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>**۱۱. Rate Limiting و کنترل دسترسی**</span>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>• محدود کردن تعداد درخواست‌های کاربر به یک API.</span> <br>
<span dir='rtl'>• چرا Redis؟ Redis برای شمارش سریع و atomic عالی است.</span> <br>
<span dir='rtl'>• **مثال بازار:** هر API عمومی که محدودیت نرخ دارد.</span> <br>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>**۱۲. Distributed Locks (قفل توزیع‌شده)**</span>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>• جلوگیری از اجرای همزمان یک تسک روی دو Worker.</span> <br>
<span dir='rtl'>• چرا Redis؟ Redis دستور <span dir='ltr'>atomic</span> `SET NX` دارد.</span> <br>
<span dir='rtl'>• **مثال بازار:** هر سیستمی که نمی‌خواهد دو نفر همزمان یک صندلی را رزرو کنند.</span> <br>

</div>

---

### 🔴 ۶ جایی که **نباید** از Celery استفاده کنی

این بخش مهم‌تر از بخش قبلی است. خیلی‌ها اشتباه می‌کنند و همه‌چیز را Celery می‌کنند.

**۱. پاسخ‌های فوری HTTP**

<div align='right' dir='rtl'>

<span dir='rtl'>• اگر کاربر روی دکمه می‌زند و باید **بلافاصله** نتیجه ببیند، Celery اشتباه است.</span> <br>
<span dir='rtl'>• **مثال:** جستجو در محصولات، ورود به حساب، صفحه اصلی سایت.</span> <br>
<span dir='rtl'>• **جایگزین:** کد را در ویو اجرا کن، بهینه‌اش کن (کش، index).</span> <br>

</div>

**۲. کارهای زیر ۱۰۰ میلی‌ثانیه**

<div align='right' dir='rtl'>

<span dir='rtl'>• اگر کار سریع است، هزینه‌ی <span dir='ltr'>Redis</span> + Worker بیشتر از فایده‌اش است.</span> <br>
<span dir='rtl'>• **مثال:** یک محاسبه‌ی ساده، یک کوئری دیتابیس کوچک.</span> <br>
<span dir='rtl'>• **جایگزین:** همون‌جا اجرا کن.</span> <br>

</div>

**۳. تراکنش‌هایی که باید atomic بمانند**

<div align='right' dir='rtl'>

<span dir='rtl'>• اگر یک عملیات باید همه‌یا‌هیچ باشد و با خطا برگردد، Celery خطرناک است.</span> <br>
<span dir='rtl'>• **مثال:** انتقال پول بین دو حساب، رزرو صندلی.</span> <br>
<span dir='rtl'>• **جایگزین:** <span dir='ltr'>`transaction.atomic()`</span> جنگو.</span> <br>
<span dir='rtl'>• **نکته:** اگر مجبوری Celery استفاده کنی، الگوی Saga را پیاده کن (درس ۶).</span> <br>

</div>

**۴. کارهایی که نیاز به immediate feedback دارند**

<div align='right' dir='rtl'>

<span dir='rtl'>• اگر کاربر منتظر است تا **همون لحظه** بدونه چه شد، <span dir='ltr'>Celery</span> UX را خراب می‌کند.</span> <br>
<span dir='rtl'>• **مثال:** پرداخت آنلاین (کاربر منتظر تأیید است).</span> <br>
<span dir='rtl'>• **جایگزین:** اگر کند است، بهینه کن. اگر باز کند است، Celery با polling (مثل پروژه ۰۴).</span> <br>

</div>

**۵. کارهای بسیار کوتاه ولی بسیار زیاد (High Throughput)**

<div align='right' dir='rtl'>

<span dir='rtl'>• اگر ۱۰,۰۰۰ تسک در ثانیه داری و هر کدام ۱۰ میلی‌ثانیه است، Redis گلوگاه می‌شود.</span> <br>
<span dir='rtl'>• **جایگزین:** batch processing، یا ابزارهای سبک‌تر مثل `huey`، یا صف داخلی (in-process queue).</span> <br>

</div>

**۶. کارهایی که خروجی‌شان هیچ‌وقت لازم نمی‌شود**

<div align='right' dir='rtl'>

<span dir='rtl'>• اگر نتیجه‌ی تسک هیچ‌وقت استفاده نمی‌شود، شاید اصلاً نیازی به صف نیست.</span> <br>
<span dir='rtl'>• **مثال:** لاگ کردن، آمارگیری ساده.</span> <br>
<span dir='rtl'>• **جایگزین:** همون‌جا انجام بده (اگر سریع است).</span> <br>

</div>

---

### 📋 جدول تصمیم‌گیری سریع

<div align='center' dir='rtl'>

| سؤال |<span dir='rtl'> اگر «بله» ← Celery </span>|
|-------|---------------------|
|<span dir='rtl'> کار بیش از ۱ ثانیه طول می‌کشد؟ | ✅ </span>|
|<span dir='rtl'> کاربر لازم نیست فوری نتیجه را ببیند؟ </span>| ✅ |
|<span dir='rtl'> خطا ممکن است رخ دهد و retry مفید است؟ </span>| ✅ |
|<span dir='rtl'> کار باید در پس‌زمینه اجرا شود تا UI قفل نشود؟ </span>| ✅ |
|<span dir='rtl'> کار باید زمان‌بندی شود (هر شب، هر ساعت)؟ </span>| ✅ |
|<span dir='rtl'> کار باید روی چند سرور پخش شود؟ </span>| ✅ |
|<span dir='rtl'> **اگر همه «نه» ← Celery لازم نیست** </span>| ❌ |

</div>

### 🎯 قاعده‌ی نهایی

<div align='right' dir='rtl'>

<span dir='rtl'>**Celery برای «کارهای کند و غیرفوری» است. برای «کارهای سریع و فوری» از خود جنگو استفاده کن.**</span>

</div>

هر وقت شک کردی، این سؤال را بپرس: **«اگر این کار ۳۰ ثانیه طول بکشد، کاربر ناراحت می‌شود؟»**

<div align='right' dir='rtl'>

<span dir='rtl'>• اگر **بله** ← Celery (کاربر منتظر نمی‌ماند، در پس‌زمینه اجرا می‌شود).</span> <br>
<span dir='rtl'>• اگر **نه** ← همون‌جا اجرا کن (کاربر می‌تواند منتظر بماند، نیازی به پیچیدگی نیست).</span> <br>

</div>

---

## 🧪 بخش ۸: تشریح خط‌به‌خط کد پروژه ۰۴

حالا بریم سراغ کد. هر فایل را کامل توضیح می‌دهیم.

### فایل `requirements.txt`

```text
Django==5.0.6
celery==5.4.0
redis>=6.1.0
packaging==24.2
reportlab==4.2.2
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | توضیح کامل |
|----|------------|
| <span dir='ltr'>`Django==5.0.6`</span> |<span dir='rtl'> فریم‌ورک جنگو، دقیقاً نسخه ۵.۰.۶. </span>|
| <span dir='ltr'>`celery==5.4.0`</span> |<span dir='rtl'> کتابخانه‌ی صف تسک، دقیقاً نسخه ۵.۴.۰. </span>|
| <span dir='ltr'>`redis>=6.1.0`</span> |<span dir='rtl'> کلاینت Redis برای پایتون، حداقل نسخه ۶.۱.۰. چرا حداقل؟ چون `kombu` (زیرمجموعه‌ی Celery) از این نسخه به بالا با Redis کار می‌کند. </span>|
| <span dir='ltr'>`packaging==24.2`</span> |<span dir='rtl'> کتابخانه‌ی کوچک برای مقایسه‌ی نسخه‌ها. `kombu` به آن نیاز دارد. </span>|
| <span dir='ltr'>`reportlab==4.2.2`</span> |<span dir='rtl'> کتابخانه‌ی تولید PDF. نسخه ۴.۲.۲. </span>|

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

**تشریح خط به خط (کامل، با تکرار عمدی):**

<div align='center' dir='rtl'>

| خط | توضیح کامل |
|----|------------|
| <span dir='ltr'>`import os`</span> |<span dir='rtl'> ماژول `os` را وارد می‌کنیم. کارش دسترسی به **متغیرهای محیطی سیستم‌عامل** است. ما فقط از `os.environ.setdefault` استفاده می‌کنیم. </span>|
| <span dir='ltr'>`from celery import Celery`</span> |<span dir='rtl'> از پکیج `celery`، فقط کلاس `Celery` را وارد می‌کنیم. این کلاس قلب سیستم ماست. </span>|
| <span dir='ltr'>`os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")`</span> |<span dir='rtl'> **این خط حیاتی است.** به پایتون می‌گوییم: «اگر کسی از قبل نگفته فایل تنظیمات جنگو کدام است، از `config.settings` استفاده کن». چرا؟ چون Celery قبل از جنگو بالا می‌آید و باید بداند تنظیمات کجاست. `setdefault` یعنی «اگر تنظیم شده، دست نزن؛ اگه نشده، این مقدار را بذار». </span>|
| <span dir='ltr'>`app = Celery("config")`</span> |<span dir='rtl'> یک **نمونه** از کلاس Celery می‌سازیم و اسمش را `app` می‌گذاریم. `"config"` اسم اختیاری است (معمولاً اسم پوشه‌ی پروژه). از این به بعد، هر جا Celery لازم است، از `app` استفاده می‌کنیم. </span>|
| <span dir='ltr'>`app.config_from_object("django.conf:settings", namespace="CELERY")`</span> |<span dir='rtl'> به Celery می‌گوییم: «تنظیماتت را از فایل تنظیمات جنگو بخوان، ولی فقط آن‌هایی که با پیشوند `CELERY_` شروع می‌شوند». مثلاً `CELERY_BROKER_URL` دیده می‌شود، ولی `MY_VAR` نه. </span>|
| <span dir='ltr'>`app.autodiscover_tasks()`</span> |<span dir='rtl'> به Celery می‌گوییم: «خودت برو در همه‌ی اپ‌های نصب‌شده دنبال فایل `tasks.py` بگرد و تسک‌ها را ثبت کن». **بدون این خط، Celery تسک‌ها را نمی‌شناسد.** </span>|
| <span dir='ltr'>`app.conf.broker_connection_retry_on_startup = True`</span> |<span dir='rtl'> اگر Worker در شروع نتوانست به Broker وصل شود، به جای کرش، تلاش مجدد کند. (این خط از هشدار `CPendingDeprecationWarning` هم جلوگیری می‌کند.) </span>|

</div>

---

### فایل `config/__init__.py`

```python
from .celery import app as celery_app

__all__ = ("celery_app",)
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | توضیح کامل |
|----|------------|
| <span dir='ltr'>`from .celery import app as celery_app`</span> |<span dir='rtl'> از فایل `celery.py` (در همین پوشه)، شیء `app` را وارد می‌کنیم و در همین‌جا اسمش را `celery_app` می‌گذاریم. نقطه (`.`) یعنی «همین پوشه». `as` یعنی «با این اسم جدید صدایش کن». </span>|
| <span dir='ltr'>`__all__ = ("celery_app",)`</span> |<span dir='rtl'> یک متغیر استاندارد پایتون. می‌گوید: «وقتی کسی از این ماژول <span dir='ltr'>`import *`</span> کرد، فقط این اسم‌ها را بیاور». این خط تضمین می‌کند جنگو **در همان لحظه‌ی اول بالا آمدن** این فایل را اجرا کند و Celery لود شود. **بدون این، Celery هرگز لود نمی‌شود.** </span>|

</div>

---

### فایل `config/settings.py` (تغییرات)

**تغییر ۱:** در `INSTALLED_APPS` این خط را اضافه کن:

```python
"reports",
```

**تشریح:** اپ `reports` را به لیست اپ‌های نصب‌شده اضافه می‌کنیم. بدون این خط، جنگو اپ را نمی‌شناسد و Celery فایل `tasks.py` داخلش را پیدا نمی‌کند.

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

# Enable STARTED state so we can see tasks that are actively running
CELERY_TASK_TRACK_STARTED = True

# Media files (uploaded / generated files)
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | توضیح کامل |
|----|------------|
| <span dir='ltr'>`CELERY_BROKER_URL = "redis://localhost:6379/0"`</span> |<span dir='rtl'> آدرس Broker. <span dir='ltr'>`redis://`</span> یعنی پروتکل Redis. <span dir='ltr'>`localhost`</span> یعنی همین کامپیوتر. `6379` پورت پیش‌فرض. <span dir='ltr'>`/0`</span> یعنی **دیتابیس شماره ۰** (صف تسک‌ها). </span>|
| <span dir='ltr'>`CELERY_RESULT_BACKEND = "redis://localhost:6379/1"`</span> |<span dir='rtl'> آدرس Result Backend. <span dir='ltr'>`/1`</span> یعنی **دیتابیس شماره ۱** (نتیجه تسک‌ها). جدا از صف. </span>|
| <span dir='ltr'>`CELERY_ACCEPT_CONTENT = ["json"]`</span> |<span dir='rtl'> فقط JSON قبول کن. JSON امن است (برخلاف `pickle` که خطرناک است). </span>|
| <span dir='ltr'>`CELERY_TASK_SERIALIZER = "json"`</span> |<span dir='rtl'> تسک‌ها با JSON بسته‌بندی شوند. </span>|
| <span dir='ltr'>`CELERY_RESULT_SERIALIZER = "json"`</span> |<span dir='rtl'> نتایج با JSON ذخیره شوند. </span>|
| <span dir='ltr'>`CELERY_TIMEZONE = "Asia/Tehran"`</span> |<span dir='rtl'> منطقه زمانی Celery. برای تسک‌های زمان‌بندی‌شده (درس ۷) مهم است. </span>|
| <span dir='ltr'>`CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True`</span> |<span dir='rtl'> اگر Worker در شروع نتوانست به Broker وصل شود، دوباره تلاش کند. </span>|
| <span dir='ltr'>`CELERY_TASK_TRACK_STARTED = True`</span> |<span dir='rtl'> **این خط مخصوص پروژه ۰۴ است.** باعث می‌شود وضعیت `STARTED` ثبت شود (نه فقط `PENDING` و `SUCCESS`). بدون این، کاربر هیچ‌وقت نمی‌فهمد تسک در حال اجراست یا هنوز در صف است. </span>|
| <span dir='ltr'>`MEDIA_URL = "/media/"`</span> |<span dir='rtl'> آدرس URL برای فایل‌های media. فایل PDF از این آدرس قابل دسترسی است. </span>|
| <span dir='ltr'>`MEDIA_ROOT = BASE_DIR / "media"`</span> |<span dir='rtl'> مسیر فیزیکی روی دیسک. `BASE_DIR` پوشه‌ی ریشه‌ی پروژه است. فایل‌های PDF در <span dir='ltr'>`<project>/media/reports/`</span> ذخیره می‌شوند. </span>|

</div>

---

### فایل `config/urls.py`

```python
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("admin/", admin.site.urls),
    path("reports/", include("reports.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | توضیح کامل |
|----|------------|
| <span dir='ltr'>`from django.contrib import admin`</span> |<span dir='rtl'> پنل مدیریت جنگو. </span>|
| <span dir='ltr'>`from django.urls import path, include`</span> |<span dir='rtl'> `path` برای تعریف مسیر، `include` برای وارد کردن URLهای اپ دیگر. </span>|
| <span dir='ltr'>`from django.conf import settings`</span> |<span dir='rtl'> شیء `settings` برای دسترسی به تنظیمات (مثل `MEDIA_URL`). </span>|
| <span dir='ltr'>`from django.conf.urls.static import static`</span> |<span dir='rtl'> تابع `static` برای **سرو کردن فایل‌های media در حالت توسعه**. در production این کار را Nginx یا CDN انجام می‌دهد. </span>|
| <span dir='ltr'>`path("admin/", admin.site.urls),`</span> |<span dir='rtl'> آدرس `/admin/` به پنل مدیریت. </span>|
| <span dir='ltr'>`path("reports/", include("reports.urls")),`</span> |<span dir='rtl'> هر آدرسی که با <span dir='ltr'>`reports/`</span> شروع شود، به `reports/urls.py` هدایت شود. </span>|
| <span dir='ltr'>`if settings.DEBUG:`</span> |<span dir='rtl'> فقط در حالت توسعه (وقتی `DEBUG=True` است). </span>|
| <span dir='ltr'>`urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)`</span> |<span dir='rtl'> به `urlpatterns` اضافه کن یک مسیر برای فایل‌های media. <span dir='ltr'>`static()`</span> یک الگوی URL می‌سازد که فایل‌ها را از `MEDIA_ROOT` سرو می‌کند. **بدون این خط، PDFها از طریق مرورگر قابل دانلود نیستند.** </span>|

</div>

---

### فایل `reports/tasks.py`

```python
import os
import time
from datetime import datetime

from celery import shared_task
from django.conf import settings
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


@shared_task(
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_backoff_max=10,
    max_retries=3,
)
def generate_sales_report(self, start_date_str, end_date_str, simulate_failure=False):
    attempt = self.request.retries + 1
    print(f"[Attempt {attempt}] Generating report: {start_date_str} to {end_date_str}")

    if simulate_failure and self.request.retries < 2:
        print(f"[Attempt {attempt}] Simulated failure - will retry")
        raise Exception(f"Simulated disk full on attempt {attempt}")

    time.sleep(3)

    reports_dir = os.path.join(settings.MEDIA_ROOT, "reports")
    os.makedirs(reports_dir, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"sales_report_{timestamp}.pdf"
    filepath = os.path.join(reports_dir, filename)

    c = canvas.Canvas(filepath, pagesize=A4)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, 800, "Sales Report")
    c.setFont("Helvetica", 12)
    c.drawString(50, 770, f"Period: {start_date_str} to {end_date_str}")
    c.drawString(50, 750, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    c.drawString(50, 700, "Product performance:")
    c.drawString(50, 680, "  - Product A: $1000")
    c.drawString(50, 660, "  - Product B: $2500")
    c.drawString(50, 640, "  - Product C: $750")
    c.drawString(50, 600, "Total sales: $4250")
    c.save()

    return {
        "filename": filename,
        "size_bytes": os.path.getsize(filepath),
    }
```

**تشریح خط به خط (با جزئیات کامل):**

<div align='center' dir='rtl'>

| خط | توضیح کامل |
|----|------------|
| <span dir='ltr'>`import os`</span> |<span dir='rtl'> ماژول `os` برای کار با مسیرها و فایل‌ها. </span>|
| <span dir='ltr'>`import time`</span> |<span dir='rtl'> ماژول `time` برای `sleep` کردن (شبیه‌سازی کار واقعی). </span>|
| <span dir='ltr'>`from datetime import datetime`</span> |<span dir='rtl'> کلاس `datetime` برای گرفتن زمان فعلی. </span>|
| <span dir='ltr'>`from celery import shared_task`</span> |<span dir='rtl'> دکوراتور `shared_task` برای تبدیل تابع به تسک Celery. </span>|
| <span dir='ltr'>`from django.conf import settings`</span> |<span dir='rtl'> شیء `settings` برای دسترسی به `MEDIA_ROOT`. </span>|
| <span dir='ltr'>`from reportlab.lib.pagesizes import A4`</span> |<span dir='rtl'> اندازه‌ی کاغذ A4 از ReportLab. </span>|
| <span dir='ltr'>`from reportlab.pdfgen import canvas`</span> |<span dir='rtl'> کلاس `canvas` برای کشیدن متن و شکل روی PDF. </span>|
| <span dir='ltr'>`@shared_task(...)`</span> |<span dir='rtl'> دکوراتور تسک با پارامترها: </span>|
| <span dir='ltr'>&nbsp;&nbsp;`bind=True,`</span> |<span dir='rtl'> اولین پارامتر تابع `self` می‌شود و به `self.request` دسترسی دارد. </span>|
| <span dir='ltr'>&nbsp;&nbsp;`autoretry_for=(Exception,),`</span> |<span dir='rtl'> هر خطایی رخ دهد، خودکار retry کن. </span>|
| <span dir='ltr'>&nbsp;&nbsp;`retry_backoff=True,`</span> |<span dir='rtl'> بین تلاش‌ها فاصله بگذار (exponential backoff). </span>|
| <span dir='ltr'>&nbsp;&nbsp;`retry_backoff_max=10,`</span> |<span dir='rtl'> حداکثر فاصله ۱۰ ثانیه باشد. </span>|
| <span dir='ltr'>&nbsp;&nbsp;`max_retries=3,`</span> |<span dir='rtl'> حداکثر ۳ بار تلاش. </span>|
| <span dir='ltr'>`def generate_sales_report(self, start_date_str, end_date_str, simulate_failure=False):`</span> |<span dir='rtl'> تعریف تسک. `self` به خاطر `bind=True`. سه پارامتر ورودی: تاریخ شروع، تاریخ پایان، و یک پارامتر برای تست. </span>|
| <span dir='ltr'>`attempt = self.request.retries + 1`</span> |<span dir='rtl'> شماره‌ی تلاش فعلی. `self.request.retries` تعداد retry های انجام‌شده است. در اولین اجرا `0` است، پس <span dir='ltr'>`+1`</span> می‌شود `1`. در دومین اجرا `1` است، پس <span dir='ltr'>`+1`</span> می‌شود `2`. </span>|
| <span dir='ltr'>`print(f"[Attempt {attempt}] Generating report: {start_date_str} to {end_date_str}")`</span> |<span dir='rtl'> پیام به لاگ Worker. کاربر می‌بیند کدام تلاش است. </span>|
| <span dir='ltr'>`if simulate_failure and self.request.retries < 2:`</span> |<span dir='rtl'> اگر پارامتر `simulate_failure` روشن باشد **و** هنوز ۲ retry انجام نشده باشد... </span>|
| <span dir='ltr'>&nbsp;&nbsp;`print(...)`</span> |<span dir='rtl'> پیام شکست شبیه‌سازی‌شده. </span>|
| <span dir='ltr'>&nbsp;&nbsp;`raise Exception(f"Simulated disk full on attempt {attempt}")`</span> |<span dir='rtl'> یک خطا raise کن. Celery این خطا را می‌گیرد و (به خاطر `autoretry_for`) retry می‌کند. **در تلاش سوم، `self.request.retries` می‌شود ۲، پس شرط `False` می‌شود و تسک موفق می‌شود.** </span>|
| <span dir='ltr'>`time.sleep(3)`</span> |<span dir='rtl'> ۳ ثانیه صبر کن (شبیه‌سازی کار واقعی). </span>|
| <span dir='ltr'>`reports_dir = os.path.join(settings.MEDIA_ROOT, "reports")`</span> |<span dir='rtl'> مسیر پوشه‌ی PDFها: <span dir='ltr'>`<project>/media/reports/`</span>. `os.path.join` مسیر را با `/` یا `\` مناسب می‌چسباند. </span>|
| <span dir='ltr'>`os.makedirs(reports_dir, exist_ok=True)`</span> |<span dir='rtl'> پوشه را بساز. `exist_ok=True` یعنی «اگر از قبل وجود داشت، خطا نده». </span>|
| <span dir='ltr'>`timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")`</span> |<span dir='rtl'> زمان فعلی به فرمت `YYYYMMDD_HHMMSS`. مثلاً `20261121_150354`. </span>|
| <span dir='ltr'>`filename = f"sales_report_{timestamp}.pdf"`</span> |<span dir='rtl'> نام فایل: `sales_report_20261121_150354.pdf`. **چرا timestamp؟** تا اگر چند گزارش در یک دقیقه تولید شد، فایل‌ها روی هم نیفتند. </span>|
| <span dir='ltr'>`filepath = os.path.join(reports_dir, filename)`</span> |<span dir='rtl'> مسیر کامل فایل. </span>|
| <span dir='ltr'>`c = canvas.Canvas(filepath, pagesize=A4)`</span> |<span dir='rtl'> یک PDF خالی با اندازه A4 بساز و ذخیره کن در `filepath`. </span>|
| <span dir='ltr'>`c.setFont("Helvetica-Bold", 16)`</span> |<span dir='rtl'> فونت را روی `Helvetica-Bold` با اندازه ۱۶ تنظیم کن. </span>|
| <span dir='ltr'>`c.drawString(50, 800, "Sales Report")`</span> |<span dir='rtl'> متن را در مختصات (50, 800) بنویس. مبدا از **پایین-چپ** است. </span>|
| <span dir='ltr'>`c.setFont("Helvetica", 12)`</span> |<span dir='rtl'> فونت را به `Helvetica` معمولی با اندازه ۱۲ تغییر بده. </span>|
| <span dir='ltr'>`c.drawString(50, 770, f"Period: {start_date_str} to {end_date_str}")`</span> |<span dir='rtl'> خط «دوره». </span>|
| <span dir='ltr'>`c.drawString(50, 750, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")`</span> |<span dir='rtl'> خط «زمان تولید». </span>|
| <span dir='ltr'>`c.drawString(50, 700, "Product performance:")`</span> |<span dir='rtl'> عنوان بخش عملکرد محصولات. </span>|
| <span dir='ltr'>`c.drawString(50, 680, "  - Product A: $1000")`</span> |<span dir='rtl'> خط محصول A. </span>|
| <span dir='ltr'>`c.drawString(50, 660, "  - Product B: $2500")`</span> |<span dir='rtl'> خط محصول B. </span>|
| <span dir='ltr'>`c.drawString(50, 640, "  - Product C: $750")`</span> |<span dir='rtl'> خط محصول C. </span>|
| <span dir='ltr'>`c.drawString(50, 600, "Total sales: $4250")`</span> |<span dir='rtl'> خط مجموع. </span>|
| <span dir='ltr'>`c.save()`</span> |<span dir='rtl'> **مهم:** PDF را نهایی و روی دیسک ذخیره کن. بدون این خط، فایل ساخته نمی‌شود. </span>|
| <span dir='ltr'>`return {...}`</span> |<span dir='rtl'> یک دیکشنری برگردان. Celery آن را در Result Backend ذخیره می‌کند. بعداً با `AsyncResult.result` قابل خواندن است. </span>|

</div>

---

### فایل `reports/views.py`

```python
import os

from celery.result import AsyncResult
from django.conf import settings
from django.http import JsonResponse, FileResponse, Http404
from django.shortcuts import render, redirect

from .tasks import generate_sales_report


def request_report(request):
    if request.method == "POST":
        start_date = request.POST.get("start_date", "").strip()
        end_date = request.POST.get("end_date", "").strip()
        simulate_failure = request.POST.get("simulate_failure") == "on"

        if not start_date or not end_date:
            return render(request, "reports/form.html", {
                "error": "Both dates are required."
            })

        task = generate_sales_report.delay(
            start_date, end_date, simulate_failure=simulate_failure
        )
        return redirect("report_status", task_id=task.id)

    return render(request, "reports/form.html")


def report_status(request, task_id):
    return render(request, "reports/status.html", {"task_id": task_id})


def task_status_json(request, task_id):
    result = AsyncResult(task_id)
    state = result.state

    payload = {"state": state, "ready": result.ready()}

    if state == "PENDING":
        payload["message"] = "Waiting in the queue..."
    elif state == "STARTED":
        payload["message"] = "Processing..."
    elif state == "RETRY":
        payload["message"] = "Failed once, retrying..."
    elif state == "SUCCESS":
        payload["message"] = "Done!"
        payload["result"] = result.result
    elif state == "FAILURE":
        payload["message"] = "Failed."
        payload["error"] = str(result.info)
    else:
        payload["message"] = f"State: {state}"

    return JsonResponse(payload)


def download_report(request, filename):
    filepath = os.path.join(settings.MEDIA_ROOT, "reports", filename)
    if not os.path.exists(filepath):
        raise Http404("Report not found")
    return FileResponse(open(filepath, "rb"), as_attachment=True, filename=filename)
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | توضیح کامل |
|----|------------|
| <span dir='ltr'>`import os`</span> |<span dir='rtl'> برای کار با مسیر فایل. </span>|
| <span dir='ltr'>`from celery.result import AsyncResult`</span> |<span dir='rtl'> کلاس `AsyncResult` برای خواندن وضعیت تسک. </span>|
| <span dir='ltr'>`from django.conf import settings`</span> |<span dir='rtl'> برای دسترسی به `MEDIA_ROOT`. </span>|
| <span dir='ltr'>`from django.http import JsonResponse, FileResponse, Http404`</span> |<span dir='rtl'> `JsonResponse` برای برگرداندن <span dir='ltr'>JSON</span>، `FileResponse` برای دانلود فایل، `Http404` برای خطای «یافت نشد». </span>|
| <span dir='ltr'>`from django.shortcuts import render, redirect`</span> |<span dir='rtl'> `render` برای نمایش قالب، `redirect` برای انتقال به آدرس. </span>|
| <span dir='ltr'>`from .tasks import generate_sales_report`</span> |<span dir='rtl'> تسک را از فایل `tasks.py` وارد کن. </span>|
| <span dir='ltr'>`def request_report(request):`</span> |<span dir='rtl'> ویو فرم و پردازش POST. </span>|
| <span dir='ltr'>`if request.method == "POST":`</span> |<span dir='rtl'> اگر کاربر فرم را submit کرده (POST). </span>|
| <span dir='ltr'>`start_date = request.POST.get("start_date", "").strip()`</span> |<span dir='rtl'> مقدار `start_date` را از فرم بگیر. اگر نبود، رشته خالی. <span dir='ltr'>`.strip()`</span> فاصله‌ها را حذف می‌کند. </span>|
| <span dir='ltr'>`end_date = request.POST.get("end_date", "").strip()`</span> |<span dir='rtl'> مقدار `end_date` را بگیر. </span>|
| <span dir='ltr'>`simulate_failure = request.POST.get("simulate_failure") == "on"`</span> |<span dir='rtl'> **این خط جالب است.** checkbox در HTML اگر تیک خورده باشد، مقدارش <span dir='ltr'>`"on"`</span> است. اگر تیک نخورده باشد، اصلاً ارسال نمی‌شود (`None`). پس <span dir='ltr'>`== "on"`</span> یک `True/False` برمی‌گرداند. </span>|
| <span dir='ltr'>`if not start_date or not end_date:`</span> |<span dir='rtl'> اگر یکی از تاریخ‌ها خالی بود... </span>|
| <span dir='ltr'>&nbsp;&nbsp;`return render(request, "reports/form.html", {"error": "Both dates are required."})`</span> |<span dir='rtl'> ...فرم را با خطا نشان بده. </span>|
| <span dir='ltr'>`task = generate_sales_report.delay(start_date, end_date, simulate_failure=simulate_failure)`</span> |<span dir='rtl'> **مهم‌ترین خط.** تسک را به صف می‌فرستد. **یک شیء `AsyncResult` برمی‌گرداند** که ویژگی `id` آن `task_id` است. توجه: `simulate_failure` با **keyword argument** پاس داده شده تا با پارامتر سوم تابع جابه‌جا نشود. </span>|
| <span dir='ltr'>`return redirect("report_status", task_id=task.id)`</span> |<span dir='rtl'> به صفحه‌ی وضعیت منتقل کن، و `task.id` را در URL بگذار. `redirect` با نام URL و پارامترها کار می‌کند (به‌جای ساختن URL دستی). </span>|
| <span dir='ltr'>`return render(request, "reports/form.html")`</span> |<span dir='rtl'> اگر GET بود، فرم خالی را نشان بده. </span>|
| <span dir='ltr'>`def report_status(request, task_id):`</span> |<span dir='rtl'> ویو صفحه‌ی وضعیت. `task_id` از URL می‌آید. </span>|
| <span dir='ltr'>`return render(request, "reports/status.html", {"task_id": task_id})`</span> |<span dir='rtl'> قالب `status.html` را با `task_id` رندر کن. </span>|
| <span dir='ltr'>`def task_status_json(request, task_id):`</span> |<span dir='rtl'> ویوی JSON که مرورگر هر ۱.۵ ثانیه صدا می‌زند. </span>|
| <span dir='ltr'>`result = AsyncResult(task_id)`</span> |<span dir='rtl'> یک شیء `AsyncResult` بساز تا وضعیت را از Result Backend بخوانیم. </span>|
| <span dir='ltr'>`state = result.state`</span> |<span dir='rtl'> وضعیت را بخوان. یکی از <span dir='ltr'>`PENDING`</span>/<span dir='ltr'>`STARTED`</span>/<span dir='ltr'>`RETRY`</span>/<span dir='ltr'>`SUCCESS`</span>/<span dir='ltr'>`FAILURE`</span>. </span>|
| <span dir='ltr'>`payload = {"state": state, "ready": result.ready()}`</span> |<span dir='rtl'> دیکشنری اولیه. <span dir='ltr'>`ready()`</span> می‌گوید تسک تمام شده یا نه. </span>|
| <span dir='ltr'>`if state == "PENDING":`</span> |<span dir='rtl'> اگر در صف است... </span>|
| <span dir='ltr'>&nbsp;&nbsp;`payload["message"] = "Waiting in the queue..."`</span> |<span dir='rtl'> ...پیام مناسب بگذار. </span>|
| <span dir='ltr'>`elif state == "STARTED":`</span> |<span dir='rtl'> اگر در حال اجراست... </span>|
| <span dir='ltr'>&nbsp;&nbsp;`payload["message"] = "Processing..."`</span> |<span dir='rtl'> ...پیام. </span>|
| <span dir='ltr'>`elif state == "RETRY":`</span> |<span dir='rtl'> اگر در حال retry است... </span>|
| <span dir='ltr'>&nbsp;&nbsp;`payload["message"] = "Failed once, retrying..."`</span> |<span dir='rtl'> ...پیام. </span>|
| <span dir='ltr'>`elif state == "SUCCESS":`</span> |<span dir='rtl'> اگر موفق شد... </span>|
| <span dir='ltr'>&nbsp;&nbsp;`payload["message"] = "Done!"`</span> |<span dir='rtl'> ...پیام. </span>|
| <span dir='ltr'>&nbsp;&nbsp;`payload["result"] = result.result`</span> |<span dir='rtl'> ...و نتیجه (دیکشنری `filename` و `size_bytes`). </span>|
| <span dir='ltr'>`elif state == "FAILURE":`</span> |<span dir='rtl'> اگر شکست خورد... </span>|
| <span dir='ltr'>&nbsp;&nbsp;`payload["message"] = "Failed."`</span> |<span dir='rtl'> ...پیام. </span>|
| <span dir='ltr'>&nbsp;&nbsp;`payload["error"] = str(result.info)`</span> |<span dir='rtl'> ...و متن خطا. `result.info` شیء Exception است؛ <span dir='ltr'>`str()`</span> آن را به رشته تبدیل می‌کند. </span>|
| <span dir='ltr'>`else:`</span> |<span dir='rtl'> برای هر وضعیت دیگری. </span>|
| <span dir='ltr'>&nbsp;&nbsp;`payload["message"] = f"State: {state}"`</span> |<span dir='rtl'> ...پیام عمومی. </span>|
| <span dir='ltr'>`return JsonResponse(payload)`</span> |<span dir='rtl'> دیکشنری را به JSON تبدیل و برگردان. مرورگر این را در JavaScript می‌خواند. </span>|
| <span dir='ltr'>`def download_report(request, filename):`</span> |<span dir='rtl'> ویو دانلود PDF. </span>|
| <span dir='ltr'>`filepath = os.path.join(settings.MEDIA_ROOT, "reports", filename)`</span> |<span dir='rtl'> مسیر کامل فایل. </span>|
| <span dir='ltr'>`if not os.path.exists(filepath):`</span> |<span dir='rtl'> اگر فایل وجود نداشت... </span>|
| <span dir='ltr'>&nbsp;&nbsp;`raise Http404("Report not found")`</span> |<span dir='rtl'> ...خطای 404 برگردان. </span>|
| <span dir='ltr'>`return FileResponse(open(filepath, "rb"), as_attachment=True, filename=filename)`</span> |<span dir='rtl'> فایل را باز کن و به کاربر بفرست. <span dir='ltr'>`"rb"`</span> = read binary. <span dir='ltr'>`as_attachment=True`</span> باعث می‌شود مرورگر فایل را دانلود کند، نه نمایش. </span>|

</div>

---

### فایل `reports/urls.py`

```python
from django.urls import path
from . import views

urlpatterns = [
    path("", views.request_report, name="request_report"),
    path("status/<str:task_id>/", views.report_status, name="report_status"),
    path("status/<str:task_id>/json/", views.task_status_json, name="task_status_json"),
    path("download/<str:filename>/", views.download_report, name="download_report"),
]
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | توضیح کامل |
|----|------------|
| <span dir='ltr'>`from django.urls import path`</span> |<span dir='rtl'> تابع `path` برای تعریف مسیر. </span>|
| <span dir='ltr'>`from . import views`</span> |<span dir='rtl'> ماژول `views` (همین پوشه). </span>|
| <span dir='ltr'>`path("", views.request_report, name="request_report"),`</span> |<span dir='rtl'> آدرس <span dir='ltr'>`/reports/`</span> (خالی) به ویو `request_report`. </span>|
| <span dir='ltr'>`path("status/<str:task_id>/", ...),`</span> |<span dir='rtl'> آدرس <span dir='ltr'>`/reports/status/<task_id>/`</span>. <span dir='ltr'>`<str:task_id>`</span> یک پارامتر URL است که هر رشته‌ای می‌تواند باشد. </span>|
| <span dir='ltr'>`path("status/<str:task_id>/json/", ...),`</span> |<span dir='rtl'> آدرس JSON. مرورگر این را صدا می‌زند. </span>|
| <span dir='ltr'>`path("download/<str:filename>/", ...),`</span> |<span dir='rtl'> آدرس دانلود. <span dir='ltr'>`<str:filename>`</span> نام فایل PDF. </span>|

</div>

---

### فایل `templates/reports/form.html`

```html
<!DOCTYPE html>
<html>
<head>
  <title>Generate Sales Report</title>
  <style>
    body { font-family: sans-serif; max-width: 600px; margin: 50px auto; padding: 20px; }
    label { display: block; margin-top: 15px; font-weight: bold; }
    input[type="date"] { padding: 8px; width: 100%; box-sizing: border-box; }
    button { margin-top: 20px; padding: 10px 20px; background: #0066cc; color: white; border: none; border-radius: 4px; cursor: pointer; font-size: 1em; }
    button:hover { background: #0055aa; }
    .error { color: red; padding: 10px; background: #fdd; border-radius: 4px; margin-bottom: 20px; }
  </style>
</head>
<body>
  <h1>Generate Sales Report</h1>
  <p>Choose a date range. The PDF will be generated in the background.</p>

  {% if error %}
    <div class="error">{{ error }}</div>
  {% endif %}

  <form method="post">
    {% csrf_token %}
    <label>Start Date: <input type="date" name="start_date" required></label>
    <label>End Date: <input type="date" name="end_date" required></label>

    <div style="margin-top: 20px;">
      <label>
        <input type="checkbox" name="simulate_failure">
        Simulate failure (to test retry)
      </label>
    </div>

    <button type="submit">Generate Report</button>
  </form>
</body>
</html>
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | توضیح کامل |
|----|------------|
| <span dir='ltr'>`<style>...</style>`</span> |<span dir='rtl'> CSS داخلی برای ظاهر بهتر. <span dir='ltr'>`body { max-width: 600px; margin: 50px auto; }`</span> صفحه را وسط‌چین می‌کند. </span>|
| <span dir='ltr'>`{% if error %}`</span> |<span dir='rtl'> اگر `error` پاس داده شده، نمایش بده. </span>|
| <span dir='ltr'>`<form method="post">`</span> |<span dir='rtl'> فرم با متد POST. </span>|
| <span dir='ltr'>`{% csrf_token %}`</span> |<span dir='rtl'> توکن امنیتی CSRF. **بدون این، جنگو POST را رد می‌کند.** </span>|
| <span dir='ltr'>`<input type="date" name="start_date" required>`</span> |<span dir='rtl'> فیلد تاریخ. <span dir='ltr'>`type="date"`</span> یک تقویم باز می‌کند. `required` اجباری است. </span>|
| <span dir='ltr'>`<input type="checkbox" name="simulate_failure">`</span> |<span dir='rtl'> چک‌باکس برای تست. اگر تیک بخورد، مقدار <span dir='ltr'>`"on"`</span> می‌فرستد. </span>|
| <span dir='ltr'>`<button type="submit">Generate Report</button>`</span> |<span dir='rtl'> دکمه ارسال. </span>|

</div>

---

### فایل `templates/reports/status.html`

```html
<!DOCTYPE html>
<html>
<head>
  <title>Report Status</title>
  <style>
    body { font-family: sans-serif; max-width: 700px; margin: 50px auto; padding: 20px; }
    .status-box { padding: 20px; border-radius: 5px; margin-bottom: 20px; font-size: 1.1em; }
    .pending { background: #fff3cd; color: #856404; }
    .retry { background: #ffe5cc; color: #b35c00; }
    .success { background: #d4edda; color: #155724; }
    .failure { background: #f8d7da; color: #721c24; }
    .spinner {
      border: 4px solid #f3f3f3;
      border-top: 4px solid #3498db;
      border-radius: 50%;
      width: 18px;
      height: 18px;
      animation: spin 1s linear infinite;
      display: inline-block;
      vertical-align: middle;
      margin-right: 8px;
    }
    @keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
  </style>
</head>
<body>
  <h1>Report Status</h1>
  <p>Task ID: <code>{{ task_id }}</code></p>

  <div id="status" class="status-box pending">
    <span class="spinner"></span> Connecting...
  </div>

  <div id="result"></div>

  <p style="margin-top: 30px;"><a href="{% url 'request_report' %}">← Generate another report</a></p>

  <script>
    const taskId = "{{ task_id }}";
    const statusDiv = document.getElementById("status");
    const resultDiv = document.getElementById("result");

    function setStatus(state, message, ready) {
      statusDiv.className = "status-box " + (
        state === "SUCCESS" ? "success" :
        state === "FAILURE" ? "failure" :
        state === "RETRY" ? "retry" : "pending"
      );
      const spinner = ready ? "" : '<span class="spinner"></span>';
      statusDiv.innerHTML = `${spinner}<strong>State: ${state}</strong> — ${message}`;
    }

    async function poll() {
      try {
        const response = await fetch(`/reports/status/${taskId}/json/`);
        const data = await response.json();
        setStatus(data.state, data.message, data.ready);

        if (data.ready) {
          if (data.state === "SUCCESS") {
            const sizeKb = (data.result.size_bytes / 1024).toFixed(1);
            resultDiv.innerHTML = `
              <p style="font-size: 1.2em;">✅ Report ready!</p>
              <p>Size: ${sizeKb} KB</p>
              <p><a href="/reports/download/${data.result.filename}/" style="font-size: 1.3em;">⬇️ Download PDF</a></p>
            `;
          } else if (data.state === "FAILURE") {
            resultDiv.innerHTML = `<p>❌ ${data.error}</p>`;
          }
          return;
        }
        setTimeout(poll, 1500);
      } catch (err) {
        statusDiv.innerHTML = `Error: ${err.message}`;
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
| <span dir='ltr'>`.pending { background: #fff3cd; ... }`</span> |<span dir='rtl'> رنگ زرد برای PENDING و STARTED. </span>|
| <span dir='ltr'>`.retry { background: #ffe5cc; ... }`</span> |<span dir='rtl'> رنگ نارنجی برای RETRY. </span>|
| <span dir='ltr'>`.success { background: #d4edda; ... }`</span> |<span dir='rtl'> رنگ سبز برای SUCCESS. </span>|
| <span dir='ltr'>`.failure { background: #f8d7da; ... }`</span> |<span dir='rtl'> رنگ قرمز برای FAILURE. </span>|
| <span dir='ltr'>`.spinner { ... animation: spin 1s linear infinite; }`</span> |<span dir='rtl'> یک اسپینر چرخان با CSS. </span>|
| <span dir='ltr'>`@keyframes spin { ... }`</span> |<span dir='rtl'> تعریف انیمیشن چرخش. </span>|
| <span dir='ltr'>`<div id="status" class="status-box pending">`</span> |<span dir='rtl'> جعبه‌ی وضعیت. با وضعیت اولیه `pending`. </span>|
| <span dir='ltr'>`<div id="result"></div>`</span> |<span dir='rtl'> جایی که نتیجه (لینک دانلود یا خطا) تزریق می‌شود. </span>|
| <span dir='ltr'>`const taskId = "{{ task_id }}";`</span> |<span dir='rtl'> `task_id` را از قالب جنگو به JavaScript می‌آوریم. </span>|
| <span dir='ltr'>`const statusDiv = document.getElementById("status");`</span> |<span dir='rtl'> به عنصر `status` دسترسی پیدا می‌کنیم. </span>|
| <span dir='ltr'>`function setStatus(state, message, ready) { ... }`</span> |<span dir='rtl'> یک تابع کمکی برای به‌روزرسانی UI. </span>|
| <span dir='ltr'>&nbsp;&nbsp;`statusDiv.className = "status-box " + (...)`</span> |<span dir='rtl'> کلاس CSS را بر اساس state تنظیم می‌کند. </span>|
| <span dir='ltr'>&nbsp;&nbsp;`const spinner = ready ? "" : '...';`</span> |<span dir='rtl'> اگر تسک تمام شده، اسپینر نباش. وگرنه اسپینر بگذار. </span>|
| <span dir='ltr'>&nbsp;&nbsp;`statusDiv.innerHTML = ...`</span> |<span dir='rtl'> محتوای HTML را جایگزین می‌کند. </span>|
| <span dir='ltr'>`async function poll() { ... }`</span> |<span dir='rtl'> تابع async که هر ۱.۵ ثانیه وضعیت را می‌پرسد. </span>|
| <span dir='ltr'>&nbsp;&nbsp;`const response = await fetch(...)`</span> |<span dir='rtl'> یک درخواست HTTP به ویوی JSON. </span>|
| <span dir='ltr'>&nbsp;&nbsp;`const data = await response.json();`</span> |<span dir='rtl'> پاسخ را به شیء JavaScript تبدیل می‌کند. </span>|
| <span dir='ltr'>&nbsp;&nbsp;`setStatus(...)`</span> |<span dir='rtl'> UI را به‌روز کن. </span>|
| <span dir='ltr'>&nbsp;&nbsp;`if (data.ready) { ... return; }`</span> |<span dir='rtl'> اگر تسک تمام شده، دیگه poll نکن و UI نتیجه را نشان بده. </span>|
| <span dir='ltr'>&nbsp;&nbsp;`setTimeout(poll, 1500);`</span> |<span dir='rtl'> ۱.۵ ثانیه صبر کن و دوباره `poll` را صدا بزن. </span>|
| <span dir='ltr'>`poll();`</span> |<span dir='rtl'> شروع polling به‌محض بارگذاری صفحه. </span>|

</div>

---

## 🚀 بخش ۹: اجرا و تست

### قدم ۱: نصب و مایگریشن

```powershell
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

**انتظار:** <span dir='ltr'>`. reports.tasks.generate_sales_report`</span> در لیست تسک‌ها.

### قدم ۴: تست سناریوی موفق (Happy Path)

<div align='right' dir='rtl'>

<span dir='rtl'>1. برو به <span dir='ltr'>`http://127.0.0.1:8000/reports/`</span></span> <br>
<span dir='rtl'>2. تاریخ شروع و پایان را وارد کن (مثلاً `2026-11-01` و `2026-11-30`)</span> <br>
<span dir='rtl'>3. تیک **Simulate failure** را **نزن**</span> <br>
<span dir='rtl'>4. **Generate Report** را بزن</span> <br>

</div>

**انتظار:** وضعیت از <span dir='ltr'>`PENDING`</span> ← <span dir='ltr'>`STARTED`</span> ← <span dir='ltr'>`SUCCESS`</span> می‌رود. سپس لینک دانلود ظاهر می‌شود. PDF را دانلود کن.

### قدم ۵: تست سناریوی Retry

<div align='right' dir='rtl'>

<span dir='rtl'>1. تیک **Simulate failure** را **بزن**</span> <br>
<span dir='rtl'>2. **Generate Report** را بزن</span> <br>

</div>

**انتظار:** وضعیت <span dir='ltr'>`PENDING`</span> ← <span dir='ltr'>`STARTED`</span> ← <span dir='ltr'>`RETRY`</span> ← <span dir='ltr'>`STARTED`</span> ← <span dir='ltr'>`RETRY`</span> ← <span dir='ltr'>`STARTED`</span> ← <span dir='ltr'>`SUCCESS`</span>.

**در ترمینال Worker:**

```
[Attempt 1] Generating report: ...
[Attempt 1] Simulated failure - will retry
Task ... retry: Retry in 0s

[Attempt 2] Generating report: ...
[Attempt 2] Simulated failure - will retry
Task ... retry: Retry in 2s

[Attempt 3] Generating report: ...
Task ... succeeded in 5.08s: {...}
```

**نکته:** تاخیر بین تلاش‌ها افزایش می‌یابد (<span dir='ltr'>۰s</span> ← <span dir='ltr'>۲s</span>). این **exponential backoff** است.

---

## ✅ بخش ۱۰: چک‌لیست موفقیت

<div align='right' dir='rtl'>

<span dir='rtl'>• [ ] `redis-cli ping` مقدار `PONG` برمی‌گرداند</span> <br>
<span dir='rtl'>• [ ] Worker بالا می‌آید و `generate_sales_report` را کشف می‌کند</span> <br>
<span dir='rtl'>• [ ] تست ۱ (بدون Simulate): وضعیت <span dir='ltr'>`PENDING`</span> ← <span dir='ltr'>`STARTED`</span> ← <span dir='ltr'>`SUCCESS`</span></span> <br>
<span dir='rtl'>• [ ] تست ۱: PDF دانلود می‌شود و محتوایش درست است</span> <br>
<span dir='rtl'>• [ ] تست ۲ (با Simulate): دو بار `RETRY`</span> <br>
<span dir='rtl'>• [ ] تست ۲: بار سوم `SUCCESS`</span> <br>
<span dir='rtl'>• [ ] روی ویندوز از <span dir='ltr'>`--pool=solo`</span> استفاده شده</span> <br>
<span dir='rtl'>• [ ] فایل PDF در <span dir='ltr'>`media/reports/`</span> ذخیره شده</span> <br>

</div>

اگر همه تیک خورد ← ✅ **پروژه کار می‌کند**.

---

## 🧪 بخش ۱۱: عیب‌یابی

### مشکل ۱: Worker فقط `received` نشان می‌دهد

**پلتفرم:** ویندوز

**راه‌حل:** <span dir='ltr'>`--pool=solo`</span> را اضافه کن.

### مشکل ۲: وضعیت همیشه `PENDING` می‌ماند

**علت:** یا Worker بالا نیست، یا `task_id` اشتباه است.

**راه‌حل:** Worker را چک کن. `redis-cli` را باز کن و بزن:

```bash
redis-cli -n 1 keys "*"
```

اگر خالی است، تسک اصلاً به Worker نرسیده.

### مشکل ۳: `STARTED` هیچ‌وقت دیده نمی‌شود

**علت:** `CELERY_TASK_TRACK_STARTED` روشن نیست.

**راه‌حل:** در `settings.py` اضافه کن:

```python
CELERY_TASK_TRACK_STARTED = True
```

### مشکل ۴: لینک دانلود کار نمی‌کند

**علت:** ممکن است `MEDIA_URL` و `MEDIA_ROOT` درست تنظیم نشده باشند، یا <span dir='ltr'>`static()`</span> در `urls.py` نباشد.

**راه‌حل:** مطمئن شو در `config/urls.py` این خط هست:

```python
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

---

## 🧠 بخش ۱۲: جمع‌بندی و مفاهیم کلیدی

مهم‌ترین نکاتی که یاد گرفتیم (تکرار عمدی):

<div align='right' dir='rtl'>

<span dir='rtl'>1. **وضعیت تسک = جواب «تسک الان کجاست؟»**</span> <br>
<span dir='rtl'>2. **۶ وضعیت اصلی:** <span dir='ltr'>`PENDING`</span>, <span dir='ltr'>`STARTED`</span>, <span dir='ltr'>`RETRY`</span>, <span dir='ltr'>`SUCCESS`</span>, <span dir='ltr'>`FAILURE`</span>, <span dir='ltr'>`REVOKED`</span>.</span> <br>
<span dir='rtl'>3. **`AsyncResult`** پنجره‌ای به وضعیت تسک است. <span dir='ltr'>`result.state`</span>، <span dir='ltr'>`result.ready()`</span>، <span dir='ltr'>`result.result`</span>.</span> <br>
<span dir='rtl'>4. **`task.id`** از <span dir='ltr'>`.delay()`</span> برمی‌گردد و برای پیگیری استفاده می‌شود.</span> <br>
<span dir='rtl'>5. **Retry برای خطاهای موقت است، نه دائمی.**</span> <br>
<span dir='rtl'>6. **<span dir='ltr'>`autoretry_for`</span>, <span dir='ltr'>`retry_backoff`</span>, <span dir='ltr'>`max_retries`</span>** سه پارامتر اصلی retry هستند.</span> <br>
<span dir='rtl'>7. **`bind=True`** به تابع `self` می‌دهد تا از `self.request.retries` استفاده کند.</span> <br>
<span dir='rtl'>8. **`CELERY_TASK_TRACK_STARTED=True`** برای دیدن `STARTED`.</span> <br>
<span dir='rtl'>9. **کِی از Celery استفاده کنیم:** کارهای کند، غیرفوری، نیازمند retry، زمان‌بندی، یا توزیع.</span> <br>
<span dir='rtl'>10. **کِی استفاده نکنیم:** پاسخ‌های فوری، کارهای < ۱۰۰ms، تراکنش‌های <span dir='ltr'>atomic</span>، <span dir='ltr'>high-throughput</span>.</span> <br>

</div>

---

## ⚠️ بخش ۱۳: نکته‌ی امنیتی

این پروژه از مقادیر پیش‌فرض **توسعه** استفاده می‌کند. برای production:

<div align='center' dir='rtl'>

| تنظیم |<span dir='rtl'> فعلی (dev) </span>|<span dir='rtl'> نیاز production </span>|
|-------|-----------|-----------------|
| <span dir='ltr'>`SECRET_KEY`</span> |<span dir='rtl'> پیش‌فرض جنگو </span>|<span dir='rtl'> راز تصادفی در <span dir='ltr'>`.env`</span> </span>|
| <span dir='ltr'>`DEBUG`</span> | <span dir='ltr'>`True`</span> | <span dir='ltr'>`False`</span> |
| <span dir='ltr'>`ALLOWED_HOSTS`</span> |<span dir='rtl'> پیش‌فرض </span>|<span dir='rtl'> دامنه‌ی واقعی </span>|
|<span dir='rtl'> احراز هویت Redis </span>|<span dir='rtl'> ندارد </span>|<span dir='rtl'> رمز + <span dir='ltr'>`bind 127.0.0.1`</span> </span>|
|<span dir='rtl'> **احراز هویت دانلود PDF** </span>|<span dir='rtl'> ندارد (هر کسی با URL) </span>|<span dir='rtl'> **چک کنید کاربر مالک فایل است** </span>|

</div>

**نکته‌ی امنیتی مهم:** در این پروژه، هر کسی که `URL` فایل PDF را داشته باشد می‌تواند دانلودش کند. در production، باید چک کنی که کاربر واقعاً به آن گزارش دسترسی دارد (مثلاً گزارش متعلق به همان کاربر باشد).

**کجا پوشش می‌دهیم:** **درس ۲۸ تا ۳۲ (فصل دیپلوی)**.

**از قبل محافظت شده:** <span dir='ltr'>`.gitignore`</span> ریشه شامل <span dir='ltr'>`.env`</span> و <span dir='ltr'>`media/`</span> است، پس نه فایل حساس و نه PDF در گیت کامیت نمی‌شود.

---

## ⏭ بخش ۱۴: جلسه بعد

**درس ۵ — اجرای مطمئن: Idempotency و task_acks_late**

فایل: `fa/05-idempotency-and-acks-late/README.md`

در درس بعد:

<div align='right' dir='rtl'>

<span dir='rtl'>• می‌فهمی **Idempotency** یعنی چه و چرا حیاتی است.</span> <br>
<span dir='rtl'>• یاد می‌گیری چطور مطمئن شوی یک تسک **دقیقاً یک بار** اجرا می‌شود.</span> <br>
<span dir='rtl'>• با `task_acks_late` آشنا می‌شوی — تنظیمی که از گم شدن تسک‌ها هنگام کرش Worker جلوگیری می‌کند.</span> <br>
<span dir='rtl'>• یک پروژه‌ی واقعی می‌سازیم: **پردازش پرداخت** که باید دقیقاً یک بار اجرا شود.</span> <br>

</div>

**قبل از جلسه بعد:** یک بار دیگر پروژه `projects/04-pdf-report-generation` را از صفر بساز و کدها را **خودت تایپ کن** (کپی نکن). تکرار، مطالب را عمیق جا می‌اندازد.
