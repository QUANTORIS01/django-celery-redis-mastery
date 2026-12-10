<div align='right' dir='rtl'>

[🇬🇧 English](/en/17-multichannel-notifications/README.md)

</div>

# درس ۱۷ — سیستم اعلان چندکاناله

## 🎯 هدف این درس

در پایان این درس:

<div align='right' dir='rtl'>

<span dir='rtl'>• می‌فهمی **سیستم اعلان چندکاناله** چیه و چرا هر پلتفرمی بهش نیاز داره.</span> <br>
<span dir='rtl'>• **هر خط از هر فایل** رو کامل، کلمه‌به‌کلمه، بدون جا انداختن، یاد می‌گیری.</span> <br>
<span dir='rtl'>• هر مفهوم Celery و Redis رو **همون‌جا** با مثال روزمره مرور می‌کنی.</span> <br>
<span dir='rtl'>• یاد می‌گیری چطور صف‌های اولویت‌دار، <span dir='ltr'>Fan-out</span>، <span dir='ltr'>Idempotency</span> و Retry رو در یک پروژه‌ی واقعی پیاده کنی.</span> <br>

</div>

---

## 🧠 بخش ۱: این پروژه چیه؟

### تصور کن...

تو یه **کلینیک تخصصی** داری. سه پزشک داری:

<div align='right' dir='rtl'>

<span dir='rtl'>• **دکتر مریم** (متخصص قلب) — همیشه پای سیستم نیست. اگه یه مریض وضعیت بحرانی پیدا کنه، باید **فوری** بهش خبر بدی.</span> <br>
<span dir='rtl'>• **دکتر علی** (پوست) — ترجیح می‌ده از **تلگرام** خبر بگیره (چون اون‌جا فعال‌تره).</span> <br>
<span dir='rtl'>• **دکتر سارا** (عمومی) — تازه‌کاره، فقط **نوتیفیکیشن داخل اپ** رو چک می‌کنه.</span> <br>

</div>

### مشکل چیه؟

**هر پزشک، سلیقه‌ی خودش رو داره.** دکتر مریم برای اورژانس SMS می‌خواد. دکتر علی برای اورژانس تلگرام. دکتر سارا برای همه‌چیز فقط In-App.

**راه‌حل چیه؟** سیستم باید **برای هر پزشک** و **برای هر نوع رویداد**، **کانال‌های مناسب** رو انتخاب کنه.

و چون هر کانال ممکنه کند یا شکست‌خورده باشه، **صف‌های اولویت‌دار** جدا داریم:

<div align='right' dir='rtl'>

<span dir='rtl'>• **اورژانس** ← صف `critical` (فوری‌ترین)</span> <br>
<span dir='rtl'>• **نتیجه آزمایش** ← صف `default` (معمولی)</span> <br>
<span dir='rtl'>• **نوبت جدید** ← صف `low` (کم‌اهمیت)</span> <br>

</div>

**مثل چی؟** مثل اورژانس بیمارستان: بیمار قلبی **هرگز** پشت بیمار سرماخوردگی نمی‌مونه. **دقیقاً همینه.**

### این پروژه در بازار کار چه استفاده‌ای داره؟

هر پلتفرمی که اعلان داره، این الگو رو داره:

<div align='right' dir='rtl'>

<span dir='rtl'>• **کلینیک / بیمارستان** — اعلان اورژانس، آزمایش، نوبت</span> <br>
<span dir='rtl'>• **LMS آموزش آنلاین** — اعلان تکلیف، افت تحصیلی، جلسه زنده</span> <br>
<span dir='rtl'>• **لجستیک** — اعلان سفارش جدید، شکایت، تأخیر</span> <br>
<span dir='rtl'>• **DevOps** — اعلان incident، خطای دیپلوی</span> <br>
<span dir='rtl'>• **SaaS** — اعلان تمدید، خطای پرداخت، هشدار مصرف</span> <br>

</div>

**این الگو استاندارد صنعته.** هر جا چند نوع رویداد با اولویت مختلف داریم، از همین استفاده می‌شه.

---

## 🧰 بخش ۲: پیش‌نیازها

<div align='right' dir='rtl'>

### <span dir='rtl'>۱. Python 3.10 یا بالاتر</span>

</div>

تو ترمینال بزن:

```powershell
python --version
```

**انتظار:** چیزی مثل `Python 3.14.0`. اگه نسخه پایین‌تر بود (مثلاً ۳.۸)، بعضی پکیج‌ها نصب نمی‌شن.

<div align='right' dir='rtl'>

### <span dir='rtl'>۲. Redis در حال اجرا</span>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>Redis یه برنامه‌ست که روی کامپیوتر تو اجرا می‌شه و داده‌های موقت رو نگه می‌داره. **برای این پروژه باید Redis روشن باشه.**</span>

</div>

**چک:**

```bash
memurai-cli ping
```

**انتظار:** `PONG`.

**اگه `PONG` نداد:**

```powershell
Start-Service Memurai
```

بعد دوباره `memurai-cli ping` بزن.

---

## 🛠️ بخش ۳: ساخت پروژه، قدم‌به‌قدم

### قدم ۱: ساخت پوشه و محیط مجازی

```powershell
cd projects
mkdir 17-multichannel-notifications
cd 17-multichannel-notifications
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**تشریح کلمه‌به‌کلمه:**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`cd projects`</span> = «برو داخل پوشه‌ی `projects`». <span dir='ltr'>`cd`</span> = <span dir='ltr'>Change Directory</span> = «تغییر پوشه».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`mkdir 17-multichannel-notifications`</span> = «یه پوشه‌ی جدید با این اسم بساز». <span dir='ltr'>`mkdir`</span> = <span dir='ltr'>Make Directory</span> = «پوشه بساز».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`cd 17-multichannel-notifications`</span> = «برو داخل پوشه‌ی جدید».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`python -m venv .venv`</span> = «یه محیط مجازی بساز». `python` = «پایتون»، <span dir='ltr'>`-m`</span> = «ماژول»، `venv` = «محیط مجازی»، <span dir='ltr'>`.venv`</span> = «اسم پوشه‌ی محیط مجازی». محیط مجازی = «یه جعبه‌ی جدا که پکیج‌ها توش نصب می‌شن، بدون اینکه با سیستم قاطی بشن».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`.venv\Scripts\Activate.ps1`</span> = «محیط مجازی رو فعال کن». از این لحظه، هر `pip install` توی <span dir='ltr'>`.venv`</span> نصب می‌شه.</span> <br>

</div>

### قدم ۲: ساخت پروژه و اپ

```powershell
django-admin startproject config .
python manage.py startapp notify
```

**تشریح:**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`django-admin startproject config .`</span> = «یه پروژه‌ی جنگو به اسم `config` توی همین پوشه بساز». نقطه (`.`) یعنی «همین‌جا». بدون نقطه، جنگو یه پوشه‌ی تو در تو می‌ساخت.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`python manage.py startapp notify`</span> = «یه اپ (بخش) جدید به اسم `notify` بساز». اپ یعنی «بخش مشخصی از پروژه» (مثل فروشگاه، بلاگ، اعلان).</span> <br>

</div>

### قدم ۳: ساخت پوشه‌های اضافی

```powershell
mkdir notify\templates\notify
mkdir notify\static\notify
mkdir notify\management
mkdir notify\management\commands
type nul > notify\management\__init__.py
type nul > notify\management\commands\__init__.py
```

**تشریح:**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`mkdir notify\templates\notify`</span> = «پوشه‌ی `templates/notify` داخل اپ `notify` بساز». اینجا قالب‌های HTML می‌رن.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`mkdir notify\static\notify`</span> = «پوشه‌ی `static/notify` داخل اپ `notify` بساز». اینجا فایل‌های CSS/JS می‌رن.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`mkdir notify\management`</span> = «پوشه‌ی `management` بساز». اینجا دستورات خط فرمان سفارشی می‌رن.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`mkdir notify\management\commands`</span> = «زیرپوشه‌ی `commands` بساز». هر فایل داخلش، یه دستور خط فرمانه.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`type nul > notify\management\__init__.py`</span> = «یه فایل خالی بساز». `type nul` = «محتوای خالی»، <span dir='ltr'>`>`</span> = «بنویس توی فایل». پایتون نیاز داره هر پوشه یه <span dir='ltr'>`__init__.py`</span> داشته باشه تا «پکیج» شناخته بشه.</span> <br>

</div>

---

## 💻 بخش ۴: کدها، **خط‌به‌خط، کلمه‌به‌کلمه**


### 🔹 فایل ۱: `requirements.txt` — لیست خرید

```text
Django==5.0.6
celery==5.4.0
redis>=6.1.0
packaging==24.2
```

**این فایل چیه؟** مثل **لیست خرید** supermarket. قبل از اینکه پروژه کار کنه، باید یه سری پکیج (کتابخونه) نصب بشن. این فایل می‌گه کدوم‌ها.

**خط‌به‌خط، کلمه‌به‌کلمه:**

**خط ۱: <span dir='ltr'>`Django==5.0.6`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`Django`</span> = اسم فریم‌ورک وب ما. فریم‌ورک = «یه جعبه‌ابزار که ابزارهای آماده برای ساخت سایت داره».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`==`</span> = «دقیقاً برابر». یعنی «این نسخه و نه هیچ نسخه‌ی دیگه».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`5.0.6`</span> = شماره نسخه. سه بخش: نسخه اصلی (۵)، نسخه فرعی (۰)، نسخه اصلاحی (۶).</span> <br>
<span dir='rtl'>• **کل خط یعنی:** «Django رو دقیقاً نسخه ۵.۰.۶ نصب کن».</span> <br>

</div>

**خط ۲: <span dir='ltr'>`celery==5.4.0`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`celery`</span> = اسم کتابخونه‌ی صف تسک. صف تسک = «سیستمی که کارها رو به پس‌زمینه می‌فرسته».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`==`</span> = «دقیقاً».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`5.4.0`</span> = شماره نسخه.</span> <br>
<span dir='rtl'>• **کل خط یعنی:** «Celery رو دقیقاً نسخه ۵.۴.۰ نصب کن».</span> <br>

</div>

**خط ۳: <span dir='ltr'>`redis>=6.1.0`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`redis`</span> = کلاینت Redis برای پایتون. کلاینت = «واسطی که پایتون از طریقش با Redis حرف می‌زنه».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`>=`</span> = «بزرگ‌تر یا مساوی». یعنی «این نسخه یا بالاتر».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`6.1.0`</span> = نسخه.</span> <br>
<span dir='rtl'>• **چرا <span dir='ltr'>`>=`</span> و نه <span dir='ltr'>`==`</span>؟** چون Celery (از طریق کتابخونه‌ی `kombu`) به Redis نسخه ۶.۱.۰ یا بالاتر نیاز داره. اگه نسخه قدیمی‌تر نصب بشه، Celery خطا می‌ده.</span> <br>
<span dir='rtl'>• **کل خط یعنی:** «کلاینت Redis رو نسخه ۶.۱.۰ یا بالاتر نصب کن».</span> <br>

</div>

**خط ۴: <span dir='ltr'>`packaging==24.2`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`packaging`</span> = یه کتابخونه‌ی کوچیک که Celery برای مقایسه‌ی نسخه‌ها استفاده می‌کنه.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`24.2`</span> = شماره نسخه.</span> <br>
<span dir='rtl'>• **کل خط یعنی:** «packaging رو دقیقاً ۲۴.۲ نصب کن».</span> <br>

</div>

**نصب:**

```powershell
pip install -r requirements.txt
```

**تشریح:**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`pip`</span> = «ابزار نصب پکیج‌های پایتون».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`install`</span> = «نصب کن».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`-r`</span> = «از فایل بخون» (read from file).</span> <br>
<span dir='rtl'>• <span dir='ltr'>`requirements.txt`</span> = اسم فایل.</span> <br>

</div>

---

### 🔹 فایل ۲: `config/celery.py` — مغز Celery

```python
import os
from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

app = Celery("config")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

app.conf.broker_connection_retry_on_startup = True
```

**این فایل چیه؟** **مغز Celery**. قبل از هر کاری، Celery باید بدونه تنظیماتش کجاست، تسک‌هاش کجان، چطور به Redis وصل بشه.

**خط‌به‌خط، کلمه‌به‌کلمه:**

**خط ۱: <span dir='ltr'>`import os`**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`import`</span> = «وارد کن».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`os`</span> = اسم یه ماژول (فایل کد آماده) توی پایتون. <span dir='ltr'>`os`</span> = Operating System = «سیستم‌عامل».</span> <br>
<span dir='rtl'>• **این خط چی کار می‌کنه؟** یه جعبه‌ابزار به اسم `os` رو وارد می‌کنه که باهاش بتونیم به **متغیرهای محیطی** سیستم‌عامل دسترسی داشته باشیم. <span dir='ltr'>`os.environ`</span> = «متغیرهای محیطی». متغیر محیطی = «یه یادداشت که همه‌ی برنامه‌ها می‌تونن بخوننش».</span> <br>
<span dir='rtl'>• **چرا اینجا؟** چون خط ۴ بهش نیاز داره.</span> <br>

</div>

**خط ۲: <span dir='ltr'>`from celery import Celery`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`from`</span> = «از».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`celery`</span> = اسم پکیج.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`import`</span> = «وارد کن».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`Celery`</span> = اسم یه **کلاس**. کلاس = «یه قالب یا نقشه که ازش نمونه می‌سازیم».</span> <br>
<span dir='rtl'>• **این خط چی کار می‌کنه؟** از پکیج `celery`، فقط کلاس `Celery` رو وارد می‌کنه.</span> <br>
<span dir='rtl'>• **مثال روزمره:** مثل اینکه از جعبه‌ابزار، فقط چکش رو برداری.</span> <br>

</div>

**خط ۳: خالی**

<div align='right' dir='rtl'>

<span dir='rtl'>• خط خالی. فقط برای خوانایی.</span> <br>

</div>

**خط ۴: <span dir='ltr'>`os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`os.environ`</span> = «متغیرهای محیطی سیستم‌عامل». یه دیکشنری (کشو) که کلید-مقدار نگه می‌داره.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`.setdefault(...)`</span> = «تنظیم کن، ولی اگه از قبل بود، دست نزن». <span dir='ltr'>`set`</span> = «بذار»، <span dir='ltr'>`default`</span> = «پیش‌فرض».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`"DJANGO_SETTINGS_MODULE"`</span> = اسم کلید. یعنی «ماژول تنظیمات جنگو».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`"config.settings"`</span> = مقدار. یعنی «فایل <span dir='ltr'>`config/settings.py`</span>».</span> <br>
<span dir='rtl'>• **چرا این خط حیاتیه؟** Celery **قبل از** Django بالا میاد. Django هنوز نیست که بهش بگه تنظیمات کجاست. ما از قبل بهش می‌گیم.</span> <br>
<span dir='rtl'>• **مثال روزمره:** مثل اینکه قبل از رفتن به مهمانی، آدرس رو به راننده بدی.</span> <br>
<span dir='rtl'>• **کل خط یعنی:** «اگه کسی از قبل نگفته فایل تنظیمات جنگو کجاست، از `config.settings` استفاده کن».</span> <br>

</div>

**خط ۵: خالی**

**خط ۶: <span dir='ltr'>`app = Celery("config")`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`app`</span> = اسم متغیری که می‌خوایم بسازیم. <span dir='ltr'>`app`</span> = Application = «برنامه».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`=`</span> = «برابر بذار».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`Celery("config")`</span> = «از کلاس `Celery` یه نمونه بساز، اسمش رو <span dir='ltr'>`"config"`</span> بذار».</span> <br>
<span dir='rtl'>• **کل خط یعنی:** «یه نمونه از Celery بساز، اسمش رو بذار `app`».</span> <br>

</div>

**خط ۷: <span dir='ltr'>`app.config_from_object("django.conf:settings", namespace="CELERY")`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`app.config_from_object(...)`</span> = «تنظیماتت رو از این منبع بخون». `config` = «تنظیمات»، `from_object` = «از شیء».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`"django.conf:settings"`</span> = «از فایل `settings.py` جنگو». `django.conf` = پکیج تنظیمات جنگو، `:` = «جداکننده»، `settings` = فایل تنظیمات.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`namespace="CELERY"`</span> = «فقط کلیدهایی که با <span dir='ltr'>`CELERY_`</span> شروع می‌شن». `namespace` = «فضای نام» = «پیشوند».</span> <br>
<span dir='rtl'>• **چرا فقط <span dir='ltr'>`CELERY_`</span>؟** چون توی `settings.py` کلی تنظیمات دیگه هست (<span dir='ltr'>`SECRET_KEY`</span>، <span dir='ltr'>`DEBUG`</span>، <span dir='ltr'>`DATABASES`</span>). ما نمی‌خوایم Celery همه‌شون رو بخونه.</span> <br>
<span dir='rtl'>• **مثال روزمره:** مثل کارمندی که فقط نامه‌های با مهر خاص رو باز می‌کنه.</span> <br>

</div>

**خط ۸: <span dir='ltr'>`app.autodiscover_tasks()`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`app.autodiscover_tasks()`</span> = «خودت برو تسک‌ها رو پیدا کن». `auto` = «خودکار»، `discover` = «کشف کن»، `tasks` = «تسک‌ها».</span> <br>
<span dir='rtl'>• **چی کار می‌کنه؟** Celery می‌ره توی همه‌ی اپ‌های نصب‌شده (<span dir='ltr'>`notify`</span>، <span dir='ltr'>`admin`</span>، <span dir='ltr'>`auth`</span>)، دنبال فایل `tasks.py` می‌گرده، تسک‌هاش رو ثبت می‌کنه.</span> <br>
<span dir='rtl'>• **بدون این خط:** Celery تسک‌ها رو نمی‌شناسه. Worker نمی‌تونه اجراشون کنه.</span> <br>
<span dir='rtl'>• **مثال روزمره:** مثل اینکه به یه کتابدار بگی «برو توی همه قفسه‌ها دنبال کتاب‌های با جلد قرمز بگرد».</span> <br>

