<div align='right' dir='rtl'>

[🇬🇧 English](/projects/02-what-is-redis/README.md)

</div>

# پروژه ۰۲ — Redis چیست؟

## 🎯 هدف این پروژه

در این پروژه، برای **اولین بار** Redis را با دستان خودت لمس می‌کنی.
در پایان این پروژه می‌فهمی:

<div align='right' dir='rtl'>

<span dir='rtl'>• Redis چیست (به زبان خیلی ساده).</span> <br>
<span dir='rtl'>• چطور از پایتون به Redis وصل شوی.</span> <br>
<span dir='rtl'>• چطور مقدار ساده ذخیره و بخوانی.</span> <br>
<span dir='rtl'>• چطور یک **صف** (line انتظار) با لیست‌های Redis بسازی.</span> <br>
<span dir='rtl'>• چرا Redis به‌تنهایی کافی نیست و چرا هنوز به Celery نیاز داریم.</span> <br>

</div>

این پروژه **فقط Redis و پایتون** دارد. هیچ جنگو و هیچ Celery در کار نیست.
عمداً می‌خواهیم Redis را **قبل از** اضافه شدن لایه‌های بیشتر، خوب بفهمی.

---

## 📚 درسنامه مرتبط

این پروژه همراه درس زیر است. **قبل از شروع، درس را بخوان:**

<div align='right' dir='rtl'>

<span dir='rtl'>• 🇮🇷 [**درس ۲ — Redis چیست و چطور می‌تواند به عنوان صف عمل کند؟**](/fa/02-what-is-redis/README.md)</span> <br>

</div>

نسخه انگلیسی درس:

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>🇬🇧</span> [Lesson 2 — What Is Redis and How Can It Act as a Queue?](/en/02-what-is-redis/README.md)</span> <br>

</div>

> ⚠️ **مهم:** درسنامه توضیح می‌دهد Redis **چیست** و **چرا** وجود دارد.
> این README توضیح می‌دهد که **چطور پروژه را بسازی و اجرا کنی**.
> هر دو را بخوان — مکمل هم‌اند.

---

<div align='right' dir='rtl'>

## <span  dir='rtl'>🧠 Redis چیست؟ (توضیح خیلی ساده)</span>

</div>

قبل از دست زدن به کد، مطمئن شویم ایده اصلی روشن است.
این را در درسنامه هم تکرار می‌کنیم، چون **تکرار به یادگیری کمک می‌کند**.

<div align='right' dir='rtl'>

<span dir='rtl'>• **Redis یک برنامه است که روی کامپیوترت اجرا می‌شود و داده‌ها را در حافظه اصلی (RAM) نگه می‌دارد.**</span> <br>
<span dir='rtl'>• Redis **دیتابیس** نیست. مثل PostgreSQL یا MySQL روی دیسک ذخیره نمی‌کند.</span> <br>
<span dir='rtl'>• **خیلی خیلی سریع** است — خواندن و نوشتن در حد **میکروثانیه**.</span> <br>
<span dir='rtl'>• چون این‌قدر سریع است، معمولاً برای این کارها استفاده می‌شود:</span> <br>
  <span dir='rtl' style='margin-right:32px;'>1. نگه‌داشتن داده‌هایی که زیاد خوانده می‌شوند (به این کار می‌گوییم **کش کردن**).</span> <br>
  <span dir='rtl' style='margin-right:32px;'>2. نگه‌داشتن یک **صف** از کارها که بعداً یکی‌یکی پردازش شوند.</span> <br>
  <span dir='rtl' style='margin-right:32px;'>3. نگه‌داشتن مقادیر موقت (session، توکن، شمارنده، …).</span> <br>

**ایده صف:** یک نانوایی را تصور کن با یک صندوق‌دار و یک صف از مشتری‌ها. <br>
<span dir='rtl'>Redis همان **صف** است (جایی که آدم‌ها منتظر می‌ایستند).</span> <br>
پایتون همان **صندوق‌دار** است (که یکی‌یکی مشتری‌ها را می‌بیند).
می‌گوییم کارها در Redis «صف می‌شوند» و صندوق‌دار یکی‌یکی آن‌ها را «برمی‌دارد».

</div>

همین! همین تمام ایده است.

---

## 📁 ساختار پروژه

