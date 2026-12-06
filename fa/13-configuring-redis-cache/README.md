<div align='right' dir='rtl'>

[🇬🇧 English](/en/13-configuring-redis-cache/README.md)

</div>

# درس ۱۳ — پیکربندی Redis به عنوان کش در جنگو

## 🎯 هدف این درس

در پایان این درس:

<div align='right' dir='rtl'>

<span dir='rtl'>• می‌فهمی **Django Cache Framework** چیست و چرا باید ازش استفاده کنی.</span> <br>
<span dir='rtl'>• تفاوت **`redis` خام** با **`django-redis`** را کامل درک می‌کنی.</span> <br>
<span dir='rtl'>• با **`CACHES`** در `settings.py` و ساختارش آشنا می‌شوی.</span> <br>
<span dir='rtl'>• با <span dir='ltr'>**`@cache_page`**</span> (کش کل ویو) و <span dir='ltr'>**`cache.get/set`**</span> (کش دستی) آشنا می‌شوی.</span> <br>
<span dir='rtl'>• **Session Storage** را در Redis راه‌اندازی می‌کنی.</span> <br>
<span dir='rtl'>• **Cache Invalidation** (پاک کردن کش وقتی داده تغییر می‌کند) را یاد می‌گیری.</span> <br>
<span dir='rtl'>• **خط‌به‌خط** کدهای پروژه ۱۳ را کامل می‌فهمی.</span> <br>

</div>

**پیش‌نیاز:** این درس را بعد از درس ۱۲ بخوان.

---

## 📖 بخش ۱: Django Cache Framework چیست؟ (با یک مثال روزمره)

### داستان یک کتابخانه

تصور کن یک کتابخانه‌ی بزرگ داری. مشتری‌ها میان و کتاب می‌خوانند. تو سه کارمند داری:

<div align='right' dir='rtl'>

<span dir='rtl'>• **کارمند اول (Redis):** کتاب‌ها را از قفسه می‌آورد و به مشتری می‌دهد. **سریع.**</span> <br>
<span dir='rtl'>• **کارمند دوم (LocMem):** کتاب‌ها را روی میزش نگه می‌دارد. **خیلی سریع، ولی فقط برای میز خودش.**</span> <br>
<span dir='rtl'>• **کارمند سوم (Database):** کتاب‌ها را از انبار زیرزمین می‌آورد. **کند.**</span> <br>

</div>

حالا تصور کن مشتری فقط با **یک شماره تلفن** تماس می‌گیرد و نمی‌داند کدام کارمند جواب می‌دهد. **این یعنی هر بار، یکی از این کارمندان جواب می‌دهد.**

<div align='right' dir='rtl'>

<span dir='rtl'>**Django Cache Framework دقیقاً همین است:** یک **لایه‌ی واسط** که می‌گوید «کتاب را از کجا بیاور». تو فقط می‌گویی «این کتاب را بده»، و لایه پشت صحنه به کارمند مناسب می‌گوید.</span> <br>

</div>

### چرا این لایه لازم است؟

اگه خودت مستقیم با Redis کار کنی (مثل درس ۱۲)، باید:

<div align='right' dir='rtl'>

<span dir='rtl'>• کلید بسازی (مثل <span dir='ltr'>`products:list:top1000`</span>)</span> <br>
<span dir='rtl'>• داده را به JSON تبدیل کنی</span> <br>
<span dir='rtl'>• TTL دستی تنظیم کنی</span> <br>
<span dir='rtl'>• برای هر ویو، جداگانه کد بنویسی</span> <br>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>**Django Cache Framework این‌ها را خودکار می‌کند.** تو فقط می‌گویی «این را کش کن» و لایه پشت صحنه همه‌چیز را مدیریت می‌کند.</span> <br>

</div>

### سه مزیت اصلی

**مزیت اول — سادگی.** <span dir='ltr'>`cache.set("key", value)`</span> و بس. بقیه‌اش با جنگو.

**مزیت دوم — یکپارچگی.** <span dir='ltr'>`@cache_page`</span>، <span dir='ltr'>Session Storage</span>، و کش دستی، همه با یک API کار می‌کنند.

**مزیت سوم — تعویض‌پذیری.** امروز Redis، فردا LocMem، پس‌فردا Memcached. **بدون تغییر کد.**

---

## 📖 بخش ۲: <span dir='ltr'>`redis`</span> خام vs <span dir='ltr'>`django-redis`</span> — تفاوت چیست؟

<div align='right' dir='rtl'>

### <span dir='rtl'>`redis` خام (درس ۱۲)</span>

</div>

```python
import redis
r = redis.Redis(host="localhost", port=6379, db=2, decode_responses=True)
r.setex("products:list", 60, json.dumps(products))
cached = r.get("products:list")
```

**این چی کار می‌کند؟** مستقیم به Redis وصل می‌شود، خودت کلید و JSON و TTL را مدیریت می‌کنی.

**مشکل:** جنگو نمی‌داند این کش وجود دارد. <span dir='ltr'>`@cache_page`</span> کار نمی‌کند. Session در Redis کار نمی‌کند.

<div align='right' dir='rtl'>

### <span dir='rtl'>`django-redis` (درس ۱۳ — همین درس)</span>

</div>

```python
from django.core.cache import cache
cache.set("products:list", products, timeout=60)
cached = cache.get("products:list")
```

**این چی کار می‌کند؟** `cache` یک **شیء سراسری جنگو** است که می‌داند کش کجاست (طبق `CACHES` در settings). خودش کلید می‌سازد، خودش JSON می‌کند، خودش TTL می‌دهد.

**مزیت:** <span dir='ltr'>`@cache_page`</span>، <span dir='ltr'>Session</span>، و بقیه‌ی قابلیت‌های جنگو، **همه با همون `cache` کار می‌کنند**.

### جدول مقایسه

<div align='center' dir='rtl'>

| ویژگی |<span dir='rtl'> `redis` خام </span>| <span dir='ltr'>`django-redis`</span> |
|-------|-------------|-----------------|
|<span dir='rtl'> اتصال </span>|<span dir='rtl'> دستی </span>|<span dir='rtl'> خودکار (طبق `CACHES`) </span>|
|<span dir='rtl'> کلید </span>|<span dir='rtl'> خودت می‌سازی </span>|<span dir='rtl'> خودکار (با `KEY_PREFIX` و version) </span>|
| <span dir='ltr'>Serialize</span> |<span dir='rtl'> خودت JSON می‌کنی </span>|<span dir='rtl'> خودکار (با pickle) </span>|
| <span dir='ltr'>`@cache_page`</span> | ❌ | ✅ |
| <span dir='ltr'>Session Storage</span> | ❌ | ✅ |
|<span dir='rtl'> تعویض backend </span>|<span dir='rtl'> کد را عوض کن </span>|<span dir='rtl'> فقط `CACHES` را عوض کن </span>|

</div>

**نتیجه:** برای پروژه‌های واقعی، **همیشه `django-redis`** استفاده کن. `redis` خام فقط برای کارهای خاص (مثل صف Celery) مناسب است.

---

## 📖 بخش ۳: `CACHES` در `settings.py` — قلب تنظیمات

### ساختار کلی

<div align='right' dir='rtl'>

