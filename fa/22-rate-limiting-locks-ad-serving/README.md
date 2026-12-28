<div align='right' dir='rtl'>

[🇬🇧 English](/en/22-rate-limiting-locks-ad-serving/README.md)

</div>

# درس ۲۲ — <span dir='ltr'>Rate Limiting</span> + <span dir='ltr'>Locks</span> + <span dir='ltr'>Ad Serving</span>

## 🎯 هدف این درس

<div align='right' dir='rtl'>

<span dir='rtl'>در پایان این درس:</span> <br>
<span dir='rtl'>• می‌فهمی **<span dir='ltr'>Rate Limiting</span>** (محدودکردن نرخ درخواست) چیه و چرا هر پلتفرم واقعی بهش نیاز داره.</span> <br>
<span dir='rtl'>• یاد می‌گیری **<span dir='ltr'>Distributed Lock</span>** (قفل توزیع‌شده) چطور جلوی پردازش همزمان رو می‌گیره.</span> <br>
<span dir='rtl'>• یاد می‌گیری **<span dir='ltr'>Frequency Capping</span>** (سقف نمایش) چیه و چطور با <span dir='ltr'>Redis</span> پیاده می‌شه.</span> <br>
<span dir='rtl'>• **زبان <span dir='ltr'>Lua</span>** رو از صفر یاد می‌گیری — چرا هست، چطور کار می‌کنه، و چطور کد چندمرحله‌ای رو **اتمیک** می‌کنه.</span> <br>
<span dir='rtl'>• **هر خط از هر فایل** رو کامل، کلمه‌به‌کلمه، با **هدف** هر بخش یاد می‌گیری.</span> <br>
<span dir='rtl'>• **۶ نوع تبلیغ واقعی** رو پیاده می‌کنی — بنر، ویدیوی <span dir='ltr'>Pre-roll</span>، ویدیوی <span dir='ltr'>Mid-roll</span>، صوتی، <span dir='ltr'>Interstitial</span>، <span dir='ltr'>Native</span>.</span> <br>
<span dir='rtl'>• **پلیرهای واقعی <span dir='ltr'>HTML5</span>** رو یاد می‌گیری — نه دکمه‌ی نمایشی.</span> <br>
<span dir='rtl'>• **داشبورد اختصاصی** با نمودار <span dir='ltr'>Chart.js</span> و جدول آماری می‌سازی.</span> <br>
<span dir='rtl'>• چون این **آخرین درس فصل مینی‌پروژه‌ها**ست، **<span dir='ltr'>Celery</span> + <span dir='ltr'>Redis</span> + <span dir='ltr'>Lua</span>** رو در قالب یه **سناریوی داستانی جذاب** کامل مرور می‌کنیم.</span> <br>

</div>

---

## 🧠 بخش ۱: این پروژه چیه؟

<div align='right' dir='rtl'>

### <span dir='rtl'>تصور کن...</span> <br>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>تو یه **پلتفرم تبلیغات آنلاین** داری. یه شرکت تبلیغاتی بهت گفته: «ما می‌خوایم تبلیغاتمون رو نشون کاربرا بدیم، ولی **نه هر بار که صفحه باز می‌شه**!»</span> <br>
<span dir='rtl'>**سه قانون سخت‌گیرانه** داریم:</span> <br>
<span dir='rtl'>۱. **<span dir='ltr'>Rate Limiting</span>** — هر <span dir='ltr'>IP</span> (آدرس اینترنتی کاربر) حداکثر **۶۰ درخواست در دقیقه**. بیشتر از اون ← جواب <span dir='ltr'>`429 Too Many Requests`</span> (یعنی «زیادی درخواست دادی، آروم‌تر»).</span> <br>
<span dir='rtl'>۲. **<span dir='ltr'>Frequency Capping</span>** — هر کاربر، هر تبلیغ رو حداکثر **۳ بار در ساعت** ببینه. بیشتر ← تبلیغ نمایش داده نمی‌شه.</span> <br>
<span dir='rtl'>۳. **<span dir='ltr'>Distributed Lock</span>** — اگه دو <span dir='ltr'>Worker</span> (کارگر پس‌زمینه) همزمان بخوان یه تبلیغ رو نشون بدن، **فقط یکی** برنده بشه. اون یکی رد می‌شه.</span> <br>

</div>

### مشکل چیه؟ (و چرا این‌همه ابزار لازمه)

<div align='right' dir='rtl'>

<span dir='rtl'>**۱. بدون <span dir='ltr'>Rate Limiting</span>:** یه ربات می‌تونه در ۱ ثانیه ۱۰,۰۰۰ درخواست بفرسته ← سرور کرش می‌کنه یا هزینه‌ی ترافیک منفجر می‌شه.</span> <br>
<span dir='rtl'>**۲. بدون <span dir='ltr'>Frequency Capping</span>:** کاربر **همون تبلیغ رو ۵۰ بار** می‌بینه ← دیگه کلیک نمی‌کنه ← <span dir='ltr'>CTR</span> (نرخ کلیک) صفر می‌شه ← تبلیغ‌دهنده پولش هدر می‌ره.</span> <br>
<span dir='rtl'>**۳. بدون <span dir='ltr'>Lock</span>:** دو <span dir='ltr'>Worker</span> همزمان تبلیغ رو می‌بینن ← دو بار از بودجه‌ی تبلیغ‌دهنده کم می‌شه ← ظلم به تبلیغ‌دهنده.</span> <br>
<span dir='rtl'>**۴. بدون <span dir='ltr'>Atomic</span> (اتمیک):** کد پایتون «بخون ← چک کن ← زیاد کن» می‌نویسه ← بین «بخون» و «زیاد کن» یه درخواست دیگه وارد می‌شه ← هر دو «۰» می‌بینن ← هر دو «۱» می‌کنن ← اشتباه! **اینجاست که <span dir='ltr'>Lua</span> وارد می‌شه.**</span> <br>

</div>

### داستان روزمره

<div align='right' dir='rtl'>

تصور کن یه **بقالی** داری. یه مشتری می‌خواد **۱۰ کیلو تخمه** بخره. اگه همون لحظه یه مشتری دیگه هم بیاد، ممکنه هردو با هم بردارن ← **دو برابر**. راه‌حل ساده: یه **قفل** روی صندوق. هر که قفل رو گرفت، اول کارش رو انجام بده. **این دقیقاً <span dir='ltr'>Distributed Lock</span> است.** در پلتفرم تبلیغات، این قفل از **نمایش دوگانه‌ی تبلیغ** جلوگیری می‌کنه.

</div>

### این پروژه در بازار کار چه استفاده‌ای داره؟

<div align='right' dir='rtl'>

هر پلتفرم **<span dir='ltr'>Ad Tech</span>** (تکنولوژی تبلیغات) / **<span dir='ltr'>SaaS</span>** (نرم‌افزار به‌عنوان سرویس) که تبلیغات نمایش می‌ده، همین الگو رو داره:

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>• **<span dir='ltr'>Ad Tech</span>** — <span dir='ltr'>Google Ads</span>، <span dir='ltr'>Meta Ads</span>، پلتفرم‌های برنامه‌ای</span> <br>
<span dir='rtl'>• **فروشگاه آنلاین** — محصولات اسپانسرشده، بنر تخفیف</span> <br>
<span dir='rtl'>• **رسانه** — <span dir='ltr'>Pre-roll/Mid-roll</span> یوتیوب، تبلیغ صوتی اسپاتیفای</span> <br>
<span dir='rtl'>• **اپ موبایل** — <span dir='ltr'>Interstitial</span> (صفحه‌ی میانی)، ویدیوی جایزه‌دار</span> <br>
<span dir='rtl'>• **وبلاگ/خبر** — <span dir='ltr'>Native Ads</span> (تبلیغ هم‌شکل محتوا)، بنر کنار صفحه</span> <br>
<span dir='rtl'>**همه‌شون یه الگو دارن:** «درخواست ← چک <span dir='ltr'>Rate</span> ← چک <span dir='ltr'>Frequency</span> ← قفل ← چک بودجه ← نمایش».</span> <br>

</div>

---

## 🛠️ بخش ۲: چه چیزهایی می‌سازیم؟

### مدل‌های دامنه (<span dir='ltr'>`ads/models.py`</span>)

<div align='right' dir='rtl'>

<span dir='rtl'>**مدل** یعنی «جدول دیتابیس». هر مدل = یه جدول.</span> <br>
<span dir='rtl'>۱. **<span dir='ltr'>`Ad`</span>** — یه کمپین تبلیغاتی: عنوان، نوع، جایگاه، بودجه، سقف‌ها، مدیا.</span> <br>
<span dir='rtl'>۲. **<span dir='ltr'>`AdImpression`</span>** — هر بار که یه تبلیغ نمایش داده می‌شه، یه ردیف اینجا ثبت می‌شه: کاربر، <span dir='ltr'>IP</span>، هزینه، کلیک، رد، تکمیل.</span> <br>
<span dir='rtl'>۳. **<span dir='ltr'>`DailyAdStat`</span>** — آمار تجمیع‌شده‌ی روزانه (پر شده توسط <span dir='ltr'>Beat</span> — یعنی زمان‌بند <span dir='ltr'>Celery</span>).</span> <br>

</div>

### سرویس‌های <span dir='ltr'>Redis</span> (<span dir='ltr'>`ads/services/`</span>)

<div align='right' dir='rtl'>

<span dir='rtl'>• **<span dir='ltr'>`redis_client.py`</span>** — اتصال مشترک به <span dir='ltr'>Redis</span> (دیتابیس شماره ۳).</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`rate_limiter.py`</span>** — پنجره‌ی لغزان (<span dir='ltr'>Sliding Window</span>) با <span dir='ltr'>Lua</span> + <span dir='ltr'>Sorted Set</span>.</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`lock.py`</span>** — <span dir='ltr'>SET NX EX</span> + آزادسازی با <span dir='ltr'>Lua</span>.</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`frequency_capper.py`</span>** — <span dir='ltr'>INCR</span> + <span dir='ltr'>EXPIRE</span> به ازای هر کاربر و هر تبلیغ.</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`ad_selector.py`</span>** — انتخاب و نمایش اتمیک (قفل ← فرکانس ← بودجه ← ثبت نمایش).</span> <br>

</div>

### تسک‌های <span dir='ltr'>Celery</span> (<span dir='ltr'>`ads/tasks.py`</span>)

<div align='right' dir='rtl'>

<span dir='rtl'>۱. **<span dir='ltr'>`record_click`</span>** — ثبت کلیک به‌صورت ناهمگام (کاربر منتظر نمی‌مونه).</span> <br>
<span dir='rtl'>۲. **<span dir='ltr'>`aggregate_daily_stats`</span>** — <span dir='ltr'>Beat</span> ساعتی: آمار دیروز ← <span dir='ltr'>`DailyAdStat`</span>.</span> <br>
<span dir='rtl'>۳. **<span dir='ltr'>`cleanup_old_impressions`</span>** — <span dir='ltr'>Beat</span> روزانه: حذف نمایش‌های قدیمی‌تر از ۹۰ روز.</span> <br>

</div>

### <span dir='ltr'>UI</span> (رابط کاربری)

<div align='right' dir='rtl'>

<span dir='rtl'>• **<span dir='ltr'>`home.html`</span>** — ۳ اسلات تبلیغ (بالا/وسط/پایین).</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`blog.html`</span>** — ۴ اسلات (بالا/میانی/کنار/پایین).</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`video.html`</span>** — پلیر واقعی <span dir='ltr'>HTML5</span> با <span dir='ltr'>Pre-roll</span> + <span dir='ltr'>Mid-roll</span>.</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`audio.html`</span>** — پلیر واقعی صوتی با <span dir='ltr'>Mid-roll</span>.</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`app_simulator.html`</span>** — اپ قفل؛ باز شدن با تبلیغ یا پریمیوم.</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`dashboard.html`</span>** — ۶ کارت + ۳ نمودار <span dir='ltr'>Chart.js</span> + جدول per-ad.</span> <br>

</div>

---

## 🧰 بخش ۳: پیش‌نیازها

<div align='right' dir='rtl'>

### <span dir='rtl'>۱. `Python 3.10` یا بالاتر</span> <br>

</div>

```powershell
python --version
```

<div align='right' dir='rtl'>

<span dir='rtl'>**انتظار:** چیزی مثل `Python 3.14.0`.</span> <br>

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'>۲. `Redis` در حال اجرا</span> <br>

</div>

```powershell
memurai-cli ping
```

<div align='right' dir='rtl'>

<span dir='rtl'>**انتظار:** `PONG`. اگه نه، در PowerShell **به‌عنوان Administrator** باز کن و بزن:</span> <br>
<span dir='rtl'>`Start-Service Memurai`</span> <br>

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'>۳. `Django 5.2.8` یا بالاتر</span> <br>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>⚠️ اگه از <span dir='ltr'>`Python 3.14`</span> استفاده می‌کنی، <span dir='ltr'>`Django 5.0.x`</span> کرش می‌کنه (خطای <span dir='ltr'>`AttributeError: 'super' object has no attribute 'dicts'`</span>). پس `Django` باید <span dir='ltr'>`>=5.2.8`</span> باشه.</span> <br>

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'>۴. ویندوز: `Worker Celery` با <span dir='ltr'>`--pool=solo`</span></span> <br>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>⚠️ روی ویندوز، `Worker` پیش‌فرض (`prefork`) کار نمی‌کنه. باید <span dir='ltr'>`--pool=solo`</span> استفاده کنی. این یعنی «یک کارگر، یک تسک در لحظه».</span> <br>

</div>

---

## 📚 بخش ۴: مرور کامل <span dir='ltr'>Celery</span> + <span dir='ltr'>Redis</span> + <span dir='ltr'>Lua</span> (سناریوی رستوران)

<div align='right' dir='rtl'>

چون این **آخرین درس فصل مینی‌پروژه‌ها**ست، بیا همه‌چیز رو با یه سناریوی ساده مرور کنیم. بعدش وارد پروژه‌های بزرگ وب‌سایت‌سازی می‌شیم و این پایه‌ها **حیاتی** هستن.

</div>

### 🍽️ سناریو: رستوران «جنگو کیچن»

<div align='right' dir='rtl'>

تصور کن یه رستوران شلوغ داریم به اسم **«جنگو کیچن»**. مشتری‌ها می‌آن، سفارش می‌دن، آشپزها غذا می‌پزن، مدیر رستوران برنامه‌ریزی می‌کنه.

</div>

<div align='right' dir='rtl'>

**بازیگران اصلی:**

</div>

<div align='center' dir='rtl'>

| نقش در رستوران |<span dir='rtl'> معادل در Django/Celery </span>| کجای این پروژه |
|---------------|-----------------------|----------------|
|<span dir='rtl'> **مشتری** </span>|<span dir='rtl'> کاربر (User) </span>|<span dir='rtl'> کسی که سایت رو باز می‌کنه </span>|
|<span dir='rtl'> **گارسون** </span>|<span dir='rtl'> تسک <span dir='ltr'>Celery</span> (Task) </span>|<span dir='ltr'> `record_click` </span>|
|<span dir='rtl'> **آشپز** </span>|<span dir='ltr'> Worker Celery </span>|<span dir='rtl'> پردازش‌کننده‌ی تسک‌ها </span>|
|<span dir='rtl'> **مدیر شیفت** </span>|<span dir='ltr'> Celery Beat </span>|<span dir='ltr'> `aggregate_daily_stats` </span>|
|<span dir='rtl'> **تخته‌ی سفارش‌ها** </span>|<span dir='ltr'> <span dir='ltr'>Broker</span> (Redis DB 0) </span>|<span dir='rtl'> صف تسک‌ها </span>|
|<span dir='rtl'> **تخته‌ی آماده‌ها** </span>|<span dir='ltr'> <span dir='ltr'>Result Backend</span> (Redis DB 1) </span>|<span dir='rtl'> نتیجه‌ی تسک‌ها </span>|
|<span dir='rtl'> **یخچال** </span>|<span dir='ltr'> <span dir='ltr'>Django Cache</span> (Redis DB 2) </span>|<span dir='rtl'> کش عمومی </span>|
|<span dir='rtl'> **قفسه‌ی تبلیغات** </span>|<span dir='ltr'> Redis DB 3 </span>|<span dir='ltr'> Rate Limit + Lock + Frequency </span>|
|<span dir='rtl'> **نگهبان در** </span>|<span dir='ltr'> Rate Limiter </span>|<span dir='ltr'> `rate_limiter.py` </span>|
|<span dir='rtl'> **تابلوی «مشغول»** </span>|<span dir='ltr'> Distributed Lock </span>|<span dir='ltr'> `lock.py` </span>|
|<span dir='rtl'> **دفتر «چند بار دیدی»** </span>|<span dir='ltr'> Frequency Capper </span>|<span dir='ltr'> `frequency_capper.py` </span>|
|<span dir='rtl'> **آشپز چندکاره** </span>|<span dir='ltr'> Lua Script </span>|<span dir='ltr'> `rate_limiter.py`, `lock.py`, `frequency_capper.py` </span>|

</div>

---

<div align='right' dir='rtl'>

### <span dir='rtl'>۱) <span dir='ltr'>Celery</span> چیه؟ (گارسون)</span>

</div>

<div align='right' dir='rtl'>

**<span dir='ltr'>Celery</span>** یه **صف تسک** است. تسک یعنی «کار». وقتی کاربر کلیک می‌کنه، به‌جای اینکه خودمون توی `request` انجام بدیم، به **گارسون** می‌دیم و می‌گیم «برو بده به آشپز».

</div>

```python
from ads.tasks import record_click  # در views.py یا هر جایی

record_click.delay(impression_id)   # ← گارسون می‌ره سفارش رو به آشپز می‌ده
```

<div align='right' dir='rtl'>

<span dir='rtl'><span dir='ltr'>`.delay()`</span> یعنی «همین الان نرو، فقط سفارش رو ثبت کن و برگرد». این کار **فوری** جواب می‌ده. کاربر بلاک نمی‌شه. آشپز (Worker) بعداً سفارش رو برمی‌داره و می‌پزه.</span>

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'>۲) <span dir='ltr'>Redis</span> چیه؟ (انبار چندمنظوره)</span>

</div>

<div align='right' dir='rtl'>

**<span dir='ltr'>Redis</span>** یه **دیتابیس کلید-مقدار** (Key-Value) خیلی سریعه — همه‌چیز توی **حافظه (RAM)** ذخیره می‌شه، نه روی دیسک. سرعتش در حد **میکروثانیه**ست.

</div>

<div align='right' dir='rtl'>

**چرا برای این پروژه حیاتیه؟** چون کارهایی که باید **سریع و اتمیک** باشن (چک شمارنده، گرفتن قفل، ثبت اسلاید پنجره) روی دیسک کند می‌شن. <span dir='ltr'>Redis</span> توی حافظه‌ست ← میکروثانیه‌ای.

</div>

### ۳) ساختارهای داده‌ی <span dir='ltr'>Redis</span> که استفاده می‌کنیم

<div align='right' dir='rtl'>

<span dir='ltr'>Redis</span> چند نوع **ساختار داده** داره. ما ۳ تاش رو استفاده می‌کنیم:

</div>

<div align='center' dir='rtl'>

| ساختار | تعریف ساده | توی این پروژه | دستورات کلیدی |
|--------|-----------|--------------|--------------|
| <span dir='rtl'>**String** (رشته) </span>|<span dir='rtl'> یه مقدار تک </span>|<span dir='rtl'> قفل (<span dir='ltr'>`SET NX EX`</span>) </span>|<span dir='ltr'> `SET`, `GET`, `DEL` </span>|
| <span dir='rtl'>**String** (شمارنده) </span>|<span dir='rtl'> عدد </span>| شمارنده‌ی فرکانس </span>|<span dir='ltr'> `INCR`, `EXPIRE` </span>|
| <span dir='rtl'>**Sorted Set** (مجموعه‌ی مرتب) </span>|<span dir='rtl'> لیست با «امتیاز» </span>|<span dir='rtl'> پنجره‌ی لغزان Rate Limiter </span>|<span dir='ltr'> `ZADD`, `ZREMRANGEBYSCORE`, `ZCARD` </span>|

</div>

<div align='right' dir='rtl'>

**مثال روزمره برای Sorted Set:** تصور کن یه **نردبان** که هر پله یه **زمان** داره. می‌تونی بگی «هر پله‌ای که زمانش قدیمی‌تر از ۶۰ ثانیه‌ست رو بشکن». <span dir='ltr'>Redis</span> با `ZREMRANGEBYSCORE` دقیقاً همین کار رو می‌کنه. `ZCARD` می‌گه «چند پله مونده؟».

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'>۴) <span dir='ltr'>Lua</span> چیه؟ (آشپز چندکاره‌ی اتمیک)</span>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>**<span dir='ltr'>Lua</span>** یه **زبان برنامه‌نویسی خیلی کوچیک** است — فقط ۲۰ کلمه‌ی کلیدی داره. **<span dir='ltr'>Redis</span> یه مفسر (Interpreter) <span dir='ltr'>Lua</span> داخل خودش داره.**</span>

</div>

<div align='right' dir='rtl'>

**چرا حیاتیه؟** چون وقتی یه اسکریپت <span dir='ltr'>Lua</span> رو به <span dir='ltr'>Redis</span> می‌فرستی (با دستور `EVAL`)، <span dir='ltr'>Redis</span> **کل اسکریپت رو به‌صورت یک عملیات اتمیک** اجرا می‌کنه. یعنی **هیچ دستور دیگه‌ای نمی‌تونه وسط کارش بپره.**

</div>

#### مشکل بدون <span dir='ltr'>Lua</span> (Race Condition)

<div align='right' dir='rtl'>

فرض کن می‌خوایم بگیم «اگه شمارنده <span dir='ltr'>< ۳</span> بود، یکی بهش اضافه کن». با پایتون می‌نویسیم:

</div>

```python
count = redis.get("counter")       # ① بخون
if int(count) < 3:                  # ② چک کن
    redis.incr("counter")           # ③ زیاد کن
```

<div align='right' dir='rtl'>

**اگه دو درخواست همزمان بیان:**

</div>

<div align='center' dir='rtl'>

| زمان |<span dir='rtl'> درخواست A </span>|<span dir='rtl'> درخواست B </span>| شمارنده |
|------|-----------|-----------|---------|
|<span dir='ltr'> ۱ </span>|<span dir='ltr'> `get` → ۰ </span>| |<span dir='ltr'> ۰ </span>|
|<span dir='ltr'> ۲ </span>| |<span dir='ltr'> `get` → ۰ </span>|<span dir='ltr'> ۰ </span>|
|<span dir='ltr'> ۳ </span>|<span dir='rtl'> چک: <span dir='ltr'>۰ < ۳</span> ✓ </span>| |<span dir='ltr'> ۰ </span>|
|<span dir='ltr'> ۴ </span>| |<span dir='rtl'> چک: <span dir='ltr'>۰ < ۳</span> ✓ </span>|<span dir='ltr'> ۰ </span>|
|<span dir='ltr'> ۵ </span>|<span dir='ltr'> `incr` → ۱ </span>| |<span dir='ltr'> ۱ </span>|
|<span dir='ltr'> ۶ </span>| |<span dir='ltr'> `incr` → ۲ </span>|<span dir='ltr'> ۲ </span>|

</div>

<div align='right' dir='rtl'>

**نتیجه:** هر دو درخواست «موفق» شدن، در حالی که باید فقط یکی موفق بشه! این اسمش **<span dir='ltr'>Race Condition</span>** (شرط مسابقه) است. **مشکل کلاسیک سیستم‌های همزمان.**

</div>

#### راه‌حل با <span dir='ltr'>Lua</span> (اتمیک)

<div align='right' dir='rtl'>

با <span dir='ltr'>Lua</span>، **کل منطق ①②③ به‌عنوان یک بلوک** به <span dir='ltr'>Redis</span> فرستاده می‌شه. <span dir='ltr'>Redis</span> تضمین می‌کنه که **هیچ درخواست دیگه‌ای** وسط اجرای این بلوک وارد نشه. یعنی درخواست A کل بلوک رو اجرا می‌کنه، بعد درخواست B شروع می‌شه. **هیچ‌وقت قاطی نمی‌شن.**

</div>

```lua
-- Lua script
local count = tonumber(redis.call('GET', KEYS[1]) or '0')
if count >= 3 then
    return 0
end
redis.call('INCR', KEYS[1])
return 1
```

<div align='right' dir='rtl'>

**معنی خط‌به‌خط:** <br>
<span dir='rtl'>• <span dir='ltr'>`local count = ...`</span> — یه متغیر محلی می‌سازه به اسم `count`.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`redis.call('GET', KEYS[1])`</span> — به <span dir='ltr'>Redis</span> می‌گه «مقدار کلید اول رو بخون». <span dir='ltr'>`KEYS[1]`</span> = «کلید اولی که از پایتون فرستادی».</span> <br>
<span dir='rtl'>• <span dir='ltr'>`or '0'`</span> — اگه کلید نبود، مقدار پیش‌فرض <span dir='ltr'>`'0'`</span> بذار.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`tonumber(...)`</span> — از رشته به عدد تبدیل کن.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`if count >= 3 then return 0 end`</span> — اگه مساوی یا بیشتر از ۳ بود، «۰» برگردون (یعنی «نه، اجازه نداری»).</span> <br>
<span dir='rtl'>• <span dir='ltr'>`redis.call('INCR', KEYS[1])`</span> — یکی به شمارنده اضافه کن.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`return 1`</span> — «۱» برگردون (یعنی «آره، موفق»).</span> <br>

</div>

#### آنالوژی ماشین فروش

<div align='right' dir='rtl'>

تصور کن **ماشین فروش خودکار**. یه سکه می‌ندازی، دکمه می‌زنی، اسنک می‌گیری. اگه کسی می‌تونست **بین «سکه انداختن» و «اسنک گرفتن»** سکه‌ت رو بدزده، همه‌چیز خراب می‌شد. برای همین ماشین فروش **کل مراحل رو به‌صورت یک عملیات اتمیک** انجام می‌ده. **<span dir='ltr'>Lua</span> در <span dir='ltr'>Redis</span> دقیقاً مثل ماشین فروشه: کل بلوک یک‌جا اجرا می‌شه، هیچ‌کس نمی‌تونه وسطش بپره.**

