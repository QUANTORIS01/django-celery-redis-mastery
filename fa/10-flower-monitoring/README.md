<div align='right' dir='rtl'>

[🇬🇧 English](/en/10-flower-monitoring/README.md)

</div>

# درس ۱۰ — مانیتورینگ تسک‌ها با Flower

## 🎯 هدف این درس

در پایان این درس:

<div align='right' dir='rtl'>

<span dir='rtl'>• می‌فهمی **مانیتورینگ** چیست و چرا حیاتی است.</span> <br>
<span dir='rtl'>• با **Flower** آشنا می‌شوی — داشبورد وب برای دیدن زنده‌ی صف‌ها، Workerها، و تسک‌ها.</span> <br>
<span dir='rtl'>• یاد می‌گیری چطور Flower را با **احراز هویت (basic auth)** راه‌اندازی کنی.</span> <br>
<span dir='rtl'>• با **`celery inspect`** و **`celery control`** آشنا می‌شوی — ابزارهای خط فرمان.</span> <br>
<span dir='rtl'>• **خط‌به‌خط** کدهای پروژه ۱۰ را کامل می‌فهمی.</span> <br>

</div>

**پیش‌نیاز:** این درس را بعد از درس ۹ بخوان.

---

## 📖 بخش ۱: مانیتورینگ چیست؟ (با یک مثال روزمره)

### داستان یک بیمارستان

تصور کن یک بیمارستان بزرگ داری. صدها بیمار، ده‌ها پزشک، چندین اتاق عمل. حالا تصور کن **هیچ‌کس نمی‌داند** چه خبر است:

<p dir='rtl'>
• کدام پزشک در حال عمل است؟ <br>
• چند بیمار در اورژانس منتظرند؟ <br>
• کدام اتاق عمل خالی است؟ <br>
• بیمار دیروز که عمل شد، حالش چطور است؟
</p>

**این بیمارستان بدون مانیتورینگ، در چند ساعت فروپاشی می‌شود.**

**راه‌حل بیمارستان حرفه‌ای:** یک **اتاق کنترل مرکزی** با چند نمایشگر بزرگ:

<p dir='rtl'>
• نمایشگر اول: لیست پزشکان و وضعیت هر کدام (آزاد، در حال عمل، استراحت) <br>
• نمایشگر دوم: لیست بیماران اورژانس و مدت انتظارشان <br>
• نمایشگر سوم: وضعیت اتاق‌های عمل (خالی، پر، در حال تمیزکاری) <br>
• نمایشگر چهارم: آمار روزانه (تعداد عمل‌ها، میانگین زمان، خطاها)
</p>

با یک نگاه به این اتاق، مدیر بیمارستان می‌فهمد **همه‌چیز خوب است یا نه**.

### همین مشکل در Celery

تا درس ۹، برای دیدن وضعیت سیستم فقط دو راه داشتی:

**راه اول — لاگ ترمینال:** به هر ترمینال Worker نگاه کنی و ببینی چه تسک‌هایی اجرا می‌شن. **مشکل:** اگر ۱۰ Worker داشته باشی، باید ۱۰ ترمینال را نگاه کنی. غیرممکن.

**راه دوم — دیتابیس:** بروی توی جدول‌های <span dir='ltr'>`Payment`</span>، <span dir='ltr'>`FailedTask`</span> و ... را ببینی. **مشکل:** فقط دیتای ذخیره‌شده را می‌بینی، نه وضعیت لحظه‌ای سیستم.

<div align='right' dir='rtl'>

### <span dir='rtl'>Flower — اتاق کنترل Celery</span>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>**Flower** همان اتاق کنترل است. یک **داشبورد وب** که در یک صفحه به تو نشان می‌دهد:</span>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>• **کدام Workerها آنلاین‌اند؟** (نه، مثلاً ۳ تا Worker داری، هر سه زنده‌اند؟)</span> <br>
<span dir='rtl'>• **چه صف‌هایی وجود دارند و چقدر شلوغ‌اند؟**</span> <br>
<span dir='rtl'>• **الان چه تسک‌هایی در حال اجرا هستند؟**</span> <br>
<span dir='rtl'>• **کدام تسک‌ها موفق شدند و کدام شکست خوردند؟**</span> <br>
<span dir='rtl'>• **هر تسک چقدر طول کشیده؟** (که بفهمی کند است یا سریع)</span> <br>

</div>

### چرا این حیاتی است؟

**سناریوی واقعی:** ساعت ۳ صبح، تیم پشتیبانی زنگ می‌زند: «گزارش‌های شبانه تولید نشدند!»

<div align='right' dir='rtl'>

<span dir='rtl'>• **بدون Flower:** مهندس باید برود سرور، لاگ‌های ۱۰ فایل را باز کند، دستی grep کند، شاید هم ساعت‌ها وقت ببرد.</span> <br>
<span dir='rtl'>• **با Flower:** مهندس Flower را باز می‌کند، می‌بیند صف `reports` شلوغ است، Worker مربوطه `offline` شده، و ۵۰ تسک در `RETRY` گیر کردند. **در ۳۰ ثانیه مشکل را می‌فهمد.**</span> <br>

</div>

**این تفاوت بین یک تیم حرفه‌ای و یک تیم آماتور است.**

---

## 📖 بخش ۲: نصب Flower

<div align='right' dir='rtl'>

### <span dir='rtl'>Flower چیست؟</span>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>**Flower** یک پکیج پایتونی جدا از Celery است. کدش داخل Celery نیست، بلکه یک پکیج مستقل است که با Celery ارتباط برقرار می‌کند.</span>

</div>

**چرا جدا؟** چون داشبورد وب نیاز به وب‌سرور (Tornado) دارد که در Celery نیست. با جدا کردن، حجم Celery سبک می‌ماند و کسانی که Flower نمی‌خواهند، مجبور به نصبش نیستند.

### نصب با pip

```bash
pip install flower
```

**تشریح:**

<div align='center' dir='rtl'>

| بخش | معنی به فارسی |
|-----|----------------|
| <span dir='ltr'>`pip`</span> |<span dir='rtl'> ابزار نصب پکیج‌های پایتون. </span>|
| <span dir='ltr'>`install`</span> |<span dir='rtl'> «نصب کن». </span>|
| <span dir='ltr'>`flower`</span> |<span dir='rtl'> اسم پکیج. </span>|

</div>

### نصب با requirements.txt

بهتر است Flower را داخل `requirements.txt` بنویسی تا در همه‌ی محیط‌ها نصب شود:

```text
flower==2.0.1
```

**تشریح:**

<div align='center' dir='rtl'>

| بخش | معنی به فارسی |
|-----|----------------|
| <span dir='ltr'>`flower==2.0.1`</span> |<span dir='rtl'> «Flower، دقیقاً نسخه ۲.۰.۱ نصب کن». دو مساوی (`==`) یعنی دقیقاً این نسخه و نه نسخه‌ی دیگر. </span>|

</div>

**نکته:** اگر نسخه‌ی ۲.۰.۱ نصب نشد (مثلاً سازگاری با پایتون تو نداشت)، از `flower>=2.0` استفاده کن. این یعنی «۲.۰ یا بالاتر».

---

## 📖 بخش ۳: راه‌اندازی Flower

### دستور ساده

```bash
celery -A config flower
```

**تشریح:**

<div align='center' dir='rtl'>

| بخش | معنی به فارسی |
|-----|----------------|
| <span dir='ltr'>`celery`</span> |<span dir='rtl'> ابزار خط فرمان Celery. </span>|
| <span dir='ltr'>`-A config`</span> |<span dir='rtl'> «شیء `app` را از ماژول `config` پیدا کن». </span>|
| <span dir='ltr'>`flower`</span> |<span dir='rtl'> زیردستور شروع Flower. </span>|

</div>

با این دستور، Flower روی پورت `5555` بالا می‌آید. در مرورگر برو به `http://localhost:5555` و داشبورد را ببین.