<span dir='rtl'>`CACHES` یک **دیکشنری** است. هر کلید آن، یک **alias** (نام مستعار) است. هر alias، یک **بک‌اند** (روش ذخیره) تعریف می‌کند.</span>

</div>

```python
CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": "redis://127.0.0.1:6379/2",
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
        },
        "KEY_PREFIX": "newsapp",
        "TIMEOUT": 300,
    },
}
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`CACHES = {`</span> |<span dir='rtl'> «دیکشنری کش‌ها را باز کن». جنگو دقیقاً دنبال دیکشنری با این اسم می‌گردد. </span>|
| <span dir='ltr'>`"default": {`</span> |<span dir='rtl'> **«بک‌اند پیش‌فرض».** هر وقت کدی <span dir='ltr'>`cache.set(...)`</span> یا <span dir='ltr'>`cache.get(...)`</span> بزند، از این بک‌اند استفاده می‌شود. <span dir='ltr'>`"default"`</span> یک اسم ثابت است — جنگو دقیقاً دنبال <span dir='ltr'>`"default"`</span> می‌گردد. </span>|
| <span dir='ltr'>`"BACKEND": "django_redis.cache.RedisCache"`</span> |<span dir='rtl'> **«نوع بک‌اند».** یعنی «کش من Redis است، با استفاده از پکیج `django-redis`». مسیر کامل کلاس. </span>|
| <span dir='ltr'>`"LOCATION": "redis://127.0.0.1:6379/2"`</span> |<span dir='rtl'> **«آدرس Redis».** <span dir='ltr'>`redis://`</span> پروتکل، `127.0.0.1` همان کامپیوتر، `6379` پورت، <span dir='ltr'>`/2`</span> **دیتابیس شماره ۲**. یادت هست از درس ۳ گفتیم <span dir='ltr'>Redis</span> ۱۶ دیتابیس دارد؟ DB 0 صف، DB 1 نتیجه، **DB 2 کش**. </span>|
| <span dir='ltr'>`"OPTIONS": {`</span> |<span dir='rtl'> «تنظیمات اضافی». </span>|
| <span dir='ltr'>`"CLIENT_CLASS": "django_redis.client.DefaultClient"`</span> |<span dir='rtl'> **«کلاینت اتصال».** یعنی «از کلاینت پیش‌فرض `django-redis` استفاده کن». این کلاینت کار <span dir='ltr'>connection pooling</span>، <span dir='ltr'>retry</span>، و ... را انجام می‌دهد. </span>|
| <span dir='ltr'>`},`</span> |<span dir='rtl'> پایان OPTIONS. </span>|
| <span dir='ltr'>`"KEY_PREFIX": "newsapp"`</span> |<span dir='rtl'> **«پیشوند کلیدها».** هر کلیدی که در Redis ذخیره می‌شود، با <span dir='ltr'>`newsapp:`</span> شروع می‌شود. **چرا؟** چون اگه چند اپ روی همون Redis کار کنند، کلیدها قاطی نمی‌شوند. مثلاً <span dir='ltr'>`newsapp:1:article:detail:2`</span> (پیشوند <span dir='ltr'>`newsapp:1:`</span> که `1` نسخه است). </span>|
| <span dir='ltr'>`"TIMEOUT": 300`</span> |<span dir='rtl'> **«TTL پیش‌فرض: ۳۰۰ ثانیه (۵ دقیقه)».** هر کلیدی که `timeout` جدا نده، ۵ دقیقه زنده می‌ماند. </span>|
| <span dir='ltr'>`}`</span> |<span dir='rtl'> پایان <span dir='ltr'>`"default"`</span>. </span>|
| <span dir='ltr'>`}`</span> |<span dir='rtl'> پایان <span dir='ltr'>`CACHES`</span>. </span>|

</div>

### چند بک‌اند — چرا؟

**می‌شود چند بک‌اند تعریف کرد** و بین‌شان سوییچ کرد. مثلاً:

```python
CACHES = {
    "default": { ... Redis ... },
    "local": { ... LocMem ... },
    "fast": { ... Redis با TTL کوتاه ... },
}
```

هر alias را با <span dir='ltr'>`caches["alias"]`</span> صدا می‌زنیم:

```python
from django.core.cache import caches

caches["default"].set("key", "value")
caches["local"].set("key", "value")
```

**کاربرد:** بعضی داده‌ها نیاز به کش طولانی (Redis) دارن، بعضی فقط چند ثانیه (LocMem). این‌طوری هر داده را به بک‌اند مناسب می‌فرستی.

### چرا `LocMem`؟

<div align='right' dir='rtl'>

<span dir='rtl'><span dir='ltr'>**LocMemCache**</span> = Local Memory Cache. داده را در **RAM خود پروسه‌ی پایتون** ذخیره می‌کند.</span>

</div>

**مزیت:** خیلی سریع.
**عیب:** فقط در همون پروسه در دسترس است. اگه ۴ Worker جنگو داشته باشی، هر کدام کش جداگانه دارند.

**کاربرد:** برای کش‌های بسیار کوتاه‌مدت که فقط برای یک پروسه مهم‌اند (مثلاً rate limiting در یک پروسه).

---

## 📖 بخش ۴: <span dir='ltr'>`@cache_page`</span> — کش کل ویو

### کش کل ویو چیست؟

یعنی: **کل HTML خروجی یه ویو، به مدت N ثانیه ذخیره می‌شه. هر درخواست بعدی، همون HTML برمی‌گرده بدون اجرای ویو.**

### مثال روزمره

تصور کن یه صفحه‌ی وب داری که هر بار که لود می‌شه، یه عکس بزرگ از سرور می‌کشه. هر بار ۲ ثانیه طول می‌کشه.

**با <span dir='ltr'>`@cache_page`</span>:** اولین بار ۲ ثانیه، بارهای بعدی ۰.۰۱ ثانیه. **چون HTML ذخیره شده و دیگه از سرور عکس نمی‌خواد.**

### چطور استفاده می‌شود؟

```python
from django.views.decorators.cache import cache_page

@cache_page(60)
def my_view(request):
    ...
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from django.views.decorators.cache import cache_page`</span> |<span dir='rtl'> «دکوراتور `cache_page` را از جنگو بیاور». </span>|
| <span dir='ltr'>`@cache_page(60)`</span> |<span dir='rtl'> **«این ویو را ۶۰ ثانیه کش کن».** عدد داخل پرانتز، TTL است. </span>|
| <span dir='ltr'>`def my_view(request):`</span> |<span dir='rtl'> «تابع ویو». </span>|

</div>

**چیزی که اتفاق می‌افتد:**

<div align='right' dir='rtl'>

<span dir='rtl'>1. **اولین درخواست:** ویو اجرا می‌شود، HTML ساخته می‌شود، هم HTML به کاربر برگردانده می‌شود، **هم در کش ذخیره می‌شود**.</span> <br>
<span dir='rtl'>2. **درخواست دوم (تا ۶۰ ثانیه):** جنگو **قبل از اجرای ویو** چک می‌کند که آیا این URL در کش هست. **اگر هست، HTML رو برمی‌گرداند بدون اجرای ویو.**</span> <br>
<span dir='rtl'>3. **بعد از ۶۰ ثانیه:** کش منقضی می‌شود. درخواست بعدی، ویو را دوباره اجرا می‌کند.</span> <br>

</div>

### نکته‌ی مهم — <span dir='ltr'>`@cache_page`</span> کِی مناسب است؟

<div align='right' dir='rtl'>

<span dir='rtl'>• ✅ صفحات **عمومی** (کسی که لاگین نکرده)</span> <br>
<span dir='rtl'>• ✅ صفحات **بدون داده‌ی شخصی**</span> <br>
<span dir='rtl'>• ✅ صفحاتی که **برای همه یکسان** اند</span> <br>

</div>

**نامناسب:**

<p dir='rtl'>
• ❌ صفحات شخصی (<span dir='ltr'>dashboards</span>، <span dir='ltr'>profile</span>) <br>
• ❌ صفحاتی که به کوکی یا session وابسته‌اند <br>
• ❌ صفحاتی که هر لحظه تغییر می‌کنند
</p>

**راه‌حل برای صفحات شخصی:** <span dir='ltr'>`@vary_on_cookie`</span> رو اضافه کن (در پروژه استفاده کردیم).

---

## 📖 بخش ۵: `cache.get` و `cache.set` — کش دستی

### چرا کش دستی وقتی <span dir='ltr'>`@cache_page`</span> داریم؟

<div align='right' dir='rtl'>

<span dir='rtl'><span dir='ltr'>`@cache_page`</span> **کل HTML** رو کش می‌کنه. ولی گاهی فقط **یک بخش کوچک** رو می‌خوای کش کنی:</span>

</div>

<p dir='rtl'>
• یک لیست محصولات (نه کل صفحه) <br>
• نتیجه‌ی یک کوئری سنگین <br>
• پاسخ یک API خارجی
</p>

**برای این‌ها از `cache.get/set` استفاده می‌کنی.**

<div align='right' dir='rtl'>

### <span dir='rtl'>API پایه</span>

</div>

```python
from django.core.cache import cache

# ذخیره
cache.set("key", value, timeout=300)

# خواندن
value = cache.get("key")   # اگه نبود، None

# حذف
cache.delete("key")

# چک کردن وجود
cache.has_key("key")   # یا: cache.get("key") is not None
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from django.core.cache import cache`</span> |<span dir='rtl'> «شیء سراسری `cache` را از جنگو بیاور». `cache` به بک‌اند `"default"` وصل است. </span>|
| <span dir='ltr'>`cache.set("key", value, timeout=300)`</span> |<span dir='rtl'> «کلید `key` را با مقدار `value` به مدت ۳۰۰ ثانیه ذخیره کن». </span>|
| <span dir='ltr'>`cache.get("key")`</span> |<span dir='rtl'> «مقدار کلید `key` را بگیر». اگه نبود، `None`. </span>|
| <span dir='ltr'>`cache.delete("key")`</span> |<span dir='rtl'> «کلید را پاک کن». برای invalidation. </span>|
| <span dir='ltr'>`cache.has_key("key")`</span> |<span dir='rtl'> «آیا کلید وجود دارد؟» در <span dir='ltr'>Django 4+</span> به `cache.has_key` تغییر نام داد از `cache.has_key`. </span>|

</div>

### الگوی Cache-Aside (کش دستی)

```python
cached = cache.get("my_key")
if cached is not None:
    data = cached           # Cache Hit
else:
    data = fetch_from_db()  # Cache Miss
    cache.set("my_key", data, timeout=300)
```

**این الگو رو در درس بعد (۱۴) کامل توضیح می‌دیم.**

---

## 📖 بخش ۶: `KEY_PREFIX` و Cache Versioning

### چرا `KEY_PREFIX` لازم است؟

اگه چند اپ روی همون Redis کار کنند:

<div align='right' dir='rtl'>

<span dir='rtl'>• اپ `news` کلید `article:1` می‌سازد</span> <br>
<span dir='rtl'>• اپ `shop` هم کلید `article:1` می‌سازد</span> <br>
<span dir='rtl'>• **تداخل!** یکی داده‌ی دیگری را overwrite می‌کند.</span> <br>

</div>

**راه‌حل:** `KEY_PREFIX`. با <span dir='ltr'>`KEY_PREFIX = "newsapp"`</span>:

<div align='right' dir='rtl'>

<span dir='rtl'>• اپ `news` کلید `newsapp:article:1` می‌سازد</span> <br>
<span dir='rtl'>• اپ `shop` کلید `shopapp:article:1` می‌سازد</span> <br>
<span dir='rtl'>• **هیچ تداخلی نیست.**</span> <br>

</div>

<div align='right' dir='rtl'>

### Cache Versioning

</div>

جنگو به‌طور پیش‌فرض یک **شماره نسخه** هم به کلید اضافه می‌کند:

```
final_key = f"{KEY_PREFIX}:{VERSION}:{user_key}"
```

مثلاً:

```
newsapp:1:article:detail:2
```

`1` = نسخه‌ی پیش‌فرض. اگه `VERSION = 2` بذاری، همه‌ی کلیدهای قدیمی **نامعتبر می‌شوند** (بدون نیاز به پاک کردن دستی). این یه روش سریع برای invalidation کلیه.

### مثال

```python
cached = cache.get("article:1")
# کلید واقعی در Redis: newsapp:1:article:1
```

**فایده:** وقتی بخوای نسخه‌ی کل کش رو عوض کنی، فقط `VERSION` رو عوض کن. کلیدهای قدیمی خودکار نادیده گرفته می‌شوند و منقضی می‌شوند.

---

## 📖 بخش ۷: Session Storage در Redis

<div align='right' dir='rtl'>

### <span dir='rtl'>Session چیست؟</span>

</div>

تصور کن وارد یه سایت می‌شی، لاگین می‌کنی. حالا صفحات بعدی رو باز می‌کنی. **سایت چطور می‌فهمد که تو لاگین هستی؟**

**جواب:** Session. یک **شناسه (session_id)** در کوکی مرورگر ذخیره می‌شه. سایت با اون شناسه، اطلاعات نشست (کاربر، سبد خرید، ...) رو از **جایی** می‌خونه.

### آن «جایی» کجاست؟

**پیش‌فرض جنگو:** دیتابیس. یه جدول به اسم `django_session` که هر درخواست، یه کوئری به دیتابیس می‌زنه.

**مشکل:** دیتابیس کند می‌شه. هر کلیک، یه کوئری.

**راه‌حل:** Session در Redis. **سریع مثل برق.**

### تنظیم در `settings.py`

```python
SESSION_ENGINE = "django.contrib.sessions.backends.cache"
SESSION_CACHE_ALIAS = "default"
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`SESSION_ENGINE = "django.contrib.sessions.backends.cache"`</span> |<span dir='rtl'> **«موتور Session: کش».** به‌جای دیتابیس، از کش استفاده کن. </span>|
| <span dir='ltr'>`SESSION_CACHE_ALIAS = "default"`</span> |<span dir='rtl'> **«کدام alias؟ `default`».** یعنی از بک‌اند <span dir='ltr'>`"default"`</span> (که Redis است) استفاده کن. </span>|

</div>

### گزینه‌های دیگر Session Engine

<div align='center' dir='rtl'>

| Engine | کجا ذخیره می‌شود |
|---------|-------------------|
| <span dir='ltr'>`django.contrib.sessions.backends.db`</span> |<span dir='rtl'> دیتابیس (پیش‌فرض) </span>|
| <span dir='ltr'>`django.contrib.sessions.backends.cache`</span> |<span dir='rtl'> کش (Redis) </span>|
| <span dir='ltr'>`django.contrib.sessions.backends.cached_db`</span> |<span dir='rtl'> هر دو (کش + دیتابیس) </span>|
| <span dir='ltr'>`django.contrib.sessions.backends.signed_cookies`</span> |<span dir='rtl'> کوکی (رمزنگاری‌شده) </span>|

</div>

**توصیه:** <span dir='ltr'>`cache`</span> (Redis) یا <span dir='ltr'>`cached_db`</span> برای production.

---

## 📖 بخش ۸: Cache Invalidation — پاک کردن کش

### مشکل

تصور کن مقاله‌ای رو کش کردی. بعد ادمین مقاله رو ویرایش کرد. **کاربر همچنان نسخه‌ی قدیمی رو می‌بینه**، چون کش پاک نشده.

### راه‌حل

**هر وقت داده تغییر کرد، کشش رو پاک کن.**

```python
def article_edit(request, article_id):
    article = get_object_or_404(Article, id=article_id)
    if request.method == "POST":
        article.title = request.POST.get("title")
        article.save()
        
        # پاک کردن کش این مقاله
        cache.delete(f"article:detail:{article_id}")
```

**تشریح:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`cache.delete(f"article:detail:{article_id}")`</span> |<span dir='rtl'> **«کش این مقاله را پاک کن».** دفعه‌ی بعدی که `cache.get` بزنی، `None` می‌گیری (Cache Miss) و از دیتابیس می‌خونی. </span>|

</div>

### سه استراتژی Invalidation

**استراتژی ۱ — TTL کوتاه:** فقط TTL بذار (مثلاً ۵ دقیقه). بعد از ۵ دقیقه، خودکار پاک می‌شود. **ساده، ولی داده تا ۵ دقیقه کهنه است.**

**استراتژی ۲ — حذف صریح:** بعد از هر تغییر، `cache.delete(key)`. **دقیق، ولی باید همه‌جا یادت باشه.**

**استراتژی ۳ — نسخه‌گذاری:** `CACHE_VERSION` رو عوض کن. **همه‌ی کلیدها نامعتبر می‌شوند. ساده برای تغییرات کلی.**

**در این پروژه از استراتژی ۲ استفاده کردیم** (در `article_edit`).

---

## 🧪 بخش ۹: تشریح خط‌به‌خط کدهای پروژه ۱۳

قبل از شروع:

> **این بخش، قلب درس است.** هر خط را کامل، ساده و شفاف توضیح می‌دهم.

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
| <span dir='ltr'>`Django==5.0.6`</span> |<span dir='rtl'> «جنگو، دقیقاً ۵.۰.۶». </span>|
| <span dir='ltr'>`django-redis==5.4.0`</span> |<span dir='rtl'> **«پکیج `django-redis`، دقیقاً ۵.۴.۰».** این پکیج رسمی جنگو برای Redis Cache است. </span>|
| <span dir='ltr'>`redis>=6.1.0`</span> |<span dir='rtl'> «کلاینت ردیس، حداقل ۶.۱.۰». `django-redis` بهش نیاز داره. </span>|
| <span dir='ltr'>`packaging==24.2`</span> |<span dir='rtl'> «پکیج کمکی برای مقایسه نسخه‌ها». </span>|

</div>

**نکته:** در پروژه ۱۲ فقط `redis` داشتیم. اینجا `django-redis` هم اضافه شد.

**تکرار عمدی از درس‌های ۳ تا ۱۲:** این فایل مثل لیست خریده.

---

### 🔹 فایل `config/settings.py` — تغییرات

**تغییر ۱:** <span dir='ltr'>`"news",`</span> را به `INSTALLED_APPS` اضافه کن.

```python
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "news",   # ← اضافه کن
]
```

**تشریح:** «ای جنگو، یک اپ جدید به اسم `news` داریم. راهش بنداز». بدون این خط، جنگو اپ را نمی‌شناسد.

**تکرار عمدی از درس‌های ۳ تا ۱۲.**

**تغییر ۲:** در انتهای فایل:

```python
# ===== Django Cache Framework =====
CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": "redis://127.0.0.1:6379/2",
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
        },
        "KEY_PREFIX": "newsapp",
        "TIMEOUT": 300,
    },
    "local": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        "LOCATION": "newsapp-local",
    },
}

