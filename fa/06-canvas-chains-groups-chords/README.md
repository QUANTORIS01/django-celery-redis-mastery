<div align='right' dir='rtl'>

[🇬🇧 English](/en/06-canvas-chains-groups-chords/README.md)

</div>

# درس ۶ — <span dir='ltr'>Canvas</span>: <span dir='ltr'>Chain</span>، <span dir='ltr'>Group</span> و Chord
# (گردش کارهای پیچیده با Celery)

## 🎯 هدف این درس

در پایان این درس:

<div align='right' dir='rtl'>

<span dir='rtl'>• می‌فهمی **Canvas** چیست و چرا یک تسک تنها کافی نیست.</span> <br>
<span dir='rtl'>• با سه مفهوم اصلی Canvas آشنا می‌شوی: **Chain** (زنجیره)، **Group** (گروه)، **Chord** (آکورد).</span> <br>
<span dir='rtl'>• می‌فهمی چرا ترتیب اجرای تسک‌ها در Canvas حیاتی است.</span> <br>
<span dir='rtl'>• **باگ کلاسیک <span dir='ltr'>`.s()`</span> و <span dir='ltr'>`.si()`</span>** را کامل می‌فهمی — همان باگی که خودمان در این پروژه بهش خوردیم.</span> <br>
<span dir='rtl'>• با `link_error` آشنا می‌شوی و می‌فهمی چطور خطا را در Canvas مدیریت کنی.</span> <br>
<span dir='rtl'>• **خط‌به‌خط** کدهای پروژه ۰۶ را کامل می‌فهمی.</span> <br>
<span dir='rtl'>• می‌فهمی کجا از Chain استفاده کنی، کجا از Group، و کجا از Chord.</span> <br>

</div>

**پیش‌نیاز:** این درس را بعد از درس ۵ بخوان. اگر پروژه ۰۵ را نساختی، برگرد و اول آن را کامل کن.

---

## 📖 بخش ۱: Canvas چیست؟ (به زبان خیلی ساده)

### یک تعریف ساده

<div align='right' dir='rtl'>

<span dir='rtl'>**Canvas یعنی «نقشه‌ی گردش کار»**. به‌جای اینکه خودت تسک‌ها را دستی به هم وصل کنی، **یک نقشه** تعریف می‌کنی و Celery آن را اجرا می‌کند.</span>

</div>

### چرا Canvas لازم است؟

تا الان (درس ۱ تا ۵)، هر تسک را **جدا** صدا می‌زدیم:

```python
send_welcome_email.delay(email)
```

یک تسک، یک کار، تمام. اما در دنیای واقعی، یک کار بزرگ معمولاً **چند مرحله** دارد. مثلاً:

<div align='right' dir='rtl'>

<span dir='rtl'>• **پردازش سفارش:** بررسی موجودی ← قیمت‌گذاری ← رزرو ← پرداخت ← تأیید</span> <br>
<span dir='rtl'>• **پردازش تصویر:** دریافت فایل ← تغییر اندازه ← اضافه کردن واترمارک ← آپلود به فضای ابری ← ارسال اعلان</span> <br>
<span dir='rtl'>• **اسکرپ سایت:** دریافت صفحه ← استخراج داده ← پاک‌سازی ← ذخیره در دیتابیس ← ارسال گزارش</span> <br>

</div>

اگر این مراحل را **دستی** صدا بزنی، دو مشکل پیش می‌آید:

**مشکل ۱: جهنم callback**
هر تسک در پایان خودش تسک بعدی را صدا می‌زند. اگر یکی خطا بدهد، بقیه بی‌صدا متوقف می‌شوند. و اگر بخواهی ترتیب را عوض کنی، باید همه‌جا را ویرایش کنی.

**مشکل ۲: هماهنگی موازی**
اگر بخواهی ۳ مرحله را همزمان اجرا کنی و بعد از اتمام همه یک کار نهایی انجام دهی، باید خودت شمارشگر و قفل مدیریت کنی. پیچیده و پر از باگ.

<div align='right' dir='rtl'>

<span dir='rtl'>**Canvas این دو مشکل را حل می‌کند.** نقشه را یک‌جا تعریف می‌کنی و Celery خودش اجرا، هماهنگی و مدیریت خطا را انجام می‌دهد.</span>

</div>

### سه مفهوم اصلی Canvas

<p dir='rtl'>
Canvas سه ابزار اصلی دارد:
</p>

<div align='center' dir='rtl'>

| مفهوم | به زبان ساده | مثال روزمره |
|-------|---------------|--------------|
| <span dir='ltr'>**Chain**</span> |<span dir='rtl'> تسک‌ها پشت سر هم </span>|<span dir='rtl'> دومینو </span>|
| <span dir='ltr'>**Group**</span> |<span dir='rtl'> تسک‌ها موازی </span>|<span dir='rtl'> چند کارمند که همزمان کار می‌کنند </span>|
| <span dir='ltr'>**Chord**</span> |<span dir='rtl'> موازی، بعد جمع‌بندی </span>|<span dir='rtl'> آشپزخانه رستوران (چند غذا موازی، بعد گارسون همه را یک‌جا می‌برد) </span>|

</div>

---

## 📖 بخش ۲: Chain — تسک‌ها پشت سر هم

### تشبیه: دومینو

تصور کن یه ردیف دومینو چیده‌ای. **اولین قطعه می‌افتد، بعد دومی، بعد سومی.** ترتیب دقیقاً حفظ می‌شود.

### ویژگی کلیدی Chain

**خروجی هر مرحله، به‌طور خودکار ورودی مرحله‌ی بعدی می‌شود.**

مثال:

```python
from celery import chain

result = chain(
    step_one.s(arg1),
    step_two.s(),
    step_three.s(),
).apply_async()
```

**چی اتفاق می‌افتد؟**

<div align='right' dir='rtl'>

<span dir='rtl'>1. `step_one(arg1)` اجرا می‌شود ← خروجی‌اش `X` است.</span> <br>
<span dir='rtl'>2. `X` به‌طور خودکار به `step_two` می‌رود ← خروجی‌اش `Y` است.</span> <br>
<span dir='rtl'>3. `Y` به‌طور خودکار به `step_three` می‌رود ← خروجی‌اش `Z` است.</span> <br>
<span dir='rtl'>4. نتیجه‌ی نهایی `Z` است.</span> <br>

</div>

**نکته‌ی مهم:** <span dir='ltr'>`step_two.s()`</span> **بدون آرگومان** نوشته شده، چون آرگومانش از مرحله‌ی قبل می‌آید.

### مثال واقعی در این پروژه

```python
chain(
    reserve_stock.s(order_id),      # ← خروجی pricing
    charge_payment.s(order_id),     # ← خروجی reserve
    send_confirmation.s(order_id),  # ← خروجی charge
)
```

<div align='right' dir='rtl'>

<span dir='rtl'>`reserve_stock` خروجی‌اش را به `charge_payment` می‌دهد، `charge_payment` به `send_confirmation`. یک دومینوی کامل.

</div>

---

## 📖 بخش ۳: Group — تسک‌ها موازی

### تشبیه: چند کارمند

تصور کن یک شرکت داری. سه کارمند داری. یک روز، به هر کدام یک کار جداگانه می‌دهی: **همزمان شروع می‌کنند، هر کس در زمان خودش تمام می‌کند.**

### ویژگی کلیدی Group

**همه‌ی تسک‌ها همزمان شروع می‌شوند. نتیجه‌ی همه در یک لیست جمع می‌شود.**

مثال:

```python
from celery import group

result = group(
    check_stock.s(product_1),
    check_stock.s(product_2),
    check_stock.s(product_3),
).apply_async()

print(result.get())  # [result1, result2, result3]
```

**چی اتفاق می‌افتد؟**

<div align='right' dir='rtl'>

<span dir='rtl'>1. هر سه تسک **همزمان** به صف می‌روند.</span> <br>
<span dir='rtl'>2. سه Worker (یا یک Worker با پردازش همزمان) هر سه را اجرا می‌کنند.</span> <br>
<span dir='rtl'>3. نتیجه یک **لیست** است: `[r1, r2, r3]`.</span> <br>

</div>

**نکته‌ی مهم:** Group تضمین نمی‌کند کدام اول تمام می‌شود. فقط می‌گوید «همه را اجرا کن و نتایج را جمع کن».

### مثال واقعی در این پروژه

```python
stock_checks = group(
    check_stock.s(order_id, 101),
    check_stock.s(order_id, 102),
    check_stock.s(order_id, 103),
)
```

سه بررسی موجودی، **همزمان**. به‌جای ۹ ثانیه متوالی، ۳ ثانیه موازی.

---

## 📖 بخش ۴: Chord — موازی، بعد جمع‌بندی

### تشبیه: آشپزخانه رستوران

تصور کن ۵ سفارش غذا داری. آشپزها **همزمان** هر ۵ را می‌پزند. وقتی **همه** آماده شدند، **گارسون همه را یک‌جا به میز می‌برد** و مشتری را سرو می‌کند.

گارسون نمی‌تواند قبل از آماده شدن **همه** غذاها سرو کند. Chord دقیقاً همین رفتار را دارد.

### ویژگی کلیدی Chord

<div align='right' dir='rtl'>

<span dir='rtl'>**<span dir='ltr'>Chord</span> = Group + یک callback نهایی**</span>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>• مرحله ۱ (header): تسک‌های موازی</span> <br>
<span dir='rtl'>• مرحله ۲ (body): یک تسک که بعد از اتمام **همه‌ی** header اجرا می‌شود و **لیست نتایج** را دریافت می‌کند.</span> <br>

</div>

مثال:

```python
from celery import chord, group

result = chord(
    group(
        fetch_price.s(symbol_1),
        fetch_price.s(symbol_2),
        fetch_price.s(symbol_3),
    ),
    calculate_average.s(),   # ← این بعد از همه اجرا می‌شود
).apply_async()
```

**چی اتفاق می‌افتد؟**

<div align='right' dir='rtl'>

<span dir='rtl'>1. سه تسک `fetch_price` **همزمان** اجرا می‌شوند.</span> <br>
<span dir='rtl'>2. **بعد از اتمام هر سه**، تسک `calculate_average` با لیست نتایج اجرا می‌شود.</span> <br>
<span dir='rtl'>3. نتیجه‌ی نهایی، خروجی `calculate_average` است.</span> <br>

</div>

**تفاوت Chord با <span dir='ltr'>Group</span>:** Group فقط نتایج را جمع می‌کند، ولی Chord یک کار **بعد از** همه انجام می‌دهد.

### مثال واقعی در این پروژه

```python
pricing = chord(
    group(
        calculate_tax.si(order_id),
        apply_discount.si(order_id),
    ),
    aggregate_pricing.s(order_id),   # ← بعد از هر دو اجرا می‌شود
)
```

<div align='right' dir='rtl'>

<span dir='rtl'>`calculate_tax` و `apply_discount` موازی. بعد از هر دو، `aggregate_pricing` با **لیست** <span dir='ltr'>`[{"tax": 9.99}, {"discount": 5.00}]`</span> صدا زده می‌شود و قیمت نهایی را حساب می‌کند.</span>

</div>

---

## 📖 بخش ۵: باگ کلاسیک <span dir='ltr'>`.s()`</span> و <span dir='ltr'>`.si()`</span>

### یک هشدار جدی

این بخش **مهم‌ترین** بخش این درس است. اگر اشتباه کنی، به خطای زیر می‌خوری:

```
TypeError: calculate_tax() takes 2 positional arguments but 3 were given
```

ما خودمان در ساخت این پروژه به این باگ خوردیم. بذار دقیق توضیح بدم.

### تفاوت <span dir='ltr'>`.s()`</span> و <span dir='ltr'>`.si()`</span>

<div align='center' dir='rtl'>

