<div align='right' dir='rtl'>

[🇬🇧 English](/en/00-introduction/README.md)

</div>

# درس صفرم — آشنایی با دوره و نقشه راه

## 👋 این دوره چیه؟

این یک دوره **کاملاً پروژه‌محور** برای یادگیری **Celery** (سلری) و **Redis** (ردیس) در **Django** (جنگو) است.

از **صفر** شروع می‌کنیم:

<div align='right' dir='rtl'>

<span dir='rtl'>• اول می‌فهمیم **چرا** به صف تسک نیاز داریم.</span> <br>
<span dir='rtl'>• بعد **Redis** رو نصب و راه‌اندازی می‌کنیم.</span> <br>
<span dir='rtl'>• بعد **Celery** رو وارد پروژه جنگو می‌کنیم.</span> <br>
<span dir='rtl'>• بعد **۷ پروژه واقعی** می‌سازیم.</span> <br>
<span dir='rtl'>• و در آخر پروژه‌ها رو **داکرایز و دیپلوی** می‌کنیم.</span> <br>

</div>

**هدف نهایی:** بعد از این دوره، هر پروژه جنگویی که به صف تسک یا کش نیاز داشته باشه، بتونی حرفه‌ای پیاده‌سازی کنی.

---

## 🎯 این دوره برای کیه؟

<div align='right' dir='rtl'>

<span dir='rtl'>• کسی که **پایتون** بلده (حداقل یه پروژه ساده نوشته باشه).</span> <br>
<span dir='rtl'>• کسی که **جنگو** رو در سطح مقدماتی بلده (مدل، ویو، URL، فرم).</span> <br>
<span dir='rtl'>• کسی که می‌خواد کارهای طولانی (ارسال ایمیل، پردازش عکس، گزارش‌گیری) رو از پاسخ HTTP جدا کنه.</span> <br>
<span dir='rtl'>• کسی که می‌خواد داده‌های پرتکرار رو کش کنه و سایتش سریع‌تر بشه.</span> <br>

</div>

**اگه پایتون یا جنگو رو تازه شروع کردی، بهتره اول اون‌ها رو تموم کنی.**
این دوره فرض می‌کنه اصول پایتون و جنگو رو می‌دونی.

---

## 📚 چی یاد می‌گیری؟

در پایان این دوره:

<div align='right' dir='rtl'>

<span dir='rtl'>1. می‌فهمی **چرا** و **کِی** باید از صف تسک استفاده کنی.</span> <br>
<span dir='rtl'>2. **Redis** رو روی هر سیستم‌عاملی نصب و راه‌اندازی می‌کنی.</span> <br>
<span dir='rtl'>3. **Celery** رو در پروژه جنگو پیکربندی می‌کنی.</span> <br>
<span dir='rtl'>4. تسک‌های ساده، زمان‌بندی‌شده، زنجیره‌ای و موازی می‌نویسی.</span> <br>
<span dir='rtl'>5. خطاها، retry (تلاش مجدد) و idempotency (تکرارپذیری امن) رو مدیریت می‌کنی.</span> <br>
<span dir='rtl'>6. صف‌های اولویت‌دار و <span dir='ltr'>Dead-Letter</span> Queue (صف تسک‌های شکست‌خورده) می‌سازی.</span> <br>
<span dir='rtl'>7. **Redis** رو به عنوان **کش** در جنگو پیکربندی می‌کنی.</span> <br>
<span dir='rtl'>8. کش رو درست مدیریت می‌کنی (<span dir='ltr'>TTL</span>، <span dir='ltr'>invalidation</span>، <span dir='ltr'>cache stampede</span>).</span> <br>
<span dir='rtl'>9. پروژه‌های **Celery + Redis** رو با **Docker** اجرا و دیپلوی می‌کنی.</span> <br>
<span dir='rtl'>10. چالش‌های واقعی تولید (visibility_timeout، تک‌رشته‌ای بودن Redis، مقیاس‌پذیری) رو می‌شناسی.</span> <br>

</div>

---

## 🗺️ نقشه راه دوره

<div align='center' dir='rtl'>

| فصل | موضوع | جلسات |
|-----|--------|-------|
| ۱ |<span dir='rtl'> مبانی و معماری </span>| ۰۱–۰۵ |
| ۲ |<span dir='rtl'> شروع کار با Celery در جنگو </span>| ۰۶–۰۹ |
| ۳ |<span dir='rtl'> مفاهیم پیشرفته Celery </span>| ۱۰–۱۵ |
| ۴ |<span dir='rtl'> کش کردن با Redis </span>| ۱۶–۱۹ |
| ۵ |<span dir='rtl'> پروژه‌های عملی </span>| ۲۰–۲۷ |
| ۶ |<span dir='rtl'> تکمیلی: داکر و دیپلوی </span>| ۲۸–۳۲ |

</div>

---

## 🧰 پیش‌نیازها

### نرم‌افزاری

<div align='right' dir='rtl'>

