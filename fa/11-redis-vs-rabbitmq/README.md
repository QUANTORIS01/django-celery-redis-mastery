<div align='right' dir='rtl'>

[🇬🇧 English](/en/11-redis-vs-rabbitmq/README.md)

</div>

# درس ۱۱ — مقایسه Redis و RabbitMQ

## 🎯 هدف این درس

در پایان این درس:

<div align='right' dir='rtl'>

<span dir='rtl'>• می‌فهمی **RabbitMQ** چیست و چه تفاوتی با Redis دارد.</span> <br>
<span dir='rtl'>• **RabbitMQ** را روی ویندوز، لینوکس و مک **قدم‌به‌قدم** نصب می‌کنی.</span> <br>
<span dir='rtl'>• با **پروتکل AMQP** و مفاهیم <span dir='ltr'>**Exchange**</span>، <span dir='ltr'>**Routing Key**</span> و **Durable Queue** آشنا می‌شوی.</span> <br>
<span dir='rtl'>• پروژه را طوری تنظیم می‌کنی که با یک **متغیر محیطی** بین Redis و RabbitMQ سوییچ کنی.</span> <br>
<span dir='rtl'>• **مشکل سازگاری** Celery 5.4 با <span dir='ltr'>RabbitMQ 4.4+</span> را کاملاً درک و حل می‌کنی.</span> <br>
<span dir='rtl'>• **خط‌به‌خط** کدهای پروژه ۱۱ را کامل می‌فهمی.</span> <br>

</div>

**پیش‌نیاز:** این درس را بعد از درس ۱۰ بخوان.

---

## 📖 بخش ۱: RabbitMQ چیست؟ (با یک مثال روزمره)

### داستان پستخانه‌ی پیشرفته

در درس ۲ با Redis آشنا شدی. Redis یک **تخته وایت‌برد سریع** است: هر چیزی رویش می‌نویسی، سریع می‌خوانی. صف هم دارد، ولی صفش مثل یک **ردیف ساده** است.

حالا تصور کن یک **پستخانه‌ی بسیار پیشرفته** داری:

<div align='right' dir='rtl'>

<span dir='rtl'>• **باجه‌های تحویل (Exchange):** هر باجه مخصوص یک نوع نامه است.</span> <br>
<span dir='rtl'>• **برچسب روی نامه (Routing Key):** روی هر نامه نوشته شده «فوری» یا «معمولی» یا «تبلیغاتی».</span> <br>
<span dir='rtl'>• **صندوق‌های پست (Queue):** هر صندوق، نامه‌های یک نوع خاص را نگه می‌دارد.</span> <br>
<span dir='rtl'>• **نامه‌رسان‌ها (Worker):** هر نامه‌رسان از یک صندوق خاص نامه برمی‌دارد.</span> <br>
<span dir='rtl'>• **گاوصندوق (Durable):** نامه‌ها حتی اگه پستخانه آتیش بگیره، توی گاوصندوق می‌مونن.</span> <br>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>**RabbitMQ دقیقاً همین پستخانه‌ی پیشرفته است.** پیچیده‌تر از Redis، ولی با قابلیت‌های خیلی بیشتر.</span>

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'>RabbitMQ دقیقاً چیست؟</span>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>**RabbitMQ** یک **Message Broker** است که از **پروتکل <span dir='ltr'>AMQP</span>** (Advanced Message Queuing Protocol) استفاده می‌کند. AMQP یک **استاندارد باز** برای تبادل پیام بین سیستم‌هاست.</span>

</div>

---

## 📖 بخش ۲: نصب RabbitMQ — قدم‌به‌قدم

### 🪟 ویندوز

#### روش ۱ (توصیه‌شده): با Docker

**چرا Docker؟** چون نیاز به نصب Erlang دستی نداره و همه‌چیز داخل کانتینر مدیریت می‌شه. روی ویندوز، این پایدارترین روشه.

**پیش‌نیاز:** Docker Desktop نصب باشه و در حال اجرا.

```powershell
docker run -d --name rabbitmq -p 5672:5672 -p 15672:15672 rabbitmq:3-management
```

**تشریح:**

<div align='center' dir='rtl'>

| بخش | معنی به فارسی |
|-----|----------------|
| <span dir='ltr'>`docker run`</span> |<span dir='rtl'> «یک کانتینر اجرا کن». </span>|
| <span dir='ltr'>`-d`</span> |<span dir='rtl'> «در پس‌زمینه (detached)». </span>|
| <span dir='ltr'>`--name rabbitmq`</span> |<span dir='rtl'> «اسم کانتینر: `rabbitmq`». </span>|
| <span dir='ltr'>`-p 5672:5672`</span> |<span dir='rtl'> «پورت ۵۶۷۲ (پورت AMQP) را از کانتینر به هاست map کن». </span>|
| <span dir='ltr'>`-p 15672:15672`</span> |<span dir='rtl'> «پورت ۱۵۶۷۲ (پورت داشبورد مدیریت) را map کن». </span>|
| <span dir='ltr'>`rabbitmq:3-management`</span> |<span dir='rtl'> «ایمیج رسمی RabbitMQ با پلاگین مدیریت». </span>|

</div>

**تست:** برو به <span dir='ltr'>`http://localhost:15672`</span> (username: `guest`, password: `guest`). اگه داشبورد باز شد، RabbitMQ آماده‌ست.

#### روش ۲: نصب‌کننده‌ی رسمی (نیاز به Erlang)

**پیش‌نیاز:** **Erlang** نسخه ۶۴-بیتی نصب باشه.