</div>

</div>

**خط ۹: خالی**

**خط ۱۰: <span dir='ltr'>`app.conf.broker_connection_retry_on_startup = True`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`app.conf`</span> = «تنظیمات Celery».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`broker_connection_retry_on_startup`</span> = «تلاش مجدد برای اتصال به Broker هنگام شروع». `broker` = «صف»، `connection` = «اتصال»، `retry` = «تلاش مجدد»، `on_startup` = «هنگام شروع».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`= True`</span> = «فعال کن».</span> <br>
<span dir='rtl'>• **چی کار می‌کنه؟** اگه Worker در شروع نتونست به Redis وصل بشه، به جای کرش کردن، دوباره تلاش می‌کنه.</span> <br>
<span dir='rtl'>• **چرا مهمه؟** توی production، شبکه ممکنه لحظه‌ای قطع باشه. این خط از کرش جلوگیری می‌کنه.</span> <br>

</div>

<div align='right' dir='rtl'>

> 🔍 **مرور مفهوم: Broker (به زبان ساده)**
>
> <span dir='rtl'>**Broker** = «صف». جایی که تسک‌ها **منتظر اجرا** می‌مونن.</span> <br>
>
> **مثال روزمره:** صندوق پستی. نامه‌ها توش می‌مونن تا پستچی بیاد.
>
> توی این پروژه: **Redis دیتابیس ۰** = Broker. یعنی تسک‌ها توی یه بخش از Redis می‌مونن تا Worker بیاد.

</div>

---

### 🔹 فایل ۳: `config/__init__.py` — کلید روشن کردن Celery

```python
from .celery import app as celery_app

__all__ = ("celery_app",)
```

**این فایل چیه؟** **تضمین می‌کنه Celery به‌محض بالا اومدن Django لود بشه.**

**خط‌به‌خط، کلمه‌به‌کلمه:**

**خط ۱: <span dir='ltr'>`from .celery import app as celery_app`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`from .celery`</span> = «از فایل `celery.py` که توی همین پوشه‌ست». نقطه (`.`) = «همین پوشه».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`import app`</span> = «شیء `app` رو وارد کن».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`as celery_app`</span> = «با اسم جدید `celery_app` صداش کن». `as` = «به‌عنوان».</span> <br>
<span dir='rtl'>• **چرا اسم عوض می‌کنیم؟** چون `app` خیلی کلیه. `celery_app` واضح‌تره.</span> <br>
<span dir='rtl'>• **کل خط یعنی:** «از فایل `celery.py` همین پوشه، شیء `app` رو بیار، اسمش رو بذار `celery_app`».</span> <br>

</div>

**خط ۲: خالی**

**خط ۳: <span dir='ltr'>`__all__ = ("celery_app",)`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`__all__`</span> = «همه». یه متغیر استاندارد پایتونه (دو تا زیرخط قبل و بعدش).</span> <br>
<span dir='rtl'>• <span dir='ltr'>`= (...)`</span> = «برابر یه تاپل».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`("celery_app",)`</span> = یه تاپل با یه عضو.</span> <br>
<span dir='rtl'>• **چی کار می‌کنه؟** می‌گه «وقتی کسی از این ماژول <span dir='ltr'>`import *`</span> کرد، فقط `celery_app` رو بیار».</span> <br>
<span dir='rtl'>• **چرا این خط حیاتیه؟** Django وقتی بالا میاد، **قبل از هر چیز** فایل <span dir='ltr'>`__init__.py`</span> رو توی همه‌ی پوشه‌های مهم اجرا می‌کنه. این خط تضمین می‌کنه Django این فایل رو واقعاً اجرا کنه و Celery لود بشه.</span> <br>
<span dir='rtl'>• **بدون این خط:** Celery هرگز لود نمی‌شه و Worker تسک‌ها رو پیدا نمی‌کنه.</span> <br>

</div>

**مثال روزمره:** مثل اینکه موقع روشن کردن یه ساختمون، قبل از هر چیز، کلید برق اصلی رو بزنی.

---

### 🔹 فایل ۴: `config/settings.py` — تنظیمات

**این فایل چیه؟** تنظیمات کل پروژه. Django و Celery از اینجا می‌خونن.

**تغییر ۱: اضافه کردن اپ `notify` به `INSTALLED_APPS`**

قبل:
```python
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
]
```

بعد:
```python
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "notify",   # ← این خط
]
```

**تشریح:**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`INSTALLED_APPS`</span> = «اپ‌های نصب‌شده». لیستی از همه‌ی اپ‌هایی که Django باید بشناسه.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`"django.contrib.admin"`</span> = «اپ پنل مدیریت». `contrib` = «کمک‌کننده» (پکیج‌های رسمی Django).</span> <br>
<span dir='rtl'>• <span dir='ltr'>`"django.contrib.auth"`</span> = «اپ احراز هویت» (کاربر، لاگین، پسورد).</span> <br>
<span dir='rtl'>• <span dir='ltr'>`"django.contrib.contenttypes"`</span> = «اپ نوع محتوا» (پایه‌ی مدل‌ها).</span> <br>
<span dir='rtl'>• <span dir='ltr'>`"django.contrib.sessions"`</span> = «اپ نشست‌ها» (session).</span> <br>
<span dir='rtl'>• <span dir='ltr'>`"django.contrib.messages"`</span> = «اپ پیام‌ها» (پیام‌های flash).</span> <br>
<span dir='rtl'>• <span dir='ltr'>`"django.contrib.staticfiles"`</span> = «اپ فایل‌های static» (CSS، JS، عکس).</span> <br>
<span dir='rtl'>• <span dir='ltr'>`"notify",`</span> = **«اپ خودمون».** بدون این خط، Django اپ ما رو نمی‌شناسه، مدل‌ها ساخته نمی‌شن، Celery فایل `tasks.py` داخلش رو پیدا نمی‌کنه.</span> <br>

</div>

**تغییر ۲: اضافه کردن تنظیمات Celery به انتهای فایل**

```python
from kombu import Queue

# ===== Celery Base =====
CELERY_BROKER_URL = "redis://localhost:6379/0"
CELERY_RESULT_BACKEND = "redis://localhost:6379/1"
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = "Asia/Tehran"
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True

# ===== Priority Queues =====
CELERY_TASK_QUEUES = (
    Queue("critical"),
    Queue("default"),
    Queue("low"),
)
CELERY_TASK_DEFAULT_QUEUE = "default"

# ===== Reliability =====
CELERY_WORKER_PREFETCH_MULTIPLIER = 1
CELERY_TASK_TRACK_STARTED = True
CELERY_RESULT_EXPIRES = 3600

# ===== Email =====
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
```

**تشریح **خط‌به‌خط، کلمه‌به‌کلمه:**

**خط ۱: <span dir='ltr'>`from kombu import Queue`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`from`</span> = «از».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`kombu`</span> = اسم یه پکیج. `kombu` یه کتابخونه‌ی زیرمجموعه‌ی Celery‌ه که صف‌ها رو مدیریت می‌کنه.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`import Queue`</span> = «کلاس `Queue` رو وارد کن». `Queue` = «صف».</span> <br>
<span dir='rtl'>• **کل خط یعنی:** «کلاس `Queue` رو از پکیج `kombu` بیار».</span> <br>

</div>

**خط ۲: خالی**

**خط ۳: <span dir='ltr'>`# ===== Celery Base =====`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`#`</span> = «کامنت». پایتون هر چیزی بعد از `#` رو نادیده می‌گیره.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`===== Celery Base =====`</span> = یه عنوان برای خوانایی.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`Celery Base`</span> = «پایه‌ی Celery».</span> <br>

</div>

**خط ۴: <span dir='ltr'>`CELERY_BROKER_URL = "redis://localhost:6379/0"`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`CELERY_BROKER_URL`</span> = اسم تنظیم. <span dir='ltr'>`CELERY_`</span> = پیشوند (که Celery می‌شناسه)، `BROKER_URL` = «آدرس Broker».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`=` = «برابر بذار».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`"redis://localhost:6379/0"`</span> = آدرس.</span> <br>
  <span dir='rtl' style='margin-right:32px;'>⁌ <span dir='ltr'>`redis://`</span> = پروتکل (یعنی از Redis استفاده می‌کنیم). پروتکل = «زبان مشترک برای حرف زدن».</span> <br>
  <span dir='rtl' style='margin-right:32px;'>⁌ <span dir='ltr'>`localhost`</span> = «همین کامپیوتر».</span> <br>
  <span dir='rtl' style='margin-right:32px;'>⁌ <span dir='ltr'>`6379`</span> = پورت. پورت = «شماره درِ خونه» که برنامه‌ها روش گوش می‌دن.</span> <br>
  <span dir='rtl' style='margin-right:32px;'>⁌ <span dir='ltr'>`/0`</span> = دیتابیس شماره ۰.</span> <br>
<span dir='rtl'>• **کل خط یعنی:** «آدرس <span dir='ltr'>Broker</span>: <span dir='ltr'>Redis</span> روی همین کامپیوتر، پورت ۶۳۷۹، دیتابیس ۰».</span> <br>

</div>

**خط ۵: <span dir='ltr'>`CELERY_RESULT_BACKEND = "redis://localhost:6379/1"`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`CELERY_RESULT_BACKEND`</span> = «آدرس محل ذخیره‌ی نتیجه‌ها». `RESULT` = «نتیجه»، `BACKEND` = «بک‌اند» (بخش پشتیبان).</span> <br>
<span dir='rtl'>• <span dir='ltr'>`"redis://localhost:6379/1"`</span> = مثل بالا، ولی <span dir='ltr'>`/1`</span> = دیتابیس شماره ۱.</span> <br>
<span dir='rtl'>• **چرا دیتابیس جدا؟** اگه صف و نتیجه توی یه دیتابیس باشن، پاک کردن یکی، همه رو پاک می‌کنه. **جدایی = نظم.**</span> <br>

</div>

<div align='right' dir='rtl'>

> 🔍 **مرور مفهوم: Result Backend (به زبان ساده)**
>
> <span dir='rtl'>**Result Backend** = «محل ذخیره‌ی نتیجه». وقتی تسک اجرا می‌شه، نتیجه‌ش (موفق/ناموفق + خروجی) این‌جا ذخیره می‌شه.</span> <br>
>
> **مثال روزمره:** دفتر یادداشتی که پستچی می‌نویسه «نامه تحویل داده شد».
>
> توی این پروژه: **Redis دیتابیس ۱** = Result Backend.

</div>

**خط ۶: <span dir='ltr'>`CELERY_ACCEPT_CONTENT = ["json"]`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`CELERY_ACCEPT_CONTENT`</span> = «محتوای قابل قبول». `ACCEPT` = «قبول کن»، `CONTENT` = «محتوا».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`= ["json"]`</span> = «فقط JSON». <span dir='ltr'>`[...]`</span> = «لیست»، <span dir='ltr'>`"json"`</span> = اسم فرمت.</span> <br>
<span dir='rtl'>• **چی کار می‌کنه؟** Celery فقط داده‌هایی رو قبول می‌کنه که به فرمت JSON باشن.</span> <br>
<span dir='rtl'>• **چرا؟** JSON یه فرمت متنی ساده و امنه. برخلاف `pickle` که می‌تونه کد مخرب اجرا کنه.</span> <br>

</div>

**خط ۷: <span dir='ltr'>`CELERY_TASK_SERIALIZER = "json"`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`CELERY_TASK_SERIALIZER`</span> = «سریالایزر تسک». `SERIALIZER` = «تبدیل‌کننده به فرمت قابل انتقال».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`= "json"`</span> = «با JSON».</span> <br>
<span dir='rtl'>• **چی کار می‌کنه؟** تسک‌ها (پیام‌هایی که به صف می‌رن) با فرمت JSON بسته‌بندی می‌شن.</span> <br>
<span dir='rtl'>• **مثال:** مثل اینکه نامه رو توی پاکت بذاری.</span> <br>

</div>

**خط ۸: <span dir='ltr'>`CELERY_RESULT_SERIALIZER = "json"`</span>**

<p dir='rtl'>
• مثل بالا، برای نتایج.
</p>

**خط ۹: <span dir='ltr'>`CELERY_TIMEZONE = "Asia/Tehran"`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`CELERY_TIMEZONE`</span> = «منطقه‌ی زمانی Celery». <span dir='ltr'>`TIMEZONE`</span> = «منطقه‌ی زمانی».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`= "Asia/Tehran"`</span> = «تهران».</span> <br>
<span dir='rtl'>• **چی کار می‌کنه؟** برای تسک‌های زمان‌بندی‌شده (که در درس‌های قبل دیدیم)، Celery باید بدونه «ساعت ۲» یعنی چه ساعتی.</span> <br>

</div>

**خط ۱۰: <span dir='ltr'>`CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• مثل خط ۱۰ فایل `celery.py`. «اگه در شروع به Broker وصل نشد، دوباره تلاش کن».</span> <br>

</div>

**خط ۱۱: خالی**

**خط ۱۲: <span dir='ltr'>`# ===== Priority Queues =====`</span>**

<p dir='rtl'>
• کامنت.
</p>

**خط ۱۳: <span dir='ltr'>`CELERY_TASK_QUEUES = (`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`CELERY_TASK_QUEUES`</span> = «لیست صف‌ها».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`= (`</span> = «برابر یه تاپل».</span> <br>
<span dir='rtl'>• **چی کار می‌کنه؟** صف‌ها رو تعریف می‌کنه.</span> <br>

</div>

**خط ۱۴: <span dir='ltr'>`Queue("critical"),`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`Queue("critical")`</span> = «یه صف به اسم `critical` بساز». `critical` = «بحرانی/فوری».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`,`</span> = «جداکننده در تاپل».</span> <br>

</div>

**خط ۱۵: <span dir='ltr'>`Queue("default"),`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «صف `default` (پیش‌فرض/معمولی)».</span> <br>

</div>

**خط ۱۶: <span dir='ltr'>`Queue("low"),`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «صف `low` (کم‌اهمیت)».</span> <br>

</div>

**خط ۱۷: <span dir='ltr'>`)`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «بستن تاپل».</span> <br>

</div>

**خط ۱۸: <span dir='ltr'>`CELERY_TASK_DEFAULT_QUEUE = "default"`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`CELERY_TASK_DEFAULT_QUEUE`</span> = «صف پیش‌فرض».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`= "default"`</span> = «به `default` بفرست».</span> <br>
<span dir='rtl'>• **چی کار می‌کنه؟** اگه تسکی صف مشخص نکرد، به `default` می‌ره.</span> <br>

</div>

<div align='right' dir='rtl'>

> 🔍 **مرور مفهوم: صف اولویت‌دار (Priority Queue) — به زبان ساده**
>
> **صف اولویت‌دار** = «چند صف جدا که هر کدوم اولویت خودش رو داره». مثل اورژانس بیمارستان:<br>
> <span dir='rtl'>• بیمار قلبی ← صف `critical`</span> <br>
> <span dir='rtl'>• بیمار سرماخوردگی ← صف `low`</span> <br>
>
> **بیمار قلبی هرگز پشت سرماخوردگی گیر نمی‌کنه.**
>
> توی این پروژه: سه صف جدا (<span dir='ltr'>`critical`</span>، <span dir='ltr'>`default`</span>، <span dir='ltr'>`low`</span>). هر کدوم، Worker مخصوص خودش رو داره.

</div>

**خط ۱۹: خالی**

**خط ۲۰: <span dir='ltr'>`# ===== Reliability =====`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• کامنت. `Reliability` = «قابلیت اطمینان».</span> <br>

</div>

**خط ۲۱: <span dir='ltr'>`CELERY_WORKER_PREFETCH_MULTIPLIER = 1`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`CELERY_WORKER_PREFETCH_MULTIPLIER`</span> = «ضریب پیش‌واکشی Worker». <span dir='ltr'>`WORKER`</span> = «کارگر»، <span dir='ltr'>`PREFETCH`</span> = «پیش‌واکشی»، <span dir='ltr'>`MULTIPLIER`</span> = «ضریب».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`= 1`</span> = «۱».</span> <br>
<span dir='rtl'>• **چی کار می‌کنه؟** هر Worker فقط **یه تسک در لحظه** برمی‌داره.</span> <br>
<span dir='rtl'>• **چرا؟** به‌طور پیش‌فرض، Worker چند تسک رو پیش‌واکشی می‌کنه تا سریع‌تر باشه. ولی اگه Worker کرش کنه، اون تسک‌ها **گم می‌شن**. با `1`، فقط یه تسک در خطر گم شدنه.</span> <br>

</div>

<div align='right' dir='rtl'>

> 🔍 **مرور مفهوم: Prefetch (پیش‌واکشی) — به زبان ساده**
>
> <span dir='rtl'>**Prefetch** = «پیش‌واکشی». یعنی Worker چند تسک رو از قبل برمی‌داره تا اگه یکی تموم شد، سریع سراغ بعدی بره.</span> <br>
>
> **مشکل:** اگه Worker کرش کنه، همه‌ی تسک‌های پیش‌واکشی‌شده گم می‌شن.
>
> **راه‌حل:** `PREFETCH_MULTIPLIER = 1` = «هر بار فقط یکی بردار». پایدارتر.