</div>

#### ۳ اسکریپت <span dir='ltr'>Lua</span> این پروژه

<div align='right' dir='rtl'>

<span dir='rtl'>**۱) <span dir='ltr'>Rate Limiter</span> (پنجره‌ی لغزان):**</span>

</div>

```lua
redis.call('ZREMRANGEBYSCORE', key, 0, now - window)   -- ① پاک‌سازی قدیمی‌ها

local count = redis.call('ZCARD', key)     -- ② شمارش

if count >= limit then return 0 end     -- ③ چک

-- ④ اضافه کردن جدید
redis.call('ZADD', key, now, member)
redis.call('PEXPIRE', key, window)
return 1
```

<div align='right' dir='rtl'>

<span dir='rtl'>**معنی:** «هر ورودی که زمانش قدیمی‌تر از ۶۰ ثانیه‌ست پاک کن ← چند تا مونده؟ ← اگه مساوی یا بیشتر از سقف بود، رد کن ← وگرنه این درخواست جدید رو اضافه کن ← زمان انقضا بذار ← موفق»</span> <br>

</div>

<div align='right' dir='rtl'>

**۲) آزادسازی قفل:</span>** <br>

</div>

```lua
if redis.call('get', KEYS[1]) == ARGV[1] then
    return redis.call('del', KEYS[1])
end
return 0
```

<div align='right' dir='rtl'>

<span dir='rtl'>**معنی:** «اگه مقدار کلید برابر توکن منه (یعنی من صاحب قفلم)، حذفش کن. وگرنه، هیچ‌کاری نکن.» این جلوگیری می‌کنه که یه نفر قفل دیگری رو اشتباهی آزاد کنه.</span> <br>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>**۳) Frequency Capper:**</span> <br>

</div>

```lua
local current = tonumber(redis.call('GET', key) or '0')
if current >= cap then return 0 end
current = redis.call('INCR', key)
if current == 1 then
    redis.call('EXPIRE', key, window)
end
return 1
```

<div align='right' dir='rtl'>

<span dir='rtl'>**معنی:** «بخون ← چک کن ← اگه زیر سقف بود زیاد کن ← اگه اولین باره، زمان انقضا بذار ← موفق»</span> <br>

</div>

---

## 📦 بخش ۵: پکیج‌های موردنیاز

<div align='center' dir='rtl'>

| پکیج | هدف |
|------|------|
| <span dir='ltr'>`Django>=5.2.8,<5.3`</span> | <span dir='rtl'>فریم‌ورک وب. ابزارهای آماده برای ساخت مدل، ویو، قالب، `admin`.</span> |
| <span dir='ltr'>`celery==5.4.0`</span> | <span dir='rtl'>کتابخونه‌ی **صف تسک**. کارها رو به پس‌زمینه می‌فرسته.</span> |
| <span dir='ltr'>`redis>=6.1.0`</span> | <span dir='rtl'>**کلاینت `Redis`** برای پایتون. واسطی که پایتون از طریقش با `Redis` حرف می‌زنه.</span> |
| <span dir='ltr'>`packaging==24.2`</span> | <span dir='rtl'>کتابخونه‌ی کوچیک برای **مقایسه‌ی نسخه‌ها** (`Celery` لازم داره).</span> |

</div>

> 💡 **نکته:** هیچ پکیج جدیدی در این پروژه نصب نمی‌شه. همه‌ی پکیج‌ها قبلاً دیده شده‌ن. ولی **مفهوم <span dir='ltr'>Lua</span>** جدیده که در بخش قبل کامل توضیح دادیم.

---

## 📁 بخش ۶: ساختار پروژه (و هدف هر فایل)

### ساختار کلی

```text
22-rate-limiting-locks-ad-serving/
├── requirements.txt
├── manage.py
├── config/
│   ├── __init__.py
│   ├── celery.py
│   ├── settings.py
│   └── urls.py
└── ads/
    ├── models.py
    ├── admin.py
    ├── apps.py
    ├── tasks.py
    ├── views.py
    ├── urls.py
    ├── services/
    │   ├── redis_client.py
    │   ├── rate_limiter.py
    │   ├── lock.py
    │   ├── frequency_capper.py
    │   └── ad_selector.py
    ├── management/commands/
    │   └── seed_ads.py
    ├── templates/ads/
    │   ├── base.html
    │   ├── home.html
    │   ├── blog.html
    │   ├── video.html
    │   ├── audio.html
    │   ├── app_simulator.html
    │   └── dashboard.html
    ├── templates/registration/
    │   └── login.html
    └── static/ads/
        ├── ads.css
        └── ads.js
```

### 🎯 هدف هر فایل

<div align='center' dir='rtl'>

| فایل / پوشه | هدف |
|-------------|-----|
| <span dir='ltr'>`config/`</span> |<span dir='rtl'> تنظیمات پروژه. جاهایی که `Django` و `Celery` ازشون می‌خونن. </span>|
| <span dir='ltr'>`config/__init__.py`</span> |<span dir='rtl'> تضمین می‌کنه **`Celery` به‌محض بالا اومدن `Django` لود بشه**. </span>|
| <span dir='ltr'>`config/celery.py`</span> |<span dir='rtl'> **مغز `Celery`**. تنظیمات، اتصال به <span dir='ltr'>`Redis`</span>، <span dir='ltr'>`autodiscover`</span> تسک‌ها. </span>|
| <span dir='ltr'>`config/settings.py`</span> |<span dir='rtl'> تنظیمات کامل: صف‌ها، <span dir='ltr'>`CACHES`</span>، <span dir='ltr'>`AD_REDIS_URL`</span>، <span dir='ltr'>`AD_RATE_LIMIT_PER_MINUTE`</span>، <span dir='ltr'>`Beat`</span>. </span>|
| <span dir='ltr'>`config/urls.py`</span> |<span dir='rtl'> **نقشه‌ی `URL`های اصلی** + serve کردن `media`. </span>|
| <span dir='ltr'>`ads/apps.py`</span> |<span dir='rtl'> تنظیمات اپ. </span>|
| <span dir='ltr'>`ads/models.py`</span> |<span dir='rtl'> سه مدل: <span dir='ltr'>`Ad`</span>, <span dir='ltr'>`AdImpression`</span>, <span dir='ltr'>`DailyAdStat`</span>. </span>|
| <span dir='ltr'>`ads/admin.py`</span> |<span dir='rtl'> ثبت مدل‌ها در ادمین. </span>|
| <span dir='ltr'>`ads/tasks.py`</span> |<span dir='rtl'> **قلب پروژه**: <span dir='ltr'>`record_click`</span>، <span dir='ltr'>`aggregate_daily_stats`</span>، <span dir='ltr'>`cleanup_old_impressions`</span>. </span>|
| <span dir='ltr'>`ads/views.py`</span> |<span dir='rtl'> ویوهای <span dir='ltr'>`UI`</span> + <span dir='ltr'>`API`</span> + داشبورد. </span>|
| <span dir='ltr'>`ads/urls.py`</span> |<span dir='rtl'> `URL`های اپ `ads`. </span>|
| <span dir='ltr'>**`ads/services/`**</span> |<span dir='rtl'> **سرویس‌های `Redis` + انتخابگر تبلیغ**. </span>|
| <span dir='ltr'>`ads/services/redis_client.py`</span> |<span dir='rtl'> اتصال مشترک `Redis`. </span>|
| <span dir='ltr'>`ads/services/rate_limiter.py`</span> |<span dir='rtl'> **Rate Limiter** با <span dir='ltr'>`Lua`</span> + <span dir='ltr'>`Sorted Set`</span>. </span>|
| <span dir='ltr'>`ads/services/lock.py`</span> |<span dir='rtl'> **Distributed Lock** با <span dir='ltr'>`SET NX EX`</span> + <span dir='ltr'>`Lua`</span>. </span>|
| <span dir='ltr'>`ads/services/frequency_capper.py`</span> |<span dir='rtl'> **Frequency Capper** با <span dir='ltr'>`INCR`</span> + <span dir='ltr'>`Lua`</span>. </span>|
| <span dir='ltr'>`ads/services/ad_selector.py`</span> |<span dir='rtl'> **انتخابگر تبلیغ**: قفل ← فرکانس ← بودجه ← ثبت نمایش. </span>|
| <span dir='ltr'>`ads/management/commands/seed_ads.py`</span> |<span dir='rtl'> **داده‌ی دمو**: ۱۲ تبلیغ واقعی. </span>|
| <span dir='ltr'>**`ads/templates/`**</span> |<span dir='rtl'> قالب‌های `HTML`. </span>|
| <span dir='ltr'>`base.html`</span> |<span dir='rtl'> قالب پایه. </span>|
| <span dir='ltr'>`home.html`</span> |<span dir='rtl'> ۳ اسلات تبلیغ. </span>|
| <span dir='ltr'>`blog.html`</span> |<span dir='rtl'> ۴ اسلات تبلیغ. </span>|
| <span dir='ltr'>`video.html`</span> |<span dir='rtl'> پلیر واقعی با <span dir='ltr'>`pre-roll`</span> + <span dir='ltr'>`mid-roll`</span>. </span>|
| <span dir='ltr'>`audio.html`</span> |<span dir='rtl'> پلیر واقعی صوتی با `mid-roll`. </span>|
| <span dir='ltr'>`app_simulator.html`</span> |<span dir='rtl'> اپ قفل؛ باز شدن با تبلیغ یا پریمیوم. </span>|
| <span dir='ltr'>`dashboard.html`</span> |<span dir='rtl'> ۶ کارت + ۳ نمودار + جدول per-ad. </span>|
| <span dir='ltr'>`registration/login.html`</span> |<span dir='rtl'> فرم لاگین. </span>|
| <span dir='ltr'>**`ads/static/`**</span> |<span dir='rtl'> `CSS` و `JS` خام. </span>|

</div>

---

## 🛠️ بخش ۷: ساخت پروژه، قدم‌به‌قدم

### قدم ۱: پوشه و venv

```powershell
cd projects
mkdir 22-rate-limiting-locks-ad-serving
cd 22-rate-limiting-locks-ad-serving
python -m venv .venv
.venv\Scripts\Activate.ps1
```

<div align='center' dir='rtl'>

| دستور | تشریح |
|-------|-------|
| <span dir='ltr'>`cd projects`</span> |<span dir='rtl'> «برو داخل پوشه‌ی <span dir='ltr'>`projects`</span>». <span dir='ltr'>`cd`</span> = <span dir='ltr'>`Change Directory`</span> = «تغییر پوشه». </span>|
| <span dir='ltr'>`mkdir 22-rate-limiting-locks-ad-serving`</span> |<span dir='rtl'> «پوشه‌ی جدید بساز». <span dir='ltr'>`mkdir`</span> = <span dir='ltr'>`Make Directory`</span> = «پوشه بساز». </span>|
| <span dir='ltr'>`cd 22-...`</span> |<span dir='rtl'> «برو داخل پوشه‌ی جدید». </span>|
| <span dir='ltr'>`python -m venv .venv`</span> |<span dir='rtl'> «محیط مجازی بساز». `python` = پایتون. <span dir='ltr'>`-m`</span> = <span dir='ltr'>`module`</span>. <span dir='ltr'>`venv`</span> = <span dir='ltr'>`virtual environment`</span> = «محیط مجازی». <span dir='ltr'>`.venv`</span> = «اسم پوشه». </span>|
| <span dir='ltr'>`.venv\Scripts\Activate.ps1`</span> |<span dir='rtl'> «محیط مجازی رو فعال کن». از این لحظه هر `pip install` توی <span dir='ltr'>`.venv`</span> نصب می‌شه. </span>|

</div>

### قدم ۲: ساخت پروژه و اپ

```powershell
django-admin startproject config .
python manage.py startapp ads
```

<div align='center' dir='rtl'>

| دستور | تشریح |
|-------|-------|
| <span dir='ltr'>`django-admin startproject config .`</span> |<span dir='rtl'> «پروژه‌ی جنگو به اسم `config` توی همین پوشه». نقطه (`.`) = «همین‌جا». </span>|
| <span dir='ltr'>`python manage.py startapp ads`</span> |<span dir='rtl'> «اپ `ads` بساز». مسئول همه‌چیز درباره‌ی تبلیغات. </span>|

</div>

### قدم ۳: پوشه‌های اضافی

```powershell
mkdir ads\services
mkdir ads\management
mkdir ads\management\commands
mkdir ads\templates\ads
mkdir ads\templates\registration
mkdir ads\static\ads

type nul > ads\services\__init__.py
type nul > ads\management\__init__.py
type nul > ads\management\commands\__init__.py
type nul > ads\urls.py
type nul > ads\views.py
```

<div align='center' dir='rtl'>

| دستور | تشریح |
|-------|-------|
| <span dir='ltr'>`mkdir ads\services`</span> |<span dir='rtl'> «پوشه‌ی سرویس‌ها». منطق `Redis` + انتخابگر. </span>|
| <span dir='ltr'>`mkdir ads\management`</span> |<span dir='rtl'> «پوشه‌ی مدیریت». دستورات خط فرمان. </span>|
| <span dir='ltr'>`mkdir ads\management\commands`</span> |<span dir='rtl'> «زیرپوشه‌ی `commands`». هر فایل یه دستور. </span>|
| <span dir='ltr'>`mkdir ads\templates\ads`</span> |<span dir='rtl'> «پوشه‌ی قالب‌ها». داخل خود اپ. </span>|
| <span dir='ltr'>`mkdir ads\templates\registration`</span> |<span dir='rtl'> «پوشه‌ی `registration`». <span dir='ltr'>`Django`</span> خودش اینجا رو برای فرم لاگین نگاه می‌کنه. </span>|
| <span dir='ltr'>`mkdir ads\static\ads`</span> |<span dir='rtl'> «پوشه‌ی `static`». </span>|
| <span dir='ltr'>`type nul > ...\__init__.py`</span> |<span dir='rtl'> «فایل خالی بساز». پایتون نیاز داره هر پوشه یه <span dir='ltr'>`__init__.py`</span> داشته باشه تا «پکیج» شناخته بشه. </span>|
| <span dir='ltr'>`type nul > ads\urls.py`</span> |<span dir='rtl'> «فایل خالی `urls.py`». </span>|

</div>

---

## 💻 بخش ۸: کدها، خط‌به‌خط

### 🔹 فایل ۱: `requirements.txt`

```text
Django>=5.2.8,<5.3
celery==5.4.0
redis>=6.1.0
packaging==24.2
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`Django>=5.2.8,<5.3`</span> |<span dir='rtl'> • `Django` = اسم فریم‌ورک.<br> • <span dir='ltr'>`>=`</span> = «بزرگ‌تر یا مساوی».<br> • `5.2.8` = حداقل نسخه.<br> • `,` = «و».<br> • <span dir='ltr'>`<5.3`</span> = «کمتر از ۵.۳».<br> • **چرا بازه؟** چون ۵.۲.۸ با `Python 3.14` سازگاره، ولی ۵.۳ ممکنه رفتارش عوض بشه. </span>|
| <span dir='ltr'>`celery==5.4.0`</span> |<span dir='rtl'> • `celery` = کتابخونه‌ی صف تسک.<br> • `==` = «دقیقاً برابر».<br> • `5.4.0` = نسخه. </span>|
| <span dir='ltr'>`redis>=6.1.0`</span> |<span dir='rtl'> • `redis` = کلاینت `Redis`.<br> • <span dir='ltr'>`>=`</span> = «این یا بالاتر». </span>|
| <span dir='ltr'>`packaging==24.2`</span> |<span dir='rtl'> • `packaging` = مقایسه‌ی نسخه‌ها (`Celery` نیاز داره). </span>|

</div>

---

### 🔹 فایل ۲: `config/__init__.py`

**🎯 هدف فایل:** تضمین می‌کنه **`Celery` به‌محض بالا اومدن `Django` لود بشه**. بدون این، `Celery` نمی‌شناسه تسک‌ها کجان.

```python
from .celery import app as celery_app

__all__ = ("celery_app",)
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from .celery import app as celery_app`</span> |<span dir='rtl'> • `from .celery` = «از فایل `celery.py` همین پوشه». نقطه (`.`) = «همین پوشه».<br> • `import app` = «شیء `app` رو وارد کن».<br> • `as celery_app` = «با اسم جدید `celery_app` صداش کن». `as` = «به‌عنوان». </span>|
| <span dir='ltr'>`__all__ = ("celery_app",)`</span> |<span dir='rtl'> • <span dir='ltr'>`__all__`</span> = «همه» (متغیر استاندارد پایتون با دو زیرخط قبل و بعد).<br> • <span dir='ltr'>`= (...)`</span> = «برابر یه تاپل».<br> • <span dir='ltr'>`("celery_app",)`</span> = «تاپل تک‌عضوی».<br> • **کاما حیاتیه!** بدون کاما، پایتون فکر می‌کنه فقط پرانتزه. </span>|

</div>

**چرا اینجا؟** `Django` وقتی بالا میاد، **قبل از هر چیز** فایل <span dir='ltr'>`__init__.py`</span> پوشه‌ی `config` رو اجرا می‌کنه. ما از این فرصت استفاده می‌کنیم تا `Celery` رو روشن کنیم.

---

### 🔹 فایل ۳: `config/celery.py`

**🎯 هدف فایل:** **مغز `Celery`**. قبل از هر کاری، `Celery` باید بدونه تنظیماتش کجاست، تسک‌هاش کجان، چطور به `Redis` وصل بشه.

```python
"""Celery app for the Ad Serving pipeline."""

import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

app = Celery("config")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

app.conf.broker_connection_retry_on_startup = True
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`"""Celery app for..."""`</span> |<span dir='rtl'> • Docstring (متن توضیحی). پایتون نادیده می‌گیره ولی برای مستندسازی خوبه. </span>|
| <span dir='ltr'>`import os`</span> |<span dir='rtl'> • `import` = «وارد کن».<br> • <span dir='ltr'>`os`</span> = <span dir='ltr'>`Operating System`</span> = «سیستم‌عامل».<br> • **هدف:** دسترسی به **متغیرهای محیطی** سیستم‌عامل. </span>|
| <span dir='ltr'>`from celery import Celery`</span> |<span dir='rtl'> • `from` = «از». `celery` = اسم پکیج.<br> • `import` = «وارد کن». `Celery` = اسم یه **کلاس**. </span>|
| <span dir='ltr'>`os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")`</span> |<span dir='rtl'> • `os.environ` = «متغیرهای محیطی سیستم‌عامل».<br> • <span dir='ltr'>`.setdefault(...)`</span> = «تنظیم کن، ولی اگه از قبل بود، دست نزن».<br> • <span dir='ltr'>`"DJANGO_SETTINGS_MODULE"`</span> = اسم کلید.<br> • <span dir='ltr'>`"config.settings"`</span> = مقدار = «فایل `config/settings.py`».<br> • **چرا حیاتیه؟** `Celery` **قبل از** `Django` بالا میاد. `Django` هنوز نیست که بهش بگه تنظیمات کجاست. </span>|
| <span dir='ltr'>`app = Celery("config")`</span> |<span dir='rtl'> • `app` = اسم متغیر.<br> • <span dir='ltr'>`Celery("config")`</span> = «از کلاس `Celery` نمونه بساز، اسمش <span dir='ltr'>`"config"`</span>». </span>|
| <span dir='ltr'>`app.config_from_object("django.conf:settings", namespace="CELERY")`</span> |<span dir='rtl'> • `config_from_object` = «تنظیماتت رو از این منبع بخون».<br> • <span dir='ltr'>`"django.conf:settings"`</span> = «از فایل `settings.py` جنگو».<br> • <span dir='ltr'>`namespace="CELERY"`</span> = «فقط کلیدهایی که با <span dir='ltr'>`CELERY_`</span> شروع می‌شن».<br> • **چرا فقط <span dir='ltr'>`CELERY_`</span>؟** چون `settings.py` کلی تنظیمات دیگه داره (<span dir='ltr'>`SECRET_KEY`</span>, <span dir='ltr'>`DEBUG`</span>). </span>|
| <span dir='ltr'>`app.autodiscover_tasks()`</span> |<span dir='rtl'> • «خودت برو تسک‌ها رو پیدا کن». `Celery` می‌ره توی همه‌ی اپ‌های نصب‌شده، دنبال فایل `tasks.py` می‌گرده.<br> • **بدون این خط:** `Celery` تسک‌ها رو نمی‌شناسه. </span>|
| <span dir='ltr'>`app.conf.broker_connection_retry_on_startup = True`</span> |<span dir='rtl'> • `app.conf` = «تنظیمات `Celery`».<br> • `broker_connection_retry_on_startup` = «تلاش مجدد برای اتصال به `Broker` هنگام شروع».<br> • <span dir='ltr'>`= True`</span> = «فعال کن». </span>|

</div>

<div align='right' dir='rtl'>

> 🔍 **مفهوم: Broker**
>
> <span dir='rtl'>**Broker** = «صف». جایی که تسک‌ها **منتظر اجرا** می‌مونن.</span>
>
> **مثال روزمره:** صندوق پستی. نامه‌ها توش می‌مونن تا پستچی بیاد.
>
> **توی این پروژه:** `Redis` دیتابیس ۰ = `Broker`.

</div>

---

### 🔹 فایل ۴: `config/settings.py`

**🎯 هدف فایل:** تنظیمات کل پروژه. `Django` و `Celery` از اینجا می‌خونن. بخش‌های جدید نسبت به درس‌های قبل: <span dir='ltr'>`CACHES`</span>، <span dir='ltr'>`AD_REDIS_URL`</span>، <span dir='ltr'>`AD_RATE_LIMIT_PER_MINUTE`</span>، <span dir='ltr'>`AD_FREQUENCY_WINDOW_SECONDS`</span>، <span dir='ltr'>`AD_FREQUENCY_CAP`</span>، <span dir='ltr'>`AD_LOCK_TTL_SECONDS`</span>، صف `ads`، و `Beat` برای تجمیع و پاک‌سازی.