<div align='right' dir='rtl'>

<span dir='rtl'>1. از <span dir='ltr'>`https://www.erlang.org/downloads`</span> نسخه‌ی ۶۴-بیتی Windows Installer رو دانلود و نصب کن.</span> <br>
<span dir='rtl'>2. از <span dir='ltr'>`https://www.rabbitmq.com/install-windows.html`</span> فایل <span dir='ltr'>`rabbitmq-server-{version}.exe`</span> رو دانلود و اجرا کن.</span> <br>
<span dir='rtl'>3. نصب‌کننده RabbitMQ رو به‌عنوان سرویس ویندوز ثبت می‌کنه و خودکار اجراش می‌کنه.</span> <br>

</div>

**فعال‌سازی داشبورد مدیریت:**

```powershell
cd "C:\Program Files\RabbitMQ Server\rabbitmq_server-*\sbin"
.\rabbitmq-plugins.bat enable rabbitmq_management
net stop RabbitMQ
net start RabbitMQ
```

**تست:** <span dir='ltr'>`http://localhost:15672`</span> ← <span dir='ltr'>`guest`</span> / <span dir='ltr'>`guest`</span>.

---

### 🐧 لینوکس (Ubuntu / Debian)

```bash
sudo apt update
sudo apt install -y curl gnupg apt-transport-https
```

**تشریح:**

<div align='center' dir='rtl'>

| بخش | معنی به فارسی |
|-----|----------------|
| <span dir='ltr'>`apt update`</span> |<span dir='rtl'> «لیست پکیج‌ها را به‌روز کن». </span>|
| <span dir='ltr'>`apt install -y`</span> |<span dir='rtl'> «نصب کن، بدون پرسیدن تأیید». </span>|
| <span dir='ltr'>`curl gnupg apt-transport-https`</span> |<span dir='rtl'> «ابزارهای لازم برای دانلود و تأیید امنیتی». </span>|

</div>

**نصب RabbitMQ:**

```bash
sudo apt install -y rabbitmq-server
sudo systemctl enable --now rabbitmq-server
```

**تشریح:**

<div align='center' dir='rtl'>

| بخش | معنی به فارسی |
|-----|----------------|
| <span dir='ltr'>`rabbitmq-server`</span> |<span dir='rtl'> «پکیج RabbitMQ». </span>|
| <span dir='ltr'>`systemctl enable --now`</span> |<span dir='rtl'> «سرویس را فعال کن و همین حالا شروع کن». </span>|

</div>

**فعال‌سازی داشبورد:**

```bash
sudo rabbitmq-plugins enable rabbitmq_management
```

**تست:** <span dir='ltr'>`http://localhost:15672`</span> ← <span dir='ltr'>`guest`</span> / <span dir='ltr'>`guest`</span>.

---

### 🍎 مک (macOS)

```bash
brew update
brew install rabbitmq
```

**تشریح:**

<div align='center' dir='rtl'>

| بخش | معنی به فارسی |
|-----|----------------|
| <span dir='ltr'>`brew update`</span> |<span dir='rtl'> «Homebrew را به‌روز کن». </span>|
| <span dir='ltr'>`brew install rabbitmq`</span> |<span dir='rtl'> «RabbitMQ را نصب کن» (Erlang به‌طور خودکار نصب می‌شه). </span>|

</div>

**نصب با brew، سرویس رو خودکار اجرا نمی‌کنه**. برای اجرا:

```bash
brew services start rabbitmq
```

**فعال‌سازی داشبورد:**

```bash
rabbitmq-plugins enable rabbitmq_management
```

**تست:** <span dir='ltr'>`http://localhost:15672`</span> ← <span dir='ltr'>`guest`</span> / <span dir='ltr'>`guest`</span>.

---

## 📖 بخش ۳: پروتکل AMQP و مفاهیم کلیدی

<div align='right' dir='rtl'>

### <span dir='rtl'>AMQP چیست؟</span>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'><span dir='ltr'>**AMQP**</span> = **A**dvanced **M**essage **Q**ueuing **P**rotocol. یک **استاندارد باز** برای تبادل پیام بین سیستم‌های توزیع‌شده. RabbitMQ پیاده‌سازی محبوب AMQP است.</span>

</div>

### چهار مفهوم اصلی AMQP

<div align='right' dir='rtl'>

<span dir='rtl'>**۱. Producer (تولیدکننده):** برنامه‌ای که پیام می‌فرستد. در پروژه ما، ویو Django.</span>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>**۲. Exchange (مبادله‌گر):** باجه‌ی پستخانه. پیام را دریافت می‌کند و بر اساس **نوع Exchange** به صف(ها) هدایت می‌کند.</span>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>**۳. Queue (صف):** صندوق پست. پیام‌ها را تا زمانی که Consumer بردارد نگه می‌دارد.</span>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>**۴. Consumer (مصرف‌کننده):** برنامه‌ای که پیام را از صف برمی‌دارد. در پروژه ما، Celery Worker.</span>

</div>

### انواع Exchange

<div align='center' dir='rtl'>

