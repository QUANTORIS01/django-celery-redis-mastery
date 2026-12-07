<div align='right' dir='rtl'>

[🇬🇧 English](/projects/15-flash-sale/README.md)

</div>

# پروژه ۱۵ — فروش فوق‌سریع با Lua Script و Distributed Lock

## 🎯 هدف این پروژه

یک سیستم فروش فوق‌سریع (Flash Sale) که سه چالش کلاسیک را حل می‌کند:

<div align='right' dir='rtl'>

<span dir='rtl'>1. **Over-selling** (فروش بیش از موجودی) — با **Lua Script**</span> <br>
<span dir='rtl'>2. **Cache Stampede** (هجوم به دیتابیس وقتی کش خالیه) — با **Distributed Lock**</span> <br>
<span dir='rtl'>3. **Race Condition** (شرط مسابقه بین کاربران) — با **Atomic Operations**</span> <br>

</div>

---

## 🧠 چرا این پروژه؟

تا درس ۱۴، با کش، <span dir='ltr'>TTL</span>، <span dir='ltr'>Invalidation</span>، <span dir='ltr'>Cache-Aside</span>، <span dir='ltr'>Keyspace Notifications</span> و Memory Management آشنا شدیم. اما **سه چالش پیشرفته** باقی مانده که در سناریوهای واقعی (مثل Flash Sale) حیاتی هستند:

<div align='right' dir='rtl'>

<span dir='rtl'>• **Lua Script:** عملیات atomic در Redis — چند دستور در یک بسته، بدون تداخل</span> <br>
<span dir='rtl'>• **Distributed Lock:** قفل توزیع‌شده — فقط یک پروسه می‌تواند کاری را انجام دهد</span> <br>
<span dir='rtl'>• **Cache Stampede:** جلوگیری از هجوم همزمان به دیتابیس</span> <br>

</div>

**این پروژه در بازار کار:** هر فروشگاه اینترنتی (دیجی‌کالا، آمازون، ...) در کمپین‌های تخفیف ویژه با این چالش‌ها روبه‌روست.

---

## 📚 درسنامه مرتبط

<div align='right' dir='rtl'>

<span dir='rtl'>• 🇮🇷 [**درس ۱۵ — <span dir='ltr'>Cache Stampede</span>، <span dir='ltr'>Distributed Locks</span> و Lua Scripting**](/fa/15-cache-stampede-locks-lua/README.md)</span> <br>
<span dir='rtl'>• <span dir='ltr'>🇬🇧</span> [Lesson 15 — Cache Stampede, Distributed Locks, and Lua Scripting](/en/15-cache-stampede-locks-lua/README.md)</span> <br>

</div>

---

## 📁 ساختار پروژه

```
15-flash-sale/
├── .venv/
├── requirements.txt
├── manage.py
├── config/
│   ├── __init__.py
│   ├── settings.py          ← CACHES
│   └── urls.py
├── flashsale/
│   ├── __init__.py
│   ├── apps.py
│   ├── models.py            ← Product
│   ├── lua_scripts.py       ← سه Lua Script
│   ├── views.py             ← ۴ ویو
│   ├── urls.py
│   └── management/commands/seed_flash.py
└── templates/flashsale/
    └── product.html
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

> **⚠️ نکته:** اگر پورت ۸۰۰۰ اشغال بود، از `runserver 8082` استفاده کن.

---

## 🚀 اجرا

```bash
cd projects/15-flash-sale
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_flash
python manage.py runserver 8082
```

> **نکته:** `seed_flash` یک محصول (`iPhone 15 Pro`) با موجودی ۱۰۰ می‌سازد.

---

## 🧪 تست

### تست ۱ — <span dir='ltr'>Lua Atomic</span> (Over-selling)

<div align='right' dir='rtl'>

<span dir='rtl'>1. برو به <span dir='ltr'>`http://127.0.0.1:8082/sale/`</span></span> <br>
<span dir='rtl'>2. روی **Buy Now** کلیک کن (۵ بار)</span> <br>

</div>

**انتظار:**

<div align='right' dir='rtl'>

<span dir='rtl'>• بار اول: <span dir='ltr'>`Purchase successful. 99 left.`</span></span> <br>
<span dir='rtl'>• بار دوم: <span dir='ltr'>`Purchase successful. 98 left.`</span></span> <br>
<span dir='rtl'>• ...</span> <br>
<span dir='rtl'>• بار پنجم: <span dir='ltr'>`Purchase successful. 95 left.`</span></span> <br>

</div>

**بدون Lua:** ممکنه دو کاربر همزمان ۱ دستگاه آخر رو بخرن ← **over-sell** (فروش بیش از موجودی).

### تست ۲ — Cache Stampede

<div align='right' dir='rtl'>

<span dir='rtl'>1. روی **Reset Stock to 100** کلیک کن</span> <br>
<span dir='rtl'>2. روی **Trigger 20 Requests** کلیک کن</span> <br>

</div>

**انتظار:**
```json
{
  "database (lock holder)": 1,
  "cache": 19
}
```

**یعنی:** فقط **۱ درخواست** به دیتابیس رفت (قفل گرفت)، **۱۹ درخواست** از کش خوندن.

