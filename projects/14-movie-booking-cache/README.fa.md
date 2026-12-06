<div align='right' dir='rtl'>

[🇬🇧 English](/projects/14-movie-booking-cache/README.md)

</div>

# پروژه ۱۴ — سیستم رزرو بلیط سینما با Keyspace Notifications و Memory Management

## 🎯 هدف این پروژه

یک سیستم رزرو بلیط سینما که دو قابلیت پیشرفته‌ی Redis را در یک سناریوی واقعی پیاده می‌کند:

<div align='right' dir='rtl'>

<span dir='rtl'>1. **Keyspace Notifications** — گوش دادن به رویدادهای منقضی‌شدن کلیدها</span> <br>
<span dir='rtl'>2. **Memory Management** — پیکربندی `maxmemory` و `maxmemory-policy` برای جلوگیری از پر شدن Redis</span> <br>

</div>

علاوه بر این، مفاهیم پایه‌ی کش (<span dir='ltr'>TTL</span>، <span dir='ltr'>Invalidation</span>، <span dir='ltr'>Cache-Aside</span>) را در یک دامنه‌ی کاملاً جدید (رزرو، نه فروشگاه یا محتوا) تمرین می‌کنیم.

---

## 🧠 چرا این پروژه؟

**دامنه‌ی جدید:** تا الان سه دامنه داشتیم (فروشگاه در درس ۵، پورتال خبری در درس ۱۳، و مینی‌پروژه‌های متفرقه). این پروژه به **دامنه‌ی رزرو** وارد می‌شود — جایی که **سرعت و تازگی داده حیاتی است** (موجودی صندلی هر لحظه تغییر می‌کند).

**چالش واقعی:** موجودی صندلی را نمی‌توان ۵ دقیقه کش کرد. اگر کاربر A بلیط می‌خرد، کاربر B باید فوراً متوجه شود که صندلی کم شده. پس **TTL کوتاه** لازم است.

<div align='right' dir='rtl'>

<span dir='rtl'>**Keyspace Notifications چه به کار می‌آید؟** وقتی کش صندلی منقضی می‌شود، یک listener آن را تشخیص می‌دهد و می‌تواند مثلاً یک تسک پس‌زمینه (به‌روزرسانی cache، لاگ، هشدار) راه بیندازد.</span>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>**Memory Management چه به کار می‌آید؟** در <span dir='ltr'>production</span>، <span dir='ltr'>Redis</span> با محدودیت حافظه کار می‌کند. اگر پر شود و سیاست مناسب نداشته باشد، **کرش می‌کند**. تنظیم `maxmemory` و `allkeys-lru` تضمین می‌کند که کم‌استفاده‌ترین کلیدها حذف شوند، نه کل سیستم.</span>

</div>

---

## 📚 درسنامه مرتبط

<div align='right' dir='rtl'>

<span dir='rtl'>• 🇮🇷 [**درس ۱۴ — <span dir='ltr'>TTL</span>، <span dir='ltr'>Invalidation</span>، <span dir='ltr'>Cache-Aside</span>، <span dir='ltr'>Keyspace Notifications</span>، <span dir='ltr'>Memory Management</span>**](/fa/14-ttl-invalidation-cache-aside/README.md)</span> <br>
<span dir='rtl'>• <span dir='ltr'>🇬🇧</span> [Lesson 14 — TTL, Invalidation, Cache-Aside, Keyspace Notifications, Memory Management](/en/14-ttl-invalidation-cache-aside/README.md)</span> <br>

</div>

---

## 📁 ساختار پروژه

```
14-movie-booking-cache/
├── .venv/
├── requirements.txt
├── manage.py
├── config/
│   ├── __init__.py
│   ├── settings.py          ← CACHES
│   └── urls.py
├── cinema/
│   ├── __init__.py
│   ├── apps.py              ← فعال‌سازی listener
│   ├── models.py            ← Movie + Show
│   ├── views.py             ← ۵ ویو
│   ├── urls.py
│   ├── listeners.py         ← Keyspace Notification listener
│   └── management/commands/seed_movies.py
└── templates/cinema/
    ├── movie_list.html
    ├── movie_detail.html
    ├── movie_edit.html
    ├── show_detail.html
    └── cache_stats.html
```