| نوع | رفتار | مثال |
|-----|--------|------|
| <span dir='ltr'>**direct**</span> |<span dir='rtl'> پیام را دقیقاً به صفی می‌فرستد که `routing_key` آن با پیام یکی باشد. </span>|<span dir='rtl'> <span dir='ltr'>`routing_key="critical"`</span> ← صف `critical` </span>|
| <span dir='ltr'>**topic**</span> |<span dir='rtl'> الگو-محور. `*` یک کلمه، `#` صفر یا چند کلمه. </span>|<span dir='rtl'> <span dir='ltr'>`routing_key="order.*"`</span> ← همه‌ی صف‌های `order.` </span>|
| <span dir='ltr'>**fanout**</span> |<span dir='rtl'> پیام را به **همه‌ی** صف‌های متصل می‌فرستد. </span>|<span dir='rtl'> اعلان به همه‌ی Workerها </span>|
| <span dir='ltr'>**headers**</span> |<span dir='rtl'> بر اساس هدرهای پیام (نه routing key). </span>|<span dir='rtl'> فیلتر پیچیده </span>|

</div>

**در Celery، پیش‌فرض `direct` است**.

<div align='right' dir='rtl'>

### <span dir='rtl'>Durable Queue — قلب دوام RabbitMQ</span>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>**Durable** یعنی «با دوام». صف durable روی **دیسک** ذخیره می‌شه، نه فقط توی RAM. اگه RabbitMQ ری‌استارت بشه، صف و پیام‌هاش **باقی می‌مونن**.</span>

</div>

**مقایسه با Redis:**

<div align='center' dir='rtl'>

| |<span dir='rtl'> Redis </span>|<span dir='rtl'> RabbitMQ </span>|
|---|---|---|
| <span dir='rtl'> **ذخیره‌سازی** </span>|<span dir='rtl'> RAM (اصلی)، دیسک (اختیاری) </span>|<span dir='rtl'> دیسک (برای صف‌های durable) </span>|
| <span dir='rtl'> **دوام** </span>|<span dir='rtl'> متوسط (AOF/RDB) </span>|<span dir='rtl'> بالا (Durable + Quorum) </span>|
| <span dir='rtl'> **تضمین تحویل** </span>|<span dir='rtl'> پایه </span>|<span dir='rtl'> قوی (ack + confirm) </span>|
| <span dir='rtl'> **سرعت** </span>|<span dir='rtl'> بسیار بالا (in-memory) </span>|<span dir='rtl'> بالا (disk-backed) </span>|

</div>

---

## 📖 بخش ۴: مشکل سازگاری Celery 5.4 با <span dir='ltr'>RabbitMQ 4.4+</span>

### چرا این مشکل پیش می‌آید؟

<div align='right' dir='rtl'>

<span dir='rtl'><span dir='ltr'>**RabbitMQ 4.3+**</span> (و بالاتر) یک قابلیت قدیمی به اسم **`transient_nonexcl_queues`** رو **منسوخ (deprecated)** اعلام کرده و به‌طور پیش‌فرض **اجازه‌ی استفاده ازش رو نمی‌ده**.</span>

</div>

این یعنی صف‌هایی که **هم `durable=false` باشن و هم `exclusive=false`** (یعنی صف‌های موقت و غیراختصاصی) **رد می‌شن**.

<div align='right' dir='rtl'>

<span dir='rtl'>**Celery 5.4** (به‌طور دقیق‌تر کتابخانه‌ی `kombu`) برای صف **pidbox** (همون صفی که Flower و `celery inspect` برای کنترل از راه دور استفاده می‌کنن) از همین نوع صف استفاده می‌کنه. برای همین <span dir='ltr'>RabbitMQ 4.4+</span> درخواست Celery رو با خطای زیر رد می‌کنه:</span>

</div>

```
INTERNAL_ERROR - Feature `transient_nonexcl_queues` is deprecated.
```

**نتیجه:** Worker مدام سعی می‌کنه وصل بشه، ولی نمی‌تونه صف‌ها رو declare کنه. **تسک‌ها به صف می‌رن (Benchmark کار می‌کنه) ولی Worker نمی‌تونه اجراشون کنه.**

### راه‌حل موقت: فعال‌کردن `deprecated_features`

فایل کانفیگ RabbitMQ رو بساز (مسیر بسته به سیستم‌عامل):

<div align='center' dir='rtl'>

|<span dir='rtl'> سیستم‌عامل </span>|<span dir='rtl'> مسیر فایل <span dir='ltr'>`rabbitmq.conf`</span> </span>|
|-----------|---------------------------|
|<span dir='rtl'> **ویندوز** </span>| <span dir='ltr'>`%APPDATA%\RabbitMQ\rabbitmq.conf`</span> |
|<span dir='rtl'> **لینوکس** </span>| <span dir='ltr'>`/etc/rabbitmq/rabbitmq.conf`</span> |
|<span dir='rtl'> **مک** </span>| <span dir='ltr'>`/opt/homebrew/etc/rabbitmq/rabbitmq.conf`</span> |

</div>

**ویندوز (PowerShell):**

```powershell
mkdir $env:APPDATA\RabbitMQ -Force
"deprecated_features.permit.transient_nonexcl_queues = true" | Out-File -Encoding utf8 $env:APPDATA\RabbitMQ\rabbitmq.conf
net stop RabbitMQ
net start RabbitMQ
```

**لینوکس:**

```bash
echo "deprecated_features.permit.transient_nonexcl_queues = true" | sudo tee /etc/rabbitmq/rabbitmq.conf
sudo systemctl restart rabbitmq-server
```

**مک:**

```bash
echo "deprecated_features.permit.transient_nonexcl_queues = true" >> /opt/homebrew/etc/rabbitmq/rabbitmq.conf
brew services restart rabbitmq
```

**تشریح:** این خط به RabbitMQ می‌گه «با اینکه `transient_nonexcl_queues` منسوخ شده، ولی فعلاً اجازه بده Celery ازش استفاده کنه».

