<div align='right' dir='rtl'>

[🇬🇧 English](/projects/17-multichannel-notifications/README.md)

</div>

# پروژه ۱۷ — سیستم اعلان چندکاناله برای کلینیک

## 🎯 هدف این پروژه

یک سیستم اعلان که **برای هر پزشک** و **برای هر نوع رویداد**، **زنجیره‌ی کانال‌های خودش** رو داره:

<div align='right' dir='rtl'>

<span dir='rtl'>• **اورژانس (Emergency):** <span dir='ltr'>SMS</span> + <span dir='ltr'>Telegram</span> + <span dir='ltr'>In-App</span> — همه در صف `critical`</span> <br>
<span dir='rtl'>• **نتیجه آزمایش (Lab Result):** <span dir='ltr'>Email</span> + <span dir='ltr'>In-App</span> — در صف `default`</span> <br>
<span dir='rtl'>• **نوبت (Appointment):** <span dir='ltr'>In-App</span> — در صف `low`</span> <br>

</div>

هر کانال **صف مخصوص خودش** رو داره، پس اگه یه اورژانس بیاد، **پشت ۱۰۰۰ تا نوبت گیر نمی‌کنه**.

---

## 📚 درسنامه مرتبط

این پروژه همراه درس زیر است. **قبل از شروع، درس را بخوان:**

<div align='right' dir='rtl'>

<span dir='rtl'>• 🇮🇷 [**درس ۱۷ — سیستم اعلان چندکاناله**](/fa/17-multichannel-notifications/README.md)</span> <br>

</div>

نسخه انگلیسی:

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>🇬🇧</span> [Lesson 17 — Multi-Channel Notification System](/en/17-multichannel-notifications/README.md)</span> <br>

</div>

> ⚠️ درسنامه توضیح می‌دهد **چرا** به سیستم اعلان چندکاناله نیاز داریم و **چطور** مفاهیم Celery و <span dir='ltr'>Redis</span> (<span dir='ltr'>Fan-out</span>، <span dir='ltr'>Routing</span>، <span dir='ltr'>Priority Queue</span>، <span dir='ltr'>Idempotency</span>، <span dir='ltr'>Retry</span>) در کنار هم قرار می‌گیرند. این README توضیح می‌دهد **چطور پروژه را بسازی و اجرا کنی**.

---

## 🧠 چرا این پروژه؟

### داستان روزمره

تصور کن یه **کلینیک تخصصی** با چند پزشک داری:

<div align='right' dir='rtl'>

<span dir='rtl'>• **دکتر مریم** (متخصص قلب) — همیشه پای سیستم نیست، می‌خواد **برای هر اورژانس، SMS فوری** بگیره.</span> <br>
<span dir='rtl'>• **دکتر علی** (پوست) — ترجیح می‌ده **تلگرام** (چون اون‌جا فعال‌تره).</span> <br>
<span dir='rtl'>• **دکتر سارا** (عمومی) — فقط **نوتیفیکیشن داخل اپ** (تازه‌کاره، نمی‌خواد مزاحم بشه).</span> <br>

</div>

**مشکل:** هر پزشک، تنظیمات خودش رو داره. سیستم باید **به ازای هر پزشک** و **به ازای هر نوع رویداد**، کانال‌های مناسب رو انتخاب کنه.

### این پروژه در بازار کار چه استفاده‌ای داره؟

هر پلتفرمی که **اعلان** داره، این الگو رو داره:

<div align='right' dir='rtl'>

<span dir='rtl'>• **کلینیک / بیمارستان** — اعلان اورژانس، آزمایش، نوبت</span> <br>
<span dir='rtl'>• **LMS آموزش آنلاین** — اعلان تکلیف، افت تحصیلی، جلسه زنده</span> <br>
<span dir='rtl'>• **لجستیک** — اعلان سفارش، شکایت، تأخیر</span> <br>
<span dir='rtl'>• **DevOps** — اعلان incident، خطای دیپلوی، هشدار سرور</span> <br>
<span dir='rtl'>• **SaaS** — اعلان تمدید، خطای پرداخت، هشدار مصرف</span> <br>

</div>

**همه‌ی این‌ها، یک الگوی مشترک دارن:** «رویداد ← تنظیمات کاربر ← چند کانال ← صف با اولویت».

---

## 🛠️ چه چیزهایی می‌سازیم؟

<div align='right' dir='rtl'>