---

## 🧰 پیش‌نیازها

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>**Python 3.10+**</span></span> <br>
<span dir='rtl'>• **<span dir='ltr'>Redis</span> (Memurai) در حال اجرا روی localhost:6379**</span> <br>

</div>

```bash
memurai-cli ping
# Expect: PONG
```

### پیکربندی Redis

<div align='right' dir='rtl'>

<span dir='rtl'>**۱. Keyspace Notifications:**</span>

</div>

```powershell
memurai-cli config set notify-keyspace-events Ex
```

**تشریح:** <span dir='ltr'>`E`</span> = <span dir='ltr'>keyevent</span>، <span dir='ltr'>`x`</span> = <span dir='ltr'>expiry</span>. یعنی «هر بار کلیدی منقضی شد، پیام منتشر کن».

<div align='right' dir='rtl'>

<span dir='rtl'>**۲. Memory Management:**</span>

</div>

```powershell
memurai-cli config set maxmemory 100mb
memurai-cli config set maxmemory-policy allkeys-lru
```

**تشریح:**

<div align='right' dir='rtl'>

<span dir='rtl'>• `maxmemory 100mb` = «حداکثر ۱۰۰ مگابایت حافظه»</span> <br>
<span dir='rtl'>• `allkeys-lru` = «وقتی پر شد، کم‌استفاده‌ترین کلیدها را حذف کن»</span> <br>

</div>

> **⚠️ نکته:** این تنظیمات موقت‌اند (بعد از restart Memurai از دست می‌روند). برای دائمی، در فایل <span dir='ltr'>`%APPDATA%\Memurai\memurai.conf`</span> ذخیره کن.

### اگر پورت ۸۰۰۰ اشغال بود

ممکن است پورت ۸۰۰۰ توسط Hyper-V یا Docker رزرو شده باشد. در این صورت:

```powershell
python manage.py runserver 8081
```

و از <span dir='ltr'>`http://127.0.0.1:8081/cinema/`</span> استفاده کن.

---

## 🚀 اجرا

```bash
cd projects/14-movie-booking-cache
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_movies
python manage.py runserver
```

> **نکته:** <span dir='ltr'>`seed_movies`</span> ۵ فیلم با ۳ نمایش برای هر کدام می‌سازد (مجموعاً ۱۵ نمایش).

---

## 🧪 تست

### تست ۱ — <span dir='ltr'>`@cache_page`</span> روی لیست فیلم‌ها

<div align='right' dir='rtl'>

<span dir='rtl'>1. برو به <span dir='ltr'>`http://127.0.0.1:8000/cinema/`</span></span> <br>
<span dir='rtl'>2. چند بار رفرش کن ← صفحه **فوری** لود می‌شود</span> <br>

</div>

**چرا؟** <span dir='ltr'>`@cache_page(60)`</span> کل HTML را ۶۰ ثانیه کش می‌کند.

### تست ۲ — Cache-Aside روی جزئیات فیلم

<div align='right' dir='rtl'>

<span dir='rtl'>1. برو به <span dir='ltr'>`http://127.0.0.1:8000/cinema/movies/1/`</span></span> <br>
<span dir='rtl'>2. **بار اول:** <span dir='ltr'>`🐢 Served from database`</span> (زرد)</span> <br>
<span dir='rtl'>3. **بار دوم:** <span dir='ltr'>`⚡ Served from cache`</span> (سبز)</span> <br>

</div>

**چرا؟** <span dir='ltr'>`cache.get()`</span> اول چک می‌کند، اگر خالی بود از DB می‌خواند و <span dir='ltr'>`cache.set()`</span> می‌زند.

### تست ۳ — Invalidation

<div align='right' dir='rtl'>

<span dir='rtl'>1. برو به <span dir='ltr'>`http://127.0.0.1:8000/cinema/movies/1/edit/`</span></span> <br>
<span dir='rtl'>2. عنوان را عوض کن، **Save** بزن</span> <br>
<span dir='rtl'>3. برگرد به <span dir='ltr'>`movies/1/`</span></span> <br>

</div>

**انتظار:**

<div align='right' dir='rtl'>