### راه‌حل دائمی: ارتقا به <span dir='ltr'>Celery 5.7+</span>

<div align='right' dir='rtl'>

<span dir='rtl'>**Celery 5.7** (که در آینده نزدیک منتشر می‌شه) از **صف‌های Durable** به‌طور پیش‌فرض استفاده می‌کنه و دیگه به `transient_nonexcl_queues` نیازی نداره. تا اون موقع، راه‌حل موقت بالا کافیه.</span>

</div>

---

## 📖 بخش ۵: سوییچ بین Redis و RabbitMQ با یک متغیر محیطی

### چرا سوییچ؟

**مقایسه‌ی واقعی:** با یک متغیر محیطی (`BROKER`)، بدون تغییر هیچ خط کد، بین Redis و RabbitMQ جابه‌جا می‌شی. این بهترین راه برای **benchmark** و **درک تفاوت‌ها**ست.

### فایل `config/settings.py`

```python
import os
from kombu import Queue

BROKER = os.environ.get("BROKER", "redis").lower()

if BROKER == "rabbitmq":
    CELERY_BROKER_URL = "amqp://guest:guest@localhost:5672//"
else:
    CELERY_BROKER_URL = "redis://localhost:6379/0"

CELERY_RESULT_BACKEND = "redis://localhost:6379/1"
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`import os`</span> |<span dir='rtl'> «ابزار سیستم‌عامل برای خواندن متغیرهای محیطی». </span>|
| <span dir='ltr'>`BROKER = os.environ.get("BROKER", "redis").lower()`</span> |<span dir='rtl'> **«متغیر محیطی `BROKER` را بخوان. اگه نبود، پیش‌فرض `redis` باشه. و همه‌ش رو کوچک کن»**. <span dir='ltr'>`.lower()`</span> یعنی «حروف بزرگ و کوچک فرقی نکنن». </span>|
| <span dir='ltr'>`if BROKER == "rabbitmq":`</span> |<span dir='rtl'> «اگه `BROKER` برابر `rabbitmq` بود...». </span>|
| <span dir='ltr'>`CELERY_BROKER_URL = "amqp://guest:guest@localhost:5672//"`</span> |<span dir='rtl'> «...آدرس Broker رو بذار روی AMQP». <span dir='ltr'>`amqp://`</span> پروتکل، `guest:guest` یوزر/پس، `localhost:5672` آدرس، `//` vhost پیش‌فرض. </span>|
| <span dir='ltr'>`else:`</span> |<span dir='rtl'> «وگرنه...». </span>|
| <span dir='ltr'>`CELERY_BROKER_URL = "redis://localhost:6379/0"`</span> |<span dir='rtl'> «...آدرس Broker رو بذار روی Redis». </span>|
| <span dir='ltr'>`CELERY_RESULT_BACKEND = "redis://localhost:6379/1"`</span> |<span dir='rtl'> **«Result Backend همیشه Redis می‌مونه»** — حتی وقتی Broker عوض می‌شه. </span>|

</div>

**تکرار عمدی از درس‌های ۲ تا ۱۰:** `CELERY_BROKER_URL` و `CELERY_RESULT_BACKEND` در همه‌ی پروژه‌ها بودن. تکرار برای تثبیت.

---

## 📖 بخش ۶: صف‌ها و مسیریابی

