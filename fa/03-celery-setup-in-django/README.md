<div align='right' dir='rtl'>

[🇬🇧 English](/en/03-celery-setup-in-django/README.md)

</div>

# درس ۳ — راه‌اندازی Celery در پروژه جنگو

## 🎯 هدف این درس

در پایان این درس:

<div align='right' dir='rtl'>

<span dir='rtl'>• می‌فهمی **Celery** دقیقاً چیست و چطور با Django و Redis حرف می‌زند.</span> <br>
<span dir='rtl'>• با **چهار جزء اصلی** سیستم <span dir='ltr'>Celery</span> (<span dir='ltr'>Producer</span>، <span dir='ltr'>Broker</span>، <span dir='ltr'>Worker</span>، <span dir='ltr'>Result Backend</span>) آشنا می‌شوی.</span> <br>
<span dir='rtl'>• می‌فهمی چرا برای پیکربندی Celery به یک Broker (مثل Redis) و یک Result Backend نیاز داریم.</span> <br>
<span dir='rtl'>• قدم‌به‌قدم یاد می‌گیری چطور Celery را در یک پروژه جنگو راه‌اندازی کنی.</span> <br>
<span dir='rtl'>• **خط‌به‌خط** کدهای پروژه ۰۳ را می‌فهمی.</span> <br>
<span dir='rtl'>• می‌فهمی چرا روی ویندوز باید از <span dir='ltr'>`--pool=solo`</span> استفاده کنیم.</span> <br>

</div>

**پیش‌نیاز:** قبل از این درس، باید درس ۱ (چرا صف تسک) و درس ۲ (Redis چیست) را خوانده و پروژه‌هایشان را اجرا کرده باشی.

---

## 📖 بخش ۱: Celery دقیقاً چیست؟

### یک تعریف خیلی ساده

<div align='right' dir='rtl'>

<span dir='rtl'>**Celery یک کتابخانه‌ی پایتونی است که به برنامه تو اجازه می‌دهد کارها را به یک «پروسه‌ی جداگانه» بسپارد.**</span>

</div>

همین. حالا بیایم این تعریف را باز کنیم.

### تفاوت Celery با Thread (یادآوری از درس ۱)

در درس ۱ دیدیم که `threading` راه‌حل خوبی نیست، چون:

<p dir='rtl'>
• ❌ Threadها روی کامپیوتر خودت اجرا می‌شن. اگه برنامه کرش کنه، تسک‌ها گم می‌شن. <br>
• ❌ هیچ retry خودکاری ندارن. <br>
• ❌ هیچ وضعیتی (موفق/ناموفق) ذخیره نمی‌کنن. <br>
• ❌ روی چند سرور قابل توزیع نیستن.
</p>

<div align='right' dir='rtl'>

<span dir='rtl'>**Celery دقیقاً برعکس این‌ها عمل می‌کنه:**</span>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>• ✅ تسک‌ها رو به یک **Broker جدا** می‌سپارد (Redis)، پس اگه برنامه کرش کنه، تسک‌ها می‌مونن.</span> <br>
<span dir='rtl'>• ✅ Retry خودکار دارد.</span> <br>
<span dir='rtl'>• ✅ وضعیت هر تسک رو ذخیره می‌کنه.</span> <br>
<span dir='rtl'>• ✅ می‌شه روی چند سرور پخشش کرد.</span> <br>

</div>

### چهار جزء اصلی Celery

سیستم Celery از چهار جزء تشکیل شده. این‌ها رو باید بارها تکرار کنیم تا در ذهن تثبیت شوند:

<div align='right' dir='rtl'>

<span dir='rtl'>**۱. Producer (تولیدکننده)**
کدی که تسک رو «تولید» می‌کنه و به صف می‌فرستد. در پروژه ما، ویو `signup` نقش Producer رو دارد. وقتی <span dir='ltr'>`.delay()`</span> صدا زده می‌شه، Producer شروع به کار می‌کند.</span>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>**۲. Broker (پیک / صف)**
جایی که تسک‌ها نگه‌داری می‌شن تا Worker بیاد و برشون داره. در پروژه ما، **Redis** نقش Broker رو دارد. مثل یه صندوق پستی که Producer نامه رو توش می‌ندازه و Worker برمی‌داره.</span>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>**۳. Worker (کارگر)**
پروسه‌ی جداگانه‌ای که مدام به Broker نگاه می‌کنه. هر تسکی که اومد، برمی‌داره و اجرا می‌کنه. در پروژه ما، با دستور `celery -A config worker` یک Worker راه می‌اندازیم.</span>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>**۴. Result Backend (محل ذخیره نتیجه)**
جایی که نتیجه‌ی هر تسک (موفق/ناموفق + خروجی) ذخیره می‌شه. در پروژه ما، **Redis دیتابیس ۱** نقش Result Backend رو دارد. (دقت کن: از همون Redis، ولی از **دیتابیس شماره ۱**، نه شماره ۰ که صف است.)</span>

</div>

### نمودار جریان یک تسک

```
┌──────────────────┐
│  Django View     │  ← Producer
│  signup()        │
│    .delay(...)   │
└────────┬─────────┘
         │
         │ ۱. تسک بسته‌بندی می‌شود و به Broker می‌رود
         ▼
┌──────────────────┐
│  Redis DB 0      │  ← Broker
│  (صف تسک‌ها)      │
└────────┬─────────┘
         │
         │ ۲. Worker تسک را برمی‌دارد
         ▼
┌──────────────────┐
│  Celery Worker   │  ← Worker
│  send_welcome_   │
│  email(...)      │
└────────┬─────────┘
         │
         │ ۳. نتیجه در Result Backend ذخیره می‌شود
         ▼
┌──────────────────┐
│  Redis DB 1      │  ← Result Backend
│  (نتیجه تسک‌ها)      │
└──────────────────┘

نکته مهم: ویو جنگو بلافاصله بعد از مرحله ۱ برمی‌گردد.
مراحل ۲ و ۳ در پس‌زمینه اجرا می‌شوند و ویو هرگز منتظرشان نمی‌ماند.
```

### تشبیه رستوران

یه تشبیه ساده که همه‌چیز رو جا می‌ندازه:

<div align='center' dir='rtl'>

| در رستوران | در پروژه ما |
|------------|-------------|
|<span dir='rtl'> مشتری که سفارش می‌ده </span>|<span dir='rtl'> کاربری که فرم ثبت‌نام رو پر می‌کنه </span>|
|<span dir='rtl'> گارسون که سفارش رو به آشپزخانه می‌بره </span>|<span dir='rtl'> ویو `signup` که <span dir='ltr'>`.delay()`</span> رو صدا می‌زنه </span>|
|<span dir='rtl'> پنجره‌ی آشپزخانه که سفارش‌ها روی اون گذاشته می‌شن </span>|<span dir='rtl'> <span dir='ltr'>Redis</span> (Broker) که تسک‌ها رو نگه می‌داره </span>|
|<span dir='rtl'> آشپزی که سفارش‌ها رو یکی‌یکی می‌پزه </span>|<span dir='rtl'> Celery Worker که تسک‌ها رو اجرا می‌کنه </span>|
|<span dir='rtl'> دفتر یادداشت که وضعیت سفارش‌ها رو ثبت می‌کنه </span>|<span dir='ltr'> Redis DB 1 (Result Backend) </span>|

</div>

**نکته‌ی مهم:** گارسون بلافاصله بعد از تحویل سفارش برمی‌گرده و می‌ره سراغ میز بعدی. **منتظر نمی‌مونه** که غذا پخته بشه. دقیقاً همین کار رو ویو `signup` می‌کنه: تسک رو می‌سپاره و **فوراً** برمی‌گرده.

---

## 📖 بخش ۲: چرا Redis هم Broker است هم Result Backend؟

<div align='right' dir='rtl'>

<span dir='rtl'><span dir='ltr'>Redis</span> 16 دیتابیس داخلی دارد، از **DB 0** تا **DB 15**. این ۱۶ دیتابیس کاملاً از هم جدا هستن (مثل ۱۶ کشو با کلیدای مختلف). ما از دوتاشون استفاده می‌کنیم:</span>

</div>

<div align='center' dir='rtl'>