### پورت دلخواه

اگر پورت ۵۵۵۵ اشغال است یا می‌خواهی پورت دیگری بدهی:

```bash
celery -A config flower --port=8080
```

**تشریح:**

<div align='center' dir='rtl'>

| بخش | معنی به فارسی |
|-----|----------------|
| <span dir='ltr'>`--port=8080`</span> |<span dir='rtl'> «روی پورت ۸۰۸۰ اجرا کن». </span>|

</div>

### احراز هویت با basic auth

**مشکل امنیتی:** بدون احراز هویت، هر کسی که به سرور دسترسی دارد می‌تواند Flower را باز کند و اطلاعات حساس را ببیند. حتی می‌تواند تسک‌ها را لغو کند یا Workerها را خاموش کند.

**راه‌حل:** Basic Auth — یک نام کاربری و رمز ساده.

```bash
celery -A config flower --port=5555 --basic_auth=admin:admin123
```

**تشریح:**

<div align='center' dir='rtl'>

| بخش | معنی به فارسی |
|-----|----------------|
| <span dir='ltr'>`--basic_auth=admin:admin123`</span> |<span dir='rtl'> «احراز هویت با نام کاربری `admin` و رمز `admin123` فعال کن». علامت `:` بین نام کاربری و رمز است. </span>|

</div>

### ورود به Flower با basic auth

وقتی basic auth فعال است، مرورگر هنگام باز کردن `http://localhost:5555` باید یک **پنجره‌ی ورود** نشان دهد. اگر نداد (که روی بعضی مرورگرها یا با بعضی افزونه‌ها پیش می‌آید)، این روش جایگزین را استفاده کن:

```text
http://admin:admin123@localhost:5555/
```

**تشریح:**

<div align='center' dir='rtl'>

| بخش | معنی به فارسی |
|-----|----------------|
| <span dir='ltr'>`admin:admin123@`</span> |<span dir='rtl'> «نام کاربری و رمز را داخل URL بگذار». مرورگر این‌ها را می‌خواند و به‌طور خودکار هدر `Authorization` را می‌فرستد. </span>|

</div>

**نکته:** روی production، هرگز از این روش استفاده نکن — نام کاربری و رمز در تاریخچه‌ی مرورگر و لاگ‌های سرور ذخیره می‌شود. این فقط برای توسعه و تست است.

---

## 📖 بخش ۴: داشبورد Flower — چه چیزی می‌بینی؟

### تب Workers

اولین تب مهم. در این تب لیست همه‌ی Workerها را می‌بینی. برای هر Worker:

<div align='right' dir='rtl'>

<span dir='rtl'>• **نام:** مثلاً <span dir='ltr'>`worker_default@DESKTOP-ABC`</span></span> <br>
<span dir='rtl'>• **وضعیت:** `Online` (زنده) یا `Offline` (خاموش)</span> <br>
<span dir='rtl'>• **Concurrency:** چند تسک همزمان می‌تواند اجرا کند</span> <br>
<span dir='rtl'>• **Active Queues:** کدام صف‌ها را گوش می‌دهد</span> <br>
<span dir='rtl'>• **آمار:** چند تسک از شروع اجرا کرده، چند تا موفق، چند تا ناموفق</span> <br>

</div>

**نکته‌ی مهم:** در Flower 2.x، تب جداگانه‌ای به اسم «Queues» وجود ندارد. صف‌ها داخل جزئیات هر Worker (زیر `Active Queues`) دیده می‌شوند. اگر روی نام Worker کلیک کنی، جزئیات کامل باز می‌شود.

### تب Tasks

دومین تب مهم. لیست همه‌ی تسک‌های اجراشده (اخیر) را می‌بینی. برای هر تسک:

<div align='right' dir='rtl'>

<span dir='rtl'>• **Name:** اسم کامل تسک (مثلاً <span dir='ltr'>`tasks.tasks.process_order`</span>)</span> <br>
<span dir='rtl'>• **UUID:** شناسه‌ی یکتای تسک</span> <br>
<span dir='rtl'>• **State:** وضعیت (<span dir='ltr'>`PENDING`</span>, <span dir='ltr'>`STARTED`</span>, <span dir='ltr'>`SUCCESS`</span>, <span dir='ltr'>`FAILURE`</span>, <span dir='ltr'>`RETRY`</span>)</span> <br>
<span dir='rtl'>• **args:** آرگومان‌هایی که به تسک پاس داده شد</span> <br>
<span dir='rtl'>• **Worker:** کدام Worker اجرایش کرد</span> <br>
<span dir='rtl'>• **Runtime:** چقدر طول کشید (ثانیه)</span> <br>

</div>

**نکته‌ی جادویی:** روی هر تسک کلیک کنی، صفحه‌ی جزئیات کامل باز می‌شود با تمام اطلاعات: زمان دریافت، زمان شروع، زمان پایان، نتیجه، خطا (اگر ناموفق بود)، و حتی مسیر کامل اجرا.

### تب Broker

سومین تب. اطلاعات اتصال به Redis (یا هر Broker دیگری) را نشان می‌دهد:

<p dir='rtl'>
• آدرس Broker <br>
• تعداد صف‌ها <br>
• آمار کلی
</p>

### تب Monitor

تب پایش زنده. نمودارهایی که در زمان واقعی به‌روز می‌شوند:

<p dir='rtl'>
• تعداد تسک‌ها در ثانیه <br>
• تعداد موفق/ناموفق <br>
• بار Workerها
</p>

**کاربرد:** وقتی یک مشکل وجود دارد، این نمودارها فوراً نشان می‌دهند.

---

## 📖 بخش ۵: `celery inspect` — پرسیدن از Workerها از خط فرمان

<div align='right' dir='rtl'>

### <span dir='rtl'>inspect چیست؟</span>

</div>

گاهی نمی‌خواهی داشبورد وب باز کنی — مثلاً در یک اسکریپت خودکار، یا SSH به سرور. **`celery inspect`** ابزار خط فرمان است که مستقیماً از Workerها سؤال می‌پرسد.

<div align='right' dir='rtl'>

### <span dir='rtl'>`inspect active` — تسک‌های در حال اجرا</span>

</div>

```bash
celery -A config inspect active
```

**تشریح:**

<div align='center' dir='rtl'>

| بخش | معنی به فارسی |
|-----|----------------|
| <span dir='ltr'>`inspect`</span> |<span dir='rtl'> «بپرس». </span>|
| <span dir='ltr'>`active`</span> |<span dir='rtl'> «تسک‌های در حال اجرا را بپرس». </span>|

</div>

**نتیجه:**

```
-> worker_default@DESKTOP: OK
    - empty -
-> worker_reports@DESKTOP: OK
    - empty -

2 nodes online.
```

یعنی هر دو Worker جواب دادند و هیچ تسکی در حال اجرا نیست.

<div align='right' dir='rtl'>

### <span dir='rtl'>`inspect stats` — آمار کامل</span>

</div>

```bash
celery -A config inspect stats
```

**تشریح:**

<div align='center' dir='rtl'>

| بخش | معنی به فارسی |
|-----|----------------|
| <span dir='ltr'>`stats`</span> |<span dir='rtl'> «آمار کامل را بده». </span>|

</div>

**نتیجه:** یک دیکشنری بزرگ با اطلاعات هر Worker:

<p dir='rtl'>
• پیکربندی Broker <br>
• Concurrency <br>
• Prefetch count <br>
• تعداد تسک‌های اجراشده به تفکیک نام <br>
• Uptime (چند ثانیه از شروع گذشته)
</p>

<div align='right' dir='rtl'>

### <span dir='rtl'>`inspect registered` — تسک‌های ثبت‌شده</span>

</div>

```bash
celery -A config inspect registered
```

**تشریح:**

<div align='center' dir='rtl'>

| بخش | معنی به فارسی |
|-----|----------------|
| <span dir='ltr'>`registered`</span> |<span dir='rtl'> «چه تسک‌هایی ثبت شده‌اند؟» </span>|