```python
CELERY_TASK_QUEUES = (
    Queue("critical"),
    Queue("warning"),
    Queue("info"),
)
CELERY_TASK_DEFAULT_QUEUE = "info"

CELERY_TASK_ROUTES = {
    "alerts.tasks.deliver_critical_alert": {"queue": "critical"},
    "alerts.tasks.deliver_warning_alert": {"queue": "warning"},
    "alerts.tasks.deliver_info_alert": {"queue": "info"},
}
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`CELERY_TASK_QUEUES = (`</span> |<span dir='rtl'> «لیست صف‌ها». </span>|
| <span dir='ltr'>`Queue("critical"),`</span> |<span dir='rtl'> «صف `critical` برای هشدارهای فوری». </span>|
| <span dir='ltr'>`Queue("warning"),`</span> |<span dir='rtl'> «صف `warning` برای هشدارهای متوسط». </span>|
| <span dir='ltr'>`Queue("info"),`</span> |<span dir='rtl'> «صف `info` برای هشدارهای اطلاعاتی». </span>|
| <span dir='ltr'>`CELERY_TASK_DEFAULT_QUEUE = "info"`</span> |<span dir='rtl'> «اگه تسکی صف مشخص نکرد، به `info` بفرست». </span>|
| <span dir='ltr'>`CELERY_TASK_ROUTES = {`</span> |<span dir='rtl'> «دفترچه مسیریابی». </span>|
| <span dir='ltr'>`"alerts.tasks.deliver_critical_alert": {"queue": "critical"},`</span> |<span dir='rtl'> «تسک `deliver_critical_alert` ← صف `critical`». </span>|
| <span dir='ltr'>`}`</span> |<span dir='rtl'> پایان دفترچه. </span>|

</div>

**تکرار عمدی از درس‌های ۸ و ۱۰:** `CELERY_TASK_QUEUES` و `CELERY_TASK_ROUTES` در درس‌های ۸ و ۱۰ توضیح داده شدند. تکرار برای تثبیت.

---

## 🧪 بخش ۷: تشریح خط‌به‌خط کدهای پروژه ۱۱

### 🔹 فایل `requirements.txt`

```text
Django==5.0.6
celery==5.4.0
redis>=6.1.0
packaging==24.2
flower==2.0.1
```

**نکته:** برای RabbitMQ **هیچ پکیج اضافه‌ای لازم نیست**. `celery` خودش `kombu` رو داره که پروتکل AMQP رو پشتیبانی می‌کنه. فقط **سرور RabbitMQ** باید نصب باشه.

---

### 🔹 فایل `config/celery.py`

```python
import os
from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

app = Celery("config")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

app.conf.broker_connection_retry_on_startup = True
```

**تشریح:** **تکرار کامل از درس‌های ۳ تا ۱۰** — این فایل در همه‌ی پروژه‌ها یکسانه.

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`import os`</span> |<span dir='rtl'> «ابزار سیستم‌عامل». </span>|
| <span dir='ltr'>`from celery import Celery`</span> |<span dir='rtl'> «کلاس `Celery`». </span>|
| <span dir='ltr'>`os.environ.setdefault(...)`</span> |<span dir='rtl'> **حیاتی:** «اگه کسی تنظیمات جنگو رو ست نکرده، از `config.settings` استفاده کن». </span>|
| <span dir='ltr'>`app = Celery("config")`</span> |<span dir='rtl'> «نمونه سلری». </span>|
| <span dir='ltr'>`app.config_from_object(...)`</span> |<span dir='rtl'> «تنظیمات از `settings.py`، فقط <span dir='ltr'>`CELERY_*`</span>». </span>|
| <span dir='ltr'>`app.autodiscover_tasks()`</span> |<span dir='rtl'> «تسک‌ها رو پیدا کن». </span>|
| <span dir='ltr'>`broker_connection_retry_on_startup = True`</span> |<span dir='rtl'> «تلاش مجدد اتصال در شروع». </span>|

</div>

---

### 🔹 فایل `config/__init__.py`

```python
from .celery import app as celery_app

__all__ = ("celery_app",)
```

**تشریح:** **تکرار کامل از درس‌های ۳ تا ۱۰** — تضمین لود Celery در شروع Django.

---

### 🔹 فایل `config/urls.py`

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("alerts/", include("alerts.urls")),
]
```

**تشریح:** **تکرار کامل از درس‌های ۳ تا ۱۰**.

---

### 🔹 فایل `alerts/models.py`

```python
from django.db import models


class Alert(models.Model):
    class Severity(models.TextChoices):
        CRITICAL = "critical", "Critical"
        WARNING = "warning", "Warning"
        INFO = "info", "Info"

    severity = models.CharField(max_length=10, choices=Severity.choices)
    source = models.CharField(max_length=100)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    delivered = models.BooleanField(default=False)
    delivered_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"[{self.severity}] {self.source}: {self.message[:50]}"
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from django.db import models`</span> |<span dir='rtl'> «ابزار ساخت جدول». </span>|
| <span dir='ltr'>`class Alert(models.Model):`</span> |<span dir='rtl'> «جدول `Alert` (هشدار)». </span>|
| <span dir='ltr'>`class Severity(models.TextChoices):`</span> |<span dir='rtl'> «enum شدت: <span dir='ltr'>critical</span> / <span dir='ltr'>warning</span> / <span dir='ltr'>info</span>». </span>|
| <span dir='ltr'>`severity = models.CharField(...)`</span> |<span dir='rtl'> «ستون شدت». </span>|
| <span dir='ltr'>`source = models.CharField(max_length=100)`</span> |<span dir='rtl'> «ستون منبع (مثلاً `database`، <span dir='ltr'>`server-1`</span>)». </span>|
| <span dir='ltr'>`message = models.TextField()`</span> |<span dir='rtl'> «متن هشدار». </span>|
| <span dir='ltr'>`created_at = models.DateTimeField(auto_now_add=True)`</span> |<span dir='rtl'> «زمان ساخت، خودکار». </span>|
| <span dir='ltr'>`delivered = models.BooleanField(default=False)`</span> |<span dir='rtl'> «آیا تحویل داده شد؟» پیش‌فرض `False`. </span>|
| <span dir='ltr'>`delivered_at = models.DateTimeField(null=True, blank=True)`</span> |<span dir='rtl'> «زمان تحویل». </span>|
| <span dir='ltr'>`class Meta: ordering = ["-created_at"]`</span> |<span dir='rtl'> «ترتیب پیش‌فرض: جدیدترین اول». </span>|
| <span dir='ltr'>`def __str__(self): ...`</span> |<span dir='rtl'> «نمایش ردیف». </span>|

</div>

**تکرار عمدی از درس‌های ۵، ۶، ۹، ۱۰:** مدل، <span dir='ltr'>enum</span>، <span dir='ltr'>`Meta`</span>، <span dir='ltr'>`__str__`</span> — همه توضیح داده شدند.

---

### 🔹 فایل `alerts/tasks.py`

```python
import time

from celery import shared_task
from django.utils import timezone

from .models import Alert


def _deliver(alert, channel):
    print(f"[{channel}] Delivering alert #{alert.id}: {alert.message}")
    time.sleep(1)
    print(f"[{channel}] Alert #{alert.id} delivered.")
    Alert.objects.filter(id=alert.id).update(
        delivered=True, delivered_at=timezone.now()
    )


@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3, retry_backoff=True)
def deliver_critical_alert(self, alert_id):
    alert = Alert.objects.get(id=alert_id)
    _deliver(alert, "SMS+EMAIL")
    return f"Critical alert {alert_id} delivered"


@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3, retry_backoff=True)
def deliver_warning_alert(self, alert_id):
    alert = Alert.objects.get(id=alert_id)
    _deliver(alert, "EMAIL")
    return f"Warning alert {alert_id} delivered"


@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3, retry_backoff=True)
def deliver_info_alert(self, alert_id):
    alert = Alert.objects.get(id=alert_id)
    _deliver(alert, "LOG")
    return f"Info alert {alert_id} delivered"
```

**تشریح خط به خط:**

**تابع کمکی <span dir='ltr'>`_deliver`</span>:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`def _deliver(alert, channel):`</span> |<span dir='rtl'> «تابع داخلی برای تحویل هشدار». `_` یعنی «از بیرون صداش نزن». </span>|
| <span dir='ltr'>`print(f"[{channel}] Delivering alert #{alert.id}: {alert.message}")`</span> |<span dir='rtl'> «چاپ: شروع تحویل». </span>|
| <span dir='ltr'>`time.sleep(1)`</span> |<span dir='rtl'> «۱ ثانیه صبر (شبیه‌سازی)». </span>|
| <span dir='ltr'>`print(f"[{channel}] Alert #{alert.id} delivered.")`</span> |<span dir='rtl'> «چاپ: تحویل شد». </span>|
| <span dir='ltr'>`Alert.objects.filter(id=alert.id).update(delivered=True, delivered_at=timezone.now())`</span> |<span dir='rtl'> «در دیتابیس، `delivered` رو `True` کن و زمان تحویل رو بذار». </span>|

</div>

**سه تسک:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3, retry_backoff=True)`</span> |<span dir='rtl'> **دکوراتور تسک.** <span dir='ltr'>`bind=True`</span> ← <span dir='ltr'>`self`</span>. <span dir='ltr'>`autoretry_for`</span> ← <span dir='ltr'>retry</span> روی هر خطا. <span dir='ltr'>`max_retries=3`</span>. <span dir='ltr'>`retry_backoff=True`</span>. **تکرار کامل از درس‌های ۴، ۵، ۹، ۱۰.** </span>|
| <span dir='ltr'>`def deliver_critical_alert(self, alert_id):`</span> |<span dir='rtl'> «تسک هشدار فوری». </span>|
| <span dir='ltr'>`alert = Alert.objects.get(id=alert_id)`</span> |<span dir='rtl'> «هشدار رو از دیتابیس بگیر». </span>|
| <span dir='ltr'>`_deliver(alert, "SMS+EMAIL")`</span> |<span dir='rtl'> «تحویل با کانال `SMS+EMAIL`». </span>|
| <span dir='ltr'>`return f"..."`</span> |<span dir='rtl'> «نتیجه». </span>|

</div>

---

### 🔹 فایل `alerts/views.py`

```python
import time