| امضا | نام کامل | چه می‌کند |
|------|-----------|-----------|
| <span dir='ltr'>`.s(arg)`</span> |<span dir='rtl'> Signature (mutable) </span>|<span dir='rtl'> آرگومان‌ها را نگه می‌دارد **و** نتیجه‌ی مرحله‌ی قبل را هم به‌عنوان اولین آرگومان می‌گیرد. </span>|
| <span dir='ltr'>`.si(arg)`</span> |<span dir='rtl'> Signature Immutable </span>|<span dir='rtl'> فقط آرگومان‌ها را نگه می‌دارد. نتیجه‌ی مرحله‌ی قبل را **نادیده می‌گیرد**. </span>|

</div>

### مثال دقیق

فرض کن این زنجیره را داری:

```python
chain(
    step_a.s(),
    step_b.s(x),
    step_c.si(y),
)
```

**در حین اجرا چه اتفاقی می‌افتد؟**

<div align='right' dir='rtl'>

<span dir='rtl'>1. <span dir='ltr'>`step_a()`</span> اجرا می‌شود ← نتیجه <span dir='ltr'>`R_a`</span></span> <br>
<span dir='rtl'>2. <span dir='ltr'>`step_b`</span> با <span dir='ltr'>`(R_a, x)`</span> صدا زده می‌شود ← نتیجه <span dir='ltr'>`R_b`</span></span> <br>
<span dir='rtl'>3. <span dir='ltr'>`step_c`</span> با <span dir='ltr'>`(y)`</span> صدا زده می‌شود (توجه: <span dir='ltr'>`R_b`</span> نادیده گرفته شد) ← نتیجه <span dir='ltr'>`R_c`</span></span> <br>

</div>

پس **قاعده**:

<div align='right' dir='rtl'>

<span dir='rtl'>• تسکی که **به نتیجه‌ی مرحله قبل نیاز دارد** ← <span dir='ltr'>`.s()`</span></span> <br>
<span dir='rtl'>• تسکی که **به نتیجه‌ی مرحله قبل نیازی ندارد** ← <span dir='ltr'>`.si()`</span></span> <br>

</div>

### چرا در Chord حیاتی است؟

در این پروژه، Chord ما این است:

```python
chord(
    group(
        calculate_tax.si(order_id),       # ← si
        apply_discount.si(order_id),      # ← si
    ),
    aggregate_pricing.s(order_id),
)
```

اگر `si` را `s` می‌نوشتیم، اتفاق بدی می‌افتاد:

**سناریوی اشتباه (<span dir='ltr'>`.s()`</span> به‌جای <span dir='ltr'>`.si()`</span>):**

<div align='right' dir='rtl'>

<span dir='rtl'>1. `stock_checks` تمام می‌شود ← نتیجه `[r1, r2, r3]`</span> <br>
<span dir='rtl'>2. Celery می‌خواهد `calculate_tax` را صدا بزند.</span> <br>
<span dir='rtl'>3. چون <span dir='ltr'>`.s()`</span> استفاده شده، Celery نتیجه‌ی `stock_checks` را **به‌عنوان اولین آرگومان** می‌گذارد.</span> <br>
<span dir='rtl'>4. پس `calculate_tax` با `([r1, r2, r3], order_id)` صدا زده می‌شود — یعنی **سه** آرگومان (با `self`).</span> <br>
<span dir='rtl'>5. اما `calculate_tax(self, order_id)` فقط **دو** آرگومان می‌گیرد.</span> <br>
<span dir='rtl'>6. خطای `TypeError: takes 2 positional arguments but 3 were given` ← **دقیقاً همان چیزی که بهش خوردیم!**</span> <br>

</div>

**راه‌حل:** `calculate_tax` و `apply_discount` با `si` نوشته شوند، چون به نتیجه‌ی `stock_checks` نیازی ندارند.

### قاعده‌ی طلایی

**هر تسکی که در یک `chain` بعد از یک `group` یا `chord` قرار دارد و به نتیجه‌ی قبلی نیاز ندارد ← <span dir='ltr'>`.si()`</span>**

اگر شک کردی، به خودت این سؤال را بپرس: **«این تسک به خروجی مرحله‌ی قبلی نیاز دارد؟»**

<div align='right' dir='rtl'>

<span dir='rtl'>• اگر **بله** ← <span dir='ltr'>`.s()`</span></span> <br>
<span dir='rtl'>• اگر **نه** ← <span dir='ltr'>`.si()`</span></span> <br>

</div>

---

## 📖 بخش ۶: `link_error` — مدیریت خطا در Canvas

### مشکل

در یک زنجیره‌ی طولانی (<span dir='ltr'>Chain</span> / <span dir='ltr'>Group</span> / <span dir='ltr'>Chord</span>)، اگر یکی از تسک‌ها خطا بدهد، **بقیه‌ی زنجیره چه می‌شود؟**

پاسخ: در حالت عادی، Celery بقیه را **اجرا نمی‌کند** (چون به نتیجه‌ی تسک قبلی نیاز دارند). اما خبری از **مدیریت خطا** نیست — نه لاگ می‌نویسد، نه کسی می‌فهمد.

### راه‌حل: `link_error`

<div align='right' dir='rtl'>

<span dir='rtl'>`link_error` یک **callback خطا** است: وقتی تسک شکست خورد، Celery به‌طور خودکار این تابع را صدا می‌زند.</span>

</div>

مثال:

```python
check_stock.s(order_id, product_id).set(
    link_error=handle_workflow_error.s(order_id=order_id)
)
```

**چی اتفاق می‌افتد؟**

<div align='right' dir='rtl'>

<span dir='rtl'>1. `check_stock` اجرا می‌شود.</span> <br>
<span dir='rtl'>2. اگر موفق شد ← عادی ادامه می‌دهد، `handle_workflow_error` صدا زده نمی‌شود.</span> <br>
<span dir='rtl'>3. اگر شکست خورد ← `handle_workflow_error` به‌طور خودکار صدا زده می‌شود و **اطلاعات خطا** را می‌گیرد.</span> <br>

</div>

### امضای `handle_workflow_error`

```python
@shared_task
def handle_workflow_error(request, exc, traceback, order_id=None):
    ...
```

**سه آرگومان اول اجباری هستند:**

<div align='center' dir='rtl'>

| آرگومان | چه چیزی است |
|---------|---------------|
| <span dir='ltr'>`request`</span> |<span dir='rtl'> اطلاعات تسکی که خطا داد (task_id، آرگومان‌ها، …) </span>|
| <span dir='ltr'>`exc`</span> |<span dir='rtl'> شیء Exception (متن خطا) </span>|
| <span dir='ltr'>`traceback`</span> |<span dir='rtl'> ردیابی کامل خطا (کجا رخ داد) </span>|

</div>

آرگومان‌های بعدی (`order_id`) اختیاری هستند و از <span dir='ltr'>`.s(order_id=order_id)`</span> می‌آیند.

---

## 🧪 بخش ۷: تشریح خط‌به‌خط کد پروژه ۰۶

قبل از شروع، یک یادآوری دوستانه:

> **این بخش، قلب درس است.** قرار نیست فقط کد را ببینی. قرار است **بفهمی چرا هر خط را نوشتیم**. پس هر جا کلمه‌ی تخصصی دیدی، کنارش یک مثال روزمره هم هست. و هر جا مفهوم جدیدی بود، بهت می‌گم «یادت هست در بخش X چی گفتیم؟».

---

### فایل `requirements.txt` — فهرست پکیج‌ها

```text
Django==5.0.6
celery==5.4.0
redis>=6.1.0
packaging==24.2
```

**این فایل چه کار می‌کند؟**  
مثل **لیست خرید** است. قبل از شروع آشپزی، لیست می‌نویسی که چی لازم داری. <span dir='ltr'>`pip install -r requirements.txt`</span> این لیست را می‌خواند و همه را نصب می‌کند.

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | توضیح کامل + مثال |
|----|-------------------|
| <span dir='ltr'>`Django==5.0.6`</span> |<span dir='rtl'> فریم‌ورک جنگو، **دقیقاً** نسخه ۵.۰.۶. دو مساوی (<span dir='ltr'>`==`</span>) یعنی «این نسخه و نه هیچ نسخه‌ی دیگر». مثل این است که بگویی «فقط برند X، نه برند Y». </span>|
| <span dir='ltr'>`celery==5.4.0`</span> |<span dir='rtl'> کتابخانه‌ی Celery، دقیقاً ۵.۴.۰. </span>|
| <span dir='ltr'>`redis>=6.1.0`</span> |<span dir='rtl'> کلاینت Redis برای پایتون، **حداقل** ۶.۱.۰. علامت <span dir='ltr'>`>=`</span> یعنی «این نسخه یا بالاتر». چرا نه دقیق؟ چون `kombu` (زیرمجموعه‌ی Celery) می‌گوید «من به ۶.۱.۰ یا بالاتر نیاز دارم»، پس اجازه می‌دهیم نسخه‌های جدیدتر هم نصب شوند. </span>|
| <span dir='ltr'>`packaging==24.2`</span> |<span dir='rtl'> یک کتابخانه‌ی کوچک که `kombu` برای **مقایسه‌ی نسخه‌ها** استفاده می‌کند. بدون آن، Celery در بعضی محیط‌ها بالا نمی‌آید. </span>|

</div>

---

### فایل `config/celery.py` — مغز Celery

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
این فایل **قلب Celery** است. Celery قبل از اینکه بتواند تسک‌ها را اجرا کند، باید بداند **تنظیمات کجاست**، **پکیج‌ها کدام‌اند**، و **تسک‌ها کجا هستند**. همه‌ی این‌ها اینجا تعریف می‌شوند.

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | توضیح کامل + مثال |
|----|-------------------|
| <span dir='ltr'>`import os`</span> |<span dir='rtl'> ماژول <span dir='ltr'>`os`</span> (Operating System) را وارد می‌کنیم. کارش دسترسی به **متغیرهای محیطی سیستم‌عامل** است. مثل یک دفترچه که می‌توانی در آن بنویسی «نام من X است» و هر برنامه‌ای بتواند بخواند. </span>|
| <span dir='ltr'>`from celery import Celery`</span> |<span dir='rtl'> از پکیج `celery`، **فقط** کلاس `Celery` را وارد می‌کنیم. <span dir='ltr'>`from X import Y`</span> یعنی «از X، چیز Y را بیاور». </span>|
| <span dir='ltr'>`os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")`</span> |<span dir='rtl'> **حیاتی‌ترین خط این فایل.** چرا؟ چون Celery **قبل از** جنگو بالا می‌آید و نمی‌داند تنظیمات جنگو کجاست. این خط بهش می‌گوید: «اگر کسی از قبل تنظیمات جنگو را معرفی نکرده، از `config.settings` استفاده کن». `setdefault` یعنی «اگر از قبل تنظیم شده، دست نزن». مثال روزمره: مثل اینکه قبل از رفتن به مهمانی، آدرس را به راننده بدهی. </span>|
| <span dir='ltr'>`app = Celery("config")`</span> |<span dir='rtl'> یک **نمونه (instance)** از Celery می‌سازیم و اسمش را `app` می‌گذاریم. <span dir='ltr'>`"config"`</span> فقط یک نام است (معمولاً اسم پوشه‌ی پروژه). از این به بعد، هر جا Celery لازم است، از همین `app` استفاده می‌کنیم. </span>|
| <span dir='ltr'>`app.config_from_object("django.conf:settings", namespace="CELERY")`</span> |<span dir='rtl'> به Celery می‌گوییم: «تنظیماتت را از **فایل تنظیمات جنگو** بخوان، ولی فقط کلیدهایی که با <span dir='ltr'>`CELERY_`</span> شروع می‌شوند». یعنی `CELERY_BROKER_URL` را می‌بیند، ولی `SECRET_KEY` را نه. مثال: مثل یک کارمند که فقط نامه‌های با مهر خاص را باز می‌کند. </span>|
| <span dir='ltr'>`app.autodiscover_tasks()`</span> |<span dir='rtl'> **بدون این خط، Celery هیچ تسکی را نمی‌شناسد.** این خط به Celery می‌گوید: «خودت برو در همه‌ی اپ‌های نصب‌شده (مثل `orders`)، دنبال فایل `tasks.py` بگرد و تسک‌های داخلش را ثبت کن». مثال: مثل اینکه به یک کتابدار بگویی «برو در همه قفسه‌ها بگرد و کتاب‌های با جلد قرمز را پیدا کن». </span>|
| <span dir='ltr'>`app.conf.broker_connection_retry_on_startup = True`</span> |<span dir='rtl'> اگر Worker **در لحظه‌ی شروع** نتوانست به <span dir='ltr'>Broker</span> (Redis) وصل شود، به جای کرش کردن، دوباره تلاش کند. مثال: مثل اینکه وقتی اینترنت قطع می‌شود، به جای اینکه صفحه‌ی خطا ببینی، مرورگر خودکار retry کند. </span>|