</div>

**خط ۲۲: <span dir='ltr'>`CELERY_TASK_TRACK_STARTED = True`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`CELERY_TASK_TRACK_STARTED`</span> = «رهگیری شروع تسک». `TRACK` = «رهگیری»، `STARTED` = «شروع‌شده».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`= True`</span> = «فعال».</span> <br>
<span dir='rtl'>• **چی کار می‌کنه؟** وضعیت `STARTED` (در حال اجرا) رو هم ثبت می‌کنه.</span> <br>
<span dir='rtl'>• **چرا؟** بدون این، فقط `PENDING` و <span dir='ltr'>`SUCCESS`</span>/<span dir='ltr'>`FAILURE`</span> دیده می‌شه. کاربر نمی‌فهمه تسک در حال اجراست.</span> <br>

</div>

**خط ۲۳: <span dir='ltr'>`CELERY_RESULT_EXPIRES = 3600`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`CELERY_RESULT_EXPIRES`</span> = «انقضای نتیجه». `EXPIRES` = «منقضی می‌شه».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`= 3600`</span> = «۳۶۰۰ ثانیه = ۱ ساعت».</span> <br>
<span dir='rtl'>• **چی کار می‌کنه؟** نتایج بعد از ۱ ساعت پاک می‌شن.</span> <br>

</div>

<div align='right' dir='rtl'>

> 🔍 **مرور مفهوم: <span dir='ltr'>TTL</span> (Time To Live) — به زبان ساده**
>
> <span dir='rtl'>**TTL** = «چقدر زنده بمونه». مثل شیر یخچال که روش نوشته «تا ۳ روز مصرف کن». بعد از ۳ روز، خرابه، دورش می‌ندازی.</span> <br>
>
> توی <span dir='ltr'>Redis</span>، <span dir='ltr'>TTL</span> = «این کلید چند ثانیه زنده بمونه، بعد خودکار پاک بشه».
>
> توی این پروژه: <span dir='ltr'>`CELERY_RESULT_EXPIRES = 3600`</span> = «نتیجه‌ی تسک‌ها بعد از ۱ ساعت پاک بشن». **چرا؟** Redis نمی‌تونه بی‌نهایت داده ذخیره کنه. اگه پر بشه، از کار می‌افته.

</div>

**خط ۲۴: خالی**

**خط ۲۵: <span dir='ltr'>`# ===== Email =====`</span>**

<p dir='rtl'>
• کامنت.
</p>

**خط ۲۶: <span dir='ltr'>`EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`EMAIL_BACKEND`</span> = «بک‌اند ایمیل». `EMAIL` = «ایمیل»، `BACKEND` = «بخش پشتیبان».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`= "django.core.mail.backends.console.EmailBackend"`</span> = «مسیر کلاس». `django.core.mail` = پکیج ایمیل جنگو، `backends` = «بک‌اندها»، `console` = «کنسول/ترمینال».</span> <br>
<span dir='rtl'>• **چی کار می‌کنه؟** به Django می‌گه: «ایمیل‌ها رو به جای فرستادن واقعی، **توی ترمینال** چاپ کن».</span> <br>
<span dir='rtl'>• **چرا؟** برای dev (توسعه). **توی production**، این خط رو با `smtp.EmailBackend` عوض می‌کنیم.</span> <br>
<span dir='rtl'>• **نکته مهم:** چون `send_mail` توسط **Worker** صدا زده می‌شه، متن ایمیل **توی ترمینال Worker** چاپ می‌شه، نه ترمینال Django.</span> <br>

</div>

---

### 🔹 فایل ۵: `config/urls.py` — مسیرهای اصلی

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("notify.urls")),
]
```

**این فایل چیه؟** «نقشه‌ی آدرس‌های اصلی سایت». می‌گه هر URL به کدوم ویو بره.

**خط‌به‌خط، کلمه‌به‌کلمه:**

**خط ۱: <span dir='ltr'>`from django.contrib import admin`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`from django.contrib`</span> = «از پکیج `django.contrib`» (پکیج‌های رسمی جنگو).</span> <br>
<span dir='rtl'>• <span dir='ltr'>`import admin`</span> = «ماژول `admin` رو وارد کن». `admin` = «مدیریت».</span> <br>

</div>

**خط ۲: <span dir='ltr'>`from django.urls import path, include`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`from django.urls`</span> = «از پکیج URLهای جنگو».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`import path, include`</span> = «دو چیز رو وارد کن: `path` و `include`».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`path`</span> = «مسیر». یه تابع که یه URL رو به یه ویو وصل می‌کنه.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`include`</span> = «وارد کن». یه تابع که URLهای یه اپ دیگه رو «وارد» می‌کنه.</span> <br>

</div>

**خط ۳: خالی**

**خط ۴: <span dir='ltr'>`urlpatterns = [`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`urlpatterns`</span> = «الگوهای URL». لیستی از همه‌ی مسیرها.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`=`</span> = «برابر».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`[`</span> = «شروع لیست».</span> <br>

</div>

**خط ۵: <span dir='ltr'>`path("admin/", admin.site.urls),`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`path("admin/", ...)`</span> = «آدرس <span dir='ltr'>`/admin/`</span> رو به این وصل کن».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`admin.site.urls`</span> = «URLهای پنل مدیریت جنگو».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`,`</span> = «جداکننده».</span> <br>

</div>

**خط ۶: <span dir='ltr'>`path("", include("notify.urls")),`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`path("", ...)`</span> = «آدرس خالی (یعنی <span dir='ltr'>`/`</span>) رو به این وصل کن».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`include("notify.urls")`</span> = «URLهای اپ `notify` رو وارد کن».</span> <br>
<span dir='rtl'>• **یعنی:** «بقیه‌ی URLها رو از فایل <span dir='ltr'>`notify/urls.py`</span> بگیر».</span> <br>

</div>

**خط ۷: <span dir='ltr'>`]`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «بستن لیست».</span> <br>

</div>

---

### 🔹 فایل ۶: `notify/apps.py` — تنظیمات اپ

```python
from django.apps import AppConfig


class NotifyConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "notify"
```

**این فایل چیه؟** تنظیمات اپ <span dir='ltr'>`notify`</span>. Django خودش این فایل رو می‌سازه.

**خط‌به‌خط، کلمه‌به‌کلمه:**

**خط ۱: <span dir='ltr'>`from django.apps import AppConfig`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`from django.apps`</span> = «از پکیج `apps` جنگو».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`import AppConfig`</span> = «کلاس `AppConfig` رو وارد کن». `AppConfig` = «تنظیمات اپ».</span> <br>

</div>

**خط ۲: خالی**
**خط ۳: خالی**

**خط ۴: <span dir='ltr'>`class NotifyConfig(AppConfig):`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`class`</span> = «کلاس تعریف کن».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`NotifyConfig`</span> = اسم کلاس. `Notify` = اسم اپ، `Config` = «تنظیمات».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`(AppConfig)`</span> = «از `AppConfig` ارث ببر». یعنی «این کلاس یه نوع `AppConfig` هست».</span> <br>

</div>

**خط ۵: <span dir='ltr'>`default_auto_field = "django.db.models.BigAutoField"`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`default_auto_field`</span> = «نوع پیش‌فرض کلید اصلی».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`= "django.db.models.BigAutoField"`</span> = «عدد بزرگ خودکار».</span> <br>
<span dir='rtl'>• **چی کار می‌کنه؟** نوع پیش‌فرض کلید اصلی همه‌ی جدول‌های این اپ رو تعیین می‌کنه. `BigAutoField` = «عدد صحیح بزرگ که خودکار زیاد می‌شه».</span> <br>

</div>

**خط ۶: <span dir='ltr'>`name = "notify"`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`name`</span> = «اسم».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`= "notify"`</span> = «اسم اپ `notify`».</span> <br>
<span dir='rtl'>• **باید با اسم پوشه یکی باشه.**</span> <br>

</div>

---

### 🔹 فایل ۷: `notify/models.py` — قلب داده‌ها

```python
from django.db import models


class Doctor(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    telegram_chat_id = models.CharField(max_length=50, blank=True)

    def __str__(self):
        return self.name
```

**این فایل چیه؟** تعریف **جدول‌های دیتابیس**. هر کلاس = یه جدول.

**تشریح **خط‌به‌خط، کلمه‌به‌کلمه — بخش `Doctor`:**

**خط ۱: <span dir='ltr'>`from django.db import models`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`from django.db`</span> = «از پکیج دیتابیس جنگو».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`import models`</span> = «ماژول `models` رو وارد کن». `models` = «مدل‌ها» (ابزارهای جدول).</span> <br>

</div>

**خط ۲: خالی**
**خط ۳: خالی**

**خط ۴: <span dir='ltr'>`class Doctor(models.Model):`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`class`</span> = «کلاس تعریف کن».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`Doctor`</span> = اسم کلاس = اسم جدول. `Doctor` = «پزشک».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`(models.Model)`</span> = «از `models.Model` ارث ببر». یعنی «این کلاس یه جدول دیتابیسه».</span> <br>

</div>

**خط ۵: <span dir='ltr'>`name = models.CharField(max_length=100)`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`name` = اسم ستون. `name`</span> = «اسم».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`= models.CharField(...)`</span> = «یه ستون متنی بساز». `CharField` = «فیلد کاراکتر» (متن).</span> <br>
<span dir='rtl'>• <span dir='ltr'>`max_length=100`</span> = «حداکثر ۱۰۰ کاراکتر».</span> <br>

</div>

**خط ۶: <span dir='ltr'>`email = models.EmailField()`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`email`</span> = اسم ستون. `email` = «ایمیل».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`= models.EmailField()`</span> = «یه ستون ایمیل بساز». `EmailField` = «فیلد ایمیل» (خودش اعتبارسنجی می‌کنه که `@` داشته باشه).</span> <br>

</div>

**خط ۷: <span dir='ltr'>`phone = models.CharField(max_length=20)`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`phone`</span> = «تلفن».</span> <br>
<span dir='rtl'>• ستون متنی، حداکثر ۲۰ کاراکتر.</span> <br>

</div>

**خط ۸: <span dir='ltr'>`telegram_chat_id = models.CharField(max_length=50, blank=True)`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`telegram_chat_id`</span> = «شناسه‌ی چت تلگرام».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`max_length=50`</span> = «حداکثر ۵۰».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`blank=True`</span> = «می‌تونه خالی باشه». `blank` = «خالی»، `True` = «درست».</span> <br>
<span dir='rtl'>• **چرا `blank=True`؟** چون بعضی پزشک‌ها تلگرام ندارن. اگه اجباری بود، ثبت‌نامشون خطا می‌داد.</span> <br>

</div>

**خط ۹: خالی**

**خط ۱۰: <span dir='ltr'>`def __str__(self):`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`def`</span> = «تابع تعریف کن».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`__str__`</span> = یه اسم خاص. دو تا زیرخط قبل و بعدش. یعنی «تابع نمایش».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`(self)`</span> = «خود این نمونه». `self` = «خود».</span> <br>
<span dir='rtl'>• **چی کار می‌کنه؟** Django وقتی می‌خواد این ردیف رو نشون بده (توی پنل ادمین یا shell)، از این تابع استفاده می‌کنه.</span> <br>

</div>

**خط ۱۱: <span dir='ltr'>`return self.name`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`return`</span> = «برگردون».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`self.name`</span> = «اسم این پزشک».</span> <br>
<span dir='rtl'>• **کل خط یعنی:** «وقتی این ردیف رو نشون می‌دی، فقط اسم رو نشون بده».</span> <br>

</div>

---

```python
class EventType(models.TextChoices):
    EMERGENCY = "emergency", "Emergency"
    LAB_RESULT = "lab_result", "Lab Result"
    APPOINTMENT = "appointment", "Appointment"
```

**تشریح:**

**خط ۱: <span dir='ltr'>`class EventType(models.TextChoices):`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`EventType`</span> = اسم کلاس. `Event` = «رویداد»، `Type` = «نوع».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`(models.TextChoices)`</span> = «از `TextChoices` ارث ببر». `TextChoices` = «انتخاب‌های متنی».</span> <br>
<span dir='rtl'>• **این چیه؟** یه **enum** (شمارش). enum = «لیست بسته‌ای از مقادیر ثابت». مثل چراغ راهنمایی که فقط سه حالت داره.</span> <br>

</div>

**خط ۲: <span dir='ltr'>`EMERGENCY = "emergency", "Emergency"`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`EMERGENCY`</span> = اسم ثابت. `EMERGENCY` = «اورژانس».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`"emergency"`</span> = مقدار توی دیتابیس.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`"Emergency"`</span> = برچسب نمایش (توی پنل ادمین).</span> <br>
<span dir='rtl'>• <span dir='ltr'>`,`</span> = «جداکننده».</span> <br>
<span dir='rtl'>• **چرا دو تا مقدار؟** <span dir='ltr'>`"emergency"`</span> (کوچیک) توی دیتابیس ذخیره می‌شه، <span dir='ltr'>`"Emergency"`</span> (بزرگ) توی UI نشون داده می‌شه.</span> <br>

</div>

**خط ۳: <span dir='ltr'>`LAB_RESULT = "lab_result", "Lab Result"`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`LAB_RESULT`</span> = «نتیجه آزمایش». مقدار <span dir='ltr'>`"lab_result"`</span>، برچسب <span dir='ltr'>`"Lab Result"`</span>.</span> <br>

</div>

**خط ۴: <span dir='ltr'>`APPOINTMENT = "appointment", "Appointment"`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`APPOINTMENT`</span> = «نوبت». مقدار <span dir='ltr'>`"appointment"`</span>، برچسب <span dir='ltr'>`"Appointment"`</span>.</span> <br>

</div>

---

```python
class Channel(models.TextChoices):
    SMS = "sms", "SMS"
    TELEGRAM = "telegram", "Telegram"
    EMAIL = "email", "Email"
    IN_APP = "in_app", "In-App"
```

**تشریح:** مثل بالا، ولی برای کانال‌ها. چهار کانال: SMS، تلگرام، ایمیل، In-App.

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`SMS = "sms", "SMS"`</span> = «پیامک». مقدار <span dir='ltr'>`"sms"`</span>، برچسب <span dir='ltr'>`"SMS"`</span>.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`TELEGRAM = "telegram", "Telegram"`</span> = «تلگرام».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`EMAIL = "email", "Email"`</span> = «ایمیل».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`IN_APP = "in_app", "In-App"`</span> = «داخل اپ». `in_app` = «داخل برنامه».</span> <br>

</div>

---

```python
class NotificationPreference(models.Model):
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name="preferences")
    event_type = models.CharField(max_length=20, choices=EventType.choices)
    channel = models.CharField(max_length=20, choices=Channel.choices)
    enabled = models.BooleanField(default=True)

    class Meta:
        unique_together = ("doctor", "event_type", "channel")

    def __str__(self):
        return f"{self.doctor.name} | {self.event_type} | {self.channel}"
```

**تشریح **خط‌به‌خط، کلمه‌به‌کلمه:**

**خط ۱: <span dir='ltr'>`class NotificationPreference(models.Model):`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`NotificationPreference`</span> = اسم کلاس. `Notification` = «اعلان»، `Preference` = «ترجیح/تنظیمات».</span> <br>
<span dir='rtl'>• = «جدول تنظیمات اعلان».</span> <br>

</div>

**خط ۲: <span dir='ltr'>`doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name="preferences")`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`doctor`</span> = اسم ستون.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`ForeignKey(...)`</span> = «کلید خارجی». ForeignKey = «اتصال به جدول دیگه».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`Doctor`</span> = «به جدول `Doctor` وصل شو».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`on_delete=models.CASCADE`</span> = «اگه پزشک حذف شد، تنظیماتش هم حذف بشن». `CASCADE` = «آبشاری» (یه چیزی رو با خودش می‌بره).</span> <br>
<span dir='rtl'>• <span dir='ltr'>`related_name="preferences"`</span> = «از سمت پزشک، با اسم `preferences` دسترسی داشته باش». یعنی <span dir='ltr'>`doctor.preferences.all()`</span>.</span> <br>

</div>

**خط ۳: <span dir='ltr'>`event_type = models.CharField(max_length=20, choices=EventType.choices)`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`event_type`</span> = «نوع رویداد».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`CharField`</span> = «ستون متنی».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`max_length=20`</span> = «حداکثر ۲۰».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`choices=EventType.choices`</span> = «فقط مقادیر enum مجازن». `choices` = «انتخاب‌ها».</span> <br>
<span dir='rtl'>• **یعنی:** «این ستون فقط می‌تونه <span dir='ltr'>`emergency`</span>، <span dir='ltr'>`lab_result`</span>، یا `appointment` باشه».</span> <br>

</div>

**خط ۴: <span dir='ltr'>`channel = models.CharField(max_length=20, choices=Channel.choices)`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• مثل بالا، ولی برای کانال.</span> <br>

</div>

**خط ۵: <span dir='ltr'>`enabled = models.BooleanField(default=True)`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`enabled`</span> = «فعال».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`BooleanField`</span> = «فیلد درست/غلط».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`default=True`</span> = «پیش‌فرض فعال».</span> <br>

</div>

**خط ۶: خالی**

**خط ۷: <span dir='ltr'>`class Meta:`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`class Meta:`</span> = «کلاس تنظیمات». یه کلاس تو در تو (داخل کلاس) برای تنظیمات اضافی جدول.</span> <br>

</div>

