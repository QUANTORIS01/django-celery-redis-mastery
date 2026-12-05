<div align='right' dir='rtl'>

[🇬🇧 English](/en/12-what-is-caching/README.md)

</div>

# درس ۱۲ — کش چیست و چه چیزهایی را کش کنیم؟

## 🎯 هدف این درس

در پایان این درس:

<div align='right' dir='rtl'>

<span dir='rtl'>• می‌فهمی **کش (Cache)** چیست — با مثال‌های روزمره.</span> <br>
<span dir='rtl'>• می‌فهمی **چه چیزهایی** را باید کش کرد و **چه چیزهایی** را نه.</span> <br>
<span dir='rtl'>• با **TTL** و **Cache Hit/Miss** آشنا می‌شوی.</span> <br>
<span dir='rtl'>• می‌فهمی چرا کش کردن **همیشه** سریع‌تر نیست — و کِی واقعاً ارزش دارد.</span> <br>
<span dir='rtl'>• **خط‌به‌خط** کدهای پروژه ۱۲ را کامل می‌فهمی.</span> <br>

</div>

**پیش‌نیاز:** این درس را بعد از درس ۱۱ بخوان.

---

## 📖 بخش ۱: کش چیست؟ (با سه مثال روزمره)

### مثال اول — یخچال

تصور کن هر وقت گرسنه‌ای، باید بروی بازار، خرید کنی، برگردی، آشپزی کنی، بعد بخوری. **این خیلی کنده.**

**راه‌حل:** یخچال. یک بار می‌روی بازار، خرید می‌کنی، می‌گذاری توی یخچال. دفعه‌ی بعد که گرسنه شدی، فقط در یخچال رو باز می‌کنی. **خیلی سریع‌تر.**

**کش دقیقاً همین یخچاله.** یه انبار کوچیک و سریع که کنار دستته، تا هر بار مجبور نباشی به منبع اصلی (بازار = دیتابیس) بری.

### مثال دوم — کتابخانه

تصور کن دانشجویی. برای هر تحقیق، می‌ری کتابخانه‌ی مرکزی، ۱ ساعت دنبال کتاب می‌گردی، برمی‌گردی.

**راه‌حل:** چند تا کتاب که بیشتر استفاده می‌کنی رو بذار روی میزت. دفعه‌ی بعد که لازم شد، از روی میزت برمی‌داری. **میز = کش.**

### مثال سوم — کیف پول

تصور کن هر بار که می‌خواهی یه قهوه بخری، باید بروی بانک، پول بگیری، بعد بری کافه. **مسخره‌ست، نه؟**

**راه‌حل:** کیف پول. یه بار از بانک (دیتابیس) پول می‌گیری، می‌ذاری توی کیف پول (کش). تا ته کشیدن، از کیف پول خرج می‌کنی.

### جمع‌بندی سه مثال

<div align='center' dir='rtl'>

| مثال |<span dir='rtl'> منبع اصلی (کند) </span>|<span dir='rtl'> کش (سریع) </span>|
|------|------------------|-----------|
|<span dir='rtl'> یخچال </span>|<span dir='rtl'> بازار </span>|<span dir='rtl'> یخچال </span>|
|<span dir='rtl'> کتابخانه </span>|<span dir='rtl'> قفسه‌های کتابخانه </span>|<span dir='rtl'> میز مطالعه </span>|
|<span dir='rtl'> کیف پول </span>|<span dir='rtl'> بانک </span>|<span dir='rtl'> کیف پول </span>|
|<span dir='rtl'> **نرم‌افزار** </span>|<span dir='rtl'> **دیتابیس** </span>| <span dir='ltr'>**Redis**</span> |

</div>

**تعریف فنی کش:** یک **حافظه‌ی سریع** که داده‌های پرکاربرد رو نگه می‌داره تا از منبع اصلی (که کندتره) دوباره نخونیم.

---

## 📖 بخش ۲: چرا کش لازم است؟ (داستان یک فروشگاه واقعی)

### بدون کش چه اتفاقی می‌افتد؟

تصور کن یک فروشگاه اینترنتی داری با ۱۰,۰۰۰ محصول. حالا:

<div align='right' dir='rtl'>

<span dir='rtl'>• **هر ثانیه** ۱۰۰۰ کاربر وارد صفحه‌ی «محصولات» می‌شن.</span> <br>
<span dir='rtl'>• برای هر کاربر، Django یه کوئری می‌زنه به دیتابیس: <span dir='ltr'>`SELECT * FROM products LIMIT 1000`</span></span> <br>
<span dir='rtl'>• دیتابیس باید ۱۰۰۰ بار در ثانیه این کوئری رو پردازش کنه.</span> <br>

</div>

**نتیجه:** دیتابیس کند می‌شه، CPU بالا می‌ره، کاربرا منتظر می‌مونن، شاید سرور کرش کنه.

### با کش چه اتفاقی می‌افتد؟

<div align='right' dir='rtl'>

<span dir='rtl'>• **بار اول:** Django کوئری رو می‌زنه، نتیجه رو **در Redis ذخیره می‌کنه**.</span> <br>
<span dir='rtl'>• **بار دوم به بعد:** Django به‌جای دیتابیس، از Redis می‌خونه. **سریع مثل برق.**</span> <br>

</div>

**نتیجه:** دیتابیس آزاد می‌شه، سرور نفس می‌کشه، کاربرا راضی.

### مقایسه‌ی سرعت (اعداد واقعی)

<div align='center' dir='rtl'>

| منبع | زمان پاسخ |
|------|-----------|
|<span dir='rtl'> **حافظه‌ی RAM** (متغیر پایتون) </span>|<span dir='rtl'> <span dir='ltr'>~0.0000001</span> ثانیه (0.1 میکروثانیه) </span>|
|<span dir='rtl'> **Redis** (کش) </span>|<span dir='rtl'> <span dir='ltr'>~0.0001</span> ثانیه (0.1 میلی‌ثانیه) </span>|
|<span dir='rtl'> **دیتابیس محلی** (SQLite) </span>|<span dir='rtl'> <span dir='ltr'>~0.005</span> ثانیه (5 میلی‌ثانیه) </span>|
|<span dir='rtl'> **دیتابیس راه دور** (PostgreSQL روی سرور) </span>|<span dir='rtl'> <span dir='ltr'>~0.05-0.2</span> ثانیه (50-200 میلی‌ثانیه) </span>|
|<span dir='rtl'> **API خارجی** (مثلاً پست) </span>|<span dir='rtl'> <span dir='ltr'>~0.5-2</span> ثانیه </span>|

</div>

**یعنی:** خوندن از <span dir='ltr'>Redis</span> **۵۰۰ تا ۲۰۰۰ برابر سریع‌تر** از دیتابیس راه دوره. این تفاوت، تو یه سایت با ترافیک بالا، **تفاوت بین مرگ و زندگی** است.

---

## 📖 بخش ۳: چه چیزهایی را کش کنیم؟ (۵ معیار)

### معیار اول — داده‌های **پرکاربرد** (Read-heavy)

اگه یه داده **زیاد خونده می‌شه ولی کم تغییر می‌کنه** ← کاندید خوبی برای کشه.

**مثال‌ها:**

<p dir='rtl'>
• لیست محصولات فروشگاه <br>
• لیست دسته‌بندی‌ها (<span dir='ltr'>Electronics</span>, <span dir='ltr'>Books</span>, ...) <br>
• پروفایل یه کاربر پرطرفدار (مثلاً یه بلاگر مشهور) <br>
• تنظیمات کلی سایت (اسم سایت، لوگو، رنگ) <br>
• لیست ۱۰ محصول پرفروش هفته
</p>

### معیار دوم — داده‌هایی که **محاسبه‌شون گران** است

اگه محاسبه‌ی یه داده **زمان‌بر** است (چند صد میلی‌ثانیه یا بیشتر) ← کشش کن.

