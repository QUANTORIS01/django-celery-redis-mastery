<div align='right' dir='rtl'>

[🇬🇧 English](/projects/12-caching-intro-demo/README.md)

</div>

# پروژه ۱۲ — دموی مقایسه‌ی «با کش» و «بدون کش»

## 🎯 هدف این پروژه

یک فروشگاه با **۱۰,۰۰۰ محصول** در دیتابیس. دو endpoint می‌سازیم:

<div align='right' dir='rtl'>

<span dir='rtl'>• **بدون کش:** هر بار کوئری به دیتابیس می‌زند</span> <br>
<span dir='rtl'>• **با کش:** بار اول کوئری، بارهای بعد از Redis می‌خواند</span> <br>

</div>

در یک داشبورد، **زمان** و **تعداد برخورد به دیتابیس** را با هم مقایسه می‌کنیم.

> **نکته:** این پروژه Celery ندارد. فصل ۳ فقط روی **کش کردن با Redis** تمرکز دارد.

---

## 🧠 چرا این پروژه؟

تا درس ۱۱، Redis رو به‌عنوان **Broker** (صف تسک) دیدیم. اما Redis یک کاربرد دوم خیلی مهم داره: **کش کردن (Caching)**. در این پروژه یاد می‌گیریم:

<div align='right' dir='rtl'>

<span dir='rtl'>• **چه چیزهایی** را باید کش کنیم و **چه چیزهایی** را نه</span> <br>
<span dir='rtl'>• **TTL (زمان انقضا)** چطور کار می‌کند</span> <br>
<span dir='rtl'>• تفاوت **Cache Hit** (برخورد به کش) و **Cache Miss** (عدم برخورد)</span> <br>
<span dir='rtl'>• چرا کش کردن **همیشه** سریع‌تر نیست — و کِی واقعاً ارزش داره</span> <br>

</div>

---

## 📚 درسنامه مرتبط

<div align='right' dir='rtl'>

<span dir='rtl'>• 🇮🇷 [**درس ۱۲ — کش چیست و چه چیزهایی را کش کنیم؟**](/fa/12-what-is-caching/README.md)</span> <br>
<span dir='rtl'>• <span dir='ltr'>🇬🇧</span> [<span dir='ltr'>Lesson 12 — What Is Caching and What to Cache?</span>](/en/12-what-is-caching/README.md)</span> <br>

</div>

---

## 📁 ساختار پروژه

```
12-caching-intro-demo/
├── .venv/
├── requirements.txt
├── manage.py
├── config/
│   ├── __init__.py
│   ├── settings.py          ← REDIS_CACHE_DB = 2
│   └── urls.py
├── shop/
│   ├── apps.py
│   ├── models.py            ← Product
│   ├── views.py             ← ۴ ویو: dashboard, no_cache, with_cache, clear_cache
│   ├── urls.py
│   └── management/commands/seed_products.py
└── templates/shop/
    └── dashboard.html
```

---

## 🧰 پیش‌نیازها

<div align='right' dir='rtl'>

<span dir='rtl'>• **<span dir='ltr'>Python 3.10+</span>**</span> <br>
<span dir='rtl'>• **Redis در حال اجرا روی <span dir='ltr'>localhost</span>:6379** (Redis روی ویندوز با Memurai)</span> <br>

</div>

```bash
memurai-cli ping
# Expect: PONG
```

---

## 🚀 اجرا

```bash
cd projects/12-caching-intro-demo
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_products
python manage.py runserver
```

> **نکته:** دستور `seed_products` حدود ۳-۵ ثانیه طول می‌کشد و ۱۰,۰۰۰ محصول می‌سازد. فقط یک بار لازم است.

---

## 🧪 تست

### مرحله ۱ — تست بدون کش

<div align='right' dir='rtl'>

<span dir='rtl'>1. برو به <span dir='ltr'>`http://127.0.0.1:8000/shop/`</span></span> <br>
<span dir='rtl'>2. روی **Hit Database** کلیک کن (چند بار)</span> <br>
<span dir='rtl'>3. **انتظار:** هر بار زمان <span dir='ltr'>~0.16s</span>، `total_db_hits` هر بار زیاد می‌شود</span> <br>

</div>

### مرحله ۲ — تست با کش

<div align='right' dir='rtl'>

<span dir='rtl'>1. روی **Clear Cache** کلیک کن (برای شروع تمیز)</span> <br>
<span dir='rtl'>2. روی **Hit Cache** کلیک کن (بار اول)</span> <br>
<span dir='rtl'>3. **انتظار:** `source: database`، زمان <span dir='ltr'>~0.16s</span>، `total_db_hits` یک بار زیاد می‌شود</span> <br>
<span dir='rtl'>4. دوباره روی **Hit Cache** کلیک کن (بار دوم)</span> <br>
<span dir='rtl'>5. **انتظار:** `source: cache`، زمان <span dir='ltr'>~0.01s</span>، `total_db_hits` **تغییر نمی‌کند**</span> <br>

</div>

### مرحله ۳ — تست انقضا (TTL)

<div align='right' dir='rtl'>