<span dir='rtl'>1. **مدل <span dir='ltr'>`Doctor`</span>** — پزشک (اسم، ایمیل، تلفن، chat_id تلگرام)</span> <br>
<span dir='rtl'>2. **مدل <span dir='ltr'>`NotificationPreference`</span>** — تنظیمات هر پزشک برای هر رویداد (کدوم کانال‌ها فعال باشن)</span> <br>
<span dir='rtl'>3. **مدل <span dir='ltr'>`Event`</span>** — رویداد (اورژانس، آزمایش، نوبت)</span> <br>
<span dir='rtl'>4. **مدل <span dir='ltr'>`Notification`</span>** — هر ارسال (برای هر رویداد، برای هر کانال)</span> <br>
<span dir='rtl'>5. **تسک <span dir='ltr'>`dispatch_event`</span>** — Fan-out: یه رویداد، چند کانال</span> <br>
<span dir='rtl'>6. **چهار تسک کانال** — <span dir='ltr'>`send_sms`</span>، <span dir='ltr'>`send_telegram`</span>، <span dir='ltr'>`send_email`</span>، <span dir='ltr'>`send_in_app`</span></span> <br>
<span dir='rtl'>7. **داشبورد** — فرم ایجاد رویداد + نمایش زنده‌ی اعلان‌ها</span> <br>

</div>

---

## 📁 ساختار پروژه

```
17-multichannel-notifications/
├── config/
│   ├── __init__.py
│   ├── celery.py
│   ├── settings.py
│   └── urls.py
├── notify/
│   ├── models.py
│   ├── tasks.py
│   ├── views.py
│   ├── urls.py
│   ├── apps.py
│   ├── management/commands/seed_data.py
│   ├── templates/notify/dashboard.html
│   └── static/notify/style.css
└── manage.py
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

---

## 🚀 اجرا (سه ترمینال)

### ترمینال ۱ — راه‌اندازی

```bash
cd projects/17-multichannel-notifications
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_data
```

> **نکته:** `seed_data` سه پزشک با تنظیمات مختلف می‌سازد (10 preference).

### ترمینال ۲ — Django

```bash
python manage.py runserver 8002
```

### ترمینال ۳ — Worker صف `critical`

```bash
celery -A config worker -Q critical --loglevel=info --pool=solo -n critical@%h
```

### ترمینال ۴ — Worker صف `default,low`

```bash
celery -A config worker -Q default,low --loglevel=info --pool=solo -n default_low@%h
```

---

## 🧪 تست

### تست ۱ — اورژانس برای دکتر مریم

<div align='right' dir='rtl'>

<span dir='rtl'>1. برو به <span dir='ltr'>`http://127.0.0.1:8002/`</span></span> <br>
<span dir='rtl'>2. **<span dir='ltr'>Event Type</span>:** <span dir='ltr'>Emergency</span></span> <br>
<span dir='rtl'>3. **<span dir='ltr'>Doctor</span>:** <span dir='ltr'>Dr. Maryam Ahmadi</span></span> <br>
<span dir='rtl'>4. **<span dir='ltr'>Patient</span>:** <span dir='ltr'>P-1234</span></span> <br>
<span dir='rtl'>5. **<span dir='ltr'>Message</span>:** <span dir='ltr'>«Patient #P-1234 has critical blood pressure!»</span></span> <br>
<span dir='rtl'>6. **<span dir='ltr'>Dispatch Event</span>**</span> <br>

</div>

**انتظار در ترمینال `critical`:**
```
[SMS] → 09121111111: Patient #P-1234 has critical blood pressure!
[TELEGRAM] chat_id=100001: Patient #P-1234 has critical blood pressure!
succeeded: 'In-app notification stored'
```

**انتظار در داشبورد:** ۳ اعلان (<span dir='ltr'>sms</span>، <span dir='ltr'>telegram</span>، <span dir='ltr'>in_app</span>) همه `sent`

### تست ۲ — نتیجه آزمایش برای دکتر علی

<div align='right' dir='rtl'>

**<span dir='ltr'>Event Type</span>:** <span dir='ltr'>Lab Result</span>، **<span dir='ltr'>Doctor</span>:** <span dir='ltr'>Dr. Ali Rezaei</span>

</div>

**انتظار در ترمینال `default,low`:**
```
Subject: [Clinic] LAB_RESULT
To: ali@clinic.com
...
```

**انتظار در داشبورد:** ۱ اعلان (email) <span dir='ltr'>`sent`</span>

### تست ۳ — نوبت برای دکتر سارا

<div align='right' dir='rtl'>

**<span dir='ltr'>Event Type</span>:** <span dir='ltr'>Appointment</span>، **<span dir='ltr'>Doctor</span>:** <span dir='ltr'>Dr. Sara Hosseini</span>

</div>

**انتظار:** ۱ اعلان (in_app) <span dir='ltr'>`sent`</span> در صف <span dir='ltr'>`low`</span>

---

## ⚠️ نکته‌ی مهم: چرا ایمیل توی ترمینال Django نیست؟

**این یه ویژگیه، نه باگ.** بذار ساده توضیح بدم:

<div align='right' dir='rtl'>