**خط ۸: <span dir='ltr'>`unique_together = ("doctor", "event_type", "channel")`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`unique_together`</span> = «یکتایی ترکیبی».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`= (...)`</span> = «این ترکیب سه‌تایی».</span> <br>
<span dir='rtl'>• **چی کار می‌کنه؟** «ترکیب <span dir='ltr'>`doctor`</span> + <span dir='ltr'>`event_type`</span> + <span dir='ltr'>`channel`</span> باید یکتا باشه».</span> <br>
<span dir='rtl'>• **یعنی:** «هر پزشک، برای هر رویداد، هر کانال رو فقط **یه بار** می‌تونه داشته باشه».</span> <br>
<span dir='rtl'>• **جلوگیری از تکرار.**</span> <br>

</div>

<div align='right' dir='rtl'>

> 🔍 **مرور مفهوم: `unique_together` (قید یکتایی ترکیبی) — به زبان ساده**
>
> <span dir='rtl'>**`unique_together`** = «ترکیب چند ستون با هم یکتا باشه».</span> <br>
>
> **مثال:** «شماره دانشجویی + کد درس» با هم یکتا باشن. یعنی «یه دانشجو نمی‌تونه دو بار یه درس رو انتخاب کنه».
>
> توی این پروژه: <span dir='ltr'>`("doctor", "event_type", "channel")`</span> ← «هر پزشک، برای هر رویداد، هر کانال، فقط یه بار».

</div>

**خط ۹: خالی**

**خط ۱۰: <span dir='ltr'>`def __str__(self):`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «تابع نمایش».</span> <br>

</div>

**خط ۱۱: <span dir='ltr'>`return f"{self.doctor.name} | {self.event_type} | {self.channel}"`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`return`</span> = «برگردون».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`f"..."`</span> = f-string. یه متن که می‌تونه متغیر داشته باشه.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`{self.doctor.name}`</span> = «اسم پزشک».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`" | "`</span> = «یه جداکننده».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`{self.event_type}`</span> = «نوع رویداد».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`{self.channel}`</span> = «کانال».</span> <br>
<span dir='rtl'>• **نتیجه:** مثلاً <span dir='ltr'>`"Dr. Maryam Ahmadi | emergency | sms"`</span>.</span> <br>

</div>

---

```python
class Event(models.Model):
    event_type = models.CharField(max_length=20, choices=EventType.choices)
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name="events")
    patient_id = models.CharField(max_length=50)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    dispatched = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"[{self.event_type}] {self.patient_id} → Dr. {self.doctor.name}"
```

**تشریح:**

**خط ۱: <span dir='ltr'>`class Event(models.Model):`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`Event`</span> = «رویداد».</span> <br>
<span dir='rtl'>• = «جدول رویدادها».</span> <br>

</div>

**خط ۲: <span dir='ltr'>`event_type = models.CharField(max_length=20, choices=EventType.choices)`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «ستون نوع رویداد». فقط از enum مجاز.</span> <br>

</div>

**خط ۳: <span dir='ltr'>`doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name="events")`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «کلید خارجی به `Doctor`».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`related_name="events"`</span> = «از سمت پزشک، <span dir='ltr'>`doctor.events.all()`</span>».</span> <br>
<span dir='rtl'>• **یعنی:** «این رویداد برای کدوم پزشکه».</span> <br>

</div>

**خط ۴: <span dir='ltr'>`patient_id = models.CharField(max_length=50)`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`patient_id`</span> = «شناسه‌ی مریض».</span> <br>
<span dir='rtl'>• «ستون متنی، حداکثر ۵۰».</span> <br>

</div>

**خط ۵: <span dir='ltr'>`message = models.TextField()`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`message`</span> = «متن پیام».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`TextField`</span> = «فیلد متن بلند». (برای متن چندخطی).</span> <br>

</div>

**خط ۶: <span dir='ltr'>`created_at = models.DateTimeField(auto_now_add=True)`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`created_at`</span> = «زمان ساخت».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`DateTimeField`</span> = «فیلد تاریخ و ساعت».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`auto_now_add=True`</span> = «هنگام ساخت ردیف، خودکار زمان الان رو بذار».</span> <br>
<span dir='rtl'>• **چرا `auto_now_add`؟** تا کاربر نتونه دستی عوضش کنه. خودکار پر می‌شه.</span> <br>

</div>

**خط ۷: <span dir='ltr'>`dispatched = models.BooleanField(default=False)`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`dispatched`</span> = «dispatch شده».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`BooleanField`</span> = «درست/غلط».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`default=False`</span> = «پیش‌فرض نه».</span> <br>
<span dir='rtl'>• **یعنی:** «آیا این رویداد به کانال‌ها فرستاده شده؟».</span> <br>

</div>

**خط ۸: خالی**

**خط ۹: <span dir='ltr'>`class Meta:`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «تنظیمات جدول».</span> <br>

</div>

**خط ۱۰: <span dir='ltr'>`ordering = ["-created_at"]`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`ordering`</span> = «ترتیب».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`= ["-created_at"]`</span> = «بر اساس `created_at`، نزولی». علامت `-` = «نزولی» (جدیدترین اول).</span> <br>

</div>

**خط ۱۱: خالی**

**خط ۱۲: <span dir='ltr'>`def __str__(self):`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «تابع نمایش».</span> <br>

</div>

**خط ۱۳: <span dir='ltr'>`return f"[{self.event_type}] {self.patient_id} → Dr. {self.doctor.name}"`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «مثلاً <span dir='ltr'>`[emergency] P-1234 → Dr. Maryam Ahmadi`</span>».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`→`</span> = یه فلش یونیکد.</span> <br>

</div>

---

```python
class Notification(models.Model):
    class Status(models.TextChoices):
        QUEUED = "queued", "Queued"
        SENT = "sent", "Sent"
        FAILED = "failed", "Failed"

    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="notifications")
    channel = models.CharField(max_length=20, choices=Channel.choices)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.QUEUED)
    sent_at = models.DateTimeField(null=True, blank=True)
    error = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("event", "channel")
        ordering = ["-created_at"]

    def __str__(self):
        return f"Event #{self.event_id} | {self.channel} | {self.status}"
```

**تشریح **خط‌به‌خط:**

**خط ۱: <span dir='ltr'>`class Notification(models.Model):`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`Notification`</span> = «اعلان».</span> <br>
<span dir='rtl'>• «جدول اعلان‌ها». هر ردیف = «یه ارسال برای یه رویداد از یه کانال».</span> <br>

</div>

**خط ۲: <span dir='ltr'>`class Status(models.TextChoices):`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «enum وضعیت». یه کلاس تو در تو.</span> <br>

</div>

**خط ۳: <span dir='ltr'>`QUEUED = "queued", "Queued"`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`QUEUED`</span> = «در صف». <span dir='ltr'>`"queued"`</span> = مقدار، <span dir='ltr'>`"Queued"`</span> = برچسب.</span> <br>

</div>

**خط ۴: <span dir='ltr'>`SENT = "sent", "Sent"`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «ارسال شد».</span> <br>

</div>

**خط ۵: <span dir='ltr'>`FAILED = "failed", "Failed"`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «شکست خورد».</span> <br>

</div>

**خط ۶: خالی**

**خط ۷: <span dir='ltr'>`event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="notifications")`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «کلید خارجی به `Event`».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`related_name="notifications"`</span> = «از سمت رویداد، <span dir='ltr'>`event.notifications.all()`</span>».</span> <br>

</div>

**خط ۸: <span dir='ltr'>`channel = models.CharField(max_length=20, choices=Channel.choices)`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «ستون کانال». فقط از enum.</span> <br>

</div>

**خط ۹: <span dir='ltr'>`status = models.CharField(max_length=10, choices=Status.choices, default=Status.QUEUED)`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «ستون وضعیت».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`default=Status.QUEUED`</span> = «پیش‌فرض در صف».</span> <br>

</div>

**خط ۱۰: <span dir='ltr'>`sent_at = models.DateTimeField(null=True, blank=True)`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`sent_at`</span> = «زمان ارسال».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`null=True`</span> = «توی دیتابیس می‌تونه NULL باشه».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`blank=True`</span> = «توی فرم می‌تونه خالی باشه».</span> <br>
<span dir='rtl'>• **یعنی:** «الان خالیه، بعد از ارسال پر می‌شه».</span> <br>

</div>

**خط ۱۱: <span dir='ltr'>`error = models.TextField(blank=True)`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`error`</span> = «خطا».</span> <br>
<span dir='rtl'>• «متن خطا (اگه شکست خورد)».</span> <br>

</div>

**خط ۱۲: <span dir='ltr'>`created_at = models.DateTimeField(auto_now_add=True)`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «زمان ساخت، خودکار».</span> <br>

</div>

**خط ۱۳: خالی**

**خط ۱۴: <span dir='ltr'>`class Meta:`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «تنظیمات».</span> <br>

</div>

**خط ۱۵: <span dir='ltr'>`unique_together = ("event", "channel")`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• **«قید یکتایی».** «هر رویداد، برای هر کانال، فقط **یه** Notification».</span> <br>
<span dir='rtl'>• **این همون idempotency در سطح دیتابیسه.**</span> <br>

</div>

**خط ۱۶: <span dir='ltr'>`ordering = ["-created_at"]`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «جدیدترین اول».</span> <br>

</div>

**خط ۱۷: خالی**

**خط ۱۸: <span dir='ltr'>`def __str__(self):`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «تابع نمایش».</span> <br>

</div>

**خط ۱۹: <span dir='ltr'>`return f"Event #{self.event_id} | {self.channel} | {self.status}"`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «مثلاً <span dir='ltr'>`Event #1 | sms | sent`</span>».</span> <br>

</div>

<div align='right' dir='rtl'>

> 🔍 **مرور مفهوم: `ForeignKey` (کلید خارجی) — به زبان ساده**
>
> <span dir='rtl'>**ForeignKey** = «اتصال بین دو جدول».</sapn> <br>
>
> **مثال:** هر **کتاب** (جدول کتاب) متعلق به یه **کتابخانه** (جدول کتابخانه) باشه. یه `library_id` توی جدول کتاب، به جدول کتابخانه وصل می‌شه.
>
> توی این پروژه: هر `Notification` متعلق به یه `Event` هست.
>
> <span dir='rtl'><span dir='ltr'>`on_delete=CASCADE`</span> = «اگه `Event` حذف شد، `Notification`هاش هم خودکار حذف بشن».</sapn> <br>

</div>

<div align='right' dir='rtl'>

> 🔍 **مرور مفهوم: Idempotency (تکرارپذیری امن) — به زبان ساده**
>
> <span dir='rtl'>**Idempotency** = «اگه یه عملیات چند بار اجرا بشه، همون نتیجه‌ی یک بار رو بده».</span> <br>
>
> **مثال:** «حساب من رو روی ۱۰۰۰ بذار» = idempotent (دو بار اجرا کنی، باز ۱۰۰۰). ولی «۱۰۰۰ به حساب من اضافه کن» = غیر idempotent (دو بار اجرا کنی، ۲۰۰۰).
>
> توی این پروژه: با <span dir='ltr'>`unique_together`</span> + <span dir='ltr'>`get_or_create`</span>، اگه `dispatch_event` دوبار اجرا بشه، فقط یه `Notification` ساخته می‌شه. **پایدار.**

</div>

---

### 🔹 فایل ۸: `notify/tasks.py` — قلب پروژه

```python
import time

from celery import shared_task
from django.core.mail import send_mail
from django.utils import timezone

from .models import Doctor, Event, Notification, NotificationPreference
```

**تشریح **خط‌به‌خط، کلمه‌به‌کلمه:**

**خط ۱: <span dir='ltr'>`import time`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`import`</span> = «وارد کن».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`time`</span> = اسم ماژول زمان.</span> <br>
<span dir='rtl'>• **این خط چی کار می‌کنه؟** ماژول `time` رو وارد می‌کنه که باهاش بتونیم <span dir='ltr'>`time.sleep()`</span> (توقف) و زمان‌گیری کنیم.</span> <br>

</div>

**خط ۲: خالی**

**خط ۳: <span dir='ltr'>`from celery import shared_task`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`from celery`</span> = «از پکیج `celery`».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`import shared_task`</span> = «دکوراتور `shared_task` رو وارد کن».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`shared_task`</span> = «تسک مشترک». یه **دکوراتور**ه.</span> <br>
<span dir='rtl'>• **دکوراتور چیه؟** یه ابزار که روی یه تابع سوار می‌شه و رفتارش رو تغییر می‌ده. مثل یه برچسب که می‌گه «این تابع، یه تسک Celery هست».</span> <br>
<span dir='rtl'>• **چی کار می‌کنه؟** تابع معمولی پایتون رو تبدیل می‌کنه به **تسک Celery**.</span> <br>

</div>

**خط ۴: <span dir='ltr'>`from django.core.mail import send_mail`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`from django.core.mail`</span> = «از پکیج ایمیل جنگو».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`import send_mail`</span> = «تابع `send_mail` رو وارد کن».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`send_mail`</span> = «ارسال ایمیل».</span> <br>

</div>

**خط ۵: <span dir='ltr'>`from django.utils import timezone`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`from django.utils`</span> = «از پکیج ابزارهای جنگو».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`import timezone`</span> = «ماژول `timezone` رو وارد کن».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`timezone`</span> = «منطقه‌ی زمانی». <span dir='ltr'>`timezone.now()`</span> = «زمان الان با منطقه‌ی زمانی».</span> <br>

</div>

**خط ۶: خالی**

**خط ۷: <span dir='ltr'>`from .models import Doctor, Event, Notification, NotificationPreference`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`from .models`</span> = «از فایل `models.py` همین پوشه». نقطه (`.`) = «همین پوشه».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`import Doctor, Event, Notification, NotificationPreference`</span> = «چهار مدل رو وارد کن».</span> <br>

</div>

---

```python
EVENT_TO_QUEUE = {
    "emergency": "critical",
    "lab_result": "default",
    "appointment": "low",
}
```

**تشریح:**

**خط ۱: <span dir='ltr'>`EVENT_TO_QUEUE = {`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`EVENT_TO_QUEUE`</span> = اسم ثابت. `EVENT` = «رویداد»، `TO` = «به»، `QUEUE` = «صف».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`= {`</span> = «برابر یه دیکشنری». دیکشنری = «کشو با کلید-مقدار».</span> <br>

</div>

**خط ۲: <span dir='ltr'>`"emergency": "critical",`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`"emergency"`</span> = کلید. <span dir='ltr'>`"critical"`</span> = مقدار.</span> <br>
<span dir='rtl'>• **یعنی:** «اگه نوع رویداد `emergency` بود، صف `critical`».</span> <br>

</div>

**خط ۳: <span dir='ltr'>`"lab_result": "default",`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «اگه <span dir='ltr'>`lab_result`</span> بود، `default`».</span> <br>

</div>

**خط ۴: <span dir='ltr'>`"appointment": "low",`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «اگه `appointment` بود، `low`».</span> <br>

</div>

**خط ۵: <span dir='ltr'>`}`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «بستن دیکشنری».</span> <br>

</div>

**این چیه؟** **قلب اولویت‌بندی ماست.** می‌گه هر نوع رویداد به کدوم صف بره.

---

```python
CHANNEL_TO_TASK = {
    "sms": "send_sms",
    "telegram": "send_telegram",
    "email": "send_email",
    "in_app": "send_in_app",
}
```

**تشریح:** «اسم کانال ← اسم تسک». مثلاً <span dir='ltr'>`sms`</span> ← <span dir='ltr'>`send_sms`</span>.

**چرا این دیکشنری؟** برای این‌که `dispatch_event` بتونه بر اساس اسم کانال، تابع تسک درست رو پیدا کنه.

---

```python
@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3, retry_backoff=True)
def dispatch_event(self, event_id):
    event = Event.objects.get(id=event_id)
    queue = EVENT_TO_QUEUE[event.event_type]

    channels = NotificationPreference.objects.filter(
        doctor=event.doctor,
        event_type=event.event_type,
        enabled=True,
    ).values_list("channel", flat=True)

    for channel in channels:
        notification, _ = Notification.objects.get_or_create(
            event=event, channel=channel,
        )
        send_notification_for_channel(channel, notification.id, queue)

    event.dispatched = True
    event.save(update_fields=["dispatched"])
    return f"Dispatched event {event_id} to {len(channels)} channels on queue '{queue}'"
```

**تشریح **خط‌به‌خط، کلمه‌به‌کلمه:**

**خط ۱: <span dir='ltr'>`@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3, retry_backoff=True)`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`@shared_task`</span> = «دکوراتور تسک». یه تابع معمولی رو تبدیل به تسک Celery می‌کنه.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`(...)`</span> = «پارامترهای دکوراتور».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`bind=True`</span> = «اولین پارامتر تابع `self` باشه». چرا؟ چون `self.request` به اطلاعات تسک (مثل <span dir='ltr'>`id`</span>، <span dir='ltr'>`retries`</span>) دسترسی داره. `bind` = «بستن/متصل کردن».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`autoretry_for=(Exception,)`</span> = **«اگه هر خطایی (`Exception`) رخ داد، خودکار retry کن».** `auto` = «خودکار»، `retry` = «تلاش مجدد»، `for` = «برای».</span> <br>
  <span dir='rtl' style='margin-right:32px;'>⁌ <span dir='ltr'>`(Exception,)`</span> = یه تاپل تک‌عضوی. **کاما حیاتیه** — وگرنه پایتون فکر می‌کنه فقط پرانتزه.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`max_retries=3`</span> = «حداکثر ۳ بار retry». <span dir='ltr'>`max`</span> = «حداکثر»، <span dir='ltr'>`retries`</span> = «تلاش‌ها».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`retry_backoff=True`</span> = «بین تلاش‌ها فاصله بذار». `backoff` = «عقب‌نشینی». یعنی: ۰ ثانیه، ۲ ثانیه، ۴ ثانیه، ...</span> <br>