```python
"""Django settings for Ad Serving + Rate Limiting project."""

from pathlib import Path

from kombu import Queue

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = "django-insecure-ad-serving-dev-key"
DEBUG = True
ALLOWED_HOSTS = ["127.0.0.1", "localhost"]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "ads",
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
LOGIN_REDIRECT_URL = "/dashboard/"
LOGOUT_REDIRECT_URL = "/accounts/login/"

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

# Redis cache for dashboard/views
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.redis.RedisCache",
        "LOCATION": "redis://127.0.0.1:6379/2",
    }
}

# Dedicated Redis DB for ad serving services
AD_REDIS_URL = "redis://127.0.0.1:6379/3"

# Rate limiting: max requests per IP per minute for ad API
AD_RATE_LIMIT_PER_MINUTE = 60

# Frequency capping defaults
AD_FREQUENCY_WINDOW_SECONDS = 3600
AD_FREQUENCY_CAP = 3

# Distributed lock TTL
AD_LOCK_TTL_SECONDS = 5

# Celery
CELERY_BROKER_URL = "redis://127.0.0.1:6379/0"
CELERY_RESULT_BACKEND = "redis://127.0.0.1:6379/1"
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = TIME_ZONE
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True

CELERY_TASK_QUEUES = (
    Queue("default"),
    Queue("ads"),
)
CELERY_TASK_DEFAULT_QUEUE = "default"

CELERY_TASK_ROUTES = {
    "ads.tasks.record_click": {"queue": "ads"},
    "ads.tasks.aggregate_daily_stats": {"queue": "default"},
    "ads.tasks.cleanup_old_impressions": {"queue": "default"},
}

CELERY_WORKER_PREFETCH_MULTIPLIER = 1
CELERY_TASK_TRACK_STARTED = True
CELERY_TASK_ACKS_LATE = True
CELERY_RESULT_EXPIRES = 3600

CELERY_BEAT_SCHEDULE = {
    "aggregate-ad-stats-hourly": {
        "task": "ads.tasks.aggregate_daily_stats",
        "schedule": 3600.0,
    },
    "cleanup-old-ad-impressions-daily": {
        "task": "ads.tasks.cleanup_old_impressions",
        "schedule": 86400.0,
    },
}
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from pathlib import Path`</span> |<span dir='rtl'> • `pathlib` = کتابخونه‌ی مسیرها. `Path` = جایگزین مدرن. </span>|
| <span dir='ltr'>`from kombu import Queue`</span> |<span dir='rtl'> • `kombu` = کتابخونه‌ی صف‌های <span dir='ltr'>`Celery`</span>. <span dir='ltr'>`Queue`</span> = کلاس صف. </span>|
| <span dir='ltr'>`BASE_DIR = ...`</span> |<span dir='rtl'> • «پوشه‌ی ریشه‌ی پروژه». </span>|
| <span dir='ltr'>`SECRET_KEY = "..."`</span> |<span dir='rtl'> • «کلید امنیتی». برای امضای `session` و `CSRF`. </span>|
| <span dir='ltr'>`DEBUG = True`</span> |<span dir='rtl'> • «حالت توسعه». </span>|
| <span dir='ltr'>`ALLOWED_HOSTS = [...]`</span> |<span dir='rtl'> • «هاست‌های مجاز». </span>|
| <span dir='ltr'>`INSTALLED_APPS = [...]`</span> |<span dir='rtl'> • «اپ‌های نصب‌شده». شامل `ads` (اپ خودمون). </span>|
| <span dir='ltr'>`MIDDLEWARE = [...]`</span> |<span dir='rtl'> • «میان‌افزارها». لایه‌های بین `request` و `response`. </span>|
| <span dir='ltr'>`ROOT_URLCONF`</span> |<span dir='rtl'> • «فایل اصلی `URL`ها». </span>|
| <span dir='ltr'>`TEMPLATES = [...]`</span> |<span dir='rtl'> • «تنظیمات قالب‌های HTML». <span dir='ltr'>`APP_DIRS: True`</span> = «توی پوشه‌ی `templates` هر اپ بگرد». </span>|
| <span dir='ltr'>`WSGI_APPLICATION`</span> |<span dir='rtl'> • «نقطه‌ی ورود `WSGI`». </span>|
| <span dir='ltr'>`DATABASES = {...}`</span> |<span dir='rtl'> • «تنظیمات دیتابیس». `sqlite3` = «دیتابیس فایل». </span>|
| <span dir='ltr'>`AUTH_PASSWORD_VALIDATORS = [...]`</span> |<span dir='rtl'> • «اعتبارسنج‌های پسورد». </span>|
| <span dir='ltr'>`LANGUAGE_CODE = "en-us"`</span> |<span dir='rtl'> • «زبان پیش‌فرض». </span>|
| <span dir='ltr'>`TIME_ZONE = "Asia/Tehran"`</span> |<span dir='rtl'> • «منطقه‌ی زمانی». </span>|
| <span dir='ltr'>`USE_I18N = True`</span> |<span dir='rtl'> • «پشتیبانی چندزبانه». </span>|
| <span dir='ltr'>`USE_TZ = True`</span> |<span dir='rtl'> • «ذخیره‌ی زمان با `timezone`». </span>|
| <span dir='ltr'>`STATIC_URL = "static/"`</span> |<span dir='rtl'> • «آدرس `URL` برای فایل‌های `static`». </span>|
| <span dir='ltr'>`STATIC_ROOT`</span> |<span dir='rtl'> • «مسیر جمع‌آوری `static` در `production`». </span>|
| <span dir='ltr'>`DEFAULT_AUTO_FIELD`</span> |<span dir='rtl'> • «نوع پیش‌فرض کلید اصلی». </span>|
| <span dir='ltr'>`LOGIN_URL = "/accounts/login/"`</span> |<span dir='rtl'> • «`URL` صفحه‌ی لاگین». </span>|
| <span dir='ltr'>`LOGIN_REDIRECT_URL = "/dashboard/"`</span> |<span dir='rtl'> • «بعد از لاگین، کجا بره». </span>|
| <span dir='ltr'>`LOGOUT_REDIRECT_URL = "/accounts/login/"`</span> |<span dir='rtl'> • «بعد از `logout`، کجا بره». </span>|
| <span dir='ltr'>`MEDIA_URL = "/media/"`</span> |<span dir='rtl'> • «`URL` برای فایل‌های `media`». </span>|
| <span dir='ltr'>`MEDIA_ROOT = BASE_DIR / "media"`</span> |<span dir='rtl'> • «مسیر فیزیکی روی دیسک». </span>|
| <span dir='ltr'>`CACHES = {...}`</span> |<span dir='rtl'> • **«تنظیمات کش»**. <span dir='ltr'>`LOCATION: redis://127.0.0.1:6379/2`</span> = «دیتابیس ۲». </span>|
| <span dir='ltr'>`AD_REDIS_URL = "redis://127.0.0.1:6379/3"`</span> |<span dir='rtl'> • **«دیتابیس اختصاصی اپ تبلیغات»**. دیتابیس ۳. </span>|
| <span dir='ltr'>`AD_RATE_LIMIT_PER_MINUTE = 60`</span> |<span dir='rtl'> • **«سقف نرخ»**. هر `IP` حداکثر ۶۰ درخواست در دقیقه. </span>|
| <span dir='ltr'>`AD_FREQUENCY_WINDOW_SECONDS = 3600`</span> |<span dir='rtl'> • **«پنجره‌ی پیش‌فرض فرکانس»**. ۱ ساعت. </span>|
| <span dir='ltr'>`AD_FREQUENCY_CAP = 3`</span> |<span dir='rtl'> • **«سقف پیش‌فرض فرکانس»**. ۳ بار. </span>|
| <span dir='ltr'>`AD_LOCK_TTL_SECONDS = 5`</span> |<span dir='rtl'> • **«مدت قفل»**. ۵ ثانیه. </span>|
| <span dir='ltr'>`CELERY_BROKER_URL = "..."`</span> |<span dir='rtl'> • «آدرس `Broker`». دیتابیس ۰. </span>|
| <span dir='ltr'>`CELERY_RESULT_BACKEND = "..."`</span> |<span dir='rtl'> • «آدرس `Result Backend`». دیتابیس ۱. </span>|
| <span dir='ltr'>`CELERY_ACCEPT_CONTENT = ["json"]`</span> |<span dir='rtl'> • «فقط `JSON` قبول کن». </span>|
| <span dir='ltr'>`CELERY_TASK_SERIALIZER = "json"`</span> |<span dir='rtl'> • «تسک‌ها با `JSON`». </span>|
| <span dir='ltr'>`CELERY_RESULT_SERIALIZER = "json"`</span> |<span dir='rtl'> • «نتایج با `JSON`». </span>|
| <span dir='ltr'>`CELERY_TIMEZONE = TIME_ZONE`</span> |<span dir='rtl'> • «همون منطقه‌ی زمانی `Django`». </span>|
| <span dir='ltr'>`CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True`</span> |<span dir='rtl'> • «اگه در شروع به `Broker` وصل نشد، دوباره تلاش کن». </span>|
| <span dir='ltr'>`CELERY_TASK_QUEUES = (...)`</span> |<span dir='rtl'> • «لیست صف‌ها». </span>|
| <span dir='ltr'>`Queue("default"),`</span> |<span dir='rtl'> • «صف پیش‌فرض». </span>|
| <span dir='ltr'>`Queue("ads"),`</span> |<span dir='rtl'> • **«صف تبلیغات»**. برای `record_click`. </span>|
| <span dir='ltr'>`CELERY_TASK_DEFAULT_QUEUE = "default"`</span> |<span dir='rtl'> • «صف پیش‌فرض». </span>|
| <span dir='ltr'>`CELERY_TASK_ROUTES = {...}`</span> |<span dir='rtl'> • **«مسیریابی»**. </span>|
| <span dir='ltr'>`"ads.tasks.record_click": {"queue": "ads"}`</span> |<span dir='rtl'> • «تسک `record_click` به صف `ads`». </span>|
| <span dir='ltr'>`"ads.tasks.aggregate_daily_stats": {"queue": "default"}`</span> |<span dir='rtl'> • «تسک `aggregate_daily_stats` به صف `default`». </span>|
| <span dir='ltr'>`"ads.tasks.cleanup_old_impressions": {"queue": "default"}`</span> |<span dir='rtl'> • «تسک `cleanup_old_impressions` به صف `default`». </span>|
| <span dir='ltr'>`CELERY_WORKER_PREFETCH_MULTIPLIER = 1`</span> |<span dir='rtl'> • «هر `Worker` فقط یه تسک در لحظه». </span>|
| <span dir='ltr'>`CELERY_TASK_TRACK_STARTED = True`</span> |<span dir='rtl'> • «وضعیت `STARTED` ثبت بشه». </span>|
| <span dir='ltr'>`CELERY_TASK_ACKS_LATE = True`</span> |<span dir='rtl'> • **«تأیید تسک بعد از اجرا»**. اگه `Worker` کرش کنه، تسک برمی‌گرده.</span> |
| <span dir='ltr'>`CELERY_RESULT_EXPIRES = 3600`</span> |<span dir='rtl'> • «نتایج بعد از ۱ ساعت پاک بشن». </span>|
| <span dir='ltr'>`CELERY_BEAT_SCHEDULE = {...}`</span> |<span dir='rtl'> • «برنامه‌ی `Beat`». </span>|
| <span dir='ltr'>`"aggregate-ad-stats-hourly": {...}`</span> |<span dir='rtl'> • «اسم این تسک زمان‌بندی‌شده». </span>|
| <span dir='ltr'>`"task": "ads.tasks.aggregate_daily_stats"`</span> |<span dir='rtl'> • «تسکی که اجرا بشه». </span>|
| <span dir='ltr'>`"schedule": 3600.0`</span> |<span dir='rtl'> • «هر ۳۶۰۰ ثانیه = ۱ ساعت». </span>|
| <span dir='ltr'>`"cleanup-old-ad-impressions-daily": {...}`</span> |<span dir='rtl'> • «تسک روزانه». </span>|
| <span dir='ltr'>`"schedule": 86400.0`</span> |<span dir='rtl'> • «هر ۸۶۴۰۰ ثانیه = ۲۴ ساعت». </span>|

</div>

---

### 🔹 فایل ۵: `config/urls.py`

**🎯 هدف فایل:** نقشه‌ی `URL`های اصلی + **سرو کردن فایل‌های `media`** در حالت توسعه.

```python
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("django.contrib.auth.urls")),
    path("", include("ads.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from django.conf import settings`</span> |<span dir='rtl'> • «دسترسی به تنظیمات». </span>|
| <span dir='ltr'>`from django.conf.urls.static import static`</span> |<span dir='rtl'> • **«تابع `static`»** برای سرو کردن `media` در `dev`.</span> |
| <span dir='ltr'>`from django.contrib import admin`</span> |<span dir='rtl'> • «پنل مدیریت `Django`». </span>|
| <span dir='ltr'>`from django.urls import include, path`</span> |<span dir='rtl'> • `path` = «تعریف مسیر». `include` = «وارد کردن `URL`های اپ دیگه». </span>|
| <span dir='ltr'>`urlpatterns = [`</span> |<span dir='rtl'> • «لیست الگوهای `URL`». </span>|
| <span dir='ltr'>`path("admin/", admin.site.urls),`</span> |<span dir='rtl'> • «<span dir='ltr'>`/admin/`</span> ← پنل ادمین». </span>|
| <span dir='ltr'>`path("accounts/", include("django.contrib.auth.urls")),`</span> |<span dir='rtl'> • «`URL`های آماده‌ی `auth`» (لاگین، لاگ‌اوت). </span>|
| <span dir='ltr'>`path("", include("ads.urls")),`</span> |<span dir='rtl'> • «بقیه‌ی `URL`ها ← از <span dir='ltr'>`ads/urls.py`</span>». </span>|
| <span dir='ltr'>`]`</span> |<span dir='rtl'> • «بستن لیست». </span>|
| <span dir='ltr'>`if settings.DEBUG:`</span> |<span dir='rtl'> • **«فقط توی حالت توسعه»**. </span>|
| <span dir='ltr'>`urlpatterns += static(...)`</span> |<span dir='rtl'> • **«به لیست مسیرها اضافه کن یه مسیر برای فایل‌های `media`»**. </span>|

</div>

---

### 🔹 فایل ۶: `ads/apps.py`

**🎯 هدف فایل:** تنظیمات اپ `ads`.

```python
from django.apps import AppConfig


class AdsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "ads"
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from django.apps import AppConfig`</span> |<span dir='rtl'> • `AppConfig` = «کلاس تنظیمات اپ». </span>|
| <span dir='ltr'>`class AdsConfig(AppConfig):`</span> |<span dir='rtl'> • «کلاس تنظیمات اپ `ads`». </span>|
| <span dir='ltr'>`default_auto_field = ...`</span> |<span dir='rtl'> • «نوع پیش‌فرض کلید اصلی». </span>|
| <span dir='ltr'>`name = "ads"`</span> |<span dir='rtl'> • «اسم اپ». </span>|

</div>

---

### 🔹 فایل ۷: `ads/models.py`

**🎯 هدف فایل:** قلب داده‌ها. سه مدل: `Ad` (کمپین)، `AdImpression` (هر نمایش)، `DailyAdStat` (آمار روزانه).

```python
"""Ad serving domain models."""

from decimal import Decimal

from django.conf import settings
from django.db import models


class Ad(models.Model):
    """An advertisement campaign."""

    class AdType(models.TextChoices):
        BANNER = "banner", "Banner"
        PRE_ROLL = "pre_roll", "Pre-roll video"
        MID_ROLL = "mid_roll", "Mid-roll video"
        AUDIO = "audio", "Audio"
        INTERSTITIAL = "interstitial", "Interstitial"
        NATIVE = "native", "Native"

    class Placement(models.TextChoices):
        HOME = "home", "Home (top)"
        HOME_MID = "home_mid", "Home (middle)"
        HOME_BOTTOM = "home_bottom", "Home (bottom)"
        BLOG = "blog", "Blog (middle native)"
        BLOG_TOP = "blog_top", "Blog (top)"
        BLOG_SIDEBAR = "blog_sidebar", "Blog (sidebar)"
        BLOG_FOOTER = "blog_footer", "Blog (footer)"
        VIDEO = "video", "Video player"
        AUDIO = "audio", "Audio player"
        APP = "app", "Mobile app"

    title = models.CharField(max_length=200)
    advertiser = models.CharField(max_length=200)
    ad_type = models.CharField(max_length=16, choices=AdType.choices)
    placement = models.CharField(max_length=16, choices=Placement.choices)

    target_url = models.URLField()
    image = models.FileField(upload_to="ads/creatives/", blank=True)
    media_file = models.FileField(upload_to="ads/media/", blank=True)
    media_url = models.URLField(blank=True)

    duration_seconds = models.PositiveIntegerField(default=0)
    skip_after_seconds = models.PositiveIntegerField(default=0)

    budget_total = models.DecimalField(max_digits=12, decimal_places=4, default=0)
    budget_spent = models.DecimalField(max_digits=12, decimal_places=4, default=0)
    cpm = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    cpc = models.DecimalField(max_digits=8, decimal_places=2, default=0)

    daily_cap = models.PositiveIntegerField(default=0)
    total_cap = models.PositiveIntegerField(default=0)
    frequency_cap = models.PositiveIntegerField(default=3)
    frequency_window_seconds = models.PositiveIntegerField(default=3600)

    is_active = models.BooleanField(default=True)
    starts_at = models.DateTimeField(null=True, blank=True)
    ends_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["placement", "is_active"]),
            models.Index(fields=["ad_type", "is_active"]),
        ]

    def __str__(self):
        return f"{self.title} ({self.ad_type}, {self.placement})"

    @property
    def cost_per_impression(self):
        return (self.cpm / Decimal("1000")).quantize(Decimal("0.0001"))

    @property
    def remaining_budget(self):
        if self.budget_total <= 0:
            return None
        return max(Decimal("0"), self.budget_total - self.budget_spent)


class AdImpression(models.Model):
    """One served ad impression."""

    ad = models.ForeignKey(Ad, on_delete=models.CASCADE, related_name="impressions")
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="ad_impressions",
    )
    session_key = models.CharField(max_length=64, blank=True, db_index=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)

    placement = models.CharField(max_length=16, choices=Ad.Placement.choices)
    ad_type = models.CharField(max_length=16, choices=Ad.AdType.choices)

    cost = models.DecimalField(max_digits=10, decimal_places=4, default=0)

    clicked = models.BooleanField(default=False)
    clicked_at = models.DateTimeField(null=True, blank=True)
    skipped = models.BooleanField(default=False)
    completed = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["ad", "created_at"]),
            models.Index(fields=["placement", "created_at"]),
        ]

    def __str__(self):
        return f"Impression #{self.id} for ad #{self.ad_id}"


class DailyAdStat(models.Model):
    """Pre-aggregated daily stats per ad (populated by Beat)."""

    ad = models.ForeignKey(Ad, on_delete=models.CASCADE, related_name="daily_stats")
    date = models.DateField(db_index=True)
    impressions = models.PositiveIntegerField(default=0)
    clicks = models.PositiveIntegerField(default=0)
    skips = models.PositiveIntegerField(default=0)
    completions = models.PositiveIntegerField(default=0)
    revenue = models.DecimalField(max_digits=12, decimal_places=4, default=0)

    class Meta:
        unique_together = ("ad", "date")
        ordering = ["-date"]

    def __str__(self):
        return f"{self.ad.title} on {self.date}"
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from decimal import Decimal`</span> |<span dir='rtl'> • `Decimal` = «عدد اعشاری دقیق». برای پول عالیه (float خطای گرد کردن داره). </span>|
| <span dir='ltr'>`from django.conf import settings`</span> |<span dir='rtl'> • «تنظیمات پروژه». </span>|
| <span dir='ltr'>`from django.db import models`</span> |<span dir='rtl'> • «ابزار جدول». </span>|
| <span dir='ltr'>**`class Ad(models.Model):`**</span> |<span dir='rtl'> • **«جدول کمپین‌های تبلیغاتی»**. </span>|
| <span dir='ltr'>`class AdType(models.TextChoices):`</span> |<span dir='rtl'> • «enum نوع تبلیغ». سه حالت: <span dir='ltr'>`pre_roll`</span>, <span dir='ltr'>`mid_roll`</span>, <span dir='ltr'>`audio`</span>. </span>|
| <span dir='ltr'>`BANNER = "banner", "Banner"`</span> |<span dir='rtl'> • «تبلیغ بنر (تصویری)». </span>|
| <span dir='ltr'>`PRE_ROLL = "pre_roll", "Pre-roll video"`</span> |<span dir='rtl'> • «تبلیغ قبل از ویدیو». </span>|
| <span dir='ltr'>`MID_ROLL = "mid_roll", "Mid-roll video"`</span> |<span dir='rtl'> • «تبلیغ وسط ویدیو». </span>|
| <span dir='ltr'>`AUDIO = "audio", "Audio"`</span> |<span dir='rtl'> • «تبلیغ صوتی». </span>|
| <span dir='ltr'>`INTERSTITIAL = "interstitial", "Interstitial"`</span> |<span dir='rtl'> • «تبلیغ میانی (پرکننده‌ی صفحه)». </span>|
| <span dir='ltr'>`NATIVE = "native", "Native"`</span> |<span dir='rtl'> • «تبلیغ هم‌شکل محتوا». </span>|
| <span dir='ltr'>`class Placement(models.TextChoices):`</span> |<span dir='rtl'> • «enum جایگاه». هر جایگاه یه اسلات مشخصه. </span>|
| <span dir='ltr'>`HOME = "home", "Home (top)"`</span> |<span dir='rtl'> • «بالای صفحه‌ی خانه». </span>|
| <span dir='ltr'>`HOME_MID = "home_mid", "Home (middle)"`</span> |<span dir='rtl'> • «وسط صفحه‌ی خانه». </span>|
| <span dir='ltr'>`HOME_BOTTOM = "home_bottom", "Home (bottom)"`</span> |<span dir='rtl'> • «پایین صفحه‌ی خانه». </span>|
| <span dir='ltr'>`BLOG = "blog", "Blog (middle native)"`</span> |<span dir='rtl'> • «وسط وبلاگ (native)». </span>|
| <span dir='ltr'>`BLOG_TOP = "blog_top", "Blog (top)"`</span> |<span dir='rtl'> • «بالای وبلاگ». </span>|
| <span dir='ltr'>`BLOG_SIDEBAR = "blog_sidebar", "Blog (sidebar)"`</span> |<span dir='rtl'> • «کنار وبلاگ». </span>|
| <span dir='ltr'>`BLOG_FOOTER = "blog_footer", "Blog (footer)"`</span> |<span dir='rtl'> • «پایین وبلاگ». </span>|
| <span dir='ltr'>`VIDEO = "video", "Video player"`</span> |<span dir='rtl'> • «داخل پلیر ویدیو». </span>|
| <span dir='ltr'>`AUDIO = "audio", "Audio player"`</span> |<span dir='rtl'> • «داخل پلیر صوتی». </span>|
| <span dir='ltr'>`APP = "app", "Mobile app"`</span> |<span dir='rtl'> • «داخل اپ موبایل». </span>|
| <span dir='ltr'>`title = models.CharField(max_length=200)`</span> |<span dir='rtl'> • «عنوان تبلیغ». </span>|
| <span dir='ltr'>`advertiser = models.CharField(max_length=200)`</span> |<span dir='rtl'> • «اسم تبلیغ‌دهنده». </span>|
| <span dir='ltr'>`ad_type = models.CharField(...)`</span> |<span dir='rtl'> • «نوع تبلیغ». `choices=AdType.choices` = «فقط از enum». </span>|
| <span dir='ltr'>`placement = models.CharField(...)`</span> |<span dir='rtl'> • «جایگاه». </span>|
| <span dir='ltr'>`target_url = models.URLField()`</span> |<span dir='rtl'> • «لینک تبلیغ». </span>|
| <span dir='ltr'>`image = models.FileField(...)`</span> |<span dir='rtl'> • «تصویر آپلودی». `upload_to` = «پوشه». `blank=True` = «اختیاری». </span>|
| <span dir='ltr'>`media_file = models.FileField(...)`</span> |<span dir='rtl'> • «فایل مدیای آپلودی (ویدیو/صدا)». </span>|
| <span dir='ltr'>`media_url = models.URLField(blank=True)`</span> |<span dir='rtl'> • **«URL خارجی مدیا»**. اگه فایل آپلود نمی‌کنی، اینجا URL بذار. </span>|
| <span dir='ltr'>`duration_seconds = models.PositiveIntegerField(default=0)`</span> |<span dir='rtl'> • «مدت نمایش (ثانیه)». </span>|
| <span dir='ltr'>`skip_after_seconds = models.PositiveIntegerField(default=0)`</span> |<span dir='rtl'> • «بعد از چند ثانیه دکمه‌ی Skip ظاهر بشه». </span>|
| <span dir='ltr'>`budget_total`</span> |<span dir='rtl'> • «بودجه‌ی کل». `DecimalField` = «عدد اعشاری دقیق». <span dir='ltr'>`max_digits=12`</span> = «حداکثر ۱۲ رقم». <span dir='ltr'>`decimal_places=4`</span> = «۴ رقم اعشار». </span>|
| <span dir='ltr'>`budget_spent`</span> |<span dir='rtl'> • «بودجه‌ی خرج‌شده». </span>|
| <span dir='ltr'>`cpm`</span> |<span dir='rtl'> • «CPM» = «هزینه به ازای هر ۱۰۰۰ نمایش». </span>|
| <span dir='ltr'>`cpc`</span> |<span dir='rtl'> • «CPC» = «هزینه به ازای هر کلیک». </span>|
| <span dir='ltr'>`daily_cap = models.PositiveIntegerField(default=0)`</span> |<span dir='rtl'> • «سقف روزانه». `0` = «نامحدود». </span>|
| <span dir='ltr'>`total_cap = models.PositiveIntegerField(default=0)`</span> |<span dir='rtl'> • «سقف کل». </span>|
| <span dir='ltr'>`frequency_cap = models.PositiveIntegerField(default=3)`</span> |<span dir='rtl'> • «سقف فرکانس». پیش‌فرض ۳ بار در ساعت. </span>|
| <span dir='ltr'>`frequency_window_seconds = models.PositiveIntegerField(default=3600)`</span> |<span dir='rtl'> • «پنجره‌ی فرکانس». ۱ ساعت. </span>|
| <span dir='ltr'>`is_active = models.BooleanField(default=True)`</span> |<span dir='rtl'> • «فعال است؟». </span>|
| <span dir='ltr'>`starts_at = models.DateTimeField(null=True, blank=True)`</span> |<span dir='rtl'> • «از چه زمانی». </span>|
| <span dir='ltr'>`ends_at = models.DateTimeField(null=True, blank=True)`</span> |<span dir='rtl'> • «تا چه زمانی». </span>|
| <span dir='ltr'>`created_at = models.DateTimeField(auto_now_add=True)`</span> |<span dir='rtl'> • «زمان ساخت». `auto_now_add=True` = «موقع ساخت پر کن». </span>|
| <span dir='ltr'>`updated_at = models.DateTimeField(auto_now=True)`</span> |<span dir='rtl'> • «زمان آخرین آپدیت». </span>|
| <span dir='ltr'>`class Meta: ordering = ["-created_at"]`</span> |<span dir='rtl'> • «جدیدترین اول». </span>|
| <span dir='ltr'>`indexes = [...]`</span> |<span dir='rtl'> • **«ایندکس‌ها»**. برای کوئری‌های سریع. </span>|
| <span dir='ltr'>`def __str__(self): return ...`</span> |<span dir='rtl'> • «نمایش». </span>|
| <span dir='ltr'>`@property def cost_per_impression(self):`</span> |<span dir='rtl'> • **«هزینه‌ی هر نمایش»**. CPM تقسیم بر ۱۰۰۰. </span>|
| <span dir='ltr'>`.quantize(Decimal("0.0001"))`</span> |<span dir='rtl'> • «۴ رقم اعشار». </span>|
| <span dir='ltr'>`@property def remaining_budget(self):`</span> |<span dir='rtl'> • «بودجه‌ی باقی‌مانده». `None` = «نامحدود». </span>|
| <span dir='ltr'>**`class AdImpression(models.Model):`**</span> |<span dir='rtl'> • **«جدول نمایش‌های تبلیغ»**. </span>|
| <span dir='ltr'>`ad = models.ForeignKey(Ad, on_delete=models.CASCADE, related_name="impressions")`</span> |<span dir='rtl'> • «کدوم تبلیغ». `ForeignKey` = «کلید خارجی». `on_delete=CASCADE` = «اگه تبلیغ حذف شد، این‌ها هم حذف بشن». `related_name` = «از سمت تبلیغ، `ad.impressions`».</span> |
| <span dir='ltr'>`user = models.ForeignKey(...)`</span> |<span dir='rtl'> • «کدوم کاربر». `null=True` = «می‌تونه خالی باشه». `on_delete=SET_NULL` = «اگه کاربر حذف شد، این `NULL` بشه». </span>|
| <span dir='ltr'>`session_key = models.CharField(...)`</span> |<span dir='rtl'> • «کلید session». برای کاربرای لاگین‌نکرده. </span>|
| <span dir='ltr'>`ip_address = models.GenericIPAddressField(...)`</span> |<span dir='rtl'> • «آدرس IP». </span>|
| <span dir='ltr'>`placement`</span> |<span dir='rtl'> • «جایگاه». </span>|
| <span dir='ltr'>`ad_type`</span> |<span dir='rtl'> • «نوع تبلیغ». </span>|
| <span dir='ltr'>`cost`</span> |<span dir='rtl'> • «هزینه‌ی این نمایش». </span>|
| <span dir='ltr'>`clicked = models.BooleanField(default=False)`</span> |<span dir='rtl'> • «کلیک شد؟». </span>|
| <span dir='ltr'>`clicked_at = models.DateTimeField(null=True, blank=True)`</span> |<span dir='rtl'> • «کی کلیک شد». </span>|
| <span dir='ltr'>`skipped = models.BooleanField(default=False)`</span> |<span dir='rtl'> • «رد شد؟». </span>|
| <span dir='ltr'>`completed = models.BooleanField(default=False)`</span> |<span dir='rtl'> • «تکمیل شد؟». </span>|
| <span dir='ltr'>`created_at = models.DateTimeField(auto_now_add=True, db_index=True)`</span> |<span dir='rtl'> • «زمان نمایش». </span>|
| <span dir='ltr'>**`class DailyAdStat(models.Model):`**</span> |<span dir='rtl'> • **«جدول آمار روزانه»**. </span>|
| <span dir='ltr'>`ad = models.ForeignKey(...)`</span> |<span dir='rtl'> • «کدوم تبلیغ». </span>|
| <span dir='ltr'>`date = models.DateField(db_index=True)`</span> |<span dir='rtl'> • «تاریخ». </span>|
| <span dir='ltr'>`impressions`, `clicks`, `skips`, `completions`</span> |<span dir='rtl'> • «شمارنده‌ها». </span>|
| <span dir='ltr'>`revenue`</span> |<span dir='rtl'> • «درآمد». </span>|
| <span dir='ltr'>`unique_together = ("ad", "date")`</span> |<span dir='rtl'> • **«یکتا»**. هر تبلیغ، هر روز فقط یه ردیف. </span>|
| <span dir='ltr'>`ordering = ["-date"]`</span> |<span dir='rtl'> • «جدیدترین اول». </span>|

