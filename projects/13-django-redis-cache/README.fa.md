<div align='right' dir='rtl'>

[🇬🇧 English](/projects/13-django-redis-cache/README.md)

</div>

# پروژه ۱۳ — پورتال خبری با django-redis

## 🎯 هدف این پروژه

یک پورتال خبری ساده با **Django Cache Framework** که با **`django-redis`** به Redis وصل می‌شه. در این پروژه یاد می‌گیریم:

<div align='right' dir='rtl'>

<span dir='rtl'>• چطور `CACHES` رو در `settings.py` برای Redis پیکربندی کنیم</span> <br>
<span dir='rtl'>• از <span dir='ltr'>**`@cache_page`**</span> (decorator) برای کش کل ویو استفاده کنیم</span> <br>
<span dir='rtl'>• از <span dir='ltr'>**`cache.get()`**</span> و <span dir='ltr'>**`cache.set()`**</span> (low-level API) برای کش دستی استفاده کنیم</span> <br>
<span dir='rtl'>• **Cache Invalidation** (پاک کردن کش وقتی داده تغییر کرد) انجام بدیم</span> <br>
<span dir='rtl'>• **Session Storage** رو هم در Redis ذخیره کنیم</span> <br>
<span dir='rtl'>• تفاوت `django-redis` با `redis` خام رو بفهمیم</span> <br>

</div>

---

## 🧠 چرا این پروژه؟

تا درس ۱۲، با `redis` **خام** کار می‌کردیم (مثل <span dir='ltr'>`redis.Redis(...)`</span>، <span dir='ltr'>`r.get()`</span>، <span dir='ltr'>`r.setex()`</span>). این روش:

<div align='right' dir='rtl'>

<span dir='rtl'>• **کد اضافه** به پروژه تحمیل می‌کنه (باید خودت کلید بسازی، خودت serialize کنی)</span> <br>
<span dir='rtl'>• با **Django Cache Framework** (که برای <span dir='ltr'>`@cache_page`</span>، Session، و بک‌اندهای مختلف طراحی شده) یکپارچه نیست</span> <br>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>**`django-redis`** یک **backend رسمی** برای Django Cache Framework فراهم می‌کنه. با این پکیج:</span>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`@cache_page`</span> و <span dir='ltr'>`cache.get/set`</span> خودکار از Redis استفاده می‌کنن</span> <br>
<span dir='rtl'>• Session Storage در Redis کار می‌کنه</span> <br>
<span dir='rtl'>• بین بک‌اندهای مختلف (<span dir='ltr'>Redis</span>، <span dir='ltr'>LocMem</span>، <span dir='ltr'>Database</span>) می‌تونی سوییچ کنی</span> <br>
<span dir='rtl'>• کد تمیزتر و استانداردتر</span> <br>

</div>

---

## 📚 درسنامه مرتبط

<div align='right' dir='rtl'>

