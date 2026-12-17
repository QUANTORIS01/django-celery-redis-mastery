<div align='right' dir='rtl'>

[🇬🇧 English](/en/18-web-scraping-pipeline/README.md)

</div>

# درس ۱۸ — خط لوله‌ی وب‌اسکرپینگ (رادار فریلنسری)

## 🎯 هدف این درس

در پایان این درس:

<div align='right' dir='rtl'>

<span dir='rtl'>• می‌فهمی **وب‌اسکرپینگ** چیه و چرا برای یه خط لوله‌ی داده لازمه.</span> <br>
<span dir='rtl'>• **هر خط از هر فایل** رو کامل، کلمه‌به‌کلمه، بدون جا انداختن یاد می‌گیری.</span> <br>
<span dir='rtl'>• هر مفهوم Celery و Redis رو **همون‌جا** با مثال روزمره مرور می‌کنی.</span> <br>
<span dir='rtl'>• پکیج‌های خارجی (<span dir='ltr'>`requests`</span>، <span dir='ltr'>`feedparser`</span>، <span dir='ltr'>`redis`</span>) رو **از صفر** یاد می‌گیری.</span> <br>
<span dir='rtl'>• یاد می‌گیری چطور <span dir='ltr'>Chord</span>، <span dir='ltr'>Beat</span>، <span dir='ltr'>Rate Limit</span>، <span dir='ltr'>Distributed Lock</span>، <span dir='ltr'>Retry</span>، <span dir='ltr'>Idempotency</span> و <span dir='ltr'>DLQ</span> رو در یک پروژه‌ی واقعی پیاده کنی.</span> <br>

</div>

---

## 🧠 بخش ۱: این پروژه چیه؟ (داستان روزمره)

### تصور کن...

تو یه **پلتفرم فریلنسری** داری (مثل پونیشا، کارلنسر، Upwork). کاربرات **فریلنسر** هستن.

هر روز صبح، فریلنسرها بیدار می‌شن و باید برن چند تا سایت مختلف رو بگردن، دنبال پروژه‌هایی که به مهارتشون می‌خوره. **این کار ساعت‌ها وقت می‌بره.**

**راه‌حل چیه؟** یه سیستم که **خودکار** بره همه‌ی سایت‌ها رو بگرده، پروژه‌ها رو جمع کنه، با مهارت‌های هر کاربر تطبیق بده، و **فقط پروژه‌های متناسب** رو بهش نشون بده.

### مشکل چیه؟

سه تا مشکل اساسی:

<div align='right' dir='rtl'>

<span dir='rtl'>**۱. کندیه:** اسکرپ کردن هر سایت ۵ تا ۱۵ ثانیه طول می‌کشه. اگه توی همون درخواست کاربر انجام بشه، صفحه ۱۰ ثانیه گیر می‌کنه.</span> <br>
<span dir='rtl'>**۲. خطاپذیره:** شبکه قطع می‌شه، سایت مقصد ۵۰۳ می‌ده، IP بلاک می‌شه. باید **Retry** داشته باشیم.</span> <br>
<span dir='rtl'>**۳. تکراریه:** اگه هر ۵ دقیقه اسکرپ کنیم، همون پروژه‌ها ۱۰۰ بار ذخیره می‌شن. باید **Dedup** داشته باشیم.</span> <br>

</div>

**راه‌حل؟** Celery + Redis.

---

## ⚠️ نکته‌ی حقوقی (خیلی مهم!)

قبل از هر خط کد:

<div align='right' dir='rtl'>

<span dir='rtl'>• **بسیاری از سایت‌ها** (<span dir='ltr'>Upwork</span>، <span dir='ltr'>Fiverr</span>، <span dir='ltr'>Freelancer</span>، پونیشا و...) در **Terms of Service** (شرایط استفاده) خودشون **اسکرپینگ رو ممنوع کردن**.</span> <br>
<span dir='rtl'>• اسکرپ کردن این سایت‌ها می‌تونه به **بلاک IP**، **بن شدن اکانت**، یا حتی **شکایت حقوقی** منجر بشه.</span> <br>
<span dir='rtl'>• **راه درست در Production** (محیط واقعی): اول **API رسمی**، بعد **RSS** یا **Sitemap**، و در نهایت اگه هیچ‌کدوم نبود، **robots.txt** رو بخون و **Rate Limit** رعایت کن.</span> <br>
<span dir='rtl'>• توی این درس، برای **دموی اخلاقی**، از سایت‌های با **API عمومی** استفاده می‌کنیم: <span dir='ltr'>Remotive</span> و <span dir='ltr'>Jobicy</span>. و یک <span dir='ltr'>MockScraper</span> برای تست بدون اینترنت.</span> <br>

</div>

---

## 🛠️ این پروژه چه چیزهایی می‌سازیم؟

<div align='right' dir='rtl'>

<span dir='rtl'>1. مدل <span dir='ltr'>`Skill`</span> — مهارت‌ها</span> <br>
<span dir='rtl'>2. مدل <span dir='ltr'>`UserProfile`</span> — پروفایل کاربر</span> <br>
<span dir='rtl'>3. مدل <span dir='ltr'>`Source`</span> — منابع</span> <br>
<span dir='rtl'>4. مدل <span dir='ltr'>`RawPost`</span> — پست‌های اسکرپ‌شده</span> <br>
<span dir='rtl'>5. مدل <span dir='ltr'>`Match`</span> — تطبیق‌ها</span> <br>
<span dir='rtl'>6. اسکرپرها (<span dir='ltr'>Mock</span>، <span dir='ltr'>Remotive</span>، <span dir='ltr'>Jobicy</span>، <span dir='ltr'>RSS</span>)</span> <br>
<span dir='rtl'>7. سرویس‌های <span dir='ltr'>Redis</span> (<span dir='ltr'>Dedup</span>، <span dir='ltr'>Rate Limit</span>، <span dir='ltr'>Lock</span>، <span dir='ltr'>Progress</span>)</span> <br>
<span dir='rtl'>8. موتور تطبیق (<span dir='ltr'>Skill Extractor</span> + <span dir='ltr'>Matcher</span>)</span> <br>
<span dir='rtl'>9. تسک‌های <span dir='ltr'>Celery</span> (<span dir='ltr'>Chord</span>، <span dir='ltr'>Beat</span>، <span dir='ltr'>DLQ</span>)</span> <br>
<span dir='rtl'>10. داشبورد کاربر + اکشن ادمین</span> <br>

</div>

---

## 🧰 پیش‌نیازها

<div align='right' dir='rtl'>

### <span dir='rtl'>۱. Python 3.10 یا بالاتر</span>

</div>

```powershell
python --version
```

**انتظار:** چیزی مثل `Python 3.14.0`.

<div align='right' dir='rtl'>

### <span dir='rtl'>۲. Redis در حال اجرا</span>

</div>

```bash
memurai-cli ping
```

**انتظار:** `PONG`.

<div align='right' dir='rtl'>

### <span dir='rtl'>۳. Django 5.2.8 یا بالاتر (مهم!)</span>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>⚠️ **هشدار:** اگه از **Python 3.14** استفاده می‌کنی، Django نسخه <span dir='ltr'>۵.۰.x</span> **کرش می‌کنه** (خطای <span dir='ltr'>`AttributeError: 'super' object has no attribute 'dicts'`</span>). Django باید <span dir='ltr'>`>=5.2.8`</span> باشه.</span> <br>

</div>

### ۴. ویندوز: Worker Celery با <span dir='ltr'>`--pool=solo`</span>

<div align='right' dir='rtl'>

<span dir='rtl'>⚠️ **هشدار دوم:** توی ویندوز، Worker سلری پیش‌فرض (`prefork`) کار نمی‌کنه. باید از <span dir='ltr'>`--pool=solo`</span> استفاده کنی.</span> <br>

</div>

---

## 📁 ساختار پروژه

```
18-freelance-radar/
├── requirements.txt
├── manage.py
├── config/
│   ├── __init__.py
│   ├── celery.py
│   ├── settings.py
│   └── urls.py
├── accounts/
│   ├── models.py
│   ├── admin.py
│   └── migrations/
└── radar/
    ├── models.py
    ├── admin.py
    ├── tasks.py
    ├── signals.py
    ├── apps.py
    ├── scrapers/
    │   ├── base.py
    │   ├── mock.py
    │   ├── remotive.py
    │   ├── jobicy.py
    │   ├── rss.py
    │   └── registry.py
    ├── services/
    │   ├── redis_client.py
    │   ├── dedup.py
    │   ├── rate_limit.py
    │   ├── lock.py
    │   ├── progress.py
    │   ├── skill_extractor.py
    │   └── matcher.py
    ├── management/commands/
    │   ├── seed_skills.py
    │   └── seed_sources.py
    ├── templates/radar/
    │   ├── base.html
    │   ├── dashboard.html
    │   └── registration/login.html
    ├── static/radar/css/radar.css
    ├── views.py
    └── urls.py
```

---

## 🛠️ بخش ۲: ساخت پروژه، قدم‌به‌قدم

### قدم ۱: پوشه و venv

```powershell
cd projects
mkdir 18-freelance-radar
cd 18-freelance-radar
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**تشریح کلمه‌به‌کلمه:**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`cd projects`</span> = «برو داخل پوشه‌ی <span dir='ltr'>projects</span>». <span dir='ltr'>`cd`</span> = <span dir='ltr'>Change Directory</span> = «تغییر پوشه».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`mkdir 18-freelance-radar`</span> = «پوشه‌ی جدید بساز». <span dir='ltr'>`mkdir`</span> = Make Directory = «پوشه بساز».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`python -m venv .venv`</span> = «محیط مجازی بساز». `python` = پایتون، <span dir='ltr'>`-m`</span> = ماژول، `venv` = محیط مجازی، <span dir='ltr'>`.venv`</span> = اسم پوشه.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`.venv\Scripts\Activate.ps1`</span> = «فعالش کن». از این لحظه هر `pip install` توی <span dir='ltr'>`.venv`</span> نصب می‌شه.</span> <br>

</div>

### قدم ۲: ساخت پروژه و اپ‌ها

```powershell
django-admin startproject config .
python manage.py startapp accounts
python manage.py startapp radar
```

**تشریح:**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`django-admin startproject config .`</span> = «پروژه‌ی جنگو به اسم `config` توی همین پوشه». نقطه (`.`) = «همین‌جا».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`python manage.py startapp accounts`</span> = «اپ `accounts` بساز». اپ = «بخش مشخصی از پروژه».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`python manage.py startapp radar`</span> = «اپ `radar` بساز».</span> <br>

</div>

### قدم ۳: پوشه‌های اضافی

```powershell
mkdir radar\scrapers
mkdir radar\services
mkdir radar\templates\radar
mkdir radar\templates\registration
mkdir radar\static\radar\css
mkdir radar\management
mkdir radar\management\commands
type nul > radar\scrapers\__init__.py
type nul > radar\services\__init__.py
type nul > radar\management\__init__.py
type nul > radar\management\commands\__init__.py
type nul > radar\urls.py
type nul > radar\views.py
type nul > radar\tasks.py
```

**تشریح:**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`mkdir radar\scrapers`</span> = «پوشه‌ی اسکرپرها».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`mkdir radar\services`</span> = «پوشه‌ی سرویس‌ها».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`mkdir radar\templates\radar`</span> = «پوشه‌ی قالب‌ها». طبق قرارمون، داخل خود اپ.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`mkdir radar\templates\registration`</span> = «پوشه‌ی لاگین». Django **خودش** اینجا رو برای فرم لاگین پیش‌فرض نگاه می‌کنه.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`type nul > ...\__init__.py`</span> = «فایل خالی بساز». پایتون نیاز داره هر پوشه یه <span dir='ltr'>`__init__.py`</span> داشته باشه تا «پکیج» شناخته بشه.</span> <br>

</div>

---

## 💻 بخش ۳: کدها، **خط‌به‌خط، کلمه‌به‌کلمه**

### 🔹 فایل ۱: `requirements.txt`

```text
Django>=5.2.8,<5.3
celery==5.4.0
redis>=6.1.0
packaging==24.2
requests==2.32.3
feedparser==6.0.11
```

**این فایل چیه؟** مثل **لیست خرید** supermarket. قبل از اینکه پروژه کار کنه، باید یه سری پکیج نصب بشن. این فایل می‌گه کدوم‌ها.

**تشریح تک‌تک خطوط:**

<div align='center' dir='rtl'>

| خط | تشریح کلمه‌به‌کلمه |
|----|---------------------|
| <span dir='ltr'>`Django>=5.2.8,<5.3`</span> |<span dir='rtl'> <span dir='rtl'>• `Django` = اسم فریم‌ورک وب.</span><br> <span dir='rtl'>• <span dir='ltr'>`>=`</span> = «بزرگ‌تر یا مساوی».</span><br> <span dir='rtl'>• <span dir='ltr'>`5.2.8`</span> = حداقل نسخه.</span><br> <span dir='rtl'>• `,` = «و».</span><br> <span dir='rtl'>• <span dir='ltr'>`<5.3`</span> = «کمتر از ۵.۳».</span><br> <span dir='rtl'>• **چرا بازه؟** چون ۵.۲.۸ با Python 3.14 سازگاره، ولی ۵.۳ رفتارش ممکنه عوض بشه.</span> </span>|
| <span dir='ltr'>`celery==5.4.0`</span> |<span dir='rtl'> <span dir='rtl'>• <span dir='ltr'>`celery`</span> = کتابخونه‌ی صف تسک.</span><br> <span dir='rtl'>• `==` = «دقیقاً برابر».</span><br> <span dir='rtl'>• <span dir='ltr'>`5.4.0`</span> = شماره نسخه.</span><br> <span dir='rtl'>• **کل خط:** «Celery دقیقاً نسخه ۵.۴.۰».</span><br> </span>|
| <span dir='ltr'>`redis>=6.1.0`</span> |<span dir='rtl'> <span dir='rtl'>• <span dir='ltr'>`redis`</span> = کلاینت Redis برای پایتون.</span><br> <span dir='rtl'>• <span dir='ltr'>`>=`</span> = «این یا بالاتر».</span><br> <span dir='rtl'>• **چرا <span dir='ltr'>`>=`</span>؟** چون Celery از طریق `kombu` به Redis نسخه ۶.۱.۰ یا بالاتر نیاز داره.</span><br> </span>|
| <span dir='ltr'>`packaging==24.2`</span> |<span dir='rtl'> • `packaging` = کتابخونه‌ی کوچیک که Celery برای مقایسه‌ی نسخه‌ها استفاده می‌کنه. </span>|
| <span dir='ltr'>`requests==2.32.3`</span> |<span dir='rtl'> • `requests` = کتابخونه‌ی HTTP client. برای صدا زدن APIها و گرفتن HTML. </span>|
| <span dir='ltr'>`feedparser==6.0.11`</span> |<span dir='rtl'> • `feedparser` = پارسر RSS/Atom. برای منابعی که فید RSS دارن. </span>|

</div>

**نصب:**

```powershell
pip install -r requirements.txt
```

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`pip`</span> = ابزار نصب پکیج‌های پایتون.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`install`</span> = «نصب کن».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`-r`</span> = «از فایل بخون».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`requirements.txt`</span> = اسم فایل.</span> <br>

</div>

---

### 🔹 فایل ۲: `config/celery.py`

```python
"""Celery application configuration for the Freelance Radar project."""

import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

app = Celery("config")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

app.conf.broker_connection_retry_on_startup = True


@app.task(bind=True, ignore_result=True)
def debug_task(self):
    """Simple task used to verify the worker is running."""
    print(f"Request: {self.request!r}")
```

**این فایل چیه؟** **مغز Celery**. قبل از هر کاری، Celery باید بدونه تنظیماتش کجاست، تسک‌هاش کجان، چطور به Redis وصل بشه.

**تشریح تک‌تک خطوط:**

<div align='center' dir='rtl'>

| خط | تشریح |
|----|-------|
| <span dir='ltr'>`"""..."""`</span> |<span dir='rtl'> «Docstring». یه متن توضیحی که پایتون نادیده می‌گیره ولی برای مستندسازی خوبه. </span>|
| <span dir='ltr'>`import os`</span> |<span dir='rtl'> «وارد کن». <span dir='ltr'>`os`</span> = Operating System = «سیستم‌عامل». برای دسترسی به متغیرهای محیطی. </span>|
| <span dir='ltr'>`from celery import Celery`</span> |<span dir='rtl'> «از پکیج `celery`، کلاس `Celery` رو وارد کن». کلاس = «قالب». </span>|
| <span dir='ltr'>`os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")`</span> |<span dir='rtl'> <span dir='rtl'>• `os.environ` = «متغیرهای محیطی سیستم‌عامل».</span><br> <span dir='rtl'>• `setdefault` = «اگه از قبل بود، دست نزن».</span><br> <span dir='rtl'>• `"DJANGO_SETTINGS_MODULE"` = «کلید».</span><br> <span dir='rtl'>• `"config.settings"` = «مقدار» = «فایل `config/settings.py`».</span><br> <span dir='rtl'>• **چرا حیاتیه؟** Celery **قبل از** Django بالا میاد. Django هنوز نیست که بهش بگه تنظیمات کجاست.</span><br> </span>|
| <span dir='ltr'>`app = Celery("config")`</span> |<span dir='rtl'> <span dir='rtl'>• `app` = اسم متغیر.</span><br> <span dir='rtl'>• <span dir='ltr'>`Celery("config")`</span> = «از کلاس `Celery` نمونه بساز، اسم <span dir='ltr'>`"config"`</span> بذار».</span><br> </span>|
| <span dir='ltr'>`app.config_from_object("django.conf:settings", namespace="CELERY")`</span> |<span dir='rtl'> <span dir='rtl'>• `config_from_object` = «تنظیمات رو از این منبع بخون».</span><br> <span dir='rtl'>• <span dir='ltr'>`"django.conf:settings"`</span> = «فایل `settings.py` جنگو».</span><br> <span dir='rtl'>• <span dir='ltr'>`namespace="CELERY"`</span> = «فقط کلیدهایی که با <span dir='ltr'>`CELERY_`</span> شروع می‌شن».</span><br> <span dir='rtl'>• **چرا فقط <span dir='ltr'>`CELERY_`</span>؟** چون `settings.py` کلی تنظیمات دیگه داره (`SECRET_KEY` و...).</span><br> </span>|
| <span dir='ltr'>`app.autodiscover_tasks()`</span> |<span dir='rtl'> <span dir='rtl'>• «خودت برو تسک‌ها رو پیدا کن». Celery می‌ره توی همه اپ‌ها، دنبال `tasks.py` می‌گرده.</span><br> <span dir='rtl'>• **بدون این، تسک‌ها شناخته نمی‌شن.**</span><br> </span>|
| <span dir='ltr'>`app.conf.broker_connection_retry_on_startup = True`</span> |<span dir='rtl'> <span dir='rtl'>• `app.conf` = «تنظیمات Celery».</span><br> <span dir='rtl'>• `broker_connection_retry_on_startup` = «تلاش مجدد برای اتصال به Broker هنگام شروع».</span><br> <span dir='rtl'>• <span dir='ltr'>`= True`</span> = «فعال».</span><br> </span>|
| <span dir='ltr'>`@app.task(bind=True, ignore_result=True)`</span> |<span dir='rtl'> <span dir='rtl'>• <span dir='ltr'>`@app.task`</span> = «دکوراتور تسک».</span><br> <span dir='rtl'>• `bind=True` = «اولین پارامتر تابع `self` باشه».</span><br> <span dir='rtl'>• `ignore_result=True` = «نتیجه‌ش رو ذخیره نکن».</span><br> </span>|
| <span dir='ltr'>`def debug_task(self):`</span> |<span dir='rtl'> • «یه تابع ساده برای تست Worker». <span dir='ltr'>`self`</span> به خاطر <span dir='ltr'>`bind=True`</span>. </span>|
| <span dir='ltr'>`print(f"Request: {self.request!r}")`</span> |<span dir='rtl'> <span dir='rtl'>• <span dir='ltr'>`f"..."`</span> = f-string (متن با متغیر).</span><br> <span dir='rtl'>• <span dir='ltr'>`{self.request}`</span> = «اطلاعات request».</span><br> <span dir='rtl'>• <span dir='ltr'>`!r`</span> = «نمایش repr (بازنمایی دقیق، برای دیباگ)».</span><br> </span>|

</div>

<div align='right' dir='rtl'>

> 🔍 **مرور مفهوم: Broker — به زبان ساده**
>
> <span dir='rtl'>**Broker** = «صف». جایی که تسک‌ها **منتظر اجرا** می‌مونن.</span><br>
>
> **مثال روزمره:** صندوق پستی. نامه‌ها توش می‌مونن تا پستچی بیاد.
>
> **توی این پروژه:** Redis دیتابیس ۰ = Broker.

</div>

---

### 🔹 فایل ۳: <span dir='ltr'>`config/__init__.py`</span>

```python
from .celery import app as celery_app

__all__ = ("celery_app",)
```

**این فایل چیه؟** **تضمین می‌کنه Celery به‌محض بالا اومدن Django لود بشه.**

**تشریح خط‌به‌خط:**

<div align='center' dir='rtl'>

| خط | تشریح |
|----|-------|
| <span dir='ltr'>`from .celery import app as celery_app`</span> |<span dir='rtl'> <span dir='rtl'>• <span dir='ltr'>`from .celery`</span> = «از فایل `celery.py` همین پوشه». نقطه (`.`) = «همین پوشه».</span><br> <span dir='rtl'>• <span dir='ltr'>`import app`</span> = «شیء `app` رو وارد کن».</span><br> <span dir='rtl'>• <span dir='ltr'>`as celery_app`</span> = «با اسم جدید `celery_app` صداش کن».</span><br> </span>|
| <span dir='ltr'>`__all__ = ("celery_app",)`</span> |<span dir='rtl'> <span dir='rtl'>• <span dir='ltr'>`__all__`</span> = «همه» (متغیر استاندارد پایتون).</span><br> <span dir='rtl'>• <span dir='ltr'>`= (...)`</span> = «برابر تاپل».</span><br> <span dir='rtl'>• <span dir='ltr'>`("celery_app",)`</span> = «تاپل تک‌عضوی».</span><br> <span dir='rtl'>• **کاما حیاتیه!** بدون کاما، پایتون فکر می‌کنه فقط پرانتزه.</span><br> <span dir='rtl'>• **چی کار می‌کنه؟** می‌گه «وقتی کسی از این ماژول <span dir='ltr'>`import *`</span> کرد، فقط `celery_app` رو بیار».</span><br> </span>|

</div>

**چرا اینجا و نه جای دیگه؟** Django وقتی بالا میاد، **قبل از هر چیز** فایل <span dir='ltr'>`__init__.py`</span> پوشه‌ی `config` رو اجرا می‌کنه. ما از این فرصت استفاده می‌کنیم و Celery رو همین‌جا روشن می‌کنیم.

---

### 🔹 فایل ۴: `config/settings.py`

```python
"""Django settings for the Freelance Radar project."""

from pathlib import Path

from kombu import Queue

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = "django-insecure-freelance-radar-dev-key-change-in-production"
DEBUG = True
ALLOWED_HOSTS = ["127.0.0.1", "localhost"]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "accounts",
    "radar",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Tehran"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

LOGIN_URL = "/accounts/login/"
LOGIN_REDIRECT_URL = "/"
LOGOUT_REDIRECT_URL = "/accounts/login/"

# ===========================================================================
# Celery
# ===========================================================================
CELERY_BROKER_URL = "redis://localhost:6379/0"
CELERY_RESULT_BACKEND = "redis://localhost:6379/1"
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = TIME_ZONE
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True

CELERY_TASK_QUEUES = (
    Queue("scraping"),
    Queue("processing"),
    Queue("matching"),
    Queue("default"),
)
CELERY_TASK_DEFAULT_QUEUE = "default"

CELERY_TASK_ROUTES = {
    "radar.tasks.scrape_source": {"queue": "scraping"},
    "radar.tasks.scrape_all_sources": {"queue": "scraping"},
    "radar.tasks.process_raw_post": {"queue": "processing"},
    "radar.tasks.match_post_for_all_users": {"queue": "matching"},
    "radar.tasks.notify_high_matches": {"queue": "matching"},
}

CELERY_WORKER_PREFETCH_MULTIPLIER = 1
CELERY_TASK_TRACK_STARTED = True
CELERY_TASK_ACKS_LATE = True
CELERY_RESULT_EXPIRES = 3600

CELERY_BEAT_SCHEDULE = {
    "scrape-all-sources-every-5-min": {
        "task": "radar.tasks.scrape_all_sources",
        "schedule": 300.0,
    },
}

# ===========================================================================
# Scraper
# ===========================================================================
SCRAPER_USER_AGENT = "FreelanceRadar/1.0 (+https://example.com/bot)"
SCRAPER_TIMEOUT = 15
SCRAPER_MAX_RETRIES = 3

# ===========================================================================
# Radar
# ===========================================================================
RADAR_CACHE_TTL = 300
RADAR_LOCK_TTL = 60
RADAR_RATE_LIMIT_PER_MIN = 10
RADAR_DEDUP_KEY = "radar:dedup"
```

**تشریح تک‌تک خطوط (فقط بخش‌های جدید نسبت به درس ۱۷):**

<div align='center' dir='rtl'>