</div>

**نتیجه:**

```
-> worker_default@DESKTOP: OK
    * tasks.tasks.generate_report
    * tasks.tasks.process_order
    * tasks.tasks.send_email
-> worker_reports@DESKTOP: OK
    * tasks.tasks.generate_report
    * tasks.tasks.process_order
    * tasks.tasks.send_email
```

**نکته‌ی مهم:** هر Worker **همه‌ی** تسک‌ها را می‌شناسد، ولی فقط تسک‌هایی که به صفش می‌آید را اجرا می‌کند.

---

## 📖 بخش ۶: `celery control` — فرستادن دستور به Workerها

<div align='right' dir='rtl'>

### <span dir='rtl'>control چیست؟</span>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>`celery inspect` **سؤال می‌پرسد**. `celery control` **دستور می‌دهد**.</span>

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'>`control shutdown` — خاموش کردن همه</span>

</div>

```bash
celery -A config control shutdown
```

**تشریح:**

<div align='center' dir='rtl'>

| بخش | معنی به فارسی |
|-----|----------------|
| <span dir='ltr'>`control`</span> |<span dir='rtl'> «دستور بفرست». </span>|
| <span dir='ltr'>`shutdown`</span> |<span dir='rtl'> «همه‌ی Workerها را خاموش کن». </span>|

</div>

**نکته روی ویندوز:** ممکن است پیام `No nodes replied within time constraint` بگیری. **این طبیعی است** — روی ویندوز با `solo` pool، پاسخ broadcast به موقع برنمی‌گردد. **ولی دستور رسیده است.** در لاگ Worker می‌بینی:

```
Got shutdown from remote
```

<div align='right' dir='rtl'>

### <span dir='rtl'>`control rate_limit` — محدود کردن نرخ</span>

</div>

```bash
celery -A config control rate_limit tasks.tasks.process_order 10/m
```

**تشریح:**

<div align='center' dir='rtl'>

| بخش | معنی به فارسی |
|-----|----------------|
| <span dir='ltr'>`rate_limit`</span> |<span dir='rtl'> «نرخ اجرا را محدود کن». </span>|
| <span dir='ltr'>`tasks.tasks.process_order`</span> |<span dir='rtl'> «برای این تسک». </span>|
| <span dir='ltr'>`10/m`</span> |<span dir='rtl'> «حداکثر ۱۰ بار در دقیقه». </span>|

</div>

---

## 🧪 بخش ۷: تشریح خط‌به‌خط کدهای پروژه ۱۰

قبل از شروع:

> **این بخش، قلب درس است.** هر خط را با دقت توضیح می‌دهم. حتی اگر تا حالا یه خط پایتون هم ننوشته باشی، باید بفهمی چرا این خط اونجاست.

---

### 🔹 فایل `requirements.txt` — لیست پکیج‌ها

```text
Django==5.0.6
celery==5.4.0
redis>=6.1.0
packaging==24.2
flower==2.0.1
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`Django==5.0.6`</span> |<span dir='rtl'> «جنگو، دقیقاً ۵.۰.۶». دو مساوی یعنی «این نسخه و نه نسخه‌ی دیگر». </span>|
| <span dir='ltr'>`celery==5.4.0`</span> |<span dir='rtl'> «سلری، دقیقاً ۵.۴.۰». </span>|
| <span dir='ltr'>`redis>=6.1.0`</span> |<span dir='rtl'> «کلاینت ردیس، حداقل ۶.۱.۰». <span dir='ltr'>`>=`</span> یعنی «این یا بالاتر». چون `kombu` به ۶.۱.۰ یا بالاتر نیاز دارد. </span>|
| <span dir='ltr'>`packaging==24.2`</span> |<span dir='rtl'> «کتابخانه کوچک برای مقایسه‌ی نسخه‌ها». </span>|
| <span dir='ltr'>**`flower==2.0.1`**</span> |<span dir='rtl'> **«Flower، دقیقاً نسخه ۲.۰.۱».** این همان پکیج داشبورد مانیتورینگ است. **این خط جدیدترین خط این فایل است — در درس‌های قبل نبود.** </span>|

</div>

**یادآوری از درس‌های قبل:** این فایل مثل **لیست خرید** است. `pip install -r requirements.txt` این لیست را می‌خواند و همه را نصب می‌کند. تکرار عمدی — این مفهوم در درس‌های ۳، ۴، ۵، ۶، ۷، ۸، ۹ هم بود.

---

### 🔹 فایل `config/celery.py` — مغز Celery

```python
import os
from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

app = Celery("config")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

app.conf.broker_connection_retry_on_startup = True
```

**این فایل چه کار می‌کند؟**  
**مغز Celery** است. بدون این فایل، Celery نمی‌داند تنظیمات کجاست، تسک‌ها کجا هستند، و چطور باید به Broker وصل شود.

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`import os`</span> |<span dir='rtl'> «ابزار `os` را بیاور». <span dir='ltr'>`os`</span> = Operating System (سیستم‌عامل). کارش دسترسی به **متغیرهای محیطی** است. **مثال روزمره:** مثل یک دفترچه که هر برنامه‌ای بتواند در آن یادداشت بخواند. </span>|
| <span dir='ltr'>`from celery import Celery`</span> |<span dir='rtl'> «از پکیج `celery`، فقط کلاس `Celery` را بیاور». `from X import Y` یعنی «از X، چیز Y را بیاور». این کلاس، قالب سیستم ماست. </span>|
| <span dir='ltr'>`os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")`</span> |<span dir='rtl'> **حیاتی‌ترین خط.** به پایتون می‌گوید: «اگر کسی از قبل نگفته فایل تنظیمات جنگو کجاست، از `config.settings` استفاده کن». **چرا؟** چون Celery **قبل از** جنگو بالا می‌آید و نمی‌داند تنظیمات کجاست. `setdefault` یعنی «اگر از قبل تنظیم شده، دست نزن». **مثال روزمره:** مثل اینکه قبل از رفتن به مهمانی، آدرس را به راننده بدهی. </span>|
| <span dir='ltr'>`app = Celery("config")`</span> |<span dir='rtl'> «یک نمونه از Celery بساز، اسمش را بگذار `app`». <span dir='ltr'>`"config"`</span> فقط یک نام است (معمولاً اسم پوشه پروژه). از این به بعد، هر جا Celery لازم باشد، از `app` استفاده می‌کنیم. </span>|
| <span dir='ltr'>`app.config_from_object("django.conf:settings", namespace="CELERY")`</span> |<span dir='rtl'> «تنظیماتت را از فایل تنظیمات جنگو بخوان، ولی فقط کلیدهایی که با <span dir='ltr'>`CELERY_`</span> شروع می‌شوند». یعنی `CELERY_BROKER_URL` را می‌بیند، ولی `SECRET_KEY` را نه. **مثال:** مثل کارمندی که فقط نامه‌های با مهر خاص را باز می‌کند. </span>|
| <span dir='ltr'>`app.autodiscover_tasks()`</span> |<span dir='rtl'> «خودت برو در همه‌ی اپ‌های نصب‌شده (مثل `tasks`)، دنبال `tasks.py` بگرد و تسک‌ها را ثبت کن». **بدون این خط، Celery تسک‌ها را نمی‌شناسد.** </span>|
| <span dir='ltr'>`app.conf.broker_connection_retry_on_startup = True`</span> |<span dir='rtl'> «اگر Worker در شروع نتوانست به Redis وصل شود، به جای کرش، دوباره تلاش کن». </span>|

</div>

**تکرار عمدی از درس‌های ۳ تا ۹:** این فایل در همه‌ی پروژه‌ها یکسان است. یاد گرفتنش = یاد گرفتن برای همه پروژه‌ها.

---

### 🔹 فایل `config/__init__.py` — کلید روشن کردن Celery

```python
from .celery import app as celery_app

__all__ = ("celery_app",)
```