**مثال‌ها:**

<p dir='rtl'>
• نتیجه‌ی یه کوئری پیچیده با ۵ تا JOIN <br>
• گزارش‌های آماری (تعداد فروش ماهانه، میانگین قیمت) <br>
• نتیجه‌ی یه API خارجی (قیمت دلار، وضعیت آب‌وهوا)
</p>

### معیار سوم — داده‌هایی که **کمی کهنه بودنشون اشکالی نداره**

اگه کاربر متوجه نشه که داده ۱ دقیقه قدیمیه ← کشش کن.

**مثال‌ها:**

<p dir='rtl'>
• تعداد بازدید یه پست (۱ دقیقه کهنه باشه، فرقی نمی‌کنه) <br>
• لیست محصولات (اگه ۵ دقیقه پیش آپدیت شده باشه، کاربر نمی‌فهمه) <br>
• آمار کلی سایت (تعداد کاربران، تعداد محصولات)
</p>

### معیار چهارم — داده‌هایی که **مشترک بین همه** است

اگه یه داده برای **همه‌ی کاربرا یکسانه** ← کشش کن (Cache عمومی).

**مثال‌ها:**

<p dir='rtl'>
• لیست محصولات (برای همه یکسانه) <br>
• صفحه‌ی اصلی سایت <br>
• لیست دسته‌بندی‌ها
</p>

### معیار پنجم — داده‌هایی که **دسترسی مکرر** دارن

اگه یه داده توی یه بازه‌ی کوتاه چند بار خونده می‌شه ← کشش کن.

**مثال‌ها:**

<p dir='rtl'>
• صفحه‌ی محصولی که الان توی کمپین تخفیف هست (ترافیک بالا) <br>
• صفحه‌ای که توی شبکه‌های اجتماعی وایرال شده
</p>

---

## 📖 بخش ۴: چه چیزهایی را **نکشیم**؟ (۵ هشدار)

### هشدار اول — داده‌های **شخصی** (per-user)

اگه یه داده **برای هر کاربر فرق داره** ← کشش نکن (یا با کلید مخصوص هر کاربر کش کن).

**مثال‌ها:**

<p dir='rtl'>
• سبد خرید کاربر <br>
• پروفایل کاربر (اگه هر لحظه تغییر می‌کنه) <br>
• تاریخچه‌ی سفارش‌های کاربر <br>
• پیام‌های خصوصی
</p>

**چرا؟** چون اگه اشتباهاً کش کنی، **کاربر A داده‌ی کاربر B رو می‌بینه** — فاجعه‌ی امنیتی.

### هشدار دوم — داده‌های **حساس به زمان واقعی**

اگه یه داده **هر ثانیه تغییر می‌کنه** ← کشش نکن.

**مثال‌ها:**

<p dir='rtl'>
• موجودی انبار (موجودی ۱۰۰ تا، ولی همین الان ۹۹ تا شد) <br>
• وضعیت پرداخت (پرداخت در حال انجام ← موفق ← ناموفق) <br>
• قیمت لحظه‌ای سهام
</p>

**چرا؟** چون کاربر تصمیم‌های مهم (خرید، پرداخت) رو بر اساس این داده می‌گیره. اگه کهنه باشه، فاجعه.

### هشدار سوم — داده‌های **مالی و تراکنشی**

اگه یه داده **پول یا تراکنش** رو نشون می‌ده ← با احتیاط زیاد کش کن (یا اصلاً نکن).

**مثال‌ها:**

<p dir='rtl'>
• موجودی حساب بانکی <br>
• وضعیت تراکنش <br>
• فاکتور
</p>

**چرا؟** کاربر ممکنه بر اساس داده‌ی کهنه تصمیم اشتباه بگیره.

### هشدار چهارم — داده‌هایی که **دقیقاً یک بار** خونده می‌شن

اگه یه داده **فقط یک بار** خونده می‌شه و دیگه نه ← کش کردن فقط **هزینه** داره، فایده نداره.

**مثال‌ها:**

<p dir='rtl'>
• صفحه‌ی تایید سفارش (کاربر یه بار می‌بینه و می‌ره) <br>
• ایمیل تایید ثبت‌نام (یه بار باز می‌شه)
</p>

### هشدار پنجم — داده‌های **دائماً در حال تغییر**

اگه یه داده **هر ثانیه آپدیت می‌شه** ← کش کردن **بی‌فایده‌ست** (چون کش هم هر ثانیه باید آپدیت بشه).

**مثال‌ها:**

<p dir='rtl'>
• تعداد کاربران آنلاین <br>
• ترافیک لحظه‌ای سایت <br>
• وضعیت سرور
</p>

---

## 📖 بخش ۵: TTL — زمان انقضا (Time To Live)

<div align='right' dir='rtl'>

### <span dir='rtl'>TTL چیست؟</span>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'><span dir='ltr'>**TTL**</span> = **T**ime **T**o **L**ive = «چقدر زنده بمونه».</span>

</div>

تصور کن یه شیر توی یخچال. روی بسته‌ش نوشته «تا ۳ روز دیگه مصرف کن». اگه بیشتر بمونه، خراب می‌شه.

<div align='right' dir='rtl'>

<span dir='rtl'>**TTL توی کش هم همینه.** به Redis می‌گی: «این داده رو ۶۰ ثانیه نگه دار، بعدش خودکار پاکش کن».</span>

</div>

### چرا TTL حیاتی است؟

**دلیل اول — جلوگیری از پر شدن Redis:** اگه TTL نباشه، Redis با داده‌های قدیمی پر می‌شه و از کار می‌افته.

**دلیل دوم — تازگی داده:** اگه TTL نباشه، داده‌های کهنه تا ابد توی کش می‌مونن.

**دلیل سوم — خودترمیمی:** اگه یه باگ باعث بشه داده‌ی اشتباه کش بشه، بعد از TTL خودش پاک می‌شه (بهبودی خودکار).

<div align='right' dir='rtl'>

### <span dir='rtl'>TTL مناسب چقدر است؟</span>

</div>

بستگی به **سرعت تغییر داده** داره:

<div align='center' dir='rtl'>

| نوع داده |<span dir='rtl'> TTL مناسب </span>|
|----------|-----------|
|<span dir='rtl'> لیست محصولات </span>|<span dir='rtl'> ۵ دقیقه تا ۱ ساعت </span>|
|<span dir='rtl'> تنظیمات سایت </span>|<span dir='rtl'> ۱ ساعت تا ۱ روز </span>|
|<span dir='rtl'> تعداد بازدید </span>|<span dir='rtl'> ۱-۵ دقیقه </span>|
|<span dir='rtl'> گزارش آماری </span>|<span dir='rtl'> ۱ ساعت </span>|
|<span dir='rtl'> قیمت ارز </span>|<span dir='rtl'> ۱۰-۳۰ ثانیه </span>|
|<span dir='rtl'> موجودی انبار </span>|<span dir='rtl'> کش نکن (یا ۱۰ ثانیه) </span>|

</div>

**قاعده‌ی کلی:** TTL رو **کوتاه‌تر** از «زمانی که کاربر متوجه کهنگی می‌شه» انتخاب کن. اگه کاربر بعد از ۵ دقیقه متوجه می‌شه که لیست محصولات قدیمیه، TTL رو ۵ دقیقه بذار.

### پیاده‌سازی TTL در Redis

```python
r.setex("key", 60, "value")   # ۶۰ ثانیه TTL
```

<div align='right' dir='rtl'>

<span dir='rtl'><span dir='ltr'>`setex`</span> = <span dir='ltr'>**SET**</span> + <span dir='ltr'>**EX**pire</span>. یه دستور، دو کار: ذخیره کن + TTL بذار.</span>

</div>

---

## 📖 بخش ۶: <span dir='ltr'>Cache Hit</span>، <span dir='ltr'>Cache Miss</span>، و Cache Hit Rate

### سه اصطلاح کلیدی

