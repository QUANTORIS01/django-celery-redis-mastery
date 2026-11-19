<div align='right' dir='rtl'>

[🇬🇧 English](/en/02-what-is-redis/README.md)

</div>

# درس ۲ — Redis چیست و چطور می‌تواند به عنوان صف عمل کند؟

## 🎯 هدف این درس

در پایان این درس:

<div align='right' dir='rtl'>

<span dir='rtl'>• می‌فهمی **Redis چیست** و چرا این‌قدر معروفه.</span> <br>
<span dir='rtl'>• می‌فهمی چرا Redis **دیتابیس نیست** و چه تفاوتی با MySQL یا PostgreSQL داره.</span> <br>
<span dir='rtl'>• یاد می‌گیری چطور Redis رو روی سیستم‌عامل خودت **نصب و راه‌اندازی** کنی.</span> <br>
<span dir='rtl'>• با **صف (Queue)** و الگوی **Producer–Consumer** آشنا می‌شی.</span> <br>
<span dir='rtl'>• خط‌به‌خط کد پروژه ۰۲ رو می‌فهمی و می‌تونی خودت بازسازیش کنی.</span> <br>

</div>

**پیش‌نیاز:** این درس رو بعد از درس ۱ بخون. اگه درس ۱ رو نخوندی، برگرد و اول اون رو تموم کن.

---

## 📖 بخش ۱: Redis چیست؟

### یک تعریف خیلی ساده

<div align='right' dir='rtl'>

<span dir='rtl'>Redis یک **برنامه** است که روی کامپیوتر تو اجرا می‌شه و داده‌ها رو **در حافظه اصلی (RAM)** نگه می‌داره.</span>

</div>

همین. تعریف تمومه. حالا بیایم این تعریف رو باز کنیم.

<div align='right' dir='rtl'>

### <span dir='rtl'>Redis دقیقاً چه کار می‌کنه؟</span>

</div>

تصور کن یه **تخته وایت‌برد** توی کلاس داری.

<p dir='rtl'>
• با ماژیک روش می‌نویسی — سریع. <br>
• با پاک‌کن پاکش می‌کنی — سریع. <br>
• ولی اگه کلاس آتیش بگیره، نوشته‌ها از بین می‌رن.
</p>

<div align='right' dir='rtl'>

<span dir='rtl'>Redis دقیقاً مثل همین تخته وایت‌برده با یه تفاوت: **خیلی خیلی خیلی** سریع‌تر. سرعتش در حد **میکروثانیه** است (یک میلیونیم ثانیه).</span>

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'>Redis چه فرقی با MySQL یا PostgreSQL داره؟</span>

</div>

<div align='center' dir='rtl'>

| ویژگی | MySQL / PostgreSQL | Redis |
|-------|---------------------|-------|
|<span dir='rtl'> داده کجا ذخیره می‌شه؟ </span>|<span dir='rtl'> روی **دیسک** (هارد) </span>|<span dir='rtl'> روی **RAM** (حافظه اصلی) </span>|
|<span dir='rtl'> سرعت خواندن </span>|<span dir='rtl'> میلی‌ثانیه </span>|<span dir='rtl'> میکروثانیه (تقریباً ۱۰۰ برابر سریع‌تر) </span>|
|<span dir='rtl'> اگه برنامه کرش کنه </span>|<span dir='rtl'> داده‌ها می‌مونن </span>|<span dir='rtl'> **ممکنه از بین برن** </span>|
|<span dir='rtl'> مناسب برای </span>|<span dir='rtl'> داده‌های دائمی |</span><span dir='rtl'> داده‌های موقت و سریع </span>|

</div>

**نتیجه:** Redis برای داده‌های **دائمی و حیاتی** نیست. برای داده‌های **سریع و موقت** است.

### چرا اسمش Redis هست؟

<div align='right' dir='rtl'>

<span dir='rtl'>Redis مخفف **RE**mote **DI**ctionary **S**erver هست — یعنی «سرور دیکشنری از راه دور». در واقع Redis یه دیکشنری غول‌آساست که از هر جای شبکه می‌تونی بهش وصل بشی و مقادیر رو با کلید (key) ذخیره و بازیابی کنی.</span>

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'>Redis معمولاً کجا استفاده می‌شه؟</span>

</div>

سه کاربرد اصلی:

<div align='right' dir='rtl'>

<span dir='rtl'>1. **کش کردن (Caching):** نتایجی که محاسبه‌شون گران‌قیمته رو نگه می‌داریم تا دوباره محاسبه نکنیم. مثال: لیست محصولات یه فروشگاه که هر ثانیه ۱۰۰۰ بار خونده می‌شه.</span> <br>
<span dir='rtl'>2. **صف (Queue):** کارهای طولانی که باید یکی‌یکی پردازش بشن. مثال: ارسال ۱۰۰۰ ایمیل که باید توی پس‌زمینه انجام بشه.</span> <br>
<span dir='rtl'>3. **داده‌های موقت:** session کاربر، توکن، شمارنده بازدید.</span> <br>

</div>

**این دوره روی کاربرد ۱ و ۲ تمرکز داره.**

---

## 📖 بخش ۲: چرا به Redis نیاز داریم؟ (یادآوری درس ۱)

در درس ۱ دیدیم که Threadها سریع‌ترن، ولی مشکلاتی دارن:

<div align='right' dir='rtl'>

<span dir='rtl'>• ❌ اگه برنامه کرش کنه، تسک‌ها **گم می‌شن**.</span> <br>
<span dir='rtl'>• ❌ هیچ **retry** خودکاری ندارن.</span> <br>
<span dir='rtl'>• ❌ هیچ **وضعیتی** ذخیره نمی‌کنن.</span> <br>
<span dir='rtl'>• ❌ روی **چند سرور** توزیع نمی‌شن.</span> <br>

</div>

حالا به این فکر کن: اگه یه **برنامه‌ی جدا** وجود داشته باشه که تسک‌ها رو نگه داره، و برنامه اصلی فقط تسک‌ها رو بهش بده و فراموش کنه، چی می‌شه؟

**این دقیقاً کاریه که Redis می‌کنه.** Redis یه **انبار جدا** از برنامه اصلیه. برنامه اصلی تسک‌ها رو می‌ریزه توی Redis و می‌ره سراغ کارش. یه برنامه‌ی دیگه (Worker) می‌آد و تسک‌ها رو از Redis برمی‌داره و پردازش می‌کنه.

اگه برنامه اصلی کرش کنه ← تسک‌ها توی Redis می‌مونن.
اگه Worker کرش کنه ← تسک‌ها هنوز توی Redis هستن و یه Worker دیگه برشون می‌داره.

**این یعنی پایداری (durability).** چیزی که با Thread نداشتیم.