</div>

---

### 🔹 فایل ۸: `ads/admin.py`

**🎯 هدف فایل:** ثبت مدل‌ها در پنل ادمین.

```python
from django.contrib import admin

from .models import Ad, AdImpression


@admin.register(Ad)
class AdAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "title",
        "advertiser",
        "ad_type",
        "placement",
        "is_active",
        "remaining_budget_display",
        "daily_cap",
        "frequency_cap",
        "created_at",
    )
    list_filter = ("ad_type", "placement", "is_active")
    search_fields = ("title", "advertiser")
    actions = ["activate_ads", "deactivate_ads"]

    @admin.display(description="Remaining budget")
    def remaining_budget_display(self, obj):
        if obj.remaining_budget is None:
            return "Unlimited"
        return obj.remaining_budget

    @admin.action(description="Activate selected ads")
    def activate_ads(self, request, queryset):
        queryset.update(is_active=True)

    @admin.action(description="Deactivate selected ads")
    def deactivate_ads(self, request, queryset):
        queryset.update(is_active=False)


@admin.register(AdImpression)
class AdImpressionAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "ad",
        "user",
        "placement",
        "ad_type",
        "cost",
        "clicked",
        "skipped",
        "completed",
        "created_at",
    )
    list_filter = ("placement", "ad_type", "clicked", "skipped", "completed")
    search_fields = ("ad__title", "ip_address")
    readonly_fields = ("created_at",)
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from django.contrib import admin`</span> |<span dir='rtl'> • «ابزار ادمین». </span>|
| <span dir='ltr'>`from .models import Ad, AdImpression`</span> |<span dir='rtl'> • «دو مدل». </span>|
| <span dir='ltr'>`@admin.register(Ad)`</span> |<span dir='rtl'> • «ثبت `Ad` در ادمین». </span>|
| <span dir='ltr'>`list_display = (...)`</span> |<span dir='rtl'> • «ستون‌های جدول». </span>|
| <span dir='ltr'>`list_filter = (...)`</span> |<span dir='rtl'> • «فیلترها». </span>|
| <span dir='ltr'>`search_fields = (...)`</span> |<span dir='rtl'> • «فیلدهای جستجو». </span>|
| <span dir='ltr'>`actions = [...]`</span> |<span dir='rtl'> • «اکشن‌های گروهی». </span>|
| <span dir='ltr'>`@admin.display(description=...)`</span> |<span dir='rtl'> • «دکوراتور نمایش». اسم ستون رو تعیین می‌کنه. </span>|
| <span dir='ltr'>`def remaining_budget_display(self, obj):`</span> |<span dir='rtl'> • «تابع نمایش بودجه». `obj` = «ردیف». </span>|
| <span dir='ltr'>`@admin.action(description=...)`</span> |<span dir='rtl'> • «دکوراتور اکشن». </span>|
| <span dir='ltr'>`def activate_ads(self, request, queryset):`</span> |<span dir='rtl'> • «فعال‌سازی گروهی». `queryset` = «ردیف‌های انتخاب‌شده». </span>|
| <span dir='ltr'>`queryset.update(is_active=True)`</span> |<span dir='rtl'> • «آپدیت گروهی». </span>|
| <span dir='ltr'>`@admin.register(AdImpression)`</span> |<span dir='rtl'> • «ثبت `AdImpression`». </span>|
| <span dir='ltr'>`search_fields = ("ad__title", "ip_address")`</span> |<span dir='rtl'> • «`ad__title`» = «از `FK ad` به `title`». </span>|
| <span dir='ltr'>`readonly_fields = ("created_at",)`</span> |<span dir='rtl'> • «فقط‌خواندنی». </span>|

</div>

---

### 🔹 فایل ۹: `ads/services/redis_client.py`

**🎯 هدف فایل:** اتصال مشترک `Redis`. همه‌ی سرویس‌ها از این استفاده می‌کنن.

```python
"""Shared Redis client for ad serving services."""

import redis
from django.conf import settings

_client = None


def get_redis() -> redis.Redis:
    global _client
    if _client is None:
        _client = redis.Redis.from_url(
            settings.AD_REDIS_URL,
            decode_responses=True,
        )
    return _client
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`import redis`</span> |<span dir='rtl'> • **«کلاینت `Redis`»**. </span>|
| <span dir='ltr'>`from django.conf import settings`</span> |<span dir='rtl'> • «تنظیمات». </span>|
| <span dir='ltr'>`_client = None`</span> |<span dir='rtl'> • «متغیر سراسری». `_` = «داخلی». </span>|
| <span dir='ltr'>`def get_redis() -> redis.Redis:`</span> |<span dir='rtl'> • «تابع برگرداندن کلاینت». <span dir='ltr'>`->`</span> = «نوع خروجی». </span>|
| <span dir='ltr'>`global _client`</span> |<span dir='rtl'> • «دسترسی به متغیر سراسری». </span>|
| <span dir='ltr'>`if _client is None:`</span> |<span dir='rtl'> • «اگه قبلاً ساخته نشده». </span>|
| <span dir='ltr'>`_client = redis.Redis.from_url(...)`</span> |<span dir='rtl'> • «بساز». `from_url` = «از `URL`». </span>|
| <span dir='ltr'>`decode_responses=True`</span> |<span dir='rtl'> • «بایت‌ها رو به متن تبدیل کن». </span>|

</div>

---

### 🔹 فایل ۱۰: `ads/services/rate_limiter.py`

**🎯 هدف فایل:** **پنجره‌ی لغزان**. با <span dir='ltr'>`Lua`</span> + <span dir='ltr'>`Sorted Set`</span>. اتمیک.

```python
"""Sliding-window rate limiter using a Redis sorted set + Lua."""

import time
import uuid

from .redis_client import get_redis

SLIDING_WINDOW_LUA = """
local key = KEYS[1]
local now = tonumber(ARGV[1])
local window = tonumber(ARGV[2])
local limit = tonumber(ARGV[3])
local member = ARGV[4]

redis.call('ZREMRANGEBYSCORE', key, 0, now - window)

local count = redis.call('ZCARD', key)
if count >= limit then
    return 0
end

redis.call('ZADD', key, now, member)
redis.call('PEXPIRE', key, window)
return 1
"""


def allow(key: str, limit: int, window_seconds: int) -> bool:
    if limit <= 0:
        return True

    now_ms = int(time.time() * 1000)
    member = f"{now_ms}:{uuid.uuid4().hex}"

    result = get_redis().eval(
        SLIDING_WINDOW_LUA,
        1,
        key,
        now_ms,
        window_seconds * 1000,
        limit,
        member,
    )
    return bool(result)


def ip_key(ip_address: str) -> str:
    return f"ad:rate:ip:{ip_address}"


def user_key(user_id) -> str:
    return f"ad:rate:user:{user_id}"
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`import time`</span> |<span dir='rtl'> • «زمان». <span dir='ltr'>`time.time()`</span> = «ثانیه از ۱۹۷۰». </span>|
| <span dir='ltr'>`import uuid`</span> |<span dir='rtl'> • «شناسه‌ی یکتا». </span>|
| <span dir='ltr'>`from .redis_client import get_redis`</span> |<span dir='rtl'> • «اتصال `Redis`». </span>|
| <span dir='ltr'>`SLIDING_WINDOW_LUA = """..."""`</span> |<span dir='rtl'> • «اسکریپت `Lua` به‌صورت رشته». `"""` = «رشته‌ی چندخطی». </span>|
| <span dir='ltr'>`local key = KEYS[1]`</span> |<span dir='rtl'> • «کلید اول». `KEYS` = «آرایه‌ی کلیدها». </span>|
| <span dir='ltr'>`local now = tonumber(ARGV[1])`</span> |<span dir='rtl'> • «آرگومان ۱». `ARGV` = «آرایه‌ی آرگومان‌ها». `tonumber` = «به عدد». </span>|
| <span dir='ltr'>`redis.call('ZREMRANGEBYSCORE', key, 0, now - window)`</span> |<span dir='rtl'> • **«حذف اعضای قدیمی»**. `ZREMRANGEBYSCORE` = «حذف بر اساس امتیاز». `0` = «از». `now - window` = «تا». </span>|
| <span dir='ltr'>`local count = redis.call('ZCARD', key)`</span> |<span dir='rtl'> • **«شمارش اعضا»**. `ZCARD` = «تعداد». </span>|
| <span dir='ltr'>`if count >= limit then return 0 end`</span> |<span dir='rtl'> • «اگه مساوی یا بیشتر از سقف بود، ۰ برگردون». </span>|
| <span dir='ltr'>`redis.call('ZADD', key, now, member)`</span> |<span dir='rtl'> • **«اضافه کردن عضو جدید»**. `ZADD` = «اضافه به Sorted Set». <span dir='ltr'>`now`</span> = «امتیاز». `member` = «عضو». </span>|
| <span dir='ltr'>`redis.call('PEXPIRE', key, window)`</span> |<span dir='rtl'> • «تنظیم انقضا». `PEXPIRE` = «انقضا به میلی‌ثانیه». </span>|
| <span dir='ltr'>`return 1`</span> |<span dir='rtl'> • «۱ برگردون». </span>|
| <span dir='ltr'>`def allow(key, limit, window_seconds):`</span> |<span dir='rtl'> • «تابع اصلی». </span>|
| <span dir='ltr'>`if limit <= 0: return True`</span> |<span dir='rtl'> • «اگه سقف ۰ یا منفی، همه‌چیز مجاز». </span>|
| <span dir='ltr'>`now_ms = int(time.time() * 1000)`</span> |<span dir='rtl'> • «زمان الان به میلی‌ثانیه». </span>|
| <span dir='ltr'>`member = f"{now_ms}:{uuid.uuid4().hex}"`</span> |<span dir='rtl'> • «عضو یکتا». </span>|
| <span dir='ltr'>`get_redis().eval(SLIDING_WINDOW_LUA, 1, key, now_ms, window_seconds * 1000, limit, member)`</span> |<span dir='rtl'> • **«اجرای اسکریپت»**. `eval` = «اجرا کن». `1` = «تعداد کلیدها». `key` = «کلید». بقیه = «آرگومان‌ها». </span>|
| <span dir='ltr'>`return bool(result)`</span> |<span dir='rtl'> • «به `bool` تبدیل». </span>|
| <span dir='ltr'>`def ip_key(ip_address): return f"ad:rate:ip:{ip_address}"`</span> |<span dir='rtl'> • «کلید برای IP». </span>|
| <span dir='ltr'>`def user_key(user_id): return f"ad:rate:user:{user_id}"`</span> |<span dir='rtl'> • «کلید برای کاربر». </span>|

</div>

---

### 🔹 فایل ۱۱: `ads/services/lock.py`

**🎯 هدف فایل:** **قفل توزیع‌شده**. با <span dir='ltr'>`SET NX EX`</span> + <span dir='ltr'>`Lua`</span> برای آزادسازی امن.

```python
"""Token-based distributed lock: SET NX EX + Lua release."""

import uuid

from .redis_client import get_redis

RELEASE_LUA = """
if redis.call('get', KEYS[1]) == ARGV[1] then
    return redis.call('del', KEYS[1])
end
return 0
"""


def acquire(key: str, ttl_seconds: int) -> str | None:
    token = uuid.uuid4().hex
    ok = get_redis().set(key, token, nx=True, ex=ttl_seconds)
    return token if ok else None


def release(key: str, token: str | None) -> None:
    if token:
        get_redis().eval(RELEASE_LUA, 1, key, token)
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`import uuid`</span> |<span dir='rtl'> • «شناسه‌ی یکتا». </span>|
| <span dir='ltr'>`from .redis_client import get_redis`</span> |<span dir='rtl'> • «اتصال `Redis`». </span>|
| <span dir='ltr'>`RELEASE_LUA = """..."""`</span> |<span dir='rtl'> • «اسکریپت `Lua` آزادسازی». </span>|
| <span dir='ltr'>`if redis.call('get', KEYS[1]) == ARGV[1] then`</span> |<span dir='rtl'> • «اگه مقدار کلید برابر توکن منه...». </span>|
| <span dir='ltr'>`return redis.call('del', KEYS[1])`</span> |<span dir='rtl'> • «...حذفش کن». </span>|
| <span dir='ltr'>`end`</span> |<span dir='rtl'> • «پایان شرط». </span>|
| <span dir='ltr'>`return 0`</span> |<span dir='rtl'> • «۰ برگردون». </span>|
| <span dir='ltr'>`def acquire(key, ttl_seconds):`</span> |<span dir='rtl'> • «گرفتن قفل». <span dir='ltr'>`-> str \| None`</span> = «یا رشته یا None». </span>|
| <span dir='ltr'>`token = uuid.uuid4().hex`</span> |<span dir='rtl'> • «توکن یکتا». </span>|
| <span dir='ltr'>`ok = get_redis().set(key, token, nx=True, ex=ttl_seconds)`</span> |<span dir='rtl'> • **«`SET` با `NX` و `EX`»**. <span dir='ltr'>`nx=True`</span> = «فقط اگه وجود نداره». <span dir='ltr'>`ex=ttl_seconds`</span> = «TTL (زمان انقضا)». </span>|
| <span dir='ltr'>`return token if ok else None`</span> |<span dir='rtl'> • «اگه موفق، توکن. وگرنه `None`». </span>|
| <span dir='ltr'>`def release(key, token):`</span> |<span dir='rtl'> • «آزاد کردن قفل». </span>|
| <span dir='ltr'>`if token:`</span> |<span dir='rtl'> • «اگه توکن داری». </span>|
| <span dir='ltr'>`get_redis().eval(RELEASE_LUA, 1, key, token)`</span> |<span dir='rtl'> • «اجرای اسکریپت». </span>|

</div>

---

### 🔹 فایل ۱۲: `ads/services/frequency_capper.py`

**🎯 هدف فایل:** **سقف فرکانس**. با <span dir='ltr'>`INCR`</span> + <span dir='ltr'>`EXPIRE`</span> در `Lua`.

```python
"""Per-user per-ad frequency capping using Redis INCR + EXPIRE."""

from .redis_client import get_redis

ALLOW_LUA = """
local key = KEYS[1]
local cap = tonumber(ARGV[1])
local window = tonumber(ARGV[2])

if cap <= 0 then
    return 1
end

local current = tonumber(redis.call('GET', key) or '0')
if current >= cap then
    return 0
end

current = redis.call('INCR', key)
if current == 1 then
    redis.call('EXPIRE', key, window)
end

return 1
"""


def allow(user_key: str, ad_id: int, cap: int, window_seconds: int) -> bool:
    key = f"ad:freq:{user_key}:{ad_id}"
    result = get_redis().eval(ALLOW_LUA, 1, key, cap, window_seconds)
    return bool(result)


def rollback(user_key: str, ad_id: int) -> None:
    key = f"ad:freq:{user_key}:{ad_id}"
    current = get_redis().decr(key)
    if current <= 0:
        get_redis().delete(key)
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from .redis_client import get_redis`</span> |<span dir='rtl'> • «اتصال `Redis`». </span>|
| <span dir='ltr'>`ALLOW_LUA = """..."""`</span> |<span dir='rtl'> • «اسکریپت اجازه». </span>|
| <span dir='ltr'>`local key = KEYS[1]`</span> |<span dir='rtl'> • «کلید». </span>|
| <span dir='ltr'>`local cap = tonumber(ARGV[1])`</span> |<span dir='rtl'> • «سقف». </span>|
| <span dir='ltr'>`local window = tonumber(ARGV[2])`</span> |<span dir='rtl'> • «پنجره». </span>|
| <span dir='ltr'>`if cap <= 0 then return 1 end`</span> |<span dir='rtl'> • «اگه سقف ۰ بود، نامحدود». </span>|
| <span dir='ltr'>`local current = tonumber(redis.call('GET', key) or '0')`</span> |<span dir='rtl'> • «بخون». </span>|
| <span dir='ltr'>`if current >= cap then return 0 end`</span> |<span dir='rtl'> • «اگه به سقف رسید، رد کن». </span>|
| <span dir='ltr'>`current = redis.call('INCR', key)`</span> |<span dir='rtl'> • «یکی اضافه کن». </span>|
| <span dir='ltr'>`if current == 1 then redis.call('EXPIRE', key, window) end`</span> |<span dir='rtl'> • «اگه اولین باره، انقضا بذار». </span>|
| <span dir='ltr'>`return 1`</span> |<span dir='rtl'> • «موفق». </span>|
| <span dir='ltr'>`def allow(user_key, ad_id, cap, window_seconds):`</span> |<span dir='rtl'> • «تابع اجازه». </span>|
| <span dir='ltr'>`key = f"ad:freq:{user_key}:{ad_id}"`</span> |<span dir='rtl'> • «کلید ترکیبی». </span>|
| <span dir='ltr'>`result = get_redis().eval(ALLOW_LUA, 1, key, cap, window_seconds)`</span> |<span dir='rtl'> • «اجرا». </span>|
| <span dir='ltr'>`return bool(result)`</span> |<span dir='rtl'> • «به `bool`». </span>|
| <span dir='ltr'>`def rollback(user_key, ad_id):`</span> |<span dir='rtl'> • «برگردوندن». اگه بعد از فرکانس، بودجه رد شد. </span>|
| <span dir='ltr'>`current = get_redis().decr(key)`</span> |<span dir='rtl'> • «یکی کم کن». </span>|
| <span dir='ltr'>`if current <= 0: get_redis().delete(key)`</span> |<span dir='rtl'> • «اگه صفر یا منفی، کلید رو پاک کن». </span>|

</div>

---

### 🔹 فایل ۱۳: `ads/services/ad_selector.py`

**🎯 هدف فایل:** **انتخابگر تبلیغ**. قفل ← فرکانس ← بودجه ← ثبت نمایش. همه با هم.

```python
"""Select and serve an eligible ad safely."""

import random
from decimal import Decimal

from django.db.models import F, Q
from django.utils import timezone

from ..models import Ad, AdImpression
from . import frequency_capper, lock
from .redis_client import get_redis


def get_user_key(request) -> str:
    if request.user.is_authenticated:
        return f"user:{request.user.pk}"

    if not request.session.session_key:
        request.session.save()
    return f"session:{request.session.session_key}"


def _eligible(ad: Ad) -> bool:
    now = timezone.now()

    if not ad.is_active:
        return False
    if ad.starts_at and ad.starts_at > now:
        return False
    if ad.ends_at and ad.ends_at < now:
        return False

    if ad.budget_total > 0 and ad.remaining_budget <= 0:
        return False

    if ad.daily_cap > 0:
        today = timezone.localdate()
        daily_count = AdImpression.objects.filter(
            ad=ad,
            created_at__date=today,
        ).count()
        if daily_count >= ad.daily_cap:
            return False

    if ad.total_cap > 0:
        if AdImpression.objects.filter(ad=ad).count() >= ad.total_cap:
            return False

    return True


def _reserve_budget(ad: Ad, cost: Decimal) -> bool:
    if ad.budget_total <= 0:
        return True

    updated = Ad.objects.filter(
        pk=ad.pk,
        budget_spent__lte=F("budget_total") - cost,
    ).update(budget_spent=F("budget_spent") + cost)
    return updated == 1


def _refund_budget(ad: Ad, cost: Decimal) -> None:
    if ad.budget_total <= 0:
        return
    Ad.objects.filter(pk=ad.pk).update(budget_spent=F("budget_spent") - cost)


def _has_media(ad) -> bool:
    return bool(ad.media_url or ad.media_file or ad.image)