from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import render, redirect

from .models import Alert
from .tasks import (
    deliver_critical_alert,
    deliver_warning_alert,
    deliver_info_alert,
)


def dashboard(request):
    if request.method == "POST":
        severity = request.POST.get("severity", "info")
        source = request.POST.get("source", "unknown")
        message = request.POST.get("message", "").strip()

        if message:
            alert = Alert.objects.create(
                severity=severity, source=source, message=message
            )
            if severity == Alert.Severity.CRITICAL:
                deliver_critical_alert.delay(alert.id)
            elif severity == Alert.Severity.WARNING:
                deliver_warning_alert.delay(alert.id)
            else:
                deliver_info_alert.delay(alert.id)

        return redirect("dashboard")

    alerts = Alert.objects.all()[:20]
    return render(request, "alerts/dashboard.html", {"alerts": alerts})


def benchmark(request):
    start = time.perf_counter()

    for i in range(20):
        alert = Alert.objects.create(
            severity=Alert.Severity.INFO,
            source="benchmark",
            message=f"Benchmark alert #{i+1}",
        )
        deliver_info_alert.delay(alert.id)

    elapsed = time.perf_counter() - start

    return JsonResponse({
        "alerts_sent": 20,
        "elapsed_seconds": round(elapsed, 4),
        "broker": settings.CELERY_BROKER_URL,
    })
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`import time`</span> |<span dir='rtl'> «ابزار زمان برای benchmark». </span>|
| <span dir='ltr'>`from django.conf import settings`</span> |<span dir='rtl'> «دسترسی به تنظیمات (برای خوندن `CELERY_BROKER_URL`)». </span>|
| <span dir='ltr'>`from django.http import JsonResponse`</span> |<span dir='rtl'> «پاسخ JSON». </span>|
| <span dir='ltr'>`from .models import Alert`</span> |<span dir='rtl'> «مدل». </span>|
| <span dir='ltr'>`from .tasks import ...`</span> |<span dir='rtl'> «سه تسک». </span>|
| <span dir='ltr'>`def dashboard(request):`</span> |<span dir='rtl'> «ویو داشبورد». </span>|
| <span dir='ltr'>`if request.method == "POST":`</span> |<span dir='rtl'> «اگه فرم ارسال شد». </span>|
| <span dir='ltr'>`severity = request.POST.get("severity", "info")`</span> |<span dir='rtl'> «شدت رو بخون». </span>|
| <span dir='ltr'>`alert = Alert.objects.create(...)`</span> |<span dir='rtl'> «هشدار رو ذخیره کن». </span>|
| <span dir='ltr'>`if severity == Alert.Severity.CRITICAL:`</span> |<span dir='rtl'> «اگه critical بود...». </span>|
| <span dir='ltr'>`deliver_critical_alert.delay(alert.id)`</span> |<span dir='rtl'> «...تسک critical رو به صف بفرست». </span>|
| <span dir='ltr'>`elif severity == Alert.Severity.WARNING:`</span> |<span dir='rtl'> «اگه warning بود...». </span>|
| <span dir='ltr'>`deliver_warning_alert.delay(alert.id)`</span> |<span dir='rtl'> «...تسک warning رو بفرست». </span>|
| <span dir='ltr'>`else:`</span> |<span dir='rtl'> «وگرنه (info)...». </span>|
| <span dir='ltr'>`deliver_info_alert.delay(alert.id)`</span> |<span dir='rtl'> «...تسک info رو بفرست». </span>|
| <span dir='ltr'>`return redirect("dashboard")`</span> |<span dir='rtl'> «به داشبورد برگرد». </span>|
| <span dir='ltr'>`return render(request, "alerts/dashboard.html", {"alerts": alerts})`</span> |<span dir='rtl'> «اگه GET بود، داشبورد رو نمایش بده». </span>|
| <span dir='ltr'>`def benchmark(request):`</span> |<span dir='rtl'> «ویو benchmark». </span>|
| <span dir='ltr'>`start = time.perf_counter()`</span> |<span dir='rtl'> «زمان شروع رو بگیر». `perf_counter` دقیق‌ترین تابع زمان‌گیریه. </span>|
| <span dir='ltr'>`for i in range(20):`</span> |<span dir='rtl'> «حلقه ۲۰ بار». </span>|
| <span dir='ltr'>`alert = Alert.objects.create(...)`</span> |<span dir='rtl'> «هشدار بساز». </span>|
| <span dir='ltr'>`deliver_info_alert.delay(alert.id)`</span> |<span dir='rtl'> «به صف بفرست». </span>|
| <span dir='ltr'>`elapsed = time.perf_counter() - start`</span> |<span dir='rtl'> «زمان کل رو حساب کن». </span>|
| <span dir='ltr'>`return JsonResponse({...})`</span> |<span dir='rtl'> «نتیجه رو برگردون: ۲۰ هشدار، زمان، Broker». </span>|