# ===== Session Storage in Redis =====
SESSION_ENGINE = "django.contrib.sessions.backends.cache"
SESSION_CACHE_ALIAS = "default"
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`CACHES = {`</span> |<span dir='rtl'> «دیکشنری کش‌ها را باز کن». </span>|
| <span dir='ltr'>`"default": {`</span> |<span dir='rtl'> **«بک‌اند پیش‌فرض».** هر وقت <span dir='ltr'>`cache.set()`</span> یا <span dir='ltr'>`cache.get()`</span> بزنی (بدون alias)، از این استفاده می‌شود. </span>|
| <span dir='ltr'>`"BACKEND": "django_redis.cache.RedisCache"`</span> |<span dir='rtl'> «نوع: Redis Cache از پکیج `django-redis`». </span>|
| <span dir='ltr'>`"LOCATION": "redis://127.0.0.1:6379/2"`</span> |<span dir='rtl'> «آدرس: Redis روی همین کامپیوتر، **DB 2**». </span>|
| <span dir='ltr'>`"OPTIONS": {`</span> |<span dir='rtl'> «تنظیمات اضافی». </span>|
| <span dir='ltr'>`"CLIENT_CLASS": "django_redis.client.DefaultClient"`</span> |<span dir='rtl'> «کلاینت پیش‌فرض `django-redis`». </span>|
| <span dir='ltr'>`},`</span> |<span dir='rtl'> پایان OPTIONS. </span>|
| <span dir='ltr'>`"KEY_PREFIX": "newsapp"`</span> |<span dir='rtl'> **«پیشوند کلیدها».** همه‌ی کلیدها با <span dir='ltr'>`newsapp:`</span> شروع می‌شوند. جلوگیری از تداخل. </span>|
| <span dir='ltr'>`"TIMEOUT": 300`</span> |<span dir='rtl'> «TTL پیش‌فرض: ۳۰۰ ثانیه». </span>|
| <span dir='ltr'>`},`</span> |<span dir='rtl'> پایان <span dir='ltr'>`"default"`</span>. </span>|
| <span dir='ltr'>`"local": {`</span> |<span dir='rtl'> **«بک‌اند دوم».** برای مقایسه. </span>|
| <span dir='ltr'>`"BACKEND": "django.core.cache.backends.locmem.LocMemCache"`</span> |<span dir='rtl'> «نوع: <span dir='ltr'>LocMemCache</span> (RAM پروسه)». </span>|
| <span dir='ltr'>`"LOCATION": "newsapp-local"`</span> |<span dir='rtl'> «اسم مجازی (برای LocMem الزامی نیست، ولی جنگو ازش استفاده می‌کنه)». </span>|
| <span dir='ltr'>`},`</span> |<span dir='rtl'> پایان <span dir='ltr'>`"local"`</span>. </span>|
| <span dir='ltr'>`}`</span> |<span dir='rtl'> پایان `CACHES`. </span>|
| <span dir='ltr'>`SESSION_ENGINE = "django.contrib.sessions.backends.cache"`</span> |<span dir='rtl'> **«Session در کش، نه دیتابیس».** </span>|
| <span dir='ltr'>`SESSION_CACHE_ALIAS = "default"`</span> |<span dir='rtl'> «از بک‌اند <span dir='ltr'>`"default"`</span> (Redis) استفاده کن». </span>|