<div align='right' dir='rtl'>

<span dir='rtl'>**۱. Cache Hit (برخورد به کش):**</span>

</div>

داده توی کش **موجود بود** و از کش خونده شد. **سریع.**

<div align='right' dir='rtl'>

<span dir='rtl'>**۲. Cache Miss (عدم برخورد):**</span>

</div>

داده توی کش **نبود**، از منبع اصلی (دیتابیس) خونده شد. **کند.**

<div align='right' dir='rtl'>

<span dir='rtl'>**۳. Cache Hit Rate (نرخ برخورد):**</span>

</div>

درصد درخواست‌هایی که به کش برخورد می‌کنن.

```
Cache Hit Rate = (Cache Hits / Total Requests) × 100
```

### مثال

اگه ۱۰۰۰ درخواست داشتی:

<div align='right' dir='rtl'>

<span dir='rtl'>• ۹۰۰ تا از کش خونده شدن ← Cache Hit</span> <br>
<span dir='rtl'>• ۱۰۰ تا از دیتابیس ← Cache Miss</span> <br>
<span dir='rtl'>• **<span dir='ltr'>Hit Rate</span> = <span dir='ltr'>90%</span>**</span> <br>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>**Hit Rate بالا = کش مؤثر.** اگه Hit Rate زیر ۵۰٪ باشه، یا TTL اشتباهه یا داده مناسب کش نیست.</span>

</div>

### چطور Hit Rate رو بالا ببریم؟

<div align='right' dir='rtl'>

<span dir='rtl'>• **TTL بلندتر** (البته تا حدی که کهنگی مشکل نباشه)</span> <br>
<span dir='rtl'>• **کلید درست** انتخاب کن (کلید خیلی خاص = Hit Rate پایین)</span> <br>
<span dir='rtl'>• **داده‌ی مناسب** برای کش انتخاب کن (طبق معیارهای بخش ۳)</span> <br>

</div>

---

## 📖 بخش ۷: چرا کش همیشه سریع‌تر نیست؟

### این یه حقیقت مهم است

**تو محیط dev با SQLite محلی، کش ممکنه کندتر از دیتابیس باشه.**

**چرا؟**

**دلیل اول — SQLite خیلی سریعه.** برای ۱۰۰۰ ردیف با کوئری ساده، SQLite در حد چند میلی‌ثانیه جواب می‌ده. این با PostgreSQL راه دور فرق می‌کنه.

**دلیل دوم — تبدیل JSON.** برای ذخیره در Redis، باید لیست رو به JSON تبدیل کنیم (`json.dumps`). بعد از خوندن، از JSON به لیست (`json.loads`). این تبدیل‌ها **در پایتون** اتفاق می‌افته و خودش زمان می‌بره.

**دلیل سوم — Redis روی ویندوز (Memurai).** Memurai روی ویندوز native Redis نیست، یه بازنویسیه. سرعتش از Redis روی لینوکس کمتره.

### کِی کش واقعاً سریع‌تر است؟

**در production با:**

<div align='right' dir='rtl'>

<span dir='rtl'>• **دیتابیس راه دور** (PostgreSQL روی سرور جدا) ← تاخیر شبکه <span dir='ltr'>۵۰-۲۰۰ms</span></span> <br>
<span dir='rtl'>• **کوئری‌های پیچیده** (<span dir='ltr'>JOIN</span>، <span dir='ltr'>GROUP BY</span>، فیلترهای سنگین) ← چند صد میلی‌ثانیه</span> <br>
<span dir='rtl'>• **ترافیک بالا** (هزاران کاربر همزمان) ← دیتابیس اشباع می‌شه</span> <br>
<span dir='rtl'>• **Redis روی لینوکس** (نه Memurai) ← سرعت در حد میکروثانیه</span> <br>

</div>

**اینجاست که کش ۱۰ تا ۱۰۰ برابر سریع‌تر می‌شه.**

### نکته‌ی طلایی

> **کش کردن، همیشه سریع‌تر نیست. کش کردن، وقتی سریع‌تر است که منبع اصلی کند باشه.**

پس قبل از کش کردن، بپرس: «آیا این داده رو از دیتابیس کند می‌خونم؟» اگه جواب بله ← کشش کن.

---

## 🧪 بخش ۸: تشریح خط‌به‌خط کدهای پروژه ۱۲

قبل از شروع:

> **این بخش، قلب درس است.** هر خط رو با دقت و سادگی توضیح می‌دم. حتی اگه تا حالا یه خط پایتون هم ننوشته باشی، باید بفهمی چرا این خط اونجاست.

---

### 🔹 فایل `requirements.txt` — لیست پکیج‌ها

```text
Django==5.0.6
redis>=6.1.0
packaging==24.2
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`Django==5.0.6`</span> |<span dir='rtl'> «جنگو، دقیقاً نسخه ۵.۰.۶ نصب کن». دو مساوی یعنی «این نسخه و نه نسخه‌ی دیگر». </span>|
| <span dir='ltr'>`redis>=6.1.0`</span> |<span dir='rtl'> «کلاینت ردیس برای پایتون، حداقل نسخه ۶.۱.۰». <span dir='ltr'>`>=`</span> یعنی «این یا بالاتر». </span>|
| <span dir='ltr'>`packaging==24.2`</span> |<span dir='rtl'> «یه کتابخانه‌ی کوچک که ردیس برای مقایسه‌ی نسخه‌ها بهش نیاز داره». </span>|

</div>

**نکته:** این پروژه **Celery ندارد**. ما فقط روی کش تمرکز داریم. `redis` رو مستقیم استفاده می‌کنیم، نه از طریق Celery.

**تکرار عمدی از درس‌های ۳ تا ۱۱:** این فایل مثل لیست خریده. `pip install -r requirements.txt` این لیست رو می‌خونه و همه رو نصب می‌کنه.

---

### 🔹 فایل `config/settings.py` — تنظیمات

**تغییر ۱:** <span dir='ltr'>`"shop",`</span> را به `INSTALLED_APPS` اضافه کن.

```python
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "shop",   # ← این خط رو اضافه کن
]
```

**تشریح:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`"shop",`</span> |<span dir='rtl'> «ای جنگو، یه اپ جدید به اسم `shop` (فروشگاه) داریم. لطفاً راهش بنداز». بدون این خط، جنگو اپ رو نمی‌شناسه و مدل‌ها و ویوها کار نمی‌کنن. </span>|

</div>

**تغییر ۲:** در انتهای فایل:

```python
# ===== Redis Cache Config =====
REDIS_CACHE_DB = 2   # DB 0 = صف، DB 1 = نتیجه، DB 2 = کش
```

**تشریح:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`REDIS_CACHE_DB = 2`</span> |<span dir='rtl'> **«شماره دیتابیس <span dir='ltr'>Redis</span> که برای کش استفاده می‌کنیم: ۲».** یادت هست از درس ۳ گفتیم <span dir='ltr'>Redis</span> 16 دیتابیس داخلی داره؟ ما از **DB 0 برای صف Celery**، از **DB 1 برای Result Backend**، و الان از **DB 2 برای کش** استفاده می‌کنیم. این‌طوری داده‌ها با هم قاطی نمی‌شن. </span>|

</div>

**چرا سه DB جدا؟**

<div align='right' dir='rtl'>

<span dir='rtl'>• **DB 0 (صف):** تسک‌های در انتظار اجرا</span> <br>
<span dir='rtl'>• **DB 1 (نتیجه):** نتایج تسک‌های اجراشده</span> <br>
<span dir='rtl'>• **DB 2 (کش):** داده‌های موقت پرکاربرد</span> <br>

</div>

اگه همه رو قاطی کنیم:

<div align='right' dir='rtl'>

<span dir='rtl'>• `FLUSHDB` روی یکی، همه رو پاک می‌کنه</span> <br>
<span dir='rtl'>• دیباگ کردن سخت می‌شه (کدوم کلید مال کدومه؟)</span> <br>
<span dir='rtl'>• دسترسی‌ها قابل تفکیک نیست</span> <br>

</div>

**تکرار عمدی از درس‌های ۳، ۹، ۱۰:** <span dir='ltr'>Redis</span> 16 دیتابیس داره. هر کاربرد یه DB جدا.

---

### 🔹 فایل `config/urls.py`

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("shop/", include("shop.urls")),
]
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from django.contrib import admin`</span> |<span dir='rtl'> «پنل مدیریت جنگو رو بیاور». </span>|
| <span dir='ltr'>`from django.urls import path, include`</span> |<span dir='rtl'> «`path` برای تعریف مسیر، `include` برای وارد کردن URLهای اپ دیگه». </span>|
| <span dir='ltr'>`path("admin/", admin.site.urls)`</span> |<span dir='rtl'> «آدرس <span dir='ltr'>`/admin/`</span> به پنل مدیریت». </span>|
| <span dir='ltr'>`path("shop/", include("shop.urls"))`</span> |<span dir='rtl'> «هر آدرسی با <span dir='ltr'>`shop/`</span> شروع بشه، برو توی `shop/urls.py`». </span>|