def serve_ad(request, placement: str, ad_type: str | None = None):
    now = timezone.now()

    qs = Ad.objects.filter(is_active=True, placement=placement)
    if ad_type:
        qs = qs.filter(ad_type=ad_type)
    qs = qs.filter(Q(starts_at__isnull=True) | Q(starts_at__lte=now))
    qs = qs.filter(Q(ends_at__isnull=True) | Q(ends_at__gte=now))

    candidates = list(qs)
    random.shuffle(candidates)

    user_key = get_user_key(request)

    for ad in candidates:
        if not _has_media(ad):
            continue
        if not _eligible(ad):
            continue

        cost = ad.cost_per_impression
        lock_key = f"ad:serve:{user_key}:{ad.pk}"
        token = lock.acquire(lock_key, 5)
        if token is None:
            continue

        frequency_reserved = False
        budget_reserved = False
        served = False
        try:
            if not frequency_capper.allow(
                user_key, ad.pk, ad.frequency_cap, ad.frequency_window_seconds
            ):
                continue
            frequency_reserved = True

            if not _reserve_budget(ad, cost):
                continue
            budget_reserved = True

            impression = AdImpression.objects.create(
                ad=ad,
                user=request.user if request.user.is_authenticated else None,
                session_key=request.session.session_key,
                ip_address=request.META.get("REMOTE_ADDR"),
                placement=placement,
                ad_type=ad.ad_type,
                cost=cost,
            )
            served = True
            return ad, impression
        finally:
            if frequency_reserved and not served:
                frequency_capper.rollback(user_key, ad.pk)
            if budget_reserved and not served:
                _refund_budget(ad, cost)
            lock.release(lock_key, token)

    return None, None
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`import random`</span> |<span dir='rtl'> • «تصادفی». برای انتخاب تصادفی بین کاندیداها. </span>|
| <span dir='ltr'>`from decimal import Decimal`</span> |<span dir='rtl'> • «عدد اعشاری دقیق». </span>|
| <span dir='ltr'>`from django.db.models import F, Q`</span> |<span dir='rtl'> • **«<span dir='ltr'>`F`</span>»** = «ارجاع به فیلد در <span dir='ltr'>`DB`</span>». **«<span dir='ltr'>`Q`</span>»** = «شرط پیچیده». </span>|
| <span dir='ltr'>`from django.utils import timezone`</span> |<span dir='rtl'> • «زمان». </span>|
| <span dir='ltr'>`from ..models import Ad, AdImpression`</span> |<span dir='rtl'> • «دو مدل». `..` = «دو سطح بالا». </span>|
| <span dir='ltr'>`from . import frequency_capper, lock`</span> |<span dir='rtl'> • «دو سرویس». `incorrect` = «همون پوشه». </span>|
| <span dir='ltr'>`def get_user_key(request):`</span> |<span dir='rtl'> • «کلید کاربر». </span>|
| <span dir='ltr'>`if request.user.is_authenticated:`</span> |<span dir='rtl'> • «اگه لاگین کرده». </span>|
| <span dir='ltr'>`return f"user:{request.user.pk}"`</span> |<span dir='rtl'> • «کلید برای کاربر لاگین‌کرده». </span>|
| <span dir='ltr'>`if not request.session.session_key:`</span> |<span dir='rtl'> • «اگه session نداره». </span>|
| <span dir='ltr'>`request.session.save()`</span> |<span dir='rtl'> • «session بساز». </span>|
| <span dir='ltr'>`return f"session:{request.session.session_key}"`</span> |<span dir='rtl'> • «کلید برای session». </span>|
| <span dir='ltr'>`def _eligible(ad):`</span> |<span dir='rtl'> • «آیا این تبلیغ قابل نمایشه؟». </span>|
| <span dir='ltr'>`if not ad.is_active: return False`</span> |<span dir='rtl'> • «غیرفعال ← نه». </span>|
| <span dir='ltr'>`if ad.starts_at and ad.starts_at > now: return False`</span> |<span dir='rtl'> • «هنوز شروع نشده ← نه». </span>|
| <span dir='ltr'>`if ad.ends_at and ad.ends_at <span now: return False`</span> |<span dir='rtl'> • «تموم شده ← نه». </span>|
| <span dir='ltr'>`if ad.budget_total > 0 and ad.remaining_budget <= 0: return False`</span> |<span dir='rtl'> • «بودجه تموم ← نه». </span>|
| <span dir='ltr'>`if ad.daily_cap > 0:`</span> |<span dir='rtl'> • «اگه سقف روزانه داریم...». </span>|
| <span dir='ltr'>`today = timezone.localdate()`</span> |<span dir='rtl'> • «تاریخ امروز». </span>|
| <span dir='ltr'>`daily_count = AdImpression.objects.filter(...).count()`</span> |<span dir='rtl'> • «شمارش نمایش‌های امروز». </span>|
| <span dir='ltr'>`created_at__date=today`</span> |<span dir='rtl'> • **«<span dir='ltr'>`__date`</span>»** = «بخش تاریخ». </span>|
| <span dir='ltr'>`if daily_count >= ad.daily_cap: return False`</span> |<span dir='rtl'> • «سقف روزانه رسیده ← نه». </span>|
| <span dir='ltr'>`if ad.total_cap > 0:`</span> |<span dir='rtl'> • «اگه سقف کل داریم...». </span>|
| <span dir='ltr'>`if AdImpression.objects.filter(ad=ad).count() >= ad.total_cap: return False`</span> |<span dir='rtl'> • «سقف کل رسیده ← نه». </span>|
| <span dir='ltr'>`return True`</span> |<span dir='rtl'> • «اوکی». </span>|
| <span dir='ltr'>`def _reserve_budget(ad, cost):`</span> |<span dir='rtl'> • «رزرو بودجه». </span>|
| <span dir='ltr'>`if ad.budget_total <= 0: return True`</span> |<span dir='rtl'> • «اگه بودجه‌ای نیست، همیشه موفق». </span>|
| <span dir='ltr'>`updated = Ad.objects.filter(...).update(...)`</span> |<span dir='rtl'> • **«آپدیت اتمیک»**. <span dir='ltr'>`update()`</span> برمی‌گردونه «چند ردیف آپدیت شد». </span>|
| <span dir='ltr'>`pk=ad.pk`</span> |<span dir='rtl'> • «همون ردیف». </span>|
| <span dir='ltr'>`budget_spent__lte=F("budget_total") - cost`</span> |<span dir='rtl'> • **«فیلتر امن»**. فقط اگه بودجه‌ی باقی‌مانده <span dir='ltr'>≥</span> هزینه. <span dir='ltr'>`__lte`</span> = «کمتر یا مساوی». </span>|
| <span dir='ltr'>`budget_spent=F("budget_spent") + cost`</span> |<span dir='rtl'> • **«زیاد کردن بودجه»**. `F` = «به‌جای مقدار، خود فیلد». </span>|
| <span dir='ltr'>`return updated == 1`</span> |<span dir='rtl'> • «اگه ۱ ردیف آپدیت شد، موفق». </span>|
| <span dir='ltr'>`def _refund_budget(ad, cost):`</span> |<span dir='rtl'> • «برگردوندن بودجه». </span>|
| <span dir='ltr'>`Ad.objects.filter(pk=ad.pk).update(budget_spent=F("budget_spent") - cost)`</span> |<span dir='rtl'> • «کم کردن». </span>|
| <span dir='ltr'>`def _has_media(ad):`</span> |<span dir='rtl'> • «آیا مدیا داره؟». </span>|
| <span dir='ltr'>`return bool(ad.media_url or ad.media_file or ad.image)`</span> |<span dir='rtl'> • «یکی از این‌ها». </span>|
| <span dir='ltr'>`def serve_ad(request, placement, ad_type=None):`</span> |<span dir='rtl'> • «تابع اصلی». </span>|
| <span dir='ltr'>`qs = Ad.objects.filter(...)`</span> |<span dir='rtl'> • «کوئری اولیه». </span>|
| <span dir='ltr'>`if ad_type: qs = qs.filter(ad_type=ad_type)`</span> |<span dir='rtl'> • «اگه نوع مشخص شد، فیلتر کن». </span>|
| <span dir='ltr'>`qs = qs.filter(Q(starts_at__isnull=True) \| Q(starts_at__lte=now))`</span> |<span dir='rtl'> • **«`Q`»** = «شرط پیچیده». `\|` = «یا». `isnull=True` = «خالیه». `lte` = «کمتر یا مساوی». </span>|
| <span dir='ltr'>`qs = qs.filter(Q(ends_at__isnull=True) \| Q(ends_at__gte=now))`</span> |<span dir='rtl'> • «یا تموم نشده». </span>|
| <span dir='ltr'>`candidates = list(qs)`</span> |<span dir='rtl'> • «تبدیل به لیست». </span>|
| <span dir='ltr'>`random.shuffle(candidates)`</span> |<span dir='rtl'> • «بر زدن تصادفی». </span>|
| <span dir='ltr'>`user_key = get_user_key(request)`</span> |<span dir='rtl'> • «کلید کاربر». </span>|
| <span dir='ltr'>`for ad in candidates:`</span> |<span dir='rtl'> • «حلقه». </span>|
| <span dir='ltr'>`if not _has_media(ad): continue`</span> |<span dir='rtl'> • «اگه مدیا نداره، برو بعدی». `continue` = «برو به تکرار بعد». </span>|
| <span dir='ltr'>`if not _eligible(ad): continue`</span> |<span dir='rtl'> • «اگه قابل نمایش نیست، برو بعدی». </span>|
| <span dir='ltr'>`cost = ad.cost_per_impression`</span> |<span dir='rtl'> • «هزینه‌ی هر نمایش». </span>|
| <span dir='ltr'>`lock_key = f"ad:serve:{user_key}:{ad.pk}"`</span> |<span dir='rtl'> • «کلید قفل». </span>|
| <span dir='ltr'>`token = lock.acquire(lock_key, 5)`</span> |<span dir='rtl'> • «گرفتن قفل ۵ ثانیه». </span>|
| <span dir='ltr'>`if token is None: continue`</span> |<span dir='rtl'> • «اگه قفل نشد، برو بعدی». </span>|
| <span dir='ltr'>`frequency_reserved = False`</span> |<span dir='rtl'> • «پرچم». برای cleanup. </span>|
| <span dir='ltr'>`budget_reserved = False`</span> |<span dir='rtl'> • «پرچم». </span>|
| <span dir='ltr'>`served = False`</span> |<span dir='rtl'> • «پرچم». </span>|
| <span dir='ltr'>`try:`</span> |<span dir='rtl'> • «شروع بلوک امن». </span>|
| <span dir='ltr'>`if not frequency_capper.allow(...): continue`</span> |<span dir='rtl'> • «اگه فرکانس اجازه نداد...». </span>|
| <span dir='ltr'>`frequency_reserved = True`</span> |<span dir='rtl'> • «پرچم رو ست کن». </span>|
| <span dir='ltr'>`if not _reserve_budget(ad, cost): continue`</span> |<span dir='rtl'> • «اگه بودجه رزرو نشد...». </span>|
| <span dir='ltr'>`budget_reserved = True`</span> |<span dir='rtl'> • «پرچم رو ست کن». </span>|
| <span dir='ltr'>`impression = AdImpression.objects.create(...)`</span> |<span dir='rtl'> • «ثبت نمایش». </span>|
| <span dir='ltr'>`user=request.user if request.user.is_authenticated else None`</span> |<span dir='rtl'> • «اگه لاگین، کاربر. وگرنه `None`». </span>|
| <span dir='ltr'>`session_key=request.session.session_key`</span> |<span dir='rtl'> • «session». </span>|
| <span dir='ltr'>`ip_address=request.META.get("REMOTE_ADDR")`</span> |<span dir='rtl'> • «IP». </span>|
| <span dir='ltr'>`served = True`</span> |<span dir='rtl'> • «پرچم». </span>|
| <span dir='ltr'>`return ad, impression`</span> |<span dir='rtl'> • «برگردون». </span>|
| <span dir='ltr'>`finally:`</span> |<span dir='rtl'> • **«همیشه اجرا شود»** (موفق یا ناموفق). </span>|
| <span dir='ltr'>`if frequency_reserved and not served:`</span> |<span dir='rtl'> • «اگه فرکانس رزرو شد ولی نمایش نشد». </span>|
| <span dir='ltr'>`frequency_capper.rollback(user_key, ad.pk)`</span> |<span dir='rtl'> • «برگردون». </span>|
| <span dir='ltr'>`if budget_reserved and not served:`</span> |<span dir='rtl'> • «اگه بودجه رزرو شد ولی نمایش نشد». </span>|
| <span dir='ltr'>`_refund_budget(ad, cost)`</span> |<span dir='rtl'> • «برگردون». </span>|
| <span dir='ltr'>`lock.release(lock_key, token)`</span> |<span dir='rtl'> • «آزاد کن». </span>|
| <span dir='ltr'>`return None, None`</span> |<span dir='rtl'> • «هیچ تبلیغی پیدا نشد». </span>|

</div>

---

### 🔹 فایل ۱۴: `ads/tasks.py`

**🎯 هدف فایل:** تسک‌های `Celery` برای کارهای پس‌زمینه.

```python
"""Celery tasks for ad serving."""

import json
from datetime import timedelta
from decimal import Decimal

from celery import shared_task
from django.db.models import Count, Q, Sum
from django.utils import timezone

from .models import AdImpression, DailyAdStat
from .services.redis_client import get_redis


@shared_task
def record_click(impression_id: int) -> str:
    AdImpression.objects.filter(pk=impression_id, clicked=False).update(
        clicked=True,
        clicked_at=timezone.now(),
    )
    return f"Click recorded for impression {impression_id}"


@shared_task
def aggregate_daily_stats() -> str:
    yesterday = timezone.localdate() - timedelta(days=1)

    rows = (
        AdImpression.objects.filter(created_at__date=yesterday)
        .values("ad_id")
        .annotate(
            impressions=Count("id"),
            clicks=Count("id", filter=Q(clicked=True)),
            skips=Count("id", filter=Q(skipped=True)),
            completions=Count("id", filter=Q(completed=True)),
            revenue=Sum("cost"),
        )
    )

    count = 0
    for row in rows:
        DailyAdStat.objects.update_or_create(
            ad_id=row["ad_id"],
            date=yesterday,
            defaults={
                "impressions": row["impressions"],
                "clicks": row["clicks"],
                "skips": row["skips"],
                "completions": row["completions"],
                "revenue": row["revenue"] or Decimal("0"),
            },
        )
        count += 1

    payload = {"date": str(yesterday), "ads": count}
    get_redis().set("ad:stats:last_aggregation", json.dumps(payload), ex=86400)

    return f"Aggregated {count} ads for {yesterday}"


@shared_task
def cleanup_old_impressions(days: int = 90) -> str:
    cutoff = timezone.now() - timedelta(days=days)
    deleted, _ = AdImpression.objects.filter(created_at__lt=cutoff).delete()
    return f"Deleted {deleted} impressions older than {days} days"
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`import json`</span> |<span dir='rtl'> • «JSON» = «فرمت متن برای داده». </span>|
| <span dir='ltr'>`from datetime import timedelta`</span> |<span dir='rtl'> • «فاصله‌ی زمانی». </span>|
| <span dir='ltr'>`from decimal import Decimal`</span> |<span dir='rtl'> • «عدد اعشاری دقیق». </span>|
| <span dir='ltr'>`from celery import shared_task`</span> |<span dir='rtl'> • **«دکوراتور تسک»**. <span dir='ltr'>`@shared_task`</span> = «این تابع یه تسک `Celery` است». </span>|
| <span dir='ltr'>`from django.db.models import Count, Q, Sum`</span> |<span dir='rtl'> • `Count` = «شمارش». `Q` = «شرط». `Sum` = «جمع». </span>|
| <span dir='ltr'>`from django.utils import timezone`</span> |<span dir='rtl'> • «زمان». </span>|
| <span dir='ltr'>`from .models import AdImpression, DailyAdStat`</span> |<span dir='rtl'> • «دو مدل». </span>|
| <span dir='ltr'>`from .services.redis_client import get_redis`</span> |<span dir='rtl'> • «اتصال `Redis`». </span>|
| <span dir='ltr'>`@shared_task`</span> |<span dir='rtl'> • **«این تابع یه تسک است»**. </span>|
| <span dir='ltr'>`def record_click(impression_id):`</span> |<span dir='rtl'> • «ثبت کلیک». </span>|
| <span dir='ltr'>`AdImpression.objects.filter(pk=impression_id, clicked=False).update(...)`</span> |<span dir='rtl'> • «فقط اگه قبلاً کلیک نشده». امن. </span>|
| <span dir='ltr'>`clicked=True, clicked_at=timezone.now()`</span> |<span dir='rtl'> • «ست کن». </span>|
| <span dir='ltr'>`return f"..."`</span> |<span dir='rtl'> • «برگردون». </span>|
| <span dir='ltr'>`@shared_task`</span> |<span dir='rtl'> • «تسک بعدی». </span>|
| <span dir='ltr'>`def aggregate_daily_stats():`</span> |<span dir='rtl'> • «تجمیع آمار دیروز». </span>|
| <span dir='ltr'>`yesterday = timezone.localdate() - timedelta(days=1)`</span> |<span dir='rtl'> • «تاریخ دیروز». </span>|
| <span dir='ltr'>`rows = (...)`</span> |<span dir='rtl'> • «کوئری». </span>|
| <span dir='ltr'>`.filter(created_at__date=yesterday)`</span> |<span dir='rtl'> • «فقط دیروز». </span>|
| <span dir='ltr'>`.values("ad_id")`</span> |<span dir='rtl'> • «گروه‌بندی بر اساس `ad_id`». </span>|
| <span dir='ltr'>`.annotate(impressions=Count("id"), ...)`</span> |<span dir='rtl'> • **«محاسبه»**. </span>|
| <span dir='ltr'>`Count("id", filter=Q(clicked=True))`</span> |<span dir='rtl'> • **«شمارش با شرط»**. <span dir='ltr'>`filter=Q(...)`</span> = «فقط اون‌هایی که `clicked=True`». </span>|
| <span dir='ltr'>`revenue=Sum("cost")`</span> |<span dir='rtl'> • «جمع `cost`». </span>|
| <span dir='ltr'>`count = 0`</span> |<span dir='rtl'> • «شمارنده». </span>|
| <span dir='ltr'>`for row in rows:`</span> |<span dir='rtl'> • «حلقه». </span>|
| <span dir='ltr'>`DailyAdStat.objects.update_or_create(...)`</span> |<span dir='rtl'> • «یا بساز یا آپدیت کن». </span>|
| <span dir='ltr'>`defaults={...}`</span> |<span dir='rtl'> • «مقادیری که ست بشن». </span>|
| <span dir='ltr'>`count += 1`</span> |<span dir='rtl'> • «شمارنده». </span>|
| <span dir='ltr'>`payload = {...}`</span> |<span dir='rtl'> • «داده‌ی JSON». </span>|
| <span dir='ltr'>`get_redis().set("ad:stats:last_aggregation", json.dumps(payload), ex=86400)`</span> |<span dir='rtl'> • «ذخیره در <span dir='ltr'>`Redis`</span>». <span dir='ltr'>`ex=86400`</span> = «۱ روز». </span>|
| <span dir='ltr'>`return f"..."`</span> |<span dir='rtl'> • «برگردون». </span>|
| <span dir='ltr'>`@shared_task`</span> |<span dir='rtl'> • «تسک بعدی». </span>|
| <span dir='ltr'>`def cleanup_old_impressions(days=90):`</span> |<span dir='rtl'> • «پاک‌سازی قدیمی‌ها». </span>|
| <span dir='ltr'>`cutoff = timezone.now() - timedelta(days=days)`</span> |<span dir='rtl'> • «تاریخ برش». </span>|
| <span dir='ltr'>`deleted, _ = AdImpression.objects.filter(created_at__lt=cutoff).delete()`</span> |<span dir='rtl'> • **«حذف»**. <span dir='ltr'>`__lt`</span> = «کمتر از». <span dir='ltr'>`delete()`</span> برمی‌گردونه «(تعداد، دیکشنری)». </span>|
| <span dir='ltr'>`return f"..."`</span> |<span dir='rtl'> • «برگردون». </span>|

</div>

---

### 🔹 فایل ۱۵: `ads/views.py`

**🎯 هدف فایل:** ویوهای <span dir='ltr'>`UI`</span> + <span dir='ltr'>`API`</span> + داشبورد.

```python
"""Views for ad serving, tracking, and admin dashboard."""

import json
from datetime import timedelta

from django.conf import settings
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Count, Q, Sum
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.utils import timezone
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST

from .models import Ad, AdImpression
from .services import ad_selector, rate_limiter

SAMPLE_VIDEO = "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample"
SAMPLE_AUDIO = "https://www.soundhelix.com/examples/mp3"


def _rate_limited(request) -> bool:
    ip = request.META.get("REMOTE_ADDR") or "0.0.0.0"
    return not rate_limiter.allow(
        rate_limiter.ip_key(ip),
        settings.AD_RATE_LIMIT_PER_MINUTE,
        60,
    )


@ensure_csrf_cookie
def home(request):
    return render(request, "ads/home.html")


@ensure_csrf_cookie
def blog(request):
    return render(request, "ads/blog.html")


@ensure_csrf_cookie
def video(request):
    return render(
        request,
        "ads/video.html",
        {
            "content_url": f"{SAMPLE_VIDEO}/ForBiggerJoyrides.mp4",
            "mid_roll_at": 10,
        },
    )


@ensure_csrf_cookie
def audio(request):
    return render(
        request,
        "ads/audio.html",
        {
            "content_url": f"{SAMPLE_AUDIO}/SoundHelix-Song-1.mp3",
            "mid_roll_at": 20,
        },
    )


@ensure_csrf_cookie
def app_simulator(request):
    return render(
        request,
        "ads/app_simulator.html",
        {"is_premium": request.session.get("is_premium", False)},
    )


@require_POST
def api_subscribe_premium(request):
    request.session["is_premium"] = True
    return JsonResponse({"ok": True, "is_premium": True})


@require_POST
def api_cancel_premium(request):
    request.session.pop("is_premium", None)
    return JsonResponse({"ok": True, "is_premium": False})


def _media_url(ad):
    if ad.media_file:
        return ad.media_file.url
    if ad.image:
        return ad.image.url
    return ad.media_url or ""


def api_serve_ad(request, placement):
    if _rate_limited(request):
        return JsonResponse({"ok": False, "error": "rate_limited"}, status=429)

    ad_type = request.GET.get("ad_type") or None
    ad, impression = ad_selector.serve_ad(request, placement, ad_type)
    if ad is None:
        return JsonResponse({"ok": True, "ad": None})

    return JsonResponse(
        {
            "ok": True,
            "ad": {
                "id": ad.id,
                "title": ad.title,
                "advertiser": ad.advertiser,
                "ad_type": ad.ad_type,
                "placement": ad.placement,
                "media": _media_url(ad),
                "target_url": ad.target_url,
                "duration_seconds": ad.duration_seconds,
                "skip_after_seconds": ad.skip_after_seconds,
            },
            "impression_id": impression.id,
        }
    )


@require_POST
def api_click_ad(request, impression_id):
    get_object_or_404(AdImpression, pk=impression_id)
    AdImpression.objects.filter(pk=impression_id, clicked=False).update(
        clicked=True, clicked_at=timezone.now()
    )
    return JsonResponse({"ok": True})


@require_POST
def api_skip_ad(request, impression_id):
    AdImpression.objects.filter(pk=impression_id).update(skipped=True)
    return JsonResponse({"ok": True})


@require_POST
def api_complete_ad(request, impression_id):
    AdImpression.objects.filter(pk=impression_id).update(completed=True)
    return JsonResponse({"ok": True})


@staff_member_required
def dashboard(request):
    total_impressions = AdImpression.objects.count()
    total_clicks = AdImpression.objects.filter(clicked=True).count()
    total_skips = AdImpression.objects.filter(skipped=True).count()
    total_completions = AdImpression.objects.filter(completed=True).count()
    total_revenue = AdImpression.objects.aggregate(t=Sum("cost"))["t"] or 0
    ctr = (total_clicks / total_impressions * 100) if total_impressions else 0

    ads_stats = (
        Ad.objects.annotate(
            impression_count=Count("impressions"),
            click_count=Count("impressions", filter=Q(impressions__clicked=True)),
            skip_count=Count("impressions", filter=Q(impressions__skipped=True)),
            revenue=Sum("impressions__cost"),
        )
        .order_by("-impression_count")
    )

    today = timezone.localdate()
    days = [today - timedelta(days=i) for i in range(6, -1, -1)]
    labels, imp_series, click_series, rev_series = [], [], [], []
    for d in days:
        qs = AdImpression.objects.filter(created_at__date=d)
        labels.append(d.strftime("%m/%d"))
        imp_series.append(qs.count())
        click_series.append(qs.filter(clicked=True).count())
        rev_series.append(float(qs.aggregate(t=Sum("cost"))["t"] or 0))

    return render(
        request,
        "ads/dashboard.html",
        {
            "total_impressions": total_impressions,
            "total_clicks": total_clicks,
            "total_skips": total_skips,
            "total_completions": total_completions,
            "total_revenue": total_revenue,
            "ctr": round(ctr, 2),
            "ads_stats": ads_stats,
            "chart_labels": json.dumps(labels),
            "chart_impressions": json.dumps(imp_series),
            "chart_clicks": json.dumps(click_series),
            "chart_revenue": json.dumps(rev_series),
        },
    )
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`import json`</span> |<span dir='rtl'> • «JSON». </span>|
| <span dir='ltr'>`from datetime import timedelta`</span> |<span dir='rtl'> • «فاصله‌ی زمانی». </span>|
| <span dir='ltr'>`from django.conf import settings`</span> |<span dir='rtl'> • «تنظیمات». </span>|
| <span dir='ltr'>`from django.contrib.admin.views.decorators import staff_member_required`</span> |<span dir='rtl'> • **«دکوراتور فقط staff»**. </span>|
| <span dir='ltr'>`from django.db.models import Count, Q, Sum`</span> |<span dir='rtl'> • «شمارش، شرط، جمع». </span>|
| <span dir='ltr'>`from django.http import JsonResponse`</span> |<span dir='rtl'> • **«پاسخ JSON»**. </span>|
| <span dir='ltr'>`from django.shortcuts import get_object_or_404, render`</span> |<span dir='rtl'> • `render` = «رندر قالب». <span dir='ltr'>`get_object_or_404`</span> = «بگیر یا 404». </span>|
| <span dir='ltr'>`from django.utils import timezone`</span> |<span dir='rtl'> • «زمان». </span>|
| <span dir='ltr'>`from django.views.decorators.csrf import ensure_csrf_cookie`</span> |<span dir='rtl'> • **«دکوراتور CSRF»**. کوکی CSRF رو ست می‌کنه. </span>|
| <span dir='ltr'>`from django.views.decorators.http import require_POST`</span> |<span dir='rtl'> • **«دکوراتور POST»**. فقط درخواست POST قبول کن. </span>|
| <span dir='ltr'>`from .models import Ad, AdImpression`</span> |<span dir='rtl'> • «دو مدل». </span>|
| <span dir='ltr'>`from .services import ad_selector, rate_limiter`</span> |<span dir='rtl'> • «دو سرویس». </span>|
| <span dir='ltr'>`SAMPLE_VIDEO = "..."`</span> |<span dir='rtl'> • **«آدرس ویدیوی نمونه»**. از Google bucket. </span>|
| <span dir='ltr'>`SAMPLE_AUDIO = "..."`</span> |<span dir='rtl'> • **«آدرس صوت نمونه»**. از SoundHelix. </span>|
| <span dir='ltr'>`def _rate_limited(request):`</span> |<span dir='rtl'> • «آیا محدود شده؟». </span>|
| <span dir='ltr'>`ip = request.META.get("REMOTE_ADDR") or "0.0.0.0"`</span> |<span dir='rtl'> • «IP کاربر». `META` = «دیکشنری متادیتای درخواست». </span>|
| <span dir='ltr'>`return not rate_limiter.allow(...)`</span> |<span dir='rtl'> • **«معکوس»**. `allow` برمی‌گردونه True اگه اجازه داره. ما می‌خوایم «محدود شده؟» یعنی `not allow`. </span>|
| <span dir='ltr'>`rate_limiter.ip_key(ip)`</span> |<span dir='rtl'> • «کلید برای IP». </span>|
| <span dir='ltr'>`settings.AD_RATE_LIMIT_PER_MINUTE`</span> |<span dir='rtl'> • «سقف» (۶۰). </span>|
| <span dir='ltr'>`60`</span> |<span dir='rtl'> • «پنجره» (۶۰ ثانیه). </span>|
| <span dir='ltr'>`@ensure_csrf_cookie`</span> |<span dir='rtl'> • «کوکی CSRF رو ست کن». </span>|
| <span dir='ltr'>`def home(request):`</span> |<span dir='rtl'> • «ویو صفحه‌ی خانه». </span>|
| <span dir='ltr'>`return render(request, "ads/home.html")`</span> |<span dir='rtl'> • «رندر». </span>|
| <span dir='ltr'>`def blog(request):`</span> |<span dir='rtl'> • «ویو وبلاگ». </span>|
| <span dir='ltr'>`def video(request):`</span> |<span dir='rtl'> • «ویو ویدیو». </span>|
| <span dir='ltr'>`"content_url": f"{SAMPLE_VIDEO}/ForBiggerJoyrides.mp4"`</span> |<span dir='rtl'> • «آدرس ویدیوی اصلی». </span>|
| <span dir='ltr'>`"mid_roll_at": 10`</span> |<span dir='rtl'> • «ثانیه‌ی ۱۰، mid-roll». </span>|
| <span dir='ltr'>`def audio(request):`</span> |<span dir='rtl'> • «ویو صدا». </span>|
| <span dir='ltr'>`"content_url": f"{SAMPLE_AUDIO}/SoundHelix-Song-1.mp3"`</span> |<span dir='rtl'> • «آدرس آهنگ». </span>|
| <span dir='ltr'>`"mid_roll_at": 20`</span> |<span dir='rtl'> • «ثانیه‌ی ۲۰، mid-roll». </span>|
| <span dir='ltr'>`def app_simulator(request):`</span> |<span dir='rtl'> • «ویو اپ». </span>|
| <span dir='ltr'>`"is_premium": request.session.get("is_premium", False)`</span> |<span dir='rtl'> • «آیا پریمیوم؟». `session.get` = «بگیر یا پیش‌فرض». </span>|
| <span dir='ltr'>`@require_POST`</span> |<span dir='rtl'> • «فقط POST». </span>|
| <span dir='ltr'>`def api_subscribe_premium(request):`</span> |<span dir='rtl'> • «اشتراک پریمیوم». </span>|
| <span dir='ltr'>`request.session["is_premium"] = True`</span> |<span dir='rtl'> • «ذخیره در session». </span>|
| <span dir='ltr'>`return JsonResponse({"ok": True, "is_premium": True})`</span> |<span dir='rtl'> • «پاسخ JSON». </span>|
| <span dir='ltr'>`def api_cancel_premium(request):`</span> |<span dir='rtl'> • «لغو پریمیوم». </span>|
| <span dir='ltr'>`request.session.pop("is_premium", None)`</span> |<span dir='rtl'> • **«حذف از session»**. <span dir='ltr'>`pop`</span> = «حذف کن و مقدار رو برگردون». </span>|
| <span dir='ltr'>`def _media_url(ad):`</span> |<span dir='rtl'> • «آدرس مدیا». </span>|
| <span dir='ltr'>`if ad.media_file: return ad.media_file.url`</span> |<span dir='rtl'> • «اگه فایل آپلودی، `URL`ش». </span>|
| <span dir='ltr'>`if ad.image: return ad.image.url`</span> |<span dir='rtl'> • «اگه تصویر، `URL`ش». </span>|
| <span dir='ltr'>`return ad.media_url or ""`</span> |<span dir='rtl'> • «وگرنه `URL` خارجی». </span>|
| <span dir='ltr'>`def api_serve_ad(request, placement):`</span> |<span dir='rtl'> • «API نمایش تبلیغ». </span>|
| <span dir='ltr'>`if _rate_limited(request): return JsonResponse(...)`</span> |<span dir='rtl'> • «اگه محدود، 429». </span>|
| <span dir='ltr'>`ad_type = request.GET.get("ad_type") or None`</span> |<span dir='rtl'> • «نوع تبلیغ (اختیاری)». `GET` = «پارامترهای URL». </span>|
| <span dir='ltr'>`ad, impression = ad_selector.serve_ad(request, placement, ad_type)`</span> |<span dir='rtl'> • «نمایش». </span>|
| <span dir='ltr'>`if ad is None: return JsonResponse({"ok": True, "ad": None})`</span> |<span dir='rtl'> • «اگه تبلیغی نبود». </span>|
| <span dir='ltr'>`return JsonResponse({...})`</span> |<span dir='rtl'> • «پاسخ موفق با اطلاعات تبلیغ». </span>|
| <span dir='ltr'>`"media": _media_url(ad)`</span> |<span dir='rtl'> • «آدرس مدیا». </span>|
| <span dir='ltr'>`@require_POST`</span> |<span dir='rtl'> • «فقط POST». </span>|
| <span dir='ltr'>`def api_click_ad(request, impression_id):`</span> |<span dir='rtl'> • «API کلیک». </span>|
| <span dir='ltr'>`get_object_or_404(AdImpression, pk=impression_id)`</span> |<span dir='rtl'> • «بگیر یا 404». </span>|
| <span dir='ltr'>`AdImpression.objects.filter(...).update(...)`</span> |<span dir='rtl'> • «آپدیت اتمیک». </span>|
| <span dir='ltr'>`@require_POST`</span> |<span dir='rtl'> • «فقط POST». </span>|
| <span dir='ltr'>`def api_skip_ad(request, impression_id):`</span> |<span dir='rtl'> • «API رد». </span>|
| <span dir='ltr'>`AdImpression.objects.filter(pk=impression_id).update(skipped=True)`</span> |<span dir='rtl'> • «ست کن». </span>|
| <span dir='ltr'>`@require_POST`</span> |<span dir='rtl'> • «فقط POST». </span>|
| <span dir='ltr'>`def api_complete_ad(request, impression_id):`</span> |<span dir='rtl'> • «API تکمیل». </span>|
| <span dir='ltr'>`@staff_member_required`</span> |<span dir='rtl'> • «فقط staff». </span>|
| <span dir='ltr'>`def dashboard(request):`</span> |<span dir='rtl'> • «داشبورد». </span>|
| <span dir='ltr'>`total_impressions = AdImpression.objects.count()`</span> |<span dir='rtl'> • «تعداد کل». </span>|
| <span dir='ltr'>`total_clicks = AdImpression.objects.filter(clicked=True).count()`</span> |<span dir='rtl'> • «تعداد کلیک». </span>|
| <span dir='ltr'>`total_skips`, `total_completions`</span> |<span dir='rtl'> • «ردها، تکمیل‌ها». </span>|
| <span dir='ltr'>`total_revenue = AdImpression.objects.aggregate(t=Sum("cost"))["t"] or 0`</span> |<span dir='rtl'> • **«جمع کل درآمد»**. `aggregate` = «محاسبه‌ی سراسری». `Sum` = «جمع». <span dir='ltr'>`["t"]`</span> = «نتیجه». <span dir='ltr'>`or 0`</span> = «اگه `None` بود، ۰». </span>|
| <span dir='ltr'>`ctr = (total_clicks / total_impressions * 100) if total_impressions else 0`</span> |<span dir='rtl'> • **«CTR»** = «نرخ کلیک». <span dir='ltr'>`(کلیک / نمایش) * 100`</span>. </span>|
| <span dir='ltr'>`ads_stats = Ad.objects.annotate(...)`</span> |<span dir='rtl'> • «آمار هر تبلیغ». </span>|
| <span dir='ltr'>`impression_count=Count("impressions")`</span> |<span dir='rtl'> • «شمارش نمایش‌ها». <span dir='ltr'>`"impressions"`</span> = «`related_name` از `FK`». </span>|
| <span dir='ltr'>`click_count=Count("impressions", filter=Q(impressions__clicked=True))`</span> |<span dir='rtl'> • «شمارش کلیک‌ها». `impressions__clicked` = «از `FK` به `clicked`». </span>|
| <span dir='ltr'>`.order_by("-impression_count")`</span> |<span dir='rtl'> • «مرتب‌سازی». </span>|
| <span dir='ltr'>`today = timezone.localdate()`</span> |<span dir='rtl'> • «امروز». </span>|
| <span dir='ltr'>`days = [today - timedelta(days=i) for i in range(6, -1, -1)]`</span> |<span dir='rtl'> • **«لیست ۷ روز اخیر از قدیم به جدید»**. <span dir='ltr'>`range(6, -1, -1)`</span> = «۶، ۵، ۴، ۳، ۲، ۱، ۰». </span>|
| <span dir='ltr'>`labels, imp_series, click_series, rev_series = [], [], [], []`</span> |<span dir='rtl'> • «چهار لیست». </span>|
| <span dir='ltr'>`for d in days:`</span> |<span dir='rtl'> • «حلقه». </span>|
| <span dir='ltr'>`qs = AdImpression.objects.filter(created_at__date=d)`</span> |<span dir='rtl'> • «کوئری روز». </span>|
| <span dir='ltr'>`labels.append(d.strftime("%m/%d"))`</span> |<span dir='rtl'> • «برچسب تاریخ». </span>|
| <span dir='ltr'>`imp_series.append(qs.count())`</span> |<span dir='rtl'> • «شمارش». </span>|
| <span dir='ltr'>`click_series.append(qs.filter(clicked=True).count())`</span> |<span dir='rtl'> • «کلیک». </span>|
| <span dir='ltr'>`rev_series.append(float(qs.aggregate(t=Sum("cost"))["t"] or 0))`</span> |<span dir='rtl'> • «درآمد». </span>|
| <span dir='ltr'>`return render(request, "ads/dashboard.html", {...})`</span> |<span dir='rtl'> • «رندر با context». </span>|
| <span dir='ltr'>`"chart_labels": json.dumps(labels)` </span>|<span dir='rtl'> • **«تبدیل به JSON»**. <span dir='ltr'>`json.dumps`</span> = «به رشته‌ی JSON». </span>|
| <span dir='ltr'>`"chart_impressions": json.dumps(imp_series)` </span>| <span dir='rtl'>• «داده‌ی نمودار». </span>|