**این فایل چه کار می‌کند؟**  
**تضمین می‌کند که Celery از همان لحظه‌ی اول بالا آمدن جنگو لود شود.** بدون این، Celery هرگز لود نمی‌شود.

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from .celery import app as celery_app`</span> |<span dir='rtl'> «از فایل `celery.py` در همین پوشه، شیء `app` را بیاور و اسمش را بگذار `celery_app`». نقطه (`.`) یعنی «همین پوشه». `as` یعنی «با این اسم جدید صدایش کن». </span>|
| <span dir='ltr'>`__all__ = ("celery_app",)`</span> |<span dir='rtl'> یک متغیر استاندارد پایتون. می‌گوید: «وقتی کسی از این ماژول <span dir='ltr'>`import *`</span> کرد، فقط این اسم را بیاور». **این خط تضمین می‌کند جنگو در همان لحظه‌ی اول بالا آمدن، این فایل را اجرا کند** و Celery لود شود. </span>|

</div>

**چرا اینجا و نه جای دیگر؟** تصور کن جنگو یک ساختمان است. وقتی ساختمان روشن می‌شود، **قبل از هر چیز** فایل <span dir='ltr'>`__init__.py`</span> پوشه `config` اجرا می‌شود. ما از این فرصت استفاده می‌کنیم و Celery را همین‌جا روشن می‌کنیم.

---

### 🔹 فایل `config/settings.py` — تنظیمات Celery و صف‌ها

**تغییر ۱:** <span dir='ltr'>`"tasks",`</span> را به `INSTALLED_APPS` اضافه کن.

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`"tasks",`</span> |<span dir='rtl'> «ای جنگو، یک اپ جدید به اسم `tasks` داریم. لطفاً راهش بینداز». بدون این خط، جنگو اپ را نمی‌شناسد و Celery فایل `tasks.py` داخلش را پیدا نمی‌کند. </span>|

</div>

**تغییر ۲:** در انتهای فایل:

```python
# ===== Celery Base =====
CELERY_BROKER_URL = "redis://localhost:6379/0"
CELERY_RESULT_BACKEND = "redis://localhost:6379/1"
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = "Asia/Tehran"
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True

# ===== Queues =====
from kombu import Queue

CELERY_TASK_QUEUES = (
    Queue("default"),
    Queue("reports"),
)
CELERY_TASK_DEFAULT_QUEUE = "default"

# ===== Task Routing =====
CELERY_TASK_ROUTES = {
    "tasks.tasks.process_order": {"queue": "default"},
    "tasks.tasks.send_email": {"queue": "default"},
    "tasks.tasks.generate_report": {"queue": "reports"},
}

# ===== Reliability =====
CELERY_WORKER_PREFETCH_MULTIPLIER = 1
CELERY_TASK_TRACK_STARTED = True
CELERY_RESULT_EXPIRES = 3600

# ===== Flower =====
FLOWER_BASIC_AUTH = "admin:admin123"
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`CELERY_BROKER_URL = "redis://localhost:6379/0"`</span> |<span dir='rtl'> «آدرس صف: ردیس، همین کامپیوتر، پورت ۶۳۷۹، دیتابیس ۰». <span dir='ltr'>Redis</span> 16 دیتابیس داخلی دارد (۰ تا ۱۵). از ۰ برای صف استفاده می‌کنیم. </span>|
| <span dir='ltr'>`CELERY_RESULT_BACKEND = "redis://localhost:6379/1"`</span> |<span dir='rtl'> «آدرس نتیجه: همان ردیس، دیتابیس ۱». جدا از صف تا با هم قاطی نشوند. </span>|
| <span dir='ltr'>`CELERY_ACCEPT_CONTENT = ["json"]`</span> |<span dir='rtl'> «فقط JSON قبول کن». JSON یک فرمت متنی ساده و امن است. برخلاف `pickle` که می‌تواند کد مخرب اجرا کند. **لایه امنیتی.** </span>|
| <span dir='ltr'>`CELERY_TASK_SERIALIZER = "json"`</span> |<span dir='rtl'> «تسک‌ها با JSON بسته‌بندی شوند». </span>|
| <span dir='ltr'>`CELERY_RESULT_SERIALIZER = "json"`</span> |<span dir='rtl'> «نتایج با JSON ذخیره شوند». </span>|
| <span dir='ltr'>`CELERY_TIMEZONE = "Asia/Tehran"`</span> |<span dir='rtl'> «منطقه زمانی: تهران». </span>|
| <span dir='ltr'>`CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True`</span> |<span dir='rtl'> «اگر Worker در شروع به Redis وصل نشد، دوباره تلاش کن». </span>|
| <span dir='ltr'>`from kombu import Queue`</span> |<span dir='rtl'> «ابزار `Queue` را از `kombu` بیاور». برای تعریف صف لازم است. </span>|
| <span dir='ltr'>**`CELERY_TASK_QUEUES = (`**</span> |<span dir='rtl'> **«لیست صف‌ها را تعریف کن».** </span>|
| <span dir='ltr'>`Queue("default"),`</span> |<span dir='rtl'> «صف `default` برای تسک‌های عادی». </span>|
| <span dir='ltr'>`Queue("reports"),`</span> |<span dir='rtl'> «صف `reports` برای گزارش‌ها». </span>|
| <span dir='ltr'>`)`</span> |<span dir='rtl'> پایان تاپل. </span>|
| <span dir='ltr'>`CELERY_TASK_DEFAULT_QUEUE = "default"`</span> |<span dir='rtl'> «اگر تسکی صف مشخص نکرد، به `default` بفرست». </span>|
| <span dir='ltr'>**`CELERY_TASK_ROUTES = {`**</span> |<span dir='rtl'> **«دفترچه مسیریابی».** </span>|
| <span dir='ltr'>`"tasks.tasks.process_order": {"queue": "default"},`</span> |<span dir='rtl'> «تسک `process_order` ← صف `default`». </span>|
| <span dir='ltr'>`"tasks.tasks.send_email": {"queue": "default"},`</span> |<span dir='rtl'> «تسک `send_email` ← صف `default`». </span>|
| <span dir='ltr'>`"tasks.tasks.generate_report": {"queue": "reports"},`</span> |<span dir='rtl'> «تسک `generate_report` ← صف `reports`». **این تسک کند است، پس صف جدا دارد.** </span>|
| <span dir='ltr'>`}`</span> |<span dir='rtl'> پایان دیکشنری. </span>|
| <span dir='ltr'>`CELERY_WORKER_PREFETCH_MULTIPLIER = 1`</span> |<span dir='rtl'> «هر Worker فقط یک تسک در لحظه بردارد». برای پرداخت و کارهای حساس حیاتی. </span>|
| <span dir='ltr'>`CELERY_TASK_TRACK_STARTED = True`</span> |<span dir='rtl'> «وضعیت `STARTED` را فعال کن». </span>|
| <span dir='ltr'>`CELERY_RESULT_EXPIRES = 3600`</span> |<span dir='rtl'> «نتایج بعد از ۱ ساعت منقضی شوند». جلوگیری از پر شدن Redis. </span>|
| <span dir='ltr'>`FLOWER_BASIC_AUTH = "admin:admin123"`</span> |<span dir='rtl'> «نام کاربری و رمز <span dir='ltr'>Flower: `admin` / `admin123`</span>». Flower این متغیر را می‌خواند. **روی production باید رمز قوی و HTTPS داشته باشی.** </span>|

</div>

**تکرار عمدی از درس‌های ۸ و ۹:** <span dir='ltr'>`CELERY_TASK_QUEUES`</span>، <span dir='ltr'>`CELERY_TASK_ROUTES`</span>، و صف‌ها همه در درس‌های قبل توضیح داده شدند. تکرار برای تثبیت.

---

