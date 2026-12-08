<div align='right' dir='rtl'>

[🇬🇧 English](/en/15-cache-stampede-locks-lua/README.md)

</div>

# درس ۱۵ — <span dir='ltr'>Cache Stampede</span>، <span dir='ltr'>Distributed Locks</span> و Lua Scripting

## 🎯 هدف این درس

در پایان این درس:

<div align='right' dir='rtl'>

<span dir='rtl'>• می‌فهمی **Cache Stampede** چیست — با مثال روزمره.</span> <br>
<span dir='rtl'>• می‌فهمی **Race Condition** چیست و چرا در فروش فوق‌سریع فاجعه می‌سازد.</span> <br>
<span dir='rtl'>• با **Distributed Lock** (قفل توزیع‌شده) آشنا می‌شوی.</span> <br>
<span dir='rtl'>• با **Lua Script** آشنا می‌شوی — چطور چند دستور Redis را atomic اجرا کنی.</span> <br>
<span dir='rtl'>• **خط‌به‌خط** کدهای پروژه ۱۵ را کامل می‌فهمی — بدون جا انداختن هیچ فایلی.</span> <br>
<span dir='rtl'>• **جمع‌بندی کامل فصل ۳** — همه‌ی مفاهیم کش با Redis.</span> <br>

</div>

**پیش‌نیاز:** این درس را بعد از درس ۱۴ بخوان.

---

## 📖 بخش ۱: Cache Stampede — هجوم به دیتابیس

### داستان روزمره: باجه‌ی بلیط

تصور کن یه **باجه‌ی فروش بلیط** داری. صبح که باز می‌کنی، ۱۰,۰۰۰ نفر همزمان هجوم میارن. **باجه فقط یه بلیط‌فروش داره.**

<p dir='rtl'>
• نفر اول میاد، یه بلیط می‌خره، می‌ره. <br>
• نفر دوم میاد، ... <br>
• نفر ۱۰,۰۰۰ ام میاد، ساعت ۵ عصر!
</p>

**این یعنی همه‌ی ۱۰,۰۰۰ نفر باید منتظر بمونن.** فاجعه.

**راه‌حل عاقلانه:** یه **کیوسک خودکار** بذار که بلیط‌ها رو از قبل آماده کرده. همه از کیوسک بلیط بگیرن، فقط **وقتی کیوسک تموم کرد**، برن سراغ باجه. **این یعنی کش.**

### حالا تصور کن کیوسک **خالی** می‌شه

ساعت ۱۰ صبح، ۱۰,۰۰۰ نفر همزمان می‌رسن. کیوسک **خالیه** (کش منقضی شده). حالا چی می‌شه؟

**بدون راه‌حل:** همه‌ی ۱۰,۰۰۰ نفر **همزمان** می‌رن سراغ باجه. باجه فلج می‌شه. **این همون Cache Stampede است.**

**راه‌حل:** فقط **یه نفر** بره سراغ باجه، بقیه صبر کنن. وقتی اون یه نفر بلیط‌ها رو آورد و توی کیوسک گذاشت، بقیه از کیوسک بگیرن.

**این یعنی Distributed Lock (قفل توزیع‌شده).**

### تعریف فنی Cache Stampede

<div align='right' dir='rtl'>

<span dir='rtl'>**Cache Stampede** = «هجوم همزمان به دیتابیس وقتی کش خالیه».</span>

</div>

**کِی اتفاق می‌افته؟** وقتی:

<div align='right' dir='rtl'>

<span dir='rtl'>• یه داده‌ی پرکاربرد توی کش هست</span> <br>
<span dir='rtl'>• TTL اون تموم می‌شه (کش خالی می‌شه)</span> <br>
<span dir='rtl'>• همزمان ۱۰۰+ درخواست می‌رسن</span> <br>
<span dir='rtl'>• همه‌ی ۱۰۰+ درخواست **همزمان** می‌رن سراغ دیتابیس ← **دیتابیس فلج می‌شه**</span> <br>

</div>

### راه‌حل: Distributed Lock

**ایده:** وقتی کش خالیه، **فقط یک درخواست** اجازه داره به دیتابیس بره. بقیه **صبر می‌کنن** تا اون یک نفر کش رو پر کنه. بعد از کش می‌خونن.

**مثل چی؟** مثل یه **کلید** که فقط دست یه نفره. بقیه پشت در منتظر می‌مونن. وقتی در باز شد، همه میان تو.

---

## 📖 بخش ۲: Race Condition — شرط مسابقه

### داستان روزمره: دو نفر، یه صندلی

تصور کن یه **صندلی خالی** توی سالن سینما. دو نفر (علی و سارا) همزمان می‌بیننش و همزمان می‌رن سمتش. **هر دو فکر می‌کنن صندلی مال اونه.**

اگه سیستم مدیریت درست نباشه، **هر دو ممکنه صندلی رو رزرو کنن** و بعداً یکی باید بلند شه. **این یعنی Race Condition.**

### در فروش فوق‌سریع

تصور کن **۱ آیفون** مونده. دو کاربر (علی و سارا) همزمان دکمه‌ی «خرید» رو می‌زنن.

**بدون راه‌حل:**

<p dir='rtl'>
1. علی چک می‌کنه: موجودی = ۱ ✓ <br>
2. سارا چک می‌کنه: موجودی = ۱ ✓ <br>
3. علی می‌خره: موجودی = ۰ <br>
4. سارا می‌خره: موجودی = <span dir='ltr'>-۱</sapn>
</p>

**نتیجه:** ۲ آیفون فروخته شد، ولی فقط ۱ موجود بود! **Over-sell** (فروش بیش از موجودی).

**راه‌حل:** عملیات «چک کن + کم کن» باید **atomic** باشه — یعنی **یا همه یا هیچ**. نمی‌شه وسطش کسی دخالت کنه.

**این یعنی Lua Script.**

---

## 📖 بخش ۳: Lua Script — چند دستور Redis در یک بسته

<div align='right' dir='rtl'>

### <span dir='rtl'>Lua چیست؟ (مثال روزمره)</span>

</div>

تصور کن می‌خوای یه **کیک** بپزی. سه مرحله داری:

<p dir='rtl'>
1. آرد رو بریز <br>
2. شکر رو اضافه کن <br>
3. هم بزن
</p>

**بدون Lua:** هر مرحله رو جدا انجام می‌دی. اگه بین مرحله ۱ و ۲ کسی بیاد و آرد رو برداره، **کیک خراب می‌شه.**

**با Lua:** همه‌ی مراحل رو **در یک بسته** انجام می‌دی. هیچ‌کس نمی‌تونه وسطش دخالت کنه. **کیک سالم می‌مونه.**

<div align='right' dir='rtl'>

<span dir='rtl'>**Lua Script در Redis دقیقاً همینه:** چند دستور Redis رو توی یه بسته می‌ذاری، و Redis **کل بسته رو یک‌جا** اجرا می‌کنه. هیچ دستور دیگه‌ای نمی‌تونه وسطش اجرا بشه. **Atomic.**</span>

</div>

### چرا Lua مهمه؟

**مشکل:** Redis تک‌رشته‌ایه (single-threaded). ولی وقتی چند کلاینت همزمان دستور می‌فرستن، Redis اون‌ها رو یکی‌یکی اجرا می‌کنه. **مشکلی نیست.**

**اما:** اگه بخوای «چک کن + کم کن» رو atomic انجام بدی، نمی‌تونی دو دستور جدا بفرستی. چون بین این دو دستور، ممکنه دستور دیگه‌ای اجرا بشه.

**راه‌حل:** <span dir='ltr'>Lua Script</span>. <span dir='ltr'>Redis</span> کل script رو **یک‌جا** اجرا می‌کنه. **Atomic.**

<div align='right' dir='rtl'>

### <span dir='rtl'>Lua در پروژه ۱۵</span>

</div>

سه Lua Script داریم:

<div align='right' dir='rtl'>

<span dir='rtl'>**۱. `DECREMENT_STOCK_LUA` — کم کردن موجودی (atomic):**</span>

</div>

```lua
local current = tonumber(redis.call('GET', KEYS[1]) or ARGV[1])
if current <= 0 then
    return -1
end
redis.call('DECR', KEYS[1])
return current - 1
```

**ترجمه به فارسی:**

<p dir='rtl'>
• «موجودی فعلی رو بگیر (از کلید KEYS[1]، یا اگه نبود از ARGV[1])» <br>
• «اگه <span dir='ltr'>≤ 0</span> بود، <span dir='ltr'>-1</span> برگردون (یعنی ناموفق)» <br>
• «وگرنه، ۱ کم کن» <br>
• «موجودی جدید رو برگردون»
</p>

**چرا atomic؟** چون Redis کل این script رو **یک‌جا** اجرا می‌کنه. نمی‌شه دو کاربر همزمان بیان. **همیشه فقط ۱ نفر می‌تونه آخرین موجودی رو بخره.**

<div align='right' dir='rtl'>

<span dir='rtl'>**۲. `ACQUIRE_LOCK_LUA` — گرفتن قفل:**</span>

</div>

```lua
if redis.call('SET', KEYS[1], ARGV[1], 'NX', 'EX', ARGV[2]) then
    return 1
end
return 0
```

**ترجمه:**

<p dir='rtl'>
• «سعی کن یه کلید بسازی (با SET NX EX). اگه موفق شدی، 1 برگردون.» <br>
• «اگه کلید از قبل بود، 0 برگردون.»
</p>

**معنی:** «اگه قفل آزاده، بگیرش. اگه گرفته شده، نگیر.»

<div align='right' dir='rtl'>

<span dir='rtl'>**۳. `RELEASE_LOCK_LUA` — آزاد کردن قفل:**</span>

</div>

```lua
if redis.call('GET', KEYS[1]) == ARGV[1] then
    return redis.call('DEL', KEYS[1])
end
return 0
```

**ترجمه:**

<p dir='rtl'>
• «مقدار کلید رو بگیر. اگه برابر token من بود، حذفش کن.» <br>
• «اگه نبود، کاری نکن.»
</p>

**چرا مهمه؟** چون اگه یه پروسه، قفل پروسه‌ی دیگه رو آزاد کنه، فاجعه می‌شه. **این خط جلوش رو می‌گیره.**

---

## 📖 بخش ۴: Distributed Lock — قفل توزیع‌شده

<div align='right' dir='rtl'>

### <span dir='rtl'>Lock چیست؟ (مثال روزمره)</span>

</div>

تصور کن یه **دستشویی** توی رستوران داری. یه **قفل** روی در هست. وقتی کسی می‌ره داخل، **قفل می‌کنه**. بقیه **منتظر می‌مونن**. وقتی اومد بیرون، **قفل رو باز می‌کنه**، نفر بعدی می‌ره.

<div align='right' dir='rtl'>

<span dir='rtl'>**Distributed Lock در Redis دقیقاً همینه:** یه کلید که «قفل» رو نشون می‌ده. هر پروسه‌ای که این کلید رو بسازه، **قفل رو گرفته**. بقیه نمی‌تونن.</span>

</div>

### چطور کار می‌کنه؟

**مرحله ۱ — گرفتن قفل:**

```python
acquired = r.eval(ACQUIRE_LOCK_LUA, 1, "lock_key", "my_token", 5)
```

**تشریح:**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`r.eval(...)`</span> = «Lua script رو اجرا کن»</span> <br>
<span dir='rtl'>• <span dir='ltr'>`ACQUIRE_LOCK_LUA`</span> = «script گرفتن قفل»</span> <br>
<span dir='rtl'>• <span dir='ltr'>`1`</span> = «تعداد کلیدها (1 تا)»</span> <br>
<span dir='rtl'>• <span dir='ltr'>`"lock_key"`</span> = «اسم کلید قفل»</span> <br>
<span dir='rtl'>• <span dir='ltr'>`"my_token"`</span> = «token من (برای شناسایی)»</span> <br>
<span dir='rtl'>• <span dir='ltr'>`5`</span> = «TTL قفل: ۵ ثانیه»</span> <br>

</div>

**نتیجه:**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`1`</span> = «قفل رو گرفتم» ✓</span> <br>
<span dir='rtl'>• <span dir='ltr'>`0`</span> = «قفل گرفته شده، صبر کن» ✗</span> <br>

</div>

**مرحله ۲ — آزاد کردن قفل:**

```python
r.eval(RELEASE_LOCK_LUA, 1, "lock_key", "my_token")
```

**مرحله ۳ — چرا token مهمه؟**

تصور کن:

<p dir='rtl'>
• پروسه A قفل رو می‌گیره <br>
• پروسه A کرش می‌کنه <br>
• <span dir='ltr'>TTL</span> ۵ ثانیه بعد قفل رو آزاد می‌کنه (خودکار) <br>
• پروسه B قفل رو می‌گیره <br>
• پروسه A بالا میاد، می‌خواد قفل رو آزاد کنه (ولی قفل مال B هست!)
</p>

**بدون <span dir='ltr'>token</span>:** A قفل B رو آزاد می‌کنه ← **فاجعه.**

**با <span dir='ltr'>token</span>:** <span dir='ltr'>A</span> token خودش رو چک می‌کنه. می‌بینه با قفل فعلی نمی‌خونه. **آزاد نمی‌کنه.** ✓

<div align='right' dir='rtl'>

### <span dir='rtl'>`SET NX EX` چیست؟</span>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>`SET NX EX` یه دستور Redis ترکیبیه:</span>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>• <span  dir='ltr'>`SET`</span> = «ذخیره کن»</span> <br>
<span dir='rtl'>• <span  dir='ltr'>`NX`</span> = **«فقط اگه کلید وجود نداشت»** (Not eXists)</span> <br>
<span dir='rtl'>• <span  dir='ltr'>`EX`</span> = «با TTL (ثانیه)»</span> <br>

</div>

**کل دستور:** «کلید رو با این مقدار و TTL ذخیره کن، **فقط اگه از قبل نبود**.»

**اگه از قبل بود:** هیچ کاری نمی‌کنه، `nil` برمی‌گردونه.
**اگه نبود:** ذخیره می‌کنه، `OK` برمی‌گردونه.

**این دقیقاً قفل توزیع‌شده است.**

---

## 📖 بخش ۵: چرا TTL برای قفل حیاتی است؟

### مشکل: قفل برای همیشه

تصور کن پروسه A قفل رو می‌گیره. **بعد کرش می‌کنه.** بدون TTL:

<div align='right' dir='rtl'>

<span dir='rtl'>• قفل **برای همیشه** توی Redis می‌مونه</span> <br>
<span dir='rtl'>• هیچ پروسه‌ی دیگه‌ای نمی‌تونه قفل رو بگیره</span> <br>
<span dir='rtl'>• **کل سیستم فلج می‌شه**</span> <br>

</div>

### راه‌حل: TTL

با `EX 5`، قفل بعد از ۵ ثانیه **خودکار آزاد می‌شه**. حتی اگه پروسه کرش کنه. **خودترمیمی.**

### چقدر TTL بذاریم؟

بستگی به **مدت زمان کار** داره:

<p dir='rtl'>
• اگه کار ۱ ثانیه‌ست ← <span dir='ltr'>TTL</span> = ۵ ثانیه (کمی بیشتر) <br>
• اگه کار ۱۰ ثانیه‌ست ← <span dir='ltr'>TTL</span> = ۳۰ ثانیه
</p>

**قاعده:** TTL رو **بیشتر** از مدت زمان تخمینی کار بذار، تا قفل وسط کار آزاد نشه.

---

## 🧪 بخش ۶: تشریح خط‌به‌خط کدهای پروژه ۱۵

قبل از شروع:

> **این بخش، قلب درس است.** هر خط از ۹ فایل رو کامل، ساده و شفاف توضیح می‌دم. هیچ خطی جا نمی‌مونه.

---

### 🔹 فایل `requirements.txt`

```text
Django==5.0.6
django-redis==5.4.0
redis>=6.1.0
packaging==24.2
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`Django==5.0.6`</span> |<span dir='rtl'> «جنگو، دقیقاً نسخه ۵.۰.۶». دو مساوی یعنی «این نسخه و نه نسخه‌ی دیگر». </span>|
| <span dir='ltr'>`django-redis==5.4.0`</span> |<span dir='rtl'> «پکیج `django-redis`، دقیقاً ۵.۴.۰». backend رسمی Redis برای Django Cache. </span>|
| <span dir='ltr'>`redis>=6.1.0`</span> |<span dir='rtl'> «کلاینت Redis، حداقل ۶.۱.۰». `django-redis` بهش نیاز داره. </span>|
| <span dir='ltr'>`packaging==24.2`</span> |<span dir='rtl'> «پکیج کمکی برای مقایسه نسخه‌ها». </span>|

</div>

**نکته:** هیچ پکیج جدیدی نسبت به درس ۱۴ اضافه نشد. Lua Script **جزو Redis** هست، پکیج جداگانه نداره.

**تکرار عمدی از درس‌های ۳ تا ۱۴:** این فایل مثل **لیست خرید** است. <span dir='ltr'>`pip install -r requirements.txt`</span> این لیست را می‌خواند و همه را نصب می‌کند.

---

### 🔹 فایل `config/settings.py` — تنظیمات کش

**تغییر ۱:** <span dir='ltr'>`"flashsale",`</span> را به `INSTALLED_APPS` اضافه کن.

```python
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "flashsale",   # ← اضافه کن
]
```

**تشریح:** «ای جنگو، یک اپ جدید به اسم `flashsale` داریم. راهش بنداز». بدون این خط، جنگو اپ را نمی‌شناسد.

**تکرار عمدی از درس‌های ۳ تا ۱۴.**

**تغییر ۲:** در انتهای فایل:

```python
CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": "redis://127.0.0.1:6379/2",
        "OPTIONS": {"CLIENT_CLASS": "django_redis.client.DefaultClient"},
        "KEY_PREFIX": "flashsale",
        "TIMEOUT": 300,
    },
}
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`CACHES = {`</span> |<span dir='rtl'> «دیکشنری کش‌ها را باز کن». جنگو دنبال دیکشنری با این اسم می‌گردد. </span>|
| <span dir='ltr'>`"default": {`</span> |<span dir='rtl'> **«بک‌اند پیش‌فرض».** هر <span dir='ltr'>`cache.set()`</span> یا <span dir='ltr'>`cache.get()`</span> از این استفاده می‌کند. </span>|
| <span dir='ltr'>`"BACKEND": "django_redis.cache.RedisCache"`</span> |<span dir='rtl'> «نوع: Redis Cache». </span>|
| <span dir='ltr'>`"LOCATION": "redis://127.0.0.1:6379/2"`</span> |<span dir='rtl'> **«آدرس: <span dir='ltr'>Redis</span> DB 2».** <span dir='ltr'>`redis://`</span> پروتکل، <span dir='ltr'>`127.0.0.1`</span> <span dir='ltr'>localhost</span>، <span dir='ltr'>`6379`</span> پورت، <span dir='ltr'>`/2`</span> دیتابیس شماره ۲. </span>|
| <span dir='ltr'>`"OPTIONS": {"CLIENT_CLASS": "django_redis.client.DefaultClient"}`</span> |<span dir='rtl'> «کلاینت پیش‌فرض `django-redis`». </span>|
| <span dir='ltr'>`"KEY_PREFIX": "flashsale"`</span> |<span dir='rtl'> **«پیشوند کلیدها».** همه‌ی کلیدها با <span dir='ltr'>`flashsale:`</span> شروع می‌شوند. </span>|
| <span dir='ltr'>`"TIMEOUT": 300`</span> |<span dir='rtl'> «TTL پیش‌فرض: ۳۰۰ ثانیه». </span>|
| <span dir='ltr'>`}`</span> |<span dir='rtl'> پایان <span dir='ltr'>`"default"`</span>. </span>|
| <span dir='ltr'>`}`</span> |<span dir='rtl'> پایان `CACHES`. </span>|

</div>

**تکرار عمدی از درس‌های ۱۳ و ۱۴.**

---

### 🔹 فایل `config/urls.py`

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("sale/", include("flashsale.urls")),
]
```

**تشریح:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from django.contrib import admin`</span> |<span dir='rtl'> «پنل مدیریت». </span>|
| <span dir='ltr'>`from django.urls import path, include`</span> |<span dir='rtl'> «`path` برای مسیر، `include` برای اپ دیگر». </span>|
| <span dir='ltr'>`path("admin/", admin.site.urls)`</span> |<span dir='rtl'> «<span dir='ltr'>`/admin/`</span> ← پنل». </span>|
| <span dir='ltr'>`path("sale/", include("flashsale.urls"))`</span> |<span dir='rtl'> «<span dir='ltr'>`/sale/`</span> ← URLهای اپ flashsale». </span>|

</div>

**تکرار عمدی از درس‌های ۳ تا ۱۴.**

---

### 🔹 فایل `flashsale/models.py` — جدول محصول

```python
from django.db import models


class Product(models.Model):
    name = models.CharField(max_length=200)
    stock = models.IntegerField(default=100)
    price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.name} ({self.stock} left)"
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from django.db import models`</span> |<span dir='rtl'> «ابزار ساخت جدول». </span>|
| <span dir='ltr'>`class Product(models.Model):`</span> |<span dir='rtl'> «جدول `Product` (محصول)». </span>|
| <span dir='ltr'>`name = models.CharField(max_length=200)`</span> |<span dir='rtl'> «ستون اسم: متن، حداکثر ۲۰۰». </span>|
| <span dir='ltr'>`stock = models.IntegerField(default=100)`</span> |<span dir='rtl'> «ستون موجودی: عدد صحیح، پیش‌فرض ۱۰۰». </span>|
| <span dir='ltr'>`price = models.DecimalField(max_digits=10, decimal_places=2)`</span> |<span dir='rtl'> «ستون قیمت: عدد اعشاری دقیق». **چرا `DecimalField` و نه `FloatField`؟** چون برای پول، `FloatField` خطای گرد کردن دارد. </span>|
| <span dir='ltr'>`def __str__(self):`</span> |<span dir='rtl'> «متد نمایش ردیف». </span>|
| <span dir='ltr'>`return f"{self.name} ({self.stock} left)"`</span> |<span dir='rtl'> «نمایش مثل <span dir='ltr'>`iPhone 15 Pro (100 left)`</span>». </span>|

</div>

**تکرار عمدی از درس‌های ۵، ۶، ۹ تا ۱۴.**

---

### 🔹 فایل `flashsale/lua_scripts.py` — سه Lua Script (قلب پروژه)

```python
DECREMENT_STOCK_LUA = """
local current = tonumber(redis.call('GET', KEYS[1]) or ARGV[1])
if current <= 0 then
    return -1
end
redis.call('DECR', KEYS[1])
return current - 1
"""

ACQUIRE_LOCK_LUA = """
if redis.call('SET', KEYS[1], ARGV[1], 'NX', 'EX', ARGV[2]) then
    return 1
end
return 0
"""

RELEASE_LOCK_LUA = """
if redis.call('GET', KEYS[1]) == ARGV[1] then
    return redis.call('DEL', KEYS[1])
end
return 0
"""
```

**تشریح خط به خط:**