</div>

---

### 🔹 فایل ۱۶: `ads/urls.py`

**🎯 هدف فایل:** نقشه‌ی `URL`های اپ `ads`.

```python
from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("blog/", views.blog, name="blog"),
    path("video/", views.video, name="video"),
    path("audio/", views.audio, name="audio"),
    path("app/", views.app_simulator, name="app_simulator"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("api/ads/serve/<str:placement>/", views.api_serve_ad, name="api_serve_ad"),
    path("api/ads/click/<int:impression_id>/", views.api_click_ad, name="api_click_ad"),
    path("api/ads/skip/<int:impression_id>/", views.api_skip_ad, name="api_skip_ad"),
    path("api/ads/complete/<int:impression_id>/", views.api_complete_ad, name="api_complete_ad"),
    path("api/ads/premium/subscribe/", views.api_subscribe_premium, name="api_subscribe_premium"),
    path("api/ads/premium/cancel/", views.api_cancel_premium, name="api_cancel_premium"),
]
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from django.urls import path`</span> |<span dir='rtl'> • «تعریف مسیر». </span>|
| <span dir='ltr'>`from . import views`</span> |<span dir='rtl'> • «ویوها». </span>|
| <span dir='ltr'>`path("", views.home, name="home")`</span> |<span dir='rtl'> • «<span dir='ltr'>`/`</span> ← <span dir='ltr'>`home`</span>». </span>|
| <span dir='ltr'>`path("blog/", views.blog, name="blog")`</span> |<span dir='rtl'> • «<span dir='ltr'>`/blog/`</span> ← <span dir='ltr'>`blog`</span>». </span>|
| <span dir='ltr'>`path("video/", views.video, name="video")`</span> |<span dir='rtl'> • «<span dir='ltr'>`/video/`</span> ← <span dir='ltr'>`video`</span>». </span>|
| <span dir='ltr'>`path("audio/", views.audio, name="audio")`</span> |<span dir='rtl'> • «<span dir='ltr'>`/audio/`</span> ← <span dir='ltr'>`audio`</span>». </span>|
| <span dir='ltr'>`path("app/", views.app_simulator, name="app_simulator")`</span> |<span dir='rtl'> • «<span dir='ltr'>`/app/`</span> ← <span dir='ltr'>`app_simulator`</span>». </span>|
| <span dir='ltr'>`path("dashboard/", views.dashboard, name="dashboard")`</span> |<span dir='rtl'> • «<span dir='ltr'>`/dashboard/`</span> ← <span dir='ltr'>`dashboard`</span>». </span>|
| <span dir='ltr'>`path("api/ads/serve/<str:placement>/", ...)`</span> |<span dir='rtl'> • **«الگوی پویا»**. <span dir='ltr'>`<str:placement>`</span> = «قسمتی از `URL` که به ویو پاس داده می‌شه». </span>|
| <span dir='ltr'>`path("api/ads/click/<int:impression_id>/", ...)`</span> |<span dir='rtl'> • <span dir='ltr'>`<int:impression_id>`</span> = «عدد صحیح». </span>|
| <span dir='ltr'>`path("api/ads/premium/subscribe/", ...)`</span> |<span dir='rtl'> • «اشتراک». </span>|
| <span dir='ltr'>`path("api/ads/premium/cancel/", ...)`</span> |<span dir='rtl'> • «لغو». </span>|

</div>

---

### 🔹 فایل ۱۷: `ads/management/commands/seed_ads.py`

**🎯 هدف فایل:** پر کردن دیتابیس با ۱۲ تبلیغ واقعی برای تست.

```python
"""Seed real ad campaigns with distinct placements and real media URLs."""

from decimal import Decimal

from django.core.management.base import BaseCommand

from ads.models import Ad

GVT = "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample"
AUDIO = "https://www.soundhelix.com/examples/mp3"

ADS = [
    {
        "title": "Summer Sale Banner",
        "advertiser": "Acme Store",
        "ad_type": "banner",
        "placement": "home",
        "target_url": "https://example.com/summer",
        "media_url": "https://picsum.photos/seed/adsummer/1200/300",
        "cpm": Decimal("50.00"),
    },
    # ... ۱۱ تبلیغ دیگر
]


class Command(BaseCommand):
    help = "Seed real ad campaigns with distinct placements."

    def handle(self, *args, **options):
        created = updated = 0
        for item in ADS:
            defaults = {k: v for k, v in item.items() if k != "title"}
            defaults.setdefault("budget_total", Decimal("1000.0000"))
            defaults.setdefault("daily_cap", 1000)
            defaults.setdefault("total_cap", 100000)
            defaults.setdefault("frequency_cap", 5)
            defaults.setdefault("frequency_window_seconds", 3600)
            defaults.setdefault("duration_seconds", 0)
            defaults.setdefault("skip_after_seconds", 0)
            defaults["is_active"] = True

            obj, was_created = Ad.objects.update_or_create(
                title=item["title"], defaults=defaults
            )
            if was_created:
                created += 1
            else:
                updated += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded ads: {created} created, {updated} updated."
            )
        )
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`from decimal import Decimal`</span> |<span dir='rtl'> • «عدد اعشاری دقیق». </span>|
| <span dir='ltr'>`from django.core.management.base import BaseCommand`</span> |<span dir='rtl'> • **«کلاس پایه‌ی دستور»**. </span>|
| <span dir='ltr'>`from ads.models import Ad`</span> |<span dir='rtl'> • «مدل `Ad`». </span>|
| <span dir='ltr'>`GVT = "..."`</span> |<span dir='rtl'> • «آدرس پایه‌ی ویدیوهای Google». </span>|
| <span dir='ltr'>`AUDIO = "..."`</span> |<span dir='rtl'> • «آدرس پایه‌ی صداهای SoundHelix». </span>|
| <span dir='ltr'>`ADS = [...]`</span> |<span dir='rtl'> • «لیست ۱۲ تبلیغ». </span>|
| <span dir='ltr'>`"title": "Summer Sale Banner"`</span> |<span dir='rtl'> • «عنوان». </span>|
| <span dir='ltr'>`"ad_type": "banner"`</span> |<span dir='rtl'> • «نوع». </span>|
| <span dir='ltr'>`"placement": "home"`</span> |<span dir='rtl'> • «جایگاه». </span>|
| <span dir='ltr'>`"media_url": "..."`</span> |<span dir='rtl'> • «آدرس مدیا». </span>|
| <span dir='ltr'>`"cpm": Decimal("50.00")`</span> |<span dir='rtl'> • «CPM». </span>|
| <span dir='ltr'>`class Command(BaseCommand):`</span> |<span dir='rtl'> • **«کلاس دستور»**. </span>|
| <span dir='ltr'>`help = "..."`</span> |<span dir='rtl'> • «توضیح دستور». </span>|
| <span dir='ltr'>`def handle(self, *args, **options):`</span> |<span dir='rtl'> • **«متد اصلی»**. </span>|
| <span dir='ltr'>`created = updated = 0`</span> |<span dir='rtl'> • «دو شمارنده». </span>|
| <span dir='ltr'>`for item in ADS:`</span> |<span dir='rtl'> • «حلقه». </span>|
| <span dir='ltr'>`defaults = {k: v for k, v in item.items() if k != "title"}`</span> |<span dir='rtl'> • **«کپی دیکشنری بدون `title`»**. </span>|
| <span dir='ltr'>`defaults.setdefault("budget_total", ...)`</span> |<span dir='rtl'> • «اگه نبود، پیش‌فرض بذار». </span>|
| <span dir='ltr'>`Ad.objects.update_or_create(title=..., defaults=...)`</span> |<span dir='rtl'> • **«یا بساز یا آپدیت»**. `title` = «کلید». `defaults` = «مقادیر». </span>|
| <span dir='ltr'>`if was_created: created += 1 else: updated += 1`</span> |<span dir='rtl'> • «شمارش». </span>|
| <span dir='ltr'>`self.stdout.write(...)`</span> |<span dir='rtl'> • «چاپ». </span>|
| <span dir='ltr'>`self.style.SUCCESS(...)`</span> |<span dir='rtl'> • «رنگ سبز». </span>|

</div>

---

### 🔹 فایل ۱۸: `ads/templates/ads/base.html`

**🎯 هدف فایل:** قالب پایه. همه‌ی صفحات از این ارث می‌برن.

```html
{% load static %}
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>{% block title %}Ad Platform{% endblock %}</title>
    <link rel="stylesheet" href="{% static 'ads/ads.css' %}">
    {% csrf_token %}
</head>
<body>
<nav class="nav">
    <a href="/">Home</a>
    <a href="/blog/">Blog</a>
    <a href="/video/">Video</a>
    <a href="/audio/">Audio</a>
    <a href="/app/">App</a>
    <a href="/dashboard/" class="nav-right">Dashboard</a>
</nav>
<main class="container">
    {% block content %}{% endblock %}
</main>
<script src="{% static 'ads/ads.js' %}"></script>
{% block scripts %}{% endblock %}
</body>
</html>
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`{% load static %}`</span> |<span dir='rtl'> • **«بارگذاری `static`»**. تگ `static` رو فعال می‌کنه. </span>|
| <span dir='ltr'>`<!DOCTYPE html>`</span> |<span dir='rtl'> • «اعلام HTML5». </span>|
| <span dir='ltr'>`<html lang="en">`</span> |<span dir='rtl'> • «شروع HTML». <span dir='ltr'>`lang`</span> = «زبان». </span>|
| <span dir='ltr'>`<head>`</span> |<span dir='rtl'> • «سر صفحه». </span>|
| <span dir='ltr'>`<meta charset="UTF-8">`</span> |<span dir='rtl'> • «کدگذاری کاراکتر». </span>|
| <span dir='ltr'>`<title>{% block title %}Ad Platform{% endblock %}</title>`</span> |<span dir='rtl'> • **«عنوان صفحه»**. <span dir='ltr'>`{% block %}`</span> = «جای خالی برای override». </span>|
| <span dir='ltr'>`<link rel="stylesheet" href="{% static 'ads/ads.css' %}">`</span> |<span dir='rtl'> • **«CSS»**. <span dir='ltr'>`{% static %}`</span> = «آدرس فایل استاتیک». </span>|
| <span dir='ltr'>`{% csrf_token %}`</span> |<span dir='rtl'> • **«توکن CSRF»**. برای فرم‌ها. </span>|
| <span dir='ltr'>`<body>`</span> |<span dir='rtl'> • «بدن». </span>|
| <span dir='ltr'>`<nav class="nav">`</span> |<span dir='rtl'> • «نوار ناوبری». </span>|
| <span dir='ltr'>`<a href="/">Home</a>`</span> |<span dir='rtl'> • «لینک». </span>|
| <span dir='ltr'>`<main class="container">`</span> |<span dir='rtl'> • «محتوا». </span>|
| <span dir='ltr'>`{% block content %}{% endblock %}`</span> |<span dir='rtl'> • «جای محتوا». </span>|
| <span dir='ltr'>`<script src="{% static 'ads/ads.js' %}"></script>`</span> |<span dir='rtl'> • «JS». </span>|
| <span dir='ltr'>`{% block scripts %}{% endblock %}`</span> |<span dir='rtl'> • «جای اسکریپت». </span>|

</div>

---

### 🔹 فایل ۱۹: `ads/templates/ads/home.html`

**🎯 هدف فایل:** صفحه‌ی خانه با ۳ اسلات تبلیغ.

```html
{% extends "ads/base.html" %}
{% block title %}Home{% endblock %}
{% block content %}
<h1>Ad-Supported Landing Page</h1>
<p>Three real ad slots — top, middle, bottom. Each has its own placement.</p>

<div class="ad-slot ad-slot-top" id="slot-home-top"></div>

<section class="content-section">
    <h2>Our Features</h2>
    <p>Lorem ipsum dolor sit amet...</p>
</section>

<div class="ad-slot ad-slot-mid" id="slot-home-mid"></div>

<section class="content-section">
    <h2>Pricing</h2>
    <p>More content here...</p>
</section>

<div class="ad-slot ad-slot-bottom" id="slot-home-bottom"></div>
{% endblock %}
{% block scripts %}
<script>
    loadAdIntoSlot("home", "slot-home-top");
    loadAdIntoSlot("home_mid", "slot-home-mid");
    loadAdIntoSlot("home_bottom", "slot-home-bottom");
</script>
{% endblock %}
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`{% extends "ads/base.html" %}`</span> |<span dir='rtl'> • **«ارث‌بری»**. این قالب از `base.html` ارث می‌بره. </span>|
| <span dir='ltr'>`{% block title %}Home{% endblock %}`</span> |<span dir='rtl'> • «پر کردن بلوک `title`». </span>|
| <span dir='ltr'>`{% block content %}`</span> |<span dir='rtl'> • «شروع محتوا». </span>|
| <span dir='ltr'>`<div class="ad-slot ..." id="slot-home-top"></div>`</span> |<span dir='rtl'> • **«اسلات تبلیغ»**. `id` = «شناسه». </span>|
| <span dir='ltr'>`loadAdIntoSlot("home", "slot-home-top")`</span> |<span dir='rtl'> • **«صدا زدن تابع JS»**. تبلیغ برای <span dir='ltr'>`placement="home"`</span> در `slot-home-top`. </span>|
| <span dir='ltr'>`loadAdIntoSlot("home_mid", "slot-home-mid")`</span> |<span dir='rtl'> • «اسلات وسط». </span>|
| <span dir='ltr'>`loadAdIntoSlot("home_bottom", "slot-home-bottom")`</span> |<span dir='rtl'> • «اسلات پایین». </span>|

</div>

---

### 🔹 فایل ۲۰: `ads/templates/ads/blog.html`

**🎯 هدف فایل:** وبلاگ با ۴ اسلات تبلیغ.

```html
{% extends "ads/base.html" %}
{% block title %}Blog{% endblock %}
{% block content %}
<div class="blog-layout">
    <div class="blog-top-ad ad-slot" id="slot-blog-top"></div>

    <div class="blog-main">
        <article>
            <h1>How Ad Tech Actually Works</h1>
            <p>Ad platforms decide in under 50ms...</p>
            <p>Rate limiting and frequency capping...</p>
            <div class="blog-mid-ad ad-slot" id="slot-blog-native"></div>
            <h2>Frequency Capping</h2>
            <p>If you see the same ad 20 times...</p>
        </article>
    </div>

    <aside class="blog-sidebar">
        <div class="blog-sidebar-ad ad-slot" id="slot-blog-sidebar"></div>
    </aside>

    <div class="blog-footer-ad ad-slot" id="slot-blog-footer"></div>
</div>
{% endblock %}
{% block scripts %}
<script>
    loadAdIntoSlot("blog_top", "slot-blog-top");
    loadAdIntoSlot("blog", "slot-blog-native");
    loadAdIntoSlot("blog_sidebar", "slot-blog-sidebar");
    loadAdIntoSlot("blog_footer", "slot-blog-footer");
</script>
{% endblock %}
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`<div class="blog-layout">`</span> |<span dir='rtl'> • «چیدمان وبلاگ». `grid` سه‌ستونه. </span>|
| <span dir='ltr'>`<div class="blog-top-ad ad-slot" id="slot-blog-top">`</span> |<span dir='rtl'> • «اسلات بالا». </span>|
| <span dir='ltr'>`<div class="blog-main">`</span> |<span dir='rtl'> • «ستون اصلی». </span>|
| <span dir='ltr'>`<article>`</span> |<span dir='rtl'> • «مقاله». </span>|
| <span dir='ltr'>`<div class="blog-mid-ad ad-slot" id="slot-blog-native">`</span> |<span dir='rtl'> • «اسلات وسط». </span>|
| <span dir='ltr'>`<aside class="blog-sidebar">` </span>| <span dir='rtl'>• «کنار». </span>|
| <span dir='ltr'>`<div class="blog-footer-ad ad-slot" id="slot-blog-footer">`</span> |<span dir='rtl'> • «اسلات پایین». </span>|
| <span dir='ltr'>`loadAdIntoSlot("blog_top", ...)`</span> |<span dir='rtl'> • «placement `blog_top`». </span>|
| <span dir='ltr'>`loadAdIntoSlot("blog", ...)`</span> |<span dir='rtl'> • «placement `blog`». </span>|
| <span dir='ltr'>`loadAdIntoSlot("blog_sidebar", ...)`</span> |<span dir='rtl'> • «placement `blog_sidebar`». </span>|
| <span dir='ltr'>`loadAdIntoSlot("blog_footer", ...)`</span> |<span dir='rtl'> • «placement `blog_footer`». </span>|

</div>

---

### 🔹 فایل ۲۱: `ads/templates/ads/video.html`

**🎯 هدف فایل:** پلیر واقعی ویدیو با <span dir='ltr'>`pre-roll`</span> + <span dir='ltr'>`mid-roll`</span>.

```html
{% extends "ads/base.html" %}
{% block title %}Video{% endblock %}
{% block content %}
<h1>Real Video Player with Pre-roll and Mid-roll Ads</h1>
<p>Click Play → real pre-roll ad plays → then real video...</p>

<div class="video-container">
    <video id="main-video" controls preload="auto" playsinline src="{{ content_url }}"></video>

    <div class="ad-overlay" id="ad-overlay" style="display:none;">
        <video id="ad-video" playsinline></video>
        <div class="ad-info">
            <div class="ad-label">Advertisement</div>
            <div class="ad-title" id="ad-title"></div>
            <div class="ad-actions">
                <button id="ad-click" class="btn btn-primary">Visit Advertiser</button>
                <button id="ad-skip" class="btn btn-secondary" style="display:none;">Skip Ad</button>
            </div>
            <div class="ad-timer" id="ad-timer"></div>
        </div>
    </div>
</div>

<div id="video-error" style="color:#dc2626; margin-top:.5rem; display:none;"></div>
{% endblock %}
{% block scripts %}
<script>
    const mv = document.getElementById("main-video");
    mv.addEventListener("loadeddata", () => console.log("✅ Main video loaded, duration:", mv.duration));
    mv.addEventListener("error", (e) => {
        const el = document.getElementById("video-error");
        el.style.display = "block";
        el.textContent = "⚠️ Video failed to load. Open F12 Console for details.";
        console.error("Main video error:", mv.error, "src:", mv.src);
    });
    initVideoPlayer({{ mid_roll_at }});
</script>
{% endblock %}
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`<video id="main-video" controls preload="auto" playsinline src="{{ content_url }}">`</span> |<span dir='rtl'> • **«ویدیوی اصلی»**. `controls` = «دکمه‌های پخش». <span dir='ltr'>`preload="auto"`</span> = «از قبل لود کن». `playsinline` = «داخل صفحه». `src` = «آدرس». <span dir='ltr'>`{{ content_url }}`</span> = «از context». </span>|
| <span dir='ltr'>`<div class="ad-overlay" style="display:none;">`</span> |<span dir='rtl'> • **«اورلی تبلیغ»**. `display:none` = «در ابتدا مخفی». </span>|
| <span dir='ltr'>`<video id="ad-video" playsinline></video>`</span> |<span dir='rtl'> • «ویدیوی تبلیغ». `src` رو JS ست می‌کنه. </span>|
| <span dir='ltr'>`<div class="ad-label">Advertisement</div>`</span> |<span dir='rtl'> • «برچسب». </span>|
| <span dir='ltr'>`<div class="ad-title" id="ad-title"></div>`</span> |<span dir='rtl'> • «عنوان». </span>|
| <span dir='ltr'>`<button id="ad-click">`</span> |<span dir='rtl'> • «کلیک». </span>|
| <span dir='ltr'>`<button id="ad-skip" style="display:none;">`</span> |<span dir='rtl'> • «Skip، مخفی». </span>|
| <span dir='ltr'>`mv.addEventListener("loadeddata", ...)`</span> |<span dir='rtl'> • **«شنونده»**. `addEventListener` = «گوش بده». `loadeddata` = «وقتی لود شد». <span dir='ltr'>`() => ...`</span> = «تابع فلش». </span>|
| <span dir='ltr'>`mv.addEventListener("error", (e) => {...})`</span> |<span dir='rtl'> • «گوش بده به خطا». </span>|
| <span dir='ltr'>`el.style.display = "block"`</span> |<span dir='rtl'> • «نمایش بده». </span>|
| <span dir='ltr'>`initVideoPlayer({{ mid_roll_at }});`</span> |<span dir='rtl'> • **«صدا زدن JS»**. <span dir='ltr'>`{{ mid_roll_at }}`</span> = «از context». </span>|

</div>

---

### 🔹 فایل ۲۲: `ads/templates/ads/audio.html`

**🎯 هدف فایل:** پلیر صوتی واقعی با `mid-roll`.

```html
{% extends "ads/base.html" %}
{% block title %}Audio{% endblock %}
{% block content %}
<h1>Real Audio Player with Mid-roll Ad</h1>
<p>Play the podcast → real audio streams. At 20s a real audio ad interrupts.</p>