</div>

**خط ۲: <span dir='ltr'>`def dispatch_event(self, event_id):`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`def`</span> = «تابع تعریف کن».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`dispatch_event`</span> = اسم تابع. `dispatch` = «توزیع کردن/فرستادن»، `event` = «رویداد».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`(self, event_id)`</span> = پارامترها. `self` به خاطر <span dir='ltr'>`bind=True`</span>. <span dir='ltr'>`event_id`</span> = «شناسه‌ی رویداد».</span> <br>

</div>

**خط ۳: <span dir='ltr'>`event = Event.objects.get(id=event_id)`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`Event`</span> = مدل.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`.objects`</span> = «مدیر». ابزار برای کوئری.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`.get(...)`</span> = «یه ردیف بگیر». اگه نبود، خطا می‌ده.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`id=event_id`</span> = «ردیفی که `id`ش برابر `event_id` هست».</span> <br>
<span dir='rtl'>• **کل خط یعنی:** «رویداد رو از دیتابیس بگیر».</span> <br>

</div>

**خط ۴: <span dir='ltr'>`queue = EVENT_TO_QUEUE[event.event_type]`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`EVENT_TO_QUEUE`</span> = دیکشنری.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`[event.event_type]`</span> = «کلید رو بگیر». کلید = <span dir='ltr'>`event.event_type`</span> (مثلاً <span dir='ltr'>`"emergency"`</span>).</span> <br>
<span dir='rtl'>• **یعنی:** «صفت `event_type` رو از دیکشنری بگیر و بریز توی `queue`».</span> <br>
<span dir='rtl'>• **مثال:** اگه <span dir='ltr'>`event_type = "emergency"`</span>، <span dir='ltr'>`queue = "critical"`</span>.</span> <br>

</div>

**خط ۵: خالی**

**خط ۶: <span dir='ltr'>`channels = NotificationPreference.objects.filter(`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`NotificationPreference.objects`</span> = مدیر جدول تنظیمات.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`.filter(...)`</span> = «فیلتر کن». فقط ردیف‌هایی که شرایط رو دارن.</span> <br>

</div>

**خط ۷: <span dir='ltr'>`doctor=event.doctor,`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`doctor=event.doctor`</span> = «ستون `doctor` برابر `event.doctor` باشه».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`,`</span> = «جداکننده».</span> <br>

</div>

**خط ۸: <span dir='ltr'>`event_type=event.event_type,`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «ستون `event_type` برابر `event.event_type`».</span> <br>

</div>

**خط ۹: <span dir='ltr'>`enabled=True,`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «ستون `enabled` برابر `True`». فقط تنظیمات فعال.</span> <br>

</div>

**خط ۱۰: <span dir='ltr'>`).values_list("channel", flat=True)`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`)`</span> = «بستن `filter`».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`.values_list("channel", flat=True)`</span> = «فقط ستون `channel` رو بده، به‌شکل لیست ساده».</span> <br>
  <span dir='rtl' style='margin-right:32px;'>⁌ <span dir='ltr'>`values_list`</span> = «لیست مقادیر».</span> <br>
  <span dir='rtl' style='margin-right:32px;'>⁌ <span dir='ltr'>`"channel"`</span> = «فقط این ستون».</span> <br>
  <span dir='rtl' style='margin-right:32px;'>⁌ <span dir='ltr'>`flat=True`</span> = «صاف کن» = «لیست ساده، نه لیست تاپل».</span> <br>
<span dir='rtl'>• **مثال:** <span dir='ltr'>`["sms", "telegram", "in_app"]`</span>.</span> <br>

</div>

**خط ۱۱: خالی**

**خط ۱۲: <span dir='ltr'>`for channel in channels:`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «برای هر کانال توی لیست...».</span> <br>

</div>

**خط ۱۳: <span dir='ltr'>`notification, _ = Notification.objects.get_or_create(`**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`notification, _`</span> = «دو مقدار بگیر». `notification` = «رکورد»، `_` = «دومی رو نمی‌خوام».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`.get_or_create(...)`</span> = «اگه بود بگیر، نبود بساز». `get` = «بگیر»، `or` = «یا»، `create` = «بساز».</span> <br>
<span dir='rtl'>• **چی برمی‌گردونه؟** یه تاپل <span dir='ltr'>`(object, created)`</span>. <span dir='ltr'>`object`</span> = «رکورد»، <span dir='ltr'>`created`</span> = «آیا تازه ساخته شد؟».</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`_`</span> یعنی:** «`created` رو نمی‌خوام».</span> <br>

</div>

**خط ۱۴: <span dir='ltr'>`event=event, channel=channel,`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «شرایط: `event` برابر این، `channel` برابر این».</span> <br>

</div>

**خط ۱۵: <span dir='ltr'>`)`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «بستن `get_or_create`».</span> <br>

</div>

**خط ۱۶: <span dir='ltr'>`send_notification_for_channel(channel, notification.id, queue)`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «تابع کمکی رو صدا بزن».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`channel`</span> = «اسم کانال».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`notification.id`</span> = «شناسه‌ی Notification».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`queue`</span> = «صف».</span> <br>

</div>

**خط ۱۷: خالی**

**خط ۱۸: <span dir='ltr'>`event.dispatched = True`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «صفت `dispatched` رو `True` کن». <span dir='ltr'>`dispatched`</span> = «dispatch شده».</span> <br>

</div>

**خط ۱۹: <span dir='ltr'>`event.save(update_fields=["dispatched"])`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`.save(...)`</span> = «ذخیره کن».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`update_fields=["dispatched"]`</span> = «فقط این ستون رو ذخیره کن». `update` = «به‌روزرسانی»، `fields` = «فیلدها».</span> <br>
<span dir='rtl'>• **چرا فقط یه ستون؟** بهینه‌تره. کل ردیف بازنویسی نمی‌شه.</span> <br>

</div>

**خط ۲۰: <span dir='ltr'>`return f"Dispatched event {event_id} to {len(channels)} channels on queue '{queue}'"`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`return`</span> = «برگردون».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`f"..."`</span> = f-string.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`{event_id}`</span> = «شناسه‌ی رویداد».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`{len(channels)}`</span> = «تعداد کانال‌ها». `len` = «طول/تعداد».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`{queue}`</span> = «اسم صف».</span> <br>
<span dir='rtl'>• **نتیجه:** مثلاً <span dir='ltr'>`"Dispatched event 1 to 3 channels on queue 'critical'"`</span>.</span> <br>

</div>

<div align='right' dir='rtl'>

> 🔍 **مرور مفهوم: Fan-out — به زبان ساده**
>
> <span dir='rtl'>**Fan-out** = «یه رویداد، چند کانال».</span> <br>
>
> **مثال:** وقتی یه خبر مهم داری و می‌خوای هم‌زمان به تلگرام، ایمیل، و SMS بفرستی.
>
> توی این پروژه: یه `Event` ← چند `Notification` (برای هر کانال فعال).

> 🔍 **مرور مفهوم: `get_or_create` و Idempotency — به زبان ساده**
>
> <span dir='rtl'>**`get_or_create`** = «اگه بود بگیر، نبود بساز». یه متد atomic جنگوئه.</span> <br>
>
> **چرا مهمه؟** اگه `dispatch_event` دوبار اجرا بشه (به خاطر retry)، <span dir='ltr'>`get_or_create`</span> نمی‌ذاره دو تا `Notification` برای یه <span dir='ltr'>`(event, channel)`</span> ساخته بشه.
>
> <span dir='rtl'>**Idempotency** = «تکرارپذیری امن». اجرای دوبار، همون نتیجه‌ی یک‌بار.</span> <br>

</div>

---

```python
def send_notification_for_channel(channel, notification_id, queue):
    mapping = {
        "sms": send_sms,
        "telegram": send_telegram,
        "email": send_email,
        "in_app": send_in_app,
    }
    task = mapping[channel]
    task.apply_async(args=[notification_id], queue=queue)
```

**تشریح **خط‌به‌خط:**

**خط ۱: <span dir='ltr'>`def send_notification_for_channel(channel, notification_id, queue):`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`def`</span> = «تابع تعریف کن».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`send_notification_for_channel`</span> = «ارسال اعلان برای کانال».</span> <br>
<span dir='rtl'>• پارامترها: `channel` (اسم کانال)، `notification_id` (شناسه)، `queue` (اسم صف).</span> <br>

</div>

**خط ۲: <span dir='ltr'>`mapping = {`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`mapping`</span> = «نقشه». یه دیکشنری.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`= {`</span> = «شروع دیکشنری».</span> <br>

</div>

**خط ۳: <span dir='ltr'>`"sms": send_sms,`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`"sms"`</span> = کلید. `send_sms` = تابع (بدون پرانتز — یعنی خود تابع، نه اجراش).</span> <br>
<span dir='rtl'>• **نکته:** `send_sms` (بدون `()`) = «خود تابع». <span dir='ltr'>`send_sms()`</span> (با `()`) = «اجرای تابع». ما خود تابع رو می‌خوایم.</span> <br>

</div>

**خط ۴–۶: <span dir='ltr'>`"telegram": send_telegram,`، `"email": send_email,`، `"in_app": send_in_app,`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• مثل بالا.</span> <br>

</div>

**خط ۷: <span dir='ltr'>`}`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «بستن دیکشنری».</span> <br>

</div>

**خط ۸: <span dir='ltr'>`task = mapping[channel]`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`mapping[channel]`</span> = «تابع مربوط به این کانال رو بگیر».</span> <br>
<span dir='rtl'>• **مثال:** اگه <span dir='ltr'>`channel = "sms"`</span>، <span dir='ltr'>`task = send_sms`</span>.</span> <br>

</div>

**خط ۹: <span dir='ltr'>`task.apply_async(args=[notification_id], queue=queue)`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`task`</span> = تابع.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`.apply_async(...)`</span> = «به صف بفرست (نسخه پیشرفته)». `apply` = «اعمال کن»، `async` = «ناهمگام».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`args=[notification_id]`</span> = «آرگومان‌ها». <span dir='ltr'>`args`</span> = Arguments = «آرگومان‌ها». یه لیست با یه عضو.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`queue=queue`</span> = **«کدوم صف»** — صریح تعیین می‌شه. `queue` = «صف».</span> <br>
<span dir='rtl'>• **کل خط یعنی:** «تسک رو به صف `queue` بفرست، با آرگومان `notification_id`».</span> <br>

</div>

<div align='right' dir='rtl'>

> 🔍 **مرور مفهوم: <span dir='ltr'>`apply_async`</span> vs <span dir='ltr'>`delay`</span> — به زبان ساده**
>
> <span dir='rtl'>**`delay`** = «ساده‌ترین راه: به صف بفرست». صف پیش‌فرض.</span> <br>
> <span dir='rtl'>**`apply_async`** = «نسخه پیشرفته: به صف بفرست، **ولی صف رو صریح تعیین کن**».</span> <br>
>
> توی این پروژه از `apply_async(queue=queue)` استفاده می‌کنیم چون می‌خوایم هر کانال رو به صف اولویت خودش بفرستیم.

</div>

---

```python
@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3, retry_backoff=True)
def send_sms(self, notification_id):
    notif = Notification.objects.get(id=notification_id)
    doctor = notif.event.doctor

    print(f"[SMS] → {doctor.phone}: {notif.event.message}")
    time.sleep(1)

    notif.status = Notification.Status.SENT
    notif.sent_at = timezone.now()
    notif.save(update_fields=["status", "sent_at"])
    return f"SMS sent to {doctor.phone}"
```

**تشریح **خط‌به‌خط:**

**خط ۱: <span dir='ltr'>`@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3, retry_backoff=True)`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• مثل قبل. دکوراتور تسک.</span> <br>

</div>

**خط ۲: <span dir='ltr'>`def send_sms(self, notification_id):`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`send_sms`</span> = «ارسال پیامک».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`self`</span> به خاطر `bind=True`.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`notification_id`</span> = «شناسه‌ی Notification».</span> <br>

</div>

**خط ۳: <span dir='ltr'>`notif = Notification.objects.get(id=notification_id)`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «Notification رو از دیتابیس بگیر».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`notif`</span> = «اعلان». (مخفف Notification).</span> <br>

</div>

**خط ۴: <span dir='ltr'>`doctor = notif.event.doctor`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`notif.event`</span> = «رویداد مربوطه».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`.doctor`</span> = «پزشک مربوطه».</span> <br>
<span dir='rtl'>• **کل خط یعنی:** «پزشک رو از طریق رویداد بگیر».</span> <br>

</div>

<div align='right' dir='rtl'>

> 🔍 **مرور مفهوم: دسترسی از طریق روابط (Relationship traversal) — به زبان ساده**
>
> توی Django، با `ForeignKey` می‌تونی از یه جدول به جدول دیگه بری: <br>
> <span dir='rtl'>• `notif.event` = «رویدادِ این Notification».</span> <br>
> <span dir='rtl'>• `notif.event.doctor` = «پزشکِ این رویداد».</span> <br>
>
> <span dir='rtl'>Django خودکار کوئری می‌زنه و داده رو می‌گیره. مثل دنبال کردن یه زنجیره.</span> <br>

</div>

**خط ۵: خالی**

**خط ۶: <span dir='ltr'>`print(f"[SMS] → {doctor.phone}: {notif.event.message}")`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`print(...)`</span> = «چاپ کن».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`f"..."`</span> = f-string.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`[SMS]`</span> = «برچسب کانال».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`→`</span> = «فلش».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`{doctor.phone}`</span> = «شماره تلفن پزشک».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`:`</span> = «جداکننده».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`{notif.event.message}`</span> = «متن پیام رویداد».</span> <br>
<span dir='rtl'>• **نتیجه:** مثلاً <span dir='ltr'>`[SMS] → 09121111111: Patient #P-1234 has critical blood pressure!`</span>.</span> <br>

</div>

**خط ۷: <span dir='ltr'>`time.sleep(1)`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`time.sleep(1)`</span> = «۱ ثانیه صبر کن». شبیه‌سازی زمان ارسال واقعی.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`sleep`</span> = «خوابیدن».</span> <br>

</div>

**خط ۸: خالی**

**خط ۹: <span dir='ltr'>`notif.status = Notification.Status.SENT`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`notif.status`</span> = «وضعیت این Notification».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`= Notification.Status.SENT`</span> = «برابر `SENT`». یعنی «وضعیت رو `sent` کن».</span> <br>

</div>

**خط ۱۰: <span dir='ltr'>`notif.sent_at = timezone.now()`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`notif.sent_at`</span> = «زمان ارسال».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`= timezone.now()`</span> = «الان». `now` = «حالا».</span> <br>

</div>

**خط ۱۱: <span dir='ltr'>`notif.save(update_fields=["status", "sent_at"])`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «ذخیره. فقط دو ستون».</span> <br>

</div>

**خط ۱۲: <span dir='ltr'>`return f"SMS sent to {doctor.phone}"`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «نتیجه: <span dir='ltr'>`SMS sent to 09121111111`</span>».</span> <br>

</div>

---

```python
@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3, retry_backoff=True)
def send_telegram(self, notification_id):
    notif = Notification.objects.get(id=notification_id)
    doctor = notif.event.doctor

    if not doctor.telegram_chat_id:
        raise Exception(f"Dr. {doctor.name} has no telegram_chat_id")

    print(f"[TELEGRAM] chat_id={doctor.telegram_chat_id}: {notif.event.message}")
    time.sleep(1)

    notif.status = Notification.Status.SENT
    notif.sent_at = timezone.now()
    notif.save(update_fields=["status", "sent_at"])
    return f"Telegram sent to chat {doctor.telegram_chat_id}"
```

**تشریح — تفاوت با `send_sms`:**

**خط ۵: <span dir='ltr'>`if not doctor.telegram_chat_id:`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`if`</span> = «اگه».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`not doctor.telegram_chat_id`</span> = «اگه `telegram_chat_id` خالی بود».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`not`</span> = «نقیض».</span> <br>
<span dir='rtl'>• **یعنی:** «اگه پزشک chat_id تلگرام نداشت...».</span> <br>

</div>

**خط ۶: <span dir='ltr'>`raise Exception(f"Dr. {doctor.name} has no telegram_chat_id")`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`raise`</span> = «بالا بنداز / خطا بده».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`Exception(...)`</span> = «یه خطای عمومی».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`f"..."`</span> = «پیام خطا».</span> <br>
<span dir='rtl'>• **چی کار می‌کنه؟** خطا می‌ده. چون <span dir='ltr'>`autoretry_for=(Exception,)`</span> فعاله، Celery خودکار retry می‌کنه.</span> <br>

</div>

<div align='right' dir='rtl'>

> 🔍 **مرور مفهوم: `raise Exception` و Retry — به زبان ساده**
>
> <span dir='rtl'>**`raise Exception`** = «خطا بده».</span> <br>
>
> وقتی خطا می‌دی، Celery (چون <span dir='ltr'>`autoretry_for=(Exception,)`</span> داره) **خودکار retry می‌کنه**.
>
> **چرا مهمه؟** اگه تلگرام موقتاً قطع باشه، retry بعد از چند ثانیه دوباره تلاش می‌کنه. اگه بعد از ۳ بار هم نشد، تسک `FAILURE` می‌شه.

</div>

---