</div>

**تکرار عمدی از درس ۳:** <span dir='ltr'>Redis</span> 16 دیتابیس دارد. DB 0 صف، DB 1 نتیجه، DB 2 کش. همین.

---

### 🔹 فایل `config/urls.py`

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("news/", include("news.urls")),
]
```

**تشریح:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from django.contrib import admin`</span> |<span dir='rtl'> «پنل مدیریت». </span>|
| <span dir='ltr'>`from django.urls import path, include`</span> |<span dir='rtl'> «`path` برای مسیر، `include` برای اپ دیگر». </span>|
| <span dir='ltr'>`path("admin/", admin.site.urls)`</span> |<span dir='rtl'> «<span dir='ltr'>`/admin/`</span> ← پنل». </span>|
| <span dir='ltr'>`path("news/", include("news.urls"))`</span> |<span dir='rtl'> «<span dir='ltr'>`/news/`</span> ← URLهای اپ news». </span>|

</div>

**تکرار عمدی از درس‌های ۳ تا ۱۲.**

---

### 🔹 فایل `news/apps.py`

```python
from django.apps import AppConfig


class NewsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "news"
```

**تشریح:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from django.apps import AppConfig`</span> |<span dir='rtl'> «کلاس پایه‌ی تنظیمات اپ». </span>|
| <span dir='ltr'>`class NewsConfig(AppConfig):`</span> |<span dir='rtl'> «کلاس تنظیمات اپ `news`». </span>|
| <span dir='ltr'>`default_auto_field = "django.db.models.BigAutoField"`</span> |<span dir='rtl'> «نوع پیش‌فرض PK». </span>|
| <span dir='ltr'>`name = "news"`</span> |<span dir='rtl'> «اسم اپ». </span>|

</div>

**تکرار عمدی از درس‌های ۹، ۱۰، ۱۱، ۱۲.**

---

### 🔹 فایل `news/models.py`

```python
from django.db import models