</div>

---

### فایل `config/__init__.py` — کلید روشن کردن Celery

```python
from .celery import app as celery_app

__all__ = ("celery_app",)
```

**این فایل چه کار می‌کند؟**  
**این فایل تضمین می‌کند که Celery از همان لحظه‌ی اول بالا آمدن جنگو لود شود.** بدون این فایل، Celery هرگز لود نمی‌شود و Worker تسک‌ها را پیدا نمی‌کند.

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | توضیح کامل + مثال |
|----|-------------------|
| <span dir='ltr'>`from .celery import app as celery_app`</span> |<span diir='rtl'> از فایل `celery.py` در همین پوشه، شیء `app` را وارد می‌کنیم و اسمش را `celery_app` می‌گذاریم. نقطه (`.`) یعنی «همین پوشه». `as` یعنی «با این اسم جدید صدایش کن». مثال: یک شیء را که اسمش `app` بود، حالا `celery_app` صدا می‌زنیم تا با بقیه‌ی `app`ها قاطی نشود. </span>|
| <span dir='ltr'>`__all__ = ("celery_app",)`</span> |<span diir='rtl'> یک متغیر **استاندارد پایتون**. می‌گوید: «وقتی کسی از این ماژول <span dir='ltr'>`import *`</span> کرد، فقط این اسم‌ها را بیاور». **این خط تضمین می‌کند جنگو در همان لحظه‌ی اول بالا آمدن، این فایل را اجرا کند** و Celery لود شود. </span>|

</div>

**چرا این فایل حیاتی است؟ (مثال زنده)**

تصور کن جنگو یک ساختمان است. وقتی ساختمان روشن می‌شود، **قبل از هر چیز** فایل <span dir='ltr'>`__init__.py`</span> پوشه‌ی `config` اجرا می‌شود. ما از این فرصت استفاده می‌کنیم و Celery را همین‌جا روشن می‌کنیم. نتیجه: به محض اینکه جنگو بالا بیاید، Celery هم بالاست.

---

### فایل `config/settings.py` — تنظیمات Celery

**تغییر ۱:** <span dir='ltr'>`"orders",`</span> را به `INSTALLED_APPS` اضافه کن.

**تغییر ۲:** در انتهای فایل، این خطوط را اضافه کن:

```python
# ===== Celery Configuration =====
CELERY_BROKER_URL = "redis://localhost:6379/0"
CELERY_RESULT_BACKEND = "redis://localhost:6379/1"
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = "Asia/Tehran"
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True

# ===== Canvas-specific settings =====
CELERY_TASK_TRACK_STARTED = True
CELERY_RESULT_EXPIRES = 3600
CELERY_TASK_TIME_LIMIT = 300
CELERY_TASK_SOFT_TIME_LIMIT = 240
```

**این تنظیمات چه کار می‌کنند؟**  
مثل **داشبورد ماشین** هستند. Celery ماشین است، این تنظیمات می‌گویند بنزین چه باشد، سرعت سقف چقدر باشد، چراغ‌ها چه رنگی باشند.

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | توضیح کامل + مثال |
|----|-------------------|
| <span dir='ltr'>`CELERY_BROKER_URL = "redis://localhost:6379/0"`</span> |<span dir='rtl'> **آدرس صف (Broker).** <span dir='ltr'>`redis://`</span> یعنی پروتکل (از Redis استفاده می‌کنیم). `localhost` یعنی همین کامپیوتر. `6379` پورت پیش‌فرض Redis. <span dir='ltr'>`/0`</span> یعنی **دیتابیس شماره ۰**. **مثال:** آدرس انبار که کارها را موقتاً در آن می‌ریزیم. یادت هست در درس ۲ گفتیم <span dir='ltr'>Redis</span> 16 دیتابیس دارد؟ ما از دیتابیس ۰ برای صف و دیتابیس ۱ برای نتایج استفاده می‌کنیم تا با هم قاطی نشوند. </span>|
| <span dir='ltr'>`CELERY_RESULT_BACKEND = "redis://localhost:6379/1"`</span> |<span dir='rtl'> **آدرس محل ذخیره‌ی نتایج.** <span dir='ltr'>`/1`</span> یعنی **دیتابیس شماره ۱**. نتیجه‌ی هر تسک (موفق/ناموفق/خروجی) اینجا ذخیره می‌شود. </span>|
| <span dir='ltr'>`CELERY_ACCEPT_CONTENT = ["json"]`</span> |<span dir='rtl'> Celery فقط محتوای **JSON** را قبول کند. **چرا؟** JSON یک فرمت متنی ساده و امن است. **برخلاف `pickle`** که می‌تواند کد مخرب اجرا کند. این خط یک لایه‌ی امنیتی است. </span>|
| <span dir='ltr'>`CELERY_TASK_SERIALIZER = "json"`</span> |<span dir='rtl'> تسک‌ها (پیام‌هایی که به صف می‌روند) با فرمت JSON بسته‌بندی شوند. **مثال:** مثل اینکه بخواهی نامه بفرستی، باید داخل پاکت باشد. JSON پاکت ما است. </span>|
| <span dir='ltr'>`CELERY_RESULT_SERIALIZER = "json"`</span> |<span dir='rtl'> نتایج تسک‌ها هم با JSON ذخیره شوند. </span>|
| <span dir='ltr'>`CELERY_TIMEZONE = "Asia/Tehran"`</span> |<span dir='rtl'> منطقه زمانی Celery. **مثال:** برای تسک‌های زمان‌بندی‌شده (که در درس ۷ می‌بینیم) لازم است تا بدانیم «ساعت ۲ بامداد» یعنی چه ساعتی. </span>|
| <span dir='ltr'>`CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True`</span> |<span dir='rtl'> اگر Worker در شروع نتوانست به Broker وصل شود، دوباره تلاش کند. </span>|
| <span dir='ltr'>`CELERY_TASK_TRACK_STARTED = True`</span> |<span dir='rtl'> وضعیت `STARTED` (در حال اجرا) را فعال می‌کند. **بدون این،** کاربر فقط `PENDING` و `SUCCESS` را می‌بیند، نمی‌فهمد تسک در حال اجراست یا هنوز در صف است. </span>|
| <span dir='ltr'>`CELERY_RESULT_EXPIRES = 3600`</span> |<span dir='rtl'> **مخصوص Canvas، حیاتی.** نتایج بعد از ۱ ساعت (۳۶۰۰ ثانیه) **خودکار منقضی** می‌شوند. **چرا؟** چون **Chord از کلیدهای موقت در Redis استفاده می‌کند** (که در بخش‌های بعد دقیق می‌بینیم) و اگر پاک نشوند، Redis **پر می‌شود** و از کار می‌افتد. </span>|
| <span dir='ltr'>`CELERY_TASK_TIME_LIMIT = 300`</span> |<span dir='rtl'> سقف **سخت** ۵ دقیقه برای هر تسک. اگر تسکی بیش از این طول بکشد، **کشته** می‌شود. **مثال:** مثل اینکه به کارمند بگویی «اگر کاری بیش از ۵ دقیقه طول کشید، رهایش کن و برو کار بعدی». </span>|
| <span dir='ltr'>`CELERY_TASK_SOFT_TIME_LIMIT = 240`</span> |<span dir='rtl'> سقف **نرم** ۴ دقیقه. در این لحظه یک **استثنا** raise می‌شود تا تسک فرصت داشته باشد خودش را تمیز کند (مثلاً فایل موقت را پاک کند) قبل از اینکه در ۵ دقیقه کشته شود. </span>|

</div>

---

### فایل `config/urls.py` — مسیرهای اصلی

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("orders/", include("orders.urls")),
]
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | توضیح کامل + مثال |
|----|-------------------|
| <span dir='ltr'>`from django.contrib import admin`</span> |<span dir='rtl'> پنل مدیریت جنگو را وارد می‌کنیم. </span>|
| <span dir='ltr'>`from django.urls import path, include`</span> |<span dir='rtl'> `path` برای تعریف مسیر، `include` برای «وارد کردن» URLهای یک اپ دیگر. **مثال:** `include` مثل این است که به یک دفترچه‌ی بزرگ بگویی «بقیه‌ی آدرس‌ها را در دفترچه‌ی کوچک اپ `orders` پیدا کن». </span>|
| <span dir='ltr'>`path("admin/", admin.site.urls),`</span> |<span dir='rtl'> آدرس <span dir='ltr'>`/admin/`</span> به پنل مدیریت جنگو. </span>|
| <span dir='ltr'>`path("orders/", include("orders.urls")),`</span> |<span dir='rtl'> هر آدرسی که با <span dir='ltr'>`orders/`</span> شروع شود، به فایل <span dir='ltr'>`orders/urls.py`</span> هدایت شود. </span>|

</div>

---

### فایل `orders/models.py` — ساختار دیتابیس

```python
import uuid
from django.db import models


class Order(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        PROCESSING = "processing", "Processing"
        COMPLETED = "completed", "Completed"
        FAILED = "failed", "Failed"

    order_number = models.CharField(max_length=32, unique=True)
    customer_email = models.EmailField()
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.PENDING
    )
    workflow_id = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order {self.order_number} - {self.status}"


class WorkflowLog(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="logs")
    step = models.CharField(max_length=64)
    status = models.CharField(max_length=16)
    message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.order.order_number} | {self.step} | {self.status}"
```

**این فایل چه کار می‌کند؟**  
دو **جدول دیتابیس** تعریف می‌کند:

<div align='right' dir='rtl'>

<span dir='rtl'>• **`Order`:** هر سفارش با شماره، ایمیل، مبلغ، وضعیت.</span> <br>
<span dir='rtl'>• **`WorkflowLog`:** لاگ هر مرحله از گردش کار (که به ما می‌گوید کدام مرحله کجا شکست خورد).</span> <br>

