<div align='right' dir='rtl'>

[🇬🇧 English](/en/07-celery-beat-scheduling/README.md)

</div>

# درس ۷ — زمان‌بندی تسک‌ها با Celery Beat

## 🎯 هدف این درس

در پایان این درس:

<div align='right' dir='rtl'>

<span dir='rtl'>• می‌فهمی **زمان‌بند (Scheduler)** چیست و چرا به آن نیاز داریم.</span> <br>
<span dir='rtl'>• با **Celery Beat** آشنا می‌شوی — همان چیزی که «خودکار» تسک‌ها را در زمان مشخص به صف می‌فرستد.</span> <br>
<span dir='rtl'>• تفاوت **Worker** (کارگر) و **Beat** (زمان‌بند) را کاملاً درک می‌کنی.</span> <br>
<span dir='rtl'>• با **crontab** آشنا می‌شوی — فرمت استاندارد برای گفتن «چه زمانی اجرا شود».</span> <br>
<span dir='rtl'>• **خط‌به‌خط** کدهای پروژه ۰۷ را کامل می‌فهمی.</span> <br>

</div>

**پیش‌نیاز:** این درس را بعد از درس ۶ بخوان. اگر پروژه ۰۶ را نساختی، برگرد و اول آن را کامل کن.

---

## 📖 بخش ۱: زمان‌بندی چیست؟ (با یک مثال روزمره)

### داستان یک بقالی

تصور کن یک بقالی داری. هر شب که مغازه را می‌بندی، می‌خواهی بدانی «امروز چقدر فروختی». دو راه داری:

**راه اول (دستی):** هر شب خودت می‌نشینی، حساب‌وکتاب می‌کنی، و یک گزارش می‌نویسی. خسته‌کننده!

**راه دوم (خودکار):** یک **منشی** استخدام می‌کنی که هر شب ساعت ۲ بیدار شود، خودش حساب‌وکتاب کند، و نتیجه را صبح روی میزت بگذارد. تو اصلاً کاری نمی‌کنی.

<div align='right' dir='rtl'>

<span dir='rtl'>**Celery Beat** همان منشی است. یک برنامه که مدام به ساعت نگاه می‌کند و سر وقت مقرر، کارها را به جریان می‌اندازد.</span>

</div>

### چرا به آن نیاز داریم؟

تا الان (درس ۱ تا ۶)، هر وقت می‌خواستیم تسکی اجرا شود، **خودمان** صدا می‌زدیم:

```python
send_welcome_email.delay(email)
```

یعنی «یک تسک بفرست به صف» — بلافاصله، همین حالا.

اما در دنیای واقعی خیلی از کارها باید **خودکار در زمان مشخص** اجرا شوند:

<div align='center' dir='rtl'>

| کار | چه زمانی؟ |
|-----|------------|
|<span dir='rtl'> گزارش فروش شبانه </span>|<span dir='rtl'> هر شب ساعت ۲ بامداد </span>|
|<span dir='rtl'> پاک‌سازی داده‌های قدیمی </span>|<span dir='rtl'> هر یکشنبه نیمه‌شب </span>|
|<span dir='rtl'> ارسال خبرنامه هفتگی </span>|<span dir='rtl'> هر دوشنبه ساعت ۱۰ صبح </span>|
|<span dir='rtl'> چک کردن سلامت سرورها </span>|<span dir='rtl'> هر ۵ دقیقه </span>|
|<span dir='rtl'> همگام‌سازی با سیستم حسابداری </span>|<span dir='rtl'> هر ساعت </span>|

</div>

برای همه‌ی این‌ها، ما نمی‌توانیم **خودمان** دستی صدا بزنیم. باید یک **زمان‌بند** داشته باشیم.

---

## 📖 بخش ۲: Beat و Worker — دو پروسه‌ی جداگانه

### تشبیه رستوران

تصور کن یک رستوران بزرگ داری. دو کارمند مهم داری:

**آشپز (Worker):** کارش **پختن غذا**ست. هر سفارشی که به آشپزخانه برسد، آشپز آن را می‌پزد.

**مسئول سفارش‌ها (Beat):** کارش **نوشتن سفارش‌ها** است. او سفارش‌ها را می‌گیرد و روی میز آشپز می‌گذارد.

حالا تصور کن:

<div align='right' dir='rtl'>

<span dir='rtl'>• **آشپز هست ولی مسئول سفارش‌ها نیست:** هیچ سفارشی به آشپزخانه نمی‌رسد، پس آشپز بیکار می‌ماند.</span> <br>
<span dir='rtl'>• **مسئول سفارش‌ها هست ولی آشپز نیست:** سفارش‌ها روی میز می‌مانند ولی کسی پختنشان نمی‌کند.</span> <br>

</div>

**هر دو باید همزمان باشند تا رستوران کار کند.**

### تفاوت Worker و Beat

<div align='center' dir='rtl'>

| |<span dir='rtl'> Worker (کارگر) </span>|<span dir='rtl'> Beat (زمان‌بند) </span>|
|---|----------------|---------------------|
|<span dir='rtl'> **کارش چیست؟** </span>|<span dir='rtl'> تسک‌ها را **اجرا** می‌کند </span>|<span dir='rtl'> تسک‌ها را **زمان‌بندی** می‌کند و به صف می‌فرستد </span>|
|<span dir='rtl'> **چه زمانی روشن است؟** </span>|<span dir='rtl'> همیشه </span>|<span dir='rtl'> همیشه </span>|
|<span dir='rtl'> **دستور اجرا** </span>|<span dir='ltr'> `celery -A config worker` </span>|<span dir='ltr'> `celery -A config beat` </span>|
|<span dir='rtl'> **اگر نباشد چه می‌شود؟** </span>|<span dir='rtl'> تسک‌ها در صف می‌مانند و اجرا نمی‌شوند </span>|<span dir='rtl'> تسک‌ها هیچ‌وقت به صف نمی‌رسند </span>|

</div>

**نکته‌ی مهم:** از این درس به بعد، **حداقل دو ترمینال جداگانه** برای Celery لازم داری: یکی Worker، یکی Beat. هر دو باید همزمان روشن باشند.

### جریان کامل یک تسک زمان‌بندی‌شده

```
┌─────────────────┐
│  Celery Beat    │  ← زمان‌بند. مدام ساعت را چک می‌کند.
│ (ساعت زنگ‌دار)    │
└────────┬────────┘
         │
         │ ساعت ۲ شد! تسک را به صف بفرست
         ▼
┌─────────────────┐
│  صف در Redis    │  ← تسک منتظر می‌ماند
└────────┬────────┘
         │
         │ Worker تسک را برمی‌دارد
         ▼
┌─────────────────┐
│  Celery Worker  │  ← تسک را اجرا می‌کند
│  (آشپز)          │
└────────┬────────┘
         │
         │ نتیجه
         ▼
┌─────────────────┐
│  گزارش آماده!      │
└─────────────────┘
```

---

## 📖 بخش ۳: crontab چیست؟

### تعریف ساده

<div align='right' dir='rtl'>

<span dir='rtl'>**crontab** یک **فرمت استاندارد** است برای گفتن «این کار چه زمانی اجرا شود».</span>

</div>

کلمه‌ی «cron» از یونانی می‌آید و به معنی «زمان» است. «tab» هم مخفف table (جدول). پس crontab یعنی «جدول زمان‌ها».

این فرمت از سیستم‌عامل‌های لینوکس و مک آمده و حالا در همه‌جا (از جمله Celery) استفاده می‌شود.

### شکل ساده‌ی crontab در Celery