| خط | تشریح |
|----|-------|
| <span dir='ltr'>`from kombu import Queue`</span> |<span dir='rtl'> <span dir='rtl'>• `kombu` = «کتابخونه‌ی زیرمجموعه‌ی Celery که صف‌ها رو مدیریت می‌کنه».</span><br> <span dir='rtl'>• `Queue` = «کلاس صف».</span><br> <span dir='rtl'>• **این خط برای تعریف صف‌های اولویت‌دار لازمه.**</span><br> </span>|
| <span dir='ltr'>`"accounts",`</span> |<span dir='rtl'> • «اپ `accounts` رو به Django معرفی کن». </span>|
| <span dir='ltr'>`"radar",`</span> |<span dir='rtl'> • «اپ `radar` رو معرفی کن». </span>|
| <span dir='ltr'>`LOGIN_URL = "/accounts/login/"`</span> |<span dir='rtl'> • «URL صفحه‌ی لاگین». <span dir='ltr'>`@login_required`</span> کاربر رو به این می‌فرسته. </span>|
| <span dir='ltr'>`LOGIN_REDIRECT_URL = "/"`</span> |<span dir='rtl'> • «بعد از لاگین، کجا بره». <span dir='ltr'>`/`</span> = داشبورد. </span>|
| <span dir='ltr'>`LOGOUT_REDIRECT_URL = "/accounts/login/"`</span> |<span dir='rtl'> • «بعد از logout، کجا بره». </span>|
| <span dir='ltr'>`CELERY_BROKER_URL = "redis://localhost:6379/0"`</span> |<span dir='rtl'> <span dir='rtl'>• <span dir='ltr'>`redis://`</span> = «پروتکل».</span><br> <span dir='rtl'>• `localhost` = «همین کامپیوتر».</span><br> <span dir='rtl'>• `6379` = «پورت».</span><br> <span dir='rtl'>• <span dir='ltr'>`/0`</span> = «دیتابیس شماره ۰».</span><br> </span>|
| <span dir='ltr'>`CELERY_RESULT_BACKEND = "redis://localhost:6379/1"`</span> |<span dir='rtl'> • مثل بالا، ولی <span dir='ltr'>`/1`</span> = «دیتابیس ۱» (جدا از صف). </span>|
| <span dir='ltr'>`CELERY_ACCEPT_CONTENT = ["json"]`</span> |<span dir='rtl'> • «فقط JSON قبول کن». JSON یه فرمت متنی امنه. </span>|
| <span dir='ltr'>`CELERY_TASK_SERIALIZER = "json"`</span> |<span dir='rtl'> • «تسک‌ها با JSON بسته‌بندی بشن». </span>|
| <span dir='ltr'>`CELERY_RESULT_SERIALIZER = "json"`</span> |<span dir='rtl'> • «نتایج با JSON ذخیره بشن». </span>|
| <span dir='ltr'>`CELERY_TIMEZONE = TIME_ZONE`</span> |<span dir='rtl'> • «همون منطقه‌ی زمانی Django» = <span dir='ltr'>«Asia/Tehran»</span>. </span>|
| <span dir='ltr'>`CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True`</span> |<span dir='rtl'> • «اگه در شروع به Broker وصل نشد، دوباره تلاش کن». </span>|
| <span dir='ltr'>`CELERY_TASK_QUEUES = (...)`</span> |<span dir='rtl'> • «لیست صف‌ها». پرانتز + کاما = «تاپل». </span>|
| <span dir='ltr'>`Queue("scraping"),`</span> |<span dir='rtl'> • «صف اسکرپ». <span dir='ltr'>I/O-bound</span>. </span>|
| <span dir='ltr'>`Queue("processing"),`</span> |<span dir='rtl'> • «صف پردازش». </span>|
| <span dir='ltr'>`Queue("matching"),`</span> |<span dir='rtl'> • «صف تطبیق». </span>|
| <span dir='ltr'>`Queue("default"),`</span> |<span dir='rtl'> • «صف پیش‌فرض». </span>|
| <span dir='ltr'>`CELERY_TASK_DEFAULT_QUEUE = "default"`</span> |<span dir='rtl'> • «اگه تسکی صف مشخص نکرد، به `default` بفرست». </span>|
| <span dir='ltr'>`CELERY_TASK_ROUTES = {...}`</span> |<span dir='rtl'> • «مسیریابی». دیکشنری: کلید = اسم تسک، مقدار = <span dir='ltr'>`{"queue": "..."}`</span>. </span>|
| <span dir='ltr'>`"radar.tasks.scrape_source": {"queue": "scraping"}`</span> |<span dir='rtl'> • «تسک `scrape_source` به صف `scraping`». </span>|
| <span dir='ltr'>`"radar.tasks.scrape_all_sources": {"queue": "scraping"}`</span> |<span dir='rtl'> • «تسک `scrape_all_sources` به صف `scraping`». </span>|
| <span dir='ltr'>`"radar.tasks.process_raw_post": {"queue": "processing"}`</span> |<span dir='rtl'> • «تسک `process_raw_post` به صف `processing`». </span>|
| <span dir='ltr'>`"radar.tasks.match_post_for_all_users": {"queue": "matching"}`</span> |<span dir='rtl'> • «تسک `match_post_for_all_users` به صف `matching`». </span>|
| <span dir='ltr'>`"radar.tasks.notify_high_matches": {"queue": "matching"}`</span> |<span dir='rtl'> • «تسک `notify_high_matches` (اختیاری، برای جلسات بعد)». </span>|
| <span dir='ltr'>`CELERY_WORKER_PREFETCH_MULTIPLIER = 1`</span> |<span dir='rtl'> • «هر Worker فقط یه تسک در لحظه برداره». جلوگیری از گم شدن تسک در صورت کرش. </span>|
| <span dir='ltr'>`CELERY_TASK_TRACK_STARTED = True`</span> |<span dir='rtl'> • «وضعیت `STARTED` (در حال اجرا) رو هم ثبت کن». </span>|
| <span dir='ltr'>`CELERY_TASK_ACKS_LATE = True`</span> |<span dir='rtl'> • **«تأیید تسک بعد از اجرا».** اگه Worker کرش کنه، تسک به صف برمی‌گرده. </span>|
| <span dir='ltr'>`CELERY_RESULT_EXPIRES = 3600`</span> |<span dir='rtl'> • «نتایج بعد از ۱ ساعت (۳۶۰۰ ثانیه) پاک بشن». </span>|
| <span dir='ltr'>`CELERY_BEAT_SCHEDULE = {...}`</span> |<span dir='rtl'> • «برنامه‌ی Beat». دیکشنری: کلید = اسم، مقدار = تنظیمات. </span>|
| <span dir='ltr'>`"scrape-all-sources-every-5-min": {...}`</span> |<span dir='rtl'> • «اسم این تسک زمان‌بندی‌شده». </span>|
| <span dir='ltr'>`"task": "radar.tasks.scrape_all_sources"`</span> |<span dir='rtl'> • «تسکی که هر بار اجرا بشه». </span>|
| <span dir='ltr'>`"schedule": 300.0`</span> |<span dir='rtl'> • «هر ۳۰۰ ثانیه = ۵ دقیقه». </span>|
| <span dir='ltr'>`SCRAPER_USER_AGENT = "..."`</span> |<span dir='rtl'> • «خودمون رو معرفی کنیم». یه UA محترمانه. </span>|
| <span dir='ltr'>`SCRAPER_TIMEOUT = 15`</span> |<span dir='rtl'> • «اگه سایت ۱۵ ثانیه جواب نداد، قطع کن». </span>|
| <span dir='ltr'>`SCRAPER_MAX_RETRIES = 3`</span> |<span dir='rtl'> • «حداکثر ۳ بار retry». </span>|
| <span dir='ltr'>`RADAR_CACHE_TTL = 300`</span> |<span dir='rtl'> • «کش ۵ دقیقه». (برای جلسات بعد). </span>|
| <span dir='ltr'>`RADAR_LOCK_TTL = 60`</span> |<span dir='rtl'> • «قفل هر منبع ۶۰ ثانیه». </span>|
| <span dir='ltr'>`RADAR_RATE_LIMIT_PER_MIN = 10`</span> |<span dir='rtl'> • «حداکثر ۱۰ درخواست در دقیقه». </span>|
| <span dir='ltr'>`RADAR_DEDUP_KEY = "radar:dedup"`</span> |<span dir='rtl'> • «پیشوند کلید Redis برای dedup». </span>|

</div>

<div align='right' dir='rtl'>

> 🔍 **مرور مفهوم: Task Routing — به زبان ساده**
>
> <span dir='rtl'>**Task Routing** = «هر تسک به کدوم صف بره».</span><br>
>
> **مثال روزمره:** رستوران. «پیتزا» ← آشپزخانه‌ی پیتزا، «نوشیدنی» ← بار، «دسر» ← بخش دسر.
>
> **توی این پروژه:** اسکرپ ← `scraping`، پردازش ← `processing`، تطبیق ← `matching`. **چرا جدا؟** چون اسکرپ کند، processing رو هم کند می‌کنه.

> 🔍 **مرور مفهوم: `acks_late`**
>
> <span dir='rtl'>**`acks_late=True`** = «تسک رو بعد از اجرا تأیید کن، نه قبلش».</span><br>
>
> **مثال روزمره:** پستچی نامه رو **بعد از تحویل** علامت «تحویل شد» می‌زنه، نه قبلش. اگه وسط راه گم شد، نامه دوباره فرستاده می‌شه.
>
> **چرا مهمه؟** اگه Worker کرش کنه، تسک به صف برمی‌گرده و دوباره اجرا می‌شه.

> 🔍 **مرور مفهوم: Beat**
>
> <span dir='rtl'>**Beat** = «زمان‌بند». مثل ساعت زنگ‌دار که هر ۵ دقیقه یه تسک رو صدا می‌زنه.</span><br>
>
> **مثال روزمره:** «هر روز صبح ساعت ۷ بیدارم کن».

</div>

---

### 🔹 فایل ۵: `config/urls.py`

```python
"""Root URL configuration."""

from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("django.contrib.auth.urls")),
    path("", include("radar.urls")),
]
```

**تشریح تک‌تک خطوط:**

<div align='center' dir='rtl'>

| خط | تشریح |
|----|-------|
| <span dir='ltr'>`from django.contrib import admin`</span> |<span dir='rtl'> • «پنل مدیریت Django». </span>|
| <span dir='ltr'>`from django.urls import include, path`</span> |<span dir='rtl'> <span dir='rtl'>• `path` = «تعریف مسیر».</span><br> <span dir='rtl'>• `include` = «وارد کردن URLهای اپ دیگه».</span><br> </span>|
| <span dir='ltr'>`urlpatterns = [`</span> |<span dir='rtl'> • «لیست الگوهای URL». </span>|
| <span dir='ltr'>`path("admin/", admin.site.urls),`</span> |<span dir='rtl'> • «<span dir='ltr'>`/admin/`</span> ← پنل ادمین». </span>|
| <span dir='ltr'>`path("accounts/", include("django.contrib.auth.urls")),`</span> |<span dir='rtl'> • **جدید!** «URLهای آماده‌ی جنگو برای auth». <span dir='ltr'>Django</span> **خودش** این URLها رو می‌سازه: <span dir='ltr'>`/accounts/login/`</span>، <span dir='ltr'>`/accounts/logout/`</span>، <span dir='ltr'>`/accounts/password_change/`</span> و... **بدون نوشتن حتی یه خط ویو!** </span>|
| <span dir='ltr'>`path("", include("radar.urls")),`</span> |<span dir='rtl'> • «بقیه‌ی URLها ← توی <span dir='ltr'>`radar/urls.py`</span>». <span dir='ltr'>`""`</span> = «از ریشه». </span>|
| <span dir='ltr'>`]`</span> |<span dir='rtl'> • «بستن لیست». </span>|

</div>

---

### 🔹 فایل ۶: `accounts/models.py`

```python
"""User profiles and skills."""

from django.contrib.auth.models import User
from django.db import models


class Skill(models.Model):
    """A single skill (e.g. Python, Django, React)."""

    name = models.CharField(max_length=64, unique=True)
    slug = models.SlugField(max_length=64, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class UserProfile(models.Model):
    """Extra information attached to a Django user."""

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    skills = models.ManyToManyField(Skill, related_name="profiles", blank=True)
    min_score = models.PositiveSmallIntegerField(
        default=40,
        help_text="Minimum match score (0-100) to show a post to this user.",
    )

    def __str__(self):
        return f"Profile of {self.user.username}"
```

**تشریح تک‌تک خطوط:**

<div align='center' dir='rtl'>

| خط | تشریح |
|----|-------|
| <span dir='ltr'>`from django.contrib.auth.models import User`</span> |<span dir='rtl'> • «مدل `User` آماده‌ی Django». کاربر (یوزرنیم، پسورد، ایمیل). </span>|
| <span dir='ltr'>`from django.db import models`</span> |<span dir='rtl'> • «ابزار ساخت جدول». </span>|
| <span dir='ltr'>`class Skill(models.Model):`</span> |<span dir='rtl'> • «جدول مهارت‌ها». `models.Model` = «این کلاس یه جدول دیتابیسه». </span>|
| <span dir='ltr'>`name = models.CharField(max_length=64, unique=True)`</span> |<span dir='rtl'> <span dir='rtl'>• `name` = «اسم مهارت».</span><br> <span dir='rtl'>• `CharField` = «ستون متنی».</span><br> <span dir='rtl'>• `max_length=64` = «حداکثر ۶۴ کاراکتر».</span><br> <span dir='rtl'>• `unique=True` = «یکتا» = «هیچ دو مهارتی با یه اسم نباشن».</span><br> </span>|
| <span dir='ltr'>`slug = models.SlugField(max_length=64, unique=True)`</span> |<span dir='rtl'> <span dir='rtl'>• `slug` = «نسخه‌ی URL-friendly اسم».</span><br> <span dir='rtl'>• `SlugField` = «فقط حروف کوچیک، اعداد، خط تیره».</span><br> <span dir='rtl'>• `unique=True` = «یکتا».</span><br> </span>|
| <span dir='ltr'>`class Meta:`</span> |<span dir='rtl'> • «تنظیمات جدول». کلاس تو در تو. </span>|
| <span dir='ltr'>`ordering = ["name"]`</span> |<span dir='rtl'> • «لیست مهارت‌ها بر اساس `name`، صعودی، مرتب بشن». </span>|
| <span dir='ltr'>`def __str__(self):`</span> |<span dir='rtl'> • «تابع نمایش». <span dir='ltr'>`__str__`</span> = اسم خاص (دو زیرخط قبل و بعد). </span>|
| <span dir='ltr'>`return self.name`</span> |<span dir='rtl'> • «اسم مهارت رو برگردون». </span>|
| <span dir='ltr'>`class UserProfile(models.Model):`</span> |<span dir='rtl'> • «جدول پروفایل کاربر». </span>|
| <span dir='ltr'>`user = models.OneToOneField(User, ...)`</span> |<span dir='rtl'> <span dir='rtl'>• **«هر پروفایل، برای دقیقاً یک کاربر».**</span><br> <span dir='rtl'>• `OneToOneField` = «کلید خارجی یک‌به‌یک».</span><br> <span dir='rtl'>• `on_delete=models.CASCADE` = «اگه کاربر حذف شد، پروفایلش هم حذف بشه».</span><br> <span dir='rtl'>• <span dir='ltr'>`related_name="profile"`</span> = «از سمت کاربر، `user.profile`».</span><br> </span>|
| <span dir='ltr'>`skills = models.ManyToManyField(Skill, ...)`</span> |<span dir='rtl'> <span dir='rtl'>• **«چندبه‌چند».**</span><br> <span dir='rtl'>• `ManyToManyField` = «چندبه‌چند».</span><br> <span dir='rtl'>• <span dir='ltr'>`related_name="profiles"`</span> = «از سمت مهارت، `skill.profiles`».</span><br> <span dir='rtl'>• `blank=True` = «می‌تونه خالی باشه».</span><br> </span>|
| <span dir='ltr'>`min_score = models.PositiveSmallIntegerField(...)`</span> |<span dir='rtl'> <span dir='rtl'>• «حداقل امتیاز تطبیق».</span><br> <span dir='rtl'>• `PositiveSmallIntegerField` = «عدد صحیح نامنفی کوچیک» (۰ تا ۳۲۷۶۷).</span><br> <span dir='rtl'>• `default=40` = «پیش‌فرض ۴۰».</span><br> <span dir='rtl'>• `help_text` = «متن راهنما توی پنل ادمین».</span><br> </span>|
| <span dir='ltr'>`def __str__(self):`</span> |<span dir='rtl'> • «تابع نمایش». </span>|
| <span dir='ltr'>`return f"Profile of {self.user.username}"`</span> |<span dir='rtl'> • «f-string». نتیجه: مثلاً <span dir='ltr'>`"Profile of alice"`</span>. </span>|

</div>

<div align='right' dir='rtl'>

> 🔍 **مرور مفهوم: `ManyToManyField`**
>
> <span dir='rtl'>**ManyToMany** = «چندبه‌چند». یه کاربر چند مهارت، یه مهارت هم توی چند کاربر.</span><br>
>
> **مثال روزمره:** کتاب و نویسنده. یه کتاب چند نویسنده داره، یه نویسنده هم چند کتاب.
>
> **چطور ذخیره می‌شه؟** Django یه **جدول واسط** می‌سازه.

> 🔍 **مرور مفهوم: `OneToOneField`**
>
> <span dir='rtl'>**OneToOneField** = «یک‌به‌یک». هر پروفایل، دقیقاً یک کاربر.</span><br>
>
> **چرا نه `ForeignKey`؟** چون `ForeignKey` اجازه می‌ده چند پروفایل برای یه کاربر بسازیم. `OneToOne` جلوش رو می‌گیره.

</div>

---

### 🔹 فایل ۷: `accounts/admin.py`

```python
from django.contrib import admin

from .models import Skill, UserProfile


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "slug")
    search_fields = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "min_score")
    filter_horizontal = ("skills",)
    search_fields = ("user__username",)
```

**تشریح خط‌به‌خط:**

<div align='center' dir='rtl'>

| خط | تشریح |
|----|-------|
| <span dir='ltr'>`from django.contrib import admin`</span> |<span dir='rtl'> • «ابزار ادمین». </span>|
| <span dir='ltr'>`from .models import Skill, UserProfile`</span> |<span dir='rtl'> • «دو مدل از `models.py` همین پوشه». </span>|
| <span dir='ltr'>`@admin.register(Skill)`</span> |<span dir='rtl'> • **«این کلاس رو به پنل ادمین ثبت کن».** جایگزین مدرن <span dir='ltr'>`admin.site.register(Skill, SkillAdmin)`</span>. </span>|
| <span dir='ltr'>`class SkillAdmin(admin.ModelAdmin):`</span> |<span dir='rtl'> • «کلاس تنظیمات ادمین برای `Skill`». </span>|
| <span dir='ltr'>`list_display = ("id", "name", "slug")`</span> |<span dir='rtl'> • «ستون‌های جدول توی پنل ادمین». </span>|
| <span dir='ltr'>`search_fields = ("name", "slug")`</span> |<span dir='rtl'> • «فیلدهای جستجو». یه نوار جستجو بالای جدول. </span>|
| <span dir='ltr'>`prepopulated_fields = {"slug": ("name",)}`</span> |<span dir='rtl'> • «موقع تایپ <span dir='ltr'>`name`</span>، <span dir='ltr'>`slug`</span> خودکار پر بشه». مثل تایپ <span dir='ltr'>«Python Django»</span> ← <span dir='ltr'>«python-django»</span>. </span>|
| <span dir='ltr'>`@admin.register(UserProfile)`</span> |<span dir='rtl'> • «ثبت `UserProfile`». </span>|
| <span dir='ltr'>`list_display = ("user", "min_score")`</span> |<span dir='rtl'> • «دو ستون». </span>|
| <span dir='ltr'>`filter_horizontal = ("skills",)`</span> |<span dir='rtl'> • **«انتخاب چندبه‌چند با رابط دو لیستی».** خیلی بهتر از <span dir='ltr'>`<select multiple>`</span> خام. </span>|
| <span dir='ltr'>`search_fields = ("user__username",)`</span> |<span dir='rtl'> • «جستجو بر اساس `username` کاربر». <span dir='ltr'>`user__username`</span> = «از FK <span dir='ltr'>`user`</span>، فیلد <span dir='ltr'>`username`</span>». </span>|

</div>

---

### 🔹 فایل ۸: `radar/models.py`

```python
"""Core data models for the Freelance Radar."""

from django.contrib.auth.models import User
from django.db import models


class Source(models.Model):
    """An external source to scrape posts from."""

    class Kind(models.TextChoices):
        MOCK = "mock", "Mock"
        REMOTIVE = "remotive", "Remotive"
        JOBICY = "jobicy", "Jobicy"
        RSS = "rss", "RSS"

    name = models.CharField(max_length=128)
    slug = models.SlugField(max_length=64, unique=True)
    kind = models.CharField(max_length=16, choices=Kind.choices)
    base_url = models.URLField(blank=True)
    is_active = models.BooleanField(default=True)
    schedule_minutes = models.PositiveIntegerField(default=30)
    last_scraped_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.kind})"


class RawPost(models.Model):
    """A post scraped from an external source."""

    class Status(models.TextChoices):
        NEW = "new", "New"
        PROCESSED = "processed", "Processed"
        REJECTED = "rejected", "Rejected"

    source = models.ForeignKey(Source, on_delete=models.CASCADE, related_name="posts")
    external_id = models.CharField(max_length=128)
    title = models.CharField(max_length=256)
    description = models.TextField(blank=True)
    url = models.URLField()
    budget = models.CharField(max_length=64, blank=True)
    posted_at = models.DateTimeField(null=True, blank=True)
    raw_json = models.JSONField(default=dict, blank=True)
    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.NEW
    )
    skills_required = models.ManyToManyField(
        "accounts.Skill", related_name="posts", blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("source", "external_id")
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["status", "-created_at"])]

    def __str__(self):
        return f"[{self.source.slug}] {self.title[:60]}"


class Match(models.Model):
    """A match between a user and a post, with a score 0-100."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="matches")
    post = models.ForeignKey(RawPost, on_delete=models.CASCADE, related_name="matches")
    score = models.PositiveSmallIntegerField()
    reasons = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "post")
        ordering = ["-score", "-created_at"]
        indexes = [models.Index(fields=["user", "-score"])]

    def __str__(self):
        return f"{self.user.username} -> {self.post_id} ({self.score}%)"
```

**تشریح تک‌تک خطوط:**

<div align='center' dir='rtl'>