</div>

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | توضیح کامل + مثال |
|----|-------------------|
| <span dir='ltr'>`import uuid`</span> |<span dir='rtl'> ماژول `uuid` برای تولید **شناسه‌های یکتا**. UUID = یک رشته‌ی تصادفی مثل <span dir='ltr'>`a1b2c3d4-e5f6-7890-abcd-ef1234567890`</span>. احتمال تکرارش تقریباً صفر است. </span>|
| <span dir='ltr'>`from django.db import models`</span> |<span dir='rtl'> ماژول مدل‌های جنگو. هر مدلی که تعریف می‌کنیم، یک جدول دیتابیس می‌شود. </span>|
| <span dir='ltr'>`class Order(models.Model):`</span> |<span dir='rtl'> مدل سفارش. `models.Model` یعنی «این کلاس یک جدول دیتابیس است». </span>|
| <span dir='ltr'>`class Status(models.TextChoices):`</span> |<span dir='rtl'> یک **enum** (شمارش) برای وضعیت سفارش. `TextChoices` یک کلاس کمکی جنگو است. **مثال روزمره:** مثل چراغ راهنمایی که فقط سه حالت دارد (قرمز/زرد/سبز)، سفارش هم فقط چهار حالت دارد. </span>|
| <span dir='ltr'>`PENDING = "pending", "Pending"`</span> |<span dir='rtl'> یک جفت <span dir='ltr'>`(value, label)`</span>. `value` چیزی است که در دیتابیس ذخیره می‌شود (همیشه انگلیسی و کوچک). `label` چیزی است که در پنل ادمین نشان داده می‌شود (می‌تواند فارسی باشد). </span>|
| <span dir='ltr'>`PROCESSING = "processing", "Processing"`</span> |<span dir='rtl'> وضعیت «در حال پردازش». </span>|
| <span dir='ltr'>`COMPLETED = "completed", "Completed"`</span> |<span dir='rtl'> وضعیت «تکمیل شده». </span>|
| <span dir='ltr'>`FAILED = "failed", "Failed"`</span> |<span dir='rtl'> وضعیت «ناموفق». </span>|
| <span dir='ltr'>`order_number = models.CharField(max_length=32, unique=True)`</span> |<span dir='rtl'> شماره سفارش. `CharField` یعنی رشته‌ی متنی با حداکثر ۳۲ کاراکتر. `unique=True` یعنی دو سفارش **نمی‌توانند** شماره یکسان داشته باشند. **مثال:** مثل شماره پلاک ماشین که تکراری نیست. </span>|
| <span dir='ltr'>`customer_email = models.EmailField()`</span> |<span dir='rtl'> ایمیل مشتری. `EmailField` یک نوع خاص از `CharField` است که **خودکار** ایمیل را اعتبارسنجی می‌کند (مثلاً اگر `@` نداشته باشد، خطا می‌دهد). </span>|
| <span dir='ltr'>`amount = models.DecimalField(max_digits=10, decimal_places=2)`</span> |<span dir='rtl'> مبلغ سفارش. **چرا `DecimalField` و نه `FloatField`؟** چون `FloatField` برای پول مناسب نیست (خطای گرد کردن دارد). مثلاً `0.1 + 0.2` در float می‌شود <span dir='ltr'>`0.30000000000000004`</span>. `DecimalField` این مشکل را ندارد. `max_digits=10` حداکثر ۱۰ رقم. `decimal_places=2` دو رقم اعشار. </span>|
| <span dir='ltr'>`status = models.CharField(max_length=16, choices=Status.choices, default=Status.PENDING)`</span> |<span dir='rtl'> وضعیت سفارش. `choices=Status.choices` یعنی **فقط مقادیر enum مجاز** هستند. <span dir='ltr'>`default=Status.PENDING`</span> یعنی سفارش جدید با «در انتظار» شروع می‌شود. </span>|
| <span dir='ltr'>`workflow_id = models.CharField(max_length=255, blank=True)`</span> |<span dir='rtl'> **مخصوص Canvas.** شناسه‌ی کل workflow را نگه می‌دارد تا بتوانیم وضعیت کل زنجیره را پیگیری کنیم. `blank=True` یعنی می‌تواند خالی باشد (چون تا وقتی تسک شروع نشود، این id وجود ندارد). </span>|
| <span dir='ltr'>`created_at = models.DateTimeField(auto_now_add=True)`</span> |<span dir='rtl'> زمان ساخت. `auto_now_add=True` یعنی هنگام `create` خودکار پر می‌شود و دیگر قابل تغییر نیست. </span>|
| <span dir='ltr'>`def __str__(self): return f"Order {self.order_number} - {self.status}"`</span> |<span dir='rtl'> **متد نمایش.** وقتی در پنل ادمین یا shell چاپ می‌شود، این متن نمایش داده می‌شود (به‌جای چیزی مثل <span dir='ltr'>`<Order: Order object (1)>`</span>). </span>|
| <span dir='ltr'>`class WorkflowLog(models.Model):`</span> |<span dir='rtl'> **جدول لاگ.** هر مرحله از workflow اینجا ثبت می‌شود. </span>|
| <span dir='ltr'>`order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="logs")`</span> |<span dir='rtl'> اتصال به سفارش. `ForeignKey` یعنی «هر لاگ متعلق به یک سفارش است». `on_delete=CASCADE` یعنی اگر سفارش حذف شد، لاگ‌ها هم حذف شوند. <span dir='ltr'>`related_name="logs"`</span> یعنی از سمت سفارش می‌توانی <span dir='ltr'>`order.logs.all()`</span> بزنی. **مثال:** مثل اینکه هر صورت‌حساب متعلق به یک مشتری باشد، و اگر مشتری حذف شود، صورت‌حساب‌هایش هم پاک شوند. </span>|
| <span dir='ltr'>`step = models.CharField(max_length=64)`</span> |<span dir='rtl'> نام مرحله. مثلاً <span dir='ltr'>`"check_stock"`</span>، <span dir='ltr'>`"charge_payment"`</span>، … </span>|
| <span dir='ltr'>`status = models.CharField(max_length=16)`</span> |<span dir='rtl'> وضعیت این مرحله. مثلاً <span dir='ltr'>`"started"`</span>، <span dir='ltr'>`"done"`</span>، <span dir='ltr'>`"failed"`</span>. </span>|
| <span dir='ltr'>`message = models.TextField(blank=True)`</span> |<span dir='rtl'> پیام اضافی. `TextField` برای متن بلند. `blank=True` یعنی می‌تواند خالی باشد. </span>|
| <span dir='ltr'>`attempted_at` → `created_at = models.DateTimeField(auto_now_add=True)`</span> |<span dir='rtl'> زمان ثبت این لاگ. </span>|

</div>

---

### فایل `orders/tasks.py` — قلب پروژه (این بخش را با دقت بخوان!)

این فایل **مهم‌ترین فایل پروژه** است. هر خط آن باید کامل فهمیده شود. پس با دقت پیش می‌رویم و هر جا لازم شد، مفاهیم درس را دوباره یادآوری می‌کنیم.

#### قسمت اول: importها و تابع کمکی

```python
import time
import random

from celery import shared_task, chain, group, chord
from celery.utils.log import get_task_logger

from .models import Order, WorkflowLog

logger = get_task_logger(__name__)


def log_step(order_id, step, status, message=""):
    WorkflowLog.objects.create(
        order_id=order_id, step=step, status=status, message=message
    )
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | توضیح کامل + مثال |
|----|-------------------|
| <span dir='ltr'>`import time`</span> |<span dir='rtl'> ماژول `time` برای `sleep`. <span dir='ltr'>`time.sleep(1)`</span> برنامه را **۱ ثانیه** متوقف می‌کند. **مثال:** مثل وقتی که می‌خواهی ادای کسی که در حال فکر کردن است را دربیاوری، ۱ ثانیه صبر می‌کنی. </span>|
| <span dir='ltr'>`import random`</span> |<span dir='rtl'> برای تولید اعداد تصادفی. <span dir='ltr'>`random.random()`</span> عددی بین ۰ و ۱ برمی‌گرداند. **مثال:** مثل شیر یا خط انداختن. از این برای شبیه‌سازی خطا استفاده می‌کنیم. </span>|
| <span dir='ltr'>`from celery import shared_task, chain, group, chord`</span> |<span dir='rtl'> **چهار ابزار اصلی این درس.** `shared_task` برای تبدیل تابع به تسک، و <span dir='ltr'>`chain`</span>/<span dir='ltr'>`group`</span>/<span dir='ltr'>`chord`</span> برای ساخت Canvas. </span>|
| <span dir='ltr'>`from celery.utils.log import get_task_logger`</span> |<span dir='rtl'> یک لاگر استاندارد از Celery. لاگ‌ها در ترمینال Worker چاپ می‌شوند. </span>|
| <span dir='ltr'>`from .models import Order, WorkflowLog`</span> |<span dir='rtl'> مدل‌های سفارش و لاگ. نقطه (`.`) یعنی «همین پوشه». </span>|
| <span dir='ltr'>`logger = get_task_logger(__name__)`</span> |<span dir='rtl'> لاگر مخصوص این ماژول. <span dir='ltr'>`__name__`</span> یعنی «اسم این فایل»، که در لاگ‌ها نشان داده می‌شود تا بفهمیم لاگ از کجا آمده. </span>|
| <span dir='ltr'>`def log_step(order_id, step, status, message=""):`</span> |<span dir='rtl'> **تابع کمکی.** هر بار که یک مرحله شروع یا تمام می‌شود، این تابع صدا زده می‌شود تا لاگ ثبت کند. **چرا این تابع را ساختیم؟** چون در همه‌ی تسک‌ها همین کار را تکرار می‌کردیم. جای این تکرار، یک تابع ساختیم و از همه‌جا صدایش می‌زنیم. </span>|
| <span dir='ltr'>`WorkflowLog.objects.create(...)`</span> |<span dir='rtl'> یک ردیف جدید در جدول `WorkflowLog` بساز. `create` یعنی «بساز و ذخیره کن». </span>|
| <span dir='ltr'>`order_id=order_id, step=step, status=status, message=message`</span> |<span dir='rtl'> مقادیر ستون‌های جدول. </span>|

</div>

---

#### قسمت دوم: تسک `check_stock` — بررسی موجودی

```python
@shared_task(bind=True, max_retries=3, retry_backoff=True)
def check_stock(self, order_id, product_id):
    log_step(order_id, "check_stock", "started")
    time.sleep(1)
    in_stock = random.random() > 0.1
    if not in_stock:
        log_step(order_id, "check_stock", "failed", "Out of stock")
        raise Exception(f"Product {product_id} out of stock")
    log_step(order_id, "check_stock", "done", f"Product {product_id} in stock")
    return {"product_id": product_id, "in_stock": True}
```

**این تسک چه کار می‌کند؟**  
بررسی می‌کند که آیا یک کالا در انبار موجود است یا نه. **در این پروژه، ۹۰٪ مواقع موجود است** (شبیه‌سازی شده). اگر نبود، خطا می‌دهد.

**تشریح خط به خط (کامل، با تکرار مفاهیم درس):**

<div align='center' dir='rtl'>

| خط | توضیح کامل + مثال |
|----|-------------------|
| <span dir='ltr'>`@shared_task(bind=True, max_retries=3, retry_backoff=True)`</span> |<span dir='rtl'> **دکوراتور تسک.** این خط تابع زیرین را به یک **تسک Celery** تبدیل می‌کند. یادت هست در درس ۳ گفتیم بدون <span dir='ltr'>`@shared_task`</span>، تابع فقط یک تابع معمولی پایتون است و Celery نمی‌شناسدش؟ **پارامترها:** <br><span dir='rtl'>• `bind=True`: اولین پارامتر تابع `self` می‌شود و به `self.request` دسترسی دارد (که در این تسک استفاده نمی‌کنیم، ولی در تسک‌های دیگر استفاده می‌کنیم).</span> <br><span dir='rtl'>• `max_retries=3`: حداکثر ۳ بار تلاش. اگر تلاش سوم هم شکست خورد، تسک `FAILURE` می‌شود.</span> <br><span dir='rtl'>• `retry_backoff=True`: بین تلاش‌ها فاصله‌ی افزایشی بگذار (<span dir='ltr'>۰s</span> ← <span dir='ltr'>۲s</span> ← <span dir='ltr'>۴s</span>). **مثال:** مثل اینکه وقتی کسی جواب تلفن را نمی‌دهد، بار اول ۲ ثانیه، بار دوم ۴ ثانیه، بار سوم ۸ ثانیه صبر کنی.</span> </span>|
| <span dir='ltr'>`def check_stock(self, order_id, product_id):`</span> |<span dir='rtl'> تعریف تسک. `self` به‌خاطر `bind=True`. دو ورودی: `order_id` (شماره سفارش) و `product_id` (شماره محصول). </span>|
| <span dir='ltr'>`log_step(order_id, "check_stock", "started")`</span> |<span dir='rtl'> به لاگ بگو «مرحله‌ی بررسی موجودی برای این سفارش شروع شد». </span>|
| <span dir='ltr'>`time.sleep(1)`</span> |<span dir='rtl'> ۱ ثانیه صبر کن. **چرا؟** برای شبیه‌سازی زمان واقعی. در دنیای واقعی، بررسی موجودی ممکن است یک کوئری دیتابیس یا یک API call باشد که ۱ ثانیه طول بکشد. </span>|
| <span dir='ltr'>`in_stock = random.random() > 0.1`</span> |<span dir='rtl'> یک عدد تصادفی بین ۰ و ۱ بگیر. اگر **بزرگ‌تر از ۰.۱** بود (یعنی ۹۰٪ مواقع)، کالا موجود است. **چرا ۰.۱؟** برای شبیه‌سازی ۱۰٪ ناموجودی. </span>|
| <span dir='ltr'>`if not in_stock:`</span> |<span dir='rtl'> اگر کالا ناموجود بود... </span>|
| <span dir='ltr'>`log_step(order_id, "check_stock", "failed", "Out of stock")`</span> |<span dir='rtl'> ...به لاگ بگو «شکست خورد، دلیل: ناموجود». </span>|
| <span dir='ltr'>`raise Exception(f"Product {product_id} out of stock")`</span> |<span dir='rtl'> یک **استثنا raise** کن. `raise` یعنی «خطا بده و متوقف کن». **مهم‌ترین نکته:** این خطا **به Canvas خبر می‌دهد** که این مرحله شکست خورد، پس **بقیه‌ی زنجیره متوقف می‌شود** و `handle_workflow_error` صدا زده می‌شود. </span>|
| <span dir='ltr'>`log_step(order_id, "check_stock", "done", ...)`</span> |<span dir='rtl'> اگر کالا موجود بود، به لاگ بگو «موفق». </span>|
| <span dir='ltr'>`return {"product_id": product_id, "in_stock": True}`</span> |<span dir='rtl'> نتیجه را برگردان. این نتیجه **در Result Backend ذخیره می‌شود** و (در Canvas) **به مرحله‌ی بعد می‌رود**. </span>|

</div>

---

#### قسمت سوم: تسک‌های `calculate_tax` و `apply_discount` — موازی

```python
@shared_task(bind=True, max_retries=3, retry_backoff=True)
def calculate_tax(self, order_id):
    log_step(order_id, "calculate_tax", "started")
    time.sleep(1)
    tax = 9.99
    log_step(order_id, "calculate_tax", "done", f"Tax: {tax}")
    return {"tax": tax}