در Celery، ما crontab را به شکل یک تابع پایتونی می‌نویسیم:

```python
from celery.schedules import crontab

crontab(hour=2, minute=0)   # هر روز ساعت ۲:۰۰
```

### پارامترهای crontab

<div align='center' dir='rtl'>

| پارامتر | معنی | مثال |
|---------|------|------|
| <span dir='ltr'>`minute`</span> |<span dir='rtl'> دقیقه (۰ تا ۵۹) </span>|<span dir='rtl'> <span dir='ltr'>`minute=0`</span> یعنی سر ساعت </span>|
| <span dir='ltr'>`hour`</span> |<span dir='rtl'> ساعت (۰ تا ۲۳) </span>|<span dir='rtl'> <span dir='ltr'>`hour=2`</span> یعنی ساعت ۲ </span>|
| <span dir='ltr'>`day_of_week`</span> |<span dir='rtl'> روز هفته </span>|<span dir='rtl'> <span dir='ltr'>`day_of_week="mon"`</span> یعنی دوشنبه </span>|
| <span dir='ltr'>`day_of_month`</span> |<span dir='rtl'> روز ماه (۱ تا ۳۱) </span>|<span dir='rtl'> <span dir='ltr'>`day_of_month=1`</span> یعنی اول ماه </span>|
| <span dir='ltr'>`month_of_year`</span> |<span dir='rtl'> ماه سال (۱ تا ۱۲) </span>|<span dir='rtl'> <span dir='ltr'>`month_of_year=1`</span> یعنی ژانویه </span>|

</div>

### ⚠️ نکته‌ی مهم درباره‌ی `day_of_week`

ممکنه ببینی که بعضی منابع برای `day_of_week` عدد می‌نویسن (مثل `day_of_week=1`). **این کار رو نکن.** دو دلیل:

**دلیل ۱: استانداردها متفاوت‌اند.**

<div align='right' dir='rtl'>

<span dir='rtl'>• در **crontab استاندارد لینوکس** (که خیلی از سیستم‌ها ازش الگو می‌گیرن): `0` یا `7` = یکشنبه، `1` = دوشنبه، ..., `6` = شنبه.</span> <br>
<span dir='rtl'>• در **بعضی پیاده‌سازی‌های دیگه** (مثل ISO 8601): `0` = دوشنبه، `6` = یکشنبه.</span> <br>

</div>

یعنی همون عدد `0` می‌تونه «یکشنبه» باشه یا «دوشنبه» — بسته به اینکه کدوم سیستم داری. **این یک منبع رایج باگه.**

**دلیل ۲: اسم روزها همیشه خواناست.**

<div align='right' dir='rtl'>

<span dir='rtl'>Celery و crontab هر دو قبول می‌کنن که به‌جای عدد، **نام سه‌حرفی روز** رو بنویسی:</span>

</div>

```python
crontab(day_of_week="mon")   # دوشنبه
crontab(day_of_week="sun")   # یکشنبه
crontab(day_of_week="fri")   # جمعه
```

**این روش ۱۰۰٪ بدون ابهامه و توصیه‌ی همه‌ی منابع معتبر.**

**خلاصه:** از اسم روز استفاده کن، نه عدد. این‌طوری هیچ‌وقت گیر نمی‌کنی.

### ۸ مثال کاربردی

<div align='center' dir='rtl'>

| <span dir='ltr'>crontab</span> |<span dir='rtl'> معنی به فارسی </span>|
|---------|----------------|
| <span dir='ltr'>`crontab(minute=0, hour=2)`</span> |<span dir='rtl'> هر روز ساعت ۲:۰۰ بامداد </span>|
| <span dir='ltr'>`crontab(minute=0, hour="*/2")`</span> |<span dir='rtl'> هر دو ساعت یک‌بار (۰، ۲، ۴، ۶، ...) </span>|
| <span dir='ltr'>`crontab(minute="*/5")`</span> |<span dir='rtl'> هر ۵ دقیقه یک‌بار </span>|
| <span dir='ltr'>`crontab(minute=0)`</span> |<span dir='rtl'> هر ساعت، سر ساعت </span>|
| <span dir='ltr'>`crontab(minute=0, hour=9, day_of_week="mon")`</span> |<span dir='rtl'> هر دوشنبه ساعت ۹ صبح </span>|
| <span dir='ltr'>`crontab(minute=0, hour=0, day_of_month=1)`</span> |<span dir='rtl'> اول هر ماه، نیمه‌شب </span>|
| <span dir='ltr'>`crontab(minute=30, hour=14)`</span> |<span dir='rtl'> هر روز ساعت ۲:۳۰ بعدازظهر </span>|
| <span dir='ltr'>`crontab(minute=0, hour=0, day_of_month=1, month_of_year=1)`</span> |<span dir='rtl'> اول ژانویه هر سال (سال نو) </span>|

</div>

**نکته‌ی مهم:** علامت <span dir='ltr'>`*/2`</span> یعنی «هر ۲ تا یک‌بار». این یک روش کوتاه‌نویسی است.

### برای تست سریع

اگر می‌خواهی بدون صبر کردن تا زمان مشخص، Beat را تست کنی، می‌توانی به‌جای crontab، یک **عدد ثانیه** بدهی:

```python
"schedule": 60.0   # هر ۶۰ ثانیه
```

این برای تست عالی است چون لازم نیست تا ۲ صبح بیدار بمانی!

---

## 📖 بخش ۴: پیکربندی Beat در جنگو

### فایل `settings.py` — تنظیمات اصلی

برنامه‌ی Beat در تنظیمات جنگو تعریف می‌شود. متغیر `CELERY_BEAT_SCHEDULE` یک **دیکشنری** است که در آن می‌گوییم چه تسکی، چه زمانی اجرا شود.

```python
from celery.schedules import crontab

CELERY_BEAT_SCHEDULE = {
    "daily-sales-report": {
        "task": "sales.tasks.generate_daily_report",
        "schedule": crontab(hour=2, minute=0),
    },
}
```