### 🔹 فایل `config/urls.py` — مسیرهای اصلی

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("tasks/", include("tasks.urls")),
]
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from django.contrib import admin`</span> |<span dir='rtl'> «پنل مدیریت جنگو». </span>|
| <span dir='ltr'>`from django.urls import path, include`</span> |<span dir='rtl'> «`path` برای تعریف مسیر، `include` برای وارد کردن URLهای اپ دیگر». </span>|
| <span dir='ltr'>`path("admin/", admin.site.urls)`</span> |<span dir='rtl'> «<span dir='ltr'>`/admin/`</span> ← پنل مدیریت». </span>|
| <span dir='ltr'>`path("tasks/", include("tasks.urls"))`</span> |<span dir='rtl'> «<span dir='ltr'>`/tasks/`</span> ← برو توی `tasks/urls.py`». </span>|

</div>

---

### 🔹 فایل `tasks/apps.py`

```python
from django.apps import AppConfig


class TasksConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "tasks"
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from django.apps import AppConfig`</span> |<span dir='rtl'> «کلاس پایه‌ی تنظیمات اپ». </span>|
| <span dir='ltr'>`class TasksConfig(AppConfig):`</span> |<span dir='rtl'> «یک کلاس تنظیمات برای اپ `tasks` تعریف کن». <span dir='ltr'>`(AppConfig)`</span> یعنی «از AppConfig ارث می‌برد». </span>|
| <span dir='ltr'>`default_auto_field = "django.db.models.BigAutoField"`</span> |<span dir='rtl'> «نوع پیش‌فرض کلید اصلی: عدد بزرگ خودکار». استاندارد جنگوی ۳.۲ به بعد. </span>|
| <span dir='ltr'>`name = "tasks"`</span> |<span dir='rtl'> «اسم این اپ `tasks` است». باید با اسم پوشه یکی باشد. </span>|

</div>

**نکته:** در این پروژه، `apps.py` ساده است — هیچ <span dir='ltr'>`ready()`</span> و signal handler ای نداریم (برخلاف درس ۹ که برای DLQ لازم داشتیم). این نکته مهم است: **هر پروژه فقط چیزهایی را دارد که لازم دارد.**

---

### 🔹 فایل `tasks/tasks.py` — سه تسک

```python
import random
import time

from celery import shared_task


@shared_task(bind=True, autoretry_for=(Exception,), max_retries=2, retry_backoff=True)
def process_order(self, order_id):
    print(f"[ORDER] Processing order #{order_id}...")
    time.sleep(2)
    if random.random() < 0.2:
        raise Exception(f"Order #{order_id} failed: payment gateway timeout")
    print(f"[ORDER] Order #{order_id} completed.")
    return {"order_id": order_id, "status": "completed"}


@shared_task(bind=True, autoretry_for=(Exception,), max_retries=2, retry_backoff=True)
def send_email(self, email):
    print(f"[EMAIL] Sending email to {email}...")
    time.sleep(1)
    print(f"[EMAIL] Email sent to {email}.")
    return {"email": email, "status": "sent"}


@shared_task(bind=True, autoretry_for=(Exception,), max_retries=2, retry_backoff=True)
def generate_report(self, report_type):
    print(f"[REPORT] Generating {report_type} report...")
    time.sleep(3)
    print(f"[REPORT] {report_type} report generated.")
    return {"report_type": report_type, "status": "generated"}
```

**این فایل چه کار می‌کند؟**  
سه **تسک** تعریف می‌کند:

<div align='right' dir='rtl'>

<span dir='rtl'>• **`process_order`:** پردازش سفارش (۲ ثانیه، ۲۰٪ خطا)</span> <br>
<span dir='rtl'>• **`send_email`:** ارسال ایمیل (۱ ثانیه)</span> <br>
<span dir='rtl'>• **`generate_report`:** تولید گزارش (۳ ثانیه)</span> <br>

</div>

این سه تسک شبیه‌سازی کارهای واقعی یک فروشگاه اینترنتی هستند.

**تشریح خط به خط:**

**قسمت importها:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`import random`</span> |<span dir='rtl'> «ابزار تولید اعداد تصادفی». <span dir='ltr'>`random.random()`</span> عددی بین ۰ و ۱ برمی‌گرداند. برای شبیه‌سازی خطای تصادفی. </span>|
| <span dir='ltr'>`import time`</span> |<span dir='rtl'> «ابزار زمان». `time.sleep(2)` یعنی «۲ ثانیه صبر کن». برای شبیه‌سازی زمان واقعی. </span>|
| <span dir='ltr'>`from celery import shared_task`</span> |<span dir='rtl'> «دکوراتور `shared_task` را از `celery` بیاور». دکوراتور یعنی «ابزاری که روی تابع سوار می‌شود و رفتارش را تغییر می‌دهد». این دکوراتور، تابع پایتون را به **تسک Celery** تبدیل می‌کند. </span>|

</div>

**تسک `process_order`:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`@shared_task(bind=True, autoretry_for=(Exception,), max_retries=2, retry_backoff=True)`</span> |<span dir='rtl'> **دکوراتور تسک.** پارامترها: <br><span dir='rtl'>• `bind=True` یعنی «اولین پارامتر تابع `self` می‌شود» (به `self.request` دسترسی دارد).</span> <br><span dir='rtl'>• <span dir='ltr'>`autoretry_for=(Exception,)`</span> یعنی «هر خطایی رخ دهد، retry کن». <span dir='ltr'>`(Exception,)`</span> یک تاپل تک‌عضوی است — **کاما حیاتی است**، وگرنه پایتون فکر می‌کند فقط پرانتز است.</span> <br><span dir='rtl'>• `max_retries=2` یعنی «حداکثر ۲ بار retry».</span> <br><span dir='rtl'>• `retry_backoff=True` یعنی «بین تلاش‌ها فاصله بگذار» (<span dir='ltr'>۰s</span> ← <span dir='ltr'>۲s</span> ← <span dir='ltr'>۴s</span>).</span> </span>|
| <span dir='ltr'>`def process_order(self, order_id):`</span> |<span dir='rtl'> «تابع `process_order` تعریف کن». `self` به خاطر `bind=True`. <span dir='ltr'>`order_id`</span> ورودی. </span>|
| <span dir='ltr'>`print(f"[ORDER] Processing order #{order_id}...")`</span> |<span dir='rtl'> «چاپ کن: <span dir='ltr'>`[ORDER] Processing order #1234...`</span>». <span dir='ltr'>`f"..."`</span> f-string — متغیرها را داخل رشته جای‌گذاری می‌کند. <span dir='ltr'>`{order_id}`</span> مقدار متغیر را می‌گذارد. </span>|
| <span dir='ltr'>`time.sleep(2)`</span> |<span dir='rtl'> «۲ ثانیه صبر کن». شبیه‌سازی زمان پردازش واقعی. </span>|
| <span dir='ltr'>`if random.random() < 0.2:`</span> |<span dir='rtl'> «اگر عدد تصادفی کمتر از ۰.۲ بود» (یعنی ۲۰٪ مواقع). </span>|
| <span dir='ltr'>`raise Exception(f"Order #{order_id} failed: payment gateway timeout")`</span> |<span dir='rtl'> «یک خطا raise کن». `raise` یعنی «خطا بده». `Exception` پایه‌ی همه‌ی خطاهای پایتون است. این خطا باعث retry می‌شود. </span>|
| <span dir='ltr'>`print(f"[ORDER] Order #{order_id} completed.")`</span> |<span dir='rtl'> «اگر به این خط رسیدیم، یعنی موفق شدیم. چاپ کن: `[ORDER] Order #1234 completed.`». </span>|
| <span dir='ltr'>`return {"order_id": order_id, "status": "completed"}`</span> |<span dir='rtl'> «نتیجه را برگردان». یک دیکشنری با دو کلید. این نتیجه در Result Backend ذخیره می‌شود. </span>|

</div>