---

## 🛠️ بخش ۳: نصب و راه‌اندازی Redis قدم به قدم

<div align='right' dir='rtl'>

<span dir='rtl'>Redis روی **ویندوز** به‌طور رسمی اجرا نمی‌شه. روی **لینوکس** و **مک** بله. پس برای ویندوز دو گزینه داریم. **فقط یکی** رو انتخاب کن.</span>

</div>

### 🪟 گزینه A (توصیه‌شده برای ویندوز): WSL2 + Ubuntu

<div align='right' dir='rtl'>

<span dir='rtl'>WSL مخففه **Windows Subsystem for Linux** — یعنی «زیرسیستم ویندوز برای لینوکس». این قابلیت به ویندوز اجازه می‌ده یه لینوکس کامل رو **داخل ویندوز** اجرا کنه.</span>

</div>

**مزیت:** Redis و بعداً Docker عیناً مثل محیط production اجرا می‌شن.

#### قدم ۱: باز کردن PowerShell به عنوان Administrator

<div align='right' dir='rtl'>

<span dir='rtl'>۱. کلید **Windows** رو بزن.</span> <br>
<span dir='rtl'>۲. تایپ کن: `PowerShell`</span> <br>
<span dir='rtl'>۳. روی **Windows PowerShell** راست‌کلیک کن.</span> <br>
<span dir='rtl'>۴. گزینه **Run as administrator** رو انتخاب کن.</span> <br>
<span dir='rtl'>۵. اگه ویندوز ازت تأیید خواست، **Yes** رو بزن.</span> <br>

</div>

**چه می‌بینی؟** یه پنجره آبی (یا سیاه) با یه خط شروع مثل <span dir='ltr'>`PS C:\Windows\system32>`</span>.

#### قدم ۲: اجرای دستور نصب WSL

توی همون پنجره PowerShell تایپ کن و Enter بزن:

```powershell
wsl --install -d Ubuntu
```

**چه اتفاقی می‌افته؟** ویندوز شروع می‌کنه به دانلود Ubuntu (حدود ۲۰۰-۳۰۰ مگابایت). چند دقیقه طول می‌کشه. پیام‌هایی مثل <span dir='ltr'>`Installing: Ubuntu`</span> می‌بینی.

**اگه خطا داد:** <span dir='ltr'>`wsl --install`</span> نیاز به ری‌استارت داره. وقتی تموم شد، پیام می‌ده که **کامپیوتر رو ری‌استارت کن**. این کار رو بکن.

#### قدم ۳: باز کردن Ubuntu بعد از ری‌استارت

بعد از ری‌استارت، توی منوی Start دنبال **Ubuntu** بگرد و روش کلیک کن.

**چه می‌بینی؟** یه پنجره سیاه با متن انگلیسی باز می‌شه و ازت می‌خواد یه username بسازی:

```
Enter new UNIX username:
```

**چی تایپ کنم؟** یه اسم ساده با حروف کوچک و بدون فاصله. مثلاً `ali` یا `student`. تایپ کن و Enter بزن.

بعدش ازت می‌خواد رمز بذاری:

```
New password:
Retype new password:
```

**نکته مهم:** وقتی رمز رو تایپ می‌کنی، **هیچ چیزی روی صفحه نشون داده نمی‌شه** (نه ستاره، نه نقطه). این عادیه. رمز رو تایپ کن و Enter بزن، بعد دوباره همون رمز رو تایپ کن.

اگه همه‌چیز درست پیش بره، پیام خوش‌آمدگویی می‌بینی و prompt عوض می‌شه به چیزی مثل:

```
ali@DESKTOP-ABC123:~$
```

**این یعنی الان داخل لینوکس هستی!** از این به بعد دستورات لینوکسی رو همین‌جا می‌زنی.

#### قدم ۴: نصب Redis

داخل همون پنجره Ubuntu، این دستور رو تایپ کن و Enter بزن:

```bash
sudo apt update
```

**این چیه؟**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`sudo`</span> یعنی «به عنوان administrator اجرا کن» (Super User DO).</span> <br>
<span dir='rtl'>• <span dir='ltr'>`apt`</span> ابزار نصب پکیج در Ubuntu است.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`update`</span> یعنی لیست پکیج‌های موجود رو به‌روز کن.</span> <br>

</div>

**چی می‌بینی؟** چند ثانیه صبر می‌کنه و لیست پکیج‌ها رو دانلود می‌کنه. ممکنه ازت رمز Ubuntu رو بپرسه — همون رمزی که ساختی.

بعد این دستور:

```bash
sudo apt install -y redis-server
```

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`install`</span> یعنی نصب کن.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`-y`</span> یعنی «بله» به همه سؤالات (خودکار تأیید کن).</span> <br>
<span dir='rtl'>• <span dir='ltr'>`redis-server`</span> اسم پکیج Redis است.</span> <br>

</div>

چند ثانیه طول می‌کشه. اگه همه‌چیز خوب باشه، آخرش می‌بینی:

```
Setting up redis-server (7:7.0.15-1ubuntu0.24.04.1) ...
```

#### قدم ۵: اجرای Redis

```bash
sudo service redis-server start
```

**چی می‌بینی؟** احتمالاً هیچ پیامی نمی‌بینی. این یعنی موفق بود.

#### قدم ۶: تست نصب

```bash
redis-cli ping
```

**چی باید ببینی؟**

```
PONG
```

اگه `PONG` دیدی ← ✅ **Redis نصب و در حال اجرا است.** تبریک!

**اگه خطا داد:**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`redis-cli: command not found`</span> ← نصب انجام نشده. برگرد قدم ۴.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`Could not connect to Redis at 127.0.0.1:6379: Connection refused`</span> ← Redis نصب شده ولی اجرا نشده. برگرد قدم ۵.</span> <br>

</div>

**نکته مهم:** هر بار که کامپیوتر رو خاموش/روشن می‌کنی، Redis خودکار اجرا نمی‌شه. باید دوباره این دستور رو بزنی:

```bash
sudo service redis-server start
```

---

### 🪟 گزینه B (ساده‌تر برای ویندوز): Memurai

<div align='right' dir='rtl'>

<span dir='rtl'>Memurai یه برنامه است که Redis رو روی ویندوز **شبیه‌سازی** می‌کنه. کد پایتون تو **هیچ تفاوتی نمی‌کنه** — همون <span dir='ltr'>`redis.Redis()`</span> کار می‌کنه.</span>

</div>

#### قدم ۱: دانلود

<div align='right' dir='rtl'>