### تشریح خط به خط (خیلی ساده)

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from celery.schedules import crontab`</span> |<span dir='rtl'> «ابزار crontab را از سلری بیاور» — این ابزار به ما اجازه می‌دهد زمان‌بندی بنویسیم. </span>|
| <span dir='ltr'>`CELERY_BEAT_SCHEDULE = {`</span> |<span dir='rtl'> «یک دیکشنری (دفترچه) به اسم <span dir='ltr'>`CELERY_BEAT_SCHEDULE`</span> بساز». این دفترچه، فهرست همه‌ی تسک‌هایی است که باید خودکار اجرا شوند. </span>|
| <span dir='ltr'>`"daily-sales-report": {`</span> |<span dir='rtl'> «اولین مورد را با نام <span dir='ltr'>`daily-sales-report`</span> (گزارش فروش روزانه) شروع کن». این نام، یک **اسم دلخواه** است — هر چه بخواهی می‌توانی بگذاری. </span>|
| <span dir='ltr'>`"task": "sales.tasks.generate_daily_report",`</span> |<span dir='rtl'> «چه تسکی اجرا شود؟» اینجا می‌گوییم «تسکی که در فایل <span dir='ltr'>`sales/tasks.py`</span> تعریف شده و اسمش <span dir='ltr'>`generate_daily_report`</span> است.» </span>|
| <span dir='ltr'>`"schedule": crontab(hour=2, minute=0),`</span> |<span dir='rtl'> «چه زمانی اجرا شود؟» می‌گوییم «هر روز ساعت ۲:۰۰ بامداد». </span>|
| <span dir='ltr'>`},`</span> |<span dir='rtl'> پایان تعریف اولین تسک. </span>|
| <span dir='ltr'>`}`</span> |<span dir='rtl'> پایان دفترچه. </span>|

</div>

### اگر چند تسک زمان‌بندی‌شده داشته باشی؟

به همین راحتی می‌شود چند تسک را با هم تعریف کرد:

```python
CELERY_BEAT_SCHEDULE = {
    "daily-sales-report": {
        "task": "sales.tasks.generate_daily_report",
        "schedule": crontab(hour=2, minute=0),
    },
    "cleanup-old-data": {
        "task": "sales.tasks.cleanup_old_sales",
        "schedule": crontab(hour=3, minute=0, day_of_week="sun"),
    },
    "send-weekly-newsletter": {
        "task": "sales.tasks.send_newsletter",
        "schedule": crontab(hour=10, minute=0, day_of_week="mon"),
    },
}
```

این سه تسک، هر کدام در زمان خودشان، خودکار اجرا می‌شوند.

---

## 📖 بخش ۵: اجرا و تست

### سه ترمینال همزمان!

برخلاف درس‌های قبل، حالا **سه پروسه** باید همزمان روشن باشند:

**ترمینال ۱ — جنگو:**
```powershell
python manage.py runserver
```

**ترمینال ۲ — Worker (کارگر):**
```powershell
celery -A config worker --loglevel=info --pool=solo
```

**ترمینال ۳ — Beat (زمان‌بند):**
```powershell
celery -A config beat --loglevel=info
```

> **یادآوری:** روی ویندوز، <span dir='ltr'>`--pool=solo`</span> برای Worker الزامی است. (در درس‌های قبل توضیح دادیم چرا.)

### سه روش تست

#### روش ۱: تست دستی (سریع‌ترین)

لازم نیست تا ۲ صبح صبر کنی! یک ویو (view) درست می‌کنیم که با یک دکمه، همان تسک را **دستی** صدا بزند:

```python
def trigger_report(request):
    if request.method == "POST":
        generate_daily_report.delay()
    return redirect("dashboard")
```

یعنی «اگر کاربر روی دکمه کلیک کرد، تسک را به صف بفرست».

این روش برای تست بهترین گزینه است، چون **فوری** نتیجه را می‌بینی.

#### روش ۲: تست با interval (۶۰ ثانیه)

در `settings.py`، موقتاً `crontab` را با یک عدد ثانیه عوض کن:

```python
"schedule": 60.0   # به جای crontab(hour=2, minute=0)
```

حالا Beat را ری‌استارت کن. هر ۶۰ ثانیه، یک‌بار خودکار تسک را می‌فرستد. تو ترمینال Worker می‌بینی که هر دقیقه یک گزارش ساخته می‌شود.

**بعد از تست، حتماً `60.0` را به <span dir='ltr'>`crontab(hour=2, minute=0)`</span> برگردان.**

#### روش ۳: تست واقعی (صبر تا ۲ صبح)

واقعاً تا ۲ صبح صبر کنی! ولی برای تمرین لازم نیست.

---

## 🧪 بخش ۶: تشریح خط‌به‌خط کدهای پروژه ۰۷

قبل از شروع، یک یادآوری:

> **این بخش، قلب درس است.** قرار نیست فقط کد را ببینی. قرار است **بفهمی چرا هر خط را نوشتیم**. پس هر خط را طوری توضیح می‌دهم که انگار **هیچ چیزی از پایتون نمی‌دانی**.

---

### فایل `requirements.txt` — لیست پکیج‌ها

```text
Django==5.0.6
celery==5.4.0
redis>=6.1.0
packaging==24.2
```

**این فایل چه کار می‌کند؟**  
مثل **لیست خرید** است. قبل از شروع آشپزی، لیست می‌نویسی که چه چیزهایی لازم داری. <span dir='ltr'>`pip install -r requirements.txt`</span> این لیست را می‌خواند و همه را نصب می‌کند.

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`Django==5.0.6`</span> |<span dir='rtl'> «فریم‌ورک جنگو، **دقیقاً** نسخه‌ی ۵.۰.۶ نصب کن». دو مساوی (`==`) یعنی «این نسخه و نه نسخه‌ی دیگر». </span>|
| <span dir='ltr'>`celery==5.4.0`</span> |<span dir='rtl'> «کتابخانه‌ی سلری، دقیقاً نسخه‌ی ۵.۴.۰». </span>|
| <span dir='ltr'>`redis>=6.1.0`</span> |<span dir='rtl'> «کلاینت ردیس، **حداقل** نسخه‌ی ۶.۱.۰». علامت <span dir='ltr'>`>=`</span> یعنی «این نسخه یا بالاتر». چرا دقیق نیست؟ چون یک کتابخانه‌ی زیرمجموعه‌ی سلری به اسم `kombu` می‌گوید «من به نسخه‌ی ۶.۱.۰ به بالا نیاز دارم»، پس اجازه می‌دهیم نسخه‌های جدیدتر هم نصب شوند. </span>|
| <span dir='ltr'>`packaging==24.2`</span> |<span dir='rtl'> «یک کتابخانه‌ی کوچک که سلری برای مقایسه‌ی نسخه‌ها به آن نیاز دارد». </span>|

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

**این فایل چه کار می‌کند؟**  
این فایل **قلب سلری** است. سلری قبل از اینکه بتواند کاری کند، باید بداند **تنظیمات کجاست**، **پکیج‌ها کدام‌اند**، و **تسک‌ها کجا هستند**. همه‌ی این‌ها اینجا تعریف می‌شوند.

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`import os`</span> |<span dir='rtl'> «ابزار `os` را بیاور». `os` مخفف Operating System (سیستم‌عامل) است. کارش دسترسی به **متغیرهای محیطی** است. مثل یک دفترچه که می‌توانی در آن یادداشت بنویسی و هر برنامه‌ای بتواند بخواند. </span>|
| <span dir='ltr'>`from celery import Celery`</span> |<span dir='rtl'> «از پکیج سلری، فقط کلاس `Celery` را بیاور». <span dir='ltr'>`from X import Y`</span> یعنی «از X، چیز Y را بیاور». این کلاس، «مغز» سیستم صف تسک ماست. </span>|
| <span dir='ltr'>`os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")`</span> |<span dir='rtl'> **حیاتی‌ترین خط.** به پایتون می‌گوید: «اگر کسی از قبل نگفته فایل تنظیمات جنگو کجاست، از `config.settings` استفاده کن». **چرا؟** چون سلری **قبل از** جنگو بالا می‌آید و نمی‌داند تنظیمات جنگو کجاست. `setdefault` یعنی «اگر از قبل تنظیم شده، دست نزن». **مثال روزمره:** مثل اینکه قبل از رفتن به مهمانی، آدرس را به راننده بدهی. </span>|
| <span dir='ltr'>`app = Celery("config")`</span> |<span dir='rtl'> «یک نمونه (instance) از سلری بساز و اسمش را بگذار `app`». <span dir='ltr'>`"config"`</span> فقط یک نام است (معمولاً اسم پوشه‌ی پروژه). از این به بعد، هر جا سلری لازم باشد، از همین `app` استفاده می‌کنیم. </span>|
| <span dir='ltr'>`app.config_from_object("django.conf:settings", namespace="CELERY")`</span> |<span dir='rtl'> «تنظیماتت را از فایل تنظیمات جنگو بخوان، ولی فقط کلیدهایی که با <span dir='ltr'>`CELERY_`</span> شروع می‌شوند». یعنی `CELERY_BROKER_URL` را می‌بیند، ولی `SECRET_KEY` را نه. **مثال:** مثل یک کارمند که فقط نامه‌های با مهر خاص را باز می‌کند. </span>|
| <span dir='ltr'>`app.autodiscover_tasks()`</span> |<span dir='rtl'> «خودت برو در همه‌ی اپ‌های نصب‌شده (مثل `sales`)، دنبال فایل `tasks.py` بگرد و تسک‌های داخلش را ثبت کن». **بدون این خط،** سلری تسک‌ها را نمی‌شناسد. </span>|
| <span dir='ltr'>`app.conf.broker_connection_retry_on_startup = True`</span> |<span dir='rtl'> «اگر Worker در شروع نتوانست به Broker (ردیس) وصل شود، به جای کرش کردن، دوباره تلاش کن». </span>|