class Article(models.Model):
    title = models.CharField(max_length=200)
    body = models.TextField()
    category = models.CharField(max_length=100)
    view_count = models.IntegerField(default=0)
    published_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-published_at"]

    def __str__(self):
        return self.title
```

**تشریح:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from django.db import models`</span> |<span dir='rtl'> «ابزار جدول». </span>|
| <span dir='ltr'>`class Article(models.Model):`</span> |<span dir='rtl'> «جدول `Article`». </span>|
| <span dir='ltr'>`title = models.CharField(max_length=200)`</span> |<span dir='rtl'> «عنوان: متن حداکثر ۲۰۰». </span>|
| <span dir='ltr'>`body = models.TextField()`</span> |<span dir='rtl'> «متن: `TextField` برای متن بلند». </span>|
| <span dir='ltr'>`category = models.CharField(max_length=100)`</span> |<span dir='rtl'> «دسته‌بندی». </span>|
| <span dir='ltr'>`view_count = models.IntegerField(default=0)`</span> |<span dir='rtl'> «تعداد بازدید، پیش‌فرض صفر». </span>|
| <span dir='ltr'>`published_at = models.DateTimeField(auto_now_add=True)`</span> |<span dir='rtl'> «زمان انتشار، خودکار، فقط یک بار هنگام ساخت». </span>|
| <span dir='ltr'>`updated_at = models.DateTimeField(auto_now=True)`</span> |<span dir='rtl'> **«زمان آخرین ویرایش، خودکار، هر بار <span dir='ltr'>`save()`</span>».** تفاوت با <span dir='ltr'>`auto_now_add`</span>: <span dir='ltr'>`auto_now`</span> هر <span dir='ltr'>`save()`</span> رو آپدیت می‌کنه. </span>|
| <span dir='ltr'>`class Meta: ordering = ["-published_at"]`</span> |<span dir='rtl'> «ترتیب پیش‌فرض: جدیدترین اول». </span>|
| <span dir='ltr'>`def __str__(self): return self.title`</span> |<span dir='rtl'> «نمایش: عنوان». </span>|

</div>

**تکرار عمدی از درس‌های ۵، ۶، ۹، ۱۰، ۱۱، ۱۲.**

---

### 🔹 فایل `news/views.py` — قلب درس

```python
from django.core.cache import cache, caches
from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.cache import cache_page
from django.views.decorators.vary import vary_on_cookie

from .models import Article
```

**تشریح importها:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from django.core.cache import cache, caches`</span> |<span dir='rtl'> **«`cache` = شیء سراسری بک‌اند <span dir='ltr'>`default`</span>، <span dir='ltr'>`caches`</span> = دسترسی به همه بک‌اندها». </span>|
| <span dir='ltr'>`from django.http import JsonResponse`</span> |<span dir='rtl'> «پاسخ JSON». </span>|
| <span dir='ltr'>`from django.shortcuts import render, get_object_or_404, redirect`</span> |<span dir='rtl'> «`render` نمایش، <span dir='ltr'>`get_object_or_404`</span> گرفتن یا 404، <span dir='ltr'>`redirect`</span> انتقال». </span>|
| <span dir='ltr'>`from django.views.decorators.cache import cache_page`</span> |<span dir='rtl'> **«دکوراتور <span dir='ltr'>`@cache_page`</span>».** </span>|
| <span dir='ltr'>`from django.views.decorators.vary import vary_on_cookie`</span> |<span dir='rtl'> «دکوراتور <span dir='ltr'>`@vary_on_cookie`</span> برای کش بر اساس کوکی». </span>|
| <span dir='ltr'>`from .models import Article`</span> |<span dir='rtl'> «مدل». </span>|

</div>

**ثابت‌ها:**

```python
ARTICLE_CACHE_TTL = 300
LIST_CACHE_TTL = 60
```

**تشریح:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`ARTICLE_CACHE_TTL = 300`</span> |<span dir='rtl'> «TTL مقاله: ۳۰۰ ثانیه (۵ دقیقه)». </span>|
| <span dir='ltr'>`LIST_CACHE_TTL = 60`</span> |<span dir='rtl'> «TTL لیست: ۶۰ ثانیه». کوتاه‌تر، چون لیست سریع‌تر تغییر می‌کند. </span>|

</div>

**تابع کمکی <span dir='ltr'>`_article_cache_key`</span>:**

```python
def _article_cache_key(article_id):
    return f"article:detail:{article_id}"