</div>

**تکرار عمدی از درس‌های ۳ تا ۱۱:** این فایل در همه‌ی پروژه‌ها یکسانه.

---

### 🔹 فایل `shop/models.py` — جدول محصول

```python
from django.db import models


class Product(models.Model):
    name = models.CharField(max_length=200)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from django.db import models`</span> |<span dir='rtl'> «ابزار ساخت جدول دیتابیس». </span>|
| <span dir='ltr'>`class Product(models.Model):`</span> |<span dir='rtl'> «یه جدول جدید به اسم `Product` (محصول) بساز». `(models.Model)` یعنی «این یه جدول دیتابیسه، نه یه کلاس معمولی». </span>|
| <span dir='ltr'>`name = models.CharField(max_length=200)`</span> |<span dir='rtl'> «ستون اسم محصول: متن، حداکثر ۲۰۰ کاراکتر». </span>|
| <span dir='ltr'>`price = models.DecimalField(max_digits=10, decimal_places=2)`</span> |<span dir='rtl'> «ستون قیمت: عدد اعشاری دقیق، حداکثر ۱۰ رقم، ۲ رقم بعد از ممیز». **چرا DecimalField و نه FloatField؟** چون برای پول، FloatField خطای گرد کردن داره. </span>|
| <span dir='ltr'>`category = models.CharField(max_length=100)`</span> |<span dir='rtl'> «ستون دسته‌بندی: متن، حداکثر ۱۰۰ کاراکتر (مثلاً `Electronics`)». </span>|
| <span dir='ltr'>`created_at = models.DateTimeField(auto_now_add=True)`</span> |<span dir='rtl'> «ستون زمان ساخت: خودکار پر می‌شه». </span>|
| <span dir='ltr'>`def __str__(self):`</span> |<span dir='rtl'> «متد نمایش ردیف». وقتی توی پنل ادمین یا shell چاپ می‌شه. </span>|
| <span dir='ltr'>`return self.name`</span> |<span dir='rtl'> «فقط اسم محصول رو نشون بده». </span>|

</div>

**تکرار عمدی از درس‌های ۵، ۶، ۹، ۱۰، ۱۱:** مدل، <span dir='ltr'>`CharField`</span>، <span dir='ltr'>`DecimalField`</span>، <span dir='ltr'>`__str__`</span> — همه توضیح داده شدند.

---

### 🔹 فایل `shop/views.py` — قلب دمو (مهم‌ترین فایل)

```python
import json
import time

import redis
from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import render

from .models import Product
```

**قسمت importها:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`import json`</span> |<span dir='rtl'> «ابزار تبدیل داده به JSON و برعکس». JSON یه فرمت متنی ساده‌ست که Redis می‌فهمه. **چرا لازمه؟** چون Redis فقط رشته (text) قبول می‌کنه. باید لیست پایتون رو به رشته تبدیل کنیم. </span>|
| <span dir='ltr'>`import time`</span> |<span dir='rtl'> «ابزار زمان». <span dir='ltr'>`time.perf_counter()`</span> برای اندازه‌گیری دقیق زمان. </span>|
| <span dir='ltr'>`import redis`</span> |<span dir='rtl'> «کلاینت Redis برای پایتون». این کتابخانه از `requirements.txt` نصب شد. </span>|
| <span dir='ltr'>`from django.conf import settings`</span> |<span dir='rtl'> «دسترسی به `settings.py`». برای خوندن `REDIS_CACHE_DB`. </span>|
| <span dir='ltr'>`from django.http import JsonResponse`</span> |<span dir='rtl'> «برای برگرداندن پاسخ JSON». جای `render` که HTML برمی‌گردوند. </span>|
| <span dir='ltr'>`from django.shortcuts import render`</span> |<span dir='rtl'> «برای نمایش قالب HTML». </span>|
| <span dir='ltr'>`from .models import Product`</span> |<span dir='rtl'> «مدل `Product` رو از همین پوشه بیاور». نقطه (`.`) یعنی «همین پوشه». </span>|

</div>

**قسمت ثابت‌ها:**

```python
PRODUCT_CACHE_KEY = "products:list:top1000"
CACHE_TTL = 60
DB_HITS_NO_CACHE = "stats:db_hits_no_cache"
DB_HITS_WITH_CACHE = "stats:db_hits_with_cache"
SIMULATED_DB_LATENCY = 0.15
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`PRODUCT_CACHE_KEY = "products:list:top1000"`</span> |<span dir='rtl'> **«کلید کش».** یه اسم یکتا که Redis باهاش این لیست محصولات رو نگه می‌داره. مثل برچسب روی یخچال که می‌نویسیم «شیر»، «گوشت» و غیره. **چرا این‌طوری؟** قرارداد نام‌گذاری: `موضوع:نوع:جزئیات`. بعداً اگه بخوای کش رو پاک کنی، می‌تونی <span dir='ltr'>`products:*`</span> رو پاک کنی. </span>|
| <span dir='ltr'>`CACHE_TTL = 60`</span> |<span dir='rtl'> **«<span dir='ltr'>TTL</span> = ۶۰ ثانیه».** داده بعد از ۶۰ ثانیه خودکار از کش پاک می‌شه. </span>|
| <span dir='ltr'>`DB_HITS_NO_CACHE = "stats:db_hits_no_cache"`</span> |<span dir='rtl'> «کلید شمارنده‌ی برخورد به دیتابیس در حالت **بدون کش**». برای آمار. </span>|
| <span dir='ltr'>`DB_HITS_WITH_CACHE = "stats:db_hits_with_cache"`</span> |<span dir='rtl'> «کلید شمارنده‌ی برخورد به دیتابیس در حالت **با کش**». </span>|
| <span dir='ltr'>`SIMULATED_DB_LATENCY = 0.15`</span> |<span dir='rtl'> **«شبیه‌سازی تاخیر شبکه: ۱۵۰ میلی‌ثانیه».** در production، دیتابیس روی سرور جداگانه‌ست و هر کوئری ۵۰-۲۰۰ میلی‌ثانیه طول می‌کشه. این متغیر اون رو شبیه‌سازی می‌کنه. </span>|

</div>

**تابع `get_redis`:**

```python
def get_redis():
    return redis.Redis(
        host="localhost",
        port=6379,
        db=settings.REDIS_CACHE_DB,
        decode_responses=True,
    )
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`def get_redis():`</span> |<span dir='rtl'> «یه تابع تعریف کن که یه اتصال Redis برمی‌گردونه». </span>|
| <span dir='ltr'>`return redis.Redis(`</span> |<span dir='rtl'> «از کلاس `Redis` یه نمونه بساز و برگردون». </span>|
| <span dir='ltr'>`host="localhost"`</span> |<span dir='rtl'> «Redis روی همین کامپیوتر». اگه روی سرور دیگه بود، آدرسش رو می‌نوشتیم. </span>|
| <span dir='ltr'>`port=6379`</span> |<span dir='rtl'> «پورت پیش‌فرض Redis». </span>|
| <span dir='ltr'>`db=settings.REDIS_CACHE_DB`</span> |<span dir='rtl'> **«دیتابیس شماره ۲».** یعنی از `settings.REDIS_CACHE_DB` که مقدارش ۲ هست. </span>|
| <span dir='ltr'>`decode_responses=True`</span> |<span dir='rtl'> «داده‌ها رو خودکار از بایت به متن تبدیل کن». بدون این، <span dir='ltr'>`client.get()`</span> مقدار <span dir='ltr'>`b'hello'`</span> برمی‌گردوند نه <span dir='ltr'>`'hello'`</span>. </span>|