</div>

---

### فایل <span dir='ltr'>`config/__init__.py`</span> — کلید روشن کردن سلری

```python
from .celery import app as celery_app

__all__ = ("celery_app",)
```

**این فایل چه کار می‌کند؟**  
**تضمین می‌کند که سلری از همان لحظه‌ی اول بالا آمدن جنگو لود شود.** بدون این فایل، سلری هرگز لود نمی‌شود و Worker تسک‌ها را پیدا نمی‌کند.

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from .celery import app as celery_app`</span> |<span dir='rtl'> «از فایل `celery.py` در همین پوشه، شیء `app` را بیاور و اسمش را بگذار `celery_app`». نقطه (`.`) یعنی «همین پوشه». `as` یعنی «با این اسم جدید صدایش کن». </span>|
| <span dir='ltr'>`__all__ = ("celery_app",)`</span> |<span dir='rtl'> یک متغیر استاندارد پایتون. می‌گوید: «وقتی کسی از این ماژول <span dir='ltr'>`import *`</span> کرد، فقط این اسم‌ها را بیاور». **این خط تضمین می‌کند جنگو در همان لحظه‌ی اول بالا آمدن، این فایل را اجرا کند** و سلری لود شود. </span>|

</div>

**چرا این فایل حیاتی است؟**  
تصور کن جنگو یک ساختمان است. وقتی ساختمان روشن می‌شود، **قبل از هر چیز** فایل <span dir='ltr'>`__init__.py`</span> پوشه‌ی `config` اجرا می‌شود. ما از این فرصت استفاده می‌کنیم و سلری را همین‌جا روشن می‌کنیم. نتیجه: به محض اینکه جنگو بالا بیاید، سلری هم بالاست.

---

### فایل `config/settings.py` — تنظیمات سلری و Beat

**تغییر ۱:** <span dir='ltr'>`"sales",`</span> را به لیست `INSTALLED_APPS` اضافه کن.

**تشریح:** «ای جنگو، یک اپ جدید به اسم `sales` داریم. لطفاً راهش بینداز». بدون این خط، جنگو اپ را نمی‌شناسد و سلری فایل `tasks.py` داخلش را پیدا نمی‌کند.

**تغییر ۲:** در انتهای فایل:

```python
from celery.schedules import crontab

CELERY_BROKER_URL = "redis://localhost:6379/0"
CELERY_RESULT_BACKEND = "redis://localhost:6379/1"
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = "Asia/Tehran"
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True

EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

CELERY_BEAT_SCHEDULE = {
    "daily-sales-report": {
        "task": "sales.tasks.generate_daily_report",
        "schedule": crontab(hour=2, minute=0),
    },
}
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from celery.schedules import crontab`</span> |<span dir='rtl'> «ابزار `crontab` را از سلری بیاور». این ابزار برای نوشتن زمان‌بندی لازم است. </span>|
| <span dir='ltr'>`CELERY_BROKER_URL = "redis://localhost:6379/0"`</span> |<span dir='rtl'> «آدرس صف: ردیس، همین کامپیوتر، پورت ۶۳۷۹، دیتابیس شماره ۰». یادت هست در درس ۲ گفتیم ردیس ۱۶ دیتابیس دارد؟ از شماره ۰ برای صف و از شماره ۱ برای نتایج استفاده می‌کنیم تا با هم قاطی نشوند. </span>|
| <span dir='ltr'>`CELERY_RESULT_BACKEND = "redis://localhost:6379/1"`</span> |<span dir='rtl'> «آدرس محل ذخیره‌ی نتایج: همان ردیس، دیتابیس شماره ۱». </span>|
| <span dir='ltr'>`CELERY_ACCEPT_CONTENT = ["json"]`</span> |<span dir='rtl'> «فقط محتوای JSON قبول کن». JSON یک فرمت متنی ساده و امن است. برخلاف `pickle` که می‌تواند کد مخرب اجرا کند. این یک لایه‌ی امنیتی است. </span>|
| <span dir='ltr'>`CELERY_TASK_SERIALIZER = "json"`</span> |<span dir='rtl'> «تسک‌ها (پیام‌هایی که به صف می‌روند) با فرمت JSON بسته‌بندی شوند». </span>|
| <span dir='ltr'>`CELERY_RESULT_SERIALIZER = "json"`</span> |<span dir='rtl'> «نتایج تسک‌ها هم با JSON ذخیره شوند». </span>|
| <span dir='ltr'>`CELERY_TIMEZONE = "Asia/Tehran"`</span> |<span dir='rtl'> «منطقه‌ی زمانی: تهران». **برای Beat حیاتی است**، چون وقتی می‌گوییم «ساعت ۲ صبح»، باید بدانیم کدام ساعت ۲ صبح. </span>|
| <span dir='ltr'>`CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True`</span> |<span dir='rtl'> «اگر در شروع نتواستی به ردیس وصل شی، دوباره تلاش کن». </span>|
| <span dir='ltr'>`EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"`</span> |<span dir='rtl'> «ایمیل‌ها را به جای فرستادن، در کنسول (ترمینال) چاپ کن». برای تست و توسعه عالی است. </span>|
| <span dir='ltr'>**`CELERY_BEAT_SCHEDULE = {`**</span> |<span dir='rtl'> **«دفترچه‌ی زمان‌بندی را باز کن».** این دفترچه، فهرست همه‌ی تسک‌هایی است که باید خودکار اجرا شوند. </span>|
| <span dir='ltr'>`"daily-sales-report": {`</span> |<span dir='rtl'> «اولین تسک را با نام <span dir='ltr'>`daily-sales-report`</span> (گزارش فروش روزانه) تعریف کن». این نام دلخواه است. </span>|
| <span dir='ltr'>`"task": "sales.tasks.generate_daily_report",`</span> |<span dir='rtl'> «چه تسکی اجرا شود؟» تسکی که در فایل `sales/tasks.py` تعریف شده و اسمش `generate_daily_report` است. </span>|
| <span dir='ltr'>`"schedule": crontab(hour=2, minute=0),`</span> |<span dir='rtl'> «چه زمانی؟» هر روز ساعت ۲:۰۰ بامداد. </span>|
| <span dir='ltr'>`},`</span> |<span dir='rtl'> پایان تعریف اولین تسک. </span>|
| <span dir='ltr'>`}`</span> |<span dir='rtl'> پایان دفترچه. </span>|

</div>

---