<span dir='rtl'>• **Django (منشی)** فقط پیغام رو می‌گیره و به Redis (صندوق پست) می‌فرسته. بلافاصله برمی‌گرده.</span> <br>
<span dir='rtl'>• **Worker (پیک)** پیغام رو از Redis برمی‌داره و تابع `send_mail` رو صدا می‌زنه.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`EMAIL_BACKEND = "console"`</span> به **پیک** می‌گه: «به‌جای فرستادن واقعی، متن رو توی **ترمینال خودت** چاپ کن».</span> <br>

</div>

**پس متن ایمیل توی ترمینال Worker چاپ می‌شه، نه ترمینال Django.** این دقیقاً هدف Celery هست — جدا کردن کارهای سنگین از Django.

---

## 🌐 چطور تلگرام رو واقعی کنیم؟ (اختیاری)

توی این پروژه، تلگرام **شبیه‌سازی** شده (چاپ در ترمینال). ولی اگه می‌خوای **پیام واقعی** ببینی، این مراحل رو دنبال کن:

### قدم ۱: ساخت بات تلگرام

<div align='right' dir='rtl'>

<span dir='rtl'>1. توی تلگرام، به [<span dir='ltr'>@BotFather</span>](https://t.me/BotFather) پیام بده.</span> <br>
<span dir='rtl'>2. دستور <span dir='ltr'>`/newbot`</span> رو بزن.</span> <br>
<span dir='rtl'>3. اسم بات رو وارد کن (مثلاً `MyClinicBot`).</span> <br>
<span dir='rtl'>4. یوزرنیم بات رو وارد کن (باید به `bot` ختم بشه، مثلاً `my_clinic_test_bot`).</span> <br>
<span dir='rtl'>5. BotFather یه **TOKEN** بهت می‌ده. مثل <span dir='ltr'>`123456789:ABCdefGhIJKlmNoPQRsTUVwxyZ`</span>. این رو کپی کن.</span> <br>

</div>

### قدم ۲: پیدا کردن chat_id خودت

<div align='right' dir='rtl'>

<span dir='rtl'>1. توی تلگرام، به بات خودت پیام بده: `/start`</span> <br>
<span dir='rtl'>2. توی مرورگر، این آدرس رو باز کن:</span> <br>

<div align='left' dir='ltr'>

   ```
   https://api.telegram.org/bot<TOKEN>/getUpdates
   ```
</div>

   (به‌جای <span dir='ltr'>`<TOKEN>`</span>، توکن خودت رو بذار) <br>
<span dir='rtl'>3. توی پاسخ JSON، دنبال <span dir='ltr'>`"chat":{"id":123456789`</span> بگرد. اون عدد، **chat_id** توئه.</span> <br>

</div>

### قدم ۳: نصب `requests`

```powershell
pip install requests
```

و به `requirements.txt` اضافه کن:
```text
requests==2.32.3
```

### قدم ۴: جایگزینی `send_telegram` در `tasks.py`

```python
import requests
from django.conf import settings

@shared_task(bind=True, autoretry_for=(Exception,), max_retries=3, retry_backoff=True)
def send_telegram(self, notification_id):
    notif = Notification.objects.get(id=notification_id)
    doctor = notif.event.doctor

    if not doctor.telegram_chat_id:
        raise Exception(f"Dr. {doctor.name} has no telegram_chat_id")

    token = settings.TELEGRAM_BOT_TOKEN
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    response = requests.post(url, json={
        "chat_id": doctor.telegram_chat_id,
        "text": notif.event.message,
    }, timeout=10)
    response.raise_for_status()

    notif.status = Notification.Status.SENT
    notif.sent_at = timezone.now()
    notif.save(update_fields=["status", "sent_at"])
    return f"Telegram sent to chat {doctor.telegram_chat_id}"
```

### قدم ۵: اضافه کردن TOKEN به `settings.py`

```python
TELEGRAM_BOT_TOKEN = "123456789:ABCdefGhIJKlmNoPQRsTUVwxyZ"  # ← توکن خودت
```

### قدم ۶: تنظیم `telegram_chat_id` برای پزشک

توی `seed_data.py`، مقدار `telegram_chat_id` رو با chat_id واقعی خودت عوض کن. یا از پنل ادمین.

**حالا هر بار که یه اورژانس برای دکتر مریم ثبت کنی، یه پیام واقعی توی تلگرامت می‌بینی!** 🎉

---

## ✅ چک‌لیست موفقیت

<div align='right' dir='rtl'>

<span dir='rtl'>• [ ] <span dir='ltr'>`memurai-cli ping`</span> ← `PONG`</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>`python manage.py migrate`</span> بدون خطا</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>`python manage.py seed_data`</span> ← 3 doctors, 10 preferences</span> <br>
<span dir='rtl'>• [ ] سه ترمینال روشن (<span dir='ltr'>Django</span> + <span dir='ltr'>critical</span> + <span dir='ltr'>default_low</span>)</span> <br>
<span dir='rtl'>• [ ] تست ۱ (اورژانس - مریم): ۳ اعلان <span dir='ltr'>sent</span>، <span dir='ltr'>SMS</span> و Telegram در critical</span> <br>
<span dir='rtl'>• [ ] تست ۲ (آزمایش - علی): ۱ اعلان email sent، در default_low</span> <br>
<span dir='rtl'>• [ ] تست ۳ (نوبت - سارا): ۱ اعلان in_app sent، در low</span> <br>
<span dir='rtl'>• [ ] داشبورد هر ۲ ثانیه به‌روز می‌شه</span> <br>
<span dir='rtl'>• [ ] (اختیاری) تلگرام واقعی با BotFather</span> <br>

</div>

---

## 🧠 مفاهیم کلیدی

<div align='right' dir='rtl'>

<span dir='rtl'>1. <span dir='ltr'>**Fan-out**</span> — یه رویداد، چند کانال. `dispatch_event` روی preferences می‌گرده.</span> <br>
<span dir='rtl'>2. **Routing با <span dir='ltr'>`apply_async(queue=...)`</span>** — صف صریح بر اساس نوع رویداد.</span> <br>
<span dir='rtl'>3. <span dir='ltr'>**Priority Queues**</span> — <span dir='ltr'>`critical`</span>، <span dir='ltr'>`default`</span>، <span dir='ltr'>`low`</span> جدا. اورژانس پشت نوبت گیر نمی‌کنه.</span> <br>
<span dir='rtl'>4. <span dir='ltr'>**Idempotency**</span> — <span dir='ltr'>`unique_together = ("event", "channel")`</span> روی <span dir='ltr'>`Notification`</span> + <span dir='ltr'>`get_or_create`</span>.</span> <br>
<span dir='rtl'>5. <span dir='ltr'>**Retry**</span> — <span dir='ltr'>`autoretry_for=(Exception,)`</span> + <span dir='ltr'>`max_retries=3`</span> + <span dir='ltr'>`retry_backoff=True`</span>.</span> <br>
<span dir='rtl'>6. **تنظیمات per-event-per-doctor** — <span dir='ltr'>`NotificationPreference`</span> با <span dir='ltr'>`unique_together`</span>.</span> <br>
<span dir='rtl'>7. **چهار کانال** — <span dir='ltr'>SMS</span>، <span dir='ltr'>Telegram</span>، <span dir='ltr'>Email</span>، <span dir='ltr'>In-App</span>، هر کدام یه تسک جدا.</span> <br>
<span dir='rtl'>8. **صف صریح با `apply_async`** — کنترل کامل روی صف، بدون `task_routes`.</span> <br>
<span dir='rtl'>9. **مدیریت خطا** — اگه تلگرام fail شد، retry می‌شه، بعد `FAILURE` می‌شه.</span> <br>
<span dir='rtl'>10. <span dir='ltr'>**`EMAIL_BACKEND = console`**</span> — برای dev، متن ایمیل توی ترمینال Worker چاپ می‌شه.</span> <br>

</div>

---

## ⚠️ امنیت

<div align='center' dir='rtl'>

| تنظیم |<span dir='rtl'> فعلی (dev) </span>|<span dir='rtl'> نیاز production </span>|
|-------|-----------|-----------------|
| <span dir='ltr'>`SECRET_KEY`</span> |<span dir='rtl'> پیش‌فرض </span>|<span dir='rtl'> راز تصادفی در <span dir='ltr'>`.env`</span> </span>|
| <span dir='ltr'>`DEBUG`</span> | <span dir='ltr'>`True`</span> | <span dir='ltr'>`False`</span> |
| <span dir='ltr'>`TELEGRAM_BOT_TOKEN`</span> |<span dir='rtl'> داخل کد </span>|<span dir='rtl'> در <span dir='ltr'>`.env`</span> (فقط) </span>|
| <span dir='ltr'>Redis auth</span> |<span dir='rtl'> ندارد </span>|<span dir='rtl'> رمز + <span dir='ltr'>`bind 127.0.0.1`</span> </span>|
| <span dir='ltr'>SMS API</span> |<span dir='rtl'> شبیه‌سازی </span>| <span dir='ltr'>Kavenegar</span> / <span dir='ltr'>Twilio</span> |

</div>

**کجا پوشش می‌دهیم:** درس ۲۸ تا ۳۲ (فصل دیپلوی).

---

## ⏭ جلسه بعد

**درس ۱۸ — Web Scraping Pipeline**

فایل: `fa/18-web-scraping-pipeline/README.md`