| دیتابیس | کاربرد | آدرس |
|---------|--------|-------|
|<span dir='ltr'> **DB 0** </span>|<span dir='rtl'> صف تسک‌ها (Broker) </span>|<span dir='ltr'> `redis://localhost:6379/0` </span>|
|<span dir='ltr'> **DB 1** </span>|<span dir='rtl'> نتیجه تسک‌ها (Result Backend) </span>|<span dir='ltr'> `redis://localhost:6379/1` </span>|

</div>

**چرا جدا؟**

<div align='right' dir='rtl'>

<span dir='rtl'>1. **تمیزی:** صف تسک‌ها با نتایج قاطی نمی‌شه.</span> <br>
<span dir='rtl'>2. **پاک‌سازی:** اگه خواستی نتایج قدیمی رو پاک کنی، دست به صف نمی‌زنی.</span> <br>
<span dir='rtl'>3. **امنیت:** اگه یه روزی بخوای به Worker دسترسی محدود بدی، می‌تونی فقط به DB 0 دسترسی بدی.</span> <br>

</div>

---

## 📖 بخش ۳: چرا Celery نیاز به این همه جزء دارد؟

خیلی‌ها می‌پرسن «چرا یه چیز ساده مثل صف، این‌قدر پیچیده شده؟» جواب ساده است:

<div align='center' dir='rtl'>

| جزء | چرا لازمه |
|-----|-----------|
|<span dir='ltr'> **Broker** </span>|<span dir='rtl'> اگه نباشه، تسک‌ها کجا ذخیره بشن؟ توی حافظه‌ی برنامه؟ که با یه کرش همه برن. Redis تضمین می‌کنه تسک‌ها تا اجرا نشدن، باقی بمونن. </span>|
|<span dir='rtl'> **Worker جداگانه** </span>|<span dir='rtl'> اگه توی همون پروسه‌ی جنگو اجرا بشه، هر تسکی CPU رو قفل می‌کنه و کاربرا کند می‌شن. Worker جدا یعنی موازی، بدون تأثیر روی پاسخ‌های HTTP. </span>|
|<span dir='ltr'> **Result Backend** </span>|<span dir='rtl'> اگه نباشه، چطور می‌فهمی تسک موفق شد یا نه؟ چطور خروجی یه تسک طولانی رو بعداً بخونی؟ </span>|
|<span dir='ltr'> **Serializer** </span>|<span dir='rtl'> Broker از شبکه استفاده می‌کنه. شبکه فقط بایت قبول می‌کنه. تسک باید به JSON تبدیل بشه و بره، بعد در Worker از JSON به پایتون برگرده. </span>|

</div>

هر چهار جزء، وظیفه‌ی مشخصی دارن و هیچ‌کدوم اضافه نیستن.

---

## 🧰 بخش ۴: پیش‌نیاز — Redis باید در حال اجرا باشد

قبل از هر چیز، مطمئن شو Redis در حال اجراست. ترمینال باز کن و بزن:

```bash
redis-cli ping
```

**چی باید ببینی؟**

```
PONG
```

**اگه خطا داد:**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`Could not connect to Redis at 127.0.0.1:6379: Connection refused`</span> ← Redis در حال اجرا نیست. طبق دستورهای درس ۲، Redis رو دوباره اجرا کن:</span> <br>
  <span dir='rtl' style='margin-right:32px;'>⁌ ویندوز (WSL): `sudo service redis-server start`</span> <br>
  <span dir='rtl' style='margin-right:32px;'>⁌ ویندوز (Memurai): از <span dir='ltr'>Start</span> ← <span dir='ltr'>Services</span>، سرویس Memurai رو Start کن</span> <br>
  <span dir='rtl' style='margin-right:32px;'>⁌ لینوکس: `sudo systemctl start redis-server`</span> <br>
  <span dir='rtl' style='margin-right:32px;'>⁌ مک: `brew services start redis`</span> <br>

</div>

**بدون Redis، هیچ‌کدوم از مراحل بعدی کار نمی‌کنه. پس این قدم رو جدی بگیر.**

---

## 🛠️ بخش ۵: ساخت پروژه، قدم به قدم

### قدم ۱: ساخت پوشه و محیط مجازی

```powershell
mkdir projects\03-async-welcome-email
cd projects\03-async-welcome-email
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | توضیح کامل |
|----|------------|
| <span dir='ltr'>`mkdir projects\03-async-welcome-email`</span> |<span dir='rtl'> <span dir='ltr'>`mkdir` = "make directory"</span>. پوشه‌ای برای پروژه ۰۳ می‌سازد. <span dir='ltr'>`projects\`</span> مسیر داخل ریپازیتوری است. </span>|
| <span dir='ltr'>`cd projects\03-async-welcome-email`</span> |<span dir='rtl'> <span dir='ltr'>`cd` = "change directory"</span>. وارد پوشه‌ی جدید می‌شود. </span>|
| <span dir='ltr'>`python -m venv .venv`</span> |<span dir='rtl'> یک **محیط مجازی** به نام <span dir='ltr'>`.venv`</span> می‌سازد. محیط مجازی یعنی پوشه‌ای جدا که پکیج‌های پایتون در اون نصب می‌شن، بدون اینکه با پایتون سیستم قاطی بشن. </span>|
| <span dir='ltr'>`.venv\Scripts\Activate.ps1`</span> |<span dir='rtl'> محیط مجازی را **فعال** می‌کند. از این لحظه، هر `pip install` توی <span dir='ltr'>`.venv`</span> نصب می‌شه، نه روی سیستم کلی. </span>|

</div>

**چی می‌بینی؟** ابتدای خط ترمینال عبارت <span dir='ltr'>`(.venv)`</span> ظاهر می‌شه. یعنی محیط مجازی فعال است.

**اگه خطای Execution Policy گرفتی:** توی PowerShell این را بزن:

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

بعد `Y` بزن و Enter. بعد دوباره `Activate.ps1` را اجرا کن.

---

### قدم ۲: نصب پکیج‌ها

**قبل از نصب، فایل `requirements.txt` را بساز** و این محتوا را داخلش بگذار:

```text
Django==5.0.6
celery==5.4.0
redis>=6.1.0
packaging==24.2
```

**تشریح خط به خط این فایل:**

<div align='center' dir='rtl'>

| خط | توضیح کامل |
|----|------------|
| <span dir='ltr'>`Django==5.0.6`</span> |<span dir='rtl'> فریم‌ورک وب جنگو، نسخه ۵.۰.۶. `==` یعنی **دقیقاً** این نسخه نصب شود. </span>|
| <span dir='ltr'>`celery==5.4.0`</span> |<span dir='rtl'> کتابخانه‌ی صف تسک Celery، نسخه ۵.۴.۰. </span>|
| <span dir='ltr'>`redis>=6.1.0`</span> |<span dir='rtl'> کلاینت رسمی Redis برای پایتون. <span dir='ltr'>`>=`</span> یعنی **حداقل** نسخه ۶.۱.۰. چرا حداقل؟ چون Celery (به‌طور دقیق‌تر، کتابخانه‌ی `kombu` که زیرمجموعه‌ی Celery است) از نسخه‌ی ۶.۱.۰ به بالا با Redis کار می‌کند. اگه نسخه‌ی قدیمی‌تر نصب بشه، خطای `VersionMismatch` می‌ده. </span>|
| <span dir='ltr'>`packaging==24.2`</span> |<span dir='rtl'> کتابخانه‌ی کوچکی که Celery برای مقایسه‌ی نسخه‌ها ازش استفاده می‌کند. بدون این، ممکنه Celery در بعضی محیط‌ها اصلاً بالا نیاد. </span>|

</div>

حالا نصب کن:

```powershell
pip install -r requirements.txt
```

**تشریح:**

<div align='center' dir='rtl'>

| بخش | توضیح |
|-----|-------|
| <span dir='ltr'>`pip`</span> |<span dir='rtl'> ابزار نصب پکیج‌های پایتون. </span>|
| <span dir='ltr'>`install`</span> |<span dir='rtl'> دستور «نصب کن». </span>|
| <span dir='ltr'>`-r`</span> |<span dir='rtl'> یعنی «از فایل بخوان» (read from file). </span>|
| <span dir='ltr'>`requirements.txt`</span> |<span dir='rtl'> اسم فایلی که لیست پکیج‌ها را داره. </span>|

</div>

**چی می‌بینی؟** پیام‌هایی مثل <span dir='ltr'>`Successfully installed Django-5.0.6 celery-5.4.0 ...`</span> در انتها. یعنی همه‌چیز نصب شد.

---

### قدم ۳: ساخت پروژه جنگو و اپ `accounts`

```powershell
django-admin startproject config .
python manage.py startapp accounts
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | توضیح کامل |
|----|------------|
| <span dir='ltr'>`django-admin startproject config .`</span> |<span dir='rtl'> یک **پروژه‌ی جنگو** به نام `config` می‌سازد. نقطه (`.`) در آخر یعنی «داخل همین پوشه بساز». اگه نقطه نبود، جنگو یک پوشه‌ی <span dir='ltr'>`config/config/`</span> تو در تو می‌ساخت. </span>|
| <span dir='ltr'>`python manage.py startapp accounts`</span> |<span dir='rtl'> یک **اپلیکیشن جنگو** به نام `accounts` می‌سازد. اپ یعنی بخشی از پروژه که منطق مشخصی داره (مثلاً ثبت‌نام، بلاگ، فروشگاه). </span>|