### فایل `config/urls.py` — مسیرهای اصلی

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("sales/", include("sales.urls")),
]
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from django.contrib import admin`</span> |<span dir='rtl'> «پنل مدیریت جنگو را بیاور». </span>|
| <span dir='ltr'>`from django.urls import path, include`</span> |<span dir='rtl'> «ابزار `path` (برای تعریف مسیر) و `include` (برای وارد کردن مسیرهای یک اپ دیگر) را بیاور». </span>|
| <span dir='ltr'>`path("admin/", admin.site.urls),`</span> |<span dir='rtl'> «آدرس <span dir='ltr'>`/admin/`</span> برود به پنل مدیریت». </span>|
| <span dir='ltr'>`path("sales/", include("sales.urls")),`</span> |<span dir='rtl'> «هر آدرسی که با <span dir='ltr'>`sales/`</span> شروع شود، برود به فایل <span dir='ltr'>`sales/urls.py`</span>». </span>|

</div>

---

### فایل `sales/models.py` — جدول دیتابیس

```python
from django.db import models


class Sale(models.Model):
    product_name = models.CharField(max_length=100)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    sold_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.product_name} - ${self.amount}"
```

**این فایل چه کار می‌کند؟**  
یک **جدول دیتابیس** تعریف می‌کند که هر ردیف آن، یک فروش است. مثل یک دفتر که هر خطش یک فروش ثبت شده.

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from django.db import models`</span> |<span dir='rtl'> «ابزار ساخت جدول دیتابیس را بیاور». </span>|
| <span dir='ltr'>`class Sale(models.Model):`</span> |<span dir='rtl'> «یک جدول جدید به اسم `Sale` (فروش) بساز». `models.Model` یعنی «این کلاس یک جدول دیتابیس است». </span>|
| <span dir='ltr'>`product_name = models.CharField(max_length=100)`</span> |<span dir='rtl'> «یک ستون به اسم `product_name` (اسم محصول) بساز که متن باشد، حداکثر ۱۰۰ کاراکتر». </span>|
| <span dir='ltr'>`amount = models.DecimalField(max_digits=10, decimal_places=2)`</span> |<span dir='rtl'> «یک ستون به اسم `amount` (مبلغ) بساز که عدد اعشاری باشد، با حداکثر ۱۰ رقم و ۲ رقم بعد از ممیز». **چرا `DecimalField` و نه `FloatField`؟** چون برای پول، `FloatField` خطای گرد کردن دارد. مثلاً `0.1 + 0.2` در float می‌شود `0.30000004`. `DecimalField` این مشکل را ندارد. </span>|
| <span dir='ltr'>`sold_at = models.DateTimeField(auto_now_add=True)`</span> |<span dir='rtl'> «یک ستون به اسم `sold_at` (زمان فروش) بساز که تاریخ و ساعت باشد. `auto_now_add=True` یعنی وقتی یک ردیف جدید ثبت شد، خودکار زمان الان را بگذار». </span>|
| <span dir='ltr'>`def __str__(self):`</span> |<span dir='rtl'> «یک متد (تابع داخل کلاس) تعریف کن که نحوه‌ی نمایش این ردیف را مشخص کند». </span>|
| <span dir='ltr'>`return f"{self.product_name} - ${self.amount}"`</span> |<span dir='rtl'> «وقتی این ردیف را در پنل ادمین یا شل نشان می‌دهیم، این‌طوری نمایش بده: <span dir='ltr'>`[اسم محصول] - $[مبلغ]`</span>». </span>|

</div>

---

### فایل `sales/tasks.py` — تسک زمان‌بندی‌شده

```python
from datetime import timedelta

from celery import shared_task
from django.core.mail import send_mail
from django.utils import timezone
from django.db.models import Sum

from .models import Sale


@shared_task
def generate_daily_report():
    yesterday = timezone.now() - timedelta(days=1)

    sales = Sale.objects.filter(sold_at__gte=yesterday)
    count = sales.count()
    total = sales.aggregate(Sum("amount"))["amount__sum"] or 0

    lines = [
        "Yesterday's Sales Report",
        "=================",
        f"Number of sales: {count}",
        f"Total income: ${total}",
        "",
        "List of sales:",
    ]
    for sale in sales:
        lines.append(f"  - {sale.product_name}: ${sale.amount}")

    message = "\n".join(lines)

    print("\n" + "=" * 50)
    print(message)
    print("=" * 50 + "\n")

    send_mail(
        subject="Yesterday's Sales Report",
        message=message,
        from_email="noreply@shop.com",
        recipient_list=["manager@shop.com"],
        fail_silently=False,
    )

    return f"{count} Sales, Total ${total}"
```

**این فایل چه کار می‌کند؟**  
قلب پروژه. تابع `generate_daily_report` **تسک زمان‌بندی‌شده** است. Beat آن را هر شب ساعت ۲ صدا می‌زند. این تابع:

<p dir='rtl'>
1. همه‌ی فروش‌های ۲۴ ساعت گذشته را از دیتابیس می‌گیرد <br>
2. تعداد و مجموع درآمد را حساب می‌کند <br>
3. یک متن گزارش مرتب می‌سازد <br>
4. آن را در ترمینال Worker چاپ می‌کند <br>
5. برای مدیر ایمیل می‌فرستد
</p>