**بدون Lock:** همه‌ی ۲۰ درخواست به دیتابیس می‌رفتن ← **هجوم به <span dir='ltr'>DB</span>** (Cache Stampede).

### تست ۳ — فروش کامل

<div align='right' dir='rtl'>

<span dir='rtl'>1. روی **Reset** بزن</span> <br>
<span dir='rtl'>2. ۱۰۰ بار **Buy Now** بزن (یا از اسکریپت)</span> <br>
<span dir='rtl'>3. بار ۱۰۱</span> <br>

</div>

**انتظار:** <span dir='ltr'>`Sold out!`</span>

---

## 📊 نتایج مورد انتظار

<div align='center' dir='rtl'>

| تست | نتیجه |
|-----|--------|
|<span dir='rtl'> <span dir='ltr'>Buy Now</span> (۵ بار) </span>|<span dir='rtl'> موجودی از ۱۰۰ به ۹۵، بدون over-sell </span>|
| <span dir='ltr'>Cache Stampede</span> | <span dir='ltr'>`database: 1`</span>, <span dir='ltr'>`cache: 19`</span> |
|<span dir='rtl'> فروش کامل </span>|<span dir='rtl'> <span dir='ltr'>`Sold out!`</span> بعد از ۱۰۰ </span>|

</div>

---

## ✅ چک‌لیست موفقیت

<div align='right' dir='rtl'>

<span dir='rtl'>• [ ] <span dir='ltr'>`memurai-cli ping`</span> ← `PONG`</span> <br>
<span dir='rtl'>• [ ] Buy Now ← موجودی کم می‌شود، بدون over-sell</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>Cache Stampede</span> ← <span dir='ltr'>`database: 1`</span>، <span dir='ltr'>`cache: 19`</span></span> <br>
<span dir='rtl'>• [ ] بعد از ۱۰۰ بار <span dir='ltr'>Buy</span>، <span dir='ltr'>`Sold out!`</span></span> <br>

</div>

---

## 🧠 مفاهیم کلیدی

<div align='right' dir='rtl'>

<span dir='rtl'>1. <span dir='ltr'>**Lua Script**</span> = چند دستور Redis در یک بسته atomic</span> <br>
<span dir='rtl'>2. <span dir='ltr'>**`redis.call()`**</span> = صدا زدن دستور Redis از داخل Lua</span> <br>
<span dir='rtl'>3. <span dir='ltr'>**`tonumber()`**</span> = تبدیل رشته به عدد در Lua</span> <br>
<span dir='rtl'>4. <span dir='ltr'>**`KEYS[1]`**</span> = اولین کلید پاس داده شده از پایتون</span> <br>
<span dir='rtl'>5. <span dir='ltr'>**`ARGV[1]`**</span> = اولین آرگومان پاس داده شده از پایتون</span> <br>
<span dir='rtl'>6. <span dir='ltr'>**`redis.eval(script, num_keys, *keys_and_args)`**</span> = اجرای Lua</span> <br>
<span dir='rtl'>7. <span dir='ltr'>**Distributed Lock**</span> = قفل توزیع‌شده (با `SET NX EX`)</span> <br>
<span dir='rtl'>8. <span dir='ltr'>**`SET NX EX`**</span> = «فقط اگر کلید وجود نداشت، بساز، با TTL»</span> <br>
<span dir='rtl'>9. <span dir='ltr'>**Lock Token**</span> = شناسه‌ی یکتا برای هر قفل (جلوگیری از آزادسازی قفل دیگران)</span> <br>
<span dir='rtl'>10. <span dir='ltr'>**Cache Stampede**</span> = هجوم همزمان به دیتابیس وقتی کش خالی است</span> <br>
<span dir='rtl'>11. <span dir='ltr'>**Atomic**</span> = تجزیه‌ناپذیر — یا همه یا هیچ</span> <br>
<span dir='rtl'>12. <span dir='ltr'>**Race Condition**</span> = شرط مسابقه — وقتی چند پروسه همزمان به یک داده دسترسی دارند</span> <br>

</div>

---

## ⚠️ امنیت

<div align='center' dir='rtl'>

| تنظیم |<span dir='rtl'> فعلی (dev) </span>|<span dir='rtl'> نیاز production </span>|
|-------|-----------|-----------------|
| <span dir='ltr'>`SECRET_KEY`</span> |<span dir='rtl'> پیش‌فرض </span>|<span dir='rtl'> راز تصادفی در <span dir='ltr'>`.env`</span> </span>|
| <span dir='ltr'>`DEBUG`</span> | <span dir='ltr'>`True`</span> | <span dir='ltr'>`False`</span> |
| <span dir='ltr'>Redis auth</span> |<span dir='rtl'> ندارد </span>|<span dir='rtl'> رمز + <span dir='ltr'>`bind 127.0.0.1`</span> </span>|
| <span dir='ltr'>Rate Limiting</span> |<span dir='rtl'> ندارد </span>|<span dir='rtl'> برای جلوگیری از bot </span>|

</div>

**کجا پوشش می‌دهیم:** درس ۲۸ تا ۳۲ (فصل دیپلوی).

---

## ⏭ جلسه بعد

**درس ۱۶ — پردازش تصویر با نمایش پیشرفت Real-time**

فایل: `fa/16-image-processing-realtime/README.md`