**اسکریپت ۱ — `DECREMENT_STOCK_LUA`:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`DECREMENT_STOCK_LUA = """`</span> |<span dir='rtl'> «یه متغیر به اسم `DECREMENT_STOCK_LUA` بساز، مقدارش یه متن چندخطی (Lua script)». </span>|
| <span dir='ltr'>`local current = tonumber(redis.call('GET', KEYS[1]) or ARGV[1])`</span> |<span dir='rtl'> **«موجودی فعلی رو بگیر».** <span dir='ltr'>`redis.call('GET', KEYS[1])`</span> = «دستور GET رو روی کلید اول صدا بزن». <span dir='ltr'>`or ARGV[1]`</span> = «اگه `nil` بود، از آرگومان اول استفاده کن» (مقدار پیش‌فرض). <span dir='ltr'>`tonumber(...)`</span> = «رشته رو به عدد تبدیل کن». `local` = «متغیر محلی». </span>|
| <span dir='ltr'>`if current <= 0 then`</span> |<span dir='rtl'> **«اگه موجودی <span dir='ltr'>≤ 0</span> بود...»** </span>|
| <span dir='ltr'>`return -1`</span> |<span dir='rtl'> **«...‎-1 برگردون»** (یعنی ناموفق). </span>|
| <span dir='ltr'>`end`</span> |<span dir='rtl'> پایان if. </span>|
| <span dir='ltr'>`redis.call('DECR', KEYS[1])`</span> |<span dir='rtl'> **«موجودی رو ۱ کم کن».** <span dir='ltr'>`DECR`</span> = <span dir='ltr'>«decrement»</span> = «کم کن». </span>|
| <span dir='ltr'>`return current - 1`</span> |<span dir='rtl'> **«موجودی جدید رو برگردون».** </span>|
| <span dir='ltr'>`"""`</span> |<span dir='rtl'> پایان متن. </span>|

</div>

**اسکریپت ۲ — `ACQUIRE_LOCK_LUA`:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`if redis.call('SET', KEYS[1], ARGV[1], 'NX', 'EX', ARGV[2]) then`</span> |<span dir='rtl'> **«سعی کن قفل بگیری».** `SET` = «ذخیره کن». <span dir='ltr'>`KEYS[1]`</span> = «اسم کلید قفل». <span dir='ltr'>`ARGV[1]`</span> = «token من». <span dir='ltr'>`NX`</span> = «فقط اگه از قبل نبود». <span dir='ltr'>`EX`</span> = «با TTL». <span dir='ltr'>`ARGV[2]`</span> = «مقدار TTL». اگه موفق شد ← <span dir='ltr'>`then`</span>. </span>|
| <span dir='ltr'>`return 1`</span> |<span dir='rtl'> **«1 برگردون»** (یعنی قفل رو گرفتم). </span>|
| <span dir='ltr'>`end`</span> |<span dir='rtl'> پایان if. </span>|
| <span dir='ltr'>`return 0`</span> |<span dir='rtl'> **«0 برگردون»** (یعنی قفل گرفته شده). </span>|

</div>

**اسکریپت ۳ — `RELEASE_LOCK_LUA`:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`if redis.call('GET', KEYS[1]) == ARGV[1] then`</span> |<span dir='rtl'> **«اگه مقدار قفل برابر token من بود...»** </span>|
| <span dir='ltr'>`return redis.call('DEL', KEYS[1])`</span> |<span dir='rtl'> **«...قفل رو حذف کن و نتیجه رو برگردون».** </span>|
| <span dir='ltr'>`end`</span> |<span dir='rtl'> پایان if. </span>|
| <span dir='ltr'>`return 0`</span> |<span dir='rtl'> «اگه نبود، 0 برگردون». </span>|

</div>

---

### 🔹 فایل `flashsale/views.py` — چهار ویو (مهم‌ترین فایل)

```python
import random
import time
import uuid

import redis
from django.conf import settings
from django.core.cache import cache
from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404

from .lua_scripts import (
    DECREMENT_STOCK_LUA,
    ACQUIRE_LOCK_LUA,
    RELEASE_LOCK_LUA,
)
from .models import Product
```

**تشریح importها:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`import random`</span> |<span dir='rtl'> «ابزار اعداد تصادفی» (اینجا استفاده نمی‌شه، ولی برای پروژه‌های بعدی). </span>|
| <span dir='ltr'>`import time`</span> |<span dir='rtl'> **«ابزار زمان»** — برای `time.sleep` (صبر کردن) و اندازه‌گیری. </span>|
| <span dir='ltr'>`import uuid`</span> |<span dir='rtl'> **«ابزار UUID»** — برای ساخت token یکتا برای قفل. </span>|
| <span dir='ltr'>`import redis`</span> |<span dir='rtl'> «کلاینت Redis». </span>|
| <span dir='ltr'>`from django.conf import settings`</span> |<span dir='rtl'> «دسترسی به `settings.py`». </span>|
| <span dir='ltr'>`from django.core.cache import cache`</span> |<span dir='rtl'> «شیء سراسری `cache`». </span>|
| <span dir='ltr'>`from django.http import JsonResponse`</span> |<span dir='rtl'> «پاسخ JSON». </span>|
| <span dir='ltr'>`from django.shortcuts import render, get_object_or_404`</span> |<span dir='rtl'> «`render` نمایش، `get_object_or_404` گرفتن شیء یا 404». </span>|
| <span dir='ltr'>`from .lua_scripts import ...`</span> |<span dir='rtl'> «سه Lua script». </span>|
| <span dir='ltr'>`from .models import Product`</span> |<span dir='rtl'> «مدل». </span>|

</div>

**ثابت‌ها:**

```python
STOCK_KEY = "product:1:stock"
LOCK_KEY = "product:1:lock"
STOCK_CACHE_TTL = 10
```

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`STOCK_KEY = "product:1:stock"`</sapn> |<span dir='rtl'> **«کلید کش موجودی».** محصول ۱، موجودی. </span>|
| <span dir='ltr'>`LOCK_KEY = "product:1:lock"`</sapn> |<span dir='rtl'> **«کلید قفل».** محصول ۱، قفل. </span>|
| <span dir='ltr'>`STOCK_CACHE_TTL = 10`</sapn> |<span dir='rtl'> «TTL موجودی: ۱۰ ثانیه». کوتاه، چون باید تقریباً همیشه تازه باشه. </span>|

</div>

**تابع کمکی <span dir='ltr'>`_redis`</sapn>:**

```python
def _redis():
    return redis.Redis.from_url(settings.CACHES["default"]["LOCATION"])
```

**تشریح:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`def _redis():`</span> |<span dir='rtl'> «تابع اتصال به Redis». `_` یعنی «داخلی». </span>|
| <span dir='ltr'>`return redis.Redis.from_url(settings.CACHES["default"]["LOCATION"])`</span> |<span dir='rtl'> **«از URL بساز».** <span dir='ltr'>`settings.CACHES["default"]["LOCATION"]`</span> = <span dir='ltr'>`"redis://127.0.0.1:6379/2"`</span>. <span dir='ltr'>`from_url`</span> این رشته رو به پارامترهای اتصال تبدیل می‌کند. </span>|

</div>

**ویو `product_page`:**

```python
def product_page(request):
    product = get_object_or_404(Product, id=1)
    return render(request, "flashsale/product.html", {"product": product})
```

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`def product_page(request):`</span> |<span dir='rtl'> «ویو صفحه‌ی محصول». </span>|
| <span dir='ltr'>`product = get_object_or_404(Product, id=1)`</span> |<span dir='rtl'> «محصول با id=1 را بگیر، اگه نبود 404». </span>|
| <span dir='ltr'>`return render(...)`</span> |<span dir='rtl'> «قالب را رندر کن». </span>|

</div>

**ویو `get_stock` — با Distributed Lock:**