```

**تشریح:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`def _article_cache_key(article_id):`</span> |<span dir='rtl'> «تابع کمکی برای ساخت کلید کش مقاله». `_` یعنی «داخلی». </span>|
| <span dir='ltr'>`return f"article:detail:{article_id}"`</span> |<span dir='rtl'> **«کلید مثل <span dir='ltr'>`article:detail:5`</span>».** <span dir='ltr'>`{article_id}`</span> با شماره مقاله جایگزین می‌شود. الگو: `موضوع:نوع:شناسه`. </span>|

</div>

**نکته:** کلید نهایی در <span dir='ltr'>Redis</span> <span dir='ltr'>`newsapp:1:article:detail:5`</span> است (<span dir='ltr'>`newsapp`</span> از <span dir='ltr'>`KEY_PREFIX`</span>، <span dir='ltr'>`1`</span> نسخه، بقیه <span dir='ltr'>`user_key`</span>).

**ویو `article_list` — با <span dir='ltr'>`@cache_page`</span>:**

```python
@cache_page(LIST_CACHE_TTL)
def article_list(request):
    articles = Article.objects.all()[:20]
    return render(request, "news/list.html", {"articles": articles})
```

**تشریح:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`@cache_page(LIST_CACHE_TTL)`</span> |<span dir='rtl'> **«کل HTML این ویو را ۶۰ ثانیه کش کن».** </span>|
| <span dir='ltr'>`def article_list(request):`</span> |<span dir='rtl'> «ویو لیست». </span>|
| <span dir='ltr'>`articles = Article.objects.all()[:20]`</span> |<span dir='rtl'> «۲۰ مقاله‌ی اول». </span>|
| <span dir='ltr'>`return render(...)`</span> |<span dir='rtl'> «قالب را رندر کن». </span>|

</div>

**ویو `article_detail` — با `cache.get/set`:**

```python
def article_detail(request, article_id):
    cache_key = _article_cache_key(article_id)

    cached = cache.get(cache_key)
    if cached:
        source = "cache"
        article_data = cached
    else:
        article = get_object_or_404(Article, id=article_id)
        article.view_count += 1
        article.save(update_fields=["view_count"])

        article_data = {
            "id": article.id,
            "title": article.title,
            "body": article.body,
            "category": article.category,
            "view_count": article.view_count,
            "updated_at": article.updated_at.isoformat(),
        }
        cache.set(cache_key, article_data, timeout=ARTICLE_CACHE_TTL)
        source = "database"

    if request.headers.get("Accept") == "application/json":
        return JsonResponse({"source": source, **article_data})

    return render(request, "news/detail.html", {
        "article": article_data,
        "source": source,
        "ttl": ARTICLE_CACHE_TTL,
    })
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`def article_detail(request, article_id):`</span> |<span dir='rtl'> «ویو جزئیات». `article_id` از URL می‌آید. </span>|
| <span dir='ltr'>`cache_key = _article_cache_key(article_id)`</span> |<span dir='rtl'> «کلید کش را بساز». </span>|
| <span dir='ltr'>`cached = cache.get(cache_key)`</span> |<span dir='rtl'> **«از کش بخوان».** اگه نبود، `None`. </span>|
| <span dir='ltr'>`if cached:`</span> |<span dir='rtl'> **«اگه کش خالی نبود»** (Cache Hit). </span>|
| <span dir='ltr'>`source = "cache"`</span> |<span dir='rtl'> «علامت: از کش». برای نمایش در UI. </span>|
| <span dir='ltr'>`article_data = cached`</span> |<span dir='rtl'> «مستقیم از کش». </span>|
| <span dir='ltr'>`else:`</span> |<span dir='rtl'> **«اگه کش خالی بود»** (Cache Miss). </span>|
| <span dir='ltr'>`article = get_object_or_404(Article, id=article_id)`</span> |<span dir='rtl'> «مقاله را از دیتابیس بگیر، اگه نبود 404». </span>|
| <span dir='ltr'>`article.view_count += 1`</span> |<span dir='rtl'> «بازدید را ۱ زیاد کن». </span>|
| <span dir='ltr'>`article.save(update_fields=["view_count"])`</span> |<span dir='rtl'> «فقط ستون `view_count` را ذخیره کن». بهینه‌تر. </span>|
| <span dir='ltr'>`article_data = {...}`</span> |<span dir='rtl'> «داده را به‌شکل دیکشنری دربیار». **چرا دیکشنری و نه شیء `Article`؟** چون می‌خوایم در کش ذخیره کنیم، و اشیاء پیچیده‌ی جنگو رو نمی‌شه مستقیم کش کرد. </span>|
| <span dir='ltr'>`"updated_at": article.updated_at.isoformat()`</span> |<span dir='rtl'> **«زمان آخرین ویرایش به‌شکل رشته».** <span dir='ltr'>`.isoformat()`</span> یعنی «فرمت ISO 8601» مثل <span dir='ltr'>`2025-12-05T15:30:00`</span>. برای ذخیره در کش، رشته لازم است. </span>|
| <span dir='ltr'>`cache.set(cache_key, article_data, timeout=ARTICLE_CACHE_TTL)`</span> |<span dir='rtl'> **«در کش ذخیره کن با TTL».** </span>|
| <span dir='ltr'>`source = "database"`</span> |<span dir='rtl'> «علامت: از دیتابیس». </span>|
| <span dir='ltr'>`if request.headers.get("Accept") == "application/json":`</span> |<span dir='rtl'> «اگه کاربر JSON خواست...». </span>|
| <span dir='ltr'>`return JsonResponse({"source": source, **article_data})`</span> |<span dir='rtl'> «...پاسخ JSON برگردون». <span dir='ltr'>`**article_data`</span> یعنی «همه‌ی کلیدهای `article_data` را هم اضافه کن». </span>|
| <span dir='ltr'>`return render(request, "news/detail.html", {...})`</span> |<span dir='rtl'> «وگرنه قالب HTML». </span>|

</div>

**ویو `article_edit` — با invalidation:**

```python
def article_edit(request, article_id):
    article = get_object_or_404(Article, id=article_id)

    if request.method == "POST":
        article.title = request.POST.get("title", article.title)
        article.body = request.POST.get("body", article.body)
        article.save()

        cache.delete(_article_cache_key(article.id))

        return redirect("detail", article_id=article.id)

    return render(request, "news/detail.html", {
        "article": {...},
        "source": "database (edit mode)",
        "ttl": ARTICLE_CACHE_TTL,
        "edit_mode": True,
    })
```

**تشریح:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`def article_edit(request, article_id):`</span> |<span dir='rtl'> «ویو ویرایش». </span>|
| <span dir='ltr'>`article = get_object_or_404(Article, id=article_id)`</span> |<span dir='rtl'> «مقاله را بگیر». </span>|
| <span dir='ltr'>`if request.method == "POST":`</span> |<span dir='rtl'> «اگه فرم ارسال شد». </span>|
| <span dir='ltr'>`article.title = request.POST.get("title", article.title)`</span> |<span dir='rtl'> «عنوان جدید، اگه نبود قبلی». </span>|
| <span dir='ltr'>`article.body = request.POST.get("body", article.body)`</span> |<span dir='rtl'> «متن جدید». </span>|
| <span dir='ltr'>`article.save()`</span> |<span dir='rtl'> «ذخیره در دیتابیس». </span>|
| <span dir='ltr'>**`cache.delete(_article_cache_key(article.id))`**</span> |<span dir='rtl'> **«کش این مقاله را پاک کن».** این همون **Cache Invalidation** است. </span>|
| <span dir='ltr'>`return redirect("detail", article_id=article.id)`</span> |<span dir='rtl'> «برو به صفحه‌ی جزئیات». </span>|

</div>