@shared_task(bind=True, max_retries=3, retry_backoff=True)
def apply_discount(self, order_id):
    log_step(order_id, "apply_discount", "started")
    time.sleep(1)
    discount = 5.00
    log_step(order_id, "apply_discount", "done", f"Discount: {discount}")
    return {"discount": discount}
```

**این دو تسک چه کار می‌کنند؟**  

<div align='right' dir='rtl'>

<span dir='rtl'>• `calculate_tax`: مالیات را حساب می‌کند (اینجا ساده، همیشه ۹.۹۹).</span> <br>
<span dir='rtl'>• `apply_discount`: تخفیف را اعمال می‌کند (اینجا ساده، همیشه ۵.۰۰).</span> <br>

</div>

**نکته‌ی کلیدی — چرا این دو تسک در Chord موازی اجرا می‌شوند؟**

یادت هست در بخش ۴ گفتیم <span dir='ltr'>Chord</span> = <span dir='ltr'>Group</span> + <span dir='ltr'>callback</span>؟ این دو تسک **header** آن Chord هستند. یعنی:

<div align='right' dir='rtl'>

<span dir='rtl'>1. Celery هر دو را **همزمان** به صف می‌فرستد.</span> <br>
<span dir='rtl'>2. هر دو **موازی** اجرا می‌شوند.</span> <br>
<span dir='rtl'>3. بعد از اتمام **هر دو**، `aggregate_pricing` صدا زده می‌شود.</span> <br>

</div>

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | توضیح کامل + مثال |
|----|-------------------|
| <span dir='ltr'>`def calculate_tax(self, order_id):`</span> |<span dir='rtl'> فقط `order_id` می‌گیرد. **چرا `product_id` ندارد؟** چون مالیات به کل سفارش مربوط است، نه به یک محصول خاص. </span>|
| <span dir='ltr'>`tax = 9.99`</span> |<span dir='rtl'> در دنیای واقعی اینجا کوئری دیتابیس یا محاسبه‌ی پیچیده‌تر است. برای سادگی، عدد ثابت گذاشتیم. </span>|
| <span dir='ltr'>`return {"tax": tax}`</span> |<span dir='rtl'> نتیجه به‌شکل دیکشنری. **این دیکشنری بعداً به لیست نتایج Chord اضافه می‌شود.** </span>|

</div>

---

#### قسمت چهارم: تسک <span dir='ltr'>`aggregate_pricing`</span> — Chord body

```python
@shared_task
def aggregate_pricing(results, order_id):
    log_step(order_id, "aggregate_pricing", "started")
    tax = next((r["tax"] for r in results if "tax" in r), 0)
    discount = next((r["discount"] for r in results if "discount" in r), 0)
    total = 100.00 + tax - discount
    log_step(order_id, "aggregate_pricing", "done", f"Total: {total}")
    return {"total": total}
```

**این تسک چه کار می‌کند؟**  

<div align='right' dir='rtl'>

<span dir='rtl'>**Chord body** است. یعنی **بعد از اتمام هر دو تسک `calculate_tax` و `apply_discount`** اجرا می‌شود و **لیست نتایج** آن دو را می‌گیرد. از این لیست، مالیات و تخفیف را استخراج می‌کند و قیمت نهایی را حساب می‌کند.</span>

</div>

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | توضیح کامل + مثال |
|----|-------------------|
| <span dir='ltr'>`def aggregate_pricing(results, order_id):`</span> |<span dir='rtl'> **آرگومان `results` چیه؟** یک **لیست** از نتایج headerهای Chord. مثلاً <span dir='ltr'>`[{"tax": 9.99}, {"discount": 5.00}]`</span>. **یادت هست در بخش ۴ گفتیم Chord body لیست نتایج را می‌گیرد؟** دقیقاً همین‌جاست. </span>|
| <span dir='ltr'>`tax = next((r["tax"] for r in results if "tax" in r), 0)`</span> |<span dir='rtl'> از لیست `results`، اولین دیکشنری که کلید <span dir='ltr'>`"tax"`</span> دارد را پیدا کن و مقدارش را برگردان. اگر هیچ‌کدام نداشتند، `0` برگردان. **تشریح دقیق:** <br><span dir='rtl'>• <span dir='ltr'>`(r["tax"] for r in results if "tax" in r)`</span> = یک **generator** که روی همه‌ی عناصر لیست می‌گردد و فقط آن‌هایی که <span dir='ltr'>`"tax"`</span> دارند را برمی‌گرداند.</span> <br><span dir='rtl'>• <span dir='ltr'>`next(...)`</span> = اولین مقدار generator را برمی‌گرداند.</span> <br><span dir='rtl'>• <span dir='ltr'>`, 0`</span> = اگر generator خالی بود، `0` برگردان.</span> </span>|
| <span dir='ltr'>`discount = next(...)`</span> |<span dir='rtl'> مشابه بالا، برای تخفیف. </span>|
| <span dir='ltr'>`total = 100.00 + tax - discount`</span> |<span dir='rtl'> قیمت پایه ۱۰۰ + مالیات - تخفیف. نتیجه: <span dir='ltr'>`100.00 + 9.99 - 5.00 = 104.99`</span>. </span>|
| <span dir='ltr'>`return {"total": total}`</span> |<span dir='rtl'> نتیجه به مرحله‌ی بعد می‌رود. </span>|

</div>

---

#### قسمت پنجم: تسک `reserve_stock` — رزرو

```python
@shared_task(bind=True, max_retries=3, retry_backoff=True)
def reserve_stock(self, pricing_result, order_id):
    log_step(order_id, "reserve_stock", "started")
    time.sleep(1)
    log_step(order_id, "reserve_stock", "done", "Stock reserved")
    return {"reserved": True, "total": pricing_result["total"]}
```

**این تسک چه کار می‌کند؟**  
کالاها را در انبار **رزرو** می‌کند. بعد از این مرحله، دیگر کسی نمی‌تواند آن کالاها را بخرد.

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | توضیح کامل + مثال |
|----|-------------------|
| <span dir='ltr'>`def reserve_stock(self, pricing_result, order_id):`</span> |<span dir='rtl'> **آرگومان `pricing_result` چیه؟** **خروجی `aggregate_pricing`**، یعنی <span dir='ltr'>`{"total": 104.99}`</span>. **چرا؟** چون این تسک در `chain` **بعد از** `pricing` (که شامل Chord است) قرار دارد. یادت هست در بخش ۲ گفتیم خروجی هر مرحله به‌طور خودکار به مرحله‌ی بعد می‌رود؟ دقیقاً همین. </span>|
| <span dir='ltr'>`return {"reserved": True, "total": pricing_result["total"]}`</span> |<span dir='rtl'> نتیجه شامل `reserved` و `total` است. `total` را از `pricing_result` برداشتیم. </span>|

</div>

---

#### قسمت ششم: تسک `charge_payment` — پرداخت

```python
@shared_task(bind=True, max_retries=3, retry_backoff=True)
def charge_payment(self, reservation_result, order_id):
    log_step(order_id, "charge_payment", "started")
    time.sleep(1)
    if random.random() < 0.05:
        log_step(order_id, "charge_payment", "failed", "Payment gateway timeout")
        raise Exception("Payment gateway timeout")
    log_step(order_id, "charge_payment", "done", "Payment charged")
    return {"paid": True}
```

**این تسک چه کار می‌کند؟**  
پرداخت را از درگاه بانکی انجام می‌دهد. **۵٪ مواقع، درگاه خطا می‌دهد** (شبیه‌سازی شده).

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | توضیح کامل + مثال |
|----|-------------------|
| <span dir='ltr'>`def charge_payment(self, reservation_result, order_id):`</span> |<span dir='rtl'> `reservation_result` خروجی `reserve_stock` است. </span>|
| <span dir='ltr'>`if random.random() < 0.05:`</span> |<span dir='rtl'> با احتمال ۵٪، درگاه خطا بده. **چرا ۵٪ و نه ۱۰٪؟** چون درگاه پرداخت معمولاً **قابل‌اعتمادتر** از انبار است. شبیه‌سازی واقعی. </span>|
| <span dir='ltr'>`raise Exception("Payment gateway timeout")`</span> |<span dir='rtl'> خطا بده. **مهم‌ترین نکته:** این خطا باعث می‌شود `chain` متوقف شود و `handle_workflow_error` صدا زده شود. </span>|
| <span dir='ltr'>`return {"paid": True}`</span> |<span dir='rtl'> اگر موفق بود، نتیجه را برگردان. </span>|

</div>

---

#### قسمت هفتم: تسک `send_confirmation` — تأیید نهایی

```python
@shared_task
def send_confirmation(payment_result, order_id):
    log_step(order_id, "send_confirmation", "started")
    order = Order.objects.get(id=order_id)
    logger.info(f"Confirmation email sent to {order.customer_email}")
    log_step(order_id, "send_confirmation", "done", "Email sent")
    Order.objects.filter(id=order_id).update(status=Order.Status.COMPLETED)
    return {"email_sent": True}