**تشریح خط به خط (خیلی ساده):**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from datetime import timedelta`</span> |<span dir='rtl'> «ابزار `timedelta` را بیاور». این ابزار برای کار با **بازه‌های زمانی** است. مثلاً می‌گوید «یک روز پیش» یا «دو ساعت بعد». </span>|
| <span dir='ltr'>`from celery import shared_task`</span> |<span dir='rtl'> «دکوراتور `shared_task` را از سلری بیاور». این دکوراتور، یک تابع معمولی پایتون را به **یک تسک سلری** تبدیل می‌کند. </span>|
| <span dir='ltr'>`from django.core.mail import send_mail`</span> |<span dir='rtl'> «تابع `send_mail` را از جنگو بیاور». این تابع کار **ارسال ایمیل** را انجام می‌دهد. </span>|
| <span dir='ltr'>`from django.utils import timezone`</span> |<span dir='rtl'> «ابزار `timezone` را از جنگو بیاور». کارش گرفتن **زمان فعلی با منطقه‌ی زمانی** است. </span>|
| <span dir='ltr'>`from django.db.models import Sum`</span> |<span dir='rtl'> «ابزار `Sum` را از جنگو بیاور». کارش **جمع زدن** مقادیر یک ستون است (مثل `SUM` در SQL). </span>|
| <span dir='ltr'>`from .models import Sale`</span> |<span dir='rtl'> «مدل `Sale` را از فایل `models.py` در همین پوشه بیاور». </span>|
| <span dir='ltr'>`@shared_task`</span> |<span dir='rtl'> **دکوراتور تسک.** این خط تابع زیرین را به یک **تسک سلری** تبدیل می‌کند. **بدون این خط،** تابع فقط یک تابع معمولی پایتون است و سلری نمی‌شناسدش. </span>|
| <span dir='ltr'>`def generate_daily_report():`</span> |<span dir='rtl'> «یک تابع تعریف کن به اسم `generate_daily_report` که هیچ ورودی نمی‌گیرد». </span>|
| <span dir='ltr'>`yesterday = timezone.now() - timedelta(days=1)`</span> |<span dir='rtl'> «زمان الان را بگیر، منهای ۱ روز کن، نتیجه را در متغیر `yesterday` بگذار». یعنی «۲۴ ساعت پیش». </span>|
| <span dir='ltr'>`sales = Sale.objects.filter(sold_at__gte=yesterday)`</span> |<span dir='rtl'> «همه‌ی فروش‌هایی که `sold_at`شان **بزرگ‌تر یا مساوی** `yesterday` است را از دیتابیس بیاور». <span dir='ltr'>`gte`</span> = <span dir='ltr'>Greater Than or Equal</span> = بزرگ‌تر یا مساوی. یعنی «از ۲۴ ساعت پیش به بعد». </span>|
| <span dir='ltr'>`count = sales.count()`</span> |<span dir='rtl'> «چند تا فروش بود؟ این عدد را در `count` بگذار». </span>|
| <span dir='ltr'>`total = sales.aggregate(Sum("amount"))["amount__sum"] or 0`</span> |<span dir='rtl'> «مجموع ستون `amount` همه‌ی این فروش‌ها را حساب کن». <span dir='ltr'>`aggregate(Sum("amount"))`</span> یعنی «جمع بزن». نتیجه یک دیکشنری است مثل <span dir='ltr'>`{"amount__sum": 35.00}`</span>. با <span dir='ltr'>`["amount__sum"]`</span> مقدار ۳۵.۰۰ را بیرون می‌کشیم. <span dir='ltr'>`or 0`</span> یعنی «اگر هیچ فروشی نبود (یعنی جمع خالی بود)، صفر بگذار». </span>|
| <span dir='ltr'>`lines = [`</span> |<span dir='rtl'> «یک لیست از خطوط درست کن». این لیست، متن نهایی گزارش را می‌سازد. </span>|
| <span dir='ltr'>`"Yesterday's Sales Report",`</span> |<span dir='rtl'> خط اول: «گزارش فروش دیروز». </span>|
| <span dir='ltr'>`"=================",`</span> |<span dir='rtl'> خط جداکننده. </span>|
| <span dir='ltr'>`f"Number of sales: {count}",`</span> |<span dir='rtl'> خط «تعداد فروش‌ها: [مقدار count]». <span dir='ltr'>`f"..."`</span> یعنی f-string — یک رشته که متغیرها را داخل خودش جای‌گذاری می‌کند. </span>|
| <span dir='ltr'>`f"Total income: ${total}",`</span> |<span dir='rtl'> خط «مجموع درآمد: <span dir='ltr'>$[<span dir='rtl'>مقدار total</span>]</span>». </span>|
| <span dir='ltr'>`"",`</span> |<span dir='rtl'> خط خالی. </span>|
| <span dir='ltr'>`"List of sales:",`</span> |<span dir='rtl'> «لیست فروش‌ها:». </span>|
| <span dir='ltr'>`]`</span> |<span dir='rtl'> پایان لیست. </span>|
| <span dir='ltr'>`for sale in sales:`</span> |<span dir='rtl'> «حالا برای هر فروش در لیست فروش‌ها...». </span>|
| <span dir='ltr'>`lines.append(f"  - {sale.product_name}: ${sale.amount}")`</span> |<span dir='rtl'> «...این خط را به لیست `lines` اضافه کن: <span dir='ltr'>`- [اسم محصول]: $[مبلغ]`</span>». `append` یعنی «اضافه کن به آخر». </span>|
| <span dir='ltr'>`message = "\n".join(lines)`</span> |<span dir='rtl'> «همه‌ی خطوط لیست را با هم بچسبان، بین هر دو خط یک <span dir='ltr'>`\n`</span> (خط جدید) بگذار، و نتیجه را در `message` بگذار». `join` یعنی «به هم بچسبان». </span>|
| <span dir='ltr'>`print("\n" + "=" * 50)`</span> |<span dir='rtl'> «چاپ کن: یک خط جدید، به دنبالش ۵۰ تا کاراکتر مساوی». </span>|
| <span dir='ltr'>`print(message)`</span> |<span dir='rtl'> «متن گزارش را چاپ کن». </span>|
| <span dir='ltr'>`print("=" * 50 + "\n")`</span> |<span dir='rtl'> «۵۰ تا مساوی و یک خط جدید چاپ کن». </span>|
| <span dir='ltr'>`send_mail(`</span> |<span dir='rtl'> «ایمیل بفرست». پرانتز را باز می‌کنیم تا پارامترها را بنویسیم. </span>|
| <span dir='ltr'>`subject="Yesterday's Sales Report",`</span> |<span dir='rtl'> پارامتر موضوع ایمیل. </span>|
| <span dir='ltr'>`message=message,`</span> |<span dir='rtl'> پارامتر متن ایمیل (همان متنی که ساختیم). </span>|
| <span dir='ltr'>`from_email="noreply@shop.com",`</span> |<span dir='rtl'> پارامتر فرستنده. </span>|
| <span dir='ltr'>`recipient_list=["manager@shop.com"],`</span> |<span dir='rtl'> پارامتر گیرندگان. چون فقط یک نفر است، در یک لیست تک‌عضوی می‌گذاریم. </span>|
| <span dir='ltr'>`fail_silently=False,`</span> |<span dir='rtl'> «اگر ایمیل شکست خورد، خطا بده». `False` یعنی «ساکت نباش». </span>|
| <span dir='ltr'>`)`</span> |<span dir='rtl'> پایان فراخوانی `send_mail`. </span>|
| <span dir='ltr'>`return f"{count} Sales, Total ${total}"`</span> |<span dir='rtl'> «نتیجه را برگردان». این نتیجه در Result Backend ذخیره می‌شود. </span>|

</div>

---

### فایل `sales/views.py` — ویوها

```python
from django.shortcuts import render, redirect

from .models import Sale
from .tasks import generate_daily_report


def dashboard(request):
    if request.method == "POST":
        product = request.POST.get("product_name", "").strip()
        amount = request.POST.get("amount", "").strip()

        if product and amount:
            Sale.objects.create(product_name=product, amount=amount)
            return redirect("dashboard")

    sales = Sale.objects.all().order_by("-sold_at")
    return render(request, "sales/dashboard.html", {"sales": sales})


def trigger_report(request):
    if request.method == "POST":
        generate_daily_report.delay()
    return redirect("dashboard")
```

**این فایل چه کار می‌کند؟**  
دو ویو (view) تعریف می‌کند:

<div align='right' dir='rtl'>

<span dir='rtl'>• `dashboard`: صفحه‌ای که فروش‌ها را نشان می‌دهد و فرم ثبت فروش دارد.</span> <br>
<span dir='rtl'>• `trigger_report`: صفحه‌ای که با کلیک یک دکمه، تسک گزارش را **دستی** صدا می‌زند (برای تست).</span> <br>

</div>

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from django.shortcuts import render, redirect`</span> |<span dir='rtl'> «`render` (نمایش صفحه) و `redirect` (انتقال به صفحه‌ی دیگر) را از جنگو بیاور». </span>|
| <span dir='ltr'>`from .models import Sale`</span> |<span dir='rtl'> «مدل `Sale` را بیاور». </span>|
| <span dir='ltr'>`from .tasks import generate_daily_report`</span> |<span dir='rtl'> «تسک `generate_daily_report` را بیاور». </span>|
| <span dir='ltr'>`def dashboard(request):`</span> |<span dir='rtl'> «ویو داشبورد را تعریف کن». `request` یک شیء است که اطلاعات درخواست HTTP را دارد (کاربر، فرم، ...). </span>|
| <span dir='ltr'>`if request.method == "POST":`</span> |<span dir='rtl'> «اگر کاربر فرم را پر کرده و دکمه را زده (متد POST)». </span>|
| <span dir='ltr'>`product = request.POST.get("product_name", "").strip()`</span> |<span dir='rtl'> «مقدار فیلد `product_name` را از فرم بخوان». <span dir='ltr'>`get("product_name", "")`</span> یعنی «اگر نبود، رشته‌ی خالی بده». <span dir='ltr'>`.strip()`</span> فاصله‌های اضافی را حذف می‌کند. </span>|
| <span dir='ltr'>`amount = request.POST.get("amount", "").strip()`</span> |<span dir='rtl'> «مقدار فیلد `amount` را از فرم بخوان». </span>|
| <span dir='ltr'>`if product and amount:`</span> |<span dir='rtl'> «اگر هر دو پر بودند...». </span>|
| <span dir='ltr'>`Sale.objects.create(product_name=product, amount=amount)`</span> |<span dir='rtl'> «...یک فروش جدید در دیتابیس ثبت کن». </span>|
| <span dir='ltr'>`return redirect("dashboard")`</span> |<span dir='rtl'> «صفحه را دوباره بارگذاری کن تا فروش جدید دیده شود». </span>|
| <span dir='ltr'>`sales = Sale.objects.all().order_by("-sold_at")`</span> |<span dir='rtl'> «همه‌ی فروش‌ها را بیاور، به ترتیب نزولی بر اساس `sold_at` (جدیدترین اول)». علامت `-` یعنی نزولی. </span>|
| <span dir='ltr'>`return render(request, "sales/dashboard.html", {"sales": sales})`</span> |<span dir='rtl'> «صفحه‌ی داشبورد را نمایش بده، و لیست فروش‌ها را به آن پاس بده». </span>|
| <span dir='ltr'>`def trigger_report(request):`</span> |<span dir='rtl'> «ویو دستی صدا زدن تسک». </span>|
| <span dir='ltr'>`if request.method == "POST":`</span> |<span dir='rtl'> «اگر کاربر روی دکمه کلیک کرد». </span>|
| <span dir='ltr'>`generate_daily_report.delay()`</span> |<span dir='rtl'> «تسک را به صف بفرست». <span dir='ltr'>`.delay()`</span> یعنی «همین حالا به صف بفرست». </span>|
| <span dir='ltr'>`return redirect("dashboard")`</span> |<span dir='rtl'> «به صفحه‌ی داشبورد برگرد». </span>|