</div>

**تابع <span dir='ltr'>`_fetch_from_db`</span> — شبیه‌سازی دیتابیس کند:**

```python
def _fetch_from_db():
    time.sleep(SIMULATED_DB_LATENCY)
    return list(
        Product.objects.values("id", "name", "price", "category")[:1000]
    )
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`def _fetch_from_db():`</span> |<span dir='rtl'> «یه تابع داخلی برای گرفتن محصولات از دیتابیس». `_` یعنی «از بیرون صداش نزن، فقط داخلی». </span>|
| <span dir='ltr'>`time.sleep(SIMULATED_DB_LATENCY)`</span> |<span dir='rtl'> **«۱۵۰ میلی‌ثانیه صبر کن».** شبیه‌سازی تاخیر شبکه. این خط رو فقط برای دمو گذاشتیم تا تفاوت کش و دیتابیس واضح دیده بشه. </span>|
| <span dir='ltr'>`return list(`</span> |<span dir='rtl'> «نتیجه رو به لیست تبدیل کن و برگردون». </span>|
| <span dir='ltr'>`Product.objects.values("id", "name", "price", "category")`</span> |<span dir='rtl'> **«همه‌ی محصولات رو به‌شکل دیکشنری بگیر، فقط این ۴ ستون».** <span dir='ltr'>`.values(...)`</span> به‌جای برگردوندن شیء کامل `Product`، فقط ستون‌های مشخص‌شده رو برمی‌گردونه. **بهینه‌تر.** </span>|
| <span dir='ltr'>`[:1000]`</span> |<span dir='rtl'> «فقط ۱۰۰۰ تای اول». علامت <span dir='ltr'>`[:1000]`</span> یعنی «از اول تا ایندکس ۱۰۰۰». </span>|

</div>

**تابع <span dir='ltr'>`_serialize`</span>:**

```python
def _serialize(products):
    return [
        {
            "id": p["id"],
            "name": p["name"],
            "price": float(p["price"]),
            "category": p["category"],
        }
        for p in products
    ]
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`def _serialize(products):`</span> |<span dir='rtl'> «یه تابع برای تبدیل لیست محصولات به فرمت قابل ذخیره در Redis». </span>|
| <span dir='ltr'>`return [`</span> |<span dir='rtl'> «یه لیست جدید برگردون». </span>|
| <span dir='ltr'>`{`</span> |<span dir='rtl'> «هر عضو لیست، یه دیکشنری (داده‌ی ساختاریافته)». </span>|
| <span dir='ltr'>`"id": p["id"],`</span> |<span dir='rtl'> «کلید `id` رو برابر <span dir='ltr'>`p["id"]`</span> بذار». </span>|
| <span dir='ltr'>`"price": float(p["price"]),`</span> |<span dir='rtl'> **«قیمت رو به float تبدیل کن».** چرا؟ چون `DecimalField` مقدار `Decimal` برمی‌گردونه که JSON نمی‌تونه ذخیره‌ش کنه. باید به float تبدیل بشه. </span>|
| <span dir='ltr'>`for p in products`</span> |<span dir='rtl'> «این کار رو برای هر محصول انجام بده». این یه **list comprehension** (لیست فشرده) است. </span>|
| <span dir='ltr'>`]`</span> |<span dir='rtl'> پایان لیست. </span>|

</div>

**ویو `dashboard`:**

```python
def dashboard(request):
    return render(request, "shop/dashboard.html", {
        "ttl": CACHE_TTL,
        "cache_key": PRODUCT_CACHE_KEY,
    })
```

**تشریح:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`def dashboard(request):`</span> |<span dir='rtl'> «ویو داشبورد». `request` شیء درخواست HTTP. </span>|
| <span dir='ltr'>`return render(request, "shop/dashboard.html", {...})`</span> |<span dir='rtl'> «قالب `dashboard.html` رو با دو متغیر نمایش بده». <span dir='ltr'>`{"ttl": 60, "cache_key": "products:list:top1000"}`</span> به قالب پاس داده می‌شه تا توی صفحه نمایش داده بشه. </span>|

</div>

**ویو `products_without_cache` — بدون کش:**

```python
def products_without_cache(request):
    try:
        r = get_redis()
        r.ping()
    except redis.ConnectionError:
        return JsonResponse(
            {"error": "Redis not running. Start it with 'memurai-cli ping'."},
            status=500,
        )

    start = time.perf_counter()
    products = _fetch_from_db()
    r.incr(DB_HITS_NO_CACHE)
    elapsed = time.perf_counter() - start

    return JsonResponse({
        "source": "database",
        "count": len(products),
        "elapsed_seconds": round(elapsed, 4),
        "total_db_hits": int(r.get(DB_HITS_NO_CACHE) or 0),
    })
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`def products_without_cache(request):`</span> |<span dir='rtl'> «ویو تست بدون کش». </span>|
| <span dir='ltr'>`try:`</span> |<span dir='rtl'> «سعی کن این کارها رو انجام بدی». اگه خطا داد، برو توی `except`. </span>|
| <span dir='ltr'>`r = get_redis()`</span> |<span dir='rtl'> «به Redis وصل شو». </span>|
| <span dir='ltr'>`r.ping()`</span> |<span dir='rtl'> «تست کن که Redis جواب می‌ده». اگه جواب نده، `ConnectionError` می‌ده. </span>|
| <span dir='ltr'>`except redis.ConnectionError:`</span> |<span dir='rtl'> «اگه خطای اتصال رخ داد...». </span>|
| <span dir='ltr'>`return JsonResponse({"error": "..."}, status=500)`</span> |<span dir='rtl'> «...پاسخ خطا با status 500 برگردون». </span>|
| <span dir='ltr'>`start = time.perf_counter()`</span> |<span dir='rtl'> «زمان شروع رو با دقیق‌ترین تابع بگیر». </span>|
| <span dir='ltr'>`products = _fetch_from_db()`</span> |<span dir='rtl'> **«محصولات رو از دیتابیس بگیر».** این خط ۱۵۰ms طول می‌کشه (چون <span dir='ltr'>`_fetch_from_db`</span> شبیه‌سازی latency داره). </span>|
| <span dir='ltr'>`r.incr(DB_HITS_NO_CACHE)`</span> |<span dir='rtl'> **«شمارنده‌ی برخورد به دیتابیس (حالت بدون کش) رو ۱ واحد زیاد کن».** `incr` یه دستور atomic در Redis هست که شمارنده رو ۱ تا زیاد می‌کنه. </span>|
| <span dir='ltr'>`elapsed = time.perf_counter() - start`</span> |<span dir='rtl'> «زمان کل = زمان الان منهای زمان شروع». </span>|
| <span dir='ltr'>`return JsonResponse({...})`</span> |<span dir='rtl'> «جواب JSON برگردون». شامل: منبع (`database`)، تعداد محصولات، زمان سپری‌شده (۴ رقم اعشار)، تعداد کل برخوردها. </span>|
| <span dir='ltr'>`int(r.get(DB_HITS_NO_CACHE) or 0)`</span> |<span dir='rtl'> **«مقدار شمارنده رو از Redis بگیر».** اگه خالی بود (`None`)، صفر بذار. <span dir='ltr'>`int(...)`</span> یعنی به عدد صحیح تبدیل کن. </span>|

</div>

**ویو `products_with_cache` — با کش (مهم‌ترین بخش درس):**

```python
def products_with_cache(request):
    try:
        r = get_redis()
        r.ping()
    except redis.ConnectionError:
        return JsonResponse(
            {"error": "Redis not running. Start it with 'memurai-cli ping'."},
            status=500,
        )

    start = time.perf_counter()

    cached = r.get(PRODUCT_CACHE_KEY)
    if cached:
        serialized = json.loads(cached)
        source = "cache"
    else:
        products = _fetch_from_db()
        serialized = _serialize(products)
        r.setex(PRODUCT_CACHE_KEY, CACHE_TTL, json.dumps(serialized))
        r.incr(DB_HITS_WITH_CACHE)
        source = "database"

    elapsed = time.perf_counter() - start

    return JsonResponse({
        "source": source,
        "count": len(serialized),
        "elapsed_seconds": round(elapsed, 4),
        "total_db_hits": int(r.get(DB_HITS_WITH_CACHE) or 0),
    })
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`def products_with_cache(request):`</span> |<span dir='rtl'> «ویو تست با کش». </span>|
| <span dir='ltr'>`try: ... except:`</span> |<span dir='rtl'> مثل ویو قبلی — تست اتصال Redis. </span>|
| <span dir='ltr'>`start = time.perf_counter()`</span> |<span dir='rtl'> «زمان شروع». </span>|
| <span dir='ltr'>**`cached = r.get(PRODUCT_CACHE_KEY)`**</span> |<span dir='rtl'> **«کلید <span dir='ltr'>`products:list:top1000`</span> رو از Redis بگیر».** اگه وجود داشته باشه، مقدارش (رشته JSON) برمی‌گرده. اگه نداشته باشه، `None` برمی‌گرده. </span>|
| <span dir='ltr'>**`if cached:`**</span> |<span dir='rtl'> **«اگه کش خالی نبود»** (Cache Hit). </span>|
| <span dir='ltr'>`serialized = json.loads(cached)`</span> |<span dir='rtl'> **«رشته JSON رو به لیست پایتون تبدیل کن».** الان `serialized` یه لیست دیکشنری هست. </span>|
| <span dir='ltr'>`source = "cache"`</span> |<span dir='rtl'> «علامت بزن که از کش خونده شد». برای نمایش توی داشبورد. </span>|
| <span dir='ltr'>**`else:`**</span> |<span dir='rtl'> **«اگه کش خالی بود»** (Cache Miss). </span>|
| <span dir='ltr'>`products = _fetch_from_db()`</span> |<span dir='rtl'> «از دیتابیس بگیر» (<span dir='ltr'>~۱۵۰ms</span>). </span>|
| <span dir='ltr'>`serialized = _serialize(products)`</span> |<span dir='rtl'> «تبدیل به فرمت قابل ذخیره». </span>|
| <span dir='ltr'>**`r.setex(PRODUCT_CACHE_KEY, CACHE_TTL, json.dumps(serialized))`**</span> |<span dir='rtl'> **«ذخیره در کش با TTL».** <span dir='ltr'>`setex`</span> = <span dir='ltr'>SET</span> + <span dir='ltr'>EXpire</span>. کلید، TTL (۶۰ ثانیه)، مقدار (JSON رشته). بعد از ۶۰ ثانیه، Redis خودکار این کلید رو پاک می‌کنه. </span>|
| <span dir='ltr'>`r.incr(DB_HITS_WITH_CACHE)`</span> |<span dir='rtl'> «شمارنده‌ی برخورد (حالت با کش) رو زیاد کن». فقط وقتی Cache Miss باشه. </span>|
| <span dir='ltr'>`source = "database"`</span> |<span dir='rtl'> «علامت بزن که از دیتابیس خونده شد». </span>|
| <span dir='ltr'>`elapsed = time.perf_counter() - start`</span> |<span dir='rtl'> «زمان کل». </span>|
| <span dir='ltr'>`return JsonResponse({...})`</span> |<span dir='rtl'> «جواب JSON شامل: منبع، تعداد، زمان، برخوردها». </span>|

</div>

**این ویو، قلب درس ۱۲ است.** دقیقاً نشون می‌ده کش چطور کار می‌کنه:

<div align='right' dir='rtl'>

<span dir='rtl'>1. **اول چک کن:** آیا داده توی کش هست؟</span> <br>
<span dir='rtl'>2. **اگه هست:** از کش بخون (سریع، <span dir='ltr'>~0.01s</span>)</span> <br>
<span dir='rtl'>3. **اگه نیست:** از دیتابیس بخون (<span dir='ltr'>~0.15s</span>)، بعد **ذخیره در کش** برای دفعه‌ی بعد</span> <br>
<span dir='rtl'>4. **TTL:** بعد از ۶۰ ثانیه، Redis خودکار پاک می‌کنه و چرخه از نو شروع می‌شه</span> <br>

</div>

**ویو `clear_cache`:**

```python
def clear_cache(request):
    try:
        r = get_redis()
        r.delete(PRODUCT_CACHE_KEY)
        return JsonResponse({"status": "ok", "message": "Cache cleared"})
    except redis.ConnectionError:
        return JsonResponse({"error": "Redis not running."}, status=500)
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`def clear_cache(request):`</span> |<span dir='rtl'> «ویو پاک کردن دستی کش». برای تست. </span>|
| <span dir='ltr'>`r.delete(PRODUCT_CACHE_KEY)`</span> |<span dir='rtl'> **«کلید کش رو پاک کن».** با این کار، دفعه‌ی بعدی که `products_with_cache` صدا زده بشه، Cache Miss می‌شه. </span>|
| <span dir='ltr'>`return JsonResponse({"status": "ok", ...})`</span> |<span dir='rtl'> «پیام موفقیت برگردون». </span>|

</div>

**تکرار عمدی از درس‌های ۳ تا ۱۱:** <span dir='ltr'>`try/except`</span>، <span dir='ltr'>`JsonResponse`</span>، <span dir='ltr'>`time.perf_counter`</span> — همه توضیح داده شدند.

---

### 🔹 فایل `shop/urls.py`

```python
from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("api/products/no-cache/", views.products_without_cache, name="no_cache"),
    path("api/products/with-cache/", views.products_with_cache, name="with_cache"),
    path("api/cache/clear/", views.clear_cache, name="clear_cache"),
]
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from django.urls import path`</span> |<span dir='rtl'> «تابع `path` برای تعریف مسیر». </span>|
| <span dir='ltr'>`from . import views`</span> |<span dir='rtl'> «ماژول `views` همین پوشه». </span>|
| <span dir='ltr'>`path("", views.dashboard, name="dashboard")`</span> |<span dir='rtl'> «<span dir='ltr'>`/shop/` ← داشبورد». </span>|
| <span dir='ltr'>`path("api/products/no-cache/", views.products_without_cache, name="no_cache")`</span> |<span dir='rtl'> «<span dir='ltr'>`/shop/api/products/no-cache/`</span> ← ویو بدون کش». </span>|
| <span dir='ltr'>`path("api/products/with-cache/", views.products_with_cache, name="with_cache")`</span> |<span dir='rtl'> «<span dir='ltr'>`/shop/api/products/with-cache/`</span> ← ویو با کش». </span>|
| <span dir='ltr'>`path("api/cache/clear/", views.clear_cache, name="clear_cache")`</span> |<span dir='rtl'> «<span dir='ltr'>`/shop/api/cache/clear/`</span> ← پاک کردن کش». </span>|

</div>

**تکرار عمدی از درس‌های ۳ تا ۱۱.**

---

### 🔹 فایل `shop/management/commands/seed_products.py` — پر کردن دیتابیس

```python
import random