```

**این تسک چه کار می‌کند؟**  
آخرین مرحله. ایمیل تأیید می‌فرستد و سفارش را `COMPLETED` می‌کند.

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | توضیح کامل + مثال |
|----|-------------------|
| <span dir='ltr'>`def send_confirmation(payment_result, order_id):`</span> |<span dir='rtl'> `payment_result` خروجی `charge_payment` است. </span>|
| <span dir='ltr'>`order = Order.objects.get(id=order_id)`</span> |<span dir='rtl'> سفارش را از دیتابیس بگیر. `get` **دقیقاً یک ردیف** برمی‌گرداند (اگر پیدا نشد، خطا می‌دهد). </span>|
| <span dir='ltr'>`logger.info(f"Confirmation email sent to {order.customer_email}")`</span> |<span dir='rtl'> پیام در لاگ Worker چاپ کن. `logger` همان لاگر بالای فایل است. </span>|
| <span dir='ltr'>`Order.objects.filter(id=order_id).update(status=Order.Status.COMPLETED)`</span> |<span dir='rtl'> سفارش را به `COMPLETED` تغییر بده. **چرا <span dir='ltr'>`filter().update()`</span> و نه <span dir='ltr'>`order.save()`</span>؟** چون `update` فقط یک کوئری می‌زند و کارآمدتر است. <span dir='ltr'>`order.save()`</span> تمام فیلدها را دوباره ذخیره می‌کند. </span>|
| <span dir='ltr'>`return {"email_sent": True}`</span> |<span dir='rtl'> نتیجه. </span>|

</div>

---

#### قسمت هشتم: تسک `handle_workflow_error` — مدیریت خطا

```python
@shared_task
def handle_workflow_error(request, exc, traceback, order_id=None):
    logger.error(f"Workflow failed for order {order_id}: {exc}")
    log_step(order_id, "workflow", "failed", str(exc))
    Order.objects.filter(id=order_id).update(status=Order.Status.FAILED)
```

**این تسک چه کار می‌کند؟**  
**Error handler** است. وقتی **هر تسکی** در Canvas شکست بخورد، این تابع **به‌طور خودکار** صدا زده می‌شود (از طریق `link_error` که در `build_order_workflow` تنظیم کردیم). سفارش را `FAILED` می‌کند و خطا را لاگ می‌کند.

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | توضیح کامل + مثال |
|----|-------------------|
| <span dir='ltr'>`def handle_workflow_error(request, exc, traceback, order_id=None):`</span> |<span dir='rtl'> **سه آرگومان اول اجباری‌اند** (از Celery می‌آیند): <br><span dir='rtl'>• `request`: اطلاعات تسکی که شکست خورد (task_id، آرگومان‌ها، …).</span> <br><span dir='rtl'>• `exc`: شیء Exception (متن خطا).</span> <br><span dir='rtl'>• `traceback`: ردیابی کامل خطا (کجا رخ داد).</span> <br><span dir='rtl'>• `order_id=None`: اختیاری، از <span dir='ltr'>`.s(order_id=order_id)`</span> می‌آید.</span> </span>|
| <span dir='ltr'>`logger.error(...)`</span> |<span dir='rtl'> خطا را در لاگ چاپ کن. `logger.error` یعنی «با سطح ERROR لاگ کن». </span>|
| <span dir='ltr'>`log_step(order_id, "workflow", "failed", str(exc))`</span> |<span dir='rtl'> یک ردیف در جدول لاگ ثبت کن. <span dir='ltr'>`str(exc)`</span> متن خطا را به رشته تبدیل می‌کند. </span>|
| <span dir='ltr'>`Order.objects.filter(id=order_id).update(status=Order.Status.FAILED)`</span> |<span dir='rtl'> سفارش را `FAILED` کن. </span>|

</div>

---

#### قسمت نهم: تابع `build_order_workflow` — ساخت Canvas (مهم‌ترین تابع این فایل)

```python
def build_order_workflow(order_id, product_ids):
    stock_checks = group(
        check_stock.s(order_id, pid).set(
            link_error=handle_workflow_error.s(order_id=order_id)
        )
        for pid in product_ids
    )

    pricing = chord(
        group(
            calculate_tax.si(order_id),
            apply_discount.si(order_id),
        ),
        aggregate_pricing.s(order_id),
    )

    pipeline = chain(
        stock_checks,
        pricing,
        reserve_stock.s(order_id),
        charge_payment.s(order_id),
        send_confirmation.s(order_id),
    )
    return pipeline
```

**این تابع چه کار می‌کند؟**  
**نقشه‌ی کامل گردش کار** را می‌سازد و برمی‌گرداند. این تابع، تمام مفاهیم این درس را در یک جا جمع می‌کند: <span dir='ltr'>`group`</span>، <span dir='ltr'>`chord`</span>، <span dir='ltr'>`chain`</span>، <span dir='ltr'>`.s()`</span>، <span dir='ltr'>`.si()`</span>، و <span dir='ltr'>`link_error`</span>.

**تشریح خط به خط (با تکرار کامل مفاهیم درس):**

<div align='center' dir='rtl'>

| خط | توضیح کامل + مثال |
|----|-------------------|
| <span dir='ltr'>`def build_order_workflow(order_id, product_ids):`</span> |<span dir='rtl'> ورودی: `order_id`، لیست `product_ids`. خروجی: یک Canvas آماده‌ی اجرا. **چرا این تابع را جدا کردیم؟** برای اینکه کد ویو تمیز باشد. ویو فقط این تابع را صدا می‌زند و `apply_async` می‌کند. </span>|
| <span dir='ltr'>`stock_checks = group(...)`</span> |<span dir='rtl'> <span dir='ltr'>**Group.**</span> همه‌ی بررسی‌های موجودی را **موازی** اجرا می‌کند. **یادت هست در بخش ۳ گفتیم Group = چند کارمند که همزمان کار می‌کنند؟** دقیقاً همین. </span>|
| <span dir='ltr'>`check_stock.s(order_id, pid)`</span> |<span dir='rtl'> یک Signature برای هر محصول. **چرا <span dir='ltr'>`.s()`</span> و نه <span dir='ltr'>`.si()`</span>؟** چون `stock_checks` **اولین مرحله** در chain است و **هیچ مرحله‌ی قبلی ندارد** که نتیجه‌اش بخواهد به آن پاس شود. </span>|
| <span dir='ltr'>`.set(link_error=handle_workflow_error.s(order_id=order_id))`</span> |<span dir='rtl'> به این تسک، **خطا-هندلر** وصل کن. اگر `check_stock` شکست خورد، `handle_workflow_error` صدا زده می‌شود. </span>|
| <span dir='ltr'>`for pid in product_ids`</span> |<span dir='rtl'> برای هر محصول، یک تسک `check_stock` بساز. اگر <span dir='ltr'>`product_ids = [101, 102, 103]`</span>، سه تسک ساخته می‌شود. </span>|
|<span dir='ltr'> `pricing = chord(...)`</span> |<span dir='rtl'> <span dir='ltr'>**Chord.**</span> مالیات و تخفیف موازی، بعد `aggregate_pricing`. **یادت هست در بخش ۴ گفتیم <span dir='ltr'>Chord</span> = <span dir='ltr'>Group</span> + <span dir='ltr'>callback</span>؟** دقیقاً همین. </span>|
| <span dir='ltr'>`group(calculate_tax.si(order_id), apply_discount.si(order_id))`</span> |<span dir='rtl'> **<span dir='ltr'>Group</span> (header chord).** این دو تسک **موازی** اجرا می‌شوند. </span>|
| <span dir='ltr'>`calculate_tax.si(order_id)`</span> |<span dir='rtl'> **<span dir='ltr'>`.si()`</span> — نه <span dir='ltr'>`.s()`</span>!** این **مهم‌ترین نکته‌ی این پروژه** است. **چرا؟** چون `calculate_tax` بعد از `stock_checks` (که یک Group است) در chain قرار دارد. اگر <span dir='ltr'>`.s()`</span> بود، Celery نتیجه‌ی `stock_checks` (که یک لیست است) را **به‌عنوان اولین آرگومان** به `calculate_tax` می‌داد، و چون `calculate_tax(self, order_id)` فقط **دو** آرگومان می‌گیرد، خطای `TypeError: takes 2 positional arguments but 3 were given` می‌گرفتیم. **یادت هست در بخش ۵ همین را با سناریوی کامل توضیح دادیم؟** دقیقاً همان باگ است. با <span dir='ltr'>`.si()`</span> می‌گوییم «نتیجه‌ی قبلی را نادیده بگیر، فقط `order_id` را بگیر». </span>|
| <span dir='ltr'>`apply_discount.si(order_id)`</span> |<span dir='rtl'> **<span dir='ltr'>`.si()`</span> به همان دلیل.** </span>|
| <span dir='ltr'>`aggregate_pricing.s(order_id)`</span> |<span dir='rtl'> **<span dir='ltr'>`.s()`</span> — نه <span dir='ltr'>`.si()`</span>!** چون این <span dir='ltr'>Chord</span> **body** است و **باید** لیست نتایج headerها را بگیرد. اگر <span dir='ltr'>`.si()`</span> بود، `results` خالی می‌شد و `tax` و `discount` صفر برمی‌گشتند. </span>|
| <span dir='ltr'>`pipeline = chain(...)`</span> |<span dir='rtl'> <span dir='ltr'>**Chain.**</span> همه‌ی مراحل را به هم وصل می‌کند. **یادت هست در بخش ۲ گفتیم Chain = دومینو؟** دقیقاً همین. </span>|
| <span dir='ltr'>`stock_checks,`</span> |<span dir='rtl'> مرحله ۱: گروه بررسی موجودی. </span>|
| <span dir='ltr'>`pricing,`</span> |<span dir='rtl'> مرحله ۲: Chord قیمت‌گذاری. </span>|
| <span dir='ltr'>`reserve_stock.s(order_id),`</span> |<span dir='rtl'> مرحله ۳: رزرو. **<span dir='ltr'>`.s()`</span>** چون به `total` از `pricing` نیاز دارد. </span>|
| <span dir='ltr'>`charge_payment.s(order_id),`</span> |<span dir='rtl'> مرحله ۴: پرداخت. **<span dir='ltr'>`.s()`</span>** چون به نتیجه‌ی `reserve` نیاز دارد. </span>|
| <span dir='ltr'>`send_confirmation.s(order_id),`</span> |<span dir='rtl'> مرحله ۵: تأیید. **<span dir='ltr'>`.s()`</span>** چون به نتیجه‌ی `charge` نیاز دارد. </span>|
| <span dir='ltr'>`return pipeline`</span> |<span dir='rtl'> Canvas را برگردان. </span>|

</div>

**جمع‌بندی تابع `build_order_workflow`:**

<div align='right' dir='rtl'>

<span dir='rtl'>1. **<span dir='ltr'>`stock_checks`</span>** = گروه موازی بررسی موجودی، هر کدام با `link_error`.</span> <br>
<span dir='rtl'>2. **<span dir='ltr'>`pricing`</span>** = Chord موازی مالیات + تخفیف، با `aggregate_pricing` به‌عنوان callback.</span> <br>
<span dir='rtl'>3. **<span dir='ltr'>`pipeline`</span>** = Chain که این مراحل را به هم وصل می‌کند.</span> <br>
<span dir='rtl'>4. **<span dir='ltr'>`.si()`</span>** برای `calculate_tax` و `apply_discount` (چون به نتیجه‌ی stock نیازی ندارند).</span> <br>
<span dir='rtl'>5. **<span dir='ltr'>`.s()`</span>** برای `aggregate_pricing` (چون باید لیست نتایج header را بگیرد).</span> <br>
<span dir='rtl'>6. **<span dir='ltr'>`.s()`</span>** برای <span dir='ltr'>`reserve_stock`</span>، <span dir='ltr'>`charge_payment`</span>، <span dir='ltr'>`send_confirmation`</span> (چون به نتیجه‌ی مرحله قبل نیاز دارند).</span> <br>

</div>

---

### فایل `orders/views.py` — ویوها

```python
import uuid

from celery.result import AsyncResult
from django.http import JsonResponse
from django.shortcuts import render, redirect

from .models import Order, WorkflowLog
from .tasks import build_order_workflow


