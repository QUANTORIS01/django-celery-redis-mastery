<div align='right' dir='rtl'>

[🇬🇧 English](/projects/01-why-async/README.md)

</div>

# پروژه ۰۱ — چرا غیرهمزمانی؟

## 🎯 هدف این پروژه

در این پروژه، با ساخت **سه اسکریپت ساده**، تفاوت **اجرای همزمان** و **غیرهمزمان** رو
با چشم خودت می‌بینی و می‌فهمی **چرا به صف تسک (Task Queue) نیاز داریم**.

---

## 📚 درسنامه مرتبط

این پروژه همراه درس زیر است. **قبل از شروع، درس را بخوان:**

<div align='right' dir='rtl'>

<span dir='rtl'>• 🇮🇷 [**درس ۱ — چرا به صف تسک نیاز داریم؟**](/fa/01-why-task-queue/README.md)</span> <br>

</div>

نسخه انگلیسی درس:

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='rtl'>🇬🇧</span> [Lesson 1 — Why Do We Need a Task Queue?](/en/01-why-task-queue/README.md)</span> <br>

</div>

---

## 📁 ساختار پروژه

```
01-why-async/
├── .venv/                  ← محیط مجازی (خودت می‌سازی)
├── README.md               ← نسخه انگلیسی همین فایل
├── README.fa.md            ← همین فایل (فارسی)
├── sync_send.py            ← نسخه همزمان (کند)
├── async_send.py           ← نسخه با Thread (سریع‌تر)
└── async_problems.py       ← نشان دادن مشکلات Thread
```

---

## 🧰 پیش‌نیاز

<div align='right' dir='rtl'>

<span dir='rtl'>• **Python 3.10** یا بالاتر</span> <br>
<span dir='rtl'>• هیچ پکیج اضافه‌ای لازم نیست.</span> <br>
<span dir='rtl'>• هیچ نیازی به Redis یا Celery در این پروژه **نیست**.</span> <br>

</div>

---

## 🚀 چطور اجرا کنم؟

```bash
cd projects/01-why-async     # ۱. ورود به پوشه پروژه

python -m venv .venv         # ۲. ساخت محیط مجازی

# ۳. فعال‌سازی محیط مجازی
source .venv/bin/activate    # Linux / macOS
# .venv\Scripts\activate     # Windows (CMD)
# .venv\Scripts\Activate.ps1 # Windows (PowerShell)

# ۴. اجرای سه اسکریپت
python sync_send.py
python async_send.py
python async_problems.py
```

---

## ✅ چک‌لیست موفقیت

قبل از رفتن به درس بعد، مطمئن شو:

<div align='right' dir='rtl'>

<span dir='rtl'>• [ ] `python sync_send.py` ← حدود **۱۰ ثانیه** طول می‌کشه.</span> <br>
<span dir='rtl'>• [ ] `python async_send.py` ← حدود **۲ ثانیه** طول می‌کشه.</span> <br>
<span dir='rtl'>• [ ] `python async_problems.py` ← حداقل یک `RuntimeError` می‌بینی.</span> <br>
<span dir='rtl'>• [ ] در `async_problems.py` **نمی‌تونی** تشخیص بدی کدوم تسک موفق و کدوم ناموفق بود.</span> <br>

</div>

اگه همه تیک خورد ← ✅ **پروژه با موفقیت کار می‌کنه** ← برو درس بعد.

---

## 🧠 نتیجه‌گیری

<p dir='rtl'>
Thread سریع‌تره، ولی:
</p>

<div align='right' dir='rtl'>

<span dir='rtl'>• ❌ **پایدار نیست** (اگه برنامه کرش کنه، تسک‌ها گم می‌شن).</span> <br>
<span dir='rtl'>• ❌ **retry خودکار** نداره.</span> <br>
<span dir='rtl'>• ❌ **وضعیت تسک‌ها** رو ذخیره نمی‌کنه.</span> <br>
<span dir='rtl'>• ❌ روی **چند سرور** توزیع نمی‌شه.</span> <br>

</div>

پس به **صف تسک (Celery)** و **Redis** نیاز داریم. در درس بعدی (درس ۲)، Redis رو
معرفی و راه‌اندازی می‌کنیم.

---

## ⏭ جلسه بعد

پروژه <span dir='ltr'>`02-...`</span> — Redis چیست و چطور به عنوان صف استفاده می‌شود.