**تسک `send_email`:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`@shared_task(bind=True, autoretry_for=(Exception,), max_retries=2, retry_backoff=True)`</span> |<span dir='rtl'> **دکوراتور مثل بالا.** هر سه تسک از الگوی یکسان استفاده می‌کنند. </span>|
| <span dir='ltr'>`def send_email(self, email):`</span> |<span dir='rtl'> «تابع `send_email` تعریف کن». ورودی: `email` (آدرس ایمیل). </span>|
| <span dir='ltr'>`print(f"[EMAIL] Sending email to {email}...")`</span> |<span dir='rtl'> «چاپ کن: شروع ارسال ایمیل». </span>|
| <span dir='ltr'>`time.sleep(1)`</span> |<span dir='rtl'> «۱ ثانیه صبر کن». </span>|
| <span dir='ltr'>`print(f"[EMAIL] Email sent to {email}.")`</span> |<span dir='rtl'> «چاپ کن: ایمیل ارسال شد». </span>|
| <span dir='ltr'>`return {"email": email, "status": "sent"}`</span> |<span dir='rtl'> «نتیجه را برگردان». </span>|

</div>

**تسک `generate_report`:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`@shared_task(bind=True, autoretry_for=(Exception,), max_retries=2, retry_backoff=True)`</span> |<span dir='rtl'> **دکوراتور مثل بالا.** </span>|
| <span dir='ltr'>`def generate_report(self, report_type):`</span> |<span dir='rtl'> «تابع `generate_report` تعریف کن». ورودی: `report_type` (نوع گزارش، مثلاً <span dir='ltr'>`"daily"`</span>). </span>|
| <span dir='ltr'>`print(f"[REPORT] Generating {report_type} report...")`</span> |<span dir='rtl'> «چاپ کن: شروع تولید گزارش». </span>|
| <span dir='ltr'>`time.sleep(3)`</span> |<span dir='rtl'> «۳ ثانیه صبر کن» (کندتر از بقیه، چون گزارش سنگین‌تر است). </span>|
| <span dir='ltr'>`print(f"[REPORT] {report_type} report generated.")`</span> |<span dir='rtl'> «چاپ کن: گزارش تولید شد». </span>|
| <span dir='ltr'>`return {"report_type": report_type, "status": "generated"}`</span> |<span dir='rtl'> «نتیجه را برگردان». </span>|

</div>

**تکرار عمدی از درس‌های ۴، ۵، ۹:** <span dir='ltr'>`@shared_task`</span>، <span dir='ltr'>`bind=True`</span>، <span dir='ltr'>`autoretry_for`</span>، <span dir='ltr'>`max_retries`</span>، <span dir='ltr'>`retry_backoff`</span> — همه‌ی این‌ها در درس‌های قبل توضیح داده شدند. تکرار برای تثبیت.

---

### 🔹 فایل `tasks/views.py` — ویوها

```python
import random

from django.http import JsonResponse
from django.shortcuts import render, redirect

from .tasks import process_order, send_email, generate_report


def random_order_id():
    return random.randint(1000, 9999)


def dashboard(request):
    if request.method == "POST":
        action = request.POST.get("action")

        if action == "order":
            order_id = random_order_id()
            process_order.delay(order_id)
        elif action == "email":
            send_email.delay("customer@example.com")
        elif action == "report":
            generate_report.delay("daily")
        elif action == "bulk":
            for i in range(10):
                process_order.delay(random_order_id())

        return redirect("dashboard")

    return render(request, "tasks/dashboard.html")


def health(request):
    return JsonResponse({"status": "ok"})
```

**تشریح خط به خط:**

**قسمت importها:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`import random`</span> |<span dir='rtl'> «ابزار اعداد تصادفی». `random.randint(1000, 9999)` یک عدد تصادفی بین ۱۰۰۰ و ۹۹۹۹ برمی‌گرداند. </span>|
| <span dir='ltr'>`from django.http import JsonResponse`</span> |<span dir='rtl'> «کلاس `JsonResponse` برای برگرداندن پاسخ JSON». </span>|
| <span dir='ltr'>`from django.shortcuts import render, redirect`</span> |<span dir='rtl'> «`render` = نمایش قالب، `redirect` = انتقال به آدرس دیگر». </span>|
| <span dir='ltr'>`from .tasks import process_order, send_email, generate_report`</span> |<span dir='rtl'> «سه تسک را از فایل `tasks.py` همین پوشه بیاور». نقطه (`.`) یعنی «همین پوشه». </span>|

</div>

**تابع کمکی `random_order_id`:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`def random_order_id():`</span> |<span dir='rtl'> «یک تابع تعریف کن به اسم `random_order_id` که هیچ ورودی نمی‌گیرد». </span>|
| <span dir='ltr'>`return random.randint(1000, 9999)`</span> |<span dir='rtl'> «یک عدد تصادفی بین ۱۰۰۰ و ۹۹۹۹ برگردان». `randint` یعنی «عدد صحیح تصادفی». </span>|

</div>

**ویو `dashboard`:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`def dashboard(request):`</span> |<span dir='rtl'> «ویو داشبورد تعریف کن». `request` شیء درخواست HTTP است. </span>|
| <span dir='ltr'>`if request.method == "POST":`</span> |<span dir='rtl'> «اگر کاربر فرم فرستاده (POST)». اگر GET بود (فقط باز کردن صفحه)، این بلوک اجرا نمی‌شود. </span>|
| <span dir='ltr'>`action = request.POST.get("action")`</span> |<span dir='rtl'> «مقدار فیلد `action` را از فرم بخوان». `action` یعنی «کدام دکمه کلیک شد». </span>|
| <span dir='ltr'>`if action == "order":`</span> |<span dir='rtl'> «اگر دکمه‌ی `order` کلیک شد...». </span>|
| <span dir='ltr'>`order_id = random_order_id()`</span> |<span dir='rtl'> «یک شماره سفارش تصادفی بگیر». </span>|
| <span dir='ltr'>`process_order.delay(order_id)`</span> |<span dir='rtl'> **«تسک `process_order` را به صف بفرست».** <span dir='ltr'>`.delay()`</span> بلافاصله برمی‌گردد، منتظر اجرا نمی‌ماند. </span>|
| <span dir='ltr'>`elif action == "email":`</span> |<span dir='rtl'> «وگرنه اگر دکمه‌ی `email` کلیک شد...». </span>|
| <span dir='ltr'>`send_email.delay("customer@example.com")`</span> |<span dir='rtl'> «تسک `send_email` را با آدرس ایمیل به صف بفرست». </span>|
| <span dir='ltr'>`elif action == "report":`</span> |<span dir='rtl'> «وگرنه اگر دکمه‌ی `report` کلیک شد...». </span>|
| <span dir='ltr'>`generate_report.delay("daily")`</span> |<span dir='rtl'> «تسک `generate_report` را با نوع `daily` به صف بفرست». </span>|
| <span dir='ltr'>`elif action == "bulk":`</span> |<span dir='rtl'> «وگرنه اگر دکمه‌ی `bulk` کلیک شد...». </span>|
| <span dir='ltr'>`for i in range(10):`</span> |<span dir='rtl'> «یک حلقه که ۱۰ بار اجرا شود». `range(10)` اعداد ۰ تا ۹ را تولید می‌کند. </span>|
| <span dir='ltr'>`process_order.delay(random_order_id())`</span> |<span dir='rtl'> «هر بار یک تسک `process_order` با شماره تصادفی به صف بفرست». نتیجه: ۱۰ تسک. </span>|
| <span dir='ltr'>`return redirect("dashboard")`</span> |<span dir='rtl'> «کاربر را به داشبورد برگردان». <span dir='ltr'>`"dashboard"`</span> اسم داخلی URL است که در `urls.py` تعریف کردیم. </span>|
| <span dir='ltr'>`return render(request, "tasks/dashboard.html")`</span> |<span dir='rtl'> «اگر GET بود، قالب داشبورد را نمایش بده». </span>|

</div>