| خط | تشریح |
|----|-------|
| <span dir='ltr'>`from django.contrib.auth.models import User`</span> |<span dir='rtl'> • «مدل کاربر». </span>|
| <span dir='ltr'>`from django.db import models`</span> |<span dir='rtl'> • «ابزار جدول». </span>|
| <span dir='ltr'>`class Source(models.Model):`</span> |<span dir='rtl'> • «جدول منابع». </span>|
| <span dir='ltr'>`class Kind(models.TextChoices):`</span> |<span dir='rtl'> • **«نوع منبع».** <span dir='ltr'>`TextChoices`</span> = «enum متنی». <span dir='ltr'>enum</span> = «لیست بسته‌ای از مقادیر ثابت» (مثل چراغ راهنمایی که فقط سه حالت داره). </span>|
| <span dir='ltr'>`MOCK = "mock", "Mock"`</span> |<span dir='rtl'> • **«مقدار DB <span dir='ltr'>`"mock"`</span>، برچسب نمایش <span dir='ltr'>`"Mock"`</span>».** دو تا مقدار لازمه: یکی برای ذخیره‌سازی، یکی برای نمایش. </span>|
| <span dir='ltr'>`REMOTIVE = "remotive", "Remotive"`</span> |<span dir='rtl'> • «همون الگو». </span>|
| <span dir='ltr'>`JOBICY = "jobicy", "Jobicy"`</span> |<span dir='rtl'> • «همون الگو». </span>|
| <span dir='ltr'>`RSS = "rss", "RSS"`</span> |<span dir='rtl'> • «همون الگو». </span>|
| <span dir='ltr'>`name = models.CharField(max_length=128)`</span> |<span dir='rtl'> • «اسم نمایشی منبع». </span>|
| <span dir='ltr'>`slug = models.SlugField(max_length=64, unique=True)`</span> |<span dir='rtl'> • «شناسه‌ی URL-friendly، یکتا». </span>|
| <span dir='ltr'>`kind = models.CharField(max_length=16, choices=Kind.choices)`</span> |<span dir='rtl'> • «نوع منبع». <span dir='ltr'>`choices=Kind.choices`</span> = «فقط مقادیر enum مجازن». </span>|
| <span dir='ltr'>`base_url = models.URLField(blank=True)`</span> |<span dir='rtl'> • «آدرس پایه». <span dir='ltr'>`URLField`</span> = «فیلد URL». <span dir='ltr'>`blank=True`</span> = «می‌تونه خالی باشه» (مثل Mock که URL نداره). </span>|
| <span dir='ltr'>`is_active = models.BooleanField(default=True)`</span> |<span dir='rtl'> • «فعال؟». `BooleanField` = «درست/غلط». `default=True` = «پیش‌فرض فعال». </span>|
| <span dir='ltr'>`schedule_minutes = models.PositiveIntegerField(default=30)`</span> |<span dir='rtl'> • **«هر چند دقیقه اسکرپ کنیم؟»** `PositiveIntegerField` = «عدد صحیح مثبت». `default=30` = «پیش‌فرض ۳۰ دقیقه». </span>|
| <span dir='ltr'>`last_scraped_at = models.DateTimeField(null=True, blank=True)`</span> |<span dir='rtl'> • «آخرین بار کی اسکرپ شد؟». `DateTimeField` = «تاریخ و ساعت». `null=True` = «توی <span dir='ltr'>DB</span> NULL مجازه». `blank=True` = «توی فرم خالی مجازه». </span>|
| <span dir='ltr'>`class Meta: ordering = ["name"]`</span> |<span dir='rtl'> • «مرتب‌سازی بر اساس اسم». </span>|
| <span dir='ltr'>`def __str__(self):`</span> |<span dir='rtl'> • «نمایش». </span>|
| <span dir='ltr'>`return f"{self.name} ({self.kind})"`</span> |<span dir='rtl'> • «مثلاً <span dir='ltr'>`"Remotive (remotive)"`</span>». </span>|
| <span dir='ltr'>`class RawPost(models.Model):`</span> |<span dir='rtl'> • «جدول پست‌های خام». </span>|
| <span dir='ltr'>`class Status(models.TextChoices):`</span> |<span dir='rtl'> • «وضعیت پست». </span>|
| <span dir='ltr'>`NEW = "new", "New"`</span> |<span dir='rtl'> • «جدید». </span>|
| <span dir='ltr'>`PROCESSED = "processed", "Processed"`</span> |<span dir='rtl'> • «پردازش‌شده». </span>|
| <span dir='ltr'>`REJECTED = "rejected", "Rejected"`</span> |<span dir='rtl'> • «رد شده». </span>|
| <span dir='ltr'>`source = models.ForeignKey(Source, ...)`</span> |<span dir='rtl'> <span dir='rtl'>• «هر پست از یه منبع میاد».</span><br> <span dir='rtl'>• `ForeignKey` = «کلید خارجی» (اتصال به جدول دیگه).</span><br> <span dir='rtl'>• `on_delete=CASCADE` = «اگه منبع حذف شد، پست‌هاش هم حذف بشن».</span><br> <span dir='rtl'>• <span dir='ltr'>`related_name="posts"`</span> = «از سمت منبع، `source.posts`».</span><br> </span>|
| <span dir='ltr'>`external_id = models.CharField(max_length=128)`</span> |<span dir='rtl'> • **«شناسه‌ی پست در سایت مبدأ».** این مهم‌ترین فیلد برای Idempotency‌ه. </span>|
| <span dir='ltr'>`title = models.CharField(max_length=256)`</span> |<span dir='rtl'> • «عنوان». </span>|
| <span dir='ltr'>`description = models.TextField(blank=True)`</span> |<span dir='rtl'> • «توضیحات». `TextField` = «متن بلند» (چندخطی). `blank=True` = «می‌تونه خالی باشه». </span>|
| <span dir='ltr'>`url = models.URLField()`</span> |<span dir='rtl'> • «آدرس پست». </span>|
| <span dir='ltr'>`budget = models.CharField(max_length=64, blank=True)`</span> |<span dir='rtl'> • «بودجه». متن، چون ممکنه <span dir='ltr'>`"$800 - $1200"`</span> باشه. </span>|
| <span dir='ltr'>`posted_at = models.DateTimeField(null=True, blank=True)`</span> |<span dir='rtl'> • «زمان انتشار در منبع». </span>|
| <span dir='ltr'>`raw_json = models.JSONField(default=dict, blank=True)`</span> |<span dir='rtl'> • **«JSON خام پاسخ منبع».** اگه بعداً ساختار داده عوض شد، می‌تونیم دوباره parse کنیم. `JSONField` = «فیلد JSON». <span dir='ltr'>`default=dict`</span> = «پیش‌فرض دیکشنری خالی». </span>|
| <span dir='ltr'>`status = models.CharField(..., default=Status.NEW)`</span> |<span dir='rtl'> • «وضعیت». `default=Status.NEW` = «پیش‌فرض جدید». </span>|
| <span dir='ltr'>`skills_required = models.ManyToManyField("accounts.Skill", ...)`</span> |<span dir='rtl'> <span dir='rtl'>• **«مهارت‌های موردنیاز».**</span><br> <span dir='rtl'>• **چرا رشته <span dir='ltr'>`"accounts.Skill"`</span> و نه import مستقیم؟** برای جلوگیری از **circular import**. اگه مستقیم import می‌کردیم، `accounts` هم شاید `radar` رو import کنه، حلقه می‌شد.</span><br> <span dir='rtl'>• <span dir='ltr'>`related_name="posts"`</span> = «از سمت مهارت، `skill.posts`».</span><br> </span>|
| <span dir='ltr'>`created_at = models.DateTimeField(auto_now_add=True)`</span> |<span dir='rtl'> • «زمان ساخت، خودکار». `auto_now_add=True` = «هنگام ساخت ردیف، زمان الان رو بذار». </span>|
| <span dir='ltr'>`class Meta: unique_together = ("source", "external_id")`</span> |<span dir='rtl'> • **«قید یکتایی ترکیبی».** **این خط، Idempotency در سطح دیتابیسه.** </span>|
| <span dir='ltr'>`ordering = ["-created_at"]`</span> |<span dir='rtl'> • «جدیدترین اول». علامت `-` = «نزولی». </span>|
| <span dir='ltr'>`indexes = [models.Index(fields=["status", "-created_at"])]`</span> |<span dir='rtl'> • **«ایندکس ترکیبی».** کوئری «پست‌های جدید مرتب‌شده» خیلی سریع می‌شه. </span>|
| <span dir='ltr'>`def __str__(self):`</span> |<span dir='rtl'> • «نمایش». </span>|
| <span dir='ltr'>`return f"[{self.source.slug}] {self.title[:60]}"`</span> |<span dir='rtl'> • «مثلاً <span dir='ltr'>`"[mock] Build a Django REST API..."`</span>». <span dir='ltr'>`[:60]`</span> = «۶۰ کاراکتر اول». </span>|
| <span dir='ltr'>`class Match(models.Model):`</span> |<span dir='rtl'> • «جدول تطبیق‌ها». </span>|
| <span dir='ltr'>`user = models.ForeignKey(User, ...)`</span> |<span dir='rtl'> • «این تطبیق برای کدوم کاربره». <span dir='ltr'>`related_name="matches"`</span> = «از سمت کاربر، `user.matches`». </span>|
| <span dir='ltr'>`post = models.ForeignKey(RawPost, ...)`</span> |<span dir='rtl'> • «برای کدوم پست». <span dir='ltr'>`related_name="matches"`</span> = «از سمت پست، `post.matches`». </span>|
| <span dir='ltr'>`score = models.PositiveSmallIntegerField()`</span> |<span dir='rtl'> • «امتیاز تطبیق (۰ تا ۱۰۰)». </span>|
| <span dir='ltr'>`reasons = models.JSONField(default=dict, blank=True)`</span> |<span dir='rtl'> • «دلایل امتیاز». مثل <span dir='ltr'>`{"matched": ["python", "django"], "missing": ["aws"]}`</span>. </span>|
| <span dir='ltr'>`created_at = models.DateTimeField(auto_now_add=True)`</span> |<span dir='rtl'> • «زمان ساخت». </span>|
| <span dir='ltr'>`class Meta: unique_together = ("user", "post")`</span> |<span dir='rtl'> • «هر کاربر، برای هر پست، فقط یه Match». </span>|
| <span dir='ltr'>`ordering = ["-score", "-created_at"]`</span> |<span dir='rtl'> • «بالاترین امتیاز اول، بعد جدیدترین». </span>|
| <span dir='ltr'>`indexes = [models.Index(fields=["user", "-score"])]`</span> |<span dir='rtl'> • «ایندکس ترکیبی». کوئری «Matchهای کاربر مرتب‌شده بر اساس امتیاز» خیلی سریع. </span>|
| <span dir='ltr'>`def __str__(self):`</span> |<span dir='rtl'> • «نمایش». </span>|
| <span dir='ltr'>`return f"{self.user.username} -> {self.post_id} ({self.score}%)"`</span> |<span dir='rtl'> • «مثلاً <span dir='ltr'>`"alice -> 42 (82%)"`</span>». </span>|

</div>

<div align='right' dir='rtl'>

> 🔍 **مرور مفهوم: Idempotency — به زبان ساده**
>
> <span dir='rtl'>**Idempotency** = «اگه یه عملیات چند بار اجرا بشه، همون نتیجه‌ی یک بار رو بده».</span><br>
>
> **مثال روزمره:** «حساب من رو روی ۱۰۰۰ بذار» = idempotent (دو بار اجرا کنی، باز ۱۰۰۰). ولی «۱۰۰۰ به حساب من اضافه کن» = غیر idempotent (دو بار اجرا کنی، ۲۰۰۰).
>
> **توی این پروژه:** با <span dir='ltr'>`unique_together = ("source", "external_id")`</span> + <span dir='ltr'>`get_or_create`</span>، اگه تسک دوبار اجرا بشه، فقط **یه** `RawPost` ساخته می‌شه.

</div>

---

### 🔹 فایل ۹: `radar/admin.py`

```python
from django.contrib import admin, messages

from .models import Match, RawPost, Source
from .tasks import scrape_source


@admin.action(description="Run scrape now")
def run_scrape_now(modeladmin, request, queryset):
    """Trigger a scrape for the selected sources via Celery."""
    for source in queryset:
        scrape_source.delay(source.id)
    messages.success(request, f"Queued {queryset.count()} scrape task(s).")


@admin.register(Source)
class SourceAdmin(admin.ModelAdmin):
    list_display = ("name", "kind", "is_active", "schedule_minutes", "last_scraped_at")
    list_filter = ("kind", "is_active")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name", "slug")
    actions = [run_scrape_now]


@admin.register(RawPost)
class RawPostAdmin(admin.ModelAdmin):
    list_display = ("title", "source", "status", "posted_at", "created_at")
    list_filter = ("status", "source")
    search_fields = ("title", "description", "external_id")
    filter_horizontal = ("skills_required",)


@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    list_display = ("user", "post", "score", "created_at")
    list_filter = ("score",)
    search_fields = ("user__username", "post__title")
```

**تشریح تک‌تک خطوط:**

<div align='center' dir='rtl'>

| خط | تشریح |
|----|-------|
| <span dir='ltr'>`from django.contrib import admin, messages`</span> |<span dir='rtl'> <span dir='rtl'>• `admin` = «ابزار ادمین».</span><br> <span dir='rtl'>• `messages` = «پیام‌های flash» (پیام‌های سبز/زرد بالای صفحه).</span><br> </span>|
| <span dir='ltr'>`from .models import Match, RawPost, Source`</span> |<span dir='rtl'> • «سه مدل از `models.py`». </span>|
| <span dir='ltr'>`from .tasks import scrape_source`</span> |<span dir='rtl'> • **«تسک اسکرپ رو import کن».** برای صدا زدن از ادمین. </span>|
| <span dir='ltr'>`@admin.action(description="Run scrape now")`</span> |<span dir='rtl'> • **«این تابع، یه اکشن ادمینه».** `description` = «اسمی که توی منوی Action می‌آد». </span>|
| <span dir='ltr'>`def run_scrape_now(modeladmin, request, queryset):`</span> |<span dir='rtl'> • «سه پارامتر استاندارد اکشن». <span dir='ltr'>`modeladmin`</span> = «خود ModelAdmin». <span dir='ltr'>`request`</span> = «درخواست HTTP». <span dir='ltr'>`queryset`</span> = «آیتم‌های تیک‌خورده». </span>|
| <span dir='ltr'>`for source in queryset:`</span> |<span dir='rtl'> • «روی هر منبع تیک‌خورده حلقه بزن». </span>|
| <span dir='ltr'>`scrape_source.delay(source.id)`</span> |<span dir='rtl'> • **«تسک رو به صف بفرست».** <span dir='ltr'>`.delay()`</span> = «بفرست و برگرد، منتظر اجرا نمون». </span>|
| <span dir='ltr'>`messages.success(request, f"...")`</span> |<span dir='rtl'> • **«پیام سبز نشون بده».** <span dir='ltr'>`queryset.count()`</span> = «تعداد منابع تیک‌خورده». </span>|
| <span dir='ltr'>`@admin.register(Source)`</span> |<span dir='rtl'> • «ثبت `Source`». </span>|
| <span dir='ltr'>`class SourceAdmin(admin.ModelAdmin):`</span> |<span dir='rtl'> • «کلاس تنظیمات ادمین». </span>|
| <span dir='ltr'>`list_display = ("name", "kind", ...)`</span> |<span dir='rtl'> • «ستون‌های جدول». </span>|
| <span dir='ltr'>`list_filter = ("kind", "is_active")`</span> |<span dir='rtl'> • «فیلترهای کنار جدول». </span>|
| <span dir='ltr'>`prepopulated_fields = {"slug": ("name",)}`</span> |<span dir='rtl'> • «موقع تایپ <span dir='ltr'>`name`</span>، <span dir='ltr'>`slug`</span> خودکار پر بشه». </span>|
| <span dir='ltr'>`search_fields = ("name", "slug")`</span> |<span dir='rtl'> • «فیلدهای جستجو». </span>|
| <span dir='ltr'>`actions = [run_scrape_now]`</span> |<span dir='rtl'> • **«اکشن رو به این `ModelAdmin` وصل کن».** از این به بعد، توی صفحه‌ی Sources یه منوی Action می‌بینی. </span>|
| <span dir='ltr'>`@admin.register(RawPost)`</span> |<span dir='rtl'> • «ثبت `RawPost`». </span>|
| <span dir='ltr'>`class RawPostAdmin(admin.ModelAdmin):`</span> |<span dir='rtl'> • «کلاس تنظیمات». </span>|
| <span dir='ltr'>`list_display = ("title", "source", "status", "posted_at", "created_at")`</span> |<span dir='rtl'> • «ستون‌های جدول». </span>|
| <span dir='ltr'>`list_filter = ("status", "source")`</span> |<span dir='rtl'> • «فیلترها». </span>|
| <span dir='ltr'>`search_fields = ("title", "description", "external_id")`</span> |<span dir='rtl'> • «فیلدهای جستجو». </span>|
| <span dir='ltr'>`filter_horizontal = ("skills_required",)`</span> |<span dir='rtl'> • **«انتخاب چندبه‌چند با رابط دو لیستی».** </span>|
| <span dir='ltr'>`@admin.register(Match)`</span> |<span dir='rtl'> • «ثبت `Match`». </span>|
| <span dir='ltr'>`class MatchAdmin(admin.ModelAdmin):`</span> |<span dir='rtl'> • «کلاس تنظیمات». </span>|
| <span dir='ltr'>`list_display = ("user", "post", "score", "created_at")`</span> |<span dir='rtl'> • «ستون‌های جدول». </span>|
| <span dir='ltr'>`list_filter = ("score",)`</span> |<span dir='rtl'> • «فیلتر بر اساس امتیاز». </span>|
| <span dir='ltr'>`search_fields = ("user__username", "post__title")`</span> |<span dir='rtl'> • «جستجو بر اساس username کاربر و title پست». </span>|

</div>

---

### 🔹 فایل ۱۰: `radar/scrapers/base.py`

```python
"""Abstract base scraper and shared data shape."""

from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime

import requests
from django.conf import settings

logger = logging.getLogger(__name__)


@dataclass
class ScrapedPost:
    """Normalized shape for a scraped post, source-agnostic."""

    external_id: str
    title: str
    description: str
    url: str
    budget: str = ""
    posted_at: datetime | None = None
    raw: dict | None = None


class BaseScraper(ABC):
    """Base interface every scraper must implement."""

    def __init__(self, source):
        self.source = source
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": settings.SCRAPER_USER_AGENT})
        self.timeout = settings.SCRAPER_TIMEOUT

    @abstractmethod
    def fetch(self) -> list[ScrapedPost]:
        """Return a list of scraped posts. Must be implemented by subclasses."""
        raise NotImplementedError

    def _get_json(self, url: str) -> dict:
        """GET a URL and return parsed JSON. Raises on HTTP errors."""
        response = self.session.get(url, timeout=self.timeout)
        response.raise_for_status()
        return response.json()

    def _get_text(self, url: str) -> str:
        """GET a URL and return response text (used for RSS)."""
        response = self.session.get(url, timeout=self.timeout)
        response.raise_for_status()
        return response.text
```

**این فایل چیه؟** **قرارداد مشترک همه‌ی اسکرپرها.** هر اسکرپر باید <span dir='ltr'>`fetch()`</span> داشته باشه.

**تشریح تک‌تک خطوط:**

<div align='center' dir='rtl'>

| خط | تشریح |
|----|-------|
| <span dir='ltr'>`"""..."""`</span> |<span dir='rtl'> • Docstring. متن توضیحی. </span>|
| <span dir='ltr'>`from __future__ import annotations`</span> |<span dir='rtl'> • **«اجازه بده از type hints جدید پایتون استفاده کنم»** (مثل <span dir='ltr'>`datetime \| None`</span>). این خط اجازه می‌ده type hints به‌صورت رشته ذخیره بشن تا پایتون‌های قدیمی‌تر هم قبول کنن. </span>|
| <span dir='ltr'>`import logging`</span> |<span dir='rtl'> • **«ابزار لاگ».** برای ثبت پیام‌های دیباگ. </span>|
| <span dir='ltr'>`from abc import ABC, abstractmethod`</span> |<span dir='rtl'> <span dir='rtl'>• <span dir='ltr'>`ABC`</span> = Abstract Base Class = «کلاس پایه‌ی انتزاعی». کلاسی که **نمی‌شه ازش نمونه ساخت**، فقط برای ارث بردن.</span><br> <span dir='rtl'>• <span dir='ltr'>`abstractmethod`</span> = «متدی که **باید** در زیرکلاس پیاده بشه».</span><br> </span>|
| <span dir='ltr'>`from dataclasses import dataclass`</span> |<span dir='rtl'> • **«<span dir='ltr'>`@dataclass`</span>» = «کلاس داده‌ای».** خودکار <span dir='ltr'>`__init__`</span>، <span dir='ltr'>`__repr__`</span> و... می‌سازه. </span>|
| <span dir='ltr'>`from datetime import datetime`</span> |<span dir='rtl'> • «کلاس `datetime`» = «تاریخ و ساعت». </span>|
| <span dir='ltr'>`import requests`</span> |<span dir='rtl'> • **«کتابخونه‌ی HTTP client».** برای فرستادن درخواست به سایت‌ها. </span>|
| <span dir='ltr'>`from django.conf import settings`</span> |<span dir='rtl'> • «تنظیمات پروژه». </span>|
| <span dir='ltr'>`logger = logging.getLogger(__name__)`</span> |<span dir='rtl'> • **«لاگر».** <span dir='ltr'>`__name__`</span> = «اسم این ماژول». برای ثبت پیام‌ها. </span>|
| <span dir='ltr'>`@dataclass`</span> |<span dir='rtl'> • **«این کلاس یه dataclass».** خودکار سازنده و نمایش رو می‌سازه. </span>|
| <span dir='ltr'>`class ScrapedPost:`</span> |<span dir='rtl'> • **«شکل نرمال‌شده‌ی یه پست اسکرپ‌شده».** همه‌ی اسکرپرها باید این رو برگردونن تا کد بالا **بدونه با چی سر و کار داره**. </span>|
| <span dir='ltr'>`external_id: str`</span> |<span dir='rtl'> • «شناسه‌ی یکتا در منبع». `str` = «نوع رشته». </span>|
| <span dir='ltr'>`title: str`</span> |<span dir='rtl'> • «عنوان». </span>|
| <span dir='ltr'>`description: str`</span> |<span dir='rtl'> • «توضیحات». </span>|
| <span dir='ltr'>`url: str`</span> |<span dir='rtl'> • «آدرس». </span>|
| <span dir='ltr'>`budget: str = ""`</span> |<span dir='rtl'> • «بودجه». <span dir='ltr'>`= ""`</span> = «پیش‌فرض خالی». اگه منبع بودجه نداد، خطا نمی‌دیم. </span>|
| <span dir='ltr'>`posted_at: datetime \| None = None`</span> |<span dir='rtl'> • «زمان انتشار». <span dir='ltr'>`datetime \| None`</span> = «یا یه datetime یا None». <span dir='ltr'>`= None`</span> = «پیش‌فرض None». </span>|
| <span dir='ltr'>`raw: dict \| None = None`</span> |<span dir='rtl'> • «JSON خام». <span dir='ltr'>`dict \| None`</span> = «یا دیکشنری یا None». </span>|
| <span dir='ltr'>`class BaseScraper(ABC):`</span> |<span dir='rtl'> • **«کلاس پایه».** از `ABC` ارث می‌بره تا abstract بشه. </span>|
| <span dir='ltr'>`def __init__(self, source):`</span> |<span dir='rtl'> • «سازنده». `source` = «منبعی که داریم اسکرپش می‌کنیم». </span>|
| <span dir='ltr'>`self.source = source`</span> |<span dir='rtl'> • «ذخیره‌ی منبع». </span>|
| <span dir='ltr'>`self.session = requests.Session()`</span> |<span dir='rtl'> • **«نشست HTTP».** یه session = «چند درخواست با **همون اتصال**». سریع‌تر از `requests.get` معمولی. </span>|
| <span dir='ltr'>`self.session.headers.update({"User-Agent": ...})`</span> |<span dir='rtl'> • «User-Agent رو تنظیم کن». `headers` = «هدرهای HTTP». `User-Agent` = «معرفی خودمون». </span>|
| <span dir='ltr'>`self.timeout = settings.SCRAPER_TIMEOUT`</span> |<span dir='rtl'> • «timeout از تنظیمات». </span>|
| <span dir='ltr'>`@abstractmethod`</span> |<span dir='rtl'> • **«این متد باید در زیرکلاس پیاده بشه».** اگه پیاده نکنه، خطا می‌ده. </span>|
| <span dir='ltr'>`def fetch(self) -> list[ScrapedPost]:`</span> |<span dir='rtl'> • «متدی که باید پیاده بشه». <span dir='ltr'>`-> list[ScrapedPost]`</span> = «خروجی: لیست `ScrapedPost`». </span>|
| <span dir='ltr'>`raise NotImplementedError`</span> |<span dir='rtl'> • «اگه کسی این متد رو صدا زد و پیاده نکرده بود، خطا بده». </span>|
| <span dir='ltr'>`def _get_json(self, url: str) -> dict:`</span> |<span dir='rtl'> • «متد کمکی برای گرفتن JSON». <span dir='ltr'>`_`</span> = «داخلی، از بیرون صداش نزن». </span>|
| <span dir='ltr'>`response = self.session.get(url, timeout=self.timeout)`</span> |<span dir='rtl'> • «درخواست GET بفرست». `timeout` = «اگه جواب نداد، قطع کن». </span>|
| <span dir='ltr'>`response.raise_for_status()`</span> |<span dir='rtl'> • **«اگه HTTP error بود، exception بنداز».** مثل `404` یا `500` ← <span dir='ltr'>`requests.HTTPError`</span>. </span>|
| <span dir='ltr'>`return response.json()`</span> |<span dir='rtl'> • «پاسخ رو به دیکشنری تبدیل کن». </span>|
| <span dir='ltr'>`def _get_text(self, url: str) -> str:`</span> |<span dir='rtl'> • «متد کمکی برای گرفتن متن (HTML یا RSS)». </span>|
| <span dir='ltr'>`response = self.session.get(url, timeout=self.timeout)`</span> |<span dir='rtl'> • «درخواست GET». </span>|
| <span dir='ltr'>`response.raise_for_status()`</span> |<span dir='rtl'> • «چک خطا». </span>|
| <span dir='ltr'>`return response.text`</span> |<span dir='rtl'> • «پاسخ رو به‌صورت متن برگردون». </span>|

</div>

<div align='right' dir='rtl'>

> 🔍 **آموزش پکیج `requests` — از صفر**
>
> <span dir='rtl'>**`requests`** = کتابخونه‌ی HTTP client. برای فرستادن درخواست به سرورها.</span><br>
>
> **مثال روزمره:** مثل مرورگر، ولی توی کد پایتون. <span dir='ltr'>`requests.get("https://example.com")`</span> = «برو به این آدرس، صفحه‌ش رو بیار».
>
> **متدهای مهم:**<br>
> <span dir='rtl'>• <span dir='ltr'>`requests.get(url)`</span> — درخواست GET (گرفتن داده).</span><br>
> <span dir='rtl'>• <span dir='ltr'>`requests.post(url, data={...})`</span> — درخواست POST (فرستادن داده).</span><br>
> <span dir='rtl'>• <span dir='ltr'>`response.status_code`</span> — کد وضعیت (200 = موفق، 404 = پیدا نشد).</span><br>
> <span dir='rtl'>• <span dir='ltr'>`response.json()`</span> — پاسخ JSON رو به dict تبدیل کن.</span><br>
> <span dir='rtl'>• <span dir='ltr'>`response.text`</span> — پاسخ رو به‌صورت متن برگردون.</span><br>
> <span dir='rtl'>• <span dir='ltr'>`response.raise_for_status()`</span> — اگه کد 4xx یا 5xx بود، exception بنداز.</span><br>
>
> <span dir='rtl'>**<span dir='ltr'>`requests.Session()`</span>:** یه **نشست**. وقتی چند درخواست به **همون سرور** می‌فرستی، از یه session استفاده کن — سریع‌تره چون اتصال TCP رو دوباره استفاده می‌کنه.</span><br>
>
> <span dir='rtl'>**`timeout`:** اگه سرور جواب نداد، بعد از N ثانیه قطع کن. **بدون timeout، برنامه ممکنه بی‌نهایت گیر کنه.**</span><br>

</div>

---

### 🔹 فایل ۱۱: `radar/scrapers/mock.py`

```python
"""Mock scraper: deterministic data for offline development and tests."""

import uuid
from datetime import datetime, timezone

from .base import BaseScraper, ScrapedPost


MOCK_POSTS = [
    {
        "title": "Build a Django REST API for a small shop",
        "description": "Need a Django developer to build a REST API with "
                       "JWT auth, PostgreSQL, and Celery.",
        "url": "https://example.com/jobs/django-rest-shop",
        "budget": "$800 - $1200",
        "skills": ["python", "django", "rest", "postgresql", "celery"],
    },
    {
        "title": "React dashboard for an analytics product",
        "description": "Looking for a React developer to build a "
                       "responsive dashboard with charts and filters.",
        "url": "https://example.com/jobs/react-dashboard",
        "budget": "$500 - $900",
        "skills": ["javascript", "react", "css", "html"],
    },
    {
        "title": "Scrape product prices from an e-commerce site",
        "description": "Need a Python scraping script with proxy rotation, "
                       "rate limiting, and CSV output.",
        "url": "https://example.com/jobs/scrape-prices",
        "budget": "$200 - $400",
        "skills": ["python", "scraping", "requests", "beautifulsoup"],
    },
    {
        "title": "Celery + Redis task queue for an image pipeline",
        "description": "We have an image processing pipeline that needs a "
                       "task queue with retries and progress tracking.",
        "url": "https://example.com/jobs/celery-image-pipeline",
        "budget": "$600 - $1000",
        "skills": ["python", "celery", "redis", "django"],
    },
    {
        "title": "Dockerize a legacy Flask app and deploy to VPS",
        "description": "Migrate an old Flask app to Docker with CI/CD.",
        "url": "https://example.com/jobs/docker-flask",
        "budget": "$300 - $700",
        "skills": ["python", "flask", "docker", "devops", "linux"],
    },
]


class MockScraper(BaseScraper):
    """Returns a fixed set of posts. Stable, offline-friendly."""

    def fetch(self) -> list[ScrapedPost]:
        posts = []
        for item in MOCK_POSTS:
            posts.append(
                ScrapedPost(
                    external_id=f"mock-{uuid.uuid5(uuid.NAMESPACE_URL, item['url'])}",
                    title=item["title"],
                    description=item["description"],
                    url=item["url"],
                    budget=item["budget"],
                    posted_at=datetime.now(tz=timezone.utc),
                    raw={"skills": item["skills"], "source": "mock"},
                )
            )
        return posts
```

**تشریح تک‌تک خطوط:**

<div align='center' dir='rtl'>