<span dir='rtl'>• **Python 3.10** یا بالاتر</span> <br>
<span dir='rtl'>• **Django 4.x** یا <span dir='ltr'>**5.x**</span></span> <br>
<span dir='rtl'>• یک ادیتور کد (VS Code، PyCharm، …)</span> <br>
<span dir='rtl'>• **Git** (برای کلون کردن ریپازیتوری)</span> <br>

</div>

### دانشی

<div align='right' dir='rtl'>

<span dir='rtl'>• اصول پایتون (متغیر، تابع، کلاس، لیست، دیکشنری)</span> <br>
<span dir='rtl'>• اصول جنگو (مدل، ویو، URL، مایگریشن)</span> <br>
<span dir='rtl'>• کار با ترمینال (<span dir='ltr'>cd</span>، ls، اجرای دستورات)</span> <br>

</div>

**اگه یکی از این‌ها رو نداری، نگران نباش.**
در جلسات اول، هر چیزی که لازم باشه رو **به زبان خیلی ساده** توضیح می‌دیم.

---

## 🗂️ ساختار ریپازیتوری

```
django-celery-redis-mastery/
├── fa/           ← مستندات فارسی جلسه‌به‌جلسه
├── en/           ← مستندات انگلیسی جلسه‌به‌جلسه
├── projects/     ← پروژه‌های عملی (کد + README دوزبانه)
└── deployment/   ← راهنمای دیپلوی و داکر
```

**نکته مهم:** شماره هر پروژه با شماره درسنامه‌ای که بهش مربوطه یکیه.
مثلاً پروژه <span dir='ltr'>`projects/01-why-async/`</span> مربوطه به درس <span dir='ltr'>`01-why-task-queue`</span>.

---

## 🧭 هر جلسه چطور تنظیم شده؟

هر جلسه از این دوره، ۴ بخش داره:

<div align='right' dir='rtl'>

<span dir='rtl'>1. **توضیح مفهوم** — به زبان ساده، با مثال روزمره.</span> <br>
<span dir='rtl'>2. **پروژه عملی** — قدم‌به‌قدم، با **تشریح خط‌به‌خط** کد.</span> <br>
<span dir='rtl'>3. **اجرا و تأیید** — چک‌لیست موفقیت پروژه.</span> <br>
<span dir='rtl'>4. **جمع‌بندی و ارتباط با جلسه بعد.**</span> <br>

</div>

کد پروژه داخل پوشه <span dir='ltr'>`projects/XX-.../`</span> قرار داره.
مستندات داخل <span dir='ltr'>`fa/XX-.../README.md`</span> و <span dir='ltr'>`en/XX-.../README.md`</span>.

---

## 🚀 چطور از این ریپازیتوری استفاده کنم؟

<div align='right' dir='rtl'>

<span dir='rtl'>1. ریپازیتوری رو کلون کن:</span> <br>

</div>

   ```bash
   git clone https://github.com/QUANTORIS01/django-celery-redis-mastery.git
   cd django-celery-redis-mastery
   ```

<div align='right' dir='rtl'>

<span dir='rtl'>2. برو به <span  dir='ltr'>`fa/01-why-task-queue/README.md`</span> (یا نسخه انگلیسی <span  dir='ltr'>`en/01-why-task-queue/README.md`</span>).</span> <br>
<span dir='rtl'>3. جلسات رو **به ترتیب** بخون و پروژه‌ها رو **خودت بساز**.</span> <br>
<span dir='rtl'>4. برای هر پروژه، اول <span  dir='ltr'>`README.fa.md`</span> (یا <span  dir='ltr'>`README.md`</span>) رو بخون، بعد کدها رو تایپ کن.</span> <br>
<span dir='rtl'>5. قبل از رفتن به جلسه بعد، **چک‌لیست موفقیت پروژه** رو رد کن.</span> <br>

</div>

**یه توصیه مهم:** کدها رو **کپی نکن**. **خودت تایپ کن.** این کار باعث می‌شه مطالب عمیقاً توی ذهنت جا بگیره.

---

## ❌ این دوره چی نیست؟

<div align='right' dir='rtl'>

<span dir='rtl'>• ❌ آموزش پایتون از صفر نیست.</span> <br>
<span dir='rtl'>• ❌ آموزش جنگو از صفر نیست.</span> <br>
<span dir='rtl'>• ❌ مرجع رسمی Celery و Redis نیست. (ما روی **کاربرد عملی** تمرکز می‌کنیم.)</span> <br>
<span dir='rtl'>• ❌ آموزش FastAPI نیست. (نسخه FastAPI در آینده ساخته می‌شه.)</span> <br>

</div>

---

## ⚡ شروع سریع (خلاصه یک‌خطی)

<div align='right' dir='rtl'>

```text
1. جلسه ۰ (همین) ← جلسه ۱ ← ...
2. برای هر جلسه: README پروژه رو بخون ← کد رو تایپ کن ← اجرا کن ← چک‌لیست ← برو جلسه بعد.
3. در پایان: پروژه‌ها رو با داکر دیپلوی کن.
```

</div>

---

## ⏭ آماده‌ای؟

برو به **درس ۱ — چرا به صف وظایف نیاز داریم؟** (`fa/01-why-task-queue/README.md`) و با هم اولین پروژه رو می‌سازیم. 🚀