</div>

**ساختار نهایی پوشه:**

```
03-async-welcome-email/
├── .venv/
├── requirements.txt
├── manage.py
├── config/
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── accounts/
    ├── __init__.py
    ├── admin.py
    ├── apps.py
    ├── models.py
    ├── tests.py
    └── views.py
```

حالا باید چند فایل جدید هم بسازیم و چند فایل موجود رو تغییر بدیم. بریم سراغشون.

---

## 💻 بخش ۶: کد پروژه، خط به خط

### فایل ۱: `config/celery.py` (جدید)

این فایل رو در کنار `settings.py` بساز (یعنی داخل پوشه‌ی <span dir='ltr'>`config/`</span>):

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
تعریف **مغز Celery** برای این پروژه. هر پروژه‌ی جنگو که می‌خواد از Celery استفاده کنه، **باید** دقیقاً یک فایل `celery.py` داشته باشه.

**تشریح خط به خط (با جزئیات کامل):**

<div align='center' dir='rtl'>

| خط | توضیح کامل |
|----|------------|
| <span dir='ltr'>`import os`</span> |<span dir='rtl'> ماژول `os` را وارد می‌کنیم. `os` یعنی Operating System. کارش دسترسی به **متغیرهای محیطی سیستم‌عامل** است. ما فقط از تابع `os.environ.setdefault` استفاده می‌کنیم. </span>|
| <span dir='ltr'>`from celery import Celery`</span> |<span dir='rtl'> از پکیج `celery`، فقط کلاس `Celery` را وارد می‌کنیم. `from X import Y` یعنی «از پکیج X، چیز Y را بیاور». کلاس `Celery` قلب سیستم ماست. </span>|
| <span dir='ltr'>`os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")`</span> |<span dir='rtl'> **این خط حیاتی است.** به پایتون می‌گوییم: «اگر کسی از قبل نگفته فایل تنظیمات جنگو کدام است، از `config.settings` استفاده کن». چرا لازمه؟ چون Celery **قبل از** جنگو بالا می‌آد و باید بدونه تنظیمات جنگو کجاست. `setdefault` یعنی «اگر این کلید از قبل تنظیم شده، دست نزن. اگه نشده، این مقدار رو بذار». </span>|
| <span dir='ltr'>`app = Celery("config")`</span> |<span dir='rtl'> یک **نمونه** از کلاس Celery می‌سازیم و اسمش رو می‌گذاریم `app`. <span dir='ltr'>`"config"`</span> اسم اختیاری این نمونه است (معمولاً اسم پوشه‌ی پروژه‌ست). از این به بعد، هر جا Celery لازم باشه، از همین `app` استفاده می‌کنیم. </span>|
| <span dir='ltr'>`app.config_from_object("django.conf:settings", namespace="CELERY")`</span> |<span dir='rtl'> به Celery می‌گوییم: «تنظیماتت رو از فایل تنظیمات جنگو (`django.conf:settings`) بخون، ولی فقط اون‌هایی که با پیشوند <span dir='ltr'>`CELERY_`</span> شروع می‌شن». <span dir='ltr'>`namespace="CELERY"`</span> یعنی این فیلتر. مثلاً وقتی توی `settings.py` می‌نویسیم <span dir='ltr'>`CELERY_BROKER_URL = "..."`</span>، Celery اون رو می‌بینه. ولی اگه می‌نوشتیم <span dir='ltr'>`MY_CUSTOM_VAR = "..."`</span>، Celery نادیده می‌گیره. </span>|
| <span dir='ltr'>`app.autodiscover_tasks()`</span> |<span dir='rtl'> به Celery می‌گوییم: «خودت برو در همه‌ی اپ‌های نصب‌شده‌ی جنگو (مثل `accounts`)، دنبال فایل `tasks.py` بگرد و تسک‌های داخلش رو پیدا و ثبت کن». **بدون این خط**، Celery تسک‌ها رو نمی‌شناسه و Worker نمی‌تونه اجراشون کنه. </span>|
| <span dir='ltr'>`app.conf.broker_connection_retry_on_startup = True`</span> |<span dir='rtl'> این خط از هشدار `CPendingDeprecationWarning` که در Celery 5.4 دیدیم جلوگیری می‌کند. معنایش این است: «اگر Worker در شروع نتونست به Broker وصل بشه، به جای کرش کردن، تلاش مجدد کن». برای محیط production ضروری است. </span>|

</div>

---

### فایل ۲: `config/__init__.py` (تغییر فایل موجود)

این فایل رو باز کن. الان خالی یا فقط یه کامنت داره. کل محتواش رو با این جایگزین کن:

```python
from .celery import app as celery_app

__all__ = ("celery_app",)
```

**این فایل چه کار می‌کند؟**
باعث می‌شه Celery **به‌محض بالا آمدن جنگو** لود بشه. بدون این، Celery هیچ‌وقت به جنگو وصل نمی‌شه و تسک‌ها اجرا نمی‌شن.

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | توضیح کامل |
|----|------------|
| <span dir='ltr'>`from .celery import app as celery_app`</span> |<span dir='rtl'> از فایل `celery.py` (که در همین پوشه `config` ساختیم)، شیء `app` را وارد می‌کنیم و اسمش را **در همین‌جا** `celery_app` می‌گذاریم. <span dir='ltr'>`from .celery`</span> یعنی «از فایل `celery.py` در همین پوشه» (نقطه = همین پوشه). `as celery_app` یعنی «با این اسم جدید صدایش کن» (به‌جای `app` که خیلی کلیه). </span>|
| <span dir='ltr'>`__all__ = ("celery_app",)`</span> |<span dir='rtl'> یک **متغیر استاندارد پایتون** به اسم <span dir='ltr'>`__all__`</span> تعریف می‌کنیم. این متغیر می‌گوید: «وقتی کسی از این ماژول <span dir='ltr'>`import *`</span> کرد، فقط این اسم‌ها رو بیار». این خط تضمین می‌کنه که جنگو **در همان لحظه‌ی اول بالا آمدن**، این فایل رو اجرا کنه و در نتیجه Celery لود بشه. **بدون این خط، Celery هرگز لود نمی‌شه و Worker تسک‌ها رو پیدا نمی‌کنه.** </span>|

</div>

**چرا این فایل حیاتی است؟**
جنگو پوشه‌ی <span dir='ltr'>`config/`</span> رو به‌عنوان «پکیج تنظیمات» می‌شناسه. وقتی جنگو بالا می‌آد، **قبل از هر چیز** فایل <span dir='ltr'>`__init__.py`</span> این پوشه رو اجرا می‌کنه. ما از این فرصت استفاده می‌کنیم و Celery رو همین‌جا لود می‌کنیم. نتیجه: به محض اینکه جنگو بالا بیاد، Celery هم بالاست.

---

### فایل ۳: `config/settings.py` (تغییر فایل موجود)

این فایل رو باز کن. دو تغییر لازمه:

**تغییر اول:** در لیست `INSTALLED_APPS`، اپ `accounts` رو اضافه کن:

```python
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "accounts",   # ← این خط را اضافه کن
]
```

**تشریح:**

<div align='center' dir='rtl'>

| خط | توضیح کامل |
|----|------------|
| <span dir='ltr'>`"accounts",`</span> |<span dir='rtl'> اپ `accounts` رو به لیست اپ‌های نصب‌شده اضافه می‌کنیم. بدون این خط، جنگو اپ رو نمی‌شناسه، مدل‌هاش رو نمی‌سازه، و Celery فایل `tasks.py` داخلش رو پیدا نمی‌کنه. </span>|

</div>

**تغییر دوم:** در **انتهای** فایل `settings.py`، این خطوط رو اضافه کن:

```python
# ===== Celery Configuration =====
CELERY_BROKER_URL = "redis://localhost:6379/0"
CELERY_RESULT_BACKEND = "redis://localhost:6379/1"
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = "Asia/Tehran"
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True

# ===== Email Configuration (development) =====
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | توضیح کامل |
|----|------------|
| <span dir='ltr'>`CELERY_BROKER_URL = "redis://localhost:6379/0"`</span> |<span dir='rtl'> آدرس **Broker** (پیک). <span dir='ltr'>`redis://`</span> یعنی پروتکل اتصال (یعنی از Redis استفاده می‌کنیم). `localhost` یعنی Redis روی همین کامپیوتر اجراست. `6379` پورت پیش‌فرض Redis است. <span dir='ltr'>`/0`</span> یعنی **دیتابیس شماره ۰** از Redis. صف تسک‌ها این‌جا نگه‌داری می‌شه. </span>|
| <span dir='ltr'>`CELERY_RESULT_BACKEND = "redis://localhost:6379/1"`</span> |<span dir='rtl'> آدرس **Result Backend**. تقریباً مثل بالا، ولی <span dir='ltr'>`/1`</span> یعنی **دیتابیس شماره ۱**. نتیجه‌ی تسک‌ها این‌جا ذخیره می‌شه. **جدا از صف است** تا با هم قاطی نشن. </span>|
| <span dir='ltr'>`CELERY_ACCEPT_CONTENT = ["json"]`</span> |<span dir='rtl'> Celery فقط محتوای **JSON** رو قبول کنه. JSON یک فرمت متنی ساده و امن برای انتقال داده است. این خط از حمله‌های امنیتی (مثل pickle که در پایتون خطرناکه) جلوگیری می‌کنه. </span>|
| <span dir='ltr'>`CELERY_TASK_SERIALIZER = "json"`</span> |<span dir='rtl'> تسک‌ها (پیام‌هایی که به صف می‌رن) با فرمت JSON بسته‌بندی بشن. </span>|
| <span dir='ltr'>`CELERY_RESULT_SERIALIZER = "json"`</span> |<span dir='rtl'> نتایج تسک‌ها هم با فرمت JSON ذخیره بشن. </span>|
| <span dir='ltr'>`CELERY_TIMEZONE = "Asia/Tehran"`</span> |<span dir='rtl'> منطقه زمانی Celery. برای تسک‌های زمان‌بندی‌شده (که در درس ۷ می‌بینیم) مهم است. </span>|
| <span dir='ltr'>`CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True`</span> |<span dir='rtl'> اگه Worker در شروع نتونست به Broker وصل بشه، به جای کرش، تلاش مجدد کنه. </span>|
| <span dir='ltr'>`EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"`</span> |<span dir='rtl'> به جنگو می‌گوییم: «ایمیل‌ها رو به جای ارسال واقعی، **در کنسول (ترمینال) چاپ کن**». برای توسعه و تست عالی است. در production این خط رو با SMTP واقعی عوض می‌کنیم. </span>|

</div>

---

### فایل ۴: `accounts/tasks.py` (جدید)

این فایل رو داخل پوشه‌ی <span dir='ltr'>`accounts/`</span> بساز:

```python
from celery import shared_task
from django.core.mail import send_mail


@shared_task
def send_welcome_email(user_email: str) -> str:
    """Send a welcome email to a newly registered user."""
    subject = "Welcome to Our Platform!"
    message = f"Hi {user_email}, thanks for joining us!"
    from_email = "noreply@example.com"

    send_mail(
        subject=subject,
        message=message,
        from_email=from_email,
        recipient_list=[user_email],
        fail_silently=False,
    )

    return f"Welcome email sent to {user_email}"
```

**این فایل چه کار می‌کند؟**
تعریف **یک تسک Celery** به اسم `send_welcome_email`. این تابع، وقتی از صف برداشته بشه، یک ایمیل خوش‌آمدگویی می‌فرسته.

**تشریح خط به خط (با جزئیات کامل):**

<div align='center' dir='rtl'>

| خط | توضیح کامل |
|----|------------|
| <span dir='ltr'>`from celery import shared_task`</span> |<span dir='rtl'> `shared_task` یک **دکوراتور** است. دکوراتور یعنی «یک تابع دیگر را بگیر و رفتارش را تغییر بده». `shared_task` یک تابع معمولی پایتون رو به یک تسک Celery تبدیل می‌کنه. «shared» یعنی این تسک با هر نمونه‌ای از Celery (هر Worker) قابل استفاده است. </span>|
| <span dir='ltr'>`from django.core.mail import send_mail`</span> |<span dir='rtl'> تابع `send_mail` رو از جنگو وارد می‌کنیم. این تابع کار **ارسال ایمیل** رو انجام می‌ده. خودش تنظیمات SMTP یا console رو از `settings.py` می‌خونه. </span>|
| <span dir='ltr'>`@shared_task`</span> |<span dir='rtl'> **مهم‌ترین خط این فایل.** بالای تابع می‌نویسیم. این خط به Celery می‌گه: «تابع زیر، یک تسک است. اون رو ثبت کن و در صف قابل اجرا قرار بده». **بدون این دکوراتور**، `send_welcome_email` فقط یک تابع معمولی پایتونه و Celery نمی‌شناسدش. </span>|
| <span dir='ltr'>`def send_welcome_email(user_email: str) -> str:`</span> |<span dir='rtl'> تابع تسک رو تعریف می‌کنیم. `user_email: str` یعنی «ورودی یک رشته (آدرس ایمیل) است». <span dir='ltr'>`-> str`</span> یعنی «خروجی هم یک رشته است». </span>|
| <span dir='ltr'>`"""Send a welcome email..."""`</span> |<span dir='rtl'> **Docstring** — یک متن توضیحی داخل سه جفت کوتیشن. پایتون این رو **اجرا نمی‌کنه**، فقط برای خوندن انسانه. </span>|
| <span dir='ltr'>`subject = "Welcome to Our Platform!"`</span> |<span dir='rtl'> موضوع ایمیل رو توی متغیر `subject` می‌گذاریم. </span>|
| <span dir='ltr'>`message = f"Hi {user_email}, thanks for joining us!"`</span> |<span dir='rtl'> متن ایمیل. <span dir='ltr'>`f"..."`</span> یعنی **f-string** — یک رشته که می‌تونه متغیر داخلش داشته باشه. <span dir='ltr'>`{user_email}`</span> با مقدار واقعی متغیر جایگزین می‌شه. مثلاً اگه <span dir='ltr'>`user_email = "ali@example.com"`</span> باشه، نتیجه می‌شه: <span dir='ltr'>`"Hi ali@example.com, thanks for joining us!"`</span>. </span>|
| <span dir='ltr'>`from_email = "noreply@example.com"`</span> |<span dir='rtl'> آدرس فرستنده. در محیط تست، مهم نیست واقعی باشه. </span>|
| <span dir='ltr'>`send_mail(`</span> |<span dir='rtl'> شروع فراخوانی تابع `send_mail` جنگو. پرانتز باز می‌شه تا پارامترها رو بنویسیم. </span>|
| <span dir='ltr'>`subject=subject,`</span> |<span dir='rtl'> پارامتر موضوع. </span>|
| <span dir='ltr'>`message=message,`</span> |<span dir='rtl'> پارامتر متن ایمیل. </span>|
| <span dir='ltr'>`from_email=from_email,`</span> |<span dir='rtl'> پارامتر فرستنده. </span>|
| <span dir='ltr'>`recipient_list=[user_email],`</span> |<span dir='rtl'> لیست گیرندگان. چون فقط یک نفر است، توی یک لیست تک‌عضوی (<span dir='ltr'>`[user_email]`</span>) می‌گذاریم. </span>|
| <span dir='ltr'>`fail_silently=False,`</span> |<span dir='rtl'> **این خط مهم است.** `fail_silently=False` یعنی: «اگر ارسال ایمیل شکست خورد، خطا رو raise کن». چرا مهمه؟ چون Celery از این خطا **می‌فهمه** تسک شکست خورده و می‌تونه retry کنه (که در درس ۴ یاد می‌گیریم). اگه `True` بود، خطا بی‌صدا نادیده گرفته می‌شد و Celery فکر می‌کرد تسک موفق بوده. </span>|
| <span dir='ltr'>`)`</span> |<span dir='rtl'> پرانتز بسته. تموم پارامترها داده شد. </span>|
| <span dir='ltr'>`return f"Welcome email sent to {user_email}"`</span> |<span dir='rtl'> یک پیام موفقیت برمی‌گردونیم. Celery این نتیجه رو در **Result Backend** ذخیره می‌کنه تا بعداً بتونیم ببینیم. </span>|