<span dir='rtl'>• 🇮🇷 [**درس ۱۳ — پیکربندی Redis به عنوان کش در جنگو**](/fa/13-configuring-redis-cache/README.md)</span> <br>
<span dir='rtl'>• <span dir='ltr'>🇬🇧</span> [Lesson 13 — Configuring Redis as Django's Cache Backend](/en/13-configuring-redis-cache/README.md)</span> <br>

</div>

---

## 📁 ساختار پروژه

```
13-django-redis-cache/
├── .venv/
├── requirements.txt
├── manage.py
├── config/
│   ├── __init__.py
│   ├── settings.py          ← CACHES + SESSION_ENGINE
│   └── urls.py
├── news/
│   ├── apps.py
│   ├── models.py            ← Article
│   ├── views.py             ← ۴ ویو
│   ├── urls.py
│   └── management/commands/seed_articles.py
└── templates/news/
    ├── list.html
    ├── detail.html
    └── cache_stats.html
```

---

## 🧰 پیش‌نیازها

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>**Python 3.10+**</span></span> <br>
<span dir='rtl'>• **Redis در حال اجرا روی <span dir='ltr'>localhost:6379</span>** (Memurai روی ویندوز)</span> <br>

</div>

```bash
memurai-cli ping
# Expect: PONG
```

> **⚠️ نکته مهم:** Redis **باید** روشن باشه. حتی <span dir='ltr'>`@cache_page`</span> هم برای کار به Redis نیاز داره. اگر Memurai خاموش باشه، خطای <span dir='ltr'>`Error 10061 connecting to 127.0.0.1:6379`</span> می‌گیری.

---

## 🚀 اجرا

```bash
cd projects/13-django-redis-cache
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_articles
python manage.py runserver
```

> **نکته:** <span dir='ltr'>`seed_articles`</span> ۱۰ مقاله می‌سازه. اگه قبلاً ساخته باشی، skip می‌کنه.

---

## 🧪 تست‌ها

### تست ۱ — <span dir='ltr'>`@cache_page`</span> روی لیست

<div align='right' dir='rtl'>

<span dir='rtl'>1. برو به <span dir='ltr'>`http://127.0.0.1:8000/news/`</span></span> <br>
<span dir='rtl'>2. چند بار رفرش کن</span> <br>
<span dir='rtl'>3. **انتظار:** صفحه فوری لود می‌شه (چون کل HTML به مدت ۶۰ ثانیه کش شده)</span> <br>

</div>

### تست ۲ — Low-level cache روی جزئیات

<div align='right' dir='rtl'>

<span dir='rtl'>1. برو به <span dir='ltr'>`http://127.0.0.1:8000/news/1/`</span></span> <br>
<span dir='rtl'>2. **بار اول:** <span dir='ltr'>`🐢 Served from database`</span> (زرد)</span> <br>
<span dir='rtl'>3. **بار دوم:** <span dir='ltr'>`⚡ Served from cache`</span> (سبز)</span> <br>
<span dir='rtl'>4. `view_count` در بار دوم **تغییر نمی‌کنه** (چون از کش میاد، نه از دیتابیس)</span> <br>

</div>

### تست ۳ — Cache Invalidation

<div align='right' dir='rtl'>

<span dir='rtl'>1. برو به <span dir='ltr'>`http://127.0.0.1:8000/news/1/edit/`</span></span> <br>
<span dir='rtl'>2. عنوان رو عوض کن، **Save Changes** بزن</span> <br>
<span dir='rtl'>3. برگرد به <span dir='ltr'>`http://127.0.0.1:8000/news/1/`</span></span> <br>
<span dir='rtl'>4. **انتظار:** <span dir='ltr'>`🐢 Served from database`</span> (چون کش پاک شد)</span> <br>

</div>

### تست ۴ — Cache Stats

<div align='right' dir='rtl'>

<span dir='rtl'>1. برو به <span dir='ltr'>`http://127.0.0.1:8000/news/cache/stats/`</span></span> <br>
<span dir='rtl'>2. **انتظار:**</span> <br>
   <span dir='rtl' style='margin-right:32px;'>⁌ <span dir='ltr'>`default`</span> ← <span dir='ltr'>`django_redis.cache.RedisCache`</span>، <span dir='ltr'>`ping_result: pong`</span></span> <br>
   <span dir='rtl' style='margin-right:32px;'>⁌ <span dir='ltr'>`local`</span> ← <span dir='ltr'>`LocMemCache`</span>، <span dir='ltr'>`ping_result: pong`</span></span> <br>
   <span dir='rtl' style='margin-right:32px;'>⁌ <span dir='ltr'>`redis`</span> ← <span dir='ltr'>`connected: True`</span>، لیست کلیدهای <span dir='ltr'>`newsapp:*`</span></span> <br>

</div>

### تست ۵ — TTL خودکار (اختیاری)

<div align='right' dir='rtl'>

<span dir='rtl'>1. برو به <span dir='ltr'>`http://127.0.0.1:8000/news/2/`</span> (کش می‌شه، ۳۰۰ ثانیه)</span> <br>
<span dir='rtl'>2. ۵ دقیقه صبر کن (یا موقتاً `ARTICLE_CACHE_TTL = 10` بذار)</span> <br>
<span dir='rtl'>3. دوباره ← `🐢 Served from database` (چون TTL تموم شد)</span> <br>

</div>

---

## ✅ چک‌لیست موفقیت

<div align='right' dir='rtl'>

<span dir='rtl'>• [ ] <span dir='ltr'>`memurai-cli ping`</span> ← `PONG`</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>`django-redis`</span> در `pip list` دیده می‌شه</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>`@cache_page`</span> روی لیست کار می‌کنه (refresh فوری)</span> <br>
<span dir='rtl'>• [ ] Low-level cache: بار اول database، بار دوم cache</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>Edit</span> ← <span dir='ltr'>Save</span> ← بار بعد <span dir='ltr'>database</span> (invalidation کار می‌کنه)</span> <br>
<span dir='rtl'>• [ ] Cache Stats هر دو <span dir='ltr'>backend</span> (<span dir='ltr'>`default`</span> و <span dir='ltr'>`local`</span>) رو `pong` نشون می‌ده</span> <br>
<span dir='rtl'>• [ ] Redis تعداد کلیدهای <span dir='ltr'>`newsapp:*`</span> رو نشون می‌ده</span> <br>
<span dir='rtl'>• [ ] بعد از TTL، دوباره از database می‌خونه</span> <br>

</div>

---

## 🧠 مفاهیم کلیدی

<div align='right' dir='rtl'>

<span dir='rtl'>1. **`CACHES` در `settings.py`** — تعریف بک‌اند(های) کش</span> <br>
<span dir='rtl'>2. **<span dir='ltr'>`django-redis`</span>** — backend رسمی Redis برای Django Cache</span> <br>
<span dir='rtl'>3. **<span dir='ltr'>`@cache_page(seconds)`</span>** — کش کل HTML response</span> <br>
<span dir='rtl'>4. **<span dir='ltr'>`cache.get(key)`</span> / <span dir='ltr'>`cache.set(key, value, timeout)`</span>** — API سطح پایین</span> <br>
<span dir='rtl'>5. **<span dir='ltr'>`KEY_PREFIX`</span>** — پیشوند کلیدها (مثل <span dir='ltr'>`newsapp:`</span>)</span> <br>
<span dir='rtl'>6. **<span dir='ltr'>`TIMEOUT`</span>** — TTL پیش‌فرض</span> <br>
<span dir='rtl'>7. **<span dir='ltr'>`caches["alias"]`</span>** — دسترسی به یک بک‌اند خاص</span> <br>
<span dir='rtl'>8. **<span dir='ltr'>`SESSION_ENGINE`</span>** — نشست‌ها در Redis (نه دیتابیس)</span> <br>
<span dir='rtl'>9. **Cache Invalidation** — پاک کردن کش وقتی داده تغییر کرد (<span dir='ltr'>`cache.delete(key)`</span>)</span> <br>
<span dir='rtl'>10. **DB 2 برای کش** — DB 0 صف، DB 1 نتیجه، DB 2 کش</span> <br>

</div>

---

## ⚠️ امنیت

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

## ⏭ جلسه بعد

**درس ۱۴ — <span dir='ltr'>TTL</span>، <span dir='ltr'>Invalidation</span> و Cache-Aside**

فایل: `fa/14-ttl-invalidation-cache-aside/README.md`