<div class="audio-container">
    <div class="audio-header">
        <h3>Podcast Episode #1</h3>
        <p>Sample audio content (SoundHelix)</p>
    </div>
    <audio id="main-audio" controls preload="auto">
        <source src="{{ content_url }}" type="audio/mpeg">
    </audio>

    <div class="ad-overlay" id="audio-ad-overlay" style="display:none;">
        <div class="ad-box">
            <div class="ad-label">Audio Ad</div>
            <div class="ad-title" id="audio-ad-title"></div>
            <div class="ad-advertiser" id="audio-ad-advertiser"></div>
            <audio id="audio-ad-element" controls style="width:100%;"></audio>
            <div class="ad-actions">
                <button id="audio-ad-click" class="btn btn-primary">Visit Advertiser</button>
            </div>
            <div class="ad-timer" id="audio-ad-timer"></div>
        </div>
    </div>
</div>
{% endblock %}
{% block scripts %}
<script>
    initAudioPlayer({{ mid_roll_at }});
</script>
{% endblock %}
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`<audio id="main-audio" controls preload="auto">`</span> |<span dir='rtl'> • **«آهنگ اصلی»**. </span>|
| <span dir='ltr'>`<source src="{{ content_url }}" type="audio/mpeg">`</span> |<span dir='rtl'> • **«منبع»**. `type` = «نوع». <span dir='ltr'>`audio/mpeg`</span> = «MP3». </span>|
| <span dir='ltr'>`<audio id="audio-ad-element">`</span> |<span dir='rtl'> • «آهنگ تبلیغ». </span>|
| <span dir='ltr'>`initAudioPlayer({{ mid_roll_at }})`</span> |<span dir='rtl'> • «شروع». </span>|

</div>

---

### 🔹 فایل ۲۳: `ads/templates/ads/app_simulator.html`

**🎯 هدف فایل:** اپ قفل. باز شدن با تبلیغ یا پریمیوم.

```html
{% extends "ads/base.html" %}
{% block title %}App Simulator{% endblock %}
{% block content %}
<h1>Mobile App Simulator — Locked Until Ad or Premium</h1>

<div class="phone-frame">
    <div class="phone-status">
        {% if is_premium %}
        <span class="premium-badge">Premium ✓</span>
        {% else %}
        <span class="free-badge">Free</span>
        {% endif %}
    </div>

    <div class="app-content {% if not is_premium %}blurred{% endif %}" id="app-content">
        <h2 id="screen-title">Home</h2>
        <div id="screen-body">
            <div class="app-item">Item 1</div>
            <div class="app-item">Item 2</div>
            <div class="app-item">Item 3</div>
        </div>
    </div>

    <nav class="app-nav">
        <button onclick="switchScreen('home')">Home</button>
        <button onclick="switchScreen('profile')">Profile</button>
        <button onclick="switchScreen('settings')">Settings</button>
    </nav>
</div>

{% if is_premium %}
<div class="controls">
    <button onclick="cancelPremium()" class="btn btn-secondary">Cancel Premium (test)</button>
</div>
{% endif %}

<div class="modal" id="lock-modal" style="display:{% if not is_premium %}flex{% else %}none{% endif %};">
    <div class="modal-box">
        <h2>App Locked</h2>
        <p>Watch a short ad to unlock for this session, or subscribe to Premium.</p>
        <button onclick="watchAdAndUnlock()" class="btn btn-primary">Watch Ad</button>
        <button onclick="subscribePremium()" class="btn btn-secondary">Subscribe Premium</button>
    </div>
</div>

<div class="modal" id="interstitial-overlay" style="display:none;">
    <div class="ad-box">
        <div class="ad-label">Advertisement</div>
        <div class="ad-title" id="interstitial-title"></div>
        <video id="interstitial-video" playsinline></video>
        <div class="ad-actions">
            <button id="interstitial-click" class="btn btn-primary">Visit</button>
            <button id="interstitial-skip" class="btn btn-secondary" style="display:none;">Skip</button>
        </div>
        <div class="ad-timer" id="interstitial-timer"></div>
    </div>
</div>
{% endblock %}
{% block scripts %}
<script>
    initAppPage({{ is_premium|yesno:"true,false" }});
</script>
{% endblock %}
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`{% if is_premium %}`</span> |<span dir='rtl'> • **«شرط»**. اگه پریمیوم. </span>|
| <span dir='ltr'>`{% else %}`</span> |<span dir='rtl'> • «وگرنه». </span>|
| <span dir='ltr'>`{% endif %}`</span> |<span dir='rtl'> • «پایان شرط». </span>|
| <span dir='ltr'>`<span class="premium-badge">Premium ✓</span>`</span> |<span dir='rtl'> • «بج پریمیوم». </span>|
| <span dir='ltr'>`class="app-content {% if not is_premium %}blurred{% endif %}"`</span> |<span dir='rtl'> • **«کلاس پویا»**. اگه پریمیوم نیست، `blurred`. </span>|
| <span dir='ltr'>`style="display:{% if not is_premium %}flex{% else %}none{% endif %};"`</span> |<span dir='rtl'> • «نمایش یا مخفی». </span>|
| <span dir='ltr'>`onclick="switchScreen('home')"`</span> |<span dir='rtl'> • «کلیک». </span>|
| <span dir='ltr'>`{{ is_premium\|yesno:"true,false" }}`</span> |<span dir='rtl'> • **«فیلتر `yesno`»**. <span dir='ltr'>`True`</span> ← <span dir='ltr'>`"true"`</span>. <span dir='ltr'>`False`</span> ← <span dir='ltr'>`"false"`</span>. </span>|

</div>

---

### 🔹 فایل ۲۴: `ads/templates/ads/dashboard.html`

**🎯 هدف فایل:** داشبورد با ۶ کارت + ۳ نمودار + جدول.

```html
{% extends "ads/base.html" %}
{% block title %}Ad Dashboard{% endblock %}
{% block content %}
<h1>Ad Platform Dashboard</h1>

<div class="stats-grid">
    <div class="stat-card"><div class="stat-label">Impressions</div><div class="stat-value">{{ total_impressions }}</div></div>
    <div class="stat-card"><div class="stat-label">Clicks</div><div class="stat-value">{{ total_clicks }}</div></div>
    <div class="stat-card"><div class="stat-label">CTR</div><div class="stat-value">{{ ctr }}%</div></div>
    <div class="stat-card"><div class="stat-label">Revenue</div><div class="stat-value">${{ total_revenue|floatformat:2 }}</div></div>
    <div class="stat-card"><div class="stat-label">Skips</div><div class="stat-value">{{ total_skips }}</div></div>
    <div class="stat-card"><div class="stat-label">Completions</div><div class="stat-value">{{ total_completions }}</div></div>
</div>

<div class="charts-grid">
    <div class="chart-card"><h3>Impressions (7 days)</h3><canvas id="chartImpressions"></canvas></div>
    <div class="chart-card"><h3>Clicks (7 days)</h3><canvas id="chartClicks"></canvas></div>
    <div class="chart-card"><h3>Revenue (7 days)</h3><canvas id="chartRevenue"></canvas></div>
</div>

<h2>Per-Ad Stats</h2>
<table class="data-table">
    <thead>
        <tr>
            <th>Ad</th><th>Type</th><th>Placement</th><th>Active</th>
            <th>Impressions</th><th>Clicks</th><th>Skips</th><th>Revenue</th>
            <th>Remaining Budget</th>
        </tr>
    </thead>
    <tbody>
        {% for ad in ads_stats %}
        <tr>
            <td>{{ ad.title }}</td>
            <td>{{ ad.get_ad_type_display }}</td>
            <td>{{ ad.get_placement_display }}</td>
            <td>{% if ad.is_active %}✅{% else %}⏸{% endif %}</td>
            <td>{{ ad.impression_count }}</td>
            <td>{{ ad.click_count }}</td>
            <td>{{ ad.skip_count }}</td>
            <td>${{ ad.revenue|default:"0"|floatformat:2 }}</td>
            <td>{% if ad.remaining_budget is None %}Unlimited{% else %}${{ ad.remaining_budget|floatformat:2 }}{% endif %}</td>
        </tr>
        {% empty %}
        <tr><td colspan="9">No ads yet. Run <code>python manage.py seed_ads</code>.</td></tr>
        {% endfor %}
    </tbody>
</table>
{% endblock %}
{% block scripts %}
<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
<script>
const labels = {{ chart_labels|safe }};
const mkChart = (id, label, data, color) => {
    new Chart(document.getElementById(id), {
        type: "line",
        data: { labels, datasets: [{ label, data, borderColor: color, fill: false, tension: 0.3 }] },
        options: { responsive: true, plugins: { legend: { display: false } } }
    });
};
mkChart("chartImpressions", "Impressions", {{ chart_impressions|safe }}, "#2563eb");
mkChart("chartClicks", "Clicks", {{ chart_clicks|safe }}, "#16a34a");
mkChart("chartRevenue", "Revenue $", {{ chart_revenue|safe }}, "#f59e0b");
</script>
{% endblock %}
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`<div class="stats-grid">`</span> |<span dir='rtl'> • «شبکه‌ی کارت‌ها». </span>|
| <span dir='ltr'>`<div class="stat-card">`</span> |<span dir='rtl'> • «کارت». </span>|
| <span dir='ltr'>`<div class="stat-label">Impressions</div>`</span> |<span dir='rtl'> • «برچسب». </span>|
| <span dir='ltr'>`<div class="stat-value">{{ total_impressions }}</div>`</span> |<span dir='rtl'> • «مقدار». <span dir='ltr'>`{{ ... }}`</span> = «متغیر». </span>|
| <span dir='ltr'>`{{ total_revenue\|floatformat:2 }}`</span> |<span dir='rtl'> • **«فیلتر»**. <span dir='ltr'>`floatformat:2`</span> = «۲ رقم اعشار». </span>|
| <span dir='ltr'>`<canvas id="chartImpressions"></canvas>`</span> |<span dir='rtl'> • «بوم». `Chart.js` توش می‌کشه. </span>|
| <span dir='ltr'>`<thead>`</span> |<span dir='rtl'> • «سر جدول». </span>|
| <span dir='ltr'>`<tbody>`</span> |<span dir='rtl'> • «بدن جدول». </span>|
| <span dir='ltr'>`{% for ad in ads_stats %}`</span> |<span dir='rtl'> • **«حلقه»**. </span>|
| <span dir='ltr'>`{% empty %}`</span> |<span dir='rtl'> • **«اگه خالی بود»**. </span>|
| <span dir='ltr'>`<tr>`</span> |<span dir='rtl'> • «ردیف». </span>|
| <span dir='ltr'>`<td>`</span> |<span dir='rtl'> • «سلول». </span>|
| <span dir='ltr'>`{{ ad.get_ad_type_display }}`</span> |<span dir='rtl'> • **«متد نمایش»**. `Django` خودش برای هر `choice` یه متد `get_<field>_display` می‌سازه. </span>|
| <span dir='ltr'>`{% if ad.is_active %}✅{% else %}⏸{% endif %}`</span> |<span dir='rtl'> • «شرط». </span>|
| <span dir='ltr'>`{{ ad.revenue\|default:"0"\|floatformat:2 }}`</span> |<span dir='rtl'> • «فیلتر زنجیره‌ای». `default` = «اگه خالی، این». `floatformat` = «اعشار». </span>|
| <span dir='ltr'>`{{ ad.remaining_budget is None }}`</span> |<span dir='rtl'> • «آیا `None` است؟». </span>|
| <span dir='ltr'>`{{ chart_labels\|safe }}`</span> |<span dir='rtl'> • **«فیلتر `safe`»**. بدون escape. برای JSON لازمه. </span>|
| <span dir='ltr'>`const mkChart = (id, label, data, color) => {...}`</span> |<span dir='rtl'> • **«تابع فلش»**. <span dir='ltr'>`=>`</span> = «تابع». </span>|
| <span dir='ltr'>`new Chart(document.getElementById(id), {...})`</span> |<span dir='rtl'> • «ساخت نمودار». <span dir='ltr'>`type: "line"`</span> = «نمودار خطی». </span>|
| <span dir='ltr'>`datasets: [{ label, data, ... }]`</span> |<span dir='rtl'> • «داده‌ها». </span>|
| <span dir='ltr'>`borderColor: color`</span> |<span dir='rtl'> • «رنگ خط». </span>|
| <span dir='ltr'>`fill: false`</span> |<span dir='rtl'> • «پر نشه». </span>|
| <span dir='ltr'>`tension: 0.3`</span> |<span dir='rtl'> • «انحنای خط». </span>|
| <span dir='ltr'>`mkChart("chartImpressions", ...)`</span> |<span dir='rtl'> • «صدازدن». </span>|
| <span dir='ltr'>`#2563eb`</span> |<span dir='rtl'> • «رنگ آبی». </span>|

</div>

---

### 🔹 فایل ۲۵: `ads/templates/registration/login.html`

**🎯 هدف فایل:** فرم لاگین.

```html
{% load static %}
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Login</title>
    <link rel="stylesheet" href="{% static 'ads/ads.css' %}">
</head>
<body class="login-body">
<div class="login-card">
    <h1>Sign in</h1>
    <form method="post">
        {% csrf_token %}
        {{ form.as_p }}
        <button type="submit" class="btn btn-primary">Sign in</button>
    </form>
</div>
</body>
</html>
```

<div align='center' dir='rtl'>

| خط | تشریح |
|-----|-------|
| <span dir='ltr'>`{% load static %}`</span> |<span dir='rtl'> • «بارگذاری `static`». </span>|
| <span dir='ltr'>`<body class="login-body">`</span> |<span dir='rtl'> • «بدن با کلاس». </span>|
| <span dir='ltr'>`<form method="post">`</span> |<span dir='rtl'> • **«فرم POST»**. </span>|
| <span dir='ltr'>`{% csrf_token %}`</span> |<span dir='rtl'> • **«توکن CSRF»**. امنیت. </span>|
| <span dir='ltr'>`{{ form.as_p }}`</span> |<span dir='rtl'> • **«نمایش فرم»**. `as_p` = «به‌صورت پاراگراف». </span>|
| <span dir='ltr'>`<button type="submit">`</span> |<span dir='rtl'> • «دکمه‌ی ارسال». </span>|

</div>

---

### 🔹 فایل ۲۶: `ads/static/ads/ads.css`

**🎯 هدف فایل:** استایل‌های `UI`. بخش‌ها:

```css
* { box-sizing: border-box; margin: 0; padding: 0; }   /* ① پایه */
body { font-family: system-ui, -apple-system, sans-serif; background: #f8fafc; color: #0f172a; }

/* ② ناوبری */
.nav { display: flex; gap: 1rem; padding: 1rem 2rem; background: #1e293b; color: #fff; }
.nav a { color: #cbd5e1; text-decoration: none; padding: 0.4rem 0.8rem; border-radius: 6px; }
.nav a:hover { background: #334155; color: #fff; }
.nav-right { margin-left: auto; }

/* ③ اسلات تبلیغ */
.ad-slot { min-height: 120px; border: 2px dashed #cbd5e1; border-radius: 8px; ... }
.ad-card { display: flex; gap: 1rem; padding: 1rem; background: #fff; ... }
.ad-card img { max-width: 160px; border-radius: 6px; }
.ad-card-title { font-weight: 600; font-size: 1.1rem; }
.ad-card-cta { padding: .4rem .8rem; background: #2563eb; color: #fff; ... }

/* ④ پلیر */
.video-container { position: relative; background: #000; border-radius: 12px; overflow: hidden; }
.video-container #main-video { width: 100%; display: block; }
.ad-overlay { position: absolute; inset: 0; background: rgba(0,0,0,.95); ... }
.ad-overlay #ad-video { width: 100%; max-height: 70%; border-radius: 8px; }

/* ⑤ صدا */
.audio-container { background: #fff; padding: 2rem; border-radius: 12px; ... }
.audio-container audio { width: 100%; }

/* ⑥ اپ */
.phone-frame { width: 360px; background: #0f172a; border-radius: 24px; ... }
.phone-status { padding: .5rem 1rem; text-align: center; background: #1e293b; color: #fff; }
.premium-badge { background: #f59e0b; color: #0f172a; ... }
.free-badge { background: #475569; color: #fff; ... }
.app-content { flex: 1; padding: 1.5rem; color: #f1f5f9; }
.app-content.blurred { filter: blur(8px); pointer-events: none; }
.app-item { padding: 1rem; background: #1e293b; border-radius: 8px; margin-bottom: .5rem; }
.app-nav { display: grid; grid-template-columns: repeat(3, 1fr); background: #1e293b; }

/* ⑦ مودال */
.modal { position: fixed; inset: 0; background: rgba(0,0,0,.75); display: flex; ... }
.modal-box { background: #fff; padding: 2rem; border-radius: 12px; ... }

/* ⑧ داشبورد */
.stats-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); gap: 1rem; }
.stat-card { background: #fff; padding: 1rem; border-radius: 8px; }
.stat-label { font-size: .8rem; color: #64748b; text-transform: uppercase; }
.stat-value { font-size: 1.6rem; font-weight: 700; }
.charts-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); }
.chart-card { background: #fff; padding: 1rem; border-radius: 8px; }
.data-table { width: 100%; border-collapse: collapse; }
.data-table th, .data-table td { padding: .75rem; text-align: left; border-bottom: 1px solid #e2e8f0; }
.data-table th { background: #f1f5f9; font-weight: 600; }

/* ⑨ لاگین */
.login-body { display: flex; align-items: center; justify-content: center; min-height: 100vh; background: #0f172a; }
.login-card { background: #fff; padding: 2rem; border-radius: 12px; width: 340px; }

/* ⑩ چیدمان وبلاگ */
.blog-layout { display: grid; grid-template-columns: 1fr 280px; ... }
.blog-top-ad { grid-area: top; }
.blog-main { grid-area: main; background: #fff; padding: 1.5rem; border-radius: 8px; }
.blog-sidebar { grid-area: sidebar; display: flex; flex-direction: column; gap: 1rem; }
```

<div align='center' dir='rtl'>

| بخش | تشریح |
|-----|-------|
| <span dir='ltr'>`* { box-sizing: border-box; margin: 0; padding: 0; }`</span> |<span dir='rtl'> • **«`*`»** = «همه‌ی عناصر». `margin: 0; padding: 0` = «حذف فاصله‌های پیش‌فرض». </span>|
| <span dir='ltr'>`display: flex`</span> |<span dir='rtl'> • **«چیدمان انعطاف‌پذیر»**. </span>|
| <span dir='ltr'>`gap: 1rem`</span> |<span dir='rtl'> • «فاصله بین فرزندان». </span>|
| <span dir='ltr'>`background: #1e293b`</span> |<span dir='rtl'> • «رنگ پس‌زمینه». </span>|
| <span dir='ltr'>`text-decoration: none`</span> |<span dir='rtl'> • «حذف زیرخط لینک». </span>|
| <span dir='ltr'>`border-radius: 6px`</span> |<span dir='rtl'> • «گوشه‌ی گرد». </span>|
| <span dir='ltr'>`:hover`</span> |<span dir='rtl'> • **«شبه‌کلاس»**. وقتی موس روش. </span>|
| <span dir='ltr'>`margin-left: auto`</span> |<span dir='rtl'> • «چپ‌چین». </span>|
| <span dir='ltr'>`min-height: 120px`</span> |<span dir='rtl'> • «حداقل ارتفاع». </span>|
| <span dir='ltr'>`border: 2px dashed #cbd5e1`</span> |<span dir='rtl'> • «خط‌چین». </span>|
| <span dir='ltr'>`position: relative`</span> |<span dir='rtl'> • «مرجع». برای `absolute` فرزندان. </span>|
| <span dir='ltr'>`position: absolute; inset: 0`</span> |<span dir='rtl'> • «از چهار طرف ۰». </span>|
| <span dir='ltr'>`filter: blur(8px)`</span> |<span dir='rtl'> • «تاری». </span>|
| <span dir='ltr'>`pointer-events: none`</span> |<span dir='rtl'> • «کلیک نکن». </span>|
| <span dir='ltr'>`grid-template-columns: repeat(3, 1fr)`</span> |<span dir='rtl'> • «۳ ستون مساوی». </span>|
| <span dir='ltr'>`grid-template-columns: repeat(auto-fit, minmax(160px, 1fr))`</span> |<span dir='rtl'> • **«ریسپانسیو»**. هر چقدر جا بود. </span>|
| <span dir='ltr'>`border-collapse: collapse`</span> |<span dir='rtl'> • «حذف فاصله بین سلول‌ها». </span>|
| <span dir='ltr'>`text-transform: uppercase`</span> |<span dir='rtl'> • «حروف بزرگ». </span>|
| <span dir='ltr'>`grid-area: top`</span> |<span dir='rtl'> • «نام ناحیه». </span>|

</div>

---

### 🔹 فایل ۲۷: `ads/static/ads/ads.js`

**🎯 هدف فایل:** منطق سمت کاربر.