| خط | تشریح |
|----|-------|
| <span dir='ltr'>`import uuid`</span> |<span dir='rtl'> • «کتابخونه‌ی UUID» = «شناسه‌ی یکتا». </span>|
| <span dir='ltr'>`from datetime import datetime, timezone`</span> |<span dir='rtl'> <span dir='rtl'>• `datetime` = «تاریخ و ساعت».</span><br> <span dir='rtl'>• `timezone` = «منطقه‌ی زمانی».</span><br> </span>|
| <span dir='ltr'>`from .base import BaseScraper, ScrapedPost`</span> |<span dir='rtl'> • «کلاس پایه و dataclass». نقطه (`.`) = «همین پوشه». </span>|
| <span dir='ltr'>`MOCK_POSTS = [...]`</span> |<span dir='rtl'> • «لیست پست‌های ثابت». ساختارش شبیه JSON پاسخ‌های واقعیه. </span>|
| <span dir='ltr'>`class MockScraper(BaseScraper):`</span> |<span dir='rtl'> • **«از `BaseScraper` ارث ببر».** </span>|
| <span dir='ltr'>`def fetch(self) -> list[ScrapedPost]:`</span> |<span dir='rtl'> • «متد `fetch` رو پیاده کن» (الزامی به‌خاطر <span dir='ltr'>`@abstractmethod`</span>). </span>|
| <span dir='ltr'>`posts = []`</span> |<span dir='rtl'> • «لیست خالی برای نتیجه». </span>|
| <span dir='ltr'>`for item in MOCK_POSTS:`</span> |<span dir='rtl'> • «روی هر پست توی `MOCK_POSTS` حلقه بزن». </span>|
| <span dir='ltr'>`posts.append(ScrapedPost(...))`</span> |<span dir='rtl'> • «اضافه به لیست». `append` = «اضافه به انتهای لیست». </span>|
| <span dir='ltr'>`external_id=f"mock-{uuid.uuid5(uuid.NAMESPACE_URL, item['url'])}"`</span> |<span dir='rtl'> <span dir='rtl'>• **«UUID نسخه ۵».** <span dir='ltr'>`uuid.uuid5(namespace, name)`</span> = «از یه namespace و یه name، یه UUID مشخص بساز». **همیشه همون ورودی ← همون UUID.**</span><br> <span dir='rtl'>• <span dir='ltr'>`uuid.NAMESPACE_URL`</span> = «namespace برای URLها».</span><br> <span dir='rtl'>• **چرا deterministic؟** چون `external_id` باید **ثابت** بمونه تا <span dir='ltr'>`get_or_create`</span> idempotent بمونه.</span><br> </span>|
| <span dir='ltr'>`title=item["title"]`</span> |<span dir='rtl'> • «عنوان از دیکشنری». </span>|
| <span dir='ltr'>`description=item["description"]`</span> |<span dir='rtl'> • «توضیحات». </span>|
| <span dir='ltr'>`url=item["url"]`</span> |<span dir='rtl'> • «آدرس». </span>|
| <span dir='ltr'>`budget=item["budget"]`</span> |<span dir='rtl'> • «بودجه». </span>|
| <span dir='ltr'>`posted_at=datetime.now(tz=timezone.utc)`</span> |<span dir='rtl'> • **«زمان الان با timezone».** <span dir='ltr'>`tz=timezone.utc`</span> = «به وقت UTC». **چرا مهمه؟** چون اگه naive باشه، Django هشدار می‌ده. </span>|
| <span dir='ltr'>`raw={"skills": item["skills"], "source": "mock"}`</span> |<span dir='rtl'> • «اطلاعات اضافه». <span dir='ltr'>`raw`</span> = «JSON خام». </span>|
| <span dir='ltr'>`return posts`</span> |<span dir='rtl'> • «لیست رو برگردون». </span>|

</div>

<div align='right' dir='rtl'>

> 🔍 **مرور مفهوم: UUID — به زبان ساده**
>
> <span dir='rtl'><span dir='ltr'>**UUID**</span> = Universally Unique Identifier = «شناسه‌ی یکتا».</span><br>
>
> **مثال روزمره:** مثل شماره‌ی شناسنامه. هیچ‌وقت تکراری نمی‌شه.
>
> <span dir='rtl'>**<span dir='ltr'>`uuid.uuid5(namespace, name)`</span>:** یه UUID **مشخص** از یه namespace و یه name می‌سازه. یعنی «همیشه همون ورودی ← همون خروجی». این برای **deterministic بودن** مهمه — دو بار اسکرپ، همون `external_id` رو می‌ده، پس <span dir='ltr'>`get_or_create`</span> idempotent می‌مونه.</span><br>

</div>

---

### 🔹 فایل ۱۲: `radar/scrapers/remotive.py`

```python
"""Remotive API scraper (https://remotive.com/api/remote-jobs)."""

from datetime import datetime, timezone

from .base import BaseScraper, ScrapedPost

REMOTIVE_URL = "https://remotive.com/api/remote-jobs"


class RemotiveScraper(BaseScraper):
    """Fetches remote jobs from the public Remotive API."""

    def fetch(self) -> list[ScrapedPost]:
        data = self._get_json(REMOTIVE_URL)
        posts: list[ScrapedPost] = []

        for job in data.get("jobs", []):
            posted_at = None
            date_str = job.get("publication_date", "")
            if date_str:
                try:
                    dt = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
                    if dt.tzinfo is None:
                        dt = dt.replace(tzinfo=timezone.utc)
                    posted_at = dt
                except ValueError:
                    posted_at = None

            posts.append(
                ScrapedPost(
                    external_id=str(job.get("id", "")),
                    title=job.get("title", "")[:256],
                    description=(job.get("description") or "")[:5000],
                    url=job.get("url", ""),
                    budget=job.get("salary", "") or "",
                    posted_at=posted_at,
                    raw=job,
                )
            )

        return posts
```

**تشریح تک‌تک خطوط:**

<div align='center' dir='rtl'>

| خط | تشریح |
|----|-------|
| <span dir='ltr'>`from datetime import datetime, timezone`</span> |<span dir='rtl'> • «ابزار تاریخ و timezone». </span>|
| <span dir='ltr'>`from .base import BaseScraper, ScrapedPost`</span> |<span dir='rtl'> • «کلاس پایه و dataclass». </span>|
| <span dir='ltr'>`REMOTIVE_URL = "https://..."`</span> |<span dir='rtl'> • «آدرس API». ثابت. </span>|
| <span dir='ltr'>`class RemotiveScraper(BaseScraper):`</span> |<span dir='rtl'> • «از `BaseScraper` ارث ببر». </span>|
| <span dir='ltr'>`def fetch(self) -> list[ScrapedPost]:`</span> |<span dir='rtl'> • «متد `fetch`». </span>|
| <span dir='ltr'>`data = self._get_json(REMOTIVE_URL)`</span> |<span dir='rtl'> • «JSON رو از API بگیر». `self._get_json` = «متد کمکی از `BaseScraper`». </span>|
| <span dir='ltr'>`posts: list[ScrapedPost] = []`</span> |<span dir='rtl'> • «لیست خالی برای نتیجه». <span dir='ltr'>`: list[ScrapedPost]`</span> = «type hint» = «این لیست از چه نوعی». </span>|
| <span dir='ltr'>`for job in data.get("jobs", []):`</span> |<span dir='rtl'> • **«حلقه روی لیست `jobs`».** <span dir='ltr'>`data.get("jobs", [])`</span> = «اگه کلید `jobs` بود بده، وگرنه لیست خالی». **چرا <span dir='ltr'>`.get`</span>؟** اگه API ساختارش عوض شد، برنامه کرش نمی‌کنه. </span>|
| <span dir='ltr'>`posted_at = None`</span> |<span dir='rtl'> • «مقدار اولیه». </span>|
| <span dir='ltr'>`date_str = job.get("publication_date", "")`</span> |<span dir='rtl'> • «تاریخ انتشار». اگه نبود، رشته‌ی خالی. </span>|
| <span dir='ltr'>`if date_str:`</span> |<span dir='rtl'> • «اگه تاریخ داشت...». </span>|
| <span dir='ltr'>`try:`</span> |<span dir='rtl'> • «سعی کن». </span>|
| <span dir='ltr'>`dt = datetime.fromisoformat(date_str.replace("Z", "+00:00"))`</span> |<span dir='rtl'> <span dir='rtl'>• **«تبدیل رشته به datetime».**</span><br> <span dir='rtl'>• `fromisoformat` = «از فرمت ISO» (مثل <span dir='ltr'>`2024-01-15T10:30:00+00:00`</span>).</span><br> <span dir='rtl'>• <span dir='ltr'>`replace("Z", "+00:00")`</span> = «Z رو به <span dir='ltr'>`+00:00`</span> تبدیل کن». **چرا؟** بعضی APIها <span dir='ltr'>`...Z`</span> می‌دن که `fromisoformat` بعضی نسخه‌ها قبول نمی‌کنه.</span><br> </span>|
| <span dir='ltr'>`if dt.tzinfo is None:`</span> |<span dir='rtl'> • **«اگه بدون timezone بود...»** </span>|
| <span dir='ltr'>`dt = dt.replace(tzinfo=timezone.utc)`</span> |<span dir='rtl'> • **«...UTC بهش اضافه کن».** **چرا؟** Django با `USE_TZ=True` انتظار timezone داره. naive datetime باعث هشدار می‌شه. </span>|
| <span dir='ltr'>`posted_at = dt`</span> |<span dir='rtl'> • «ذخیره کن». </span>|
| <span dir='ltr'>`except ValueError:`</span> |<span dir='rtl'> • «اگه خطای تبدیل رخ داد...» </span>|
| <span dir='ltr'>`posted_at = None`</span> |<span dir='rtl'> • «...نادیده بگیر». </span>|
| <span dir='ltr'>`posts.append(ScrapedPost(...))`</span> |<span dir='rtl'> • «اضافه به لیست». </span>|
| <span dir='ltr'>`external_id=str(job.get("id", ""))`</span> |<span dir='rtl'> • «شناسه». <span dir='ltr'>`str()`</span> = «به رشته تبدیل کن». **چرا؟** چون `id` ممکنه عدد باشه و ما `CharField` داریم. </span>|
| <span dir='ltr'>`title=job.get("title", "")[:256]`</span> |<span dir='rtl'> • «عنوان، حداکثر ۲۵۶ کاراکتر». <span dir='ltr'>`[:256]`</span> = **«برش»**. چون `max_length=256`. </span>|
| <span dir='ltr'>`description=(job.get("description") or "")[:5000]`</span> |<span dir='rtl'> • «توضیحات». <span dir='ltr'>`or ""`</span> = «اگه None بود، رشته خالی». **الگوی ایمن.** <span dir='ltr'>`[:5000]`</span> = «برش». </span>|
| <span dir='ltr'>`url=job.get("url", "")`</span> |<span dir='rtl'> • «آدرس». </span>|
| <span dir='ltr'>`budget=job.get("salary", "") or ""`</span> |<span dir='rtl'> • «بودجه». <span dir='ltr'>`or ""`</span> = «اگه None بود، رشته خالی». </span>|
| <span dir='ltr'>`posted_at=posted_at`</span> |<span dir='rtl'> • «زمان». </span>|
| <span dir='ltr'>`raw=job`</span> |<span dir='rtl'> • «JSON خام رو نگه دار». </span>|
| <span dir='ltr'>`return posts`</span> |<span dir='rtl'> • «لیست رو برگردون». </span>|

</div>

---

### 🔹 فایل ۱۳: `radar/scrapers/jobicy.py`

```python
"""Jobicy API scraper (https://jobicy.com/api/v2/remote-jobs)."""

from datetime import datetime, timezone

from .base import BaseScraper, ScrapedPost

JOBICY_URL = "https://jobicy.com/api/v2/remote-jobs?count=20"


class JobicyScraper(BaseScraper):
    """Fetches remote jobs from the public Jobicy API."""

    def fetch(self) -> list[ScrapedPost]:
        data = self._get_json(JOBICY_URL)
        posts: list[ScrapedPost] = []

        for job in data.get("jobs", []):
            posted_at = None
            date_str = job.get("pubDate", "")
            if date_str:
                try:
                    dt = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
                    if dt.tzinfo is None:
                        dt = dt.replace(tzinfo=timezone.utc)
                    posted_at = dt
                except ValueError:
                    posted_at = None

            posts.append(
                ScrapedPost(
                    external_id=str(job.get("id", "")),
                    title=job.get("jobTitle", "")[:256],
                    description=(job.get("jobExcerpt") or "")[:5000],
                    url=job.get("url", ""),
                    budget=job.get("annualSalaryMin", "") or "",
                    posted_at=posted_at,
                    raw=job,
                )
            )

        return posts
```

**تشریح:** ساختار دقیقاً مثل `remotive.py` هست. تفاوت‌ها:

<div align='center' dir='rtl'>

| تفاوت | خط |
|-------|-----|
| <span dir='rtl'>آدرس API</span> | <span dir='ltr'>`JOBICY_URL`</span> |
| <span dir='rtl'>اسم کلید عنوان</span> |<span dir='rtl'> <span dir='ltr'>`jobTitle`</span> به جای <span dir='ltr'>`title`</span> </span>|
| <span dir='rtl'>اسم کلید توضیحات</span> |<span dir='rtl'> <span dir='ltr'>`jobExcerpt`</span> به جای <span dir='ltr'>`description`</span> </span>|
| <span dir='rtl'>اسم کلید تاریخ</span> |<span dir='rtl'> <span dir='ltr'>`pubDate`</span> به جای <span dir='ltr'>`publication_date`</span> </span>|
| <span dir='rtl'>اسم کلید بودجه</span> |<span dir='rtl'> <span dir='ltr'>`annualSalaryMin`</span> به جای <span dir='ltr'>`salary`</span> </span>|

</div>

**نکته‌ی مهم:** این نشون می‌ده هر API ساختار خودش رو داره. **کلاس `BaseScraper` این تفاوت‌ها رو پنهان می‌کنه.** کد بالا (تسک‌ها) فقط `ScrapedPost` می‌بینه، نه تفاوت APIها.

---

### 🔹 فایل ۱۴: `radar/scrapers/rss.py`

```python
"""Generic RSS/Atom scraper using feedparser."""

import datetime as dt

import feedparser

from .base import BaseScraper, ScrapedPost


class GenericRSScraper(BaseScraper):
    """Parses a generic RSS/Atom feed referenced by the source base_url."""

    def fetch(self) -> list[ScrapedPost]:
        if not self.source.base_url:
            return []

        feed = feedparser.parse(self.source.base_url)
        posts: list[ScrapedPost] = []

        for entry in feed.entries:
            posted_at = None
            if getattr(entry, "published_parsed", None):
                posted_at = dt.datetime(
                    *entry.published_parsed[:6], tzinfo=dt.timezone.utc
                )

            posts.append(
                ScrapedPost(
                    external_id=getattr(entry, "id", "") or entry.get("link", ""),
                    title=(entry.get("title") or "")[:256],
                    description=(entry.get("summary") or "")[:5000],
                    url=entry.get("link", ""),
                    posted_at=posted_at,
                    raw={"title": entry.get("title"), "link": entry.get("link")},
                )
            )

        return posts
```

**تشریح تک‌تک خطوط:**

<div align='center' dir='rtl'>

| خط | تشریح |
|----|-------|
| <span dir='ltr'>`import datetime as dt`</span> |<span dir='rtl'> • «ماژول datetime با اسم `dt`». <span dir='ltr'>`as`</span> = «با این اسم صداش کن». </span>|
| <span dir='ltr'>`import feedparser`</span> |<span dir='rtl'> • **«کتابخونه‌ی پارس RSS/Atom».** </span>|
| <span dir='ltr'>`from .base import BaseScraper, ScrapedPost`</span> |<span dir='rtl'> • «کلاس پایه و dataclass». </span>|
| <span dir='ltr'>`class GenericRSScraper(BaseScraper):`</span> |<span dir='rtl'> • «از `BaseScraper` ارث ببر». </span>|
| <span dir='ltr'>`def fetch(self) -> list[ScrapedPost]:`</span> |<span dir='rtl'> • «متد `fetch`». </span>|
| <span dir='ltr'>`if not self.source.base_url: return []`</span> |<span dir='rtl'> • «اگه URL نداشت، خالی برگردون». **محافظت.** </span>|
| <span dir='ltr'>`feed = feedparser.parse(self.source.base_url)`</span> |<span dir='rtl'> • **«RSS رو بگیر و پارس کن».** خودش HTTP می‌زنه، XML رو می‌خونه، به شیء تبدیل می‌کنه. </span>|
| <span dir='ltr'>`posts: list[ScrapedPost] = []`</span> |<span dir='rtl'> • «لیست خالی». </span>|
| <span dir='ltr'>`for entry in feed.entries:`</span> |<span dir='rtl'> • «حلقه روی هر آیتم خبر». هر خبر = یه `entry`. </span>|
| <span dir='ltr'>`posted_at = None`</span> |<span dir='rtl'> • «مقدار اولیه». </span>|
| <span dir='ltr'>`if getattr(entry, "published_parsed", None):`</span> |<span dir='rtl'> • **«اگه `published_parsed` بود».** `getattr` = «گرفتن صفت با احتیاط» (اگه نبود، خطا نده، `None` بده). </span>|
| <span dir='ltr'>`posted_at = dt.datetime(*entry.published_parsed[:6], tzinfo=dt.timezone.utc)`</span> |<span dir='rtl'> <span dir='rtl'>• **«از tuple تاریخ بساز».**</span><br> <span dir='rtl'>• `published_parsed` یه tuple هست: <span dir='ltr'>`(year, month, day, hour, minute, second, ...)`</span>.</span><br> <span dir='rtl'>• <span dir='ltr'>`[:6]`</span> = «۶ تای اول».</span><br> <span dir='rtl'>• `*` = «باز کردن tuple» (یعنی <span dir='ltr'>`datetime(2024, 1, 15, ...)`</span>).</span><br> <span dir='rtl'>• `tzinfo=UTC` = «به وقت UTC».</span><br> </span>|
| <span dir='ltr'>`posts.append(ScrapedPost(...))`</span> |<span dir='rtl'> • «اضافه به لیست». </span>|
| <span dir='ltr'>`external_id=getattr(entry, "id", "") or entry.get("link", "")`</span> |<span dir='rtl'> • **«شناسه».** اگه `id` بود بده، وگرنه <span dir='ltr'>`link`</span>. <span dir='ltr'>`or`</span> = «اگه اولی خالی بود، دومی». </span>|
| <span dir='ltr'>`title=(entry.get("title") or "")[:256]`</span> |<span dir='rtl'> • «عنوان». <span dir='ltr'>`or ""`</span> = «اگه None بود، رشته خالی». <span dir='ltr'>`[:256]`</span> = «برش». </span>|
| <span dir='ltr'>`description=(entry.get("summary") or "")[:5000]`</span> |<span dir='rtl'> • «توضیحات». `summary` = «خلاصه» توی RSS. </span>|
| <span dir='ltr'>`url=entry.get("link", "")`</span> |<span dir='rtl'> • «آدرس». </span>|
| <span dir='ltr'>`posted_at=posted_at`</span> |<span dir='rtl'> • «زمان». </span>|
| <span dir='ltr'>`raw={"title": ..., "link": ...}`</span> |<span dir='rtl'> • «فقط بخش‌های مهم رو نگه دار». </span>|
| <span dir='ltr'>`return posts`</span> |<span dir='rtl'> • «لیست رو برگردون». </span>|

</div>

<div align='right' dir='rtl'>

> 🔍 **آموزش پکیج `feedparser` — از صفر**
>
> <span dir='rtl'>**`feedparser`** = کتابخونه‌ی پایتون برای خوندن **RSS** و **Atom**.</span><br>
>
> <span dir='rtl'>**RSS چیه؟** یه فرمت XML برای انتشار محتوای خبری. سایت‌های خبری، وبلاگ‌ها، پادکست‌ها فید RSS دارن.</span><br>
>
> **مثال:** <span dir='ltr'>`https://blog.example.com/rss.xml`</span> یه فید RSS هست.
>
> **استفاده:**
>
>
>  <div align='left' dir='ltr'>
> 
> ```python
> import feedparser
> feed = feedparser.parse("https://blog.example.com/rss.xml")
> for entry in feed.entries:
>     print(entry.title)
>     print(entry.link)
> ```
>
>  </div>
>
>  
> 
>
> **چرا RSS خوبه؟** چون **قانونیه**، **سریع‌تره**، و **ساختار مشخصی** داره. اگه سایت فید RSS داره، همیشه **RSS رو به scraping ترجیح بده**.

</div>

---

### 🔹 فایل ۱۵: `radar/scrapers/registry.py`

```python
"""Maps a Source.kind to the right scraper class."""

from .base import BaseScraper
from .jobicy import JobicyScraper
from .mock import MockScraper
from .remotive import RemotiveScraper
from .rss import GenericRSScraper


SCRAPER_REGISTRY = {
    "mock": MockScraper,
    "remotive": RemotiveScraper,
    "jobicy": JobicyScraper,
    "rss": GenericRSScraper,
}


def get_scraper(source) -> BaseScraper:
    """Return a scraper instance for the given Source."""
    try:
        scraper_cls = SCRAPER_REGISTRY[source.kind]
    except KeyError as exc:
        raise ValueError(f"Unknown source kind: {source.kind}") from exc
    return scraper_cls(source)
```

**تشریح تک‌تک خطوط:**

<div align='center' dir='rtl'>

| خط | تشریح |
|----|-------|
| <span dir='ltr'>`from .base import BaseScraper`</span> |<span dir='rtl'> • «کلاس پایه». برای type hint. </span>|
| <span dir='ltr'>`from .jobicy import JobicyScraper`</span> |<span dir='rtl'> • «اسکرپر Jobicy». </span>|
| <span dir='ltr'>`from .mock import MockScraper`</span> |<span dir='rtl'> • «اسکرپر Mock». </span>|
| <span dir='ltr'>`from .remotive import RemotiveScraper`</span> |<span dir='rtl'> • «اسکرپر Remotive». </span>|
| <span dir='ltr'>`from .rss import GenericRSScraper`</span> |<span dir='rtl'> • «اسکرپر RSS». </span>|
| <span dir='ltr'>`SCRAPER_REGISTRY = {...}`</span> |<span dir='rtl'> • **«رجیستری اسکرپرها».** دیکشنری: کلید = نوع منبع، مقدار = کلاس اسکرپر. `registry` = «دفتر ثبت». </span>|
| <span dir='ltr'>`"mock": MockScraper,`</span> |<span dir='rtl'> • «اگه `kind` برابر `"mock"` بود، کلاس `MockScraper`». </span>|
| <span dir='ltr'>`"remotive": RemotiveScraper,`</span> |<span dir='rtl'> • «همون الگو». </span>|
| <span dir='ltr'>`"jobicy": JobicyScraper,`</span> |<span dir='rtl'> • «همون الگو». </span>|
| <span dir='ltr'>`"rss": GenericRSScraper,`</span> |<span dir='rtl'> • «همون الگو». </span>|
| <span dir='ltr'>`def get_scraper(source) -> BaseScraper:`</span> |<span dir='rtl'> • «تابع کارخانه». از `source.kind`، کلاس درست رو پیدا کن و ازش نمونه بساز. </span>|
| <span dir='ltr'>`try:`</span> |<span dir='rtl'> • «سعی کن». </span>|
| <span dir='ltr'>`scraper_cls = SCRAPER_REGISTRY[source.kind]`</span> |<span dir='rtl'> • «کلاس رو پیدا کن». <span dir='ltr'>`[key]`</span> = «دسترسی به مقدار با کلید». </span>|
| <span dir='ltr'>`except KeyError as exc:`</span> |<span dir='rtl'> • **«اگه نبود، خطا».** `KeyError` = «کلید توی دیکشنری نبود». `as exc` = «با اسم `exc` نگهش دار». </span>|
| <span dir='ltr'>`raise ValueError(f"Unknown source kind: {source.kind}") from exc`</span> |<span dir='rtl'> • «`ValueError` با پیام واضح». `from exc` = «زنجیره‌ی خطا رو حفظ کن». </span>|
| <span dir='ltr'>`return scraper_cls(source)`</span> |<span dir='rtl'> • **«نمونه بساز».** <span dir='ltr'>`scraper_cls(source)`</span> = «`MockScraper(source)`». </span>|

</div>

**چرا این الگو خوبه؟** به‌جای <span dir='ltr'>`if source.kind == "mock": ... elif source.kind == "remotive": ...`</span>، از **دیکشنری** استفاده کردیم. اضافه کردن منبع جدید = فقط یه خط به <span dir='ltr'>`SCRAPER_REGISTRY`</span>. **Open/Closed Principle.**

---

### 🔹 فایل ۱۶: `radar/services/redis_client.py`

```python
"""Shared Redis client (uses the same URL as Celery broker)."""

import redis
from django.conf import settings


def get_redis() -> redis.Redis:
    """Return a Redis client connected to the broker database."""
    return redis.Redis.from_url(settings.CELERY_BROKER_URL, decode_responses=True)
```

**تشریح تک‌تک خطوط:**

<div align='center' dir='rtl'>

| خط | تشریح |
|----|-------|
| <span dir='ltr'>`import redis`</span> |<span dir='rtl'> • **«کلاینت Redis برای پایتون».** </span>|
| <span dir='ltr'>`from django.conf import settings`</span> |<span dir='rtl'> • «تنظیمات». </span>|
| <span dir='ltr'>`def get_redis() -> redis.Redis:`</span> |<span dir='rtl'> • «تابع برگرداندن کلاینت». <span dir='ltr'>`-> redis.Redis`</span> = «خروجی: کلاینت Redis». </span>|
| <span dir='ltr'>`return redis.Redis.from_url(settings.CELERY_BROKER_URL, decode_responses=True)`</span> |<span dir='rtl'> <span dir='rtl'>• **«از URL، کلاینت بساز».**</span><br> <span dir='rtl'>• `from_url` = «از رشته‌ی URL».</span><br> <span dir='rtl'>• <span dir='ltr'>`settings.CELERY_BROKER_URL`</span> = «<span dir='ltr'>`redis://localhost:6379/0`</span>».</span><br> <span dir='rtl'>• `decode_responses=True` = «داده‌ها رو خودکار از بایت به متن تبدیل کن». بدون این، <span dir='ltr'>`r.get("key")`</span> مقدار <span dir='ltr'>`b'hello'`</span> برمی‌گردونه نه <span dir='ltr'>`'hello'`</span>.</span><br> </span>|

</div>

<div align='right' dir='rtl'>