</div>

---

### فایل ۵: `accounts/views.py` (تغییر فایل موجود)

این فایل رو باز کن و کل محتواش رو با این جایگزین کن:

```python
from django.shortcuts import render, redirect
from django.contrib.auth.models import User

from .tasks import send_welcome_email


def signup(request):
    if request.method == "POST":
        email = request.POST.get("email", "").strip()

        if not email:
            return render(request, "accounts/signup.html", {
                "error": "Email is required."
            })

        if User.objects.filter(username=email).exists():
            return render(request, "accounts/signup.html", {
                "error": "This email is already registered. Please use another one."
            })

        user = User.objects.create_user(
            username=email,
            email=email,
            password="temporary-password",
        )

        send_welcome_email.delay(user.email)

        return redirect("signup_success")

    return render(request, "accounts/signup.html")


def signup_success(request):
    return render(request, "accounts/success.html")
```

**این فایل چه کار می‌کند؟**
دو ویو (view) تعریف می‌کند: یکی برای ثبت‌نام، یکی برای صفحه‌ی موفقیت. ویو یعنی «تابعی که به یک درخواست HTTP پاسخ می‌ده».

**تشریح خط به خط (با جزئیات کامل):**

<div align='center' dir='rtl'>

| خط | توضیح کامل |
|----|------------|
| <span dir='ltr'>`from django.shortcuts import render, redirect`</span> |<span dir='rtl'> `render` برای **نمایش قالب HTML** (مثل `signup.html`) و `redirect` برای **انتقال به آدرس دیگر** (مثل صفحه‌ی موفقیت). هر دو از جنگو میان. </span>|
| <span dir='ltr'>`from django.contrib.auth.models import User`</span> |<span dir='rtl'> مدل `User` پیش‌فرض جنگو رو وارد می‌کنیم. `User` یه جدول دیتابیسه که اطلاعات کاربران رو نگه می‌داره. </span>|
| <span dir='ltr'>`from .tasks import send_welcome_email`</span> |<span dir='rtl'> تابع تسک رو از فایل `tasks.py` (که کنار همین فایل است) وارد می‌کنیم. نقطه (`.`) یعنی «همین پوشه». </span>|
| <span dir='ltr'>`def signup(request):`</span> |<span dir='rtl'> ویو `signup` رو تعریف می‌کنیم. `request` یک شیء است که اطلاعات درخواست HTTP رو در خودش داره (کاربر، URL، متد GET یا POST و...). </span>|
| <span dir='ltr'>`if request.method == "POST":`</span> |<span dir='rtl'> اگه کاربر **فرم رو submit کرده** (متد HTTP برابر POST است)، این بلوک اجرا بشه. اگه کاربر تازه صفحه رو باز کرده (GET)، این بلوک رد می‌شه. </span>|
| <span dir='ltr'>`email = request.POST.get("email", "").strip()`</span> |<span dir='rtl'> مقدار فیلد `email` رو از فرم می‌خونیم. <span dir='ltr'>`get("email", "")`</span> یعنی «مقدار `email` رو بده؛ اگه نبود، رشته‌ی خالی بده». <span dir='ltr'>`.strip()`</span> فاصله‌های اضافی اول و آخر رو حذف می‌کنه. مثلاً <span dir='ltr'>`"  ali@test.com  "`</span> تبدیل می‌شه به <span dir='ltr'>`"ali@test.com"`</span>. </span>|
| <span dir='ltr'>`if not email:`</span> |<span dir='rtl'> اگه ایمیل خالی بود (کاربر چیزی وارد نکرده)... </span>|
| <span dir='ltr'>`return render(request, "accounts/signup.html", {"error": "Email is required."})`</span> |<span dir='rtl'> ...دوباره فرم رو نمایش بده، ولی این بار با یک دیکشنری <span dir='ltr'>`{"error": "..."}`</span>. قالب `signup.html` این خطا رو نشون می‌ده. </span>|
| <span dir='ltr'>`if User.objects.filter(username=email).exists():`</span> |<span dir='rtl'> **چک تکراری بودن.** <span dir='ltr'>`User.objects.filter(username=email)`</span> همه‌ی کاربرانی رو که `username` برابر `email` دارن پیدا می‌کنه. <span dir='ltr'>`.exists()`</span> روی این نتیجه یک `True/False` برمی‌گردونه: `True` یعنی حداقل یکی پیدا شد. **چرا این چک لازمه؟** چون فیلد `username` در جنگو **یکتا** است؛ اگه دوباره بخوایم بسازیم، خطای `IntegrityError` می‌گیریم و کاربر یک صفحه‌ی 500 (Internal Server Error) می‌بینه، که تجربه‌ی خیلی بدیه. </span>|
| <span dir='ltr'>`return render(request, "accounts/signup.html", {"error": "..."})`</span> |<span dir='rtl'> اگه ایمیل تکراری بود، فرم رو با پیام خطا نشون بده. `return` یعنی بقیه‌ی کد اجرا نشه. </span>|
| <span dir='ltr'>`user = User.objects.create_user(`</span> |<span dir='rtl'> شروع ساخت کاربر جدید. `create_user` یک متد جنگوئه که رمز رو **هش** می‌کنه (به‌جای ذخیره‌ی خام، یک نسخه‌ی رمزشده ذخیره می‌کنه که امن است). </span>|
| <span dir='ltr'>`username=email,`</span> |<span dir='rtl'> نام کاربری رو برابر ایمیل می‌گذاریم. </span>|
| <span dir='ltr'>`email=email,`</span> |<span dir='rtl'> ایمیل رو برابر ایمیل می‌گذاریم. </span>|
| <span dir='ltr'>`password="temporary-password",`</span> |<span dir='rtl'> یک رمز موقت. در پروژه واقعی باید از کاربر گرفته بشه. برای پروژه‌ی آموزشی کافیه. </span>|
| <span dir='ltr'>`)`</span> |<span dir='rtl'> پرانتز بسته. کاربر ساخته شد و در دیتابیس ذخیره شد. </span>|
| <span dir='ltr'>`send_welcome_email.delay(user.email)`</span> |<span dir='rtl'> **مهم‌ترین خط این فایل.** <span dir='ltr'>`.delay()`</span> تسک `send_welcome_email` رو **به صف می‌فرستد** و **بلافاصله** برمی‌گردد. چطور؟ <span dir='ltr'>`.delay()`</span> یک پیام JSON می‌سازه، به <span dir='ltr'>Redis</span> (DB 0) هلش می‌ده، و **بدون منتظر ماندن** برمی‌گرده. Worker در پس‌زمینه این پیام رو برمی‌داره و اجرا می‌کنه. **ویو هرگز منتظر ارسال ایمیل نمی‌ماند.** </span>|
| <span dir='ltr'>`return redirect("signup_success")`</span> |<span dir='rtl'> کاربر بلافاصله به صفحه‌ی موفقیت منتقل می‌شود. `"signup_success"` نام URL است، نه آدرس. (در فایل `urls.py` این نام رو تعریف می‌کنیم.) </span>|
| <span dir='ltr'>`return render(request, "accounts/signup.html")`</span> |<span dir='rtl'> اگه درخواست GET بود (کاربر تازه صفحه رو باز کرده)، فرم خالی رو نمایش بده. </span>|
| <span dir='ltr'>`def signup_success(request):`</span> |<span dir='rtl'> ویو صفحه‌ی موفقیت. </span>|
| <span dir='ltr'>`return render(request, "accounts/success.html")`</span> |<span dir='rtl'> صفحه‌ی ساده‌ی موفقیت رو نمایش بده. </span>|