</div>

**تکرار عمدی از درس‌های ۳ تا ۱۰:** <span dir='ltr'>`if request.method == "POST"`</span>، <span dir='ltr'>`.delay()`</span>، <span dir='ltr'>`redirect`</span>، <span dir='ltr'>`render`</span>، <span dir='ltr'>`time.perf_counter`</span> — همه توضیح داده شدند.

---

## 🚀 بخش ۸: اجرا و تست

### مرحله ۱ — اجرا با Redis (پیش‌فرض)

**ترمینال ۱ — Django:**
```powershell
python manage.py runserver
```

**ترمینال ۲ — Worker:**
```powershell
celery -A config worker -Q critical,warning,info --loglevel=info --pool=solo
```

**تست:** برو به <span dir='ltr'>`http://127.0.0.1:8000/alerts/`</span>، هشدار بفرست، Benchmark بزن، زمان رو یادداشت کن.

### مرحله ۲ — سوییچ به RabbitMQ

**ترمینال ۱ — Django:**
```powershell
$env:BROKER="rabbitmq"
python manage.py runserver
```

**ترمینال ۲ — Worker:**
```powershell
$env:BROKER="rabbitmq"
celery -A config worker -Q critical,warning,info --loglevel=info --pool=solo
```

**انتظار در Worker:** <span dir='ltr'>`Connected to amqp://guest:**@127.0.0.1:5672//`</span>

**تست:** دوباره Benchmark بزن، زمان رو با Redis مقایسه کن.

### تست دوام (Durability) با RabbitMQ

**این تست رو حتماً انجام بده — بهترین درس این پروژه‌ست:**

<div align='right' dir='rtl'>

<span dir='rtl'>1. Worker رو خاموش کن (`Ctrl+C`)</span> <br>
<span dir='rtl'>2. از داشبورد ۱۰ هشدار بفرست (با RabbitMQ)</span> <br>
<span dir='rtl'>3. Worker رو دوباره روشن کن</span> <br>
<span dir='rtl'>4. **ببین:** همه‌ی ۱۰ تسک از صف برداشته می‌شن و اجرا می‌شن — بدون از دست رفتن حتی یکی</span> <br>

</div>

> **نکته:** اگر Worker رو قبل از فرستادن هشدارها خاموش کردی و بعد از فرستادن روشن کردی، تسک‌ها در صف RabbitMQ می‌مونن و بعد از روشن شدن Worker همه اجرا می‌شن. این دوام RabbitMQ هست.

---

## ✅ بخش ۹: چک‌لیست موفقیت

<div align='right' dir='rtl'>

<span dir='rtl'>• [ ] RabbitMQ نصب و در حال اجرا (Docker، نصب‌کننده، apt، یا brew)</span> <br>
<span dir='rtl'>• [ ] داشبورد RabbitMQ روی `http://localhost:15672` باز می‌شه</span> <br>
<span dir='rtl'>• [ ] اجرا با Redis: سه صف در Worker دیده می‌شن</span> <br>
<span dir='rtl'>• [ ] هشدار <span dir='ltr'>Critical</span> ← <span dir='ltr'>`SMS+EMAIL`</span></span> <br>
<span dir='rtl'>• [ ] هشدار <span dir='ltr'>Warning</span> ← <span dir='ltr'>`EMAIL`</span></span> <br>
<span dir='rtl'>• [ ] هشدار <span dir='ltr'>Info</span> ← <span dir='ltr'>`LOG`</span></span> <br>
<span dir='rtl'>• [ ] Benchmark با Redis: زمان ثبت می‌شه</span> <br>
<span dir='rtl'>• [ ] اجرا با RabbitMQ: <span dir='ltr'>`$env:BROKER="rabbitmq"`</span></span> <br>
<span dir='rtl'>• [ ] Worker با RabbitMQ: <span dir='ltr'>`Connected to amqp://guest:**@127.0.0.1:5672//`</span></span> <br>
<span dir='rtl'>• [ ] Benchmark با RabbitMQ: زمان ثبت می‌شه</span> <br>
<span dir='rtl'>• [ ] **تست دوام:** Worker خاموش ← هشدار بفرست ← Worker روشن ← همه اجرا می‌شن</span> <br>