<span dir='rtl'>1. بعد از مرحله ۲، Worker رو ببند و **۱ دقیقه صبر کن**</span> <br>
<span dir='rtl'>2. دوباره **Hit Cache** بزن</span> <br>
<span dir='rtl'>3. **انتظار:** `source: database` (چون TTL تموم شده و کش پاک شده)</span> <br>

</div>

---

## 📊 نتایج مورد انتظار

<div align='center' dir='rtl'>

| عملیات | زمان |<span dir='rtl'> تعداد DB Hit </span>|
|--------|------|--------------|
|<span dir='rtl'> Database (بدون کش) </span>|<span dir='ltr'> ~0.16s </span>|<span dir='rtl'> هر بار زیاد می‌شود </span>|
|<span dir='rtl'> Cache miss (بار اول) </span>|<span dir='ltr'> ~0.16s </span>|<span dir='rtl'> یک بار زیاد می‌شود </span>|
|<span dir='rtl'> **Cache hit (بار دوم)** </span>|<span dir='ltr'> **~0.01s** </span>|<span dir='rtl'> **تغییر نمی‌کند** </span>|

</div>

**نسبت سرعت:** ۶ تا ۱۸ برابر سریع‌تر با کش.

---

## ✅ چک‌لیست موفقیت

<div align='right' dir='rtl'>

<span dir='rtl'>• [ ] <span dir='ltr'>`memurai-cli ping`</span> ← `PONG`</span> <br>
<span dir='rtl'>• [ ] ۱۰,۰۰۰ محصول در دیتابیس</span> <br>
<span dir='rtl'>• [ ] Hit Database چند بار ← `total_db_hits` هر بار زیاد می‌شود</span> <br>
<span dir='rtl'>• [ ] Hit Cache بار اول ← `source: database`</span> <br>
<span dir='rtl'>• [ ] Hit Cache بار دوم ← <span dir='ltr'>`source: cache`</span>، <span dir='ltr'>`total_db_hits`</span> ثابت</span> <br>
<span dir='rtl'>• [ ] Clear Cache ← بار بعد `source: database` می‌شود</span> <br>
<span dir='rtl'>• [ ] **تفاوت زمان:** بدون کش <span dir='ltr'>~0.16s</span>، با کش <span dir='ltr'>~0.01s</span></span> <br>
<span dir='rtl'>• [ ] بعد از ۱ دقیقه، TTL تمام می‌شود و دوباره از دیتابیس می‌خواند</span> <br>

</div>

---

## 🧠 مفاهیم کلیدی

<div align='right' dir='rtl'>

<span dir='rtl'>1. <span dir='ltr'>**Cache**</span> = یک انبار سریع بین برنامه و دیتابیس</span> <br>
<span dir='rtl'>2. <span dir='ltr'>**Cache Hit**</span> = داده در کش موجود بود (سریع)</span> <br>
<span dir='rtl'>3. <span dir='ltr'>**Cache Miss**</span> = داده در کش نبود، از دیتابیس آمد (کند)</span> <br>
<span dir='rtl'>4. <span dir='ltr'>**TTL (Time To Live)**</span> = چند ثانیه داده در کش می‌ماند. بعد از آن، خودکار پاک می‌شود.</span> <br>
<span dir='rtl'>5. <span dir='ltr'>**`setex`**</span> = SET + EXpire (ذخیره با TTL)</span> <br>
<span dir='rtl'>6. <span dir='ltr'>**`get`**</span> = خواندن از کش (اگر نبود، `None`)</span> <br>
<span dir='rtl'>7. <span dir='ltr'>**`incr`**</span> = شمارنده (برای آمار برخورد به دیتابیس)</span> <br>
<span dir='rtl'>8. <span dir='ltr'>**`delete`**</span> = پاک کردن دستی (برای invalidation)</span> <br>
<span dir='rtl'>9. **Redis DB شماره ۲** برای کش — DB 0 برای صف، DB 1 برای نتیجه، DB 2 برای کش</span> <br>
<span dir='rtl'>10. **کش همیشه سریع‌تر نیست** — در محیط dev با SQLite محلی، ممکن است تفاوت کم باشد. در production با دیتابیس راه دور، ۱۰-۱۰۰ برابر می‌شود.</span> <br>

</div>

---

## ⚠️ امنیت

<div align='center' dir='rtl'>

| تنظیم |<span dir='rtl'> فعلی (dev) </span>|<span dir='rtl'> نیاز production </span>|
|-------|-----------|-----------------|
| <span dir='ltr'>`SECRET_KEY`</span> |<span dir='rtl'> پیش‌فرض </span>|<span dir='rtl'> راز تصادفی در <span dir='ltr'>`.env`</span> </span>|
| <span dir='ltr'>`DEBUG`</span> | <span dir='ltr'>`True`</span> | <span dir='ltr'>`False`</span> |
| <span dir='ltr'>Redis auth</span> |<span dir='rtl'> ندارد </span>|<span dir='rtl'> رمز + <span dir='ltr'>`bind 127.0.0.1`</span> </span>|

</div>

**کجا پوشش می‌دهیم:** درس ۲۸ تا ۳۲ (فصل دیپلوی).

---

## ⏭ جلسه بعد

**درس ۱۳ — پیکربندی Redis به عنوان کش در جنگو**

فایل: `fa/13-configuring-redis-cache/README.md`