</div>

---

### فایل ۶: `accounts/urls.py` (جدید)

این فایل رو داخل پوشه‌ی <span dir='ltr'>`accounts/`</span> بساز:

```python
from django.urls import path
from . import views

urlpatterns = [
    path("signup/", views.signup, name="signup"),
    path("signup/success/", views.signup_success, name="signup_success"),
]
```

**این فایل چه کار می‌کند؟**
آدرس‌های URL اپ `accounts` رو به ویوها وصل می‌کند.

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | توضیح کامل |
|----|------------|
| <span dir='ltr'>`from django.urls import path`</span> |<span dir='rtl'> تابع `path` رو از جنگو وارد می‌کنیم. `path` یک آدرس URL رو به یک ویو وصل می‌کنه. </span>|
| <span dir='ltr'>`from . import views`</span> |<span dir='rtl'> ماژول `views` (همین پوشه) رو وارد می‌کنیم. از این به بعد می‌تونیم به `views.signup` و `views.signup_success` دسترسی داشته باشیم. </span>|
| <span dir='ltr'>`urlpatterns = [`</span> |<span dir='rtl'> یک لیست به اسم `urlpatterns` تعریف می‌کنیم. **اسمش مهم است.** جنگو دقیقاً دنبال لیستی با همین اسم می‌گرده. </span>|
| <span dir='ltr'>`path("signup/", views.signup, name="signup"),`</span> |<span dir='rtl'> آدرس <span dir='ltr'>`/accounts/signup/`</span> رو به ویو `signup` وصل کن. <span dir='ltr'>`name="signup"`</span> یعنی یک نام داخلی برای این URL. از این نام در <span dir='ltr'>`redirect("signup")`</span> استفاده می‌کنیم. </span>|
| <span dir='ltr'>`path("signup/success/", views.signup_success, name="signup_success"),`</span> |<span dir='rtl'> آدرس <span dir='ltr'>`/accounts/signup/success/`</span> رو به ویو `signup_success` وصل کن. <span dir='ltr'>`name="signup_success"`</span> نام داخلیه. </span>|
| <span dir='ltr'>`]`</span> |<span dir='rtl'> پرانتز لیست بسته. </span>|

</div>

---

### فایل ۷: `config/urls.py` (تغییر فایل موجود)

این فایل رو باز کن. محتواش رو با این جایگزین کن:

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),
]
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | توضیح کامل |
|----|------------|
| <span dir='ltr'>`from django.contrib import admin`</span> |<span dir='rtl'> پنل مدیریت جنگو رو وارد می‌کنیم. </span>|
| <span dir='ltr'>`from django.urls import path, include`</span> |<span dir='rtl'> `path` برای تعریف مسیر، `include` برای «وارد کردن» URLهای یک اپ دیگر. </span>|
| <span dir='ltr'>`path("admin/", admin.site.urls),`</span> |<span dir='rtl'> آدرس <span dir='ltr'>`/admin/`</span> رو به پنل مدیریت جنگو وصل کن. </span>|
| <span dir='ltr'>`path("accounts/", include("accounts.urls")),`</span> |<span dir='rtl'> **این خط مهم است.** هر آدرسی که با <span dir='ltr'>`accounts/`</span> شروع بشه، به فایل <span dir='ltr'>`accounts/urls.py`</span> هدایت بشه. نتیجه: آدرس‌هایی که در اپ تعریف کردیم، با پیشوند <span dir='ltr'>`/accounts/`</span> در دسترس‌اند. مثلاً <span dir='ltr'>`/accounts/signup/`</span>. </span>|

</div>

---

### فایل ۸: `templates/accounts/signup.html` (جدید)

اول باید پوشه‌ی <span dir='ltr'>`templates/accounts/`</span> رو بسازی. از ریشه‌ی پروژه:

```powershell
mkdir templates
mkdir templates\accounts
```

سپس فایل `templates/accounts/signup.html` رو بساز:

```html
<!DOCTYPE html>
<html>
<head><title>Sign Up</title></head>
<body>
  <h1>Create an Account</h1>

  {% if error %}
    <p style="color: red;">{{ error }}</p>
  {% endif %}

  <form method="post">
    {% csrf_token %}
    <label>Email: <input type="email" name="email" required></label>
    <button type="submit">Sign Up</button>
  </form>
</body>
</html>
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | توضیح کامل |
|----|------------|
| <span dir='ltr'>`<!DOCTYPE html>`</span> |<span dir='rtl'> به مرورگر می‌گه این یک فایل HTML5 است. </span>|
| <span dir='ltr'>`<html>`</span> |<span dir='rtl'> ریشه‌ی سند HTML. </span>|
| <span dir='ltr'>`<head><title>Sign Up</title></head>`</span> |<span dir='rtl'> بخش «سر» صفحه. <span dir='ltr'>`<title>`</span> متن تب مرورگر رو تعیین می‌کنه. </span>|
| <span dir='ltr'>`<body>`</span> |<span dir='rtl'> بخش «بدن» صفحه. هر چیزی که دیده می‌شه این‌جاست. </span>|
| <span dir='ltr'>`<h1>Create an Account</h1>`</span> |<span dir='rtl'> یک عنوان بزرگ (heading 1). </span>|
| <span dir='ltr'>`{% if error %}`</span> |<span dir='rtl'> **تگ قالب جنگو**. اگه متغیر `error` به قالب پاس داده شده باشه و مقدارش خالی نباشه، بلوک داخلش اجرا می‌شه. </span>|
| <span dir='ltr'>`<p style="color: red;">{{ error }}</p>`</span> |<span dir='rtl'> یک پاراگراف. <span dir='ltr'>`style="color: red;"`</span> متن رو قرمز می‌کنه. <span dir='ltr'>`{{ error }}`</span> مقدار متغیر `error` رو چاپ می‌کنه. </span>|
| <span dir='ltr'>`{% endif %}`</span> |<span dir='rtl'> پایان بلوک `if`. </span>|
| <span dir='ltr'>`<form method="post">`</span> |<span dir='rtl'> یک فرم که با متد POST ارسال می‌شه. </span>|
| <span dir='ltr'>`{% csrf_token %}`</span> |<span dir='rtl'> **توکن امنیتی CSRF**. بدون این، جنگو درخواست POST رو رد می‌کنه (برای جلوگیری از حملات CSRF). این تگ یک input مخفی می‌سازه که مقدارش رو جنگو تولید می‌کنه. </span>|
| <span dir='ltr'>`<label>Email: <input type="email" name="email" required></label>`</span> |<span dir='rtl'> یک فیلد ورودی از نوع `email`. <span dir='ltr'>`name="email"`</span> یعنی وقتی فرم ارسال شه، مقدارش با کلید `email` به ویو می‌رسه (که ویو با <span dir='ltr'>`request.POST.get("email")`</span> می‌خونش). `required` یعنی کاربر حتماً باید پرش کنه. </span>|
| <span dir='ltr'>`<button type="submit">Sign Up</button>`</span> |<span dir='rtl'> دکمه‌ی ارسال فرم. </span>|
| <span dir='ltr'>`</form>`</span> |<span dir='rtl'> پایان فرم. </span>|
| <span dir='ltr'>`</body>`</span> |<span dir='rtl'> پایان بدن. </span>|
| <span dir='ltr'>`</html>`</span> |<span dir='rtl'> پایان سند. </span>|

</div>

---

### فایل ۹: `templates/accounts/success.html` (جدید)

```html
<!DOCTYPE html>
<html>
<head><title>Success</title></head>
<body>
  <h1>Welcome!</h1>
  <p>Your account was created. Check your email shortly.</p>