```python
def get_stock(request):
    r = _redis()
    lock_token = str(uuid.uuid4())

    stock = r.get(STOCK_KEY)

    if stock is not None:
        return JsonResponse({
            "stock": int(stock),
            "source": "cache",
        })

    acquired = r.eval(ACQUIRE_LOCK_LUA, 1, LOCK_KEY, lock_token, 5)

    if acquired == 1:
        try:
            product = Product.objects.get(id=1)
            r.set(STOCK_KEY, product.stock, ex=STOCK_CACHE_TTL)
            return JsonResponse({
                "stock": product.stock,
                "source": "database (lock holder)",
            })
        finally:
            r.eval(RELEASE_LOCK_LUA, 1, LOCK_KEY, lock_token)

    for _ in range(20):
        time.sleep(0.05)
        stock = r.get(STOCK_KEY)
        if stock is not None:
            return JsonResponse({
                "stock": int(stock),
                "source": "cache (after waiting)",
            })

    return JsonResponse({"error": "timeout waiting for lock"}, status=503)
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`def get_stock(request):`</span> |<span dir='rtl'> «ویو گرفتن موجودی». </span>|
| <span dir='ltr'>`r = _redis()`</span> |<span dir='rtl'> «به Redis وصل شو». </span>|
| <span dir='ltr'>`lock_token = str(uuid.uuid4())`</span> |<span dir='rtl'> **«یه token یکتا بساز».** <span dir='ltr'>`uuid.uuid4()`</span> یه UUID جدید می‌سازد. <span dir='ltr'>`str(...)`</span> به رشته تبدیل می‌کند. </span>|
| <span dir='ltr'>`stock = r.get(STOCK_KEY)`</span> |<span dir='rtl'> **«موجودی رو از کش بگیر».** اگه نبود، `None`. </span>|
| <span dir='ltr'>`if stock is not None:`</span> |<span dir='rtl'> **«اگه توی کش بود»** (Cache Hit). </span>|
| <span dir='ltr'>`return JsonResponse({"stock": int(stock), "source": "cache"})`</span> |<span dir='rtl'> «موجودی رو برگردون، منبع: کش». <span dir='ltr'>`int(stock)`</span> = «رشته رو به عدد تبدیل کن». </span>|
| <span dir='ltr'>`acquired = r.eval(ACQUIRE_LOCK_LUA, 1, LOCK_KEY, lock_token, 5)`</span> |<span dir='rtl'> **«سعی کن قفل بگیری».** <span dir='ltr'>`r.eval(script, num_keys, *keys_and_args)`</span> = «Lua script رو اجرا کن». <span dir='ltr'>`1`</span> = تعداد کلیدها. <span dir='ltr'>`LOCK_KEY`</span> = کلید. <span dir='ltr'>`lock_token`</span> = <span dir='ltr'>token</span>. <span dir='ltr'>`5`</span> = <span dir='ltr'>TTL</span>. </span>|
| <span dir='ltr'>`if acquired == 1:`</span> |<span dir='rtl'> **«اگه قفل رو گرفتم»** ✓. </span>|
| <span dir='ltr'>`try:`</span> |<span dir='rtl'> «سعی کن». </span>|
| <span dir='ltr'>`product = Product.objects.get(id=1)`</span> |<span dir='rtl'> «محصول رو از DB بگیر». </span>|
| <span dir='ltr'>`r.set(STOCK_KEY, product.stock, ex=STOCK_CACHE_TTL)`</span> |<span dir='rtl'> **«موجودی رو در کش بذار».** <span dir='ltr'>`ex`</span> = «با TTL». </span>|
| <span dir='ltr'>`return JsonResponse({"stock": ..., "source": "database (lock holder)"})`</span> |<span dir='rtl'> «برگردون، منبع: دیتابیس». </span>|
| <span dir='ltr'>`finally:`</span> |<span dir='rtl'> **«در هر حالت (موفق یا ناموفق) این کار رو انجام بده».** </span>|
| <span dir='ltr'>`r.eval(RELEASE_LOCK_LUA, 1, LOCK_KEY, lock_token)`</span> |<span dir='rtl'> **«قفل رو آزاد کن».** </span>|
| <span dir='ltr'>`for _ in range(20):`</span> |<span dir='rtl'> **«حلقه ۲۰ بار»** (وقتی قفل رو نگرفتم). </span>|
| <span dir='ltr'>`time.sleep(0.05)`</span> |<span dir='rtl'> «۵۰ میلی‌ثانیه صبر کن». </span>|
| <span dir='ltr'>`stock = r.get(STOCK_KEY)`</span> |<span dir='rtl'> «موجودی رو از کش بگیر». </span>|
| <span dir='ltr'>`if stock is not None:`</span> |<span dir='rtl'> «اگه پر شده». </span>|
| <span dir='ltr'>`return JsonResponse({...})`</span> |<span dir='rtl'> «برگردون، منبع: کش بعد از صبر». </span>|
| <span dir='ltr'>`return JsonResponse({"error": "timeout"}, status=503)`</span> |<span dir='rtl'> «اگه بعد از ۲۰ بار هم کش خالی بود، خطا بده». </span>|

</div>

**ویو `buy` — با Lua Script:**

```python
def buy(request):
    r = _redis()

    if r.get(STOCK_KEY) is None:
        product = Product.objects.get(id=1)
        r.set(STOCK_KEY, product.stock, ex=STOCK_CACHE_TTL)

    new_stock = r.eval(DECREMENT_STOCK_LUA, 1, STOCK_KEY, "0")

    if new_stock == -1:
        return JsonResponse({
            "success": False,
            "message": "Sold out!",
        }, status=409)

    Product.objects.filter(id=1, stock__gt=0).update(stock=new_stock)

    return JsonResponse({
        "success": True,
        "message": f"Purchase successful. {new_stock} left.",
        "new_stock": new_stock,
    })
```

**تشریح:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`def buy(request):`</span> |<span dir='rtl'> «ویو خرید». </span>|
| <span dir='ltr'>`r = _redis()`</span> |<span dir='rtl'> «به Redis وصل شو». </span>|
| <span dir='ltr'>`if r.get(STOCK_KEY) is None:`</span> |<span dir='rtl'> **«اگه موجودی توی کش نبود»** (بار اول). </span>|
| <span dir='ltr'>`product = Product.objects.get(id=1)`</span> |<span dir='rtl'> «محصول رو از DB بگیر». </span>|
| <span dir='ltr'>`r.set(STOCK_KEY, product.stock, ex=STOCK_CACHE_TTL)`</span> |<span dir='rtl'> «موجودی رو در کش بذار». </span>|
| <span dir='ltr'>**`new_stock = r.eval(DECREMENT_STOCK_LUA, 1, STOCK_KEY, "0")`**</span> |<span dir='rtl'> **«Lua script رو اجرا کن».** <span dir='ltr'>`"0"`</span> = مقدار پیش‌فرض اگه کلید نبود. </span>|
| <span dir='ltr'>`if new_stock == -1:`</span> |<span dir='rtl'> **«اگه <span dir='ltr'>-1</span> برگشت»** (یعنی ناموفق، موجودی صفر). </span>|
| <span dir='ltr'>`return JsonResponse({"success": False, "message": "Sold out!"}, status=409)`</span> |<span dir='rtl'> «برگردون: <span dir='ltr'>Sold out</span>» (status 409 = <span dir='ltr'>conflict</span>). </span>|
| <span dir='ltr'>`Product.objects.filter(id=1, stock__gt=0).update(stock=new_stock)`</span> |<span dir='rtl'> **«دیتابیس رو هم آپدیت کن».** <span dir='ltr'>`stock__gt=0`</span> = «فقط اگه موجودی > 0». <span dir='ltr'>`update(stock=new_stock)`</span> = «ستون stock رو بذار `new_stock`». **این خط atomic است** (همه یا هیچ). </span>|
| <span dir='ltr'>`return JsonResponse({"success": True, "message": f"... {new_stock} left.", "new_stock": new_stock})`</span> |<span dir='rtl'> «برگردون: موفق، موجودی جدید». </span>|

</div>

**ویو `reset_stock`:**

```python
def reset_stock(request):
    r = _redis()
    r.delete(STOCK_KEY)
    Product.objects.filter(id=1).update(stock=100)
    return JsonResponse({"status": "ok", "stock": 100})