</div>

---

### فایل `sales/urls.py` — مسیرهای اپ

```python
from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("trigger-report/", views.trigger_report, name="trigger_report"),
]
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from django.urls import path`</span> |<span dir='rtl'> «تابع `path` را برای تعریف مسیر بیاور». </span>|
| <span dir='ltr'>`from . import views`</span> |<span dir='rtl'> «ماژول `views` (همین پوشه) را بیاور». </span>|
| <span dir='ltr'>`urlpatterns = [`</span> |<span dir='rtl'> «یک لیست از مسیرها تعریف کن». اسمش مهم است — جنگو دقیقاً دنبال لیستی با همین اسم می‌گردد. </span>|
| <span dir='ltr'>`path("", views.dashboard, name="dashboard"),`</span> |<span dir='rtl'> «آدرس <span dir='ltr'>`/sales/`</span> (خالی) را به ویو `dashboard` وصل کن». <span dir='ltr'>`name="dashboard"`</span> یک نام داخلی است. </span>|
| <span dir='ltr'>`path("trigger-report/", views.trigger_report, name="trigger_report"),`</span> |<span dir='rtl'> «آدرس <span dir='ltr'>`/sales/trigger-report/`</span> را به ویو `trigger_report` وصل کن». </span>|
| <span dir='ltr'>`]`</span> |<span dir='rtl'> پایان لیست. </span>|

</div>

---

### فایل `templates/sales/dashboard.html` — قالب HTML