```python
@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3, retry_backoff=True)
def send_email(self, notification_id):
    notif = Notification.objects.get(id=notification_id)
    doctor = notif.event.doctor

    send_mail(
        subject=f"[Clinic] {notif.event.event_type.upper()}",
        message=notif.event.message,
        from_email="clinic@example.com",
        recipient_list=[doctor.email],
        fail_silently=False,
    )

    notif.status = Notification.Status.SENT
    notif.sent_at = timezone.now()
    notif.save(update_fields=["status", "sent_at"])
    return f"Email sent to {doctor.email}"
```

**تشریح — تفاوت:**

**خط ۵: <span dir='ltr'>`send_mail(`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «تابع ارسال ایمیل جنگو». پرانتز باز برای پارامترها.</span> <br>

</div>

**خط ۶: <span dir='ltr'>`subject=f"[Clinic] {notif.event.event_type.upper()}",`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`subject`</span> = «موضوع».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`f"[Clinic] {notif.event.event_type.upper()}"`</span> = «مثلاً <span dir='ltr'>`[Clinic] EMERGENCY`</span>».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`.upper()`</span> = «حروف بزرگ». `upper` = «بالا».</span> <br>

</div>

**خط ۷: <span dir='ltr'>`message=notif.event.message,`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`message`</span> = «متن».</span> <br>

</div>

**خط ۸: <span dir='ltr'>`from_email="clinic@example.com",`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`from_email`</span> = «فرستنده».</span> <br>

</div>

**خط ۹: <span dir='ltr'>`recipient_list=[doctor.email],`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`recipient_list`</span> = «لیست گیرندگان».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`[doctor.email]`</span> = «لیست تک‌عضوی». چرا لیست؟ چون `send_mail` می‌تونه به چند نفر بفرسته.</span> <br>

</div>

**خط ۱۰: <span dir='ltr'>`fail_silently=False,`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`fail_silently`</span> = «شکست بی‌صدا». `fail` = «شکست»، `silently` = «بی‌صدا».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`= False`</span> = «بی‌صدا نباش» = «اگه شکست خورد، خطا بده».</span> <br>
<span dir='rtl'>• **چرا مهمه؟** اگه `True` بود، خطا بی‌صدا نادیده گرفته می‌شد و Celery فکر می‌کرد تسک موفق بوده.</span> <br>

</div>

**خط ۱۱: <span dir='ltr'>`)`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «بستن `send_mail`».</span> <br>

</div>

**خط ۱۲–۱۵:** مثل قبل. ذخیره و برگردون.

**چرا متن ایمیل توی ترمینال Django نیست؟**

چون `send_mail` توسط **Worker** صدا زده می‌شه، نه Django. <span dir='ltr'>`EMAIL_BACKEND = console`</span> به **Worker** می‌گه «چاپ کن». پس متن **توی ترمینال Worker** چاپ می‌شه.

---

```python
@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3, retry_backoff=True)
def send_in_app(self, notification_id):
    notif = Notification.objects.get(id=notification_id)
    time.sleep(0.5)

    notif.status = Notification.Status.SENT
    notif.sent_at = timezone.now()
    notif.save(update_fields=["status", "sent_at"])
    return "In-app notification stored"
```

**تشریح:**

**خط ۱: <span dir='ltr'>`def send_in_app(self, notification_id):`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «تسک In-App». (فقط توی دیتابیس ذخیره می‌شه، بدون ارسال واقعی).</span> <br>

</div>

**خط ۲: <span dir='ltr'>`notif = Notification.objects.get(id=notification_id)`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «Notification رو بگیر».</span> <br>

</div>

**خط ۳: <span dir='ltr'>`time.sleep(0.5)`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «۰.۵ ثانیه صبر». شبیه‌سازی زمان پردازش.</span> <br>

</div>

**خط ۴–۶:** «وضعیت رو `sent` کن، زمان ذخیره کن، ذخیره».

**خط ۷: <span dir='ltr'>`return "In-app notification stored"`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «نتیجه: <span dir='ltr'>`In-app notification stored`</span>».</span> <br>

</div>

---

### 🔹 فایل ۹: `notify/views.py` — ویوها

```python
from django.http import JsonResponse
from django.shortcuts import render, redirect

from .models import Doctor, Event, Notification
from .tasks import dispatch_event
```

**تشریح **خط‌به‌خط، کلمه‌به‌کلمه:**

**خط ۱: <span dir='ltr'>`from django.http import JsonResponse`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`from django.http`</span> = «از پکیج HTTP جنگو».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`import JsonResponse`</span> = «کلاس `JsonResponse` رو وارد کن».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`JsonResponse`</span> = «پاسخ JSON». <span dir='ltr'>`JSON`</span> = «یه فرمت متنی ساده». `Response` = «پاسخ».</span> <br>

</div>

**خط ۲: <span dir='ltr'>`from django.shortcuts import render, redirect`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`from django.shortcuts`</span> = «از پکیج میان‌بُرهای جنگو».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`import render, redirect`</span> = «دو تابع رو وارد کن».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`render`</span> = «رندر کن» = «قالب رو تبدیل به HTML کن و برگردون».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`redirect`</span> = «انتقال» = «کاربر رو به آدرس دیگه بفرست».</span> <br>

</div>

**خط ۳: خالی**

**خط ۴: <span dir='ltr'>`from .models import Doctor, Event, Notification`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «سه مدل رو وارد کن».</span> <br>

</div>

**خط ۵: <span dir='ltr'>`from .tasks import dispatch_event`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «تسک `dispatch_event` رو وارد کن».</span> <br>

</div>

---

```python
def dashboard(request):
    doctors = Doctor.objects.prefetch_related("preferences").all()
    events = Event.objects.select_related("doctor").all()[:20]
    notifications = (
        Notification.objects
        .select_related("event", "event__doctor")
        .all()[:30]
    )

    return render(request, "notify/dashboard.html", {
        "doctors": doctors,
        "events": events,
        "notifications": notifications,
    })
```

**تشریح **خط‌به‌خط:**

**خط ۱: <span dir='ltr'>`def dashboard(request):`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`def`</span> = «تابع تعریف کن».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`dashboard`</span> = «داشبورد».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`request`</span> = «درخواست HTTP».</span> <br>

</div>

**خط ۲: <span dir='ltr'>`doctors = Doctor.objects.prefetch_related("preferences").all()`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`Doctor.objects`</span> = «مدیر جدول `Doctor`».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`.prefetch_related("preferences")`</span> = **«تنظیمات رو هم یه‌جا بگیر».** `prefetch_related` = «پیش‌واکشی مرتبط».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`.all()`</span> = «همه».</span> <br>
<span dir='rtl'>• **چی کار می‌کنه؟** همه‌ی پزشک‌ها رو می‌گیره، و تنظیماتشون رو هم **بهینه** (با کوئری کمتر) می‌گیره.</span> <br>

</div>

**خط ۳: <span dir='ltr'>`events = Event.objects.select_related("doctor").all()[:20]`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`Event.objects`</span> = «مدیر جدول `Event`».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`.select_related("doctor")`</span> = **«پزشک رو هم یه‌جا بگیر».** `select_related` = «انتخاب مرتبط».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`.all()`</span> = «همه».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`[:20]`</span> = «فقط ۲۰ تا».</span> <br>

</div>

**خط ۴–۷:**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`notifications = (`</span> = «شروع محاسبه».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`Notification.objects`</span> = «مدیر جدول `Notification`».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`.select_related("event", "event__doctor")`</span> = «رویداد + پزشک رو یه‌جا بگیر».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`.all()[:30]`</span> = «۳۰ تا».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`)`</span> = «پایان».</span> <br>

</div>

**خط ۸: خالی**

**خط ۹: <span dir='ltr'>`return render(request, "notify/dashboard.html", {`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`return`</span> = «برگردون».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`render(...)`</span> = «قالب رو رندر کن».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`request`</span> = «درخواست».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`"notify/dashboard.html"`</span> = «مسیر قالب».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`{`</span> = «شروع دیکشنری داده‌ها».</span> <br>

</div>

**خط ۱۰–۱۲:**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`"doctors": doctors,`</span> = «متغیر `doctors` برای قالب».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`"events": events,`</span> = «متغیر `events`».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`"notifications": notifications,`</span> = «متغیر `notifications`».</span> <br>

</div>

**خط ۱۳: <span dir='ltr'>`})`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «بستن دیکشنری و `render`».</span> <br>

</div>

<div align='right' dir='rtl'>

> 🔍 **مرور مفهوم: `select_related` و `prefetch_related` — به زبان ساده**
>
> **مشکل:** وقتی یه `Notification` رو می‌خونی و می‌خوای `notif.event.doctor.name` رو بگیری، جنگو **یه کوئری جدا** برای `event` و **یه کوئری جدا** برای `doctor` می‌زنه. **این کندیه.**
>
> <span dir='rtl'>**`select_related`** = «با یه کوئری JOIN، همه رو بگیر». برای `ForeignKey` (یک‌به‌یک).</span> <br>
>
> <span dir='rtl'>**`prefetch_related`** = «با یه کوئری جدا، همه رو بگیر». برای `ManyToMany` یا `reverse FK` (یک‌به‌چند).</span> <br>

</div>

---

```python
def create_event(request):
    if request.method != "POST":
        return redirect("dashboard")

    event_type = request.POST.get("event_type")
    doctor_id = request.POST.get("doctor_id")
    patient_id = request.POST.get("patient_id", "").strip() or "unknown"
    message = request.POST.get("message", "").strip()

    if not (event_type and doctor_id and message):
        return redirect("dashboard")

    event = Event.objects.create(
        event_type=event_type,
        doctor_id=doctor_id,
        patient_id=patient_id,
        message=message,
    )
    dispatch_event.delay(event.id)
    return redirect("dashboard")
```

**تشریح **خط‌به‌خط، کلمه‌به‌کلمه:**

**خط ۱: <span dir='ltr'>`def create_event(request):`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «ویو ایجاد رویداد».</span> <br>

</div>

**خط ۲: <span dir='ltr'>`if request.method != "POST":`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`if`</span> = «اگه».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`request.method`</span> = «متد درخواست».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`!=`</span> = «برابر نیست».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`"POST"`</span> = «متد POST».</span> <br>
<span dir='rtl'>• **یعنی:** «اگه متد POST نبود...».</span> <br>

</div>

**خط ۳: <span dir='ltr'>`return redirect("dashboard")`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• **«...برگرد به داشبورد»**.</span> <br>

</div>

**خط ۴: خالی**

**خط ۵: <span dir='ltr'>`event_type = request.POST.get("event_type")`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`request.POST`</span> = «داده‌های فرم POST».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`.get("event_type")`</span> = «مقدار فیلد `event_type`».</span> <br>
<span dir='rtl'>• **یعنی:** «نوع رویداد رو از فرم بگیر».</span> <br>

</div>

**خط ۶: <span dir='ltr'>`doctor_id = request.POST.get("doctor_id")`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «شناسه‌ی پزشک».</span> <br>

</div>

**خط ۷: <span dir='ltr'>`patient_id = request.POST.get("patient_id", "").strip() or "unknown"`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`request.POST.get("patient_id", "")`</span> = «مقدار فیلد، اگه نبود رشته خالی».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`.strip()`</span> = «فاصله‌های اضافی رو حذف کن».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`or "unknown"`</span> = «اگه خالی بود، <span dir='ltr'>`"unknown"`</span> بذار».</span> <br>
<span dir='rtl'>• **یعنی:** «شناسه‌ی مریض، پیش‌فرض `unknown`».</span> <br>

</div>

**خط ۸: <span dir='ltr'>`message = request.POST.get("message", "").strip()`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «متن پیام».</span> <br>

</div>

**خط ۹: خالی**

**خط ۱۰: <span dir='ltr'>`if not (event_type and doctor_id and message):`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`not (...)`</span> = «اگه داخل پرانتز نبود».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`event_type and doctor_id and message`</span> = «هر سه باید پر باشن».</span> <br>
<span dir='rtl'>• **یعنی:** «اگه هر کدوم خالی بود...».</span> <br>

</div>

**خط ۱۱: <span dir='ltr'>`return redirect("dashboard")`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «...برگرد به داشبورد».</span> <br>

</div>

**خط ۱۲: خالی**

**خط ۱۳: <span dir='ltr'>`event = Event.objects.create(`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`Event.objects.create(...)`</span> = «یه ردیف جدید بساز».</span> <br>
<span dir='rtl'>• «رویداد رو بساز».</span> <br>

</div>

**خط ۱۴–۱۷:**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`event_type=event_type,`</span> = «ستون `event_type`».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`doctor_id=doctor_id,`</span> = «ستون `doctor_id`». (چون `ForeignKey`، با <span dir='ltr'>`_id`</span> هم می‌شه).</span> <br>
<span dir='rtl'>• <span dir='ltr'>`patient_id=patient_id,`</span> = «ستون `patient_id`».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`message=message,`</span> = «ستون `message`».</span> <br>

</div>

**خط ۱۸: <span dir='ltr'>`)`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «بستن `create`».</span> <br>

</div>

**خط ۱۹: <span dir='ltr'>`dispatch_event.delay(event.id)`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`dispatch_event`</span> = «تسک».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`.delay(event.id)`</span> = **«تسک رو به صف بفرست».** `delay` = «به تأخیر انداختن» = «به صف بفرست».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`event.id`</span> = «شناسه‌ی رویداد».</span> <br>
<span dir='rtl'>• **چی کار می‌کنه؟** Celery تسک رو به صف می‌فرسته. <span dir='ltr'>`.delay()`</span> فوراً برمی‌گرده، منتظر اجرا نمی‌مونه.</span> <br>

</div>

**خط ۲۰: <span dir='ltr'>`return redirect("dashboard")`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «برگرد به داشبورد».</span> <br>

</div>

---

```python
def events_json(request):
    events = list(Event.objects.values(
        "id", "event_type", "doctor__name", "patient_id",
        "message", "dispatched", "created_at",
    )[:20])
    notifications = list(
        Notification.objects.select_related("event").values(
            "id", "event_id", "event__event_type", "channel",
            "status", "sent_at", "error",
        )[:30]
    )
    return JsonResponse({"events": events, "notifications": notifications})
```

**تشریح **خط‌به‌خط:**

**خط ۱: <span dir='ltr'>`def events_json(request):`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «ویو JSON برای polling».</span> <br>

</div>

**خط ۲: <span dir='ltr'>`events = list(Event.objects.values(`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`list(...)`</span> = «به لیست تبدیل کن».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`Event.objects.values(...)`</span> = «فقط ستون‌های مشخص‌شده رو بگیر، به‌شکل دیکشنری».</span> <br>
<span dir='rtl'>• «رویدادها».</span> <br>

</div>

**خط ۳–۴: ستون‌ها**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`"id", "event_type", "doctor__name", "patient_id",`</span> = «ستون‌ها». <span dir='ltr'>`doctor__name`</span> = «اسم پزشک از جدول مرتبط». دو تا زیرخط = «از رابطه برو».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`"message", "dispatched", "created_at",`</span> = «ادامه ستون‌ها».</span> <br>

</div>

**خط ۵: <span dir='ltr'>`)[:20])`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`)[:20]`</span> = «۲۰ تا».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`)`</span> = «بستن `list`».</span> <br>

</div>

**خط ۶–۱۲: <span dir='ltr'>`notifications`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• مثل بالا، برای Notification.</span> <br>

</div>

**خط ۱۳: <span dir='ltr'>`return JsonResponse({"events": events, "notifications": notifications})`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`JsonResponse(...)`</span> = «پاسخ JSON».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`{...}`</span> = «دیکشنری».</span> <br>
<span dir='rtl'>• **کل خط یعنی:** «دیکشنری رو به JSON تبدیل کن و برگردون».</span> <br>

</div>

<div align='right' dir='rtl'>

> 🔍 **مرور مفهوم: <span dir='ltr'>`values()`</span> در Django — به زبان ساده**
>
> <span dir='rtl'>**<span dir='ltr'>`values(...)`</span>** = «فقط ستون‌های مشخص‌شده رو بگیر، به‌شکل دیکشنری».</span> <br>
>
> **مثال:** <span dir='ltr'>`Event.objects.values("id", "message")`</span> ← <span dir='ltr'>`[{"id": 1, "message": "..."}, ...]`</span>.
>
> **چرا؟** برای JSON سبک‌تر و بهینه‌تر.

</div>

<div align='right' dir='rtl'>

> 🔍 **مرور مفهوم: <span dir='ltr'>`__`</span> (double underscore) در Django — به زبان ساده**
>
> <span dir='rtl'>**<span dir='ltr'>`doctor__name`</span>** = «از رابطه `doctor` برو، ستون `name` رو بگیر».</span> <br>
>
> <span dir='rtl'>**<span dir='ltr'>`event__event_type`</span>** = «از رابطه `event` برو، ستون `event_type` رو بگیر».</span> <br>
>
> این یه روش Django برای دنبال کردن روابطه.

</div>

---

### 🔹 فایل ۱۰: `notify/urls.py` — مسیرهای اپ

```python
from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("events/create/", views.create_event, name="create_event"),
    path("json/", views.events_json, name="events_json"),
]
```

**تشریح **خط‌به‌خط، کلمه‌به‌کلمه:

**خط ۱: <span dir='ltr'>`from django.urls import path`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «تابع `path` رو وارد کن».</span> <br>

</div>

**خط ۲: <span dir='ltr'>`from . import views`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «ماژول `views` همین پوشه رو وارد کن».</span> <br>

</div>

**خط ۳: خالی**

**خط ۴: <span dir='ltr'>`urlpatterns = [`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «لیست مسیرها».</span> <br>

</div>