from django.core.management.base import BaseCommand

from shop.models import Product


class Command(BaseCommand):
    help = "Seed 10,000 products for caching demo"

    def handle(self, *args, **options):
        if Product.objects.count() >= 10000:
            self.stdout.write(self.style.WARNING(
                f"Already {Product.objects.count()} products. Skipping."
            ))
            return

        categories = ["Electronics", "Books", "Fashion", "Home", "Sports", "Toys"]
        products = [
            Product(
                name=f"Product {i + 1}",
                price=round(random.uniform(5, 500), 2),
                category=random.choice(categories),
            )
            for i in range(10000)
        ]

        Product.objects.bulk_create(products, batch_size=1000)
        self.stdout.write(self.style.SUCCESS(
            f"Created {Product.objects.count()} products"
        ))
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`import random`</span> |<span dir='rtl'> «ابزار اعداد تصادفی». برای قیمت و دسته‌بندی تصادفی. </span>|
| <span dir='ltr'>`from django.core.management.base import BaseCommand`</span> |<span dir='rtl'> **«کلاس `BaseCommand`».** هر دستور custom management command باید از این ارث ببره. </span>|
| <span dir='ltr'>`from shop.models import Product`</span> |<span dir='rtl'> «مدل `Product`». </span>|
| <span dir='ltr'>`class Command(BaseCommand):`</span> |<span dir='rtl'> «کلاس `Command`» (اسم ثابت). Django این اسم رو برای دستورات custom استفاده می‌کنه. </span>|
| <span dir='ltr'>`help = "Seed 10,000 products for caching demo"`</span> |<span dir='rtl'> «توضیح دستور». وقتی `python manage.py help` بزنی، این متن دیده می‌شه. </span>|
| <span dir='ltr'>`def handle(self, *args, **options):`</span> |<span dir='rtl'> **«متد اصلی دستور».** Django این متد رو صدا می‌زنه. <span dir='ltr'>`*args`</span> و <span dir='ltr'>`**options`</span> یعنی «هر آرگومان اضافه‌ای که از خط فرمان اومد». </span>|
| <span dir='ltr'>`if Product.objects.count() >= 10000:`</span> |<span dir='rtl'> «اگه قبلاً ۱۰,۰۰۰ محصول یا بیشتر ساختی...». </span>|
| <span dir='ltr'>`self.stdout.write(self.style.WARNING(...))`</span> |<span dir='rtl'> «...یه هشدار زرد چاپ کن». `self.stdout.write` = چاپ خروجی. `self.style.WARNING` = رنگ زرد. </span>|
| <span dir='ltr'>`return`</span> |<span dir='rtl'> «خارج شو (دوباره نساز)». </span>|
| <span dir='ltr'>`categories = [...]`</span> |<span dir='rtl'> «لیست دسته‌بندی‌ها». </span>|
| <span dir='ltr'>`products = [`</span> |<span dir='rtl'> «لیست محصولات جدید». </span>|
| <span dir='ltr'>`Product(`</span> |<span dir='rtl'> «یک نمونه از `Product` بساز (هنوز ذخیره نشده)». </span>|
| <span dir='ltr'>`name=f"Product {i + 1}",`</span> |<span dir='rtl'> «اسم: <span dir='ltr'>`Product 1`</span>، <span dir='ltr'>`Product 2`</span>، ...». </span>|
| <span dir='ltr'>`price=round(random.uniform(5, 500), 2),`</span> |<span dir='rtl'> «قیمت تصادفی بین ۵ تا ۵۰۰، با ۲ رقم اعشار». </span>|
| <span dir='ltr'>`category=random.choice(categories),`</span> |<span dir='rtl'> «دسته‌بندی تصادفی از لیست». </span>|
| <span dir='ltr'>`for i in range(10000)`</span> |<span dir='rtl'> «این کار رو ۱۰,۰۰۰ بار انجام بده». </span>|
| <span dir='ltr'>`]`</span> |<span dir='rtl'> پایان لیست. </span>|
| <span dir='ltr'>`Product.objects.bulk_create(products, batch_size=1000)`</span> |<span dir='rtl'> **«همه رو یک‌جا ذخیره کن».** `bulk_create` به‌جای ۱۰,۰۰۰ بار <span dir='ltr'>`save()`</span>، همه رو یک‌جا به دیتابیس می‌فرسته. `batch_size=1000` یعنی «هر بار ۱۰۰۰ تا». **این خیلی سریع‌تره.** </span>|
| <span dir='ltr'>`self.stdout.write(self.style.SUCCESS(...))`</span> |<span dir='rtl'> «پیام موفقیت سبز چاپ کن». </span>|