> 🔍 **آموزش پکیج `redis` — از صفر**
>
> <span dir='rtl'>**`redis`** = کلاینت رسمی Redis برای پایتون. **Redis** یه دیتابیس key-value در حافظه‌ست.</span><br>
>
> **مثال روزمره:** Redis = یه **یخچال** خیلی سریع. هر چی توش بذاری، فوری پس می‌گیری.
>
> **اتصال:**
>
> <div align='left' dir='ltr'>
> 
> ```python
> import redis
> r = redis.Redis(host="localhost", port=6379, db=0, decode_responses=True)
> ```
>
> <div>
>
>
>  <div align='right' dir='rtl'>
>
> **دستورات مهم:**<br>
> <span dir='rtl'>• <span dir='ltr'>`r.set("key", "value")`</span> — ذخیره کن.</span><br>
> <span dir='rtl'>• <span dir='ltr'>`r.get("key")`</span> — بخون.</span><br>
> <span dir='rtl'>• <span dir='ltr'>`r.delete("key")`</span> — حذف کن.</span><br>
> <span dir='rtl'>• <span dir='ltr'>`r.exists("key")`</span> — آیا هست؟</span><br>
> <span dir='rtl'>• <span dir='ltr'>`r.expire("key", 60)`</span> — TTL: بعد از ۶۰ ثانیه پاک کن.</span><br>
> <span dir='rtl'>• <span dir='ltr'>`r.sadd("set", "a")`</span> — اضافه به Set.</span><br>
> <span dir='rtl'>• <span dir='ltr'>`r.sismember("set", "a")`</span> — آیا "a" توی Set هست؟</span><br>
> <span dir='rtl'>• <span dir='ltr'>`r.hset("hash", mapping={"a": 1})`</span> — ذخیره‌ی چند فیلد.</span><br>
> <span dir='rtl'>• <span dir='ltr'>`r.hgetall("hash")`</span> — همه‌ی فیلدها.</span><br>
> <span dir='rtl'>• <span dir='ltr'>`r.lpush("list", "item")`</span> — اضافه به ابتدای لیست.</span><br>
> <span dir='rtl'>• <span dir='ltr'>`r.set("lock", "1", nx=True, ex=60)`</span> — «فقط اگه نبود» + <span dir='ltr'>TTL</span> ۶۰ ثانیه = **قفل توزیع‌شده**.</span><br>
>
> </div>

</div>

---

### 🔹 فایل ۱۷: `radar/services/dedup.py`

```python
"""Redis Set-based dedup to avoid re-processing the same post."""

from django.conf import settings

from .redis_client import get_redis


def _key(source_slug: str) -> str:
    return f"{settings.RADAR_DEDUP_KEY}:{source_slug}"


def is_duplicate(source_slug: str, external_id: str) -> bool:
    """Return True if we have seen this (source, external_id) before."""
    client = get_redis()
    return bool(client.sismember(_key(source_slug), external_id))


def mark_seen(source_slug: str, external_id: str) -> None:
    """Record a (source, external_id) pair as seen."""
    client = get_redis()
    client.sadd(_key(source_slug), external_id)


def mark_many_seen(source_slug: str, external_ids: list[str]) -> None:
    """Bulk-record seen IDs in a single roundtrip."""
    if not external_ids:
        return
    client = get_redis()
    client.sadd(_key(source_slug), *external_ids)


def is_duplicate_many(source_slug: str, external_ids: list[str]) -> list[bool]:
    """Bulk-check duplicates. Returns a bool list aligned with input."""
    if not external_ids:
        return []
    client = get_redis()
    pipeline = client.pipeline()
    for ext_id in external_ids:
        pipeline.sismember(_key(source_slug), ext_id)
    return [bool(v) for v in pipeline.execute()]
```

**تشریح تک‌تک خطوط:**

<div align='center' dir='rtl'>

| خط | تشریح |
|----|-------|
| <span dir='ltr'>`from .redis_client import get_redis`</span> |<span dir='rtl'> • «تابع اتصال به Redis». </span>|
| <span dir='ltr'>`def _key(source_slug: str) -> str:`</span> |<span dir='rtl'> • **«اسم کلید Redis».** `_` = «داخلی». </span>|
| <span dir='ltr'>`return f"{settings.RADAR_DEDUP_KEY}:{source_slug}"`</span> |<span dir='rtl'> • «مثلاً <span dir='ltr'>`radar:dedup:mock`</span>». <span dir='ltr'>`:`</span> = «جداکننده». </span>|
| <span dir='ltr'>`def is_duplicate(source_slug, external_id):`</span> |<span dir='rtl'> • «آیا قبلاً دیده شده؟». </span>|
| <span dir='ltr'>`client = get_redis()`</span> |<span dir='rtl'> • «اتصال». </span>|
| <span dir='ltr'>`return bool(client.sismember(_key(source_slug), external_id))`</span> |<span dir='rtl'> • **«`SISMEMBER` = «آیا این عضو توی Set هست؟»».** <span dir='ltr'>`bool()`</span> = «به True/False تبدیل کن». <span dir='ltr'>Redis</span> برمی‌گردونه ۰ یا ۱. </span>|
| <span dir='ltr'>`def mark_seen(source_slug, external_id):`</span> |<span dir='rtl'> • «ثبت به‌عنوان دیده‌شده». </span>|
| <span dir='ltr'>`client.sadd(_key(source_slug), external_id)`</span> |<span dir='rtl'> • **«`SADD` = «اضافه به Set»».** </span>|
| <span dir='ltr'>`def mark_many_seen(source_slug, external_ids):`</span> |<span dir='rtl'> • «اضافه‌ی گروهی». </span>|
| <span dir='ltr'>`if not external_ids: return`</span> |<span dir='rtl'> • «اگه لیست خالی، برگرد». </span>|
| <span dir='ltr'>`client.sadd(_key(source_slug), *external_ids)`</span> |<span dir='rtl'> • **«اضافه‌ی گروهی».** `*` = «باز کردن لیست». <span dir='ltr'>`SADD key a b c`</span> = «<span dir='ltr'>a</span>، <span dir='ltr'>b</span>، <span dir='ltr'>c</span> رو اضافه کن». **یه roundtrip شبکه، سریع‌تر.** </span>|
| <span dir='ltr'>`def is_duplicate_many(source_slug, external_ids):`</span> |<span dir='rtl'> • «چک گروهی». </span>|
| <span dir='ltr'>`if not external_ids: return []`</span> |<span dir='rtl'> • «اگه خالی، لیست خالی». </span>|
| <span dir='ltr'>`pipeline = client.pipeline()`</span> |<span dir='rtl'> • **«`pipeline`» = «دسته‌ای».** چند دستور رو یه‌جا می‌فرسته. **مثل خرید عمده.** </span>|
| <span dir='ltr'>`for ext_id in external_ids:`</span> |<span dir='rtl'> • «حلقه». </span>|
| <span dir='ltr'>`pipeline.sismember(...)`</span> |<span dir='rtl'> • «دستور رو صف کن». </span>|
| <span dir='ltr'>`return [bool(v) for v in pipeline.execute()]`</span> |<span dir='rtl'> • **«همه رو یه‌جا بفرست».** <span dir='ltr'>`execute()`</span> = «اجرا». <span dir='ltr'>`[bool(v) for v in ...]`</span> = «list comprehension» = «هر مقدار رو به bool تبدیل کن». </span>|

</div>

<div align='right' dir='rtl'>

> 🔍 **مرور مفهوم: Redis Set — به زبان ساده**
>
> <span dir='rtl'>**Set** = «مجموعه‌ی بدون تکرار». اضافه کردن یه عضو تکراری، **هیچ کاری نمی‌کنه**.</span><br>
>
> **مثال روزمره:** یه لیست از اسم‌های مهمون‌ها. اگه «علی» رو دوبار اضافه کنی، باز یه بار توی لیست هست.
>
> **عملیات مهم:**<br>
> <span dir='rtl'>• `SADD key member` — اضافه کن.</span><br>
> <span dir='rtl'>• `SISMEMBER key member` — آیا هست؟</span><br>
> <span dir='rtl'>• `SMEMBERS key` — همه رو بگیر.</span><br>
> <span dir='rtl'>• `SCARD key` — تعداد.</span><br>
>
> **چرا Set برای dedup؟** چون **خودکار** تکراری رو حذف می‌کنه. و `SISMEMBER` خیلی سریعه — O(1) با hash table.</span><br>

> 🔍 **مرور مفهوم: Pipeline در Redis — به زبان ساده**
>
> <span dir='rtl'>**Pipeline** = «چند دستور Redis رو یه‌جا بفرست، جواب‌ها رو یه‌جا بگیر».</span><br>
>
> **مثال روزمره:** به‌جای ۱۰۰ بار رفتن به مغازه، **یه لیست خرید** می‌بری و یه بار می‌ری. **۱۰۰ بار رفت‌وآمد شبکه = ۱ بار.**

</div>

---

### 🔹 فایل ۱۸: `radar/services/rate_limit.py`

```python
"""Token bucket rate limiter backed by Redis (Lua script, atomic)."""

import time

from django.conf import settings

from .redis_client import get_redis

TOKEN_BUCKET_LUA = """
local key = KEYS[1]
local rate = tonumber(ARGV[1])
local capacity = tonumber(ARGV[2])
local now = tonumber(ARGV[3])

local bucket = redis.call('HMGET', key, 'tokens', 'last')
local tokens = tonumber(bucket[1]) or capacity
local last = tonumber(bucket[2]) or now

local elapsed = math.max(0, now - last)
tokens = math.min(capacity, tokens + elapsed * (rate / capacity))
last = now

local allowed = 0
if tokens >= 1 then
  tokens = tokens - 1
  allowed = 1
end

redis.call('HMSET', key, 'tokens', tokens, 'last', last)
redis.call('EXPIRE', key, 120)
return allowed
"""


def allow_request(source_slug: str) -> bool:
    """Return True if a request to this source is allowed right now."""
    client = get_redis()
    rate = settings.RADAR_RATE_LIMIT_PER_MIN / 60.0
    capacity = settings.RADAR_RATE_LIMIT_PER_MIN
    now = int(time.time())
    key = f"radar:rate:{source_slug}"
    allowed = client.eval(TOKEN_BUCKET_LUA, 1, key, rate, capacity, now)
    return bool(allowed)
```

**تشریح تک‌تک خطوط:**

<div align='center' dir='rtl'>

| خط | تشریح |
|----|-------|
| <span dir='ltr'>`import time`</span> |<span dir='rtl'> • «ماژول زمان». <span dir='ltr'>`time.time()`</span> = «ثانیه‌های از <span dir='ltr'>epoch</span> (۱۹۷۰)». </span>|
| <span dir='ltr'>`from django.conf import settings`</span> |<span dir='rtl'> • «تنظیمات». </span>|
| <span dir='ltr'>`from .redis_client import get_redis`</span> |<span dir='rtl'> • «اتصال Redis». </span>|
| <span dir='ltr'>`TOKEN_BUCKET_LUA = """..."""`</span> |<span dir='rtl'> • **«کد Lua».** <span dir='ltr'>Lua</span> یه زبان اسکریپت سبکه که Redis می‌فهمه. سه‌گانه‌ی <span dir='ltr'>`"""`</span> = «رشته‌ی چندخطی». </span>|
| <span dir='ltr'>`local key = KEYS[1]`</span> |<span dir='rtl'> • «کلید Redis (آرگومان اول)». `local` = «متغیر محلی». </span>|
| <span dir='ltr'>`local rate = tonumber(ARGV[1])`</span> |<span dir='rtl'> • «نرخ (تعداد توکن در ثانیه)». `tonumber` = «به عدد تبدیل کن». `ARGV` = «آرگومان‌های متنی». </span>|
| <span dir='ltr'>`local capacity = tonumber(ARGV[2])`</span> |<span dir='rtl'> • «ظرفیت سطل». </span>|
| <span dir='ltr'>`local now = tonumber(ARGV[3])`</span> |<span dir='rtl'> • «زمان الان». </span>|
| <span dir='ltr'>`local bucket = redis.call('HMGET', key, 'tokens', 'last')`</span> |<span dir='rtl'> • **«خوندن دو فیلد از Hash».** <span dir='ltr'>`HMGET`</span> = «چند فیلد بگیر». `redis.call` = «دستور Redis رو صدا بزن». </span>|
| <span dir='ltr'>`local tokens = tonumber(bucket[1]) or capacity`</span> |<span dir='rtl'> • «تعداد توکن‌های فعلی». `or capacity` = «اگه نبود، پر». </span>|
| <span dir='ltr'>`local last = tonumber(bucket[2]) or now`</span> |<span dir='rtl'> • «آخرین بار کی بود». </span>|
| <span dir='ltr'>`local elapsed = math.max(0, now - last)`</span> |<span dir='rtl'> • **«چقدر زمان گذشته».** <span dir='ltr'>`math.max(0, ...)`</span> = «حداقل صفر». اگه زمان عقب رفته باشه، منفی نشه. </span>|
| <span dir='ltr'>`tokens = math.min(capacity, tokens + elapsed * (rate / capacity))`</span> |<span dir='rtl'> • **«توکن‌های جدید».** به‌اندازه‌ی زمان گذشته، توکن اضافه می‌شه. <span dir='ltr'>`rate / capacity`</span> = «نرخ اضافه شدن توکن در ثانیه». <span dir='ltr'>`math.min(capacity, ...)`</span> = «از capacity بیشتر نشه». </span>|
| <span dir='ltr'>`last = now`</span> |<span dir='rtl'> • «به‌روزرسانی زمان آخرین». </span>|
| <span dir='ltr'>`local allowed = 0`</span> |<span dir='rtl'> • «مقدار اولیه». </span>|
| <span dir='ltr'>`if tokens >= 1 then`</span> |<span dir='rtl'> • «اگه حداقل ۱ توکن داری...». </span>|
| <span dir='ltr'>`tokens = tokens - 1`</span> |<span dir='rtl'> • «...یکی خرج کن». </span>|
| <span dir='ltr'>`allowed = 1`</span> |<span dir='rtl'> • «...اجازه دادی». </span>|
| <span dir='ltr'>`end`</span> |<span dir='rtl'> • «پایان if». </span>|
| <span dir='ltr'>`redis.call('HMSET', key, 'tokens', tokens, 'last', last)`</span> |<span dir='rtl'> • «ذخیره‌ی توکن‌های جدید». </span>|
| <span dir='ltr'>`redis.call('EXPIRE', key, 120)`</span> |<span dir='rtl'> • «<span dir='ltr'>TTL</span> ۱۲۰ ثانیه». اگه دیگه استفاده نشد، پاک بشه. </span>|
| <span dir='ltr'>`return allowed`</span> |<span dir='rtl'> • «۱ = اجازه، ۰ = نه». </span>|
| <span dir='ltr'>`def allow_request(source_slug: str) -> bool:`</span> |<span dir='rtl'> • «تابع اصلی». </span>|
| <span dir='ltr'>`client = get_redis()`</span> |<span dir='rtl'> • «اتصال». </span>|
| <span dir='ltr'>`rate = settings.RADAR_RATE_LIMIT_PER_MIN / 60.0`</span> |<span dir='rtl'> • «نرخ در ثانیه». مثلاً «۱۰ در دقیقه ← ۰.۱۶۷ در ثانیه». </span>|
| <span dir='ltr'>`capacity = settings.RADAR_RATE_LIMIT_PER_MIN`</span> |<span dir='rtl'> • «ظرفیت = ۱۰». </span>|
| <span dir='ltr'>`now = int(time.time())`</span> |<span dir='rtl'> • «زمان الان به عدد صحیح». </span>|
| <span dir='ltr'>`key = f"radar:rate:{source_slug}"`</span> |<span dir='rtl'> • «اسم کلید». </span>|
| <span dir='ltr'>`allowed = client.eval(TOKEN_BUCKET_LUA, 1, key, rate, capacity, now)`</span> |<span dir='rtl'> • **«اجرای اسکریپت Lua».** <span dir='ltr'>`eval`</span> = «اجرا کن». <span dir='ltr'>`1`</span> = «تعداد KEYS». <span dir='ltr'>`key`</span> = «کلید». <span dir='ltr'>`rate, capacity, now`</span> = «ARGVها». **همه‌ی این عملیات atomic‌ه.** </span>|
| <span dir='ltr'>`return bool(allowed)`</span> |<span dir='rtl'> • «به bool تبدیل کن». </span>|

</div>

<div align='right' dir='rtl'>

> 🔍 **مرور مفهوم: Token Bucket — به زبان ساده**
>
> <span dir='rtl'>**Token Bucket** = «سطل توکن».</span><br>
>
> **مثال روزمره:** تصور کن یه سطل داری که هر ثانیه **N تا توکن** توش می‌ریزه. هر بار که درخواست می‌دی، **۱ توکن** از سطل برمی‌داری. اگه سطل خالی باشه، درخواستت **رد** می‌شه.
>
> **چرا؟** برای این‌که به یه سایت **حمله‌ی ناخواسته** نکنی. مثلاً «حداکثر ۱۰ درخواست در دقیقه».

> 🔍 **مرور مفهوم: Lua Scripting در Redis — به زبان ساده**
>
> <span dir='rtl'>**Lua** = «زبانی که Redis می‌فهمه».</span><br>
>
> **مشکل:** اگه بخوای «چک کن، اگه بود بذار» رو با پایتون انجام بدی، **سه تا roundtrip شبکه** لازمه. بین این‌ها، یه Worker دیگه هم می‌تونه همون کار رو بکنه ← **race condition**.
>
> **راه‌حل:** Lua رو **Redis خودش** اجرا می‌کنه. **کل عملیات، یه تراکنش atomic‌ه.**

</div>

---

### 🔹 فایل ۱۹: `radar/services/lock.py`

```python
"""Distributed lock per source using Redis SET NX EX."""

from django.conf import settings

from .redis_client import get_redis


def acquire(source_slug: str) -> bool:
    """Try to acquire the lock for a source. Returns True on success."""
    client = get_redis()
    key = f"radar:lock:{source_slug}"
    return bool(client.set(key, "1", nx=True, ex=settings.RADAR_LOCK_TTL))


def release(source_slug: str) -> None:
    """Release the lock for a source (safe no-op if not held)."""
    client = get_redis()
    client.delete(f"radar:lock:{source_slug}")
```

**تشریح تک‌تک خطوط:**

<div align='center' dir='rtl'>

| خط | تشریح |
|----|-------|
| <span dir='ltr'>`from .redis_client import get_redis`</span> |<span dir='rtl'> • «اتصال Redis». </span>|
| <span dir='ltr'>`def acquire(source_slug: str) -> bool:`</span> |<span dir='rtl'> • «گرفتن قفل». </span>|
| <span dir='ltr'>`client = get_redis()`</span> |<span dir='rtl'> • «اتصال». </span>|
| <span dir='ltr'>`key = f"radar:lock:{source_slug}"`</span> |<span dir='rtl'> • «اسم کلید». </span>|
| <span dir='ltr'>`return bool(client.set(key, "1", nx=True, ex=settings.RADAR_LOCK_TTL))`</span> |<span dir='rtl'> <span dir='rtl'>• **«<span dir='ltr'>`SET`</span> با <span dir='ltr'>`NX`</span> و <span dir='ltr'>`EX`</span>».**</span><br> <span dir='rtl'>• <span dir='ltr'>`nx=True`</span> = **«<span dir='ltr'>`NX`</span> = Only if Not eXists»** = «فقط اگه وجود نداره».</span><br> <span dir='rtl'>• <span dir='ltr'>`ex=60`</span> = «<span dir='ltr'>TTL</span> ۶۰ ثانیه».</span><br> • **این یه دستور atomic‌ه.** یعنی «فقط اگه کسی نگرفتش، بگیرش».</span><br> <span dir='rtl'>• <span dir='ltr'>`bool()`</span> = «به True/False تبدیل کن».</span><br> </span>|
| <span dir='ltr'>`def release(source_slug: str) -> None:`</span> |<span dir='rtl'> • «آزاد کردن قفل». <span dir='ltr'>`-> None`</span> = «خروجی نداره». </span>|
| <span dir='ltr'>`client = get_redis()`</span> |<span dir='rtl'> • «اتصال». </span>|
| <span dir='ltr'>`client.delete(f"radar:lock:{source_slug}")`</span> |<span dir='rtl'> • «حذف کلید». </span>|

</div>

<div align='right' dir='rtl'>

> 🔍 **مرور مفهوم: Distributed Lock — به زبان ساده**
>
> **قفل توزیع‌شده** = «قفلی که همه‌ی Workerها می‌بیننش».
>
> **مشکل:** دو تا Worker هم‌زمان سعی می‌کنن منبع Mock رو اسکرپ کنن. هر دو `get_or_create` می‌زنن. **کدوم یکی برنده می‌شه؟**
>
> **راه‌حل:** قبل از اسکرپ، هر Worker سعی می‌کنه قفل بگیره. **فقط یکی موفق می‌شه.**
>
> **مثال روزمره:** یه اتاق کنفرانس. قبل از جلسه، چک می‌کنی «در قفله؟». اگه نبود، تو قفل می‌کنی.
>
> **چرا TTL؟** اگه Worker کرش کنه و قفل رو آزاد نکنه، **برای همیشه قفل می‌مونه**. با `ex=60`، بعد از ۶۰ ثانیه خودکار باز می‌شه.

</div>

---

### 🔹 فایل ۲۰: `radar/services/progress.py`

```python
"""Per-run progress tracked in a Redis Hash."""

from .redis_client import get_redis


def _key(run_id: str) -> str:
    return f"radar:progress:{run_id}"


def start(run_id: str, total: int) -> None:
    """Initialize progress for a scraping run."""
    client = get_redis()
    client.hset(
        _key(run_id),
        mapping={"total": total, "done": 0, "failed": 0, "status": "running"},
    )
    client.expire(_key(run_id), 3600)


def increment(run_id: str, field: str = "done") -> None:
    """Increment a field (`done` or `failed`)."""
    client = get_redis()
    client.hincrby(_key(run_id), field, 1)


def finish(run_id: str, status: str = "finished") -> None:
    """Mark the run as finished."""
    client = get_redis()
    client.hset(_key(run_id), "status", status)


def get(run_id: str) -> dict:
    """Return the progress dict (empty if unknown)."""
    client = get_redis()
    return client.hgetall(_key(run_id))
```

**تشریح تک‌تک خطوط:**

<div align='center' dir='rtl'>

| خط | تشریح |
|----|-------|
| <span dir='ltr'>`from .redis_client import get_redis`</span> |<span dir='rtl'> • «اتصال Redis». </span>|
| <span dir='ltr'>`def _key(run_id: str) -> str:`</span> |<span dir='rtl'> • «اسم کلید». </span>|
| <span dir='ltr'>`return f"radar:progress:{run_id}"`</span> |<span dir='rtl'> • «مثلاً <span dir='ltr'>`radar:progress:abc-123`</span>». </span>|
| <span dir='ltr'>`def start(run_id: str, total: int) -> None:`</span> |<span dir='rtl'> • «شروع پیشرفت». </span>|
| <span dir='ltr'>`client = get_redis()`</span> |<span dir='rtl'> • «اتصال». </span>|
| <span dir='ltr'>`client.hset(_key(run_id), mapping={...})`</span> |<span dir='rtl'> <span dir='rtl'>• **«ذخیره‌ی چند فیلد در Hash».**</span><br> <span dir='rtl'>• <span dir='ltr'>`hset`</span> = «چند فیلد ذخیره کن».</span><br> <span dir='rtl'>• <span dir='ltr'>`mapping`</span> = «دیکشنری».</span><br> <span dir='rtl'>• <span dir='ltr'>`total`</span> = «کل منابع».</span><br> <span dir='rtl'>• <span dir='ltr'>`done`</span> = «انجام‌شده».</span><br> <span dir='rtl'>• <span dir='ltr'>`failed`</span> = «شکست‌خورده».</span><br> <span dir='rtl'>• <span dir='ltr'>`status`</span> = «در حال اجرا».</span><br> </span>|
| <span dir='ltr'>`client.expire(_key(run_id), 3600)`</span> |<span dir='rtl'> • «<span dir='ltr'>TTL</span> ۱ ساعت». </span>|
| <span dir='ltr'>`def increment(run_id: str, field: str = "done") -> None:`</span> |<span dir='rtl'> • «افزایش یه فیلد». <span dir='ltr'>`field: str = "done"`</span> = «پیش‌فرض `done`». </span>|
| <span dir='ltr'>`client.hincrby(_key(run_id), field, 1)`</span> |<span dir='rtl'> • **«`HINCRBY` = افزایش فیلد».** <span dir='ltr'>`+1`</span> به `done` یا <span dir='ltr'>`failed`</span>. **atomic‌ه** — دو Worker هم‌زمان، تداخل نمی‌کنن. </span>|
| <span dir='ltr'>`def finish(run_id: str, status: str = "finished") -> None:`</span> |<span dir='rtl'> • «پایان». </span>|
| <span dir='ltr'>`client.hset(_key(run_id), "status", status)`</span> |<span dir='rtl'> • «تنظیم وضعیت». </span>|
| <span dir='ltr'>`def get(run_id: str) -> dict:`</span> |<span dir='rtl'> • «گرفتن پیشرفت». </span>|
| <span dir='ltr'>`return client.hgetall(_key(run_id))`</span> |<span dir='rtl'> • **«همه‌ی فیلدها».** دیکشنری برمی‌گردونه. </span>|

</div>

---

### 🔹 فایل ۲۱: `radar/services/skill_extractor.py`

```python
"""Extract skill slugs from free-form text using a keyword map."""

SKILL_KEYWORDS = {
    "python": ["python"],
    "django": ["django"],
    "flask": ["flask"],
    "fastapi": ["fastapi"],
    "javascript": ["javascript", " js ", "js,", "js."],
    "react": ["react", "react.js", "reactjs"],
    "vue": ["vue", "vue.js"],
    "node": ["node", "nodejs", "node.js"],
    "css": ["css", "stylesheet"],
    "html": ["html"],
    "postgresql": ["postgres", "postgresql"],
    "mysql": ["mysql"],
    "redis": ["redis"],
    "celery": ["celery"],
    "docker": ["docker"],
    "kubernetes": ["kubernetes", "k8s"],
    "aws": ["aws", "amazon web services"],
    "linux": ["linux", "ubuntu", "debian"],
    "rest": ["rest", "rest api", "restful"],
    "graphql": ["graphql"],
    "scraping": ["scraping", "scraper", "crawler"],
    "beautifulsoup": ["beautifulsoup", "bs4"],
    "devops": ["devops"],
    "flutter": ["flutter", "dart"],
    "android": ["android", "kotlin"],
    "ios": ["ios", "swift"],
}


def extract_skills(text: str) -> list[str]:
    """Return the list of skill slugs found in the text."""
    if not text:
        return []
    haystack = f" {text.lower()} "
    found: list[str] = []
    for slug, keywords in SKILL_KEYWORDS.items():
        if any(kw in haystack for kw in keywords):
            found.append(slug)
    return found
```