```
02-what-is-redis/
├── .venv/                  ← محیط مجازی (خودت می‌سازی)
├── requirements.txt
├── check_connection.py     ← تست اتصال به Redis
├── basic_operations.py     ← set / get / incr / delete / TTL
├── queue_demo.py           ← ساخت صف، اضافه کردن، برداشتن
├── producer.py             ← تسک‌ها را داخل صف می‌ریزد
└── consumer.py             ← تسک‌ها را از صف برمی‌دارد و پردازش می‌کند
```

---

## 🧰 پیش‌نیازها

### ۱. پایتون ۳.۱۰ یا بالاتر

چک کن:

```bash
python --version
```

<div align='right' dir='rtl'>

### <span dir='rtl'>۲. Redis نصب و در حال اجرا باشد</span>

</div>

این **تنها چیز خارجی** است که لازم داری. **یکی** از گزینه‌های زیر را انتخاب کن:

**گزینه A — ویندوز (توصیه‌شده): WSL2 + Ubuntu**

```powershell
wsl --install -d Ubuntu
```

بعد از ری‌استارت، داخل Ubuntu:

```bash
sudo apt update
sudo apt install -y redis-server
sudo service redis-server start
redis-cli ping
# انتظار: PONG
```

**گزینه B — ویندوز: Memurai (نسخه سازگار با Redis روی ویندوز)**