**ویو `cache_stats` — نمایش وضعیت:**

```python
def cache_stats(request):
    stats = {}

    for alias in ["default", "local"]:
        c = caches[alias]
        c.set("ping", "pong", timeout=10)
        stats[alias] = {
            "backend": str(type(c)),
            "ping_result": c.get("ping"),
        }

    try:
        import redis
        r = redis.Redis(host="127.0.0.1", port=6379, db=2, decode_responses=True)
        r.ping()
        keys = r.keys("newsapp:*")
        stats["redis"] = {
            "connected": True,
            "key_count": len(keys),
            "sample_keys": keys[:10],
        }
    except Exception as e:
        stats["redis"] = {"connected": False, "error": str(e)}

    return render(request, "news/cache_stats.html", {"stats": stats})
```

**تشریح:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`def cache_stats(request):`</span> |<span dir='rtl'> «ویو آمار». </span>|
| <span dir='ltr'>`stats = {}`</span> |<span dir='rtl'> «دیکشنری خالی برای ذخیره‌ی آمار». </span>|
| <span dir='ltr'>`for alias in ["default", "local"]:`</span> |<span dir='rtl'> «حلقه روی دو alias». </span>|
| <span dir='ltr'>`c = caches[alias]`</span> |<span dir='rtl'> **«بک‌اند با این alias را بگیر».** `caches` دیکشنریه که همه‌ی بک‌اندها رو نگه می‌داره. </span>|
| <span dir='ltr'>`c.set("ping", "pong", timeout=10)`</span> |<span dir='rtl'> «یه کلید تستی بذار». </span>|
| <span dir='ltr'>`stats[alias] = {...}`</span> |<span dir='rtl'> «اطلاعات بک‌اند رو ذخیره کن». </span>|
| <span dir='ltr'>`"backend": str(type(c))`</span> |<span dir='rtl'> «نوع کلاس بک‌اند». مثلاً <span dir='ltr'>`<class 'django_redis.cache.RedisCache'>`</span>. </span>|
| <span dir='ltr'>`"ping_result": c.get("ping")`</span> |<span dir='rtl'> «مقدار کلید تستی». اگه <span dir='ltr'>`"pong"`</span> بود، یعنی کار می‌کنه. </span>|
| <span dir='ltr'>`import redis`</span> |<span dir='rtl'> «`redis` خام رو هم برای بررسی مستقیم import کن». </span>|
| <span dir='ltr'>`r = redis.Redis(...)`</span> |<span dir='rtl'> «اتصال مستقیم به <span dir='ltr'>Redis</span> DB 2». </span>|
| <span dir='ltr'>`keys = r.keys("newsapp:*")`</span> |<span dir='rtl'> **«همه‌ی کلیدهای <span dir='ltr'>`newsapp:*`</span>».** `*` یعنی wildcard. </span>|
| <span dir='ltr'>`stats["redis"] = {...}`</span> |<span dir='rtl'> «اطلاعات Redis خام». </span>|
| <span dir='ltr'>`except Exception as e:`</span> |<span dir='rtl'> «اگه خطا داد (مثلاً Redis خاموش)». </span>|
| <span dir='ltr'>`return render(...)`</span> |<span dir='rtl'> «قالب». </span>|

</div>

**تکرار عمدی:** <span dir='ltr'>`try/except`</span>، <span dir='ltr'>`for`</span>، <span dir='ltr'>`return`</span>، <span dir='ltr'>`render`</span> — همه در درس‌های قبل توضیح داده شدند.

---

### 🔹 فایل `news/urls.py`

```python
from django.urls import path
from . import views

urlpatterns = [
    path("", views.article_list, name="list"),
    path("<int:article_id>/", views.article_detail, name="detail"),
    path("<int:article_id>/edit/", views.article_edit, name="edit"),
    path("cache/stats/", views.cache_stats, name="cache_stats"),
]
```

**تشریح:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from django.urls import path`</span> |<span dir='rtl'> «`path`». </span>|
| <span dir='ltr'>`from . import views`</span> |<span dir='rtl'> «views». </span>|
| <span dir='ltr'>`path("", views.article_list, name="list")`</span> |<span dir='rtl'> «<span dir='ltr'>`/news/`</span> ← لیست». </span>|
| <span dir='ltr'>`path("<int:article_id>/", views.article_detail, name="detail")`</span> |<span dir='rtl'> «<span dir='ltr'>`/news/<id>/`</span> ← جزئیات». <span dir='ltr'>`<int:article_id>`</span> یعنی «عدد صحیح». </span>|
| <span dir='ltr'>`path("<int:article_id>/edit/", views.article_edit, name="edit")`</span> |<span dir='rtl'> «<span dir='ltr'>`/news/<id>/edit/`</span> ← ویرایش». </span>|
| <span dir='ltr'>`path("cache/stats/", views.cache_stats, name="cache_stats")`</span> |<span dir='rtl'> «<span dir='ltr'>`/news/cache/stats/`</span> ← آمار». </span>|

</div>

**تکرار عمدی از درس‌های ۳ تا ۱۲.**

---

### 🔹 فایل `news/management/commands/seed_articles.py`

```python
from django.core.management.base import BaseCommand

from news.models import Article


class Command(BaseCommand):
    help = "Seed 10 news articles"

    def handle(self, *args, **options):
        if Article.objects.count() > 0:
            self.stdout.write(self.style.WARNING(
                f"Already {Article.objects.count()} articles. Skipping."
            ))
            return

        categories = ["Tech", "Sports", "Business", "World", "Health"]
        for i in range(1, 11):
            Article.objects.create(
                title=f"News Article #{i}",
                body=f"This is the body of article #{i}. " * 5,
                category=categories[i % len(categories)],
            )

        self.stdout.write(self.style.SUCCESS(
            f"Created {Article.objects.count()} articles"
        ))
```

**تشریح:** (تکرار کامل از درس ۱۲ — مدیریت دستور custom)

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`class Command(BaseCommand):`</span> |<span dir='rtl'> «کلاس دستور (اسم ثابت)». </span>|
| <span dir='ltr'>`def handle(self, *args, **options):`</span> |<span dir='rtl'> «متد اصلی». </span>|
| <span dir='ltr'>`if Article.objects.count() > 0: return`</span> |<span dir='rtl'> «اگه قبلاً مقاله هست، skip کن». </span>|
| <span dir='ltr'>`for i in range(1, 11):`</span> |<span dir='rtl'> «حلقه از ۱ تا ۱۰». </span>|
| <span dir='ltr'>`Article.objects.create(...)`</span> |<span dir='rtl'> «مقاله بساز». </span>|
| <span dir='ltr'>`body=f"..." * 5`</span> |<span dir='rtl'> «متن را ۵ بار تکرار کن» (برای متن بلند). </span>|
| <span dir='ltr'>`category=categories[i % len(categories)]`</span> |<span dir='rtl'> «دسته‌بندی چرخشی: <span dir='ltr'>`i % 5`</span> یعنی i بر ۵ بخش‌پذیر، از ۰ تا ۴». </span>|

</div>

---

### 🔹 قالب‌ها

<div align='right' dir='rtl'>

#### `templates/news/list.html`

</div>

```html
<h1>📰 News Articles</h1>
<div class="notice">
  <strong>💡 This page uses <code>@cache_page(60)</code>.</strong>
  The whole HTML response is cached for 60 seconds.