```javascript
// ① Utility
function getCookie(name) {
    const value = `; ${document.cookie}`;
    const parts = value.split(`; ${name}=`);
    if (parts.length === 2) return decodeURIComponent(parts.pop().split(";").shift());
    return null;
}

async function postJSON(url) {
    const res = await fetch(url, {
        method: "POST",
        headers: { "X-CSRFToken": getCookie("csrftoken") },
    });
    return res.json();
}

async function fetchAd(placement, adType) {
    let url = `/api/ads/serve/${placement}/`;
    if (adType) url += `?ad_type=${encodeURIComponent(adType)}`;
    const res = await fetch(url);
    if (res.status === 429) return { error: "rate_limited" };
    return res.json();
}

async function trackClick(impressionId) {
    try { await postJSON(`/api/ads/click/${impressionId}/`); } catch (e) {}
}

// ② Slot loader
async function loadAdIntoSlot(placement, slotId) {
    const slot = document.getElementById(slotId);
    if (!slot) return;

    const data = await fetchAd(placement);
    if (data.error) {
        slot.innerHTML = `<div class="ad-placeholder">⚠️ Rate limited</div>`;
        return;
    }
    if (!data.ad) {
        slot.innerHTML = `<div class="ad-placeholder">No ad available</div>`;
        return;
    }
    const ad = data.ad;
    slot.innerHTML = `
        <div class="ad-card">
            ${ad.media ? `<img src="${ad.media}" alt="${ad.title}" onerror="this.style.display='none'">` : ""}
            <div class="ad-card-body">
                <div class="ad-card-title">${ad.title}</div>
                <div class="ad-card-advertiser">by ${ad.advertiser}</div>
                <a href="${ad.target_url}" class="ad-card-cta"
                   onclick="trackClick(${data.impression_id})"
                   target="_blank">Learn more</a>
            </div>
        </div>
    `;
}

// ③ Video
const videoState = {
    preRollDone: false,
    midRollShown: false,
    adPlaying: false,
    handlingPlay: false,
    handlingMidRoll: false,
    midRollAt: 10,
};

function initVideoPlayer(midRollAt) {
    videoState.preRollDone = false;
    videoState.midRollShown = false;
    videoState.midRollAt = midRollAt;

    const mainVideo = document.getElementById("main-video");

    mainVideo.addEventListener("play", async function () {
        if (videoState.handlingPlay || videoState.adPlaying) return;
        if (videoState.preRollDone) return;

        videoState.handlingPlay = true;
        mainVideo.pause();

        await playVideoAdOverlay("pre_roll");

        videoState.preRollDone = true;
        videoState.handlingPlay = false;
        try { await mainVideo.play(); } catch (e) {}
    });

    mainVideo.addEventListener("timeupdate", async function () {
        if (videoState.handlingMidRoll || videoState.adPlaying) return;
        if (videoState.midRollShown) return;
        if (mainVideo.currentTime < videoState.midRollAt) return;

        videoState.handlingMidRoll = true;
        mainVideo.pause();

        await playVideoAdOverlay("mid_roll");

        videoState.midRollShown = true;
        videoState.handlingMidRoll = false;
        try { await mainVideo.play(); } catch (e) {}
    });
}

async function playVideoAdOverlay(adType) {
    videoState.adPlaying = true;

    const data = await fetchAd("video", adType);
    if (data.error || !data.ad || !data.ad.media) {
        videoState.adPlaying = false;
        return;
    }

    const ad = data.ad;
    const overlay = document.getElementById("ad-overlay");
    const adVideo = document.getElementById("ad-video");
    const titleEl = document.getElementById("ad-title");
    const skipBtn = document.getElementById("ad-skip");
    const clickBtn = document.getElementById("ad-click");
    const timerEl = document.getElementById("ad-timer");

    titleEl.textContent = `${ad.title} — ${ad.advertiser}`;
    adVideo.src = ad.media;
    overlay.style.display = "flex";
    skipBtn.style.display = "none";
    timerEl.textContent = "";

    clickBtn.onclick = () => {
        trackClick(data.impression_id);
        window.open(ad.target_url, "_blank");
    };

    return new Promise((resolve) => {
        let elapsed = 0;
        let skipped = false;
        let ended = false;
        const skipAfter = ad.skip_after_seconds || 5;
        const duration = ad.duration_seconds || 15;

        const tick = setInterval(() => {
            elapsed++;
            const remaining = Math.max(0, duration - elapsed);
            timerEl.textContent = `Ad ends in ${remaining}s`;
            if (skipAfter > 0 && elapsed >= skipAfter) {
                skipBtn.style.display = "inline-block";
            }
            if (elapsed >= duration + 3) {
                if (!ended && !skipped) postJSON(`/api/ads/complete/${data.impression_id}/`);
                finish();
            }
        }, 1000);

        skipBtn.onclick = async () => {
            skipped = true;
            await postJSON(`/api/ads/skip/${data.impression_id}/`);
            finish();
        };

        adVideo.onended = async () => {
            ended = true;
            await postJSON(`/api/ads/complete/${data.impression_id}/`);
            finish();
        };

        function finish() {
            clearInterval(tick);
            try { adVideo.pause(); } catch (e) {}
            adVideo.src = "";
            overlay.style.display = "none";
            videoState.adPlaying = false;
            resolve();
        }

        adVideo.play().catch((e) => console.warn("ad video play failed:", e));
    });
}

// ④ Audio
const audioState = {
    midRollShown: false,
    adPlaying: false,
    handlingMidRoll: false,
    midRollAt: 20,
};

function initAudioPlayer(midRollAt) {
    audioState.midRollShown = false;
    audioState.adPlaying = false;
    audioState.midRollAt = midRollAt;

    const mainAudio = document.getElementById("main-audio");

    mainAudio.addEventListener("timeupdate", async function () {
        if (audioState.handlingMidRoll || audioState.adPlaying) return;
        if (audioState.midRollShown) return;
        if (mainAudio.currentTime < audioState.midRollAt) return;

        audioState.handlingMidRoll = true;

        mainAudio.pause();
        mainAudio.muted = true;

        await playAudioAdOverlay();

        audioState.midRollShown = true;
        audioState.handlingMidRoll = false;

        mainAudio.muted = false;
        try { await mainAudio.play(); } catch (e) {}
    });
}

async function playAudioAdOverlay() {
    audioState.adPlaying = true;

    const data = await fetchAd("audio");
    if (data.error || !data.ad || !data.ad.media) {
        audioState.adPlaying = false;
        return;
    }

    const ad = data.ad;
    const overlay = document.getElementById("audio-ad-overlay");
    const titleEl = document.getElementById("audio-ad-title");
    const advEl = document.getElementById("audio-ad-advertiser");
    const audioEl = document.getElementById("audio-ad-element");
    const clickBtn = document.getElementById("audio-ad-click");
    const timerEl = document.getElementById("audio-ad-timer");

    titleEl.textContent = ad.title;
    advEl.textContent = "by " + ad.advertiser;
    audioEl.src = ad.media;
    audioEl.muted = false;
    audioEl.load();
    overlay.style.display = "flex";
    timerEl.textContent = "";

    clickBtn.onclick = () => {
        trackClick(data.impression_id);
        window.open(ad.target_url, "_blank");
    };

    return new Promise((resolve) => {
        let elapsed = 0;
        let ended = false;
        const duration = ad.duration_seconds || 20;

        const tick = setInterval(() => {
            elapsed++;
            const remaining = Math.max(0, duration - elapsed);
            timerEl.textContent = `Audio ad ends in ${remaining}s`;
            if (elapsed >= duration + 5) {
                if (!ended) postJSON(`/api/ads/complete/${data.impression_id}/`);
                finish();
            }
        }, 1000);

        audioEl.onended = async () => {
            ended = true;
            await postJSON(`/api/ads/complete/${data.impression_id}/`);
            finish();
        };

        function finish() {
            clearInterval(tick);
            try { audioEl.pause(); } catch (e) {}
            audioEl.src = "";
            overlay.style.display = "none";
            audioState.adPlaying = false;
            resolve();
        }

        audioEl.play().catch((e) => console.warn("audio ad play failed:", e));
    });
}

// ⑤ App
const SCREENS = {
    home: { title: "Home", items: ["Item 1", "Item 2", "Item 3"] },
    profile: { title: "Profile", items: ["Account", "Billing", "Sign out"] },
    settings: { title: "Settings", items: ["Notifications", "Theme", "Language"] },
};

function initAppPage(isPremium) {
    window._isPremium = isPremium;
}

function switchScreen(name) {
    const screen = SCREENS[name];
    if (!screen) return;
    document.getElementById("screen-title").textContent = screen.title;
    document.getElementById("screen-body").innerHTML = screen.items
        .map((i) => `<div class="app-item">${i}</div>`)
        .join("");
}

async function subscribePremium() {
    await postJSON("/api/ads/premium/subscribe/");
    window.location.reload();
}

async function cancelPremium() {
    await postJSON("/api/ads/premium/cancel/");
    window.location.reload();
}

async function watchAdAndUnlock() {
    document.getElementById("lock-modal").style.display = "none";
    await playInterstitialAd();
    document.getElementById("app-content").classList.remove("blurred");
}

async function playInterstitialAd() {
    const data = await fetchAd("app");
    if (data.error || !data.ad || !data.ad.media) return;

    const ad = data.ad;
    const overlay = document.getElementById("interstitial-overlay");
    const titleEl = document.getElementById("interstitial-title");
    const adVideo = document.getElementById("interstitial-video");
    const skipBtn = document.getElementById("interstitial-skip");
    const clickBtn = document.getElementById("interstitial-click");
    const timerEl = document.getElementById("interstitial-timer");

    titleEl.textContent = `${ad.title} — ${ad.advertiser}`;
    adVideo.src = ad.media;
    overlay.style.display = "flex";
    skipBtn.style.display = "none";
    timerEl.textContent = "";

    clickBtn.onclick = () => {
        trackClick(data.impression_id);
        window.open(ad.target_url, "_blank");
    };

    return new Promise((resolve) => {
        let elapsed = 0;
        let skipped = false;
        let ended = false;
        const skipAfter = ad.skip_after_seconds || 5;
        const duration = ad.duration_seconds || 10;

        const tick = setInterval(() => {
            elapsed++;
            const remaining = Math.max(0, duration - elapsed);
            timerEl.textContent = `Ad ends in ${remaining}s`;
            if (skipAfter > 0 && elapsed >= skipAfter) {
                skipBtn.style.display = "inline-block";
            }
            if (elapsed >= duration + 3) {
                if (!ended && !skipped) postJSON(`/api/ads/complete/${data.impression_id}/`);
                finish();
            }
        }, 1000);

        skipBtn.onclick = async () => {
            skipped = true;
            await postJSON(`/api/ads/skip/${data.impression_id}/`);
            finish();
        };

        adVideo.onended = async () => {
            ended = true;
            await postJSON(`/api/ads/complete/${data.impression_id}/`);
            finish();
        };

        function finish() {
            clearInterval(tick);
            try { adVideo.pause(); } catch (e) {}
            adVideo.src = "";
            overlay.style.display = "none";
            resolve();
        }

        adVideo.play().catch((e) => console.warn("interstitial play failed:", e));
    });
}
```

<div align='center' dir='rtl'>

| بخش | تشریح |
|-----|-------|
| <span dir='ltr'>`function getCookie(name)`</span> |<span dir='rtl'> • **«گرفتن کوکی»**. `document.cookie` = «رشته‌ی کوکی‌ها». `split` = «تقسیم». `decodeURIComponent` = «رمزگشایی». </span>|
| <span dir='ltr'>`async function postJSON(url)`</span> |<span dir='rtl'> • **«<span dir='ltr'>`async`</span>»** = «ناهمگام». <span dir='ltr'>`await`</span> = «صبر کن». <span dir='ltr'>`fetch`</span> = «درخواست». <span dir='ltr'>`method: "POST"`</span>. <span dir='ltr'>`headers: {"X-CSRFToken": ...}`</span> = «هدر CSRF». <span dir='ltr'>`return res.json()`</span> = «پاسخ JSON». </span>|
| <span dir='ltr'>`async function fetchAd(placement, adType)`</span> |<span dir='rtl'> • «گرفتن تبلیغ». `encodeURIComponent` = «رمزگذاری URL». <span dir='ltr'>`res.status === 429`</span> = «محدود». </span>|
| <span dir='ltr'>`async function trackClick(impressionId)`</span> |<span dir='rtl'> • «ثبت کلیک». `try/catch` = «امتحان/گرفتن خطا». </span>|
| <span dir='ltr'>`async function loadAdIntoSlot(placement, slotId)`</span> |<span dir='rtl'> • «بارگذاری در اسلات». `getElementById` = «گرفتن عنصر». `innerHTML` = «تنظیم HTML». </span>|
| <span dir='ltr'>`if (data.error)`</span> |<span dir='rtl'> • «اگه خطا». </span>|
| <span dir='ltr'>`if (!data.ad)`</span> |<span dir='rtl'> • «اگه تبلیغ نبود». </span>|
| <span dir='ltr'>`${ad.media ? ``<img src="...">`` : ""}`</span> |<span dir='rtl'> • **«عبارت سه‌تایی»**. «اگه مدیا بود، `img`». </span>|
| <span dir='ltr'>`onerror="this.style.display='none'"`</span> |<span dir='rtl'> • «اگه خطا، مخفی». </span>|
| <span dir='ltr'>`const videoState = {...}`</span> |<span dir='rtl'> • «وضعیت». `false` = «انجام نشده». </span>|
| <span dir='ltr'>`function initVideoPlayer(midRollAt)`</span> |<span dir='rtl'> • «راه‌اندازی پلیر». </span>|
| <span dir='ltr'>`mainVideo.addEventListener("play", ...)`</span> |<span dir='rtl'> • **«`play` event»**. وقتی کاربر Play زد. </span>|
| <span dir='ltr'>`if (videoState.handlingPlay \|\| videoState.adPlaying) return;`</span> |<span dir='rtl'> • «اگه در حال پردازشیم، برگرد». </span>|
| <span dir='ltr'>`if (videoState.preRollDone) return;`</span> |<span dir='rtl'> • «اگه pre-roll انجام شده، برگرد». </span>|
| <span dir='ltr'>`videoState.handlingPlay = true;`</span> |<span dir='rtl'> • «پرچم». </span>|
| <span dir='ltr'>`mainVideo.pause();`</span> |<span dir='rtl'> • «pause». </span>|
| <span dir='ltr'>`await playVideoAdOverlay("pre_roll");`</span> |<span dir='rtl'> • «نمایش تبلیغ». </span>|
| <span dir='ltr'>`videoState.preRollDone = true;`</span> |<span dir='rtl'> • «پرچم». </span>|
| <span dir='ltr'>`try { await mainVideo.play(); } catch (e) {}`</span> |<span dir='rtl'> • «ادامه‌ی ویدیو». </span>|
| <span dir='ltr'>`mainVideo.addEventListener("timeupdate", ...)`</span> |<span dir='rtl'> • **«`timeupdate` event»**. هر چند میلی‌ثانیه. </span>|
| <span dir='ltr'>`if (mainVideo.currentTime <span videoState.midRollAt) return;`</span> |<span dir='rtl'> • «اگه هنوز نرسیده، برگرد». </span>|
| <span dir='ltr'>`async function playVideoAdOverlay(adType)`</span> |<span dir='rtl'> • «نمایش تبلیغ». </span>|
| <span dir='ltr'>`titleEl.textContent = ...`</span> |<span dir='rtl'> • «متن». </span>|
| <span dir='ltr'>`adVideo.src = ad.media;`</span> |<span dir='rtl'> • «ست کردن `src`». </span>|
| <span dir='ltr'>`overlay.style.display = "flex";`</span> |<span dir='rtl'> • «نمایش». </span>|
| <span dir='ltr'>`clickBtn.onclick = () => {...}`</span> |<span dir='rtl'> • «کلیک». <span dir='ltr'>`window.open(ad.target_url, "_blank")`</span> = «باز کردن در تب جدید». </span>|
| <span dir='ltr'>`return new Promise((resolve) => {...})`</span> |<span dir='rtl'> • **«Promise»**. <span dir='ltr'>`resolve`</span> = «تمام شد». `reject` = «خطا». </span>|
| <span dir='ltr'>`let elapsed = 0;`</span> |<span dir='rtl'> • «شمارنده». </span>|
| <span dir='ltr'>`const skipAfter = ad.skip_after_seconds \|\| 5;`</span> |<span dir='rtl'> • «اگه ۰ بود، پیش‌فرض ۵». </span>|
| <span dir='ltr'>`const tick = setInterval(() => {...}, 1000);`</span> |<span dir='rtl'> • **«`setInterval`»**. هر ۱ ثانیه. </span>|
| <span dir='ltr'>`elapsed++;`</span> |<span dir='rtl'> • «یک ثانیه گذشت». </span>|
| <span dir='ltr'>`const remaining = Math.max(0, duration - elapsed);`</span> |<span dir='rtl'> • «چند مونده». </span>|
| <span dir='ltr'>`if (skipAfter > 0 && elapsed >= skipAfter)`</span> |<span dir='rtl'> • «Skip رو نشون بده». </span>|
| <span dir='ltr'>`if (elapsed >= duration + 3)`</span> |<span dir='rtl'> • «۳ ثانیه اضافه» تا مطمئن باشیم. </span>|
| <span dir='ltr'>`skipBtn.onclick = async () => {...}`</span> |<span dir='rtl'> • «کلیک Skip». <span dir='ltr'>`skipped = true;`</span> «پرچم». <span dir='ltr'>`postJSON(.../skip/...)`</span>. <span dir='ltr'>`finish()`</span>. </span>|
| <span dir='ltr'>`adVideo.onended = async () => {...}`</span> |<span dir='rtl'> • «پایان ویدیو». <span dir='ltr'>`ended = true`</span>. <span dir='ltr'>`postJSON(.../complete/...)`</span>. <span dir='ltr'>`finish()`</span>. </span>|
| <span dir='ltr'>`function finish() { clearInterval(tick); ... }`</span> |<span dir='rtl'> • «پایان». `clearInterval` = «توقف. <span dir='ltr'>`resolve()`</span> = «تمام». </span>|
| <span dir='ltr'>`adVideo.play().catch(...)`</span> |<span dir='rtl'> • **«<span dir='ltr'>`play()`</span> برمی‌گردونه Promise»**. <span dir='ltr'>`catch`</span> = «اگه fail شد». **نکته:** <span dir='ltr'>`finish()`</span> رو صدا نمی‌زنیم چون تایمر کار می‌کنه. </span>|
| <span dir='ltr'>`const audioState = {...}`</span> |<span dir='rtl'> • «وضعیت صدا». </span>|
| <span dir='ltr'>`mainAudio.pause(); mainAudio.muted = true;`</span> |<span dir='rtl'> • **«ساکت کردن»**. `muted = true`. </span>|
| <span dir='ltr'>`mainAudio.muted = false;`</span> |<span dir='rtl'> • «صدا رو برگردون». </span>|
| <span dir='ltr'>`audioEl.load();`</span> |<span dir='rtl'> • **«بارگذاری مجدد»**. </span>|
| <span dir='ltr'>`const SCREENS = {...}`</span> |<span dir='rtl'> • «صفحات اپ». </span>|
| <span dir='ltr'>`function initAppPage(isPremium) { window._isPremium = isPremium; }`</span> |<span dir='rtl'> • «ذخیره‌ی global». </span>|
| <span dir='ltr'>`function switchScreen(name) {...}`</span> |<span dir='rtl'> • «تغییر صفحه». <span dir='ltr'>`.map(...).join("")`</span> = «تبدیل به HTML». </span>|
| <span dir='ltr'>`async function subscribePremium() { await postJSON(...); window.location.reload(); }`</span> |<span dir='rtl'> • «اشتراک + reload». </span>|
| <span dir='ltr'>`async function watchAdAndUnlock() {...}`</span> |<span dir='rtl'> • «تماشای تبلیغ + باز کردن». <span dir='ltr'>`classList.remove("blurred")`</span> = «حذف کلاس». </span>|
| <span dir='ltr'>`async function playInterstitialAd() {...}`</span> |<span dir='rtl'> • «نمایش تبلیغ میان‌صفحه». </span>|

</div>

---

## 🚀 بخش ۹: اجرا و تست

### ترمینال ۱ — راه‌اندازی

```powershell
cd projects/22-rate-limiting-locks-ad-serving
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_ads
python manage.py createsuperuser
python manage.py runserver
```

### ترمینال ۲ — <span dir='ltr'>Worker</span>

```powershell
celery -A config worker -l info -Q ads,default --pool=solo
```

### ترمینال ۳ — <span dir='ltr'>Beat</span>

```powershell
celery -A config beat -l info
```

---

## 🧪 بخش ۱۰: تست

### تست ۱ — خانه (۳ بنر متفاوت)

برو <span dir='ltr'>`/`</span> ← **انتظار:** ۳ بنر متفاوت در ۳ اسلات.

### تست ۲ — وبلاگ (۴ تبلیغ متفاوت)

برو <span dir='ltr'>`/blog/`</span> ← **انتظار:** ۴ تبلیغ در ۴ موقعیت.

### تست ۳ — ویدیو

برو <span dir='ltr'>`/video/`</span> ← <span dir='ltr'>**Play**</span> ← **pre-roll واقعی** ← Skip بعد از ۵ ثانیه ← **ویدیوی اصلی** ← در ثانیه ۱۰ **mid-roll** ← ادامه.

> ⚠️ **نکته:** اگه URL گوگل در شبکه‌ت مسدود بود، ویدیو پخش نمی‌شه. راه‌حل در بخش Troubleshooting.

### تست ۴ — صدا

برو <span dir='ltr'>`/audio/`</span> ← <span dir='ltr'>**Play**</span> ← پادکست ← در ثانیه ۲۰ **ساکت** ← **تبلیغ صوتی** ← ادامه.

### تست ۵ — اپ

برو <span dir='ltr'>`/app/`</span> ← **blur + مودال** ← <span dir='ltr'>**Watch Ad**</span> ← تبلیغ ← Skip ← اپ آزاد. یا <span dir='ltr'>**Subscribe Premium**</span> ← <span dir='ltr'>reload</span> ← بدون مودال.

### تست ۶ — Frequency Capping

<span dir='ltr'>`/`</span> رو ۵ بار refresh ← بعد از ۵ بار، **بنرها دیگه نمی‌آن**.

### تست ۷ — Rate Limiting

<div align='right' dir='rtl'>

<span dir='rtl'><span dir='ltr'>F12</span> ← <span dir='ltr'>Network</span> ← ۶۱ درخواست به <span dir='ltr'>`/api/ads/serve/<placement>/`</span> در ۱ دقیقه ← **429**.</span>

</div>

### تست ۸ — داشبورد

با staff لاگین ← <span dir='ltr'>`/dashboard/`</span> ← **۶ کارت + ۳ نمودار + جدول**.

### تست ۹ — کلیک

روی تبلیغ کلیک ← <span dir='ltr'>`/admin/ads/adimpression/`</span> ← <span dir='ltr'>`clicked=True`</span>.

### تست ۱۰ — Beat

```powershell
python manage.py shell -c "from ads.tasks import aggregate_daily_stats; aggregate_daily_stats()"
```

<div align='right' dir='rtl'>

<span dir='rtl'>← <span dir='ltr'>`Aggregated N ads for YYYY-MM-DD`</span> + ردیف‌های جدید در `DailyAdStat`.</span>

</div>

---

## ✅ بخش ۱۱: چک‌لیست موفقیت

<div align='right' dir='rtl'>

<span dir='rtl'>• [ ] <span dir='ltr'>`memurai-cli ping`</span> ← `PONG`</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>`python manage.py migrate`</span> بدون خطا</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>`seed_ads`</span> ← ۱۲ تبلیغ</span> <br>
<span dir='rtl'>• [ ] `Worker` با <span dir='ltr'>`--pool=solo`</span></span> <br>
<span dir='rtl'>• [ ] تست ۱: ۳ بنر خانه</span> <br>
<span dir='rtl'>• [ ] تست ۲: ۴ تبلیغ وبلاگ</span> <br>
<span dir='rtl'>• [ ] تست ۳: ویدیو <span dir='ltr'>`pre-roll`</span> + <span dir='ltr'>`mid-roll`</span></span> <br>
<span dir='rtl'>• [ ] تست ۴: صدا `mid-roll`</span> <br>
<span dir='rtl'>• [ ] تست ۵: اپ قفل ← تبلیغ ← آزاد</span> <br>
<span dir='rtl'>• [ ] تست ۶: Frequency Cap بعد از ۵ بار</span> <br>
<span dir='rtl'>• [ ] تست ۷: 429 بعد از ۶۰ درخواست</span> <br>
<span dir='rtl'>• [ ] تست ۸: داشبورد با ۶ کارت + ۳ نمودار</span> <br>
<span dir='rtl'>• [ ] تست ۹: کلیک در ادمین ثبت شده</span> <br>
<span dir='rtl'>• [ ] تست ۱۰: `Beat` تجمیع</span> <br>

</div>

---

## 🧠 بخش ۱۲: مفاهیم کلیدی

<div align='right' dir='rtl'>

<span dir='rtl'>۱. **<span dir='ltr'>Sliding Window Rate Limiting</span>** — <span dir='ltr'>`Lua`</span> + <span dir='ltr'>`Sorted Set`</span>. پنجره‌ی لغزان اتمیک.</span> <br>
<span dir='rtl'>۲. **<span dir='ltr'>Distributed Lock</span>** — <span dir='ltr'>`SET NX EX`</span> + <span dir='ltr'>`Lua release`</span>. فقط صاحب قفل آزاد می‌کنه.</span> <br>
<span dir='rtl'>۳. **<span dir='ltr'>Frequency Capping</span>** — <span dir='ltr'>`INCR`</span> + <span dir='ltr'>`EXPIRE`</span> به ازای هر کاربر و هر تبلیغ.</span> <br>
<span dir='rtl'>۴. **رزرو اتمیک بودجه** — <span dir='ltr'>`F()`</span> <span dir='ltr'>expression</span> در `UPDATE`.</span> <br>
<span dir='rtl'>۵. **<span dir='ltr'>Celery Beat</span>** — تجمیع ساعتی + پاک‌سازی روزانه.</span> <br>
<span dir='rtl'>۶. **<span dir='ltr'>Chart.js</span>** — نمایش زنده‌ی آمار.</span> <br>
<span dir='rtl'>۷. **داشبورد فقط staff** — <span dir='ltr'>`@staff_member_required`</span>.</span> <br>
<span dir='rtl'>۸. **پلیرهای واقعی HTML5** — رویدادهای <span dir='ltr'>`<video>`</span> و <span dir='ltr'>`<audio>`</span>.</span> <br>
<span dir='rtl'>۹. **<span dir='ltr'>Pre-roll</span> / <span dir='ltr'>Mid-roll</span>** — خط زمانی محتوا vs خط زمانی تبلیغ.</span> <br>
<span dir='rtl'>۱۰. **<span dir='ltr'>Premium unlock</span>** — اشتراک مبتنی بر session.</span> <br>
<span dir='rtl'>۱۱. **<span dir='ltr'>Media URL fallback</span>** — URL خارجی یا فایل آپلودی.</span> <br>
<span dir='rtl'>۱۲. **Lua در Redis** — منطق چندمرحله‌ای اتمیک.</span> <br>

</div>

---

## ⚠️ بخش ۱۳: امنیت

<div align='center' dir='rtl'>

| تنظیم |<span dir='rtl'> فعلی (dev) </span>|<span dir='rtl'> نیاز production </span>|
|-------|-----------|-----------------|
| <span dir='ltr'>`SECRET_KEY`</span> | <span dir='ltr'>Hardcoded</span> |<span dir='rtl'> راز تصادفی در <span dir='ltr'>`.env`</span> </span>|
| <span dir='ltr'>`DEBUG`</span> | <span dir='ltr'>`True`</span> | <span dir='ltr'>`False`</span> |
| <span dir='ltr'>Redis auth</span> |<span dir='rtl'> ندارد </span>|<span dir='rtl'> رمز + <span dir='ltr'>`bind 127.0.0.1`</span> </span>|
| <span dir='ltr'>Rate limit store</span> | <span dir='ltr'>Redis</span> |<span dir='rtl'> همون، یا Cloudflare </span>|
| <span dir='ltr'>Ad serving</span> | <span dir='ltr'>SQLite + Redis</span> | <span dir='ltr'>Postgres + Redis Cluster</span> |
|<span dir='rtl'> دسترسی داشبورد </span>| <span dir='ltr'>`staff_member_required`</span> | <span dir='ltr'>+ audit log</span> |
| <span dir='ltr'>Video URLs</span> | <span dir='ltr'>local / CDN</span> |<span dir='rtl'> CDN با Signed URLs </span>|

</div>

---

## 🔧 بخش ۱۴: Troubleshooting — ویدیو تبلیغ پخش نمی‌شه

<div align='right' dir='rtl'>

اگه `pre-roll` یا `mid-roll` به‌صورت متن نمایش داده می‌شه (نه ویدیو)، یعنی URL گوگل در شبکه‌ت مسدود شده.

</div>

### راه‌حل ۱ — ویدیوی لوکال

**قدم ۱:** یه ویدیوی کوتاه دانلود کن:

```text
http://clips.vorwaerts-gmbh.de/big_buck_bunny.mp4
```

**قدم ۲:** بذار توی `media/videos/sample.mp4`.

**قدم ۳:** توی `seed_ads.py`، برای تبلیغ‌های ویدیویی:

```python
"media_url": "/media/videos/sample.mp4",
```

**قدم ۴:** دوباره seed کن:

```powershell
python manage.py seed_ads
```

### راه‌حل ۲ — CDN جایگزین

```text
https://media.w3.org/2010/05/sintel/trailer.mp4
```

---

## ⏭ بخش ۱۵: جلسه بعد

<div align='right' dir='rtl'>

<span dir='rtl'>**درس ۲۳ — فروشگاه چندفروشندگی (<span dir='ltr'>Multi-vendor E-commerce</span>)**</span> <br>
<span dir='rtl'>فایل: `fa/23-multi-vendor-ecommerce/README.md`</span> <br>

</div>