از [memurai.com](https://www.memurai.com/get-memurai) نصب‌کننده <span dir='ltr'>`.msi`</span> را دانلود کن،
نصب کن — به‌صورت خودکار اجرا می‌شود. تست:

```bash
redis-cli ping
# انتظار: PONG
```

**گزینه C — لینوکس (اوبونتو/دبیان)**

```bash
sudo apt update
sudo apt install -y redis-server
sudo systemctl enable --now redis-server
redis-cli ping
# انتظار: PONG
```

**گزینه D — مک**

```bash
brew install redis
brew services start redis
redis-cli ping
# انتظار: PONG
```

> ✅ **قبل از رفتن به مرحله بعد**، مطمئن شو `redis-cli ping` مقدار `PONG` برمی‌گرداند.
> اگر برنگرداند، بقیه پروژه شکست می‌خورد. **از این مرحله رد نشو.**

---

## 🚀 چطور پروژه را اجرا کنم؟

```bash

cd projects/02-what-is-redis      # ۱. ورود به پوشه پروژه


python -m venv .venv              # ۲. ساخت محیط مجازی

# ۳. فعال‌سازی
.venv\Scripts\Activate.ps1        # Windows PowerShell
# .venv\Scripts\activate          # Windows CMD
# source .venv/bin/activate       # Linux / macOS

# ۴. نصب کلاینت Redis برای پایتون
pip install -r requirements.txt
```

حالا اسکریپت‌ها را **به ترتیب** اجرا کن. **هیچ مرحله‌ای را جا نینداز** —
هر اسکریپت روی اسکریپت قبلی ساخته می‌شود.

---

## 🧪 قدم‌به‌قدم پروژه

### قدم ۱ — `check_connection.py`

```bash
python check_connection.py
```

**خروجی مورد انتظار:**

```
Connected to Redis: True
```

**این چه کار می‌کند؟** یک اتصال به Redis روی `localhost:6379`
(آدرس پیش‌فرض Redis) باز می‌کند و دستور `PING` می‌فرستد.
Redis با `PONG` جواب می‌دهد (پایتون آن را به‌صورت `True` برمی‌گرداند).
اگر این کار کند، نصب تو درست است.

**اگر خطا داد:** Redis در حال اجرا نیست. به بخش پیش‌نیازها برگرد.

---

### قدم ۲ — `basic_operations.py`

```bash
python basic_operations.py
```

**خروجی مورد انتظار:**

```
greeting       = Hello, Redis!
visits         = 3
greeting after delete = None
temp_key       = expires_in_10_seconds
temp_key TTL   = 10 seconds
```

**این چه کار می‌کند؟** ۵ عمل پایه Redis را نشان می‌دهد که **در تمام دوره** استفاده می‌کنیم:

<div align='center' dir='rtl'>

| عملیات | چه می‌کند | در پایتون |
|--------|-----------|-----------|
| <span dir='ltr'>**SET**</span> |<span dir='rtl'> ذخیره مقدار </span>| <span dir='ltr'>`client.set(key, value)`</span> |
| <span dir='ltr'>**GET**</span> |<span dir='rtl'> خواندن مقدار </span>| <span dir='ltr'>`client.get(key)`</span> |
| <span dir='ltr'>**INCR**</span> |<span dir='rtl'> اضافه کردن ۱ به عدد (اتمیک) </span>| <span dir='ltr'>`client.incr(key)`</span> |
| <span dir='ltr'>**DELETE**</span> |<span dir='rtl'> حذف یک کلید </span>| <span dir='ltr'>`client.delete(key)`</span> |
| <span dir='ltr'>**EXPIRE**</span> |<span dir='rtl'> حذف خودکار پس از N ثانیه </span>| <span dir='ltr'>`client.setex(key, seconds, value)`</span> |

</div>

این پنج عمل، پایه‌ی **کش کردن** هستند که در فصل ۴ پوشش می‌دهیم.

---

### قدم ۳ — `queue_demo.py`

```bash
python queue_demo.py
```

**خروجی مورد انتظار** (تقریباً):

```
Queued: send_email:Ali
Queued: send_email:Sara
Queued: send_email:Reza
Queued: send_email:Maryam
Queued: send_email:Hossein

Queue length: 5
Raw contents: ['send_email:Hossein', 'send_email:Maryam', 'send_email:Reza', 'send_email:Sara', 'send_email:Ali']

Processing...
Processing: send_email:Ali
Processing: send_email:Sara
Processing: send_email:Reza
Processing: send_email:Maryam
Processing: send_email:Hossein
Queue is empty.
```

**این چه کار می‌کند؟** این قلب پروژه است.
یک **صف** داخل Redis می‌سازد، ۵ تسک اضافه می‌کند و سپس به ترتیب پردازش می‌کند.

**دو عمل تمام جادو را انجام می‌دهند:**

<div align='right' dir='rtl'>

<span dir='rtl'>• `LPUSH queue job` ← تسک را به **سمت چپ** لیست اضافه می‌کند.</span> <br>
<span dir='rtl'>• `RPOP queue` ← تسک را از **سمت راست** لیست برمی‌دارد.</span> <br>

</div>

چون از چپ اضافه می‌کنیم و از راست برمی‌داریم،
**اولین تسکی که اضافه شده، اولین تسکی است که پردازش می‌شود**.
به این می‌گوییم **FIFO** (اول ورودی، اول خروجی).

> 💡 **چرا `Raw contents` برعکس نشان می‌دهد؟**
> چون `LPUSH` هر تسک جدید را **سمت چپ** می‌گذارد. پس آخرین تسک، چپ‌ترین است.
> اما `RPOP` از **راست** برمی‌دارد، پس اولین تسک (که راست‌ترین است) اول برداشته می‌شود.
> دقیقاً همان FIFO.

این الگوی `LPUSH` / `RPOP` **دقیقاً** همان چیزی است که Celery زیر کاپوت
وقتی Redis بروکر آن است استفاده می‌کند. تو یک مینی‌Celery ساختی!

---

### قدم ۴ — `producer.py` و `consumer.py` (دو ترمینال)

**دو ترمینال** را کنار هم باز کن.

**ترمینال ۱ — Consumer را اجرا کن:**

```bash
cd projects/02-what-is-redis
.venv\Scripts\Activate.ps1
python consumer.py
```

می‌بینی:

```
Consumer listening on 'email_queue' ...
```

<div align='right' dir='rtl'>

<span dir='rtl'>Consumer الان **مسدود** است و منتظر تسک‌هاست.</span> <br>
از `BRPOP` استفاده می‌کند، نسخه **مسدودشونده** `RPOP`. یعنی آن‌جا **هیچ کاری**
نمی‌کند (هیچ CPU مصرف نمی‌کند) تا تسکی بیاید.

</div>

**ترمینال ۲ — با Producer تسک اضافه کن:**

```bash
cd projects/02-what-is-redis
.venv\Scripts\Activate.ps1
python producer.py
```

**چه می‌بینی:** ترمینال ۲ هر تسک را چاپ می‌کند. **ترمینال ۱**
بلافاصله <span dir='ltr'>`Processing: ...`</span> و <span dir='ltr'>`Done: ...`</span> را **برای هر تسک، یکی‌یکی** چاپ می‌کند.

**یک تسک سفارشی هم امتحان کن:**

```bash
python producer.py send_email:CustomUser
```

<div align='right' dir='rtl'>

<span dir='rtl'>Consumer آن را فوری پردازش می‌کند. تو الان یک **سیستم زنده Producer–Consumer**
با Redis ساختی!</span>

</div>

---

## ✅ چک‌لیست موفقیت

قبل از رفتن به درس بعد، مطمئن شو **همه** این موارد درست‌اند:

<div align='right' dir='rtl'>

<span dir='rtl'>• [ ] <span dir='ltr'>`redis-cli ping`</span> مقدار `PONG` برمی‌گرداند</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>`python check_connection.py`</span> عبارت <span dir='ltr'>`Connected to Redis: True`</span> را چاپ می‌کند</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>`python basic_operations.py`</span> هر ۵ خط انتظار را نشان می‌دهد</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>`python queue_demo.py`</span> ۵ تسک را به ترتیب **FIFO** پردازش می‌کند</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>`python consumer.py`</span> + `python producer.py` **زنده** با هم کار می‌کنند</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>`python producer.py send_email:CustomUser`</span> فوری پردازش می‌شود</span> <br>

</div>

اگر **همه** تیک خورد ← ✅ **پروژه کار می‌کند** ← برو درس بعد.

---

## 🧠 مفاهیم کلیدی (تکرار برای تثبیت)

مطالب زیادی گفتیم. مهم‌ترین‌ها را **تکرار می‌کنیم** تا در ذهن جا بیفتند:

<div align='right' dir='rtl'>

<span dir='rtl'>1. **Redis داده را در RAM نگه می‌دارد.** چون RAM سریع است، Redis هم سریع است.</span> <br>
<span dir='rtl'>2. **Redis دیتابیس نیست.** یک انبار سریع در حافظه است.</span> <br>
<span dir='rtl'>3. **صف یعنی خط انتظار.** کارها وارد می‌شوند، به ترتیب خارج می‌شوند.</span> <br>
<span dir='rtl'>4. **LPUSH + RPOP = FIFO.** اضافه از چپ + برداشتن از راست = اول‌ورودی اول‌خروجی.</span> <br>
<span dir='rtl'>5. **BRPOP یک pop مسدودشونده است.** تا تسکی نیاید منتظر می‌ماند (هیچ CPU مصرف نمی‌کند).</span> <br>
<span dir='rtl'>6. **Producer اضافه می‌کند، Consumer برمی‌دارد.** این همان الگوی Producer–Consumer است.</span> <br>
<span dir='rtl'>7. **Celery دقیقاً روی همین الگو ساخته شده.** تو الان یک مینی‌Celery ساختی.</span> <br>

</div>

---

## 🔴 این پروژه چه چیزی را **حل نمی‌کند** (انگیزه برای Celery)

تو یک صف کارآمد داری! اما ببین اگر دنیای واقعی پیچیده شود چه اتفاقی می‌افتد:

<div align='center' dir='rtl'>

| مشکل دنیای واقعی | این پروژه چه کار می‌کند |
|------------------|--------------------------|
|<span dir='rtl'> Consumer وسط کار کرش کند </span>|<span dir='rtl'> ❌ تسک برای همیشه گم می‌شود </span>|
|<span dir='rtl'> یک تسک شکست بخورد </span>|<span dir='rtl'> ❌ هیچ retry خودکاری ندارد </span>|
|<span dir='rtl'> بخواهی ۱۰ Consumer موازی داشته باشی </span>|<span dir='rtl'> ❌ باید دستی ۱۰ ترمینال باز کنی </span>|
|<span dir='rtl'> بخواهی وضعیت هر تسک را بدانی (در حال اجرا / موفق / ناموفق) </span>|<span dir='rtl'> ❌ اصلاً پیگیری نمی‌شود </span>|
|<span dir='rtl'> بخواهی تسکی هر شب ساعت ۲ بامداد اجرا شود </span>|<span dir='rtl'> ❌ هیچ زمان‌بند (scheduler) ندارد </span>|
|<span dir='rtl'> بخواهی تسک‌های فوری را به صف سریع‌تر بفرستی </span>|<span dir='rtl'> ❌ باید خودت بسازی </span>|
|<span dir='rtl'> بخواهی ببینی کدام تسک‌ها شکست خوردند و دوباره صف شوند </span>|<span dir='rtl'> ❌ باید خودت بسازی </span>|

</div>

هر کدام از این ❌ها توسط **Celery** حل می‌شود.
دقیقاً همان چیزی که از جلسه بعد می‌سازیم.

---

## ⏭ جلسه بعد

**درس ۳ — راه‌اندازی Celery در پروژه جنگو**

فایل: `fa/03-celery-setup-in-django/README.md`

همه‌ی آنچه این‌جا یاد گرفتی را می‌بریم و **Celery** بخش‌های سخت را برمی‌دارد.