**خط ۵: <span dir='ltr'>`path("", views.dashboard, name="dashboard"),`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`path("", ...)`</span> = «آدرس خالی (<span dir='ltr'>`/`</span>)».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`views.dashboard`</span> = «ویو داشبورد».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`name="dashboard"`</span> = «نام داخلی».</span> <br>
<span dir='rtl'>• **یعنی:** «<span dir='ltr'>`/`</span> ← داشبورد».</span> <br>

</div>

**خط ۶: <span dir='ltr'>`path("events/create/", views.create_event, name="create_event"),`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «<span dir='ltr'>`/events/create/`</span> ← ویو ایجاد رویداد».</span> <br>

</div>

**خط ۷: <span dir='ltr'>`path("json/", views.events_json, name="events_json"),`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «<span dir='ltr'>`/json/`</span> ← ویو JSON».</span> <br>

</div>

**خط ۸: <span dir='ltr'>`]`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «بستن لیست».</span> <br>

</div>

---

### 🔹 فایل ۱۱: `notify/management/commands/seed_data.py` — پر کردن دیتابیس

```python
from django.core.management.base import BaseCommand

from notify.models import (
    Channel, Doctor, EventType, NotificationPreference,
)


class Command(BaseCommand):
    help = "Seed 3 doctors with different notification preferences"

    def handle(self, *args, **options):
        if Doctor.objects.exists():
            self.stdout.write(self.style.WARNING("Already seeded. Skipping."))
            return

        dr_maryam = Doctor.objects.create(
            name="Dr. Maryam Ahmadi",
            email="maryam@clinic.com",
            phone="09121111111",
            telegram_chat_id="100001",
        )
        NotificationPreference.objects.bulk_create([
            NotificationPreference(doctor=dr_maryam, event_type=EventType.EMERGENCY, channel=Channel.SMS),
            NotificationPreference(doctor=dr_maryam, event_type=EventType.EMERGENCY, channel=Channel.TELEGRAM),
            NotificationPreference(doctor=dr_maryam, event_type=EventType.EMERGENCY, channel=Channel.IN_APP),
            NotificationPreference(doctor=dr_maryam, event_type=EventType.LAB_RESULT, channel=Channel.EMAIL),
            NotificationPreference(doctor=dr_maryam, event_type=EventType.LAB_RESULT, channel=Channel.IN_APP),
            NotificationPreference(doctor=dr_maryam, event_type=EventType.APPOINTMENT, channel=Channel.IN_APP),
        ])

        dr_ali = Doctor.objects.create(...)
        NotificationPreference.objects.bulk_create([...])

        dr_sara = Doctor.objects.create(...)
        NotificationPreference.objects.bulk_create([...])

        self.stdout.write(self.style.SUCCESS(f"Created {Doctor.objects.count()} doctors"))
```

**تشریح **خط‌به‌خط، کلمه‌به‌کلمه:**

**خط ۱: <span dir='ltr'>`from django.core.management.base import BaseCommand`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`from django.core.management.base`</span> = «از پکیج دستورات مدیریتی جنگو».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`import BaseCommand`</span> = «کلاس `BaseCommand` رو وارد کن».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`BaseCommand`</span> = «دستور پایه». هر دستور سفارشی ازش ارث می‌بره.</span> <br>

</div>

**خط ۲: خالی**

**خط ۳: <span dir='ltr'>`from notify.models import (`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «از <span dir='ltr'>`notify.models`</span> وارد کن:».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`(`</span> = «شروع چندخطی».</span> <br>

</div>

**خط ۴: <span dir='ltr'>`Channel, Doctor, EventType, NotificationPreference,`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «چهار مدل».</span> <br>

</div>

**خط ۵: <span dir='ltr'>`)`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «بستن».</span> <br>

</div>

**خط ۶: خالی**
**خط ۷: خالی**

**خط ۸: <span dir='ltr'>`class Command(BaseCommand):`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`Command`</span> = اسم کلاس. **اسم ثابته** — Django دنبال همین می‌گرده.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`(BaseCommand)`</span> = «از `BaseCommand` ارث ببر».</span> <br>

</div>

**خط ۹: <span dir='ltr'>`help = "Seed 3 doctors with different notification preferences"`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`help`</span> = «توضیح». وقتی <span dir='ltr'>`python manage.py help`</span> بزنی، این متن دیده می‌شه.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`Seed`</span> = «بکار/پر کن».</span> <br>

</div>

**خط ۱۰: خالی**

**خط ۱۱: <span dir='ltr'>`def handle(self, *args, **options):`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`def handle(...)`</span> = «متد اصلی». Django این متد رو صدا می‌زنه.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`self`</span> = «خود».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`*args`</span> = «هر آرگومان موقعیتی». <span dir='ltr'>`*`</span> = «همه».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`**options`</span> = «هر آرگومان کلیدواژه‌ای». <span dir='ltr'>`**`</span> = «همه».</span> <br>

</div>

**خط ۱۲: <span dir='ltr'>`if Doctor.objects.exists():`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`Doctor.objects.exists()`</span> = «آیا حداقل یه پزشک هست؟».</span> <br>
<span dir='rtl'>• **یعنی:** «اگه قبلاً داده هست...».</span> <br>

</div>

**خط ۱۳: <span dir='ltr'>`self.stdout.write(self.style.WARNING("Already seeded. Skipping."))`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`self.stdout.write(...)`</span> = «چاپ کن به خروجی».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`self.style.WARNING(...)`</span> = «با رنگ زرد».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`"Already seeded. Skipping."`</span> = «قبلاً پر شده. رد می‌کنم».</span> <br>

</div>

**خط ۱۴: <span dir='ltr'>`return`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «خارج شو».</span> <br>

</div>

**خط ۱۵: خالی**

**خط ۱۶: <span dir='ltr'>`dr_maryam = Doctor.objects.create(`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «یه پزشک بساز، بریز توی `dr_maryam`».</span> <br>

</div>

**خط ۱۷–۲۰:**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`name="Dr. Maryam Ahmadi",`</span> = «اسم».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`email="maryam@clinic.com",`</span> = «ایمیل».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`phone="09121111111",`</span> = «تلفن».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`telegram_chat_id="100001",`</span> = «chat_id تلگرام».</span> <br>

</div>

**خط ۲۱: <span dir='ltr'>`)`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «بستن `create`».</span> <br>

</div>

**خط ۲۲: <span dir='ltr'>`NotificationPreference.objects.bulk_create([`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`NotificationPreference.objects.bulk_create([...])`</span> = **«چند رکورد یه‌جا بساز».** `bulk` = «دسته‌ای»، `create` = «بساز».</span> <br>
<span dir='rtl'>• **چرا `bulk_create`؟** خیلی سریع‌تر از `create` توی حلقه. یه کوئری، نه ۶ تا.</span> <br>

</div>

**خط ۲۳–۲۸:** شش ردیف <span dir='ltr'>`NotificationPreference`</span>. هر کدوم:

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`doctor=dr_maryam`</span> = «این پزشک».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`event_type=EventType.EMERGENCY`</span> = «نوع رویداد اورژانس».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`channel=Channel.SMS`</span> = «کانال SMS».</span> <br>

</div>

**خط ۲۹: <span dir='ltr'>`])`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «بستن لیست و `bulk_create`».</span> <br>

</div>

**خط ۳۰: خالی**

**خط ۳۱–۳۳:** دکتر علی (۳ تا preference).

**خط ۳۴: خالی**

**خط ۳۵–۳۷:** دکتر سارا (۳ تا preference).

**خط ۳۸: خالی**

**خط ۳۹: <span dir='ltr'>`self.stdout.write(self.style.SUCCESS(f"Created {Doctor.objects.count()} doctors"))`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «پیام سبز: `Created 3 doctors`».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`{Doctor.objects.count()}`</span> = «تعداد پزشک‌ها». `count` = «شمارش».</span> <br>

</div>

---

### 🔹 فایل ۱۲: `notify/templates/notify/dashboard.html` — قالب HTML (خط‌به‌خط)

```html
{% load static %}
<!DOCTYPE html>
<html>
<head>
  <title>Clinic Notifications</title>
  <link rel="stylesheet" href="{% static 'notify/style.css' %}">
</head>
<body>
  <div class="container">
    <h1>🏥 Clinic Notification System</h1>

    <div class="card">
      <h2>Create Event</h2>
      <form method="post" action="{% url 'create_event' %}">
        {% csrf_token %}
        <label>Event Type:</label>
        <select name="event_type" required>
          <option value="emergency">Emergency</option>
          <option value="lab_result">Lab Result</option>
          <option value="appointment">Appointment</option>
        </select>

        <label>Doctor:</label>
        <select name="doctor_id" required>
          {% for d in doctors %}
            <option value="{{ d.id }}">{{ d.name }}</option>
          {% endfor %}
        </select>

        <label>Patient ID:</label>
        <input type="text" name="patient_id" placeholder="e.g., P-1234">

        <label>Message:</label>
        <textarea name="message" rows="3" required></textarea>

        <button type="submit">Dispatch Event</button>
      </form>
    </div>

    <!-- Doctors section -->
    <div class="card">
      <h2>Doctors & Preferences</h2>
      {% for d in doctors %}
        <div class="doctor">
          <strong>{{ d.name }}</strong>
          <small>({{ d.email }} / {{ d.phone }}{% if d.telegram_chat_id %} / TG:{{ d.telegram_chat_id }}{% endif %})</small>
          <ul>
            {% for p in d.preferences.all %}
              <li>{{ p.event_type }} → {{ p.channel }}</li>
            {% empty %}
              <li class="muted">No preferences</li>
            {% endfor %}
          </ul>
        </div>
      {% endfor %}
    </div>

    <!-- Events section -->
    <div class="card">
      <h2>Recent Events</h2>
      <table>
        <thead>
          <tr><th>Type</th><th>Doctor</th><th>Patient</th><th>Dispatched</th></tr>
        </thead>
        <tbody id="events-body">
          {% for e in events %}
            <tr>
              <td><span class="badge {{ e.event_type }}">{{ e.event_type }}</span></td>
              <td>{{ e.doctor.name }}</td>
              <td>{{ e.patient_id }}</td>
              <td>{{ e.dispatched }}</td>
            </tr>
          {% empty %}
            <tr><td colspan="4" class="muted">No events</td></tr>
          {% endfor %}
        </tbody>
      </table>
    </div>

    <!-- Notifications section -->
    <div class="card">
      <h2>Recent Notifications</h2>
      <table>
        <thead>
          <tr><th>Channel</th><th>Status</th><th>Sent At</th><th>Error</th></tr>
        </thead>
        <tbody id="notifs-body">
          {% for n in notifications %}
            <tr>
              <td>{{ n.channel }}</td>
              <td><span class="status {{ n.status }}">{{ n.status }}</span></td>
              <td>{{ n.sent_at|default:"—" }}</td>
              <td class="muted">{{ n.error|default:"" }}</td>
            </tr>
          {% empty %}
            <tr><td colspan="4" class="muted">No notifications yet</td></tr>
          {% endfor %}
        </tbody>
      </table>
    </div>
  </div>

  <script>
    async function refresh() {
      const res = await fetch("{% url 'events_json' %}");
      const data = await res.json();

      const eventsTbody = document.getElementById("events-body");
      eventsTbody.innerHTML = data.events.length
        ? data.events.map(e => `
            <tr>
              <td><span class="badge ${e.event_type}">${e.event_type}</span></td>
              <td>${e.doctor__name}</td>
              <td>${e.patient_id}</td>
              <td>${e.dispatched}</td>
            </tr>`).join("")
        : '<tr><td colspan="4" class="muted">No events</td></tr>';

      const notifsTbody = document.getElementById("notifs-body");
      notifsTbody.innerHTML = data.notifications.length
        ? data.notifications.map(n => `
            <tr>
              <td>${n.channel}</td>
              <td><span class="status ${n.status}">${n.status}</span></td>
              <td>${n.sent_at || "—"}</td>
              <td class="muted">${n.error || ""}</td>
            </tr>`).join("")
        : '<tr><td colspan="4" class="muted">No notifications yet</td></tr>';
    }

    setInterval(refresh, 2000);
  </script>
</body>
</html>
```

**تشریح **خط‌به‌خط، کلمه‌به‌کلمه:**

**خط ۱: <span dir='ltr'>`{% load static %}`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`{% ... %}`</span> = **تگ قالب جنگو**. تگ = «دستور ویژه برای قالب».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`load`</span> = «بارگذاری کن».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`static`</span> = «کتابخونه‌ی static».</span> <br>
<span dir='rtl'>• **یعنی:** «کتابخونه‌ی `static` رو بارگذاری کن». بدون این، <span dir='ltr'>`{% static %}`</span> کار نمی‌کنه.</span> <br>

</div>

**خط ۲: <span dir='ltr'>`<!DOCTYPE html>`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`!DOCTYPE`</span> = «نوع سند».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`html`</span> = «HTML5».</span> <br>
<span dir='rtl'>• **یعنی:** «به مرورگر بگو این یه سند HTML5 هست».</span> <br>

</div>

**خط ۳: <span dir='ltr'>`<html>`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• ریشه‌ی سند.</span> <br>

</div>

**خط ۴: <span dir='ltr'>`<head>`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «بخش سر». چیزهایی که دیده نمی‌شن.</span> <br>

</div>

**خط ۵: <span dir='ltr'>`<title>Clinic Notifications</title>`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`title`</span> = «عنوان». متن تب مرورگر.</span> <br>

</div>

**خط ۶: <span dir='ltr'>`<link rel="stylesheet" href="{% static 'notify/style.css' %}">`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`link`</span> = «لینک». برای وصل کردن فایل خارجی.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`rel="stylesheet"`</span> = «نوع لینک: شیوه‌نامه (CSS)».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`href="..."`</span> = «آدرس فایل».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`{% static 'notify/style.css' %}`</span> = «آدرس فایل static». <span dir='ltr'>Django</span> خودش آدرس کامل رو می‌سازه.</span> <br>
<span dir='rtl'>• **یعنی:** «فایل CSS رو از پوشه‌ی static اپ `notify` لینک کن».</span> <br>

</div>

**خط ۷: <span dir='ltr'>`</head>`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «بستن سر».</span> <br>

</div>

**خط ۸: <span dir='ltr'>`<body>`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «بخش بدن». چیزهایی که دیده می‌شن.</span> <br>

</div>

**خط ۹: <span dir='ltr'>`<div class="container">`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`div`</span> = «تقسیم‌کننده/جعبه».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`class="container"`</span> = «کلاس CSS». برای استایل‌دهی.</span> <br>

</div>

**خط ۱۰: <span dir='ltr'>`<h1>🏥 Clinic Notification System</h1>`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`h1`</span> = «عنوان بزرگ (heading 1)».</span> <br>

</div>

**خط ۱۱: خالی**

**خط ۱۲: <span dir='ltr'>`<div class="card">`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «جعبه با کلاس `card`». برای ظاهر زیبا.</span> <br>

</div>

**خط ۱۳: <span dir='ltr'>`<h2>Create Event</h2>`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «عنوان دوم».</span> <br>

</div>

**خط ۱۴: <span dir='ltr'>`<form method="post" action="{% url 'create_event' %}">`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`form`</span> = «فرم».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`method="post"`</span> = «متد POST».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`action="{% url 'create_event' %}"`</span> = «به این آدرس بفرست». <span dir='ltr'>`{% url '...' %}`</span> = «آدرس با نام».</span> <br>
<span dir='rtl'>• **یعنی:** «این فرم رو با POST به <span dir='ltr'>`/events/create/`</span> بفرست».</span> <br>

</div>

**خط ۱۵: <span dir='ltr'>`{% csrf_token %}`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «توکن CSRF». یه `input` مخفی می‌سازه.</span> <br>
<span dir='rtl'>• **بدون این:** <span dir='ltr'>Django</span> POST رو رد می‌کنه (خطای 403).</span> <br>

</div>

**خط ۱۶: <span dir='ltr'>`<label>Event Type:</label>`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «برچسب».

</div>

**خط ۱۷: <span dir='ltr'>`<select name="event_type" required>`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`select`</span> = «لیست کشویی».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`name="event_type"`</span> = «اسم فیلد».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`required`</span> = «اجباری».</span> <br>

</div>

**خط ۱۸–۲۰: <span dir='ltr'>`<option value="...">...</option>`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`option`</span> = «گزینه».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`value`</span> = «مقدار». `Emergency` = «متن نمایش».</span> <br>

</div>

**خط ۲۱: <span dir='ltr'>`</select>`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «بستن لیست».</span> <br>

</div>

**خط ۲۲: خالی**

**خط ۲۳–۲۴:** مثل بالا. «Doctor:» و <span dir='ltr'>`<select>`</span>.

**خط ۲۵: <span dir='ltr'>`{% for d in doctors %}`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «حلقه». برای هر پزشک توی لیست `doctors`.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`d`</span> = «متغیر موقت».</span> <br>

</div>

**خط ۲۶: <span dir='ltr'>`<option value="{{ d.id }}">{{ d.name }}</option>`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`value="{{ d.id }}"`</span> = «مقدار: شناسه‌ی پزشک».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`{{ d.name }}`</span> = «متن: اسم پزشک».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`{{ ... }}`</span> = **متغیر قالب**. مقدار از ویو می‌آد.</span> <br>

</div>

**خط ۲۷: <span dir='ltr'>`{% endfor %}`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «پایان حلقه».</span> <br>

</div>

**خط ۲۸: <span dir='ltr'>`</select>`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «بستن لیست».</span> <br>

</div>