def create_order(request):
    if request.method == "POST":
        email = request.POST.get("email", "").strip()
        amount = request.POST.get("amount", "0").strip()

        if not email:
            return render(request, "orders/form.html", {"error": "Email is required."})

        order_number = f"ORD-{uuid.uuid4().hex[:8].upper()}"
        order = Order.objects.create(
            order_number=order_number,
            customer_email=email,
            amount=amount,
            status=Order.Status.PROCESSING,
        )

        product_ids = [101, 102, 103]
        workflow = build_order_workflow(order.id, product_ids)
        result = workflow.apply_async()

        Order.objects.filter(id=order.id).update(workflow_id=result.id)
        return redirect("order_status", order_id=order.id)

    return render(request, "orders/form.html")


def order_status(request, order_id):
    return render(request, "orders/status.html", {"order_id": order_id})


def order_status_json(request, order_id):
    try:
        order = Order.objects.get(id=order_id)
    except Order.DoesNotExist:
        return JsonResponse({"error": "Order not found"}, status=404)

    logs = list(order.logs.values("step", "status", "message", "created_at"))
    payload = {
        "status": order.status,
        "workflow_id": order.workflow_id,
        "logs": logs,
    }
    return JsonResponse(payload)
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | توضیح کامل + مثال |
|----|-------------------|
| <span dir='ltr'>`import uuid`</span> |<span dir='rtl'> برای تولید شماره سفارش. </span>|
| <span dir='ltr'>`from celery.result import AsyncResult`</span> |<span dir='rtl'> برای خواندن وضعیت تسک (اگر لازم شد). </span>|
| <span dir='ltr'>`from django.http import JsonResponse`</span> |<span dir='rtl'> برای پاسخ JSON به مرورگر. </span>|
| <span dir='ltr'>`from django.shortcuts import render, redirect`</span> |<span dir='rtl'> `render` برای نمایش قالب، `redirect` برای انتقال. </span>|
| <span dir='ltr'>`from .models import Order, WorkflowLog`</span> |<span dir='rtl'> مدل‌ها. </span>|
| <span dir='ltr'>`from .tasks import build_order_workflow`</span> |<span dir='rtl'> **تابع ساخت Canvas.** مهم‌ترین import این فایل. </span>|
| <span dir='ltr'>`def create_order(request):`</span> |<span dir='rtl'> ویو ساخت سفارش. </span>|
| <span dir='ltr'>`if request.method == "POST":`</span> |<span dir='rtl'> اگر فرم submit شده. </span>|
| <span dir='ltr'>`email = request.POST.get("email", "").strip()`</span> |<span dir='rtl'> ایمیل را بگیر. <span dir='ltr'>`get("email", "")`</span> یعنی «اگر نبود، رشته خالی». <span dir='ltr'>`.strip()`</span> فاصله‌های اضافی را حذف می‌کند. </span>|
| <span dir='ltr'>`amount = request.POST.get("amount", "0").strip()`</span> |<span dir='rtl'> مبلغ را بگیر. پیش‌فرض <span dir='ltr'>`"0"`</span> اگر نبود. </span>|
| <span dir='ltr'>`if not email: return render(...)` |<span dir='rtl'> اگر ایمیل خالی بود، فرم را با خطا دوباره نشان بده. </span>|
| <span dir='ltr'>`order_number = f"ORD-{uuid.uuid4().hex[:8].upper()}"`</span> |<span dir='rtl'> شماره یکتا. <span dir='ltr'>`uuid.uuid4()`</span> یک UUID جدید. <span dir='ltr'>`.hex[:8]`</span> هشت کاراکتر اول هگز. <span dir='ltr'>`.upper()`</span> حروف بزرگ. نتیجه: <span dir='ltr'>`ORD-A1B2C3D4`</span>. </span>|
| <span dir='ltr'>`order = Order.objects.create(...)`</span> |<span dir='rtl'> سفارش را در دیتابیس بساز. `status=Order.Status.PROCESSING` یعنی «در حال پردازش». </span>|
| <span dir='ltr'>`product_ids = [101, 102, 103]`</span> |<span dir='rtl'> سه کالای نمونه. </span>|
| <span dir='ltr'>`workflow = build_order_workflow(order.id, product_ids)`</span> |<span dir='rtl'> **تابع ساخت Canvas را صدا بزن.** این تابع، گروه، Chord و زنجیره را می‌سازد و **برمی‌گرداند** (اجرا نمی‌کند). </span>|
| <span dir='ltr'>`result = workflow.apply_async()`</span> |<span dir='rtl'> **حالا Canvas را اجرا کن.** `apply_async` یعنی «همین حالا به صف بفرست». `result.id` شناسه‌ی کل workflow است. </span>|
| <span dir='ltr'>`Order.objects.filter(id=order.id).update(workflow_id=result.id)`</span> |<span dir='rtl'> شناسه‌ی workflow را در سفارش ذخیره کن تا بعداً بتوانیم وضعیت کل زنجیره را پیگیری کنیم. </span>|
| <span dir='ltr'>`return redirect("order_status", order_id=order.id)`</span> |<span dir='rtl'> کاربر را به صفحه‌ی وضعیت بفرست. </span>|
| <span dir='ltr'>`return render(request, "orders/form.html")`</span> |<span dir='rtl'> اگر GET بود، فرم خالی. </span>|
| <span dir='ltr'>`def order_status(request, order_id):`</span> |<span dir='rtl'> صفحه‌ی وضعیت. </span>|
| <span dir='ltr'>`return render(..., {"order_id": order_id})`</span> |<span dir='rtl'> قالب را با `order_id` رندر کن. </span>|
| <span dir='ltr'>`def order_status_json(request, order_id):`</span> |<span dir='rtl'> ویوی JSON که مرورگر هر ۲ ثانیه صدا می‌زند. </span>|
| <span dir='ltr'>`order = Order.objects.get(id=order_id)`</span> |<span dir='rtl'> سفارش را بگیر. اگر نبود، `DoesNotExist` می‌دهد که با `except` گرفتیم. </span>|
| <span dir='ltr'>`logs = list(order.logs.values(...))`</span> |<span dir='rtl'> لاگ‌های این سفارش را به‌شکل لیستی از دیکشنری بردار. <span dir='ltr'>`.values(...)`</span> فقط ستون‌های مشخص‌شده را برمی‌گرداند (بهینه‌تر از <span dir='ltr'>`all()`</span>). </span>|
| <span dir='ltr'>`payload = {...}`</span> |<span dir='rtl'> دیکشنری پاسخ. </span>|
| <span dir='ltr'>`return JsonResponse(payload)`</span> |<span dir='rtl'> دیکشنری را به JSON تبدیل و برگردان. </span>|

</div>

---

### فایل `orders/urls.py` — مسیرهای اپ