</div>

**تکرار عمدی:** <span dir='ltr'>`class`</span>، <span dir='ltr'>`def`</span>، <span dir='ltr'>`for`</span>، list comprehension — همه در درس‌های قبل توضیح داده شدند.

---

### 🔹 فایل `templates/shop/dashboard.html`

```html
<!DOCTYPE html>
<html>
<head>
  <title>Caching Demo</title>
  <style>...</style>
</head>
<body>
  <h1>⚡ Caching Demo</h1>
  ...
</body>
</html>
```

**تشریح بخش‌های کلیدی:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`<!DOCTYPE html>`</span> |<span dir='rtl'> «HTML5». </span>|
| <span dir='ltr'>`<h1>⚡ Caching Demo</h1>`</span> |<span dir='rtl'> «عنوان بزرگ». </span>|
| <span dir='ltr'>`<div class="card ok">`</span> |<span dir='rtl'> «کارت سبز (چه چیزهایی کش کنیم)». </span>|
| <span dir='ltr'>`<ul><li>...</li></ul>`</span> |<span dir='rtl'> «لیست نشانه‌دار». </span>|
| <span dir='ltr'>`<button onclick="test('no-cache')">Hit Database</button>`</span> |<span dir='rtl'> **«دکمه با event handler».** `onclick` یعنی «وقتی کلیک شد، تابع `test('no-cache')` رو صدا بزن». </span>|
| <span dir='ltr'>`<div id="result-no-cache" class="result empty">Not run yet</div>`</span> |<span dir='rtl'> «محل نمایش نتیجه». `id` برای دسترسی با JavaScript. </span>|
| <span dir='ltr'>`async function test(type) {`</span> |<span dir='rtl'> **«تابع async».** `async` یعنی «این تابع می‌تونه `await` داشته باشه». </span>|
| <span dir='ltr'>`const res = await fetch(...)`</span> |<span dir='rtl'> **«درخواست HTTP بفرست و منتظر پاسخ بمان».** `await` یعنی «صبر کن تا پاسخ بیاد». </span>|
| <span dir='ltr'>`const data = await res.json()`</span> |<span dir='rtl'> «پاسخ رو به شیء JavaScript تبدیل کن». </span>|
| <span dir='ltr'>`if (data.error)`</span> |<span dir='rtl'> «اگه پاسخ شامل خطا بود...». </span>|
| <span dir='ltr'>`result.className = "result " + (data.elapsed_seconds > 0.05 ? "slow" : "fast")`</span> |<span dir='rtl'> **«کلاس CSS رو تعیین کن».** اگه زمان بیشتر از ۰.۰۵s بود، قرمز (slow)، وگرنه سبز (fast). این یه **عملگر سه‌تایی** است: `شرط ? اگر_درست : اگر_غلط`. </span>|
| <span dir='ltr'>`result.innerHTML = \`...\``</span> |<span dir='rtl'> «محتوای HTML رو تنظیم کن». بک‌تیک (\`) یعنی template literal — می‌شه متغیرها رو داخلش گذاشت. </span>|
| <span dir='ltr'>`${data.source}`</span> |<span dir='rtl'> «مقدار `data.source` رو اینجا بذار». </span>|
| <span dir='ltr'>`clearCache()`</span> |<span dir='rtl'> «تابع پاک کردن کش». </span>|
| <span dir='ltr'>`await fetch("/shop/api/cache/clear/")`</span> |<span dir='rtl'> «درخواست به endpoint پاک کردن کش». </span>|
| <span dir='ltr'>`alert("Cache cleared...")`</span> |<span dir='rtl'> «یه پیام popup نشون بده». </span>|

</div>

**تکرار عمدی از درس‌های ۴، ۶، ۹، ۱۰:** <span dir='ltr'>`fetch`</span>، <span dir='ltr'>`async/await`</span>، <span dir='ltr'>`innerHTML`</span>، template literal — همه توضیح داده شدند.

---

## 🚀 بخش ۹: اجرا و تست

### راه‌اندازی

```powershell
cd projects/12-caching-intro-demo
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_products
python manage.py runserver
```

### تست

<div align='right' dir='rtl'>

<span dir='rtl'>1. برو به <span dir='ltr'>`http://127.0.0.1:8000/shop/`</span></span> <br>
<span dir='rtl'>2. روی **Hit Database** کلیک کن ← <span dir='ltr'>~0.16s</span>، `total_db_hits` زیاد می‌شه</span> <br>
<span dir='rtl'>3. روی **Clear Cache** کلیک کن</span> <br>
<span dir='rtl'>4. روی **Hit Cache** کلیک کن (بار اول) ← `source: database`، <span dir='ltr'>~0.16s</span></span> <br>
<span dir='rtl'>5. روی **Hit Cache** کلیک کن (بار دوم) ← <span dir='ltr'>`source: cache`</span>، <span dir='ltr'>**~0.01s**</span>، <span dir='ltr'>`total_db_hits`</span> ثابت</span> <br>
<span dir='rtl'>6. **تفاوت ۱۰-۱۸ برابر** رو ببین</span> <br>

</div>

---

## ✅ بخش ۱۰: چک‌لیست موفقیت

<div align='right' dir='rtl'>

<span dir='rtl'>• [ ] <span dir='ltr'>`memurai-cli ping`</span> ← `PONG`</span> <br>
<span dir='rtl'>• [ ] ۱۰,۰۰۰ محصول در دیتابیس</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>Hit Database</span> ← `total_db_hits` هر بار زیاد می‌شه</span> <br>
<span dir='rtl'>• [ ] Hit Cache بار اول ← `source: database`</span> <br>
<span dir='rtl'>• [ ] Hit Cache بار دوم ← <span dir='ltr'>`source: cache`</span>، <span dir='ltr'>`total_db_hits`</span> ثابت</span> <br>
<span dir='rtl'>• [ ] Clear Cache ← بار بعد `source: database` می‌شه</span> <br>
<span dir='rtl'>• [ ] **تفاوت زمان:** بدون کش <span dir='ltr'>~0.16s</span>، با کش <span dir='ltr'>~0.01s</span></span> <br>
<span dir='rtl'>• [ ] بعد از ۱ دقیقه، TTL تموم می‌شه و دوباره از دیتابیس می‌خونه</span> <br>

</div>

---

## 🧪 بخش ۱۱: عیب‌یابی

### مشکل ۱: `Redis not running`

**علت:** Memurai یا Redis خاموشه.

**راه‌حل:** `memurai-cli ping` ← اگه `PONG` نداد، روشن کن.

### مشکل ۲: کش سریع‌تر از دیتابیس نیست

**علت:** SQLite محلی خیلی سریعه. توی dev، تفاوت کمه.

**راه‌حل:** `SIMULATED_DB_LATENCY = 0.15` رو تنظیم کن (شبیه‌سازی دیتابیس راه دور).

### مشکل ۳: بعد از ۱ دقیقه، کش خالی می‌شه

**علت:** این **درست** کار می‌کنه! <span dir='ltr'>TTL</span> = ۶۰ ثانیه.

**راه‌حل:** اگه TTL بیشتر می‌خوای، `CACHE_TTL = 300` بذار (۵ دقیقه).

### مشکل ۴: `seed_products` کند اجرا می‌شه

**علت:** ۱۰,۰۰۰ ردیف زیاده.

**راه‌حل:** چند ثانیه صبر کن. `bulk_create` سریع‌ترین روشه.

---

## 🧠 بخش ۱۲: جمع‌بندی و مفاهیم کلیدی

<div align='right' dir='rtl'>

<span dir='rtl'>1. **کش** = یه انبار سریع بین برنامه و دیتابیس. مثل یخچال.</span> <br>
<span dir='rtl'>2. **چه چیزهایی کش کنیم:** داده‌های پرکاربرد، محاسبه‌شون گران، کمی کهنه بودنشون اشکالی نداره، مشترک بین همه، دسترسی مکرر.</span> <br>
<span dir='rtl'>3. **چه چیزهایی نکشیم:** داده‌های شخصی (per-user)، حساس به زمان واقعی، مالی/تراکنشی، یک‌بارمصرف، دائماً در حال تغییر.</span> <br>
<span dir='rtl'>4. **TTL** = زمان انقضا. بعد از ۶۰ ثانیه، Redis خودکار پاک می‌کنه.</span> <br>
<span dir='rtl'>5. **Cache Hit** = داده توی کش بود (سریع). **Cache Miss** = داده توی کش نبود (کند).</span> <br>
<span dir='rtl'>6. **Hit Rate** = درصد برخوردها. بالای ۵۰٪ = کش مؤثر.</span> <br>
<span dir='rtl'>7. <span dir='ltr'>**`setex`**</span> = <span dir='ltr'>SET</span> + <span dir='ltr'>EXpire</span> (ذخیره با TTL). **`get`** = خوندن. **`delete`** = پاک کردن. **`incr`** = شمارنده atomic.</span> <br>
<span dir='rtl'>8. **Redis DB 2** برای کش — DB 0 صف، DB 1 نتیجه.</span> <br>
<span dir='rtl'>9. **کش همیشه سریع‌تر نیست.** توی dev با SQLite محلی ممکنه کندتر هم باشه. توی production با دیتابیس راه دور، ۱۰-۱۰۰ برابر سریع‌تره.</span> <br>
<span dir='rtl'>10. **معیار طلایی:** اگه داده‌ی پرکاربرد داری که کوئری‌ش کند یا گران‌قیمته، کشش کن.</span> <br>

</div>

---

## ⚠️ بخش ۱۳: نکته امنیتی

این پروژه از مقادیر پیش‌فرض **توسعه** استفاده می‌کند. برای production:

<div align='center' dir='rtl'>

| تنظیم |<span dir='rtl'> فعلی (dev) </span>|<span dir='rtl'> نیاز production </span>|
|-------|-----------|-----------------|
| <span dir='ltr'>`SECRET_KEY`</span> |<span dir='rtl'> پیش‌فرض </span>|<span dir='rtl'> راز تصادفی در <span dir='ltr'>`.env`</span> </span>|
| <span dir='ltr'>`DEBUG`</span> | <span dir='ltr'>`True`</span> | <span dir='ltr'>`False`</span> |
| <span dir='ltr'>`ALLOWED_HOSTS`</span> |<span dir='rtl'> پیش‌فرض </span>|<span dir='rtl'> دامنه‌ی واقعی </span>|
| <span dir='ltr'>Redis auth</span> |<span dir='rtl'> ندارد </span>|<span dir='rtl'> رمز + <span dir='ltr'>`bind 127.0.0.1`</span> </span>|

</div>

**کجا پوشش می‌دهیم:** درس ۲۸ تا ۳۲ (فصل دیپلوی).

---

## ⏭ بخش ۱۴: جلسه بعد

**درس ۱۳ — پیکربندی Redis به عنوان کش در جنگو**

فایل: `fa/13-configuring-redis-cache/README.md`

**قبل از جلسه بعد:** پروژه ۱۲ را یک بار دیگر از صفر بساز و کدها را **خودت تایپ کن**.