**خط ۲۹–۳۳:** <span dir='ltr'>«Patient ID»</span> (input) و <span dir='ltr'>«Message»</span> (textarea).

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`<input type="text" name="patient_id" placeholder="e.g., P-1234">`</span> = «فیلد متنی». `placeholder` = «متن راهنما».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`<textarea name="message" rows="3" required>`</span> = «فیلد متن چندخطی». <span dir='ltr'>`rows="3"`</span> = «۳ خط».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`</textarea>`</span> = «بستن».</span> <br>

</div>

**خط ۳۴: <span dir='ltr'>`<button type="submit">Dispatch Event</button>`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «دکمه ارسال».</span> <br>

</div>

**خط ۳۵: <span dir='ltr'>`</form>`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «بستن فرم».</span> <br>

</div>

**خط ۳۶: <span dir='ltr'>`</div>`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «بستن جعبه».</span> <br>

</div>

**خط ۳۷–۳۹:** بخش پزشکان (display).

**خط ۴۰: <span dir='ltr'>`{% for d in doctors %}`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «برای هر پزشک...».</span> <br>

</div>

**خط ۴۱: <span dir='ltr'>`<div class="doctor">`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «جعبه‌ی پزشک».</span> <br>

</div>

**خط ۴۲: <span dir='ltr'>`<strong>{{ d.name }}</strong>`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`strong`</span> = «متن ضخیم».</span> <br>

</div>

**خط ۴۳: <span dir='ltr'>`<small>({{ d.email }} / {{ d.phone }}{% if d.telegram_chat_id %} / TG:{{ d.telegram_chat_id }}{% endif %})</small>`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`small`</span> = «متن کوچیک».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`{% if ... %} ... {% endif %}`</span> = «اگه...».</span> <br>
<span dir='rtl'>• **یعنی:** «اگه `telegram_chat_id` وجود داشت، نمایشش بده».</span> <br>

</div>

**خط ۴۴: <span dir='ltr'>`<ul>`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «لیست نامرتب».</span> <br>

</div>

**خط ۴۵: <span dir='ltr'>`{% for p in d.preferences.all %}`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «برای هر preference از پزشک». <span dir='ltr'>`d.preferences.all`</span> = «همه‌ی preferences این پزشک».</span> <br>

</div>

**خط ۴۶: <span dir='ltr'>`<li>{{ p.event_type }} → {{ p.channel }}</li>`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`li`</span> = «آیتم لیست».</span> <br>
<span dir='rtl'>• «نوع رویداد ← کانال».</span> <br>

</div>

**خط ۴۷: <span dir='ltr'>`{% empty %}`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «اگه لیست خالی بود...».</span> <br>

</div>

**خط ۴۸: <span dir='ltr'>`<li class="muted">No preferences</li>`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «...این رو نشون بده».</span> <br>

</div>

**خط ۴۹: <span dir='ltr'>`{% endfor %}`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «پایان حلقه».</span> <br>

</div>

**خط ۵۰: <span dir='ltr'>`</ul>`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «بستن لیست».</span> <br>

</div>

**خط ۵۱: <span dir='ltr'>`</div>`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «بستن جعبه‌ی پزشک».</span> <br>

</div>

**خط ۵۲: <span dir='ltr'>`{% endfor %}`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «پایان حلقه‌ی پزشکان».</span> <br>

</div>

**خط ۵۳: <span dir='ltr'>`</div>`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «بستن جعبه».</span> <br>

</div>

**خط ۵۴–۵۸:** جدول رویدادها. (مشابه قبل).

**خط ۵۹: <span dir='ltr'>`<td><span class="badge {{ e.event_type }}">{{ e.event_type }}</span></td>`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`span`</span> = «قطعه کوچیک».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`class="badge {{ e.event_type }}"`</span> = «کلاس: `badge` + نوع رویداد». این‌طوری رنگ متفاوت برای هر نوع.</span> <br>

</div>

**خط ۶۰–۶۴:** بقیه ستون‌ها.

**خط ۶۵: <span dir='ltr'>`{% empty %}`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «اگه لیست خالی...».</span> <br>

</div>

**خط ۶۶: <span dir='ltr'>`<tr><td colspan="4" class="muted">No events</td></tr>`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`colspan="4"`</span> = «۴ ستون ادغام کن». برای نمایش پیام در کل عرض.</span> <br>

</div>

**خط ۶۷–۶۹:** «جدول اعلان‌ها».

**خط ۷۰: <span dir='ltr'>`<td>{{ n.sent_at|default:"—" }}</td>`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`n.sent_at`</span> = «زمان ارسال».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`|default:"—"`</span> = **فیلتر `default`.** اگه `sent_at` خالی بود، `—` نشون بده.</span> <br>

</div>

**خط ۷۱–۹۵: <span dir='ltr'>`<script>`</span> — JavaScript**

**خط ۷۲: <span dir='ltr'>`async function refresh() {`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`async`</span> = «می‌تونه `await` داشته باشه».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`function refresh()`</span> = «تابع refresh».</span> <br>

</div>

**خط ۷۳: <span dir='ltr'>`const res = await fetch("{% url 'events_json' %}");`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`const`</span> = «متغیر ثابت».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`await fetch(...)`</span> = «درخواست بفرست، صبر کن تا پاسخ بیاد».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`fetch`</span> = «درخواست HTTP».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`"{% url 'events_json' %}"`</span> = «آدرس API JSON».</span> <br>

</div>

**خط ۷۴: <span dir='ltr'>`const data = await res.json();`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`res.json()`</span> = «پاسخ رو به شیء JavaScript تبدیل کن».</span> <br>

</div>

**خط ۷۵: خالی**

**خط ۷۶: <span dir='ltr'>`const eventsTbody = document.getElementById("events-body");`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`document`</span> = «سند».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`.getElementById("events-body")`</span> = «عنصر با `id=events-body`».</span> <br>
<span dir='rtl'>• «جدول رو بگیر».</span> <br>

</div>

**خط ۷۷: <span dir='ltr'>`eventsTbody.innerHTML = data.events.length`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`innerHTML`</span> = «محتوای HTML».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`data.events.length`</span> = «تعداد رویدادها».</span> <br>

</div>

**خط ۷۸: <span dir='ltr'>`? data.events.map(e => \``</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`? :`</span> = **عملگر سه‌تایی (ternary).** «اگه شرط، این؛ وگرنه اون».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`.map(e => ...)`</span> = «برای هر `e`، این کار رو کن».</span> <br>
<span dir='rtl'>• بک‌تیک (\`) = «template literal».</span> <br>

</div>

**خط ۷۹–۸۵:** HTML هر ردیف با متغیرها (<span dir='ltr'>`${e.event_type}`</span> و ...).

**خط ۸۶: <span dir='ltr'>`.join("")`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «همه رو به هم بچسبون».</span> <br>

</div>

**خط ۸۷: <span dir='ltr'>`: '<tr>...</tr>';`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «اگه خالی بود، این رو نشون بده».</span> <br>

</div>

**خط ۸۸–۹۵:** مثل بالا، برای notifications.

**خط ۹۶: خالی**

**خط ۹۷: <span dir='ltr'>`setInterval(refresh, 2000);`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`setInterval(f, ms)`</span> = «هر `ms` میلی‌ثانیه، `f` رو صدا بزن».</span> <br>
<span dir='rtl'>• «هر ۲۰۰۰ میلی‌ثانیه (۲ ثانیه)، `refresh`».</span> <br>

</div>

---

### 🔹 فایل ۱۳: `notify/static/notify/style.css`

```css
body {
    font-family: sans-serif;
    background: #f5f7fa;
    margin: 0;
    padding: 20px;
}

.card {
    background: white;
    border-radius: 8px;
    padding: 20px;
    margin-bottom: 20px;
    box-shadow: 0 1px 4px rgba(0, 0, 0, 0.08);
}

.badge.emergency { background: #d32f2f; }
.badge.lab_result { background: #f57c00; }
.badge.appointment { background: #1976d2; }

.status.queued { background: #888; }
.status.sent { background: #2e7d32; }
.status.failed { background: #c62828; }
```

**تشریح **خط‌به‌خط، کلمه‌به‌کلمه:**

**خط ۱: <span dir='ltr'>`body {`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`body`</span> = «بدن صفحه».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`{`</span> = «شروع بلوک استایل».</span> <br>

</div>

**خط ۲: <span dir='ltr'>`font-family: sans-serif;`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`font-family`</span> = «خانواده فونت».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`sans-serif`</span> = «فونت بدون دندانه» (مثل Arial).</span> <br>

</div>

**خط ۳: <span dir='ltr'>`background: #f5f7fa;`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`background`</span> = «پس‌زمینه».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`#f5f7fa`</span> = یه کد رنگ (آبی خیلی کم‌رنگ).</span> <br>

</div>

**خط ۴: <span dir='ltr'>`margin: 0;`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`margin`</span> = «حاشیه بیرونی». ۰ = «هیچ».</span> <br>

</div>

**خط ۵: <span dir='ltr'>`padding: 20px;`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`padding`</span> = «حاشیه داخلی». ۲۰ پیکسل.</span> <br>

</div>

**خط ۶: <span dir='ltr'>`}`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «بستن بلوک».</span> <br>

</div>

**خط ۸–۱۴: <span dir='ltr'>`.card { ... }`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`.card`</span> = «کلاس `card`».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`background: white;`</span> = «پس‌زمینه سفید».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`border-radius: 8px;`</span> = «گوشه‌های گرد ۸ پیکسل».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`padding: 20px;`</span> = «حاشیه داخلی ۲۰ پیکسل».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`margin-bottom: 20px;`</span> = «حاشیه پایین ۲۰ پیکسل».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`box-shadow: 0 1px 4px rgba(0, 0, 0, 0.08);`</span> = «سایه‌ی ملایم».</span> <br>

</div>

**خط ۱۶: <span dir='ltr'>`.badge.emergency { background: #d32f2f; }`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`.badge.emergency`</span> = «عنصری که هم کلاس `badge` داره هم `emergency`».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`#d32f2f`</span> = «قرمز تیره».</span> <br>

</div>

**خط ۱۷: <span dir='ltr'>`.badge.lab_result { background: #f57c00; }`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «نارنجی».</span> <br>

</div>

**خط ۱۸: <span dir='ltr'>`.badge.appointment { background: #1976d2; }`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «آبی».</span> <br>

</div>

**خط ۲۰: <span dir='ltr'>`.status.queued { background: #888; }`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «خاکستری».</span> <br>

</div>

**خط ۲۱: <span dir='ltr'>`.status.sent { background: #2e7d32; }`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «سبز تیره».</span> <br>

</div>

**خط ۲۲: <span dir='ltr'>`.status.failed { background: #c62828; }`</span>**

<div align='right' dir='rtl'>

<span dir='rtl'>• «قرمز».</span> <br>

</div>

---

## 🚀 بخش ۵: اجرا و تست

### ترمینال ۱ — راه‌اندازی

```powershell
cd projects/17-multichannel-notifications
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_data
```

**انتظار:** <span dir='ltr'>`Created 3 doctors, 10 preferences`</span>.

### ترمینال ۲ — Django

```powershell
python manage.py runserver 8002
```

### ترمینال ۳ — Worker <span dir='ltr'>`critical`</span>

```powershell
celery -A config worker -Q critical --loglevel=info --pool=solo -n critical@%h
```

### ترمینال ۴ — Worker <span dir='ltr'>`default,low`</span>

```powershell
celery -A config worker -Q default,low --loglevel=info --pool=solo -n default_low@%h
```

---

## 🧪 بخش ۶: تست‌ها

### تست ۱ — اورژانس برای دکتر مریم

<div align='right' dir='rtl'>

<span dir='rtl'>1. برو به <span dir='ltr'>`http://127.0.0.1:8002/`</span></span> <br>
<span dir='rtl'>2. **<span dir='ltr'>Event Type</span>:** <span dir='ltr'>Emergency</span></span> <br>
<span dir='rtl'>3. **<span dir='ltr'>Doctor</span>:** <span dir='ltr'>Dr. Maryam Ahmadi</span></span> <br>
<span dir='rtl'>4. **<span dir='ltr'>Patient</span>:** <span dir='ltr'>P-1234</span></span> <br>
<span dir='rtl'>5. **<span dir='ltr'>Message</span>:** <span dir='ltr'>«Patient #P-1234 has critical blood pressure!»</span></span> <br>
<span dir='rtl'>6. **<span dir='ltr'>Dispatch Event</span>**</span> <br>

</div>

**انتظار در ترمینال `critical`:** سه خط چاپ — <span dir='ltr'>`[SMS]`</span>، <span dir='ltr'>`[TELEGRAM]`</span>، و <span dir='ltr'>`succeeded: 'In-app notification stored'`</span>.

**انتظار در داشبورد:** ۳ اعلان (<span dir='ltr'>sms</span>، <span dir='ltr'>telegram</span>، <span dir='ltr'>in_app</span>) همه `sent`.

### تست ۲ — آزمایش برای دکتر علی

**انتظار در ترمینال <span dir='ltr'>`default,low`</span>:** متن ایمیل چاپ می‌شه.

### تست ۳ — نوبت برای دکتر سارا

**انتظار:** ۱ اعلان <span dir='ltr'>`in_app`</span> <span dir='ltr'>`sent`</span> در صف `low`.

---

## ✅ بخش ۷: چک‌لیست موفقیت

<div align='right' dir='rtl'>

<span dir='rtl'>• [ ] <span dir='ltr'>`memurai-cli ping`</span> ← `PONG`</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>`python manage.py migrate`</span> بدون خطا</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>`python manage.py seed_data`</span> ← <span dir='ltr'>3 doctors</span>, <span dir='ltr'>10 preferences</span></span> <br>
<span dir='rtl'>• [ ] سه ترمینال روشن</span> <br>
<span dir='rtl'>• [ ] تست ۱ (اورژانس - مریم): ۳ اعلان sent</span> <br>
<span dir='rtl'>• [ ] تست ۲ (آزمایش - علی): ۱ اعلان <span dir='ltr'>email</span> sent</span> <br>
<span dir='rtl'>• [ ] تست ۳ (نوبت - سارا): ۱ اعلان <span dir='ltr'>in_app</span> sent</span> <br>
<span dir='rtl'>• [ ] داشبورد هر ۲ ثانیه به‌روز می‌شه</span> <br>

</div>

---

## 🧠 بخش ۸: جمع‌بندی

### این پروژه چه چیزی به ما یاد داد؟

<div align='right' dir='rtl'>

<span dir='rtl'>1. **<span dir='ltr'>Fan-out</span>** — یه رویداد، چند کانال.</span> <br>
<span dir='rtl'>2. **صف اولویت‌دار** — <span dir='ltr'>`critical`</span>، <span dir='ltr'>`default`</span>، <span dir='ltr'>`low`</span>.</span> <br>
<span dir='rtl'>3. **Routing صریح با <span dir='ltr'>`apply_async(queue=...)`</span>.**</span> <br>
<span dir='rtl'>4. **<span dir='ltr'>Idempotency</span>** — <span dir='ltr'>`unique_together`</span> + <span dir='ltr'>`get_or_create`</span>.</span> <br>
<span dir='rtl'>5. **Retry خودکار** — <span dir='ltr'>`autoretry_for`</span> + <span dir='ltr'>`max_retries`</span> + <span dir='ltr'>`retry_backoff`</span>.</span> <br>
<span dir='rtl'>6. **مدل‌های Django** — <span dir='ltr'>`ForeignKey`</span>، <span dir='ltr'>`TextChoices`</span>، <span dir='ltr'>`unique_together`</span>.</span> <br>
<span dir='rtl'>7. **<span dir='ltr'>`select_related`</span> و `prefetch_related`.**</span> <br>
<span dir='rtl'>8. **<span dir='ltr'>CSRF token</span>.**</span> <br>
<span dir='rtl'>9. **<span dir='ltr'>Polling</span>** — به‌روزرسانی زنده‌ی UI.</span> <br>
<span dir='rtl'>10. **<span dir='ltr'>`bulk_create`</span>** — ساخت دسته‌ای.</span> <br>

</div>

---

## ⚠️ بخش ۹: نکته امنیتی

<div align='center' dir='rtl'>

| تنظیم |<span dir='rtl'> فعلی (dev) </span>|<span dir='rtl'> نیاز production </span>|
|-------|-----------|-----------------|
| <span dir='ltr'>`SECRET_KEY`</span> |<span dir='rtl'> پیش‌فرض </span>|<span dir='rtl'> راز تصادفی در <span dir='ltr'>`.env`</span> </span>|
| <span dir='ltr'>`DEBUG`</span> | <span dir='ltr'>`True`</span> | <span dir='ltr'>`False`</span> |
| <span dir='ltr'>`TELEGRAM_BOT_TOKEN`</span> |<span dir='rtl'> داخل کد </span>|<span dir='rtl'> در <span dir='ltr'>`.env`</span> (فقط) </span>|
| <span dir='ltr'>Redis auth</span> |<span dir='rtl'> ندارد </span>|<span dir='rtl'> رمز + <span dir='ltr'>`bind 127.0.0.1`</span> </span>|
| <span dir='ltr'>SMS API</span> |<span dir='rtl'> شبیه‌سازی </span>| <span dir='ltr'>Kavenegar</span> / <span dir='ltr'>Twilio</span> |

</div>

**کجا پوشش می‌دهیم:** درس ۲۸ تا ۳۲ (فصل دیپلوی).

---

## ⏭ بخش ۱۰: جلسه بعد

**درس ۱۸ — Web Scraping Pipeline**

فایل: `fa/18-web-scraping-pipeline/README.md`

**قبل از جلسه بعد:** پروژه ۱۷ را یک بار دیگر از صفر بساز و کدها را **خودت تایپ کن**.