```

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`def reset_stock(request):`</span> |<span dir='rtl'> «ویو ریست». </span>|
| <span dir='ltr'>`r.delete(STOCK_KEY)`</span> |<span dir='rtl'> «کلید کش رو پاک کن». </span>|
| <span dir='ltr'>`Product.objects.filter(id=1).update(stock=100)`</span> |<span dir='rtl'> «موجودی دیتابیس رو بذار ۱۰۰». </span>|
| <span dir='ltr'>`return JsonResponse(...)`</span> |<span dir='rtl'> «پیام موفقیت». </span>|

</div>

---

### 🔹 فایل `flashsale/urls.py`

```python
from django.urls import path
from . import views

urlpatterns = [
    path("", views.product_page, name="product_page"),
    path("stock/", views.get_stock, name="get_stock"),
    path("buy/", views.buy, name="buy"),
    path("reset/", views.reset_stock, name="reset"),
]
```

**تشریح:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`path("", views.product_page, name="product_page")`</span> |<span dir='rtl'> «<span dir='ltr'>`/sale/`</span> ← صفحه‌ی محصول». </span>|
| <span dir='ltr'>`path("stock/", views.get_stock, name="get_stock")`</span> |<span dir='rtl'> «<span dir='ltr'>`/sale/stock/`</span> ← API موجودی». </span>|
| <span dir='ltr'>`path("buy/", views.buy, name="buy")`</span> |<span dir='rtl'> «<span dir='ltr'>`/sale/buy/`</span> ← API خرید». </span>|
| <span dir='ltr'>`path("reset/", views.reset_stock, name="reset")`</span> |<span dir='rtl'> «<span dir='ltr'>`/sale/reset/`</span> ← ریست». </span>|

</div>

**تکرار عمدی از درس‌های ۳ تا ۱۴.**

---

### 🔹 فایل `flashsale/management/commands/seed_flash.py` — پر کردن دیتابیس

```python
from django.core.management.base import BaseCommand
from flashsale.models import Product