<span dir='rtl'>۱. مرورگر رو باز کن و برو به: [https://www.memurai.com/get-memurai](https://www.memurai.com/get-memurai)</span> <br>
<span dir='rtl'>۲. دکمه **Download** برای **Memurai Developer** (رایگان) رو بزن.</span> <br>
<span dir='rtl'>۳. فایل <span dir='ltr'>`.msi`</span> دانلود می‌شه.</span> <br>

</div>

#### قدم ۲: نصب

<div align='right' dir='rtl'>

<span dir='rtl'>۱. روی فایل <span dir='ltr'>`.msi`</span> دانلودشده دابل‌کلیک کن.</span> <br>
<span dir='rtl'>۲. اگه ویندوز تأیید خواست، **Yes** بزن.</span> <br>
<span dir='rtl'>۳. توی پنجره نصب، <span dir='ltr'>**Next**</span> ← <span dir='ltr'>**Next**</span> ← <span dir='ltr'>**Install**</span> ← <span dir='ltr'>**Finish**</span>.</span> <br>

</div>

**نکته:** Memurai خودکار به‌عنوان سرویس ویندوز نصب می‌شه و از این به بعد خودش اجرا می‌شه.

#### قدم ۳: تست

<div align='right' dir='rtl'>

<span dir='rtl'>۱. کلید **Windows** رو بزن.</span> <br>
<span dir='rtl'>۲. تایپ کن: `cmd` و Enter بزن.</span> <br>
<span dir='rtl'>۳. توی پنجره Command Prompt این رو تایپ کن:</span> <br>

</div>

```bash
memurai-cli ping
```

**چی باید ببینی؟**

```
PONG
```

اگه `PONG` دیدی ← ✅ **Memurai (Redis) در حال اجرا است.**

**اگه خطا داد:** توی Start دنبال **Services** بگرد، باز کن، دنبال `Memurai` بگرد و مطمئن شو `Running` است. اگه نبود، راست‌کلیک کن و **Start** بزن.

---

### 🐧 لینوکس (Ubuntu / Debian)

#### قدم ۱: باز کردن ترمینال

کلید **Ctrl + Alt + T** رو همزمان بزن. یه پنجره ترمینال باز می‌شه.

#### قدم ۲: نصب

```bash
sudo apt update
sudo apt install -y redis-server
```

#### قدم ۳: اجرا و فعال‌سازی خودکار

```bash
sudo systemctl enable --now redis-server
```

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`systemctl`</span> ابزار مدیریت سرویس‌ها در لینوکس جدید است.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`enable`</span> یعنی هر بار بوت شد، خودکار اجرا شو.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`--now`</span> یعنی همین حالا هم شروع کن.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`redis-server`</span> اسم سرویس است.</span> <br>

</div>

#### قدم ۴: تست

```bash
redis-cli ping
```

انتظار: `PONG`

---

### 🍎 مک (macOS)

#### قدم ۱: باز کردن ترمینال

<div align='right' dir='rtl'>

<span dir='rtl'>**Cmd + Space** رو بزن، تایپ کن `Terminal` و Enter بزن.</span>

</div>

#### قدم ۲: نصب Homebrew (اگه نداری)

<p dir='rtl'>
Homebrew یه ابزار نصب پکیج برای مک است. اگه قبلاً نصبش نکردی:
</p>

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

این دستور چند دقیقه طول می‌کشه و ممکنه رمز مک رو بخواد.

#### قدم ۳: نصب Redis

```bash
brew install redis
```

#### قدم ۴: اجرا

```bash
brew services start redis
```

#### قدم ۵: تست

```bash
redis-cli ping
```

انتظار: `PONG`

---

### ✅ چک نهایی نصب (برای همه سیستم‌عامل‌ها)

قبل از رفتن به بخش بعد، مطمئن شو این دستور `PONG` برمی‌گرداند:

```bash
redis-cli ping
```

(برای Memurai روی ویندوز: `memurai-cli ping`)

**اگه `PONG` نگرفتی، ادامه نده.** Redis باید در حال اجرا باشه تا پروژه کار کنه.

---

## 🧪 بخش ۴: تشریح خط‌به‌خط کد پروژه ۰۲

حالا که Redis در حال اجراست، بریم سراغ کد. هر فایل رو جدا توضیح می‌دیم و **هر خط** رو با جزئیات تشریح می‌کنیم.

### فایل `requirements.txt`

```
redis==5.2.1
```

**این چیه؟** یه فایل ساده که لیست پکیج‌های پایتونی مورد نیاز پروژه رو نگه می‌داره.

**تشریح خط:**

<div align='center' dir='rtl'>

| خط | معنی |
|----|------|
| <span dir='ltr'>`redis==5.2.1`</span> |<span dir='rtl'> پکیج `redis` (کلاینت رسمی Redis برای پایتون) رو با نسخه دقیق `5.2.1` نصب کن. دو مساوی یعنی «دقیقاً این نسخه». </span>|

</div>

**چرا نسخه رو دقیق می‌نویسیم؟** چون اگه بعداً نسخه جدید بیاد و رفتارش عوض بشه، پروژه‌ی تو ممکنه خراب بشه. با `==` مطمئن می‌شیم همیشه همون نسخه‌ای نصب می‌شه که ما تست کردیم.

**چطور نصبش می‌کنیم؟**

```bash
pip install -r requirements.txt
```

<div align='right' dir='rtl'>

<span dir='rtl'>- <span dir='ltr'>`pip`</span> ابزار نصب پکیج‌های پایتونه.</span> <br>
<span dir='rtl'>- <span dir='ltr'>`install`</span> یعنی نصب کن.</span> <br>
<span dir='rtl'>- <span dir='ltr'>`-r`</span> یعنی «از فایل بخون» (requirements).</span> <br>
<span dir='rtl'>- <span dir='ltr'>`requirements.txt`</span> اسم فایل است.</span> <br>

</div>

---

### فایل `check_connection.py`

```python
import redis

def main() -> None:
    """Connect to Redis and verify it's alive."""
    client = redis.Redis(host="localhost", port=6379, decode_responses=True)

    try:
        response = client.ping()
        print(f"Connected to Redis: {response}")
    except redis.ConnectionError as exc:
        print(f"Could not connect to Redis: {exc}")
        print("Make sure Redis is running on localhost:6379.")
        raise SystemExit(1) from exc

if __name__ == "__main__":
    main()
```

**این فایل چه کار می‌کنه؟** به Redis وصل می‌شه و یه `PING` می‌فرسته. اگه Redis جواب بده، یعنی همه‌چیز درسته. اگه نده، خطای واضح نشون می‌ده.

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | توضیح کامل |
|----|------------|
| <span dir='ltr'>`import redis`</span> |<span dir='rtl'> پکیج `redis` رو وارد می‌کنیم. `import` یعنی «بیار این پکیج رو تا بتونم ازش استفاده کنم». بعد از این خط، می‌تونیم از `redis.Redis` استفاده کنیم. </span>|
| <span dir='ltr'>`def main() -> None:`</span> |<span dir='rtl'> یه تابع (function) به اسم `main` تعریف می‌کنیم. `def` یعنی «تعریف کن». `main` اسم تابع. پرانتز خالی یعنی «ورودی نداره». <span dir='ltr'>`-> None`</span> یعنی «خروجی هم نداره» (به پایتون می‌گیم چیزی برنمی‌گردونه). </span>|
| <span dir='ltr'>`"""Connect to Redis..."""`</span> |<span dir='rtl'> Docstring — یه متن توضیحی داخل سه جفت کوتیشن. پایتون این رو **اجرا نمی‌کنه**، فقط برای خوندن انسانه. مثل کامنت ولی رسمی‌تر. </span>|
| <span dir='ltr'>`client = redis.Redis(...)`</span> |<span dir='rtl'> یه **شیء اتصال** به Redis می‌سازیم و اسمش رو می‌ذاریم `client` (یعنی «مشتری» یا «کلاینت»). از این به بعد با `client` با Redis حرف می‌زنیم. </span>|
| <span dir='ltr'>`host="localhost"`</span> |<span dir='rtl'> آدرس سروری که Redis روش اجراست. `localhost` یعنی «همین کامپیوتر خودم». اگه Redis روی سرور دیگه‌ای بود، آدرسش رو می‌نوشتیم. </span>|
| <span dir='ltr'>`port=6379`</span> |<span dir='rtl'> شماره **پورت**. هر برنامه‌ای روی کامپیوتر یه شماره پورت داره (مثل شماره درِ خونه). Redis به‌طور پیش‌فرض پورت `6379` رو استفاده می‌کنه. </span>|
| <span dir='ltr'>`decode_responses=True`</span> |<span dir='rtl'> به‌طور پیش‌فرض، Redis داده‌ها رو به‌صورت **بایت** برمی‌گردونه (مثل <span dir='ltr'>`b'Hello'`</span>). با `True` می‌گیم خودکار به **متن** تبدیل کنه (بشه <span dir='ltr'>`'Hello'`</span>). این‌طوری کار باهاش راحت‌تره. </span>|
| <span dir='ltr'>`try:`</span> |<span dir='rtl'> شروع یه بلوک **try/except**. یعنی «سعی کن این کارها رو انجام بدی، اگه خطایی پیش اومد، برو توی except». </span>|
| <span dir='ltr'>`response = client.ping()`</span> |<span dir='rtl'> دستور `PING` رو به Redis می‌فرستیم. Redis اگه زنده باشه، `PONG` (که پایتون به `True` تبدیلش می‌کنه) برمی‌گردونه. نتیجه توی متغیر `response` ذخیره می‌شه. </span>|
| <span dir='ltr'>`print(f"Connected to Redis: {response}")`</span> |<span dir='rtl'> پیام موفقیت رو چاپ می‌کنیم. <span dir='ltr'>`f"..."`</span> یعنی f-string — یه متن که می‌تونه متغیرها رو داخلش جای‌گذاری کنه. <span dir='ltr'>`{response}`</span> جای مقدار متغیر `response` قرار می‌گیره. </span>|
| <span dir='ltr'>`except redis.ConnectionError as exc:`</span> |<span dir='rtl'> اگه خطای **اتصال** به Redis پیش اومد (مثلاً Redis در حال اجرا نیست)، این بلوک اجرا می‌شه. `as exc` یعنی «خطا رو توی متغیر `exc` نگه دار تا بتونم پیامش رو ببینم». </span>|
| <span dir='ltr'>`print(f"Could not connect to Redis: {exc}")`</span> |<span dir='rtl'> پیام خطا رو با جزئیاتش چاپ می‌کنیم. </span>|
| <span dir='ltr'>`print("Make sure Redis is running on localhost:6379.")`</span> |<span dir='rtl'> یه راهنمایی ساده به کاربر می‌دیم. </span>|
| <span dir='ltr'>`raise SystemExit(1) from exc`</span> |<span dir='rtl'> برنامه رو با کد خروج `1` (یعنی خطا) متوقف می‌کنیم. <span dir='ltr'>`raise SystemExit(1)`</span> یعنی «برنامه رو ببند با کد خطا». `from exc` یعنی «خطای اصلی رو هم به‌عنوان علت ذخیره کن». </span>|
| <span dir='ltr'>`if __name__ == "__main__":`</span> |<span dir='rtl'> یه استاندارد پایتون. یعنی «اگه این فایل **مستقیماً** اجرا شد (نه اینکه از فایل دیگه import شد)، این بلوک رو اجرا کن». </span>|
| <span dir='ltr'>`main()`</span> |<span dir='rtl'> تابع `main` رو صدا می‌زنیم تا اجرا بشه. </span>|

</div>

**نتیجه اجرا:** `Connected to Redis: True`

---

### فایل `basic_operations.py`

```python
import redis

def main() -> None:
    """Demonstrate the basic Redis operations we'll rely on later."""
    client = redis.Redis(host="localhost", port=6379, decode_responses=True)

    # 1. Simple key-value (String)
    client.set("greeting", "Hello, Redis!")
    print(f"greeting       = {client.get('greeting')}")

    # 2. Atomic counter (INCR)
    client.delete("visits")
    for _ in range(3):
        client.incr("visits")
    print(f"visits         = {client.get('visits')}")

    # 3. Delete a key
    client.delete("greeting")
    print(f"greeting after delete = {client.get('greeting')}")

    # 4. Key with expiry (TTL)
    client.setex("temp_key", 10, "expires_in_10_seconds")
    print(f"temp_key       = {client.get('temp_key')}")
    print(f"temp_key TTL   = {client.ttl('temp_key')} seconds")

if __name__ == "__main__":
    main()
```

**این فایل چه کار می‌کنه؟** پنج عمل اصلی Redis رو نشون می‌ده: **<span dir='ltr'>SET</span>، <span dir='ltr'>GET</span>، <span dir='ltr'>INCR</span>، <span dir='ltr'>DELETE</span>، <span dir='ltr'>EXPIRE</span>**. این‌ها پایه‌ی تمام کارهای بعدی‌ان.

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | توضیح کامل |
|----|------------|
| <span dir='ltr'>`import redis`</span> |<span dir='rtl'> پکیج `redis` رو وارد می‌کنیم. (تکرار عمدی از فایل قبلی — تکرار باعث تثبیت می‌شه.) </span>|
| <span dir='ltr'>`def main() -> None:`</span> |<span dir='rtl'> تابع `main` رو تعریف می‌کنیم که ورودی و خروجی نداره. </span>|
| <span dir='ltr'>`"""Demonstrate..."""`</span> |<span dir='rtl'> Docstring — توضیح انسانی، اجرا نمی‌شه. </span>|
| <span dir='ltr'>`client = redis.Redis(...)`</span> |<span dir='rtl'> همون شیء اتصال به Redis که قبلاً ساختیم. <span dir='ltr'>`host="localhost"`</span> یعنی همین کامپیوتر، `port=6379` شماره پورت پیش‌فرض، `decode_responses=True` یعنی داده‌ها به متن تبدیل بشن. </span>|
| <span dir='ltr'>`# 1. Simple key-value (String)`</span> |<span dir='rtl'> کامنت. با `#` شروع می‌شه و پایتون نادیده می‌گیره. فقط برای خوندن انسانه. </span>|
| <span dir='ltr'>`client.set("greeting", "Hello, Redis!")`</span> |<span dir='rtl'> دستور `SET` به Redis: کلید `greeting` رو با مقدار <span dir='ltr'>`Hello, Redis!`</span> ذخیره کن. مثل نوشتن روی تخته وایت‌برد. </span>|
| <span dir='ltr'>`print(f"greeting = {client.get('greeting')}")`</span> |<span dir='rtl'> دستور `GET` به Redis: مقدار کلید `greeting` رو بده. نتیجه رو چاپ می‌کنیم. </span>|
| <span dir='ltr'>`client.delete("visits")`</span> |<span dir='rtl'> کلید `visits` رو حذف می‌کنیم (اگه قبلاً وجود داشت). این‌طوری هر بار اجرا، شمارنده از صفر شروع می‌شه. </span>|
| <span dir='ltr'>`for _ in range(3):`</span> |<span dir='rtl'> یه حلقه که ۳ بار اجرا می‌شه. `range(3)` اعداد ۰، ۱، ۲ رو تولید می‌کنه. `_` یعنی «این متغیر برام مهم نیست، فقط حلقه بچرخه». </span>|
| <span dir='ltr'>`client.incr("visits")`</span> |<span dir='rtl'> دستور `INCR` به Redis: مقدار کلید `visits` رو **۱ واحد** زیاد کن. اگه کلید وجود نداشته باشه، از صفر شروع می‌کنه و ۱ می‌شه. **نکته مهم:** این عمل **اتمیک** است — یعنی اگه دو نفر همزمان اجراش کنن، مقدار درست زیاد می‌شه (بدون race condition). </span>|
| <span dir='ltr'>`print(f"visits = {client.get('visits')}")`</span> |<span dir='rtl'> مقدار جدید `visits` رو می‌خونیم و چاپ می‌کنیم. باید `3` باشه. </span>|
| <span dir='ltr'>`client.delete("greeting")`</span> |<span dir='rtl'> کلید `greeting` رو حذف می‌کنیم. </span>|
| <span dir='ltr'>`print(f"greeting after delete = {client.get('greeting')}")`</span> |<span dir='rtl'> سعی می‌کنیم کلید حذف‌شده رو بخونیم. <span dir='ltr'>Redis</span> `None` برمی‌گردونه (یعنی «چیزی نیست»). </span>|
| <span dir='ltr'>`client.setex("temp_key", 10, "expires_in_10_seconds")`</span> |<span dir='rtl'> `SETEX` = SET + EXpire. کلید `temp_key` رو با مقدار `expires_in_10_seconds` ذخیره کن، ولی **بعد از ۱۰ ثانیه خودکار حذفش کن**. این پایه‌ی **کش کردن** است. </span>|
| <span dir='ltr'>`print(f"temp_key = {client.get('temp_key')}")`</span> |<span dir='rtl'> مقدار کلید رو می‌خونیم. هنوز حذف نشده. </span>|
| <span dir='ltr'>`print(f"temp_key TTL = {client.ttl('temp_key')} seconds")`</span> |<span dir='rtl'> `TTL` یعنی Time To Live — «چقدر دیگه زنده می‌مونه». عدد ثانیه‌های باقی‌مونده رو برمی‌گردونه (بین ۰ تا ۱۰). </span>|
| <span dir='ltr'>`if __name__ == "__main__":`</span> |<span dir='rtl'> اگه فایل مستقیماً اجرا شد، این بلوک اجرا بشه. (تکرار عمدی از فایل قبلی.) </span>|
| <span dir='ltr'>`main()`</span> |<span dir='rtl'> تابع `main` رو صدا بزن. </span>|

</div>

---

### فایل `queue_demo.py`

```python
import redis

QUEUE_NAME = "email_queue"

def main() -> None:
    """Build a queue with Redis, push 5 jobs, then process them all."""
    client = redis.Redis(host="localhost", port=6379, decode_responses=True)

    client.delete(QUEUE_NAME)

    users = ["Ali", "Sara", "Reza", "Maryam", "Hossein"]
    for user in users:
        job = f"send_email:{user}"
        client.lpush(QUEUE_NAME, job)
        print(f"Queued: {job}")

    print(f"\nQueue length: {client.llen(QUEUE_NAME)}")
    print(f"Raw contents: {client.lrange(QUEUE_NAME, 0, -1)}")

    print("\nProcessing...")
    while True:
        job = client.rpop(QUEUE_NAME)
        if job is None:
            print("Queue is empty.")
            break
        print(f"Processing: {job}")

if __name__ == "__main__":
    main()
```

**این فایل چه کار می‌کنه؟** یه صف داخل Redis می‌سازه، ۵ تسک اضافه می‌کنه، و بعد یکی‌یکی پردازششون می‌کنه. این **قلب** پروژه است.

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | توضیح کامل |
|----|------------|
| <span dir='ltr'>`import redis`</span> |<span dir='rtl'> پکیج `redis` رو وارد می‌کنیم. (تکرار عمدی.) </span>|
| <span dir='ltr'>`QUEUE_NAME = "email_queue"`</span> |<span dir='rtl'> یه **ثابت** تعریف می‌کنیم. اسم صف ما `email_queue` است. چرا ثابت؟ چون اگه بخوایم اسم رو عوض کنیم، فقط یه جا عوض می‌کنیم. اسم ثابت‌ها در پایتون **با حروف بزرگ** نوشته می‌شه. </span>|
| <span dir='ltr'>`def main() -> None:`</span> |<span dir='rtl'> تابع اصلی. (تکرار عمدی.) </span>|
| <span dir='ltr'>`"""Build a queue..."""`</span> |<span dir='rtl'> Docstring. </span>|
| <span dir='ltr'>`client = redis.Redis(...)`</span> |<span dir='rtl'> اتصال به Redis. <span dir='ltr'>`host="localhost"`</span> (همین کامپیوتر)، `port=6379` (پورت پیش‌فرض)، `decode_responses=True` (تبدیل بایت به متن). </span>|
| <span dir='ltr'>`client.delete(QUEUE_NAME)`</span> |<span dir='rtl'> صف قبلی رو پاک می‌کنیم تا از صفر شروع کنیم. `delete` کلید رو حذف می‌کنه. اگه وجود نداشته باشه، خطا نمی‌ده. </span>|
| <span dir='ltr'>`users = [...]`</span> |<span dir='rtl'> لیست ۵ کاربر می‌سازیم. <span dir='ltr'>`[...]`</span> یعنی لیست. </span>|
| <span dir='ltr'>`for user in users:`</span> |<span dir='rtl'> یه حلقه که روی هر کاربر می‌چرخه. </span>|
| <span dir='ltr'>`job = f"send_email:{user}"`</span> |<span dir='rtl'> برای هر کاربر یه متن تسک می‌سازیم. <span dir='ltr'>`f"..."`</span> یعنی f-string — متغیر `user` رو جای‌گذاری می‌کنه. مثلاً `send_email:Ali`. </span>|
| <span dir='ltr'>`client.lpush(QUEUE_NAME, job)`</span> |<span dir='rtl'> <span dir='ltr'>**LPUSH**</span> = Left PUSH. تسک رو به **سمت چپ** لیست اضافه می‌کنه. `QUEUE_NAME` کلید لیست، `job` مقدار. Redis لیست رو مثل یه صف آدم‌ها در نظر می‌گیره. </span>|
| <span dir='ltr'>`print(f"Queued: {job}")`</span> |<span dir='rtl'> پیام اضافه شدن رو چاپ می‌کنیم. </span>|
| <span dir='ltr'>`print(f"\nQueue length: {client.llen(QUEUE_NAME)}")`</span> |<span dir='rtl'> <span dir='ltr'>`LLEN`</span> = List LENgth. تعداد آیتم‌های صف رو برمی‌گردونه. <span dir='ltr'>`\n`</span> یعنی «برو خط بعد». </span>|
| <span dir='ltr'>`print(f"Raw contents: {client.lrange(QUEUE_NAME, 0, -1)}")`</span> |<span dir='rtl'> <span dir='ltr'>`LRANGE`</span> = List RANGE. محتوای لیست رو برمی‌گردونه. <span dir='ltr'>`0, -1`</span> یعنی از ایندکس ۰ تا آخرین (‎-1 یعنی آخر). </span>|
| <span dir='ltr'>`print("\nProcessing...")`</span> |<span dir='rtl'> پیام «شروع پردازش» رو چاپ کن. </span>|
| <span dir='ltr'>`while True:`</span> |<span dir='rtl'> یه حلقه **بی‌پایان**. تا زمانی که `break` نزنیم ادامه می‌ده. </span>|
| <span dir='ltr'>`job = client.rpop(QUEUE_NAME)`</span> |<span dir='rtl'> <span dir='ltr'>**RPOP**</span> = Right POP. تسک رو از **سمت راست** لیست برمی‌داره و حذف می‌کنه. اگه لیست خالی باشه، `None` برمی‌گردونه. </span>|
| <span dir='ltr'>`if job is None:`</span> |<span dir='rtl'> اگه خالی بود (هیچ تسکی نمونده)... </span>|
| <span dir='ltr'>`print("Queue is empty.")`</span> |<span dir='rtl'> ...پیام چاپ کن... </span>|
| <span dir='ltr'>`break`</span> |<span dir='rtl'> ...و از حلقه بیرون بیا. </span>|
| <span dir='ltr'>`print(f"Processing: {job}")`</span> |<span dir='rtl'> اگه تسک بود، پردازشش کن (فعلاً فقط چاپ). </span>|
| <span dir='ltr'>`if __name__ == "__main__":`</span> |<span dir='rtl'> اجرای مستقیم. (تکرار عمدی.) </span>|
| <span dir='ltr'>`main()`</span> |<span dir='rtl'> صدا زدن تابع. </span>|

</div>

**نکته‌ی کلیدی — چرا LPUSH + RPOP = FIFO؟**

تصور کن یه لیست داری:

<div align='right' dir='rtl'>

<span dir='rtl'>۱. <span dir='ltr'>`LPUSH A`</span> ← لیست می‌شه <span dir='ltr'>`[A]`</span> (A از چپ اضافه شد).</span> <br>
<span dir='rtl'>۲. <span dir='ltr'>`LPUSH B`</span> ← لیست می‌شه <span dir='ltr'>`[B, A]`</span> (B از چپ اضافه شد، A هل داده شد راست).</span> <br>
<span dir='rtl'>۳. <span dir='ltr'>`LPUSH C`</span> ← لیست می‌شه <span dir='ltr'>`[C, B, A]`</span>.</span> <br>
<span dir='rtl'>۴. حالا <span dir='ltr'>`RPOP`</span> ← از راست برمی‌داره: **A**. لیست می‌شه <span dir='ltr'>`[C, B]`</span>.</span> <br>
<span dir='rtl'>۵. <span dir='ltr'>`RPOP`</span> ← **B**. لیست می‌شه <span dir='ltr'>`[C]`</span>.</span> <br>
<span dir='rtl'>۶. <span dir='ltr'>`RPOP`</span> ← **C**. لیست می‌شه <span dir='ltr'>`[]`</span>.</span> <br>

</div>

**نتیجه:** اضافه شدن <span dir='ltr'>A</span>، <span dir='ltr'>B</span>، <span dir='ltr'>C</span> ← برداشتن <span dir='ltr'>A</span>، <span dir='ltr'>B</span>، <span dir='ltr'>C</span>. **دقیقاً FIFO.**

---

### فایل `producer.py`

```python
import sys
import time

import redis

QUEUE_NAME = "email_queue"

def main() -> None:
    """Add jobs to the queue. Optional CLI arg = custom job name."""
    client = redis.Redis(host="localhost", port=6379, decode_responses=True)

    if len(sys.argv) > 1:
        job = " ".join(sys.argv[1:])
        client.lpush(QUEUE_NAME, job)
        print(f"Queued: {job}")
    else:
        for user in ["Ali", "Sara", "Reza", "Maryam", "Hossein"]:
            job = f"send_email:{user}"
            client.lpush(QUEUE_NAME, job)
            print(f"Queued: {job}")
            time.sleep(0.3)

    print(f"Queue length: {client.llen(QUEUE_NAME)}")

if __name__ == "__main__":
    main()
```

**این فایل چه کار می‌کنه؟** یه **Producer** (تولیدکننده) است. تسک‌ها رو به صف اضافه می‌کنه. می‌تونه ۵ تسک پیش‌فرض اضافه کنه یا هر چیزی که توی خط فرمان بهش بدی.

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | توضیح کامل |
|----|------------|
| <span dir='ltr'>`import sys`</span> |<span dir='rtl'> `sys` یه پکیج داخلی پایتونه که با **آرگومان‌های خط فرمان** کار می‌کنه. مثلاً وقتی `python producer.py my_task` می‌زنی، `my_task` توی `sys.argv` ذخیره می‌شه. </span>|
| <span dir='ltr'>`import time`</span> |<span dir='rtl'> `time` برای `sleep` کردن (توقف) لازمه. </span>|
| <span dir='ltr'>`import redis`</span> |<span dir='rtl'> پکیج Redis. (تکرار عمدی.) </span>|
| <span dir='ltr'>`QUEUE_NAME = "email_queue"`</span> |<span dir='rtl'> اسم صف. همون اسمی که Consumer هم استفاده می‌کنه. </span>|
| <span dir='ltr'>`def main() -> None:`</span> |<span dir='rtl'> تابع اصلی. (تکرار عمدی.) </span>|
| <span dir='ltr'>`"""Add jobs to the queue..."""`</span> |<span dir='rtl'> Docstring. </span>|
| <span dir='ltr'>`client = redis.Redis(...)`</span> |<span dir='rtl'> اتصال به Redis. (تکرار عمدی.) </span>|
| <span dir='ltr'>`if len(sys.argv) > 1:`</span> |<span dir='rtl'> `sys.argv` یه لیسته. <span dir='ltr'>`sys.argv[0]`</span> اسم فایله (مثلاً `producer.py`). اگه <span dir='ltr'>`len > 1`</span>، یعنی کاربر یه آرگومان اضافه داده. </span>|
| <span dir='ltr'>`job = " ".join(sys.argv[1:])`</span> |<span dir='rtl'> همه آرگومان‌های از ایندکس ۱ به بعد رو با فاصله به هم می‌چسبونه. مثلاً <span dir='ltr'>`python producer.py send email to ali`</span> ← <span dir='ltr'>`"send email to ali"`</span>. </span>|
| <span dir='ltr'>`client.lpush(QUEUE_NAME, job)`</span> |<span dir='rtl'> تسک رو به صف اضافه می‌کنه. </span>|
| <span dir='ltr'>`print(f"Queued: {job}")`</span> |<span dir='rtl'> پیام چاپ می‌کنه. </span>|
| <span dir='ltr'>`else:`</span> |<span dir='rtl'> اگه آرگومانی ندادی، این بلوک اجرا می‌شه (حالت پیش‌فرض). </span>|
| <span dir='ltr'>`for user in [...]:`</span> |<span dir='rtl'> روی ۵ کاربر پیش‌فرض حلقه می‌زنه. </span>|
| <span dir='ltr'>`job = f"send_email:{user}"`</span> |<span dir='rtl'> متن تسک رو می‌سازه. </span>|
| <span dir='ltr'>`client.lpush(QUEUE_NAME, job)`</span> |<span dir='rtl'> به صف اضافه می‌کنه. </span>|
| <span dir='ltr'>`print(f"Queued: {job}")`</span> |<span dir='rtl'> پیام چاپ می‌کنه. </span>|
| <span dir='ltr'>`time.sleep(0.3)`</span> |<span dir='rtl'> ۰.۳ ثانیه صبر می‌کنه. چرا؟ که وقتی Consumer رو در ترمینال دیگه نگاه می‌کنی، تسک‌ها یکی‌یکی پردازش بشن و بتونی ببینی. اگه این نبود، همه همزمان وارد صف می‌شدن و دیدنش سخت می‌شد. </span>|
| <span dir='ltr'>`print(f"Queue length: {client.llen(QUEUE_NAME)}")`</span> |<span dir='rtl'> طول صف رو بعد از اضافه کردن همه چاپ می‌کنه. </span>|
| <span dir='ltr'>`if __name__ == "__main__":`</span> |<span dir='rtl'> (تکرار عمدی.) </span>|
| <span dir='ltr'>`main()`</span> |<span dir='rtl'> صدا زدن تابع. </span>|

</div>

---

### فایل `consumer.py`

```python
import time

import redis

QUEUE_NAME = "email_queue"

def process_job(job: str) -> None:
    """Pretend to do the work."""
    print(f"Processing: {job}")
    time.sleep(1)
    print(f"Done:       {job}")

def main() -> None:
    """Block on BRPOP and process every incoming job."""
    client = redis.Redis(host="localhost", port=6379, decode_responses=True)
    print(f"Consumer listening on '{QUEUE_NAME}' ...")

    while True:
        result = client.brpop(QUEUE_NAME, timeout=5)
        if result is None:
            print("No jobs for 5 seconds. Still listening ...")
            continue
        _, job = result
        process_job(job)

if __name__ == "__main__":
    main()
```

**این فایل چه کار می‌کنه؟** یه **Consumer** (مصرف‌کننده) است. مدام به صف نگاه می‌کنه. هر تسکی که اومد، برمی‌داره و پردازش می‌کنه.

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | توضیح کامل |
|----|------------|
| <span dir='ltr'>`import time`</span> |<span dir='rtl'> برای `sleep` کردن. </span>|
| <span dir='ltr'>`import redis`</span> |<span dir='rtl'> پکیج Redis. (تکرار عمدی.) </span>|
| <span dir='ltr'>`QUEUE_NAME = "email_queue"`</span> |<span dir='rtl'> اسم صف. باید **دقیقاً** با اسم صف Producer یکی باشه، وگرنه Consumer نمی‌تونه تسک‌ها رو ببینه. </span>|
| <span dir='ltr'>`def process_job(job: str) -> None:`</span> |<span dir='rtl'> یه تابع جدا برای پردازش. `job: str` یعنی ورودی از نوع رشته، <span dir='ltr'>`-> None`</span> یعنی خروجی نداره. جدا کردن پردازش از منطق صف، کد رو تمیزتر می‌کنه. </span>|
| <span dir='ltr'>`"""Pretend to do the work."""`</span> |<span dir='rtl'> Docstring. </span>|
| <span dir='ltr'>`print(f"Processing: {job}")`</span> |<span dir='rtl'> پیام شروع پردازش. </span>|
| <span dir='ltr'>`time.sleep(1)`</span> |<span dir='rtl'> ۱ ثانیه صبر می‌کنه. این شبیه‌ساز کار واقعیه (مثلاً ارسال واقعی ایمیل). </span>|
| <span dir='ltr'>`print(f"Done:       {job}")`</span> |<span dir='rtl'> پیام اتمام. </span>|
| <span dir='ltr'>`def main() -> None:`</span> |<span dir='rtl'> تابع اصلی. (تکرار عمدی.) </span>|
| <span dir='ltr'>`"""Block on BRPOP..."""`</span> |<span dir='rtl'> Docstring. </span>|
| <span dir='ltr'>`client = redis.Redis(...)`</span> |<span dir='rtl'> اتصال به Redis. (تکرار عمدی.) </span>|
| <span dir='ltr'>`print(f"Consumer listening on '{QUEUE_NAME}' ...")`</span> |<span dir='rtl'> پیام «آماده‌ام و گوش می‌دم». </span>|
| <span dir='ltr'>`while True:`</span> |<span dir='rtl'> حلقه بی‌پایان — Consumer همیشه فعاله. </span>|
| <span dir='ltr'>`result = client.brpop(QUEUE_NAME, timeout=5)`</span> |<span dir='rtl'> <span dir='ltr'>**BRPOP**</span> = Blocking Right POP. مثل `RPOP`، ولی اگه صف خالی باشه، **مسدود می‌شه** و منتظر می‌مونه تا تسکی بیاد. `timeout=5` یعنی «حداکثر ۵ ثانیه صبر کن، اگه چیزی نیومد، `None` برگردون». این خیلی مهمه: `BRPOP` هیچ CPU مصرف نمی‌کنه وقتی منتظره. </span>|
| <span dir='ltr'>`if result is None:`</span> |<span dir='rtl'> اگه ۵ ثانیه گذشت و چیزی نیومد... </span>|
| <span dir='ltr'>`print("No jobs for 5 seconds. Still listening ...")`</span> |<span dir='rtl'> ...پیام بده... </span>|
| <span dir='ltr'>`continue`</span> |<span dir='rtl'> ...و برگرد به ابتدای حلقه (یعنی دوباره `BRPOP` بزن). </span>|
| <span dir='ltr'>`_, job = result`</span> |<span dir='rtl'> `BRPOP` یه تاپل برمی‌گردونه: <span dir='ltr'>`(key, value)`</span>. `_` یعنی «کلید رو نمی‌خوام» (زیرخط یه عادت برای «این متغیر مهم نیست»). `job` مقدار تسک رو می‌گیره. </span>|
| <span dir='ltr'>`process_job(job)`</span> |<span dir='rtl'> تابع پردازش رو صدا بزن. </span>|
| <span dir='ltr'>`if __name__ == "__main__":`</span> |<span dir='rtl'> (تکرار عمدی.) </span>|
| <span dir='ltr'>`main()`</span> |<span dir='rtl'> صدا زدن تابع. </span>|

</div>

**نکته مهم — چرا `BRPOP` و نه `RPOP`؟**
اگه از `RPOP` استفاده می‌کردیم، Consumer باید توی یه حلقه مدام چک می‌کرد «تسک هست؟ نیست؟ هست؟ نیست؟» — این کار **CPU رو می‌سوزونه**. `BRPOP` به Redis می‌گه «منتظر بمون تا تسکی بیاد، بعدش بیدارم کن» — این کار **هیچ CPU مصرف نمی‌کنه**.

---

## 🧠 بخش ۵: مفاهیم کلیدی (تکرار برای تثبیت)

مهم‌ترین نکات این درس:

<div align='right' dir='rtl'>

<span dir='rtl'>1. **Redis یه برنامه است که داده‌ها رو در RAM نگه می‌داره.** سریع، ولی موقت.</span> <br>
<span dir='rtl'>2. **Redis دیتابیس نیست.** روی دیسک ذخیره نمی‌کنه. اگه برنامه کرش کنه، ممکنه داده‌ها از بین برن.</span> <br>
<span dir='rtl'>3. **صف = خط انتظار.** کارها از یه طرف وارد و از طرف دیگه خارج می‌شن.</span> <br>
<span dir='rtl'>4. **LPUSH + RPOP = FIFO.** اضافه از چپ، برداشتن از راست ← اول‌ورودی اول‌خروجی.</span> <br>
<span dir='rtl'>5. **BRPOP مسدودشونده است.** تا تسکی نیاد منتظر می‌مونه، بدون مصرف CPU.</span> <br>
<span dir='rtl'>6. **Producer–Consumer الگوی پایه‌ی همه‌ی صف‌هاست.** Producer می‌ریزه، Consumer برمی‌داره.</span> <br>
<span dir='rtl'>7. **Celery دقیقاً همین الگو رو پیاده می‌کنه** — با کلی قابلیت اضافه (<span dir='ltr'>retry</span>، <span dir='ltr'>status</span>، <span dir='ltr'>scheduling</span>، ...).</span> <br>

</div>

---

## 🔴 بخش ۶: این پروژه چه چیزی رو حل نمی‌کنه؟

تو الان یه صف کارآمد داری! ولی ببین اگه دنیای واقعی پیچیده بشه چه اتفاقی می‌افته:

<div align='center' dir='rtl'>

| مشکل دنیای واقعی | این پروژه چه کار می‌کنه |
|------------------|--------------------------|
|<span dir='rtl'> Consumer وسط کار کرش کنه </span>|<span dir='rtl'> ❌ تسک برای همیشه گم می‌شه </span>|
|<span dir='rtl'> یه تسک شکست بخوره </span>|<span dir='rtl'> ❌ هیچ retry خودکاری نداره </span>|
|<span dir='rtl'> ۱۰ Consumer موازی بخوای </span>|<span dir='rtl'> ❌ باید دستی ۱۰ ترمینال باز کنی </span>|
|<span dir='rtl'> وضعیت هر تسک رو بخوای </span>|<span dir='rtl'> ❌ اصلاً پیگیری نمی‌شه </span>|
|<span dir='rtl'> تسک زمان‌بندی‌شده بخوای </span>|<span dir='rtl'> ❌ هیچ scheduler نداره </span>|
|<span dir='rtl'> تسک فوری رو به صف سریع‌تر بفرستی </span>|<span dir='rtl'> ❌ باید خودت پیاده کنی </span>|
|<span dir='rtl'> تسک‌های شکست‌خورده رو ببینی </span>|<span dir='rtl'> ❌ باید خودت پیاده کنی </span>|

</div>

هر کدوم از این ❌ها توسط **Celery** حل می‌شه. از درس ۳ شروع می‌کنیم.

---

## ⏭ جلسه بعد

**درس ۳ — راه‌اندازی Celery در پروژه جنگو**

فایل: `fa/03-celery-setup-in-django/README.md`

همه‌ی آنچه این‌جا یاد گرفتی رو با Celery ساده‌تر و حرفه‌ای‌تر می‌کنیم.

**قبل از جلسه بعد:** اگه تونستی، پروژه `projects/02-what-is-redis` رو یه بار دیگه از صفر بساز و کدهاش رو **خودت تایپ کن** (کپی نکن). تکرار، مطالب رو عمیق توی ذهنت جا می‌کنه.