</body>
</html>
```

**تشریح خط به خط:** این صفحه فقط یک پیام خوش‌آمدگویی ساده نشون می‌ده. ساختارش مثل `signup.html` است، ولی بدون فرم و بدون تگ‌های جنگو.

---

## 🚀 بخش ۷: اجرای پروژه

### قدم ۱: اجرای مایگریشن‌ها

```powershell
python manage.py migrate
```

**تشریح:**

<div align='center' dir='rtl'>

| بخش | توضیح |
|-----|-------|
| <span dir='ltr'>`python manage.py migrate`</span> |<span dir='rtl'> جنگو همه‌ی **مایگریشن‌ها** رو اجرا می‌کنه. مایگریشن یعنی «ساخت جدول‌های دیتابیس بر اساس مدل‌ها». این دستور جدول `User` و بقیه جدول‌های پیش‌فرض جنگو رو می‌سازه. </span>|

</div>

**چی می‌بینی؟** پیام‌هایی مثل <span dir='ltr'>`Applying auth.0001_initial... OK`</span> و در انتها <span dir='ltr'>`Applying ... OK`</span>. یعنی جدول‌ها ساخته شدن.

---

### قدم ۲: اجرای سرور جنگو (ترمینال ۱)

```powershell
python manage.py runserver
```

**چی می‌بینی؟**

```
Starting development server at http://127.0.0.1:8000/
Quit the server with CTRL-BREAK.
```

یعنی سرور روی آدرس <span dir='ltr'>`http://127.0.0.1:8000/`</span> بالا آمده و منتظر درخواست‌هاست.

**این ترمینال رو باز نگه دار.** بهش دست نزن.

---

### قدم ۳: اجرای Celery Worker (ترمینال ۲)

یک **ترمینال جدید** باز کن (در PowerShell: <span dir='ltr'>`Ctrl + Shift + N`</span>). توی ترمینال جدید:

```powershell
cd projects\03-async-welcome-email
.venv\Scripts\Activate.ps1
celery -A config worker --loglevel=info --pool=solo
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| بخش | توضیح کامل |
|-----|------------|
| <span dir='ltr'>`cd projects\03-async-welcome-email`</span> |<span dir='rtl'> ورود به پوشه‌ی پروژه. </span>|
| <span dir='ltr'>`.venv\Scripts\Activate.ps1`</span> |<span dir='rtl'> فعال‌سازی محیط مجازی. **ضروری است**، وگرنه `celery` رو پیدا نمی‌کنه. </span>|
| <span dir='ltr'>`celery`</span> |<span dir='rtl'> ابزار خط فرمان Celery. </span>|
| <span dir='ltr'>`-A config`</span> |<span dir='rtl'> <span dir='ltr'>`-A`</span> یعنی «app». به Celery می‌گه: «شیء `app` رو از ماژول `config` پیدا کن». یعنی فایل `config/celery.py` رو لود کن. </span>|
| <span dir='ltr'>`worker`</span> |<span dir='rtl'> زیردستور شروع Worker. یعنی «یک کارگر راه بنداز». </span>|
| <span dir='ltr'>`--loglevel=info`</span> |<span dir='rtl'> سطح لاگ رو `info` بگذار. یعنی همه پیام‌های مهم (دریافت، شروع، موفقیت، خطا) چاپ بشن. </span>|
| <span dir='ltr'>`--pool=solo`</span> |<span dir='rtl'> **فقط برای ویندوز.** توضیح در بخش بعدی. </span>|

</div>

**چی می‌بینی؟** بعد از چند ثانیه، لیستی از تسک‌های کشف‌شده:

```
[tasks]
  . accounts.tasks.send_welcome_email
```

**این خط یعنی چه؟** Celery همه اپ‌های نصب‌شده رو اسکن کرده، فایل `accounts/tasks.py` رو پیدا کرده، و `send_welcome_email` رو به‌عنوان تسک ثبت کرده. **یعنی همه‌چیز درست پیکربندی شده.**

---

### ⚠️ چرا <span dir='ltr'>`--pool=solo`</span> روی ویندوز؟

<div align='right' dir='rtl'>

<span dir='rtl'>Celery روی ویندوز یک **باگ شناخته‌شده** داره: pool پیش‌فرض `prefork` که چند پروسه‌ی موازی می‌سازه، روی ویندوز **تسک‌ها رو دریافت می‌کنه ولی هرگز اجرا نمی‌کنه**. یعنی توی لاگ Worker فقط می‌بینی:</span>

</div>

```
[INFO/MainProcess] Task accounts.tasks.send_welcome_email[...] received
```

و هیچ‌وقت `succeeded` یا متن ایمیل رو نمی‌بینی.

<div align='center' dir='rtl'>

| Pool | سیستم‌عامل | رفتار |
|------|-----------|--------|
|<span dir='rtl'> <span dir='ltr'>`prefork`</span> (پیش‌فرض) </span>|<span dir='rtl'> لینوکس / مک </span>|<span dir='rtl'> ✅ بی‌نقص </span>|
| <span dir='ltr'>`prefork`</span> |<span dir='rtl'> **ویندوز** </span>|<span dir='rtl'> ❌ تسک‌ها روی `received` گیر می‌کنن </span>|
| <span dir='ltr'>`solo`</span> |<span dir='rtl'> هر سیستم </span>|<span dir='rtl'> ✅ کار می‌کند (روی لینوکس کندتر) </span>|
| <span dir='ltr'>`solo`</span> |<span dir='rtl'> **ویندوز** </span>|<span dir='rtl'> ✅ **الزامی** </span>|

</div>

**پس روی ویندوز، همیشه <span dir='ltr'>`--pool=solo`</span> رو اضافه کن.**

**روی لینوکس و مک**، <span dir='ltr'>`--pool=solo`</span> هم کار می‌کنه ولی کندتره. اون‌جا از `prefork` (بدون سوییچ) استفاده کن.

---

## ✅ بخش ۸: تست کامل

### تست ۱: Worker درست بالا آمده

توی ترمینال Worker باید این خط رو ببینی:

```
. accounts.tasks.send_welcome_email
```

### تست ۲: ثبت‌نام با ایمیل جدید

<div align='right' dir='rtl'>

<span dir='rtl'>1. مرورگر باز کن و برو به: <span dir='ltr'>`http://127.0.0.1:8000/accounts/signup/`</span></span> <br>
<span dir='rtl'>2. یک ایمیل تازه وارد کن (مثلاً <span dir='ltr'>`test1@example.com`</span>).</span> <br>
<span dir='rtl'>3. **Sign Up** رو بزن.</span> <br>

</div>

**انتظار:** بلافاصله به <span dir='ltr'>`/accounts/signup/success/`</span> منتقل می‌شی. **بدون منتظر ماندن.**

### تست ۳: پیام‌های ترمینال Worker

برگرد به ترمینال Worker. باید به ترتیب ببینی:

```
[INFO/MainProcess] Task accounts.tasks.send_welcome_email[...] received
[WARNING/MainProcess] Content-Type: text/plain; charset="utf-8"
...
Subject: Welcome to Our Platform!
From: noreply@example.com
To: test1@example.com
...
Hi test1@example.com, thanks for joining us!
[INFO/MainProcess] Task accounts.tasks.send_welcome_email[...] succeeded in 2.10s:
'Welcome email sent to test1@example.com'
```

**سه نشانه‌ی موفقیت:**

<div align='right' dir='rtl'>

<span dir='rtl'>1. <span dir='ltr'>`received`</span> — Worker تسک را گرفت.</span> <br>
<span dir='rtl'>2. متن ایمیل — تسک واقعاً اجرا شد.</span> <br>
<span dir='rtl'>3. <span dir='ltr'>`succeeded in ...`</span> — تسک نتیجه برگرداند.</span> <br>

</div>

### تست ۴: ایمیل تکراری

همون ایمیل <span dir='ltr'>`test1@example.com`</span> رو دوباره وارد کن و **Sign Up** رو بزن.

**انتظار:** صفحه‌ی فرم با یک پیام قرمز برمی‌گرده:

> This email is already registered. Please use another one.

**بدون خطای 500. بدون کرش.** چک تکراری بودن کار می‌کنه.