**تشریح تک‌تک خطوط:**

<div align='center' dir='rtl'>

| خط | تشریح |
|----|-------|
| <span dir='ltr'>`SKILL_KEYWORDS = {...}`</span> |<span dir='rtl'> • **«نگاشت مهارت ← کلمات کلیدی».** دیکشنری: کلید = slug مهارت، مقدار = لیست کلمات کلیدی. </span>|
| <span dir='ltr'>`"python": ["python"],`</span> |<span dir='rtl'> • «اگه `python` توی متن بود، مهارت `python`». </span>|
| <span dir='ltr'>`"javascript": ["javascript", " js ", "js,", "js."],`</span> |<span dir='rtl'> • «چند تا الگو». ` js ` با فاصله در دو طرف تا وسط جمله پیدا بشه ولی `json` نه. </span>|
| <span dir='ltr'>`"react": ["react", "react.js", "reactjs"],`</span> |<span dir='rtl'> • «همون الگو». </span>|
| <span dir='ltr'>`"postgresql": ["postgres", "postgresql"],`</span> |<span dir='rtl'> • «همون الگو». </span>|
| <span dir='ltr'>`"kubernetes": ["kubernetes", "k8s"],`</span> |<span dir='rtl'> • «همون الگو». `k8s` = «مخفف Kubernetes». </span>|
| <span dir='ltr'>`"aws": ["aws", "amazon web services"],`</span> |<span dir='rtl'> • «همون الگو». </span>|
| <span dir='ltr'>`def extract_skills(text: str) -> list[str]:`</span> |<span dir='rtl'> • «تابع استخراج». </span>|
| <span dir='ltr'>`if not text: return []`</span> |<span dir='rtl'> • «اگه متن خالی بود، خالی برگردون». </span>|
| <span dir='ltr'>`haystack = f" {text.lower()} "`</span> |<span dir='rtl'> • **«متن جستجو».**<br> <span dir='rtl'>• <span dir='ltr'>`text.lower()`</span> = «همه‌ی حروف کوچیک».</span><br> <span dir='rtl'>• <span dir='ltr'>`f" {..} "`</span> = «فاصله در ابتدا و انتها».</span><br> <span dir='rtl'>• **چرا فاصله؟** تا ` js ` وسط جمله پیدا بشه، ولی `js` توی `json` پیدا نشه. **ترفند مرزی.**</span><br> </span>|
| <span dir='ltr'>`found: list[str] = []`</span> |<span dir='rtl'> • «لیست خالی برای نتیجه». </span>|
| <span dir='ltr'>`for slug, keywords in SKILL_KEYWORDS.items():`</span> |<span dir='rtl'> • «حلقه روی همه‌ی مهارت‌ها». <span dir='ltr'>`items()`</span> = «هر (کلید، مقدار)». </span>|
| <span dir='ltr'>`if any(kw in haystack for kw in keywords):`</span> |<span dir='rtl'> • **«اگه هر کدوم از کلمات کلیدی توی متن بود».** <span dir='ltr'>`any()`</span> = «حداقل یکی». </span>|
| <span dir='ltr'>`found.append(slug)`</span> |<span dir='rtl'> • «اضافه کن». </span>|
| <span dir='ltr'>`return found`</span> |<span dir='rtl'> • «لیست پیدا شده‌ها». </span>|

</div>

---

### 🔹 فایل ۲۲: `radar/services/matcher.py`

```python
"""Score a post against a user profile."""

from accounts.models import UserProfile


def score_post_for_user(post, profile: UserProfile) -> tuple[int, dict]:
    """Return (score 0-100, reasons dict) for a (post, profile) pair."""
    user_skills = set(profile.skills.values_list("slug", flat=True))
    if not user_skills:
        return 0, {"matched": [], "missing": [], "reason": "no user skills"}

    post_skills = set(post.skills_required.values_list("slug", flat=True))
    if not post_skills:
        return 0, {"matched": [], "missing": [], "reason": "post has no skills"}

    matched = user_skills & post_skills
    missing = post_skills - user_skills

    coverage = len(matched) / len(post_skills)
    relevance = len(matched) / len(user_skills)

    score = int(round((0.7 * coverage + 0.3 * relevance) * 100))

    return score, {
        "matched": sorted(matched),
        "missing": sorted(missing),
        "coverage": round(coverage, 2),
        "relevance": round(relevance, 2),
    }
```

**تشریح تک‌تک خطوط:**

<div align='center' dir='rtl'>

| خط | تشریح |
|----|-------|
| <span dir='ltr'>`from accounts.models import UserProfile`</span> |<span dir='rtl'> • «مدل `UserProfile`». برای type hint. </span>|
| <span dir='ltr'>`def score_post_for_user(post, profile: UserProfile) -> tuple[int, dict]:`</span> |<span dir='rtl'> • «امتیازدهی». <span dir='ltr'>`-> tuple[int, dict]`</span> = «خروجی: تاپل (عدد، دیکشنری)». </span>|
| <span dir='ltr'>`user_skills = set(profile.skills.values_list("slug", flat=True))`</span> |<span dir='rtl'> <span dir='rtl'>• **«مهارت‌های کاربر به Set».**</span><br> <span dir='rtl'>• <span dir='ltr'>`values_list("slug", flat=True)`</span> = «فقط ستون slug، به‌صورت لیست ساده».</span><br> <span dir='rtl'>• <span dir='ltr'>`set()`</span> = «به Set تبدیل کن» (بدون تکرار).</span><br> </span>|
| <span dir='ltr'>`if not user_skills: return 0, {...}`</span> |<span dir='rtl'> • «اگه کاربر مهارت نداره، امتیاز ۰». `reason` = «دلیل». </span>|
| <span dir='ltr'>`post_skills = set(post.skills_required.values_list("slug", flat=True))`</span> |<span dir='rtl'> • «مهارت‌های پست به Set». </span>|
| <span dir='ltr'>`if not post_skills: return 0, {...}`</span> |<span dir='rtl'> • «اگه پست مهارت نداره، ۰». </span>|
| <span dir='ltr'>`matched = user_skills & post_skills`</span> |<span dir='rtl'> • **«`&` = اشتراک Set».** مهارت‌هایی که **هم** کاربر داره **هم** پست می‌خواد. </span>|
| <span dir='ltr'>`missing = post_skills - user_skills`</span> |<span dir='rtl'> • **«`-` = تفاضل Set».** مهارت‌هایی که پست می‌خواد ولی کاربر نداره. </span>|
| <span dir='ltr'>`coverage = len(matched) / len(post_skills)`</span> |<span dir='rtl'> • **«پوشش».** «چقدر از نیاز پست رو پوشش می‌دهی؟» ۰ تا ۱. </span>|
| <span dir='ltr'>`relevance = len(matched) / len(user_skills)`</span> |<span dir='rtl'> • **«ارتباط».** «چقدر از مهارت‌های تو استفاده می‌شه؟» ۰ تا ۱. </span>|
| <span dir='ltr'>`score = int(round((0.7 * coverage + 0.3 * relevance) * 100))`</span> |<span dir='rtl'> • **«امتیاز نهایی».** ۷۰٪ وزن به <span dir='ltr'>coverage</span>، ۳۰٪ به relevance. <span dir='ltr'>`round()`</span> = «گِرد کن». <span dir='ltr'>`int()`</span> = «به عدد صحیح». </span>|
| <span dir='ltr'>`return score, {...}`</span> |<span dir='rtl'> • «برگردون». </span>|
| <span dir='ltr'>`"matched": sorted(matched)`</span> |<span dir='rtl'> • «مهارت‌های مشترک، مرتب‌شده». <span dir='ltr'>`sorted()`</span> = «مرتب کن». </span>|
| <span dir='ltr'>`"missing": sorted(missing)`</span> |<span dir='rtl'> • «مهارت‌های از دست رفته، مرتب‌شده». </span>|
| <span dir='ltr'>`"coverage": round(coverage, 2)`</span> |<span dir='rtl'> • «پوشش با ۲ رقم اعشار». </span>|
| <span dir='ltr'>`"relevance": round(relevance, 2)`</span> |<span dir='rtl'> • «ارتباط با ۲ رقم اعشار». </span>|

</div>

**چرا وزن ۷۰/۳۰؟** چون coverage مهم‌تره. اگه کاربر همه‌ی نیاز پست رو داره، حتی اگه مهارت‌های دیگه‌ی کاربر استفاده نشه، پست باز هم **مرتبطه**.

---

### 🔹 فایل ۲۳: `radar/tasks.py`

```python
"""Celery tasks for the Freelance Radar pipeline."""

import logging
import uuid

from celery import chord, shared_task
from django.utils import timezone

from accounts.models import Skill, UserProfile
from .models import Match, RawPost, Source
from .scrapers.registry import get_scraper
from .services import dedup, lock, progress, rate_limit
from .services.matcher import score_post_for_user
from .services.skill_extractor import extract_skills

logger = logging.getLogger(__name__)


@shared_task(
    bind=True,
    autoretry_for=(Exception,),
    max_retries=3,
    retry_backoff=True,
    acks_late=True,
)
def scrape_source(self, source_id: int, run_id: str | None = None) -> dict:
    """Scrape a single Source. Returns a result dict for the chord callback."""
    source = Source.objects.get(pk=source_id)

    if not lock.acquire(source.slug):
        return {"source_id": source_id, "new_posts": 0, "status": "locked"}

    try:
        if not rate_limit.allow_request(source.slug):
            return {"source_id": source_id, "new_posts": 0, "status": "rate_limited"}

        scraper = get_scraper(source)
        scraped = scraper.fetch()

        new_posts = []
        for sp in scraped:
            post, created = RawPost.objects.get_or_create(
                source=source,
                external_id=sp.external_id,
                defaults={
                    "title": sp.title,
                    "description": sp.description,
                    "url": sp.url,
                    "budget": sp.budget,
                    "posted_at": sp.posted_at,
                    "raw_json": sp.raw or {},
                },
            )
            if created:
                dedup.mark_seen(source.slug, sp.external_id)
                new_posts.append(post)

        source.last_scraped_at = timezone.now()
        source.save(update_fields=["last_scraped_at"])

        for post in new_posts:
            process_raw_post.delay(post.id)

        if run_id:
            progress.increment(run_id, "done")

        return {
            "source_id": source_id,
            "source_slug": source.slug,
            "new_posts": len(new_posts),
            "status": "ok",
        }
    except Exception:
        if run_id:
            progress.increment(run_id, "failed")
        raise
    finally:
        lock.release(source.slug)


@shared_task(bind=True)
def scrape_all_sources(self) -> str:
    """Fan-out: scrape every active source in parallel, then finalize via chord."""
    sources = list(Source.objects.filter(is_active=True))
    if not sources:
        return "No active sources."

    run_id = str(uuid.uuid4())
    progress.start(run_id, len(sources))

    header = [scrape_source.s(src.id, run_id) for src in sources]
    chord(header)(finalize_scrape_run.s(run_id))

    return f"Dispatched {len(sources)} scraping tasks (run_id={run_id})"


@shared_task
def finalize_scrape_run(results: list, run_id: str) -> str:
    """Chord callback: runs after every scrape_source completes."""
    progress.finish(run_id, "finished")
    total_new = sum((r or {}).get("new_posts", 0) for r in results)
    errors = sum(1 for r in results if not isinstance(r, dict))
    logger.info(
        "Scrape run %s finished: %s new posts, %s errors", run_id, total_new, errors
    )
    return f"Run {run_id} finished: {total_new} new posts, {errors} errors"


@shared_task(bind=True, acks_late=True)
def process_raw_post(self, post_id: int) -> str:
    """Extract skills from the post text and mark it as processed."""
    try:
        post = RawPost.objects.get(pk=post_id)
    except RawPost.DoesNotExist:
        logger.warning(
            "process_raw_post: post %s no longer exists; skipping.", post_id
        )
        return f"Post {post_id} not found"

    text = f"{post.title}\n{post.description}"
    skill_slugs = extract_skills(text)
    skill_objs = list(Skill.objects.filter(slug__in=skill_slugs))
    post.skills_required.set(skill_objs)

    post.status = RawPost.Status.PROCESSED
    post.save(update_fields=["status"])

    match_post_for_all_users.delay(post_id)
    return f"Processed post {post_id} with {len(skill_objs)} skills"


@shared_task(bind=True)
def match_post_for_all_users(self, post_id: int) -> str:
    """Score a post against every UserProfile and store Match rows."""
    try:
        post = RawPost.objects.get(pk=post_id)
    except RawPost.DoesNotExist:
        logger.warning(
            "match_post_for_all_users: post %s no longer exists; skipping.", post_id
        )
        return f"Post {post_id} not found"

    profiles = UserProfile.objects.select_related("user").prefetch_related("skills")

    new_matches = 0
    for profile in profiles:
        score, reasons = score_post_for_user(post, profile)
        if score < profile.min_score:
            continue
        _, created = Match.objects.update_or_create(
            user=profile.user,
            post=post,
            defaults={"score": score, "reasons": reasons},
        )
        if created:
            new_matches += 1

    return f"Post {post_id} matched {new_matches} new user(s)"


def push_failure_to_dlq(task_name: str, task_id: str, exc: Exception) -> None:
    """Append a failed-task descriptor to a Redis list (Dead-Letter Queue)."""
    from .services.redis_client import get_redis

    try:
        client = get_redis()
        client.lpush(
            "radar:dlq",
            f"{task_name}|{task_id}|{type(exc).__name__}: {exc}",
        )
        client.ltrim("radar:dlq", 0, 499)
    except Exception:
        logger.exception("Failed to push to DLQ")
```

**تشریح تک‌تک خطوط:**

<div align='center' dir='rtl'>

| خط | تشریح |
|----|-------|
| <span dir='ltr'>`import logging`</span> |<span dir='rtl'> • «ابزار لاگ». </span>|
| <span dir='ltr'>`import uuid`</span> |<span dir='rtl'> • «ابزار UUID». </span>|
| <span dir='ltr'>`from celery import chord, shared_task`</span> |<span dir='rtl'> <span dir='rtl'>• `chord` = «ترکیب group + callback».</span><br> <span dir='rtl'>• `shared_task` = «دکوراتور تسک».</span><br> </span>|
| <span dir='ltr'>`from django.utils import timezone`</span> |<span dir='rtl'> • <span dir='ltr'>`timezone.now()`</span> = «زمان الان با timezone». </span>|
| <span dir='ltr'>`from accounts.models import Skill, UserProfile`</span> |<span dir='rtl'> • «مدل‌های accounts». </span>|
| <span dir='ltr'>`from .models import Match, RawPost, Source`</span> |<span dir='rtl'> • «مدل‌های radar». </span>|
| <span dir='ltr'>`from .scrapers.registry import get_scraper`</span> |<span dir='rtl'> • «تابع کارخانه‌ی اسکرپر». </span>|
| <span dir='ltr'>`from .services import dedup, lock, progress, rate_limit`</span> |<span dir='rtl'> • «چهار سرویس». </span>|
| <span dir='ltr'>`from .services.matcher import score_post_for_user`</span> |<span dir='rtl'> • «تابع امتیازدهی». </span>|
| <span dir='ltr'>`from .services.skill_extractor import extract_skills`</span> |<span dir='rtl'> • «تابع استخراج مهارت». </span>|
| <span dir='ltr'>`logger = logging.getLogger(__name__)`</span> |<span dir='rtl'> • «لاگر». </span>|
| <span dir='ltr'>`@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3, retry_backoff=True, acks_late=True)`</span> |<span dir='rtl'> <span dir='rtl'>• **«دکوراتور تسک».**</span><br> <span dir='rtl'>• `bind=True` = «اولین پارامتر تابع `self` باشه».</span><br> <span dir='rtl'>• <span dir='ltr'>`autoretry_for=(Exception,)`</span> = «اگه هر خطایی شد، خودکار retry».</span><br> <span dir='rtl'>• `max_retries=3` = «حداکثر ۳ بار».</span><br> <span dir='rtl'>• `retry_backoff=True` = «بین تلاش‌ها فاصله بذار».</span><br> <span dir='rtl'>• `acks_late=True` = «تأیید بعد از اجرا».</span><br> </span>|
| <span dir='ltr'>`def scrape_source(self, source_id: int, run_id: str \| None = None) -> dict:`</span> |<span dir='rtl'> • «تسک اسکرپ یه منبع». `run_id: str \| None = None` = «اختیاری». </span>|
| <span dir='ltr'>`source = Source.objects.get(pk=source_id)`</span> |<span dir='rtl'> • «منبع رو بگیر». <span dir='ltr'>`pk`</span> = «primary key» (کلید اصلی). </span>|
| <span dir='ltr'>`if not lock.acquire(source.slug): return {...}`</span> |<span dir='rtl'> • **«اگه قفل گرفته شده، برگرد».** <span dir='ltr'>`status: 'locked'`</span>. </span>|
| <span dir='ltr'>`try: ... finally: lock.release(source.slug)`</span> |<span dir='rtl'> • **«قفل رو حتماً آزاد کن».** حتی اگه exception بود. </span>|
| <span dir='ltr'>`if not rate_limit.allow_request(source.slug): return {...}`</span> |<span dir='rtl'> • «اگه rate limit خورد، برگرد». <span dir='ltr'>`status: 'rate_limited'`</span>. </span>|
| <span dir='ltr'>`scraper = get_scraper(source)`</span> |<span dir='rtl'> • «اسکرپر درست رو بگیر». </span>|
| <span dir='ltr'>`scraped = scraper.fetch()`</span> |<span dir='rtl'> • **«اسکرپ کن».** این خط می‌تونه exception بندازه (اگه شبکه قطع باشه). `autoretry` می‌گیره‌ش. </span>|
| <span dir='ltr'>`new_posts = []`</span> |<span dir='rtl'> • «لیست پست‌های جدید». </span>|
| <span dir='ltr'>`for sp in scraped:`</span> |<span dir='rtl'> • «حلقه روی هر پست اسکرپ‌شده». </span>|
| <span dir='ltr'>`post, created = RawPost.objects.get_or_create(...)`</span> |<span dir='rtl'> <span dir='rtl'>• **«`get_or_create`» = «اگه بود بگیر، نبود بساز».**</span><br> <span dir='rtl'>• `source=source` = «کلید».</span><br> <span dir='rtl'>• `external_id=sp.external_id` = «کلید دوم».</span><br> <span dir='rtl'>• `defaults` = «اگه ساخت، این مقادیر رو بذار».</span><br> <span dir='rtl'>• **این تضمین Idempotency‌ه.**</span><br> </span>|
| <span dir='ltr'>`if created: dedup.mark_seen(...); new_posts.append(post)`</span> |<span dir='rtl'> • «اگه تازه ساخته شد، توی Redis ثبت کن و به لیست اضافه کن». </span>|
| <span dir='ltr'>`source.last_scraped_at = timezone.now()`</span> |<span dir='rtl'> • «زمان آخرین اسکرپ». </span>|
| <span dir='ltr'>`source.save(update_fields=["last_scraped_at"])`</span> |<span dir='rtl'> • «ذخیره. فقط فیلد `last_scraped_at`». <span dir='ltr'>`update_fields`</span> = «فقط این فیلدها». **بهینه‌تر.** </span>|
| <span dir='ltr'>`for post in new_posts: process_raw_post.delay(post.id)`</span> |<span dir='rtl'> • **«Fan-out».** برای هر پست جدید، یه تسک پردازش بفرست. </span>|
| <span dir='ltr'>`if run_id: progress.increment(run_id, "done")`</span> |<span dir='rtl'> • «اگه `run_id` داشت، شمارنده‌ی `done` رو زیاد کن». </span>|
| <span dir='ltr'>`return {"source_id": ..., "status": "ok"}`</span> |<span dir='rtl'> • «خروجی برای chord». </span>|
| <span dir='ltr'>`except Exception: progress.increment(run_id, "failed"); raise`</span> |<span dir='rtl'> • «اگه خطا، شمارنده‌ی `failed` رو زیاد کن و باز raise کن». `raise` = «بذار autoretry بگیره‌ش». </span>|
| <span dir='ltr'>`finally: lock.release(source.slug)`</span> |<span dir='rtl'> • «همیشه قفل رو آزاد کن». </span>|
| <span dir='ltr'>`@shared_task(bind=True)`</span> |<span dir='rtl'> • «دکوراتور». <span dir='ltr'>`bind=True`</span> = «`self` برای دسترسی به `request`». </span>|
| <span dir='ltr'>`def scrape_all_sources(self) -> str:`</span> |<span dir='rtl'> • «تسک اصلی». </span>|
| <span dir='ltr'>`sources = list(Source.objects.filter(is_active=True))`</span> |<span dir='rtl'> • «همه‌ی منابع فعال». <span dir='ltr'>`list()`</span> = «به لیست تبدیل کن». </span>|
| <span dir='ltr'>`if not sources: return "No active sources."`</span> |<span dir='rtl'> • «اگه هیچی نیست، برگرد». </span>|
| <span dir='ltr'>`run_id = str(uuid.uuid4())`</span> |<span dir='rtl'> • **«شناسه‌ی این اجرا».** <span dir='ltr'>`uuid.uuid4()`</span> = «UUID تصادفی». <span dir='ltr'>`str()`</span> = «به رشته تبدیل کن». </span>|
| <span dir='ltr'>`progress.start(run_id, len(sources))`</span> |<span dir='rtl'> • «پیشرفت رو شروع کن». </span>|
| <span dir='ltr'>`header = [scrape_source.s(src.id, run_id) for src in sources]`</span> |<span dir='rtl'> • **«<span dir='ltr'>`.s`</span> = signature».** یه تسک **بدون اجرا** می‌سازه. `header` = «صف تسک‌ها». <span dir='ltr'>`[... for ...]`</span> = «list comprehension». </span>|
| <span dir='ltr'>`chord(header)(finalize_scrape_run.s(run_id))`</span> |<span dir='rtl'> • **«`chord` = «همه‌ی تسک‌های header، بعد callback».** <span dir='ltr'>`finalize_scrape_run`</span> بعد از تموم شدن همه‌ی `scrape_source`ها اجرا می‌شه. **`results`** = لیست خروجی همه‌ی `scrape_source`ها. </span>|
| <span dir='ltr'>`return f"Dispatched ..."`</span> |<span dir='rtl'> • «پیام». </span>|
| <span dir='ltr'>`@shared_task def finalize_scrape_run(results, run_id):`</span> |<span dir='rtl'> • «callback chord». <span dir='ltr'>`results`</span> = «لیست خروجی همه‌ی `scrape_source`ها». </span>|
| <span dir='ltr'>`progress.finish(run_id, "finished")`</span> |<span dir='rtl'> • «پایان». </span>|
| <span dir='ltr'>`total_new = sum((r or {}).get("new_posts", 0) for r in results)`</span> |<span dir='rtl'> • **«جمع کل پست‌های جدید».** <span dir='ltr'>`(r or {})`</span> = «اگه None بود، دیکشنری خالی». <span dir='ltr'>`sum(...)`</span> = «جمع». </span>|
| <span dir='ltr'>`errors = sum(1 for r in results if not isinstance(r, dict))`</span> |<span dir='rtl'> • **«تعداد خطاها».** <span dir='ltr'>`isinstance(r, dict)`</span> = «آیا دیکشنریه؟». اگه نبود، یعنی اون تسک fail کرده. </span>|
| <span dir='ltr'>`logger.info(...)`</span> |<span dir='rtl'> • «لاگ info». </span>|
| <span dir='ltr'>`return f"Run {run_id} finished: ..."`</span> |<span dir='rtl'> • «پیام خلاصه». </span>|
| <span dir='ltr'>`@shared_task(bind=True, acks_late=True)`</span> |<span dir='rtl'> • «دکوراتور پردازش». </span>|
| <span dir='ltr'>`def process_raw_post(self, post_id: int) -> str:`</span> |<span dir='rtl'> • «تسک پردازش». </span>|
| <span dir='ltr'>`try: post = RawPost.objects.get(pk=post_id)`</span> |<span dir='rtl'> • «پست رو بگیر». </span>|
| <span dir='ltr'>`except RawPost.DoesNotExist: return ...`</span> |<span dir='rtl'> • **«اگه پست وجود نداره، warning بده و برگرد».** چرا؟ چون تسک‌های صف‌شده ممکنه بعد از حذف پست اجرا بشن. </span>|
| <span dir='ltr'>`text = f"{post.title}\n{post.description}"`</span> |<span dir='rtl'> • «متن برای استخراج». <span dir='ltr'>`\n`</span> = «خط جدید». </span>|
| <span dir='ltr'>`skill_slugs = extract_skills(text)`</span> |<span dir='rtl'> • «مهارت‌ها رو استخراج کن». </span>|
| <span dir='ltr'>`skill_objs = list(Skill.objects.filter(slug__in=skill_slugs))`</span> |<span dir='rtl'> • «از DB بگیر». <span dir='ltr'>`slug__in`</span> = «اگه slug توی این لیست بود». </span>|
| <span dir='ltr'>`post.skills_required.set(skill_objs)`</span> |<span dir='rtl'> • **«تنظیم ManyToMany».** <span dir='ltr'>`.set()`</span> = «جایگزین کن». </span>|
| <span dir='ltr'>`post.status = RawPost.Status.PROCESSED`</span> |<span dir='rtl'> • «وضعیت: پردازش‌شده». </span>|
| <span dir='ltr'>`post.save(update_fields=["status"])`</span> |<span dir='rtl'> • «ذخیره. فقط فیلد status». </span>|
| <span dir='ltr'>`match_post_for_all_users.delay(post_id)`</span> |<span dir='rtl'> • «Fan-out بعدی». </span>|
| <span dir='ltr'>`@shared_task def match_post_for_all_users(self, post_id):`</span> |<span dir='rtl'> • «تسک تطبیق». </span>|
| <span dir='ltr'>`try: post = RawPost.objects.get(pk=post_id)`</span> |<span dir='rtl'> • «پست رو بگیر». </span>|
| <span dir='ltr'>`except RawPost.DoesNotExist: return ...`</span> |<span dir='rtl'> • «اگه نبود، برگرد». </span>|
| <span dir='ltr'>`profiles = UserProfile.objects.select_related("user").prefetch_related("skills")`</span> |<span dir='rtl'> • **«بهینه‌سازی کوئری».** <span dir='ltr'>`select_related`</span> = «JOIN برای FK». <span dir='ltr'>`prefetch_related`</span> = «کوئری جدا برای M2M». **بدون این، N+1 query می‌شه.** </span>|
| <span dir='ltr'>`new_matches = 0`</span> |<span dir='rtl'> • «شمارنده». </span>|
| <span dir='ltr'>`for profile in profiles:`</span> |<span dir='rtl'> • «حلقه». </span>|
| <span dir='ltr'>`score, reasons = score_post_for_user(post, profile)`</span> |<span dir='rtl'> • «امتیاز بده». </span>|
| <span dir='ltr'>`if score < profile.min_score: continue`</span> |<span dir='rtl'> • «اگه زیر حداقل، skip». <span dir='ltr'>`continue`</span> = «برو بعدی». </span>|
| <span dir='ltr'>`_, created = Match.objects.update_or_create(...)`</span> |<span dir='rtl'> • **«اگه بود آپدیت، نبود بساز».** `defaults` = «مقادیر». </span>|
| <span dir='ltr'>`if created: new_matches += 1`</span> |<span dir='rtl'> • «اگه تازه ساخته شد، بشمار». </span>|
| <span dir='ltr'>`def push_failure_to_dlq(task_name, task_id, exc):`</span> |<span dir='rtl'> • «تابع DLQ». </span>|
| <span dir='ltr'>`from .services.redis_client import get_redis`</span> |<span dir='rtl'> • «import داخل تابع» — برای جلوگیری از circular import. </span>|
| <span dir='ltr'>`client = get_redis()`</span> |<span dir='rtl'> • «اتصال». </span>|
| <span dir='ltr'>`client.lpush("radar:dlq", f"{task_name}\|{task_id}\|{...}")`</span> |<span dir='rtl'> • **«`LPUSH` = اضافه به ابتدای لیست».** `dlq` = «صف نامه‌های مرده». `\|` = «جداکننده». </span>|
| <span dir='ltr'>`client.ltrim("radar:dlq", 0, 499)`</span> |<span dir='rtl'> • **«فقط ۵۰۰ تای آخر».** `LTRIM` = «برش». جلوگیری از پر شدن Redis. </span>|
| <span dir='ltr'>`except Exception: logger.exception(...)`</span> |<span dir='rtl'> • «اگه خطا، لاگ کن». `logger.exception` = «لاگ + traceback». </span>|