<span dir='rtl'>• بار اول: <span dir='ltr'>`🐢 Served from database`</span> (چون <span dir='ltr'>`cache.delete()`</span> اجرا شد)</span> <br>
<span dir='rtl'>• بار دوم: <span dir='ltr'>`⚡ Served from cache`</span></span> <br>

</div>

### تست ۴ — TTL کوتاه برای صندلی

<div align='right' dir='rtl'>

<span dir='rtl'>1. برو به <span dir='ltr'>`http://127.0.0.1:8000/cinema/shows/1/`</span></span> <br>
<span dir='rtl'>2. **بار اول:** <span dir='ltr'>`🐢 Served from database`</span> (TTL=30s)</span> <br>
<span dir='rtl'>3. **بار دوم:** <span dir='ltr'>`⚡ Served from cache`</span></span> <br>
<span dir='rtl'>4. **۳۰ ثانیه صبر کن**</span> <br>
<span dir='rtl'>5. دوباره: <span dir='ltr'>`🐢 Served from database`</span> (چون TTL تموم شد)</span> <br>

</div>

**چرا TTL کوتاه؟** موجودی صندلی هر لحظه تغییر می‌کند. کش کردن طولانی خطرناک است (کاربر صندلی‌ای می‌بیند که فروخته شده).

### تست ۵ — Keyspace Notifications

<div align='right' dir='rtl'>

<span dir='rtl'>1. بعد از TTL، در ترمینال جنگو ببین:</span> <br>

</div>

```
[LISTENER] Cache key expired: cinema:1:show:seats:1
[LISTENER] Cache key expired: cinema:1:movie:detail:1
```

**چرا؟** Listener به کانال <span dir='ltr'>`__keyevent@2__:expired`</span> مشترک شده و هر منقضی‌شدن را می‌گیرد.

### تست ۶ — Memory Management

<div align='right' dir='rtl'>

<span dir='rtl'>1. برو به <span dir='ltr'>`http://127.0.0.1:8000/cinema/cache/stats/`</span></span> <br>
<span dir='rtl'>2. **انتظار:**</span> <br>
   <span dir='rtl' style='margin-right:32px;'>⁌ <span dir='ltr'>`maxmemory_human: "100.00M"`</span></span> <br>
   <span dir='rtl' style='margin-right:32px;'>⁌ <span dir='ltr'>`policy: "allkeys-lru"`</span></span> <br>
   <span dir='rtl' style='margin-right:32px;'>⁌ <span dir='ltr'>`used_memory_human: "...K"`</span></span> <br>
   <span dir='rtl' style='margin-right:32px;'>⁌ <span dir='ltr'>`movie_keys: [...]`</span></span> <br>
   <span dir='rtl' style='margin-right:32px;'>⁌ <span dir='ltr'>`seat_keys: [...]`</span></span> <br>

</div>

---

## 📊 نتایج مورد انتظار

<div align='center' dir='rtl'>

| تست | نتیجه |
|-----|--------|
| <span dir='ltr'>`@cache_page`</span> |<span dir='rtl'> refresh فوری </span>|
| <span dir='ltr'>Cache-Aside</span> |<span dir='rtl'> بار اول DB، بار دوم cache </span>|
| <span dir='ltr'>Invalidation</span> |<span dir='rtl'> <span dir='ltr'>Edit</span> ← <span dir='ltr'>Save</span> ← بار بعد DB </span>|
|<span dir='rtl'> TTL کوتاه </span>|<span dir='rtl'> بعد از ۳۰s، دوباره DB </span>|
| <span dir='ltr'>Keyspace Notifications</span> |<span dir='rtl'> پیام <span dir='ltr'>`[LISTENER] Cache key expired:`</span> </span>|
| <span dir='ltr'>Memory Management</span> | <span dir='ltr'>`maxmemory: 100M`</span>، <span dir='ltr'>`policy: allkeys-lru`</span> |

</div>

---

## ✅ چک‌لیست موفقیت

<div align='right' dir='rtl'>