**ویو `health`:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`def health(request):`</span> |<span dir='rtl'> «ویو `health` تعریف کن». این ویو برای تست سلامت سیستم است (که مثلاً Flower یا هر ابزار مانیتورینگ دیگری بتواند آن را چک کند). </span>|
| <span dir='ltr'>`return JsonResponse({"status": "ok"})`</span> |<span dir='rtl'> «یک پاسخ JSON برگردان: <span dir='ltr'>`{"status": "ok"}`</sapn>». </span>|

</div>

**تکرار عمدی از درس‌های ۳ تا ۹:** الگوی <span dir='ltr'>`if request.method == "POST"`</sapn>، <span dir='ltr'>`.delay()`</sapn>، <span dir='ltr'>`redirect`</sapn>، <span dir='ltr'>`render`</sapn> — همه در درس‌های قبل توضیح داده شدند. تکرار برای تثبیت.

---

### 🔹 فایل `tasks/urls.py`

```python
from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("health/", views.health, name="health"),
]
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from django.urls import path`</span> |<span dir='rtl'> «تابع `path` برای تعریف مسیر». </span>|
| <span dir='ltr'>`from . import views`</span> |<span dir='rtl'> «ماژول `views` همین پوشه». </span>|
| <span dir='ltr'>`urlpatterns = [`</span> |<span dir='rtl'> «لیست مسیرها». اسمش مهم است — جنگو دقیقاً دنبال لیستی با این اسم می‌گردد. </span>|
| <span dir='ltr'>`path("", views.dashboard, name="dashboard"),`</span> |<span dir='rtl'> «آدرس <span dir='ltr'>`/tasks/`</span> (خالی) ← ویو `dashboard`». <span dir='ltr'>`name="dashboard"`</span> نام داخلی برای استفاده در `redirect` و <span dir='ltr'>`{% url %}`</span>. </span>|
| <span dir='ltr'>`path("health/", views.health, name="health"),`</span> |<span dir='rtl'> «آدرس <span dir='ltr'>`/tasks/health/`</span> ← ویو `health`». </span>|
| <span dir='ltr'>`]`</span> |<span dir='rtl'> پایان لیست. </span>|

</div>

---

### 🔹 فایل `templates/tasks/dashboard.html`