---

## 🧪 بخش ۹: عیب‌یابی

### مشکل ۱: Worker فقط `received` نشون می‌ده و نه بیشتر

**پلتفرم:** ویندوز

**راه‌حل:** <span dir='ltr'>`--pool=solo`</span> رو اضافه کن.

### مشکل ۲: <span dir='ltr'>`celery: command not found`</span> یا <span dir='ltr'>`celery is not recognized`</span>

**علت:** محیط مجازی فعال نیست.

**راه‌حل:** <span dir='ltr'>`.venv\Scripts\Activate.ps1`</span> رو اجرا کن. بعد دوباره تلاش کن.

### مشکل ۳: <span dir='ltr'>`Could not connect to Redis`</span>

**علت:** Redis در حال اجرا نیست.

**راه‌حل:** طبق درس ۲، Redis رو اجرا کن.

### مشکل ۴: <span dir='ltr'>`kombu.exceptions.VersionMismatch: Redis transport requires redis-py versions 6.1.0 or later`</span>

**علت:** نسخه‌ی `redis` قدیمی است.

**راه‌حل:**

```powershell
python -m pip install --upgrade "redis>=6.1.0"
```

### مشکل ۵: <span dir='ltr'>`ModuleNotFoundError: No module named 'packaging'`</span>

**علت:** پکیج `packaging` نصب نیست.

**راه‌حل:**

```powershell
python -m pip install packaging
```

### مشکل ۶: <span dir='ltr'>`Task ... received`</span> ولی هیچ ایمیلی چاپ نمی‌شه (حتی با <span dir='ltr'>`--pool=solo`</span>)

**علت:** ممکنه Worker روی تسک گیر کرده باشه (مثلاً منتظر اتصال SMTP).

**راه‌حل:** Worker رو با `Ctrl+C` ببند. با <span dir='ltr'>`--loglevel=debug`</span> دوباره اجرا کن:

```powershell
celery -A config worker --loglevel=debug --pool=solo
```

لاگ کامل رو نگاه کن. معمولاً خطای مشخصی نشون می‌ده.

---

## 🧠 بخش ۱۰: جمع‌بندی و مفاهیم کلیدی

مهم‌ترین نکاتی که در این درس یاد گرفتیم (تکرار عمدی برای تثبیت):

<div align='right' dir='rtl'>

<span dir='rtl'>1. **Celery یک کتابخانه‌ی پایتونی است** که کارها رو به یه پروسه‌ی جداگانه می‌سپارد.</span> <br>
<span dir='rtl'>2. **چهار جزء اصلی:** Producer (ویو)، <span dir='ltr'>Broker</span> (Redis DB 0)، Worker (پروسه‌ی جدا)، <span dir='ltr'>Result Backend</span> (Redis DB 1).</span> <br>
<span dir='rtl'>3. **<span dir='ltr'>`.delay()`</span> تسک رو به صف می‌فرستد و فوراً برمی‌گردد.** ویو هرگز منتظر اجرا نمی‌ماند.</span> <br>
<span dir='rtl'>4. **<span dir='ltr'>Redis</span> 16 دیتابیس دارد.** ما از DB 0 برای صف و DB 1 برای نتایج استفاده می‌کنیم. جدایی برای تمیزی.</span> <br>
<span dir='rtl'>5. **<span dir='ltr'>`@shared_task`</span> یک تابع معمولی پایتون را به تسک Celery تبدیل می‌کند.**</span> <br>
<span dir='rtl'>6. **<span dir='ltr'>`__init__.py`</span> در پوشه‌ی <span dir='ltr'>`config/`</span> باید `celery_app` رو import کند**، وگرنه Celery هرگز لود نمی‌شه.</span> <br>
<span dir='rtl'>7. **<span dir='ltr'>`app.autodiscover_tasks()`</span> فایل‌های `tasks.py` را در همه اپ‌ها پیدا می‌کند.**</span> <br>
<span dir='rtl'>8. **روی ویندوز، <span dir='ltr'>`--pool=solo`</span> الزامی است.** بدون آن، تسک‌ها روی `received` گیر می‌کنند.</span> <br>
<span dir='rtl'>9. **<span dir='ltr'>`fail_silently=False`</span> در `send_mail`** باعث می‌شود Celery از خطا با خبر شود و بتواند retry کند.</span> <br>
<span dir='rtl'>10. **کاربر تکراری باید پیام دوستانه ببیند، نه خطای 500.** این چک در ویو، تفاوت بین «دموی ساده» و «آماده‌ی production» است.</span> <br>

</div>

---

## ⚠️ بخش ۱۱: نکته‌ی امنیتی برای production

این پروژه از مقادیر پیش‌فرض **توسعه** استفاده می‌کند. برای production واقعی، این‌ها باید تغییر کنند:

<div align='center' dir='rtl'>

| تنظیم |<span dir='rtl'> فعلی (dev) </span>|<span dir='rtl'> نیاز production </span>|
|-------|-----------|-----------------|
| <span dir='ltr'>`SECRET_KEY`</span> |<span dir='rtl'> پیش‌فرض جنگو </span>|<span dir='rtl'> یک راز تصادفی در <span dir='ltr'>`.env`</span> </span>|
| <span dir='ltr'>`DEBUG`</span> | <span dir='ltr'>`True`</span> | <span dir='ltr'>`False`</span> |
| <span dir='ltr'>`EMAIL_BACKEND`</span> | <span dir='ltr'>`console`</span> |<span dir='rtl'> SMTP واقعی (<span dir='ltr'>Gmail</span>، <span dir='ltr'>Mailgun</span>، …) </span>|
|<span dir='rtl'> احراز هویت Redis </span>|<span dir='rtl'> ندارد </span>|<span dir='rtl'> رمز + <span dir='ltr'>`bind 127.0.0.1`</span> </span>|
| <span dir='ltr'>`ALLOWED_HOSTS`</span> |<span dir='rtl'> پیش‌فرض </span>|<span dir='rtl'> دامنه‌ی واقعی </span>|

</div>

**چرا الان نادیده می‌گیریم؟** تمرکز این درس روی Celery و Redis است. تنظیمات امنیتی حواس را از مفهوم اصلی پرت می‌کند.

**کجا پوشش می‌دهیم؟** **درس ۲۸ تا ۳۲ (فصل دیپلوی)** — وقتی اپ روی سرور عمومی می‌رود و این موارد به ریسک واقعی تبدیل می‌شوند.

**از قبل محافظت شده:** فایل <span dir='ltr'>`.gitignore`</span> ریشه شامل <span dir='ltr'>`.env`</span> است، پس حتی اگر بعداً یکی ساختی، گیت هرگز کامیتش نمی‌کند.

---

## ⏭ بخش ۱۲: جلسه بعد

**درس ۴ — وضعیت تسک‌ها، نتایج و تلاش مجدد (Retry)**

فایل: `fa/04-task-states-and-errors/README.md`

در درس بعد:

<div align='right' dir='rtl'>

<span dir='rtl'>• وضعیت‌های تسک را از Result Backend می‌خوانیم (<span dir='ltr'>`PENDING`</span>، <span dir='ltr'>`STARTED`</span>، <span dir='ltr'>`RETRY`</span>، <span dir='ltr'>`SUCCESS`</span>، <span dir='ltr'>`FAILURE`</span>).</span> <br>
<span dir='rtl'>• یاد می‌گیریم چطور یک تسک شکست‌خورده را **خودکار** دوباره صف کنیم.</span> <br>
<span dir='rtl'>• با <span dir='ltr'>`autoretry_for`</span>، <span dir='ltr'>`retry_backoff`</span> و `max_retries` آشنا می‌شویم.</span> <br>
<span dir='rtl'>• یک پروژه‌ی واقعی می‌سازیم: **تولید گزارش PDF فروش** با نمایش وضعیت لحظه‌ای در مرورگر و retry خودکار در صورت خطا.</span> <br>

</div>

**قبل از جلسه بعد:** اگه تونستی، پروژه `projects/03-async-welcome-email` را یک بار دیگه از صفر بساز و کدهاش را **خودت تایپ کن** (کپی نکن). تکرار، مطالب را عمیق توی ذهنت جا می‌کند.