</div>

<div align='right' dir='rtl'>

> 🔍 **مرور مفهوم: Chord**
>
> <span dir='rtl'><span dir='ltr'>**Chord**</span> = «<span dir='ltr'>`group`</span> + <span dir='ltr'>callback</span>».</span><br>
>
> **مثال روزمره:** هم‌زمان ۳ تا ماشین لباس‌شویی رو روشن کن، وقتی همه تموم شد، خشک کن.

> 🔍 **مرور مفهوم: <span dir='ltr'>`.s()`</span> = signature**
>
> <span dir='rtl'>**<span dir='ltr'>`.s()`</span>** = «ساخت امضا» = «ساخت تسک **بدون** اجرا».</span><br>
>
> <span dir='rtl'>**<span dir='ltr'>`.delay()`</span>** = «هم بساز، هم به صف بفرست».</span><br>
> <span dir='rtl'>**<span dir='ltr'>`.s()`</span>** = «فقط بساز» (برای Canvas).</span><br>

> 🔍 **مرور مفهوم: `select_related` و `prefetch_related`**
>
> **مشکل N+1:** اگه ۱۰۰ پروفایل داشته باشی و برای هرکدوم `profile.user` رو بخونی، **۱۰۱ کوئری** به DB می‌زنی.
>
> **راه‌حل:** `select_related` برای FK، <span dir='ltr'>`prefetch_related`</span> برای <span dir='ltr'>M2M</span>. **۱-۲ کوئری به‌جای ۱۰۱.**

</div>

---

### 🔹 فایل ۲۴: `radar/apps.py` و `radar/signals.py`

```python
# radar/apps.py
from django.apps import AppConfig


class RadarConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "radar"

    def ready(self):
        from . import signals
```

```python
# radar/signals.py
"""Celery signal handlers."""

from celery.signals import task_failure

from .tasks import push_failure_to_dlq


@task_failure.connect
def on_task_failure(sender=None, task_id=None, exception=None, **kwargs):
    """Mirror every failed Celery task into a Redis Dead-Letter Queue."""
    if sender is None or exception is None:
        return
    push_failure_to_dlq(sender.name, task_id or "", exception)
```

**تشریح تک‌تک خطوط:**

<div align='center' dir='rtl'>

| خط | تشریح |
|----|-------|
| <span dir='ltr'>`from django.apps import AppConfig`</span> |<span dir='rtl'> • «کلاس تنظیمات اپ». </span>|
| <span dir='ltr'>`class RadarConfig(AppConfig):`</span> |<span dir='rtl'> • «کلاس تنظیمات اپ `radar`». </span>|
| <span dir='ltr'>`default_auto_field = "django.db.models.BigAutoField"`</span> |<span dir='rtl'> • «نوع پیش‌فرض کلید اصلی». `BigAutoField` = «عدد صحیح بزرگ، خودکار». </span>|
| <span dir='ltr'>`name = "radar"`</span> |<span dir='rtl'> • «اسم اپ». باید با اسم پوشه یکی باشه. </span>|
| <span dir='ltr'>`def ready(self):`</span> |<span dir='rtl'> • **«وقتی Django آماده شد، این تابع صدا زده می‌شه».** `ready` = «آماده». </span>|
| <span dir='ltr'>`from . import signals`</span> |<span dir='rtl'> • **«سیگنال‌ها رو import کن».** این خط <span dir='ltr'>`@task_failure.connect`</span> رو اجرا می‌کنه. </span>|
| <span dir='ltr'>`from celery.signals import task_failure`</span> |<span dir='rtl'> • **«سیگنال `task_failure`».** هر بار تسکی fail شد، این سیگنال ارسال می‌شه. </span>|
| <span dir='ltr'>`from .tasks import push_failure_to_dlq`</span> |<span dir='rtl'> • «تابع DLQ». </span>|
| <span dir='ltr'>`@task_failure.connect`</span> |<span dir='rtl'> • **«به سیگنال `task_failure` وصل شو».** هر بار تسکی fail شد، این تابع صدا زده می‌شه. </span>|
| <span dir='ltr'>`def on_task_failure(sender=None, task_id=None, exception=None, **kwargs):`</span> |<span dir='rtl'> • «پارامترهای سیگنال». `sender` = «تسک». `task_id` = «شناسه». `exception` = «خطا». <span dir='ltr'>`**kwargs`</span> = «بقیه‌ی پارامترها». </span>|
| <span dir='ltr'>`if sender is None or exception is None: return`</span> |<span dir='rtl'> • «اگه اطلاعات کافی نبود، برگرد». **محافظت.** </span>|
| <span dir='ltr'>`push_failure_to_dlq(sender.name, task_id or "", exception)`</span> |<span dir='rtl'> • «برو به DLQ». <span dir='ltr'>`task_id or ""`</span> = «اگه None بود، رشته خالی». </span>|

</div>

---

### 🔹 فایل ۲۵: `radar/views.py`

```python
"""User-facing views: dashboard and post redirect."""

from django.contrib.auth.decorators import login_required
from django.http import HttpResponseBadRequest, HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_GET

from .models import Match, RawPost


@login_required
@require_GET
def dashboard(request):
    """List posts matched to the current user."""
    matches = (
        Match.objects.filter(user=request.user)
        .select_related("post", "post__source")
        .prefetch_related("post__skills_required")
        .order_by("-score", "-created_at")[:50]
    )
    return render(request, "radar/dashboard.html", {"matches": matches})


@login_required
@require_GET
def go(request, post_id: int):
    """Redirect to the original post URL on the source site."""
    post = get_object_or_404(RawPost, pk=post_id)
    if not post.url:
        return HttpResponseBadRequest("Post has no URL.")
    return HttpResponseRedirect(post.url)
```

**تشریح تک‌تک خطوط:**

<div align='center' dir='rtl'>

| خط | تشریح |
|----|-------|
| <span dir='ltr'>`from django.contrib.auth.decorators import login_required`</span> |<span dir='rtl'> • «دکوراتور <span dir='ltr'>`@login_required`</span>». </span>|
| <span dir='ltr'>`from django.http import HttpResponseBadRequest, HttpResponseRedirect`</span> |<span dir='rtl'> <span dir='rtl'>• `HttpResponseBadRequest` = «پاسخ 400».</span><br> <span dir='rtl'>• `HttpResponseRedirect` = «پاسخ redirect».</span><br> </span>|
| <span dir='ltr'>`from django.shortcuts import get_object_or_404, render`</span> |<span dir='rtl'> <span dir='rtl'>• `get_object_or_404` = «گرفتن یا 404».</span><br> <span dir='rtl'>• `render` = «نمایش قالب».</span><br> </span>|
| <span dir='ltr'>`from django.views.decorators.http import require_GET`</span> |<span dir='rtl'> • «دکوراتور <span dir='ltr'>`@require_GET`</span>». </span>|
| <span dir='ltr'>`from .models import Match, RawPost`</span> |<span dir='rtl'> • «دو مدل». </span>|
| <span dir='ltr'>`@login_required`</span> |<span dir='rtl'> • **«فقط کاربر لاگین‌کرده».** اگه نبود، redirect به <span dir='ltr'>`/accounts/login/`</span>. </span>|
| <span dir='ltr'>`@require_GET`</span> |<span dir='rtl'> • «فقط <span dir='ltr'>GET</span>». <span dir='ltr'>POST</span> ← <span dir='ltr'>405</span>. </span>|
| <span dir='ltr'>`def dashboard(request):`</span> |<span dir='rtl'> • «ویو داشبورد». </span>|
| <span dir='ltr'>`Match.objects.filter(user=request.user)`</span> |<span dir='rtl'> • «فقط match‌های این کاربر». `request.user` = «کاربر لاگین‌کرده». </span>|
| <span dir='ltr'>`.select_related("post", "post__source")`</span> |<span dir='rtl'> • **«JOIN برای FKها».** فقط یه کوئری به‌جای N+1. </span>|
| <span dir='ltr'>`.prefetch_related("post__skills_required")`</span> |<span dir='rtl'> • «کوئری جدا برای M2M». </span>|
| <span dir='ltr'>`.order_by("-score", "-created_at")[:50]`</span> |<span dir='rtl'> • «مرتب‌سازی: بالاترین امتیاز، جدیدترین». <span dir='ltr'>`[:50]`</span> = «فقط ۵۰ تای اول». </span>|
| <span dir='ltr'>`return render(request, "radar/dashboard.html", {"matches": matches})`</span> |<span dir='rtl'> • «نمایش قالب با context». </span>|
| <span dir='ltr'>`@login_required @require_GET def go(request, post_id):`</span> |<span dir='rtl'> • «ویو redirect». </span>|
| <span dir='ltr'>`post = get_object_or_404(RawPost, pk=post_id)`</span> |<span dir='rtl'> • «گرفتن یا 404». </span>|
| <span dir='ltr'>`if not post.url: return HttpResponseBadRequest(...)`</span> |<span dir='rtl'> • «اگه URL نداشت، 400». </span>|
| <span dir='ltr'>`return HttpResponseRedirect(post.url)`</span> |<span dir='rtl'> • **«redirect به URL اصلی».** کاربر می‌ره به سایت منبع. </span>|

</div>

---

### 🔹 فایل ۲۶: `radar/urls.py`

```python
from django.urls import path

from . import views

app_name = "radar"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("go/<int:post_id>/", views.go, name="go"),
]
```

**تشریح تک‌تک خطوط:**

<div align='center' dir='rtl'>

| خط | تشریح |
|----|-------|
| <span dir='ltr'>`from django.urls import path`</span> |<span dir='rtl'> • «تابع `path`». </span>|
| <span dir='ltr'>`from . import views`</span> |<span dir='rtl'> • «ویوها». </span>|
| <span dir='ltr'>`app_name = "radar"`</span> |<span dir='rtl'> • **«namespace».** برای <span dir='ltr'>`{% url 'radar:dashboard' %}`</span>. </span>|
| <span dir='ltr'>`path("", views.dashboard, name="dashboard")`</span> |<span dir='rtl'> • «<span dir='ltr'>`/`</span> ← ویو داشبورد». </span>|
| <span dir='ltr'>`path("go/<int:post_id>/", views.go, name="go")`</span> |<span dir='rtl'> • «<span dir='ltr'>`/go/<id>/`</span> ← ویو redirect». <span dir='ltr'>`<int:post_id>`</span> = «پارامتر عدد صحیح». </span>|

</div>

---

### 🔹 فایل ۲۷: `radar/templates/radar/base.html`

```html
{% load static %}
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{% block title %}Freelance Radar{% endblock %}</title>
  <link rel="stylesheet" href="{% static 'radar/css/radar.css' %}">
</head>
<body>
  <header class="topbar">
    <a href="{% url 'radar:dashboard' %}" class="brand">Freelance Radar</a>
    <nav>
      {% if user.is_authenticated %}
        <span class="muted">Hi, {{ user.username }}</span>
        <form method="post" action="{% url 'logout' %}" class="inline-form">
          {% csrf_token %}
          <button type="submit" class="link-btn">Log out</button>
        </form>
      {% else %}
        <a href="{% url 'login' %}">Log in</a>
      {% endif %}
    </nav>
  </header>

  <main class="container">
    {% block content %}{% endblock %}
  </main>

  <footer class="footer">
    <small>Lesson 18 demo. Respect robots.txt and source APIs.</small>
  </footer>
</body>
</html>
```

**تشریح تک‌تک خطوط:**

<div align='center' dir='rtl'>

| خط | تشریح |
|----|-------|
| <span dir='ltr'>`{% load static %}`</span> |<span dir='rtl'> • «کتابخونه‌ی static». برای <span dir='ltr'>`{% static %}`</span>. </span>|
| <span dir='ltr'>`<!doctype html>`</span> |<span dir='rtl'> • «به مرورگر بگو HTML5 است». </span>|
| <span dir='ltr'>`<html lang="en">`</span> |<span dir='rtl'> • «ریشه سند، زبان انگلیسی». </span>|
| <span dir='ltr'>`<head>...</head>`</span> |<span dir='rtl'> • «بخش سر». </span>|
| <span dir='ltr'>`<meta charset="utf-8">`</span> |<span dir='rtl'> • «کدگذاری UTF-8» (پشتیبانی از فارسی). </span>|
| <span dir='ltr'>`<meta name="viewport" ...>`</span> |<span dir='rtl'> • «تنظیمات نمایش موبایل». </span>|
| <span dir='ltr'>`<title>{% block title %}...{% endblock %}</title>`</span> |<span dir='rtl'> • «عنوان صفحه». <span dir='ltr'>`block`</span> = «قابل جایگزینی». </span>|
| <span dir='ltr'>`<link rel="stylesheet" href="{% static 'radar/css/radar.css' %}">`</span> |<span dir='rtl'> • «CSS رو لینک کن». <span dir='ltr'>`{% static '...' %}`</span> = «به Django بگو این فایل رو توی پوشه‌ی static هر اپ بگرد». </span>|
| <span dir='ltr'>`<body>`</span> |<span dir='rtl'> • «بخش بدنه». </span>|
| <span dir='ltr'>`<header class="topbar">`</span> |<span dir='rtl'> • «هدر». </span>|
| <span dir='ltr'>`<a href="{% url 'radar:dashboard' %}" class="brand">Freelance Radar</a>`</span> |<span dir='rtl'> • «لینک به داشبورد». <span dir='ltr'>`{% url 'radar:dashboard' %}`</span> = «URL معکوس». </span>|
| <span dir='ltr'>`<nav>`</span> |<span dir='rtl'> • «بخش ناوبری». </span>|
| <span dir='ltr'>`{% if user.is_authenticated %}`</span> |<span dir='rtl'> • «اگه کاربر لاگین کرده». </span>|
| <span dir='ltr'>`<span class="muted">Hi, {{ user.username }}</span>`</span> |<span dir='rtl'> • «سلام به کاربر». <span dir='ltr'>`{{ user.username }}`</span> = «یوزرنیم». </span>|
| <span dir='ltr'>`<form method="post" action="{% url 'logout' %}">`</span> |<span dir='rtl'> • **«فرم POST برای logout».** <span  dir='ltr'>Django 5+</span> فقط POST قبول می‌کنه. <span  dir='ltr'>`{% url 'logout' %}`</span> = «URL آماده‌ی <span  dir='ltr'>`django.contrib.auth.urls`</span>». </span>|
| <span dir='ltr'>`{% csrf_token %}`</span> |<span dir='rtl'> • «توکن CSRF». </span>|
| <span dir='ltr'>`<button type="submit" class="link-btn">Log out</button>`</span> |<span dir='rtl'> • «دکمه». </span>|
| <span dir='ltr'>`{% else %}<a href="{% url 'login' %}">Log in</a>{% endif %}`</span> |<span dir='rtl'> • «اگه لاگین نکرده، لینک ورود». </span>|
| <span dir='ltr'>`<main class="container">`</span> |<span dir='rtl'> • «بخش محتوا». </span>|
| <span dir='ltr'>`{% block content %}{% endblock %}`</span> |<span dir='rtl'> • «بلوک محتوا». قالب فرزند این رو پر می‌کنه. </span>|
| <span dir='ltr'>`<footer class="footer">`</span> |<span dir='rtl'> • «پاورقی». </span>|
| <span dir='ltr'>`<small>...</small>`</span> |<span dir='rtl'> • «متن کوچیک». </span>|

</div>

<div align='right' dir='rtl'>

> 🔍 **مرور مفهوم: CSRF Token**
>
> <span dir='rtl'><span dir='ltr'>**CSRF**</span> = Cross-Site Request Forgery = «جعل درخواست از سایت دیگه».</span><br>
>
> **مثال روزمره:** یه سایت مخرب از مرورگر تو (که توی بانک لاگین هستی) می‌خواد انتقال پول انجام بده. بدون توکن، بانک فکر می‌کنه تو خودت داری این کار رو می‌کنی.
>
> **راه‌حل:** Django به هر فرم یه **توکن یکتا** اضافه می‌کنه. وقتی فرم ارسال می‌شه، Django چک می‌کنه که این توکن با session تو یکی باشه. **بدون توکن، درخواست رد می‌شه.**

</div>

---

### 🔹 فایل ۲۸: `radar/templates/radar/dashboard.html`

```html
{% extends "radar/base.html" %}
{% block title %}Dashboard — Freelance Radar{% endblock %}

{% block content %}
<h1>Your Matches</h1>
<p class="muted">{{ matches|length }} match{{ matches|length|pluralize }} found.</p>

{% if matches %}
<table class="matches">
  <thead>
    <tr>
      <th>Score</th>
      <th>Title</th>
      <th>Source</th>
      <th>Budget</th>
      <th>Skills</th>
      <th></th>
    </tr>
  </thead>
  <tbody>
    {% for m in matches %}
    <tr>
      <td><span class="score">{{ m.score }}%</span></td>
      <td>{{ m.post.title }}</td>
      <td><code>{{ m.post.source.slug }}</code></td>
      <td>{{ m.post.budget|default:"—" }}</td>
      <td>
        {% for s in m.reasons.matched %}<span class="chip">{{ s }}</span>{% endfor %}
        {% for s in m.reasons.missing %}<span class="chip chip-missing">{{ s }}</span>{% endfor %}
      </td>
      <td><a class="btn" href="{% url 'radar:go' m.post.id %}" target="_blank" rel="noopener">Open ↗</a></td>
    </tr>
    {% endfor %}
  </tbody>
</table>
{% else %}
<p class="empty">No matches yet. Wait for the next scrape run, or add more skills to your profile in the admin.</p>
{% endif %}
{% endblock %}
```

**تشریح تک‌تک خطوط:**

<div align='center' dir='rtl'>

| خط | تشریح |
|----|-------|
| <span dir='ltr'>`{% extends "radar/base.html" %}`</span> |<span dir='rtl'> • **«از قالب پایه ارث ببر».** </span>|
| <span dir='ltr'>`{% block title %}...{% endblock %}`</span> |<span dir='rtl'> • «عنوان». </span>|
| <span dir='ltr'>`{% block content %}`</span> |<span dir='rtl'> • «شروع بلوک محتوا». </span>|
| <span dir='ltr'>`<h1>Your Matches</h1>`</span> |<span dir='rtl'> • «عنوان اصلی». </span>|
| <span dir='ltr'>`{{ matches\|length }}`</span> |<span dir='rtl'> • **«فیلتر `length`».** تعداد آیتم‌های لیست. `\|` = «فیلتر». </span>|
| <span dir='ltr'>`{{ matches\|length\|pluralize }}`</span> |<span dir='rtl'> • **«`pluralize` = «اگه ۱ نبود، s اضافه کن».** «۱ match» vs «۵ matches». </span>|
| <span dir='ltr'>`{% if matches %}`</span> |<span dir='rtl'> • «اگه match داشتیم». </span>|
| <span dir='ltr'>`<table class="matches">`</span> |<span dir='rtl'> • «جدول». </span>|
| <span dir='ltr'>`<thead>`</span> |<span dir='rtl'> • «سر جدول». </span>|
| <span dir='ltr'>`<tr>`</span> |<span dir='rtl'> • «ردیف». </span>|
| <span dir='ltr'>`<th>Score</th>`</span> |<span dir='rtl'> • «ستون عنوان». <span dir='ltr'>`th`</span> = «table header». </span>|
| <span dir='ltr'>`<tbody>`</span> |<span dir='rtl'> • «بدنه‌ی جدول». </span>|
| <span dir='ltr'>`{% for m in matches %}`</span> |<span dir='rtl'> • «حلقه روی match‌ها». </span>|
| <span dir='ltr'>`<td>{{ m.score }}%</span>`</span> |<span dir='rtl'> • «امتیاز». <span dir='ltr'>`td`</span> = «table data». </span>|
| <span dir='ltr'>`<td>{{ m.post.title }}</td>`</span> |<span dir='rtl'> • «عنوان». </span>|
| <span dir='ltr'>`<td><code>{{ m.post.source.slug }}</code></td>`</span> |<span dir='rtl'> • «slug منبع». <span dir='ltr'>`<code>`</span> = «فونت مونو». </span>|
| <span dir='ltr'>`<td>{{ m.post.budget\|default:"—" }}</td>`</span> |<span dir='rtl'> • **«`default` = «اگه خالی بود، `—` بذار».** </span>|
| <span dir='ltr'>`{% for s in m.reasons.matched %}`</span> |<span dir='rtl'> • «حلقه روی مهارت‌های matched». </span>|
| <span dir='ltr'>`<span class="chip">{{ s }}</span>`</span> |<span dir='rtl'> • «chip». </span>|
| <span dir='ltr'>`{% for s in m.reasons.missing %}`</span> |<span dir='rtl'> • «حلقه روی missing». </span>|
| <span dir='ltr'>`<span class="chip chip-missing">{{ s }}</span>`</span> |<span dir='rtl'> • «chip با کلاس متفاوت». </span>|
| <span dir='ltr'>`<a class="btn" href="{% url 'radar:go' m.post.id %}" target="_blank" rel="noopener">Open ↗</a>`</span> |<span dir='rtl'> • «لینک». <span dir='ltr'>`target="_blank"`</span> = «تب جدید». <span dir='ltr'>`rel="noopener"`</span> = «امنیت». </span>|
| <span dir='ltr'>`{% else %}`</span> |<span dir='rtl'> • «اگه match نبود». </span>|
| <span dir='ltr'>`<p class="empty">...</p>`</span> |<span dir='rtl'> • «پیام خالی». </span>|
| <span dir='ltr'>`{% endif %}`</span> |<span dir='rtl'> • «پایان if». </span>|

</div>

---

### 🔹 فایل ۲۹: `radar/templates/registration/login.html`

```html
{% extends "radar/base.html" %}
{% block title %}Log in — Freelance Radar{% endblock %}

{% block content %}
<h1>Log in</h1>
<form method="post" class="form">
  {% csrf_token %}
  {{ form.as_p }}
  <button type="submit" class="btn">Log in</button>
</form>
{% endblock %}
```

**تشریح تک‌تک خطوط:**

<div align='center' dir='rtl'>

| خط | تشریح |
|----|-------|
| <span dir='ltr'>`{% extends "radar/base.html" %}`</span> |<span dir='rtl'> • «از قالب پایه ارث ببر». </span>|
| <span dir='ltr'>`{% block title %}...{% endblock %}`</span> |<span dir='rtl'> • «عنوان». </span>|
| <span dir='ltr'>`{% block content %}`</span> |<span dir='rtl'> • «شروع محتوا». </span>|
| <span dir='ltr'>`<h1>Log in</h1>`</span> |<span dir='rtl'> • «عنوان». </span>|
| <span dir='ltr'>`<form method="post" class="form">`</span> |<span dir='rtl'> • «فرم POST». </span>|
| <span dir='ltr'>`{% csrf_token %}`</span> |<span dir='rtl'> • «توکن CSRF». </span>|
| <span dir='ltr'>`{{ form.as_p }}`</span> |<span dir='rtl'> • **«فرم با پاراگراف».** Django خودش فرم لاگین رو از `django.contrib.auth.urls` می‌سازه. </span>|
| <span dir='ltr'>`<button type="submit" class="btn">Log in</button>`</span> |<span dir='rtl'> • «دکمه». </span>|
| <span dir='ltr'>`{% endblock %}`</span> |<span dir='rtl'> • «پایان». </span>|

</div>

---

### 🔹 فایل ۳۰: `radar/static/radar/css/radar.css`