<span dir='rtl'>• [ ] <span dir='ltr'>`memurai-cli ping`</span> ← `PONG`</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>`notify-keyspace-events`</span> روی `Ex` تنظیم شده</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>`maxmemory`</span> روی `100mb` تنظیم شده</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>`maxmemory-policy`</span> روی `allkeys-lru` تنظیم شده</span> <br>
<span dir='rtl'>• [ ] لیست فیلم‌ها با <span dir='ltr'>`@cache_page`</span> سریع لود می‌شود</span> <br>
<span dir='rtl'>• [ ] جزئیات فیلم: بار اول DB، بار دوم cache</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>Edit</span> ← <span dir='ltr'>Save</span> ← بار بعد DB</span> <br>
<span dir='rtl'>• [ ] صندلی‌ها: TTL=30s، بعد از ۳۰s دوباره DB</span> <br>
<span dir='rtl'>• [ ] ترمینال جنگو پیام <span dir='ltr'>`[LISTENER] Cache key expired:`</span> را نشان می‌دهد</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>Cache Stats</span>: <span dir='ltr'>`maxmemory: 100M`</span>، <span dir='ltr'>`policy: allkeys-lru`</span></span> <br>

</div>

---

## 🧠 مفاهیم کلیدی

<div align='right' dir='rtl'>

<span dir='rtl'>1. <span dir='ltr'>**Keyspace Notifications**</span> = Redis می‌تواند به شما بگوید «کلید X منقضی شد»</span> <br>
<span dir='rtl'>2. <span dir='ltr'>**`notify-keyspace-events Ex`**</span> = <span dir='ltr'>`E`</span> (keyevent) + <span dir='ltr'>`x`</span> (expiry)</span> <br>
<span dir='rtl'>3. <span dir='ltr'>**`__keyevent@2__:expired`**</span> = نام کانال Pub/Sub برای رویدادهای expiry در DB 2</span> <br>
<span dir='rtl'>4. <span dir='ltr'>**`pubsub.subscribe()`**</span> = اشتراک در یک کانال</span> <br>
<span dir='rtl'>5. <span dir='ltr'>**`pubsub.listen()`**</span> = گوش دادن به پیام‌ها (blocking)</span> <br>
<span dir='rtl'>6. <span dir='ltr'>**Memory Management**</span> = <span dir='ltr'>`maxmemory`</span> + <span dir='ltr'>`maxmemory-policy`</span></span> <br>
<span dir='rtl'>7. <span dir='ltr'>**`allkeys-lru`**</span> = حذف کم‌استفاده‌ترین کلیدها وقتی حافظه پر شد</span> <br>
<span dir='rtl'>8. **TTL متفاوت برای داده‌های مختلف** = فیلم ۳۰۰s، صندلی ۳۰s</span> <br>
<span dir='rtl'>9. **Invalidation صریح** = <span dir='ltr'>`cache.delete()`</span> بعد از تغییر داده</span> <br>
<span dir='rtl'>10. <span dir='ltr'>**Cache-Aside**</span> = چک کن، اگر نبود بخوان و کش کن</span> <br>

</div>

---

## ⚠️ امنیت

<div align='center' dir='rtl'>

| تنظیم |<span dir='rtl'> فعلی (dev) </span>|<span dir='rtl'> نیاز production </span>|
|-------|-----------|-----------------|
| <span dir='ltr'>`SECRET_KEY`</span> |<span dir='rtl'> پیش‌فرض </span>|<span dir='rtl'> راز تصادفی در <span dir='ltr'>`.env`</span> </span>|
| <span dir='ltr'>`DEBUG`</span> | <span dir='ltr'>`True`</span> | <span dir='ltr'>`False`</span> |
| <span dir='ltr'>Redis auth</span> |<span dir='rtl'> ندارد </span>|<span dir='rtl'> رمز + <span dir='ltr'>`bind 127.0.0.1`</span> </span>|
| <span dir='ltr'>Keyspace Notifications</span> |<span dir='rtl'> همه کلیدها </span>|<span dir='rtl'> فیلترشده در production </span>|

</div>

**کجا پوشش می‌دهیم:** درس ۲۸ تا ۳۲ (فصل دیپلوی).

---

## ⏭ جلسه بعد

**درس ۱۵ — <span dir='ltr'>Cache Stampede</span>، <span dir='ltr'>Distributed Locks</span> و Lua Scripting**

فایل: `fa/15-cache-stampede-locks-lua/README.md`