```html
<!DOCTYPE html>
<html>
<head>
  <title>Shop Dashboard</title>
  <style>
    body { font-family: sans-serif; max-width: 700px; margin: 50px auto; padding: 20px; }
    form { background: #f5f5f5; padding: 20px; border-radius: 8px; margin-bottom: 30px; }
    input { padding: 8px; margin: 5px 0; width: 100%; box-sizing: border-box; }
    button { padding: 10px 20px; background: #0066cc; color: white; border: none; border-radius: 4px; cursor: pointer; margin-top: 10px; }
    .sale { padding: 8px; background: white; border-radius: 4px; margin: 5px 0; border: 1px solid #ddd; }
    .actions { margin-top: 20px; padding: 15px; background: #e7f3ff; border-radius: 8px; }
  </style>
</head>
<body>
  <h1>Shop Dashboard</h1>

  <h2>Add a New Sale</h2>
  <form method="post">
    {% csrf_token %}
    <label>Product name:</label>
    <input type="text" name="product_name" required>
    <label>Amount (USD):</label>
    <input type="number" step="0.01" name="amount" required>
    <button type="submit">Add Sale</button>
  </form>

  <h2>Recent Sales</h2>
  {% for sale in sales %}
    <div class="sale">
      <strong>{{ sale.product_name }}</strong> — ${{ sale.amount }}
      <small style="color: gray;">({{ sale.sold_at }})</small>
    </div>
  {% empty %}
    <p>No sales yet.</p>
  {% endfor %}

  <div class="actions">
    <h3>Test Nightly Report</h3>
    <p>This button triggers the same task that Beat runs at 2 AM:</p>
    <form method="post" action="{% url 'trigger_report' %}">
      {% csrf_token %}
      <button type="submit">Generate Report Now</button>
    </form>
  </div>
</body>
</html>
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`<!DOCTYPE html>`</span> |<span  dir='rtl'> «به مرورگر بگو این یک فایل HTML5 است». </span>|
| <span dir='ltr'>`<html>`</span> |<span  dir='rtl'> «ریشه‌ی سند HTML». </span>|
| <span dir='ltr'>`<head><title>...</title></head>`</span> |<span  dir='rtl'> «بخش سر صفحه. <span dir='ltr'>`<title>`</span> متن تب مرورگر را تعیین می‌کند». </span>|
| <span dir='ltr'>`<style>...</style>`</span> |<span  dir='rtl'> «CSS داخلی برای ظاهر بهتر». </span>|
| <span dir='ltr'>`body { max-width: 700px; margin: 50px auto; }`</span> |<span  dir='rtl'> «صفحه را وسط‌چین کن، حداکثر عرض ۷۰۰ پیکسل». </span>|
| <span dir='ltr'>`<h1>Shop Dashboard</h1>`</span> |<span  dir='rtl'> «عنوان بزرگ: داشبورد فروشگاه». </span>|
| <span dir='ltr'>`<h2>Add a New Sale</h2>`</span> |<span  dir='rtl'> «عنوان دوم: ثبت فروش جدید». </span>|
| <span dir='ltr'>`<form method="post">`</span> |<span  dir='rtl'> «یک فرم که با متد POST ارسال می‌شود». </span>|
| <span dir='ltr'>`{% csrf_token %}`</span> |<span  dir='rtl'> **توکن امنیتی CSRF.** بدون این، جنگو درخواست POST را رد می‌کند. **مثال:** مثل کارت شناسایی که جنگو از هر فرم می‌خواهد. </span>|
| <span dir='ltr'>`<input type="text" name="product_name" required>`</span> |<span  dir='rtl'> «فیلد متنی برای اسم محصول. `required` یعنی اجباری». </span>|
| <span dir='ltr'>`<input type="number" step="0.01" name="amount" required>`</span> |<span  dir='rtl'> «فیلد عددی برای مبلغ. <span dir='ltr'>`step="0.01"`</span> اجازه‌ی دو رقم اعشار می‌دهد». </span>|
| <span dir='ltr'>`<button type="submit">Add Sale</button>`</span> |<span  dir='rtl'> «دکمه‌ی ارسال». </span>|
| <span dir='ltr'>`{% for sale in sales %}`</span> |<span  dir='rtl'> «برای هر فروش در لیست فروش‌ها...». </span>|
| <span dir='ltr'>`<div class="sale">`</span> |<span  dir='rtl'> «یک جعبه برای نمایش این فروش». </span>|
| <span dir='ltr'>`<strong>{{ sale.product_name }}</strong>`</span> |<span  dir='rtl'> «اسم محصول را با فونت ضخیم نمایش بده». </span>|
| <span dir='ltr'>`— ${{ sale.amount }}`</span> |<span  dir='rtl'> «مبلغ را نمایش بده». </span>|
| <span dir='ltr'>`{% empty %}`</span> |<span  dir='rtl'> «اگر لیست فروش‌ها خالی بود...». </span>|
| <span dir='ltr'>`<p>No sales yet.</p>`</span> |<span  dir='rtl'> «...این پیام را نشان بده». </span>|
| <span dir='ltr'>`{% endfor %}`</span> |<span  dir='rtl'> «پایان حلقه». </span>|
| <span dir='ltr'>`<div class="actions">`</span> |<span  dir='rtl'> «یک جعبه برای دکمه‌ی تست». </span>|
| <span dir='ltr'>`<form method="post" action="{% url 'trigger_report' %}">`</span> |<span  dir='rtl'> «فرمی که به آدرس `trigger_report` ارسال می‌شود». <span dir='ltr'>`{% url 'trigger_report' %}`</span> آدرس را از نام URL می‌سازد. </span>|
| <span dir='ltr'>`<button type="submit">Generate Report Now</button>`</span> |<span  dir='rtl'> «دکمه‌ی تولید گزارش». </span>|

</div>

---

## 🧪 بخش ۷: عیب‌یابی

### مشکل ۱: Beat اجرا نمی‌شود

**نشانه:** در ترمینال Beat هیچ پیامی نمی‌بینی.

**راه‌حل:**

<div align='right' dir='rtl'>

<span dir='rtl'>• مطمئن شو <span dir='ltr'>`celery -A config beat --loglevel=info`</span> را زده‌ای (نه `worker`).</span> <br>
<span dir='rtl'>• مطمئن شو `CELERY_BEAT_SCHEDULE` در `settings.py` تعریف شده.</span> <br>

</div>

### مشکل ۲: Beat تسک را می‌فرستد ولی Worker اجرا نمی‌کند

**علت:** Worker بالا نیست.

**راه‌حل:** Worker را در ترمینال جداگانه روشن کن.

### مشکل ۳: در ویندوز Worker تسک‌ها را اجرا نمی‌کند

**راه‌حل:** <span dir='ltr'>`--pool=solo`</span> را به دستور Worker اضافه کن.

### مشکل ۴: زمان‌بندی اشتباه است (مثلاً ساعت ۲ بعدازظهر به جای ۲ بامداد)

**علت:** منطقه‌ی زمانی اشتباه است.

**راه‌حل:** مطمئن شو <span dir='ltr'>`CELERY_TIMEZONE = "Asia/Tehran"`</span> در `settings.py` هست.

### مشکل ۵: خطای <span dir='ltr'>`Error 10061 connecting to localhost:6379`</span>

**علت:** ردیس روشن نیست.

**راه‌حل:** <span dir='ltr'>`memurai-cli ping`</span> (یا <span dir='ltr'>`redis-cli ping`</span>) را بزن. اگر `PONG` نداد، ردیس را روشن کن (طبق درس ۲).

---

## 🧠 بخش ۸: جمع‌بندی و مفاهیم کلیدی

<div align='right' dir='rtl'>

<span dir='rtl'>1. **Celery Beat** یک **زمان‌بند (Scheduler)** است که تسک‌ها را در زمان مشخص به صف می‌فرستد.</span> <br>
<span dir='rtl'>2. **Beat و Worker دو پروسه‌ی جداگانه‌اند.** هر دو باید همزمان روشن باشند.</span> <br>
<span dir='rtl'>3. **`CELERY_BEAT_SCHEDULE`** یک دیکشنری است که می‌گوید چه تسکی، چه زمانی اجرا شود.</span> <br>
<span dir='rtl'>4. **`crontab`** یک فرمت استاندارد برای زمان‌بندی است. مثال: <span dir='ltr'>`crontab(hour=2, minute=0)`</span> = هر روز ساعت ۲:۰۰ بامداد.</span> <br>
<span dir='rtl'>5. **علامت <span dir='ltr'>`*/N`</span>** یعنی «هر N تا یک‌بار». مثال: <span dir='ltr'>`minute="*/5"`</span> = هر ۵ دقیقه.</span> <br>
<span dir='rtl'>6. **برای تست** می‌توان به‌جای crontab، یک عدد ثانیه داد: <span dir='ltr'>`schedule=60.0`</span> = هر ۶۰ ثانیه.</span> <br>
<span dir='rtl'>7. **`CELERY_TIMEZONE`** برای Beat حیاتی است، چون «ساعت ۲» باید معنی مشخصی داشته باشد.</span> <br>
<span dir='rtl'>8. **این الگو استاندارد صنعت است** — هر سیستمی که گزارش شبانه، پاک‌سازی، یا ایمیل دوره‌ای دارد، از همین الگو استفاده می‌کند.</span> <br>

</div>

---

## ⚠️ بخش ۹: نکته‌ی امنیتی

این پروژه از مقادیر پیش‌فرض **توسعه** استفاده می‌کند. برای production:

<div align='center' dir='rtl'>

| تنظیم |<span dir='rtl'> فعلی (dev) </span>|<span dir='rtl'> نیاز production </span>|
|-------|-----------|-----------------|
| <span dir='ltr'>`SECRET_KEY`</span> |<span dir='rtl'> پیش‌فرض جنگو </span>|<span dir='rtl'> راز تصادفی در <span dir='ltr'>`.env`</span> </span>|
| <span dir='ltr'>`DEBUG`</span> | <span dir='ltr'>`True`</span> | <span dir='ltr'>`False`</span> |
| <span dir='ltr'>`ALLOWED_HOSTS`</span> |<span dir='rtl'> پیش‌فرض </span>|<span dir='rtl'> دامنه‌ی واقعی </span>|
|<span dir='rtl'> احراز هویت ردیس </span>|<span dir='rtl'> ندارد </span>|<span dir='rtl'> رمز + <span dir='ltr'>`bind 127.0.0.1`</span> </span>|
| <span dir='ltr'>`EMAIL_BACKEND`</span> | <span dir='ltr'>console</span> |<span dir='rtl'> SMTP واقعی </span>|
|<span dir='rtl'> احراز هویت کاربر </span>|<span dir='rtl'> ندارد </span>| <span dir='ltr'>`login_required`</span> |

</div>

**کجا پوشش می‌دهیم:** درس ۲۸ تا ۳۲ (فصل دیپلوی).

---

## ⏭ بخش ۱۰: جلسه بعد

**درس ۸ — صف‌های اولویت‌دار و مسیریابی تسک**

فایل: `fa/08-priority-queues/README.md`

در درس بعد:

<div align='right' dir='rtl'>

<span dir='rtl'>• می‌فهمی چطور تسک‌ها را به **صف‌های مختلف** بفرستی (مثلاً صف «فوری» و صف «عادی»).</span> <br>
<span dir='rtl'>• با `task_routes` آشنا می‌شوی.</span> <br>
<span dir='rtl'>• یک پروژه‌ی واقعی: **سیستم اعلان با اولویت** (اعلان امنیتی فوری، اعلان تبلیغاتی عادی).</span> <br>

</div>

**قبل از جلسه بعد:** پروژه `projects/07-daily-sales-report` را یک بار دیگر از صفر بساز و کدها را **خودت تایپ کن** (کپی نکن).