</div>

{% for article in articles %}
  <div class="article">
    <h3>
      <a href="{% url 'detail' article.id %}">{{ article.title }}</a>
      <span class="badge">{{ article.category }}</span>
    </h3>
    <small>Views: {{ article.view_count }} — Updated: {{ article.updated_at|date:"H:i:s" }}</small>
  </div>
{% empty %}
  <p>No articles yet. Run <code>python manage.py seed_articles</code></p>
{% endfor %}
```

**تشریح:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`<h1>📰 News Articles</h1>`</span> |<span dir='rtl'> «عنوان». </span>|
| <span dir='ltr'>`<div class="notice">`</span> |<span dir='rtl'> «جعبه اطلاعیه». </span>|
| <span dir='ltr'>`{% for article in articles %}`</span> |<span dir='rtl'> «حلقه روی مقالات». </span>|
| <span dir='ltr'>`<a href="{% url 'detail' article.id %}">`</span> |<span dir='rtl'> «لینک به جزئیات. <span dir='ltr'>`{% url 'detail' article.id %}`</span> آدرس را از نام URL می‌سازد». </span>|
| <span dir='ltr'>`{{ article.updated_at\|date:"H:i:s" }}`</span> |<span dir='rtl'> «فرمت زمان: ساعت:دقیقه:ثانیه». <span dir='ltr'>`\|date`</span> فیلتره. </span>|
| <span dir='ltr'>`{% empty %}`</span> |<span dir='rtl'> «اگه لیست خالی بود». </span>|
| <span dir='ltr'>`{% endfor %}`</span> |<span dir='rtl'> «پایان حلقه». </span>|

</div>

**تکرار عمدی از درس‌های ۶، ۷، ۹، ۱۰، ۱۲.**

---

## 🚀 بخش ۱۰: اجرا و تست

```powershell
cd projects/13-django-redis-cache
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_articles
python manage.py runserver
```

### تست‌ها

(همون ۵ تست که خودت انجام دادی)

---

## ✅ بخش ۱۱: چک‌لیست موفقیت

<div align='right' dir='rtl'>

<span dir='rtl'>• [ ] <span dir='ltr'>`memurai-cli ping`</span> ← `PONG`</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>`django-redis`</span> نصب شده</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>`@cache_page`</span> روی لیست کار می‌کنه</span> <br>
<span dir='rtl'>• [ ] Low-level cache: بار اول database، بار دوم cache</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>Edit</span> ← <span dir='ltr'>Save</span> ← بار بعد database</span> <br>
<span dir='rtl'>• [ ] Cache Stats هر دو backend رو `pong` نشون می‌ده</span> <br>
<span dir='rtl'>• [ ] Redis کلیدهای <span dir='ltr'>`newsapp:*`</span> رو نشون می‌ده</span> <br>

</div>

---

## 🧪 بخش ۱۲: عیب‌یابی

### مشکل ۱: `Error 10061 connecting to 127.0.0.1:6379`

**علت:** Redis خاموشه.

**راه‌حل:** `memurai-cli ping` ← اگه `PONG` نداد، روشن کن.

### مشکل ۲: `django-redis` نصب نیست

**علت:** `pip install` ناقص.

**راه‌حل:** `pip install -r requirements.txt` دوباره.

### مشکل ۳: <span dir='ltr'>`@cache_page`</span> کار نمی‌کنه

**علت:** `CACHES` تنظیم نشده، یا Redis خاموشه.

**راه‌حل:** `settings.py` رو چک کن، Redis روشن باشه.

### مشکل ۴: کلیدها در Redis دیده نمی‌شن

**علت:** `KEY_PREFIX` فرق داره.

**راه‌حل:** <span dir='ltr'>`redis-cli -n 2 keys "*"`</span> رو بزن، ببین با چه پیشوندی ذخیره شدن.

---

## 🧠 بخش ۱۳: جمع‌بندی و مفاهیم کلیدی

<div align='right' dir='rtl'>

<span dir='rtl'>1. <span dir='ltr'>**Django Cache Framework**</span> = لایه‌ی واسط که می‌گه «کش از کجا».</span> <br>
<span dir='rtl'>2. <span dir='ltr'>**`django-redis`**</span> = backend رسمی Redis. بهتر از `redis` خام برای کش.</span> <br>
<span dir='rtl'>3. <span dir='ltr'>**`CACHES`**</span> = دیکشنری که بک‌اندها رو تعریف می‌کنه.</span> <br>
<span dir='rtl'>4. <span dir='ltr'>**`@cache_page(seconds)`**</span> = کش کل HTML ویو.</span> <br>
<span dir='rtl'>5. <span dir='ltr'>**`cache.get/set/delete`**</span> = API سطح پایین.</span> <br>
<span dir='rtl'>6. <span dir='ltr'>**`KEY_PREFIX`**</span> = پیشوند کلیدها، جلوگیری از تداخل.</span> <br>
<span dir='rtl'>7. <span dir='ltr'>**`VERSION`**</span> = شماره نسخه، برای invalidation کلی.</span> <br>
<span dir='rtl'>8. <span dir='ltr'>**`TIMEOUT`**</span> = TTL پیش‌فرض.</span> <br>
<span dir='rtl'>9. <span dir='ltr'>**`caches["alias"]`**</span> = دسترسی به بک‌اند خاص.</span> <br>
<span dir='rtl'>10. <span dir='ltr'>**`SESSION_ENGINE`**</span> = Session در Redis، نه دیتابیس.</span> <br>
<span dir='rtl'>11. <span dir='ltr'>**Cache Invalidation**</span> = <span dir='ltr'>`cache.delete(key)`</span> بعد از تغییر داده.</span> <br>

</div>

---

## ⚠️ بخش ۱۴: نکته امنیتی

<div align='center' dir='rtl'>

| تنظیم |<span dir='rtl'> فعلی (dev) </span>|<span dir='rtl'> نیاز production </span>|
|-------|-----------|-----------------|
| <span dir='ltr'>`SECRET_KEY`</span> |<span dir='rtl'> پیش‌فرض </span>|<span dir='rtl'> راز تصادفی در <span dir='ltr'>`.env`</span> </span>|
| <span dir='ltr'>`DEBUG`</span> | <span dir='ltr'>`True`</span> | <span dir='ltr'>`False`</span> |
| <span dir='ltr'>Redis auth</span> |<span dir='rtl'> ندارد </span>|<span dir='rtl'> رمز + <span dir='ltr'>`bind 127.0.0.1`</span> </span>|
|<span dir='rtl'> Session در Redis </span>|<span dir='rtl'> بدون رمز </span>| <span dir='ltr'>Redis auth + HTTPS</span> |

</div>

**کجا پوشش می‌دهیم:** درس ۲۸ تا ۳۲ (فصل دیپلوی).

---

## ⏭ بخش ۱۵: جلسه بعد

**درس ۱۴ — <span dir='ltr'>TTL</span>، <span dir='ltr'>Invalidation</span> و Cache-Aside**

فایل: `fa/14-ttl-invalidation-cache-aside/README.md`

**قبل از جلسه بعد:** پروژه ۱۳ را یک بار دیگر از صفر بساز و کدها را **خودت تایپ کن**.