```python
from django.urls import path
from . import views

urlpatterns = [
    path("", views.create_order, name="create_order"),
    path("status/<int:order_id>/", views.order_status, name="order_status"),
    path("status/<int:order_id>/json/", views.order_status_json, name="order_status_json"),
]
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | توضیح کامل + مثال |
|----|-------------------|
| <span dir='ltr'>`from django.urls import path`</span> |<span dir='rtl'> تابع `path` برای تعریف مسیر. </span>|
| <span dir='ltr'>`from . import views`</span> |<span dir='rtl'> ماژول `views` (همین پوشه). </span>|
| <span dir='ltr'>`path("", views.create_order, name="create_order")`</span> |<span dir='rtl'> آدرس <span dir='ltr'>`/orders/`</span> (خالی) به ویو ساخت سفارش. <span dir='ltr'>`name="create_order"`</span> نام داخلی برای `redirect` و <span dir='ltr'>`{% url %}`</span>. </span>|
| <span dir='ltr'>`path("status/<int:order_id>/", views.order_status, name="order_status")`</span> |<span dir='rtl'> آدرس <span dir='ltr'>`/orders/status/<id>/`</span> به صفحه‌ی وضعیت. <span dir='ltr'>`<int:order_id>`</span> یک پارامتر URL از نوع عدد صحیح. </span>|
| <span dir='ltr'>`path("status/<int:order_id>/json/", views.order_status_json, name="order_status_json")`</span> |<span dir='rtl'> آدرس JSON که مرورگر صدا می‌زند. </span>|

</div>

---

### قالب‌های HTML

<div align='right' dir='rtl'>

#### `templates/orders/form.html`

</div>

```html
<!DOCTYPE html>
<html>
<head>
  <title>Place Order</title>
  <style>
    body { font-family: sans-serif; max-width: 500px; margin: 50px auto; padding: 20px; }
    label { display: block; margin-top: 15px; font-weight: bold; }
    input { padding: 8px; width: 100%; box-sizing: border-box; }
    button { margin-top: 20px; padding: 10px 20px; background: #0066cc; color: white; border: none; border-radius: 4px; cursor: pointer; font-size: 1em; }
    button:hover { background: #0055aa; }
  </style>
</head>
<body>
  <h1>Place Order</h1>
  <p>Enter your email. The order will go through: stock check → pricing → reserve → payment → confirmation.</p>

  {% if error %}
    <div style="color:red; padding:10px; background:#fdd; border-radius:4px; margin-bottom:20px;">{{ error }}</div>
  {% endif %}

  <form method="post">
    {% csrf_token %}
    <label>Email: <input type="email" name="email" required></label>
    <label>Amount: <input type="number" step="0.01" name="amount" value="100.00" required></label>
    <button type="submit">Place Order</button>
  </form>
</body>
</html>
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | توضیح کامل + مثال |
|----|-------------------|
| <span dir='ltr'>`<!DOCTYPE html>`</span> |<span dir='rtl'> به مرورگر می‌گوید «این یک فایل HTML5 است». </span>|
| <span dir='ltr'>`<style>...</style>`</span> |<span dir='rtl'> CSS داخلی. <span dir='ltr'>`body { max-width: 500px; margin: 50px auto; }`</span> صفحه را وسط‌چین می‌کند. </span>|
| <span dir='ltr'>`<h1>Place Order</h1>`</span> |<span dir='rtl'> عنوان. </span>|
| <span dir='ltr'>`{% if error %}`</span> |<span dir='rtl'> **تگ قالب جنگو.** اگر `error` پاس داده شده، بلوک داخلش را نشان بده. </span>|
| <span dir='ltr'>`<div style="...">{{ error }}</div>`</span> |<span dir='rtl'> نمایش پیام خطا. <span dir='ltr'>`{{ error }}`</span> مقدار متغیر را چاپ می‌کند. </span>|
| <span dir='ltr'>`{% endif %}`</span> |<span dir='rtl'> پایان بلوک `if`. </span>|
| <span dir='ltr'>`<form method="post">`</span> |<span dir='rtl'> فرم با متد POST. </span>|
| <span dir='ltr'>`{% csrf_token %}`</span> |<span dir='rtl'> **توکن امنیتی CSRF.** بدون این، جنگو POST را رد می‌کند. **مثال:** مثل یک کارت شناسایی که جنگو از هر فرم می‌خواهد. </span>|
| <span dir='ltr'>`<input type="email" name="email" required>`</span> |<span dir='rtl'> فیلد ایمیل. <span dir='ltr'>`type="email"`</span> یعنی مرورگر خودش اعتبارسنجی می‌کند. `required` اجباری. </span>|
| <span dir='ltr'>`<input type="number" step="0.01" name="amount" value="100.00" required>`</span> |<span dir='rtl'> فیلد مبلغ. <span dir='ltr'>`step="0.01"`</span> اجازه‌ی دو رقم اعشار. <span dir='ltr'>`value="100.00"`</span> مقدار اولیه. </span>|
| <span dir='ltr'>`<button type="submit">Place Order</button>`</span> |<span dir='rtl'> دکمه‌ی ارسال. </span>|

</div>

<div align='right' dir='rtl'>

#### `templates/orders/status.html`

</div>

```html
<!DOCTYPE html>
<html>
<head>
  <title>Order Workflow Status</title>
  <style>
    body { font-family: sans-serif; max-width: 800px; margin: 50px auto; padding: 20px; }
    .step { padding: 10px; margin: 5px 0; border-radius: 4px; background: #f5f5f5; }
    .step.done { background: #d4edda; }
    .step.failed { background: #f8d7da; }
    .step.started { background: #fff3cd; }
    .status-badge { font-weight: bold; }
  </style>
</head>
<body>
  <h1>Order Workflow</h1>
  <p>Order ID: <code>{{ order_id }}</code></p>
  <p>Status: <span id="order-status" class="status-badge">Loading...</span></p>

  <h2>Workflow Steps</h2>
  <div id="steps"></div>

  <p style="margin-top: 30px;"><a href="{% url 'create_order' %}">← Place another order</a></p>

  <script>
    const orderId = "{{ order_id }}";
    const statusEl = document.getElementById("order-status");
    const stepsEl = document.getElementById("steps");

    async function poll() {
      try {
        const res = await fetch(`/orders/status/${orderId}/json/`);
        const data = await res.json();

        statusEl.textContent = data.status;
        statusEl.style.color =
          data.status === "completed" ? "green" :
          data.status === "failed" ? "red" : "#856404";

        stepsEl.innerHTML = data.logs.map(log =>
          `<div class="step ${log.status}">
            <strong>${log.step}</strong> — ${log.status} ${log.message ? `(${log.message})` : ""}
          </div>`
        ).join("");

        if (data.status === "completed" || data.status === "failed") return;
        setTimeout(poll, 2000);
      } catch (err) {
        setTimeout(poll, 3000);
      }
    }
    poll();
  </script>
</body>
</html>
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | توضیح کامل + مثال |
|----|-------------------|
| <span dir='ltr'>`.step.done { background: #d4edda; }`</span> |<span dir='rtl'> رنگ سبز برای مراحل موفق. </span>|
| <span dir='ltr'>`.step.failed { background: #f8d7da; }`</span> |<span dir='rtl'> رنگ قرمز برای مراحل شکست‌خورده. </span>|
| <span dir='ltr'>`.step.started { background: #fff3cd; }`</span> |<span dir='rtl'> رنگ زرد برای مراحل در حال اجرا. </span>|
| <span dir='ltr'>`<div id="steps"></div>`</span> |<span dir='rtl'> جایی که لاگ‌ها تزریق می‌شوند. </span>|
| <span dir='ltr'>`<a href="{% url 'create_order' %}">`</span> |<span dir='rtl'> لینک به فرم جدید. <span dir='ltr'>`{% url 'create_order' %}`</span> آدرس را از نام URL می‌سازد (نه دستی). </span>|
| <span dir='ltr'>`const orderId = "{{ order_id }}"`</span> |<span dir='rtl'> `order_id` از قالب جنگو به JavaScript. </span>|
| <span dir='ltr'>`async function poll()`</span> |<span dir='rtl'> تابع async برای polling. </span>|
| <span dir='ltr'>`const res = await fetch(...)`</span> |<span dir='rtl'> درخواست HTTP به ویوی JSON. <span dir='ltr'>`await`</span> یعنی «منتظر پاسخ بمان». </span>|
| <span dir='ltr'>`const data = await res.json()`</span> |<span dir='rtl'> پاسخ را به شیء JavaScript تبدیل کن. </span>|
| <span dir='ltr'>`statusEl.textContent = data.status`</span> |<span dir='rtl'> متن وضعیت را روی صفحه بنویس. </span>|
| <span dir='ltr'>`statusEl.style.color = ...`</span> |<span dir='rtl'> رنگ متن را بر اساس وضعیت تنظیم کن (سبز/قرمز/زرد). </span>|
| <span dir='ltr'>`stepsEl.innerHTML = data.logs.map(...).join("")`</span> |<span dir='rtl'> هر لاگ را به یک <span dir='ltr'>`<div>`</span> تبدیل کن و همه را به هم بچسبان. </span>|
| <span dir='ltr'>`if (data.status === "completed" \|\| ...) return;`</span> |<span dir='rtl'> اگر تسک تمام شد، polling را متوقف کن. </span>|
| <span dir='ltr'>`setTimeout(poll, 2000)`</span> |<span dir='rtl'> ۲ ثانیه صبر کن و دوباره صدا بزن. </span>|
| <span dir='ltr'>`poll()`</span> |<span dir='rtl'> شروع فوری. </span>|

</div>

---

## 🚀 بخش ۸: اجرا و تست

### قدم ۱: نصب و مایگریشن

```powershell
cd projects/06-order-workflow-canvas
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
```

### قدم ۲: سرور جنگو (ترمینال ۱)

```powershell
python manage.py runserver
```

### قدم ۳: Worker (ترمینال ۲)

```powershell
celery -A config worker --loglevel=info --pool=solo
```

**انتظار:** هر ۸ تسک در لیست.

### قدم ۴: تست

<div align='right' dir='rtl'>

<span dir='rtl'>1. برو به <span dir='ltr'>`http://127.0.0.1:8000/orders/`</span></span> <br>
<span dir='rtl'>2. ایمیل و مبلغ را وارد کن</span> <br>
<span dir='rtl'>3. **Place Order** را بزن</span> <br>

</div>

**انتظار:** مراحل یکی‌یکی سبز می‌شوند. وضعیت نهایی `completed`.

---

## ✅ بخش ۹: چک‌لیست موفقیت

<div align='right' dir='rtl'>

<span dir='rtl'>• [ ] <span dir='ltr'>`redis-cli ping`</span> ← `PONG`</span> <br>
<span dir='rtl'>• [ ] Worker بدون خطا بالا می‌آید و **همه‌ی ۸ تسک** را کشف می‌کند</span> <br>
<span dir='rtl'>• [ ] سفارش موفق: وضعیت `completed` و همه‌ی مراحل سبز</span> <br>
<span dir='rtl'>• [ ] ترتیب اجرا: <span dir='ltr'>check_stock ×۳</span> ← <span dir='ltr'>calculate_tax</span> ← <span dir='ltr'>apply_discount</span> ← <span dir='ltr'>aggregate_pricing</span> ← <span dir='ltr'>reserve_stock</span> ← <span dir='ltr'>charge_payment</span> ← <span dir='ltr'>send_confirmation</span></span> <br>
<span dir='rtl'>• [ ] `aggregate_pricing` بعد از **هر دو** `calculate_tax` و `apply_discount` اجرا می‌شود</span> <br>
<span dir='rtl'>• [ ] `CELERY_RESULT_EXPIRES = 3600` تنظیم شده</span> <br>
<span dir='rtl'>• [ ] روی ویندوز از <span dir='ltr'>`--pool=solo` استفاده شده</span> <br>

</div>

---

## 🧪 بخش ۱۰: عیب‌یابی

### مشکل ۱: `TypeError: takes N positional arguments but M were given`

**علت:** فراموش کردی <span dir='ltr'>`.si()`</span> بگذاری.

**راه‌حل:** به تسک‌هایی که بعد از `group` یا `chord` در `chain` هستند و به نتیجه‌ی قبلی نیاز ندارند، <span dir='ltr'>`.si()`</span> بده.

### مشکل ۲: Worker فقط `received` نشان می‌دهد

**راه‌حل:** <span dir='ltr'>`--pool=solo`</span> روی ویندوز.

### مشکل ۳: `ChordError: Join error`

**علت:** یکی از تسک‌های header شکست خورد.

**راه‌حل:** لاگ Worker را نگاه کن. `handle_workflow_error` باید پیام داده باشد.

### مشکل ۴: `task_id must not be empty`

**علت:** معمولاً نتیجه‌ی یک باگ قبلی است (مثل `TypeError`). اول آن را حل کن.

---

## 🧠 بخش ۱۱: جمع‌بندی و مفاهیم کلیدی

<div align='right' dir='rtl'>

<span dir='rtl'>1. <span dir='ltr'>**Canvas**</span> = نقشه‌ی گردش کار.</span> <br>
<span dir='rtl'>2. <span dir='ltr'>**Chain**</span> = تسک‌ها پشت سر هم، خروجی هر مرحله به بعدی.</span> <br>
<span dir='rtl'>3. <span dir='ltr'>**Group**</span> = تسک‌ها موازی، نتیجه در لیست.</span> <br>
<span dir='rtl'>4. <span dir='ltr'>**Chord**</span> = <span dir='ltr'>Group</span> + <span dir='ltr'>callback</span> نهایی که بعد از همه اجرا می‌شود.</span> <br>
<span dir='rtl'>5. **<span dir='ltr'>`.s()`</span> vs <span dir='ltr'>`.si()`</span>** = «نتیجه‌ی قبلی را بگیر» vs «نگیر». **باگ کلاسیک Canvas.**</span> <br>
<span dir='rtl'>6. <span dir='ltr'>**`link_error`**</span> = مدیریت خطا. سه آرگومان اول اجباری: <span dir='ltr'>`request`</span>، <span dir='ltr'>`exc`</span>، <span dir='ltr'>`traceback`</span>.</span> <br>
<span dir='rtl'>7. <span dir='ltr'>**`CELERY_RESULT_EXPIRES`**</span> = برای Chord حیاتی (کلیدهای موقت در Redis).</span> <br>
<span dir='rtl'>8. **کِی از Chain:** ترتیب مهم است، نتیجه‌ی هر مرحله به بعدی می‌رود.</span> <br>
<span dir='rtl'>9. **کِی از Group:** مراحل مستقل، می‌توانند موازی اجرا شوند.</span> <br>
<span dir='rtl'>10. **کِی از Chord:** مراحل مستقل + یک جمع‌بندی نهایی.</span> <br>

</div>

---

## ⚠️ بخش ۱۲: نکته‌ی امنیتی

این پروژه از مقادیر پیش‌فرض **توسعه** استفاده می‌کند. برای production:

<div align='center' dir='rtl'>

| تنظیم |<span dir='rtl'> فعلی (dev) </span>|<span dir='rtl'> نیاز production </span>|
|-------|-----------|-----------------|
| <span dir='ltr'>`SECRET_KEY`</span> |<span dir='rtl'> پیش‌فرض </span>|<span dir='rtl'> راز تصادفی در <span dir='ltr'>`.env`</span> </span>|
| <span dir='ltr'>`DEBUG`</span> | <span dir='ltr'>`True`</span> | <span dir='ltr'>`False`</span> |
| <span dir='ltr'>`ALLOWED_HOSTS`</span> |<span dir='rtl'> پیش‌فرض </span>|<span dir='rtl'> دامنه واقعی </span>|
|<span dir='rtl'> احراز هویت Redis </span>|<span dir='rtl'> ندارد </span>|<span dir='rtl'> رمز + <span dir='ltr'>`bind 127.0.0.1`</span> </span>|
|<span dir='rtl'> درگاه پرداخت </span>|<span dir='rtl'> شبیه‌سازی </span>|<span dir='rtl'> درگاه واقعی </span>|
|<span dir='rtl'> احراز هویت کاربر </span>|<span dir='rtl'> ندارد </span>|<span dir='rtl'> چک کنید کاربر مالک سفارش است </span>|

</div>

**کجا پوشش می‌دهیم:** درس ۲۸ تا ۳۲ (فصل دیپلوی).

---

## ⏭ بخش ۱۳: جلسه بعد

**درس ۷ — Celery Beat: تسک‌های زمان‌بندی‌شده**

فایل: `fa/07-celery-beat-scheduling/README.md`

در درس بعد:

<div align='right' dir='rtl'>

<span dir='rtl'>• می‌فهمی چطور تسک‌ها را **زمان‌بندی** کنی (هر شب ساعت ۲، هر ۱۰ دقیقه، هر دوشنبه).</span> <br>
<span dir='rtl'>• با `crontab` و `schedule` آشنا می‌شوی.</span> <br>
<span dir='rtl'>• یک پروژه‌ی واقعی: **سیستم گزارش شبانه** (هر شب گزارش فروش دیروز را بساز و ایمیل کن).</span> <br>

</div>

**قبل از جلسه بعد:** پروژه `projects/06-order-workflow-canvas` را یک بار دیگر از صفر بساز و کدها را **خودت تایپ کن**.