class Command(BaseCommand):
    help = "Seed flash sale product"

    def handle(self, *args, **options):
        if Product.objects.filter(id=1).exists():
            self.stdout.write(self.style.WARNING("Product already exists."))
            return
        Product.objects.create(id=1, name="iPhone 15 Pro", stock=100, price=999.99)
        self.stdout.write(self.style.SUCCESS("Created iPhone 15 Pro with 100 units."))
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from django.core.management.base import BaseCommand`</span> |<span dir='rtl'> «کلاس `BaseCommand`». </span>|
| <span dir='ltr'>`from flashsale.models import Product`</span> |<span dir='rtl'> «مدل». </span>|
| <span dir='ltr'>`class Command(BaseCommand):`</span> |<span dir='rtl'> «کلاس دستور (اسم ثابت)». </span>|
| <span dir='ltr'>`help = "Seed flash sale product"`</span> |<span dir='rtl'> «توضیح دستور». </span>|
| <span dir='ltr'>`def handle(self, *args, **options):`</span> |<span dir='rtl'> «متد اصلی». </span>|
| <span dir='ltr'>`if Product.objects.filter(id=1).exists():`</span> |<span dir='rtl'> **«اگه محصول با id=1 از قبل هست...»** </span>|
| <span dir='ltr'>`self.stdout.write(self.style.WARNING(...))`</span> |<span dir='rtl'> «...هشدار زرد چاپ کن». </span>|
| <span dir='ltr'>`return`</span> |<span dir='rtl'> «خارج شو». </span>|
| <span dir='ltr'>`Product.objects.create(...)`</span> |<span dir='rtl'> «محصول جدید بساز». </span>|
| <span dir='ltr'>`id=1`</span> |<span dir='rtl'> «با id صریح ۱». </span>|
| <span dir='ltr'>`name="iPhone 15 Pro"`</span> |<span dir='rtl'> «اسم». </span>|
| <span dir='ltr'>`stock=100`</span> |<span dir='rtl'> «موجودی ۱۰۰». </span>|
| <span dir='ltr'>`price=999.99`</span> |<span dir='rtl'> «قیمت». </span>|
| <span dir='ltr'>`self.stdout.write(self.style.SUCCESS(...))`</span> |<span dir='rtl'> «پیام سبز موفقیت». </span>|

</div>

**تکرار عمدی از درس ۱۲ و ۱۴:** <span dir='ltr'>`BaseCommand`</span>، <span dir='ltr'>`handle`</span>، <span dir='ltr'>`self.stdout.write`</span> — همه توضیح داده شدند.

---

### 🔹 فایل `templates/flashsale/product.html`

```html
<!DOCTYPE html>
<html>
<head>
  <title>Flash Sale</title>
  <style>
    body { font-family: sans-serif; max-width: 700px; margin: 40px auto; padding: 20px; }
    .card { background: #f5f5f5; padding: 20px; border-radius: 8px; margin: 15px 0; }
    button { padding: 12px 24px; background: #0066cc; color: white; border: none; border-radius: 4px; cursor: pointer; font-size: 1em; margin: 5px; }
    button:hover { background: #0055aa; }
    button.danger { background: #dc3545; }
    .result { padding: 10px; margin: 10px 0; border-radius: 4px; font-family: monospace; }
    .ok { background: #d4edda; }
    .fail { background: #f8d7da; }
    .info { background: #e7f3ff; }
    code { background: #f0f0f0; padding: 2px 6px; border-radius: 3px; }
  </style>
</head>
<body>
  <h1>🔥 Flash Sale</h1>
  <div class="card">
    <h2>{{ product.name }}</h2>
    <p>Price: ${{ product.price }}</p>
    <p>Stock in DB: <span id="db-stock">{{ product.stock }}</span></p>
  </div>

  <div class="card">
    <h3>Test 1: Buy (Lua atomic)</h3>
    <button onclick="buy()">Buy Now</button>
    <div id="buy-result" class="result info">Click "Buy Now"</div>
  </div>

  <div class="card">
    <h3>Test 2: Cache Stampede</h3>
    <p>Click to trigger 20 simultaneous stock requests. Watch the `source`.</p>
    <button onclick="stampede()">Trigger 20 Requests</button>
    <div id="stampede-result" class="result info">Not run yet</div>
  </div>

  <div class="card">
    <h3>Test 3: Reset</h3>
    <button class="danger" onclick="reset()">Reset Stock to 100</button>
  </div>

  <script>
    async function buy() {
      const res = await fetch("/sale/buy/");
      const data = await res.json();
      const el = document.getElementById("buy-result");
      el.className = "result " + (data.success ? "ok" : "fail");
      el.textContent = data.message;
    }

    async function stampede() {
      document.getElementById("stampede-result").textContent = "Running 20 requests...";

      const responses = await Promise.all(
        Array.from({ length: 20 }, () => fetch("/sale/stock/").then(r => r.json()))
      );

      const sources = responses.map(r => r.source);
      const counts = {};
      sources.forEach(s => counts[s] = (counts[s] || 0) + 1);

      document.getElementById("stampede-result").textContent =
        JSON.stringify(counts, null, 2);
    }

    async function reset() {
      await fetch("/sale/reset/");
      alert("Stock reset to 100");
      location.reload();
    }
  </script>
</body>
</html>
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`<!DOCTYPE html>`</span> |<span dir='rtl'> «HTML5». </span>|
| <span dir='ltr'>`<html>`</span> |<span dir='rtl'> «ریشه سند». </span>|
| <span dir='ltr'>`<head><title>Flash Sale</title></head>`</span> |<span dir='rtl'> «بخش سر، عنوان تب». </span>|
| <span dir='ltr'>`<style>...</style>`</span> |<span dir='rtl'> «CSS داخلی». </span>|
| <span dir='ltr'>`body { max-width: 700px; margin: 40px auto; }`</span> |<span dir='rtl'> «صفحه وسط‌چین، حداکثر ۷۰۰ پیکسل». </span>|
| <span dir='ltr'>`.card { background: #f5f5f5; padding: 20px; border-radius: 8px; }`</span> |<span dir='rtl'> «جعبه». </span>|
| <span dir='ltr'>`button { padding: 12px 24px; background: #0066cc; color: white; }`</span> |<span dir='rtl'> «دکمه آبی». </span>|
| <span dir='ltr'>`button.danger { background: #dc3545; }`</span> |<span dir='rtl'> «دکمه قرمز (برای reset)». </span>|
| <span dir='ltr'>`.result.ok { background: #d4edda; }`</span> |<span dir='rtl'> «جعبه‌ی سبز (موفق)». </span>|
| <span dir='ltr'>`.result.fail { background: #f8d7da; }`</span> |<span dir='rtl'> «جعبه‌ی قرمز (ناموفق)». </span>|
| <span dir='ltr'>`<h1>🔥 Flash Sale</h1>`</span> |<span dir='rtl'> «عنوان». </span>|
| <span dir='ltr'>`<h2>{{ product.name }}</h2>`</span> |<span dir='rtl'> «اسم محصول». </span>|
| <span dir='ltr'>`<p>Price: ${{ product.price }}</p>`</span> |<span dir='rtl'> «قیمت». </span>|
| <span dir='ltr'>`<p>Stock in DB: <span id="db-stock">{{ product.stock }}</span></p>`</span> |<span dir='rtl'> «موجودی دیتابیس». <span dir='ltr'>`id="db-stock"`</span> برای JS. </span>|
| <span dir='ltr'>`<h3>Test 1: Buy (Lua atomic)</h3>`</span> |<span dir='rtl'> «عنوان تست ۱». </span>|
| <span dir='ltr'>`<button onclick="buy()">Buy Now</button>`</span> |<span dir='rtl'> **«دکمه، با کلیک تابع `buy` رو صدا بزن».** </span>|
| <span dir='ltr'>`<div id="buy-result" class="result info">Click "Buy Now"</div>`</span> |<span dir='rtl'> «محل نمایش نتیجه». </span>|
| <span dir='ltr'>`<h3>Test 2: Cache Stampede</h3>`</span> |<span dir='rtl'> «عنوان تست ۲». </span>|
| <span dir='ltr'>`<button onclick="stampede()">Trigger 20 Requests</button>`</span> |<span dir='rtl'> «دکمه». </span>|
| <span dir='ltr'>`<h3>Test 3: Reset</h3>`</span> |<span dir='rtl'> «عنوان تست ۳». </span>|
| <span dir='ltr'>`<button class="danger" onclick="reset()">Reset Stock to 100</button>`</span> |<span dir='rtl'> «دکمه‌ی قرمز». </span>|
| <span dir='ltr'>`<script>`</span> |<span dir='rtl'> «شروع JavaScript». </span>|
| <span dir='ltr'>`async function buy() {`</span> |<span dir='rtl'> **«تابع async».** <span dir='ltr'>`async`</span> = «می‌تونه `await` داشته باشه». </span>|
| <span dir='ltr'>`const res = await fetch("/sale/buy/");`</span> |<span dir='rtl'> **«درخواست POST/GET بفرست».** `await` = «صبر کن تا پاسخ بیاد». </span>|
| <span dir='ltr'>`const data = await res.json();`</span> |<span dir='rtl'> «پاسخ رو به شیء JavaScript تبدیل کن». </span>|
| <span dir='ltr'>`const el = document.getElementById("buy-result");`</span> |<span dir='rtl'> «عنصر با id رو بگیر». </span>|
| <span dir='ltr'>`el.className = "result " + (data.success ? "ok" : "fail");`</span> |<span dir='rtl'> **«کلاس CSS رو تنظیم کن».** <span dir='ltr'>`data.success ? "ok" : "fail"`</span> = «اگه موفق، ok، وگرنه fail». </span>|
| <span dir='ltr'>`el.textContent = data.message;`</span> |<span dir='rtl'> «متن رو بذار». </span>|
| <span dir='ltr'>`async function stampede() {`</span> |<span dir='rtl'> «تابع async». </span>|
| <span dir='ltr'>`const responses = await Promise.all(`</span> |<span dir='rtl'> **«همه‌ی ۲۰ درخواست رو موازی بفرست».** `Promise.all` = «صبر کن تا همه تموم بشن». </span>|
| <span dir='ltr'>`Array.from({ length: 20 }, () => fetch("/sale/stock/").then(r => r.json()))`</span> |<span dir='rtl'> **«آرایه‌ای از ۲۰ درخواست بساز».** <span dir='ltr'>`Array.from({length: 20}, ...)`</span> = «۲۰ عضو». <span dir='ltr'>`fetch(...).then(r => r.json())`</span> = «درخواست، بعد پاسخ JSON». </span>|
| <span dir='ltr'>`const sources = responses.map(r => r.source);`</span> |<span dir='rtl'> «منبع هر پاسخ رو جمع کن». </span>|
| <span dir='ltr'>`const counts = {};`</span> |<span dir='rtl'> «دیکشنری خالی». </span>|
| <span dir='ltr'>`sources.forEach(s => counts[s] = (counts[s] \|\| 0) + 1);`</span> |<span dir='rtl'> **«شمارش».** «اگه قبلاً بود، <span dir='ltr'>+1</span>، وگرنه 0+1». </span>|
| <span dir='ltr'>`JSON.stringify(counts, null, 2)`</span> |<span dir='rtl'> «تبدیل به رشته JSON با indentation 2». </span>|
| <span dir='ltr'>`async function reset() {`</span> |<span dir='rtl'> «تابع async». </span>|
| <span dir='ltr'>`await fetch("/sale/reset/");`</span> |<span dir='rtl'> «درخواست». </span>|
| <span dir='ltr'>`alert("Stock reset to 100");`</span> |<span dir='rtl'> «پاپ‌آپ». </span>|
| <span dir='ltr'>`location.reload();`</span> |<span dir='rtl'> «صفحه رو دوباره بارگذاری کن». </span>|

</div>

**تکرار عمدی از درس‌های ۴، ۶، ۹، ۱۰، ۱۲ تا ۱۴:** <span dir='ltr'>`fetch`</span>، <span dir='ltr'>`async/await`</span>، <span dir='ltr'>`innerHTML`</span>، <span dir='ltr'>template literal</span> — همه توضیح داده شدند.

---

## 🚀 بخش ۷: اجرا و تست

### راه‌اندازی

```powershell
cd projects/15-flash-sale
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_flash
python manage.py runserver 8082
```

### تست‌ها (خلاصه)

<div align='right' dir='rtl'>

<span dir='rtl'>1. **Buy Now (۵ بار)** ← ۱۰۰←۹۵، بدون over-sell</span> <br>
<span dir='rtl'>2. <span dir='ltr'>**Cache Stampede**</span> ← <span dir='ltr'>`database (lock holder): 1`</span>، <span dir='ltr'>`cache: 19`</span></span> <br>
<span dir='rtl'>3. **<span dir='ltr'>Reset</span> + ۱۰۰ بار Buy** ← <span dir='ltr'>`Sold out!`</span></span> <br>

</div>

---

## ✅ بخش ۸: چک‌لیست موفقیت

<div align='right' dir='rtl'>

<span dir='rtl'>• [ ] <span dir='ltr'>`memurai-cli ping`</span> ← `PONG`</span> <br>
<span dir='rtl'>• [ ] Buy Now ← موجودی کم می‌شود، بدون over-sell</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>Cache Stampede</span> ← <span dir='ltr'>`database: 1`</span>، <span dir='ltr'>`cache: 19`</span></span> <br>
<span dir='rtl'>• [ ] بعد از ۱۰۰ بار <span dir='ltr'>Buy</span>، <span dir='ltr'>`Sold out!`</span></span> <br>

</div>

---

## 🧪 بخش ۹: عیب‌یابی

### مشکل ۱: `You don't have permission to access that port`

**علت:** ویندوز پورت ۸۰۰۰ رو رزرو کرده.

**راه‌حل:** `python manage.py runserver 8082`.

### مشکل ۲: Cache Stampede می‌گه `database: 20`

**علت:** قفل کار نمی‌کنه.

**راه‌حل:** `ACQUIRE_LOCK_LUA` را چک کن. مطمئن شو `SET NX EX` درست نوشته شده.

### مشکل ۳: Over-sell (بیشتر از ۱۰۰ فروش)

**علت:** Lua Script کار نمی‌کنه.

**راه‌حل:** `DECREMENT_STOCK_LUA` را چک کن. مطمئن شو <span dir='ltr'>`if current <= 0 then return -1`</span> هست.

### مشکل ۴: <span dir='ltr'>`[LISTENER]`</span> تکراری

**علت:** این پروژه listener نداره. اگه داری، از پروژه ۱۴ مانده.

---

## 🧠 بخش ۱۰: جمع‌بندی فصل ۳ — همه‌ی مفاهیم کش با Redis

این آخرین درس تئوری فصل ۳ است. بیایم همه‌چیز رو مرور کنیم:

<div align='center' dir='rtl'>

| درس | مفاهیم |
|-----|--------|
| ۱۲ |<span dir='rtl'> کش چیست، چه چیزهایی کش کنیم، <span dir='ltr'>TTL</span>، <span dir='ltr'>Cache Hit/Miss</span> </span>|
| ۱۳ | <span dir='ltr'>`django-redis`</span>، <span dir='ltr'>`CACHES`</span>، <span dir='ltr'>`@cache_page`</span>، <span dir='ltr'>`cache.get/set`</span>، <span dir='ltr'>Session Storage</span> |
| ۱۴ |<span dir='rtl'> TTL پیشرفته، <span dir='ltr'>Invalidation</span>، <span dir='ltr'>Cache-Aside</span>، <span dir='ltr'>Keyspace Notifications</span>، <span dir='ltr'>Memory Management</span> </span>|
| ۱۵ | <span dir='ltr'>Cache Stampede</span>، <span dir='ltr'>Distributed Lock</span>، <span dir='ltr'>Lua Scripting</span>، <span dir='ltr'>Race Condition</span> |

</div>

### کی از کدام ابزار استفاده کنیم؟

<div align='center' dir='rtl'>

| سناریو | ابزار |
|--------|-------|
|<span dir='rtl'> کش کل HTML ویو </span>| <span dir='ltr'>`@cache_page`</span> |
|<span dir='rtl'> کش یک بخش کوچک </span>| <span dir='ltr'>`cache.get/set`</span> |
|<span dir='rtl'> TTL کوتاه برای داده‌ی سریع </span>| <span dir='ltr'>`cache.set(key, val, timeout=30)`</span> |
|<span dir='rtl'> TTL بلند برای داده‌ی کم‌تغییر </span>| <span dir='ltr'>`cache.set(key, val, timeout=3600)`</span> |
|<span dir='rtl'> پاک کردن کش بعد از تغییر </span>| <span dir='ltr'>`cache.delete(key)`</span> |
|<span dir='rtl'> جلوگیری از هجوم به DB </span>| <span dir='ltr'>Distributed Lock</span> (Lua) |
|<span dir='rtl'> جلوگیری از over-sell </span>| <span dir='ltr'>Atomic decrement</span> (Lua) |
|<span dir='rtl'> گوش دادن به expiry </span>| <span dir='ltr'>Keyspace Notifications</span> |
|<span dir='rtl'> جلوگیری از پر شدن Redis </span>| <span dir='ltr'>`maxmemory`</span> + <span dir='ltr'>`maxmemory-policy`</span> |

</div>

### قواعد طلایی

<div align='right' dir='rtl'>

<span dir='rtl'>1. **همیشه TTL بذار** — مگر اینکه واقعاً داده‌ی دائمی باشه.</span> <br>
<span dir='rtl'>2. **برای داده‌ی سریع، TTL کوتاه** — مثل موجودی صندلی.</span> <br>
<span dir='rtl'>3. **برای داده‌ی کم‌تغییر، TTL بلند** — مثل تنظیمات سایت.</span> <br>
<span dir='rtl'>4. **بعد از تغییر داده، کش رو پاک کن** — <span dir='ltr'>`cache.delete()`</span>.</span> <br>
<span dir='rtl'>5. **برای داده‌ی atomic از Lua استفاده کن** — مثل شمارنده.</span> <br>
<span dir='rtl'>6. **برای جلوگیری از Stampede از Lock استفاده کن** — SET NX EX.</span> <br>
<span dir='rtl'>7. **`maxmemory` و `maxmemory-policy` رو تنظیم کن** — جلوگیری از پر شدن.</span> <br>
<span dir='rtl'>8. **`allkeys-lru` برای کش، `noeviction` برای DB.**</span> <br>

</div>

---

## ⚠️ بخش ۱۱: نکته امنیتی

<div align='center' dir='rtl'>

| تنظیم |<span dir='rtl'> فعلی (dev) </span>|<span dir='rtl'> نیاز production </span>|
|-------|-----------|-----------------|
| <span dir='ltr'>`SECRET_KEY`</span> |<span dir='rtl'> پیش‌فرض </span>|<span dir='rtl'> راز تصادفی در <span dir='ltr'>`.env`</span> </span>|
| <span dir='ltr'>`DEBUG`</span> | <span dir='ltr'>`True`</span> | <span dir='ltr'>`False`</span> |
| <span dir='ltr'>Redis auth</span> |<span dir='rtl'> ندارد </span>|<span dir='rtl'> رمز + <span dir='ltr'>`bind 127.0.0.1`</span> </span>|
| <span dir='ltr'>Rate Limiting</span> |<span dir='rtl'> ندارد </span>|<span dir='rtl'> برای جلوگیری از bot </span>|
| <span dir='ltr'>Lua Scripts</span> |<span dir='rtl'> بدون validate </span>|<span dir='rtl'> در <span dir='ltr'>production</span>، <span dir='ltr'>limit</span> بذار </span>|

</div>

**کجا پوشش می‌دهیم:** درس ۲۸ تا ۳۲ (فصل دیپلوی).

---

## ⏭ بخش ۱۲: جلسه بعد — شروع فصل ۴

**درس ۱۶ — پردازش تصویر با نمایش پیشرفت Real-time**

فایل: `fa/16-image-processing-realtime/README.md`

**فصل ۴ (درس ۱۶ تا ۲۲):** ۷ مینی‌پروژه‌ی بازارکاری.

**فصل ۴ب (درس ۲۳ تا ۲۷):** ۵ وب‌سایت کامل با **قابلیت‌های متنوع و نزدیک به نمونه‌های واقعی** — مثل فروشگاه اینترنتی، پلتفرم محتوا، سیستم رزرو، پلتفرم اشتراکی، و LMS. هدف این است که با **الگوهای استاندارد بازار کار** (ساختار درست اپ‌ها، جداسازی HTML/CSS، امنیت، کش، Celery، و...) آشنا بشی — نه ساختن چیزی «بهتر از آمازون» یا «بهتر از یوتیوب». اون پلتفرم‌ها سال‌ها تیم توسعه دارن؛ ما اینجا **یاد می‌گیریم چطور مثل اون‌ها فکر کنیم و ساختار درست بسازیم**.

**فصل ۵ (درس ۲۸ تا ۳۲):** ۵ سایت دیپلوی.

**فصل ۶ (درس ۳۳):** برگه تقلب.

**قبل از جلسه بعد:** پروژه ۱۵ را یک بار دیگر از صفر بساز و کدها را **خودت تایپ کن**.