</div>

---

## 🧪 بخش ۱۰: عیب‌یابی

### مشکل ۱: `INTERNAL_ERROR - Feature transient_nonexcl_queues is deprecated`

**علت:** <span dir='ltr'>RabbitMQ 4.3+</span> این قابلیت رو رد می‌کنه.

**راه‌حل:** `deprecated_features.permit.transient_nonexcl_queues = true` رو به `rabbitmq.conf` اضافه کن (بخش ۴ همین درس).

### مشکل ۲: Worker با RabbitMQ وصل نمی‌شه

**علت:** RabbitMQ در حال اجرا نیست، یا آدرس اشتباهه.

**راه‌حل:** `http://localhost:15672` رو باز کن. اگه باز نشد، سرویس RabbitMQ رو روشن/ری‌استارت کن.

### مشکل ۳: Worker با Redis وصل می‌شه ولی RabbitMQ رو نمی‌بینه

**علت:** متغیر `BROKER` رو ست نکردی، یا ترمینال رو ری‌استارت نکردی.

**راه‌حل:** <span dir='ltr'>`$env:BROKER="rabbitmq"`</span> رو **قبل از** اجرای دستور Celery بزن. و مطمئن شو ترمینال جدید باز کردی.

### مشکل ۴: `Error 10061 connecting to localhost:6379`

**علت:** Redis خاموشه (برای Result Backend).

**راه‌حل:** `memurai-cli ping` رو بزن. Redis باید روشن باشه چون Result Backend همیشه Redis می‌مونه.

---

## 🧠 بخش ۱۱: جمع‌بندی و مفاهیم کلیدی

<div align='right' dir='rtl'>

<span dir='rtl'>1. **RabbitMQ** یک **Message Broker** مبتنی بر **AMQP** است — استاندارد باز برای تبادل پیام.</span> <br>
<span dir='rtl'>2. **چهار مفهوم AMQP:** <span dir='ltr'>Producer</span>، <span dir='ltr'>Exchange</span>، <span dir='ltr'>Queue</span>، <span dir='ltr'>Consumer</span>.</span> <br>
<span dir='rtl'>3. **Durable Queue** = صفی که روی دیسک ذخیره می‌شه و با ری‌استارت RabbitMQ باقی می‌مونه.</span> <br>
<span dir='rtl'>4. **Redis سریع‌تره** (in-memory) ولی **RabbitMQ دوام بیشتری داره** (disk-backed + Quorum).</span> <br>
<span dir='rtl'>5. **سوییچ با متغیر محیطی** — `BROKER=redis` یا `BROKER=rabbitmq`، بدون تغییر کد.</span> <br>
<span dir='rtl'>6. **Result Backend همیشه Redis می‌مونه** — حتی وقتی Broker عوض می‌شه.</span> <br>
<span dir='rtl'>7. **مشکل سازگاری Celery 5.4 با <span dir='ltr'>RabbitMQ 4.4+</span>** — با `deprecated_features.permit.transient_nonexcl_queues = true` حل می‌شه.</span> <br>
<span dir='rtl'>8. **راه‌حل دائمی:** ارتقا به <span dir='ltr'>Celery 5.7+</span> که از صف‌های Durable استفاده می‌کنه.</span> <br>

</div>

---

## ⚠️ بخش ۱۲: نکته امنیتی

<div align='center' dir='rtl'>

| تنظیم |<span dir='rtl'> فعلی (dev) </span>|<span dir='rtl'> نیاز production </span>|
|-------|-----------|-----------------|
| <span dir='ltr'>RabbitMQ auth</span> | <span dir='ltr'>`guest/guest`</span> |<span dir='rtl'> کاربر اختصاصی + TLS </span>|
| <span dir='ltr'>Redis auth</span> |<span dir='rtl'> ندارد </span>|<span dir='rtl'> رمز + <span dir='ltr'>`bind 127.0.0.1`</span> </span>|
| <span dir='ltr'>`SECRET_KEY`</span> |<span dir='rtl'> پیش‌فرض </span>|<span dir='rtl'> راز تصادفی در <span dir='ltr'>`.env`</span> </span>|
| <span dir='ltr'>`DEBUG`</span> | <span dir='ltr'>`True`</span> | <span dir='ltr'>`False`</span> |

</div>

**کجا پوشش می‌دهیم:** درس ۲۸ تا ۳۲ (فصل دیپلوی).

---

## ⏭ بخش ۱۳: جلسه بعد

**درس ۱۲ — کش چیست و چه چیزهایی را کش کنیم؟**

فایل: `fa/12-what-is-caching/README.md`

**قبل از جلسه بعد:** پروژه ۱۱ را یک بار دیگر از صفر بساز و کدها را **خودت تایپ کن**.