```css
* { box-sizing: border-box; }
body {
  margin: 0;
  font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
  background: #f6f7fb;
  color: #1f2330;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 24px;
  background: #1f2330;
  color: #fff;
}
.topbar .brand { color: #ffb648; font-weight: 700; text-decoration: none; font-size: 1.1rem; }
.topbar nav { display: flex; align-items: center; gap: 12px; }
.topbar nav a { color: #ffb648; text-decoration: none; }
.inline-form { display: inline; margin: 0; }
.link-btn {
  background: none; border: none; color: #ffb648; cursor: pointer;
  font: inherit; padding: 0; text-decoration: underline;
}

.container { flex: 1; max-width: 1100px; margin: 0 auto; padding: 32px 24px; width: 100%; }

h1 { margin-top: 0; }
.muted { color: #6b7280; }

.matches { width: 100%; border-collapse: collapse; background: #fff; border-radius: 8px; overflow: hidden; box-shadow: 0 1px 3px rgba(0,0,0,0.06); }
.matches th, .matches td { padding: 12px 14px; text-align: left; border-bottom: 1px solid #eef0f4; vertical-align: top; }
.matches th { background: #f1f3f9; font-size: 0.85rem; text-transform: uppercase; letter-spacing: 0.04em; color: #4a5060; }
.matches tr:last-child td { border-bottom: none; }

.score { display: inline-block; padding: 2px 8px; border-radius: 6px; background: #d4f5d5; color: #146b2c; font-weight: 700; }
.chip { display: inline-block; padding: 2px 8px; margin: 2px 4px 2px 0; border-radius: 999px; background: #e6f0ff; color: #1e40af; font-size: 0.8rem; }
.chip-missing { background: #fff2cc; color: #8a6100; }

.btn { display: inline-block; padding: 6px 12px; border-radius: 6px; background: #1f2330; color: #fff; text-decoration: none; font-size: 0.9rem; }
.btn:hover { background: #363c52; }

.form { background: #fff; padding: 20px; border-radius: 8px; max-width: 420px; box-shadow: 0 1px 3px rgba(0,0,0,0.06); }
.form p { margin: 0 0 12px; }
.form input[type="text"], .form input[type="password"] {
  width: 100%; padding: 8px 10px; border: 1px solid #ccd2dd; border-radius: 6px; font: inherit;
}

.empty { padding: 24px; background: #fff; border-radius: 8px; text-align: center; color: #6b7280; }
.footer { padding: 16px 24px; text-align: center; color: #6b7280; }
```

**تشریح تک‌تک خطوط:**

<div align='center' dir='rtl'>

| خط | تشریح |
|----|-------|
| <span dir='ltr'>`* { box-sizing: border-box; }`</span> |<span dir='rtl'> • «همه‌ی عناصر، border و padding رو داخل width حساب کنن». </span>|
| <span dir='ltr'>`body { ... }`</span> |<span dir='rtl'> • «استایل کل صفحه». </span>|
| <span dir='ltr'>`margin: 0;`</span> |<span dir='rtl'> • «بدون حاشیه‌ی پیش‌فرض». </span>|
| <span dir='ltr'>`font-family: system-ui, ...;`</span> |<span dir='rtl'> • «فونت سیستم». </span>|
| <span dir='ltr'>`background: #f6f7fb;`</span> |<span dir='rtl'> • «پس‌زمینه». </span>|
| <span dir='ltr'>`color: #1f2330;`</span> |<span dir='rtl'> • «رنگ متن». </span>|
| <span dir='ltr'>`min-height: 100vh;`</span> |<span dir='rtl'> • «حداقل ارتفاع: ۱۰۰٪ ویوپورت». </span>|
| <span dir='ltr'>`display: flex; flex-direction: column;`</span> |<span dir='rtl'> • «فلکس ستونی». برای چسباندن footer به پایین. </span>|
| <span dir='ltr'>`.topbar { ... }`</span> |<span dir='rtl'> • «هدر». </span>|
| <span dir='ltr'>`display: flex; justify-content: space-between;`</span> |<span dir='rtl'> • «چپ و راست». </span>|
| <span dir='ltr'>`.topbar .brand { ... }`</span> |<span dir='rtl'> • «لینک برند». </span>|
| <span dir='ltr'>`.container { flex: 1; ... }`</span> |<span dir='rtl'> • «container فضای باقی‌مونده رو پر کنه». </span>|
| <span dir='ltr'>`.matches { ... }`</span> |<span dir='rtl'> • «جدول». </span>|
| <span dir='ltr'>`border-collapse: collapse;`</span> |<span dir='rtl'> • «بدون فاصله بین سلول‌ها». </span>|
| <span dir='ltr'>`.matches th, .matches td { ... }`</span> |<span dir='rtl'> • «سلول‌های سر و بدنه». </span>|
| <span dir='ltr'>`.matches tr:last-child td { border-bottom: none; }`</span> |<span dir='rtl'> • «آخرین ردیف، بدون خط پایین». <span dir='ltr'>`:last-child`</span> = «آخرین فرزند». </span>|
| <span dir='ltr'>`.score { ... }`</span> |<span dir='rtl'> • «امتیاز». سبز. </span>|
| <span dir='ltr'>`.chip { ... }`</span> |<span dir='rtl'> • «chip». <span dir='ltr'>`border-radius: 999px`</span> = «گوشه‌های کاملاً گرد». </span>|
| <span dir='ltr'>`.chip-missing { background: #fff2cc; color: #8a6100; }`</span> |<span dir='rtl'> • «زرد برای missing». </span>|
| <span dir='ltr'>`.btn { ... }`</span> |<span dir='rtl'> • «دکمه». </span>|
| <span dir='ltr'>`.btn:hover { ... }`</span> |<span dir='rtl'> • «رنگ دکمه وقتی موس روشه». <span dir='ltr'>`:hover`</span> = «هنگام hover». </span>|
| <span dir='ltr'>`.form { ... }`</span> |<span dir='rtl'> • «فرم». </span>|
| <span dir='ltr'>`.form input[type="text"], ...`</span> |<span dir='rtl'> • «فیلدهای متن و پسورد». </span>|
| <span dir='ltr'>`.empty { ... }`</span> |<span dir='rtl'> • «پیام خالی». </span>|
| <span dir='ltr'>`.footer { ... }`</span> |<span dir='rtl'> • «پاورقی». </span>|

</div>

---

### 🔹 فایل ۳۱: `radar/management/commands/seed_skills.py`

```python
"""Seed the Skill table with common freelancing skills."""

from django.core.management.base import BaseCommand

from accounts.models import Skill

SKILLS = [
    ("python", "Python"), ("django", "Django"), ("flask", "Flask"),
    ("fastapi", "FastAPI"), ("javascript", "JavaScript"), ("react", "React"),
    ("vue", "Vue"), ("node", "Node.js"), ("css", "CSS"), ("html", "HTML"),
    ("postgresql", "PostgreSQL"), ("mysql", "MySQL"), ("redis", "Redis"),
    ("celery", "Celery"), ("docker", "Docker"), ("kubernetes", "Kubernetes"),
    ("aws", "AWS"), ("linux", "Linux"), ("rest", "REST"), ("graphql", "GraphQL"),
    ("scraping", "Web Scraping"), ("beautifulsoup", "BeautifulSoup"),
    ("devops", "DevOps"), ("flutter", "Flutter"), ("android", "Android"),
    ("ios", "iOS"),
]


class Command(BaseCommand):
    help = "Seed the Skill table with common freelancing skills."

    def handle(self, *args, **options):
        created = 0
        for slug, name in SKILLS:
            _, was_created = Skill.objects.get_or_create(
                slug=slug, defaults={"name": name}
            )
            if was_created:
                created += 1
        self.stdout.write(
            self.style.SUCCESS(f"Seeded {created} new skills (total: {Skill.objects.count()}).")
        )
```

**تشریح تک‌تک خطوط:**

<div align='center' dir='rtl'>

| خط | تشریح |
|----|-------|
| <span dir='ltr'>`from django.core.management.base import BaseCommand`</span> |<span dir='rtl'> • **«کلاس پایه‌ی دستور».** Django خودش فایل‌های <span dir='ltr'>`commands/*.py`</span> رو پیدا می‌کنه. </span>|
| <span dir='ltr'>`from accounts.models import Skill`</span> |<span dir='rtl'> • «مدل `Skill`». </span>|
| <span dir='ltr'>`SKILLS = [...]`</span> |<span dir='rtl'> • «لیست مهارت‌ها». هر آیتم: <span dir='ltr'>`(slug, name)`</span>. </span>|
| <span dir='ltr'>`class Command(BaseCommand):`</span> |<span dir='rtl'> • **«کلاس دستور».** `BaseCommand` = «کلاس پایه». </span>|
| <span dir='ltr'>`help = "..."`</span> |<span dir='rtl'> • «توضیح دستور». با `python manage.py help seed_skills` دیده می‌شه. </span>|
| <span dir='ltr'>`def handle(self, *args, **options):`</span> |<span dir='rtl'> • «متد اصلی». Django وقتی `python manage.py seed_skills` بزنی، این صدا زده می‌شه. </span>|
| <span dir='ltr'>`created = 0`</span> |<span dir='rtl'> • «شمارنده». </span>|
| <span dir='ltr'>`for slug, name in SKILLS:`</span> |<span dir='rtl'> • «حلقه». </span>|
| <span dir='ltr'>`_, was_created = Skill.objects.get_or_create(...)`</span> |<span dir='rtl'> • **«`get_or_create`» = «اگه بود بگیر، نبود بساز».** `_` = «شیء رو نمی‌خوام». <span dir='ltr'>`defaults={"name": name}`</span> = «مقادیر». </span>|
| <span dir='ltr'>`if was_created: created += 1`</span> |<span dir='rtl'> • «اگه تازه ساخته شد، بشمار». </span>|
| <span dir='ltr'>`self.stdout.write(self.style.SUCCESS(f"..."))`</span> |<span dir='rtl'> • **«چاپ با رنگ سبز».** `self.stdout.write` = «چاپ». `self.style.SUCCESS` = «سبز». <span dir='ltr'>`Skill.objects.count()`</span> = «تعداد کل». </span>|

</div>

---

### 🔹 فایل ۳۲: `radar/management/commands/seed_sources.py`

```python
"""Seed the Source table with default sources for demo."""

from django.core.management.base import BaseCommand

from radar.models import Source

SOURCES = [
    {
        "name": "Mock Feed",
        "slug": "mock",
        "kind": "mock",
        "base_url": "",
        "schedule_minutes": 5,
    },
    {
        "name": "Remotive",
        "slug": "remotive",
        "kind": "remotive",
        "base_url": "https://remotive.com/api/remote-jobs",
        "schedule_minutes": 60,
    },
    {
        "name": "Jobicy",
        "slug": "jobicy",
        "kind": "jobicy",
        "base_url": "https://jobicy.com/api/v2/remote-jobs?count=20",
        "schedule_minutes": 60,
    },
]


class Command(BaseCommand):
    help = "Seed the Source table with default demo sources."

    def handle(self, *args, **options):
        for spec in SOURCES:
            Source.objects.update_or_create(
                slug=spec["slug"], defaults=spec
            )
        self.stdout.write(
            self.style.SUCCESS(f"Seeded {len(SOURCES)} sources.")
        )
```

**تشریح تک‌تک خطوط:**

<div align='center' dir='rtl'>

| خط | تشریح |
|----|-------|
| <span dir='ltr'>`from django.core.management.base import BaseCommand`</span> |<span dir='rtl'> • «کلاس پایه‌ی دستور». </span>|
| <span dir='ltr'>`from radar.models import Source`</span> |<span dir='rtl'> • «مدل `Source`». </span>|
| <span dir='ltr'>`SOURCES = [...]`</span> |<span dir='rtl'> • «لیست منابع». هر آیتم: دیکشنری با فیلدها. </span>|
| <span dir='ltr'>`"name": "Mock Feed", ...`</span> |<span dir='rtl'> • «مقادیر فیلدها». </span>|
| <span dir='ltr'>`"base_url": "https://...", ...`</span> |<span dir='rtl'> • «آدرس API». </span>|
| <span dir='ltr'>`class Command(BaseCommand):`</span> |<span dir='rtl'> • «کلاس دستور». </span>|
| <span dir='ltr'>`def handle(self, *args, **options):`</span> |<span dir='rtl'> • «متد اصلی». </span>|
| <span dir='ltr'>`for spec in SOURCES:`</span> |<span dir='rtl'> • «حلقه». </span>|
| <span dir='ltr'>`Source.objects.update_or_create(slug=spec["slug"], defaults=spec)`</span> |<span dir='rtl'> <span dir='rtl'>• **«`update_or_create` = «اگه بود آپدیت، نبود بساز».**</span><br> <span dir='rtl'>• <span dir='ltr'>`slug=spec["slug"]`</span> = «کلید جستجو».</span><br> <span dir='rtl'>• `defaults=spec` = «مقادیر».</span><br> <span dir='rtl'>• **چرا `update_or_create`؟** تا اگه قبلاً ساخته شده، مقادیرش به‌روز بشه.</span><br> </span>|
| <span dir='ltr'>`self.stdout.write(self.style.SUCCESS(f"..."))`</span> |<span dir='rtl'> • «چاپ پیام سبز». <span dir='ltr'>`len(SOURCES)`</span> = «تعداد». </span>|

</div>

---

## 🚀 بخش ۴: اجرا و تست

### ترمینال ۱ — راه‌اندازی

```powershell
cd projects/18-freelance-radar
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_skills
python manage.py seed_sources
python manage.py createsuperuser
```

### ترمینال ۲ — Django

```powershell
python manage.py runserver
```

### ترمینال ۳ — Worker (⚠️ ویندوز: <span dir='ltr'>`--pool=solo`</span>)

```powershell
celery -A config worker -l info -Q scraping,processing,matching,default --pool=solo
```

### ترمینال ۴ — Beat (اختیاری)

```powershell
celery -A config beat -l info
```

### تست ۱ — ساخت کاربر تست

<div align='right' dir='rtl'>

<span dir='rtl'>1. برو <span dir='ltr'>`http://127.0.0.1:8000/admin/`</span></span><br>
<span dir='rtl'>2. **<span dir='ltr'>Auth</span> ← <span dir='ltr'>Users</span> ← <span dir='ltr'>Add user</span>** ← <span dir='ltr'>`alice`</span> / <span dir='ltr'>`test1234`</span></span><br>
<span dir='rtl'>3. **<span dir='ltr'>Accounts</span> ← <span dir='ltr'>User profiles</span> ← <span dir='ltr'>Add</span>** ← <span dir='ltr'>`user=alice`</span>، <span dir='ltr'>`min_score=30`</span>، <span dir='ltr'>`skills`</span>: با فلش راست انتخاب کن: <span dir='ltr'>`python`</span>، <span dir='ltr'>`django`</span>، <span dir='ltr'>`celery`</span>، <span dir='ltr'>`redis`</span>، <span dir='ltr'>`docker`</span>.</span><br>
   
</div>

### تست ۲ — تریگر اسکرپ

<div align='right' dir='rtl'>

<span dir='rtl'>1. **<span dir='ltr'>Radar</span> ← <span dir='ltr'>Sources</span>** ← تیک بزن روی <span dir='ltr'>**Mock Feed**</span> ← <span dir='ltr'>Action</span> ← <span dir='ltr'>**«Run scrape now»**</span> ← <span dir='ltr'>Go</span></span><br>
<span dir='rtl'>2. ۱۰ ثانیه صبر کن.</span><br>

</div>

**انتظار در ترمینال Worker:**
```
Task radar.tasks.scrape_source[...] succeeded: {'source_id': 1, 'source_slug': 'mock', 'new_posts': 5, 'status': 'ok'}
Task radar.tasks.process_raw_post[...] succeeded: 'Processed post X with N skills'
Task radar.tasks.match_post_for_all_users[...] succeeded: 'Post X matched N new user(s)'
```

### تست ۳ — چک نتایج در ادمین

<div align='right' dir='rtl'>

<span dir='rtl'>• **<span dir='ltr'>Radar</span> ← <span dir='ltr'>Raw posts</span>:** ۵ پست از `mock`، همه `Processed`.</span><br>
<span dir='rtl'>• **<span dir='ltr'>Radar</span> ← <span dir='ltr'>Matchs</span>:** حدود ۳-۴ match برای `alice`.</span><br>

</div>

### تست ۴ — داشبورد

<div align='right' dir='rtl'>

<span dir='rtl'>1. لاگ‌اوت (از دکمه‌ی Log out)</span><br>
<span dir='rtl'>2. لاگین با <span dir='ltr'>`alice`</span> / <span dir='ltr'>`test1234`</span></span><br>
<span dir='rtl'>3. **انتظار:** جدول Match‌ها با <span dir='ltr'>score</span>، <span dir='ltr'>title</span>، <span dir='ltr'>source</span>، <span dir='ltr'>budget</span>، chip‌های سبز/زرد، دکمه‌ی <span dir='ltr'>**Open ↗**</span>.</span><br>

</div>

### تست ۵ — Dedup

<div align='right' dir='rtl'>

<span dir='rtl'>1. ادمین ← <span dir='ltr'>**Mock Feed**</span> ← <span dir='ltr'>**«Run scrape now»**</span> دوباره.</span><br>
<span dir='rtl'>2. **<span dir='ltr'>Radar</span> ← <span dir='ltr'>Raw posts</span>:** هنوز **۵** (نه ۱۰).</span><br>

</div>

**انتظار در Worker:**
```
new_posts: 0, status: 'ok'
```

### تست ۶ — Beat (اختیاری)

۵ دقیقه صبر کن. Beat لاگ می‌زنه:
```
Scheduler: Sending due task scrape-all-sources-every-5-min
```

<div align='right' dir='rtl'>

<span dir='rtl'>Worker دوباره chord رو اجرا می‌کنه. هنوز **۵ پست** (dedup).</span>

</div>

---

## ✅ چک‌لیست موفقیت

<div align='right' dir='rtl'>

<span dir='rtl'>• [ ] <span dir='ltr'>`memurai-cli ping`</span> ← `PONG`</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>`python manage.py migrate`</span> بدون خطا</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>`seed_skills`</span> ← ۲۶ مهارت</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>`seed_sources`</span> ← ۳ منبع</span> <br>
<span dir='rtl'>• [ ] Worker با <span dir='ltr'>`--pool=solo`</span> (ویندوز)</span> <br>
<span dir='rtl'>• [ ] تست ۲: <span dir='ltr'>Mock scrape</span> ← ۵ <span dir='ltr'>`new_posts`</span>، ۵ <span dir='ltr'>`RawPost`</span></span> <br>
<span dir='rtl'>• [ ] تست ۴: داشبورد <span dir='ltr'>`alice`</span> ← ۳-۴ match</span> <br>
<span dir='rtl'>• [ ] تست ۵: اسکرپ دوباره ← <span dir='ltr'>`new_posts: 0`</span> (dedup)</span> <br>
<span dir='rtl'>• [ ] تست ۶: Beat هر ۵ دقیقه (اختیاری)</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>`radar:dlq`</span> توی Redis (اگه منبعی fail کرده)</span> <br>

</div>

---

## ⚠️ نکته‌های مهم

### ۱. ویندوز: Worker باید <span dir='ltr'>`--pool=solo`</span> داشته باشه

پیش‌فرض <span dir='ltr'>Celery</span> (`prefork`) روی ویندوز کار نمی‌کنه (ویندوز فقط `spawn` داره، نه `fork`). خروجی به‌هم‌ریخته می‌شه و Worker بسته نمی‌شه.

**راه‌حل:** <span dir='ltr'>`--pool=solo`</span> رو به دستور Worker اضافه کن. برای توقف، <span dir='ltr'>`Ctrl+Break`</span> یا <span dir='ltr'>`taskkill /F /IM celery.exe`</span>.

### ۲. <span dir='ltr'>Django 5.0.x</span> + <span dir='ltr'>Python 3.14</span> = کرش ادمین

<div align='right' dir='rtl'>

<span dir='rtl'>Python 3.14 رفتار <span dir='ltr'>`super()`</span> رو تغییر داد، و <span dir='ltr'>Django < 5.2.8</span> می‌شکنه:</span>

</div>

```
AttributeError: 'super' object has no attribute 'dicts'
```
**راه‌حل:** Django رو به <span dir='ltr'>`>=5.2.8`</span> ارتقاء بده.

<div align='right' dir='rtl'>

### <span dir='rtl'>۳. DB منبع حقیقته، نه Redis</span>

</div>

**درسی که به‌سختی گرفتیم:** نوشتن توی DB رو به چک Redis وابسته نکن. Redis می‌تونه با DB ناهماهنگ بشه (<span dir='ltr'>DB reset</span>، <span dir='ltr'>partial loss</span>، <span dir='ltr'>backup restore</span>)، و اون‌وقت داده‌ها **برای همیشه** گم می‌شن.

**الگوی درست:** همیشه `get_or_create` بزن. `unique_together` توی DB، تضمین واقعی Idempotency‌ه.

### ۴. نکته‌ی حقوقی

بسیاری از سایت‌های فریلنسری در **Terms of Service** خودشون اسکرپینگ رو **ممنوع** کردن. توی production:<br>
<span dir='rtl'>1. اول **API رسمی** رو چک کن.</span><br>
<span dir='rtl'>2. اگه نبود، **RSS** یا **sitemap**.</span><br>
<span dir='rtl'>3. همیشه `robots.txt`.</span><br>
<span dir='rtl'>4. همیشه **rate limit** و **User-Agent** شفاف.</span><br>

---

## 🧪 عیب‌یابی

### مشکل ۱: Worker شروع نمی‌کنه (ویندوز)

**علت:** `prefork` روی ویندوز کار نمی‌کنه.

**راه‌حل:** <span dir='ltr'>`--pool=solo`</span>.

### مشکل ۲: <span dir='ltr'>`AttributeError: 'super' object has no attribute 'dicts'`</span>

**علت:** <span dir='ltr'>Django 5.0.x</span> + <span dir='ltr'>Python 3.14</span>.

**راه‌حل:** <span dir='ltr'>`pip install -U "Django>=5.2.8,<5.3"`</span>.

### مشکل ۳: پست‌ها تکراری ساخته می‌شن

**علت:** `unique_together` توی migration اعمال نشده.

**راه‌حل:** `python manage.py makemigrations` و `migrate`.

### مشکل ۴: داشبورد خالیه

**علت:** کاربر مهارت نداره یا `min_score` بالاست.

**راه‌حل:** توی ادمین، پروفایل کاربر رو ویرایش کن، مهارت اضافه کن، `min_score` رو کاهش بده.

### مشکل ۵: <span dir='ltr'>`Processed post X with 0 skills`</span>

**علت:** متن پست، مهارت‌های موجود توی `SKILL_KEYWORDS` رو نداره.

**راه‌حل:** یا `SKILL_KEYWORDS` رو گسترش بده، یا پست‌های Mock رو ویرایش کن.

### مشکل ۶: <span dir='ltr'>`radar:dlq`</span> پر شده

**علت:** تسک‌های fail شده.

**راه‌حل:** <span dir='ltr'>`memurai-cli`</span> ← <span dir='ltr'>`LRANGE radar:dlq 0 10`</span>. خطاها رو بررسی کن.

---

## 🧠 جمع‌بندی مفاهیم

### این پروژه چه چیزی به ما یاد داد؟

<div align='right' dir='rtl'>

<span dir='rtl'>1. **وب‌اسکرپینگ با Celery** — جدا از request/response.</span> <br>
<span dir='rtl'>2. **<span dir='ltr'>BaseScraper</span> + <span dir='ltr'>Registry</span>** — الگوی توسعه‌پذیر برای منابع جدید.</span> <br>
<span dir='rtl'>3. **<span dir='ltr'>`requests.Session`</span>** — اتصال مشترک برای چند درخواست.</span> <br>
<span dir='rtl'>4. **<span dir='ltr'>`feedparser`</span>** — پارس RSS/Atom.</span> <br>
<span dir='rtl'>5. **<span dir='ltr'>Canvas</span>: <span dir='ltr'>`chord`</span>** — <span dir='ltr'>fan-out</span> + <span dir='ltr'>callback</span>.</span> <br>
<span dir='rtl'>6. **Beat داینامیک** — زمان‌بندی خودکار.</span> <br>
<span dir='rtl'>7. **<span dir='ltr'>Rate Limit</span> با <span dir='ltr'>Lua</span>** — <span dir='ltr'>token bucket atomic</span>.</span> <br>
<span dir='rtl'>8. **<span dir='ltr'>Distributed Lock</span>** — <span dir='ltr'>`SET NX EX`</span>.</span> <br>
<span dir='rtl'>9. **<span dir='ltr'>Dedup</span> در <span dir='ltr'>Redis</span>** — <span dir='ltr'>`SISMEMBER`</span> + <span dir='ltr'>`SADD`</span>.</span> <br>
<span dir='rtl'>10. **<span dir='ltr'>Progress</span> در <span dir='ltr'>Redis Hash</span>** — <span dir='ltr'>`HSET`</span> + <span dir='ltr'>`HINCRBY`</span>.</span> <br>
<span dir='rtl'>11. **<span dir='ltr'>DLQ</span> با <span dir='ltr'>Signals</span>** — <span dir='ltr'>`task_failure.connect`</span>.</span> <br>
<span dir='rtl'>12. **<span dir='ltr'>Idempotency</span> واقعی** — <span dir='ltr'>`unique_together`</span> + <span dir='ltr'>`get_or_create`</span>.</span> <br>
<span dir='rtl'>13. **<span dir='ltr'>`acks_late`</span>** — تأیید بعد از اجرا.</span> <br>
<span dir='rtl'>14. **<span dir='ltr'>Routing</span>** — هر تسک صف خودش.</span> <br>
<span dir='rtl'>15. **<span dir='ltr'>`select_related`</span> / <span dir='ltr'>`prefetch_related`</span>** — بهینه‌سازی کوئری.</span> <br>

</div>

---

## ⚠️ نکته امنیتی

این پروژه از مقادیر پیش‌فرض **توسعه** استفاده می‌کنه. برای production:

<div align='center' dir='rtl'>

| تنظیم |<span dir='rtl'> فعلی (dev) </span>|<span dir='rtl'> نیاز production </span>|
|-------|-----------|-----------------|
| <span dir='ltr'>`SECRET_KEY`</span> |<span dir='rtl'> پیش‌فرض </span>|<span dir='rtl'> راز تصادفی در <span dir='ltr'>`.env`</span> </span>|
| <span dir='ltr'>`DEBUG`</span> | <span dir='ltr'>`True`</span> | <span dir='ltr'>`False`</span> |
| <span dir='ltr'>Redis auth</span> |<span dir='rtl'> ندارد </span>|<span dir='rtl'> رمز + <span dir='ltr'>`bind 127.0.0.1`</span> </span>|
| <span dir='ltr'>`SCRAPER_USER_AGENT`</span> | <span dir='ltr'>Hard-coded</span> | <span dir='ltr'>Configurable via env</span> |
| <span dir='ltr'>Django version</span> | <span dir='ltr'>5.2.8+</span> | <span dir='ltr'>5.2.8+</span> (Python 3.14) |

</div>

**کجا پوشش می‌دهیم:** درس ۲۸ تا ۳۲ (فصل دیپلوی).

---

## ⏭ جلسه بعد

**درس ۱۹ — زمان‌بند کمپین ایمیلی**

فایل: `fa/19-email-campaign-scheduler/README.md`

**قبل از جلسه بعد:** پروژه ۱۸ را یک بار دیگر از صفر بساز و کدها را **خودت تایپ کن** (کپی نکن). تکرار، مطالب را عمیق توی ذهنت جا می‌کند.