```html
<!DOCTYPE html>
<html>
<head>
  <title>Task Dashboard</title>
  <style>
    body { font-family: sans-serif; max-width: 700px; margin: 50px auto; padding: 20px; }
    .card { background: #f5f5f5; padding: 20px; border-radius: 8px; margin: 15px 0; }
    button { padding: 12px 24px; background: #0066cc; color: white; border: none; border-radius: 4px; cursor: pointer; margin: 5px; font-size: 1em; }
    button:hover { background: #0055aa; }
    .info { background: #e7f3ff; padding: 15px; border-radius: 8px; margin-top: 30px; }
    code { background: #f0f0f0; padding: 2px 6px; border-radius: 3px; }
  </style>
</head>
<body>
  <h1>📋 Task Dashboard</h1>
  <p>Click a button to trigger a task. Then open Flower to see it live.</p>

  <div class="card">
    <h2>Trigger Tasks</h2>
    <form method="post">
      {% csrf_token %}
      <button name="action" value="order" type="submit">🛒 Process Order</button>
      <button name="action" value="email" type="submit">📧 Send Email</button>
      <button name="action" value="report" type="submit">📊 Generate Report</button>
      <button name="action" value="bulk" type="submit">🔥 Bulk 10 Orders</button>
    </form>
  </div>

  <div class="info">
    <h3>🔍 Open Flower</h3>
    <p>Flower dashboard: <a href="http://localhost:5555" target="_blank">http://localhost:5555</a></p>
    <p>Username: <code>admin</code> &nbsp; Password: <code>admin123</code></p>
    <p>In Flower, you can see queues, workers, and tasks in real time.</p>
  </div>
</body>
</html>
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`<!DOCTYPE html>`</span> |<span dir='rtl'> «به مرورگر بگو این یک فایل HTML5 است». </span>|
| <span dir='ltr'>`<html>`</span> |<span dir='rtl'> «ریشه‌ی سند HTML». </span>|
| <span dir='ltr'>`<head><title>Task Dashboard</title></head>`</span> |<span dir='rtl'> «بخش سر صفحه. <span dir='ltr'>`<title>`</span> متن تب مرورگر را تعیین می‌کند». </span>|
| <span dir='ltr'>`<style>...</style>`</span> |<span dir='rtl'> «CSS داخلی برای ظاهر بهتر». </span>|
| <span dir='ltr'>`body { font-family: sans-serif; max-width: 700px; margin: 50px auto; padding: 20px; }`</span> |<span dir='rtl'> «فونت ساده، حداکثر ۷۰۰ پیکسل عرض، وسط‌چین، فاصله ۲۰ پیکسل». </span>|
| <span dir='ltr'>`.card { background: #f5f5f5; padding: 20px; border-radius: 8px; }`</span> |<span dir='rtl'> «کارت با پس‌زمینه خاکستری کم‌رنگ، گوشه‌های گرد». </span>|
| <span dir='ltr'>`button { ... }`</span> |<span dir='rtl'> «دکمه با پس‌زمینه آبی، متن سفید، گوشه‌های گرد». </span>|
| <span dir='ltr'>`button:hover { background: #0055aa; }`</span> |<span dir='rtl'> «وقتی موس روی دکمه رفت، رنگش تیره‌تر شود». </span>|
| <span dir='ltr'>`<h1>📋 Task Dashboard</h1>`</span> |<span dir='rtl'> «عنوان بزرگ: داشبورد وظایف». </span>|
| <span dir='ltr'>`<p>Click a button to trigger a task. Then open Flower to see it live.</p>`</span> |<span dir='rtl'> «پاراگراف توضیحی: یک دکمه را کلیک کن، بعد Flower را باز کن تا زنده ببینی». </span>|
| <span dir='ltr'>`<div class="card">`</span> |<span dir='rtl'> «یک جعبه (div) با کلاس card». </span>|
| <span dir='ltr'>`<h2>Trigger Tasks</h2>`</span> |<span dir='rtl'> «عنوان دوم: اجرای وظایف». </span>|
| <span dir='ltr'>`<form method="post">`</span> |<span dir='rtl'> «فرم POST». </span>|
| <span dir='ltr'>`{% csrf_token %}`</span> |<span dir='rtl'> **«توکن CSRF».** بدون این، جنگو POST را رد می‌کند (خطای 403). این یک لایه امنیتی است. </span>|
| <span dir='ltr'>`<button name="action" value="order" type="submit">🛒 Process Order</button>`</span> |<span dir='rtl'> «دکمه‌ای که وقتی کلیک شد، فیلد `action` را با مقدار `order` می‌فرستد». ویو با <span dir='ltr'>`request.POST.get("action")`</span> این را می‌خواند. </span>|
| <span dir='ltr'>`<button name="action" value="email" type="submit">📧 Send Email</button>`</span> |<span dir='rtl'> «دکمه‌ی ارسال ایمیل». </span>|
| <span dir='ltr'>`<button name="action" value="report" type="submit">📊 Generate Report</button>`</span> |<span dir='rtl'> «دکمه‌ی تولید گزارش». </span>|
| <span dir='ltr'>`<button name="action" value="bulk" type="submit">🔥 Bulk 10 Orders</button>`</span> |<span dir='rtl'> «دکمه‌ی ارسال ۱۰ سفارش یک‌جا». </span>|
| <span dir='ltr'>`</form>`</span> |<span dir='rtl'> «پایان فرم». </span>|
| <span dir='ltr'>`</div>`</span> |<span dir='rtl'> «پایان جعبه». </span>|
| <span dir='ltr'>`<div class="info">`</span> |<span dir='rtl'> «جعبه‌ی اطلاعات». </span>|
| <span dir='ltr'>`<h3>🔍 Open Flower</h3>`</span> |<span dir='rtl'> «عنوان سوم: باز کردن Flower». </span>|
| <span dir='ltr'>`<a href="http://localhost:5555" target="_blank">http://localhost:5555</a>`</span> |<span dir='rtl'> «لینکی که وقتی کلیک شود، Flower را در تب جدید باز می‌کند». <span dir='ltr'>`target="_blank"`</span> یعنی «تب جدید». </span>|
| <span dir='ltr'>`<p>Username: <code>admin</code> &nbsp; Password: <code>admin123</code></p>`</span> |<span dir='rtl'> «نمایش نام کاربری و رمز». <span dir='ltr'>`<code>`</span> یعنی «به‌عنوان کد نمایش بده». <span dir='ltr'>`&nbsp;`</span> یعنی «فاصله‌ی بدون شکست». </span>|
| <span dir='ltr'>`</div>`, `</body>`, `</html>`</span> |<span dir='rtl'> «بستن همه». </span>|

</div>

**تکرار عمدی:** <span dir='ltr'>`{% csrf_token %}`</span>، <span dir='ltr'>`<form method="post">`</span>، <span dir='ltr'>`<style>`</span> — همه در درس‌های ۳ تا ۹ توضیح داده شدند. تکرار برای تثبیت.

---

## 🚀 بخش ۸: اجرا و تست

### پنج ترمینال

**ترمینال ۱ — راه‌اندازی:**
```powershell
cd projects/10-flower-monitoring
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
```

**ترمینال ۲ — Django:**
```powershell
python manage.py runserver
```

**ترمینال ۳ — Worker صف `default`:**
```powershell
celery -A config worker -Q default --loglevel=info --pool=solo -n worker_default@%h
```

**ترمینال ۴ — Worker صف `reports`:**
```powershell
celery -A config worker -Q reports --loglevel=info --pool=solo -n worker_reports@%h
```

**ترمینال ۵ — Flower:**
```powershell
celery -A config flower --port=5555 --basic_auth=admin:admin123
```

---

## ✅ بخش ۹: چک‌لیست موفقیت

<div align='right' dir='rtl'>

<span dir='rtl'>• [ ] <span dir='ltr'>`memurai-cli ping`</span> ← `PONG`</span> <br>
<span dir='rtl'>• [ ] پنج ترمینال روشن</span> <br>
<span dir='rtl'>• [ ] Flower روی `http://localhost:5555` بالا می‌آید</span> <br>
<span dir='rtl'>• [ ] با <span dir='ltr'>`http://admin:admin123@localhost:5555/`</span> وارد می‌شود</span> <br>
<span dir='rtl'>• [ ] تب **Workers** هر دو Worker را آنلاین نشان می‌دهد</span> <br>
<span dir='rtl'>• [ ] در جزئیات هر Worker، بخش **Active Queues** صف مربوطه را نشان می‌دهد</span> <br>
<span dir='rtl'>• [ ] کلیک <span dir='ltr'>**Bulk 10 Orders**</span> ← ۱۰ تسک در تب **Tasks** ظاهر می‌شوند</span> <br>
<span dir='rtl'>• [ ] کلیک روی یک تسک ← جزئیات کامل نمایش داده می‌شود</span> <br>
<span dir='rtl'>• [ ] `celery inspect stats` آمار Workerها را برمی‌گرداند</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>`celery control shutdown`</span> Workerها را خاموش می‌کند</span> <br>

</div>

---

## 🧪 بخش ۱۰: عیب‌یابی

### مشکل ۱: `Access denied` در مرورگر

**علت:** مرورگر پنجره‌ی basic auth را نشان نمی‌دهد.

**راه‌حل:** از <span dir='ltr'>`http://admin:admin123@localhost:5555/`</span> استفاده کن (نام کاربری و رمز داخل URL).

### مشکل ۲: تب Queues وجود ندارد

**علت:** در Flower 2.x، تب جداگانه‌ای به اسم Queues وجود ندارد.

**راه‌حل:** صف‌ها را در تب **Workers** ← کلیک روی نام Worker ← بخش `Active Queues` ببین.

### مشکل ۳: `No nodes replied within time constraint` در `celery control shutdown`

**علت:** روی ویندوز با `solo` pool، پاسخ broadcast به موقع برنمی‌گردد.

**راه‌حل:** این پیام را نادیده بگیر. **دستور رسیده است** — در لاگ Worker می‌بینی `Got shutdown from remote`.

### مشکل ۴: Flower بالا نمی‌آید

**علت:** پورت ۵۵۵۵ اشغال است.

**راه‌حل:** از <span dir='ltr'>`--port=5556`</span> یا هر پورت دیگری استفاده کن.

---

## 🧠 بخش ۱۱: جمع‌بندی و مفاهیم کلیدی

<div align='right' dir='rtl'>

<span dir='rtl'>1. **Flower** یک داشبورد وب برای مانیتورینگ زنده‌ی Celery است.</span> <br>
<span dir='rtl'>2. **<span dir='ltr'>`--basic_auth`</span>** برای احراز هویت. در production باید رمز قوی + HTTPS داشته باشی.</span> <br>
<span dir='rtl'>3. **در Flower 2.x** تب جداگانه‌ای به اسم «Queues» نیست — صف‌ها در جزئیات Worker دیده می‌شوند.</span> <br>
<span dir='rtl'>4. **`celery inspect`** ابزار خط فرمان برای پرسیدن وضعیت Workerها.</span> <br>
<span dir='rtl'>5. **`celery control`** ابزار خط فرمان برای ارسال دستور (<span dir='ltr'>shutdown</span>، <span dir='ltr'>rate_limit</span>، ...).</span> <br>
<span dir='rtl'>6. **روی ویندوز با solo pool**، <span dir='ltr'>`celery control shutdown`</span> ممکن است پیام `No nodes replied` بدهد، ولی دستور می‌رسد.</span> <br>
<span dir='rtl'>7. **Flower و Workerها مستقل‌اند.** می‌توانی Flower را هر وقت خواستی روشن/خاموش کنی بدون تأثیر روی Workerها.</span> <br>
<span dir='rtl'>8. **این الگو استاندارد صنعت است** — هر تیم فنی Celery در production از Flower (یا مشابه) استفاده می‌کند.</span> <br>

</div>

---

## ⚠️ بخش ۱۲: نکته امنیتی

این پروژه از مقادیر پیش‌فرض **توسعه** استفاده می‌کند. برای production:

<div align='center' dir='rtl'>

| تنظیم |<span dir='rtl'> فعلی (dev) </span>|<span dir='rtl'> نیاز production </span>|
|-------|-----------|-----------------|
| <span dir='rtl'> Flower auth </span>| <span dir='ltr'>`admin:admin123`</span> |<span dir='rtl'> رمز قوی + HTTPS </span>|
| <span dir='ltr'>`SECRET_KEY`</span> |<span dir='rtl'> پیش‌فرض جنگو </span>|<span dir='rtl'> راز تصادفی در <span dir='ltr'>`.env`</span> </span>|
| <span dir='ltr'>`DEBUG`</span> | <span dir='ltr'>`True`</span> | <span dir='ltr'>`False`</span> |
| <span dir='ltr'>`ALLOWED_HOSTS`</span> |<span dir='rtl'> پیش‌فرض </span>|<span dir='rtl'> دامنه واقعی </span>|
| <span dir='rtl'> احراز هویت Redis </span>|<span dir='rtl'> ندارد </span>|<span dir='rtl'> رمز + <span dir='ltr'>`bind 127.0.0.1`</span> </span>|

</div>

**کجا پوشش می‌دهیم:** درس ۲۸ تا ۳۲ (فصل دیپلوی).

---

## ⏭ بخش ۱۳: جلسه بعد

**درس ۱۱ — مقایسه Redis و RabbitMQ**

فایل: `fa/11-redis-vs-rabbitmq/README.md`

**قبل از جلسه بعد:** پروژه ۱۰ را یک بار دیگر از صفر بساز و کدها را **خودت تایپ کن**.
