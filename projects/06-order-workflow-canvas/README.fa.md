<div align='right' dir='rtl'>

[🇬🇧 English](/projects/06-order-workflow-canvas/README.md)

</div>

# پروژه ۰۶ — گردش کار سفارش با <span dir='ltr'>Celery Canvas</span> (<span dir='ltr'>Chain</span>، <span dir='ltr'>Group</span>، <span dir='ltr'>Chord</span>)

## 🎯 هدف این پروژه

یک سیستم پردازش سفارش که **چند مرحله** دارد و آن‌ها را با **Canvas** Celery هماهنگ می‌کند:
بررسی موازی موجودی ← قیمت‌گذاری موازی (مالیات + تخفیف) ← جمع‌بندی ← رزرو ← پرداخت ← تأیید.

این الگو دقیقاً همان چیزی است که در **فروشگاه‌های اینترنتی واقعی** برای پردازش سفارش استفاده می‌شود.

---

## 🧠 چرا این پروژه؟ (یک داستان واقعی)

تصور کن در یک فروشگاه اینترنتی کار می‌کنی. مشتری روی «ثبت سفارش» می‌زند. از این لحظه، این کارها باید اتفاق بیفتد:

<div align='right' dir='rtl'>

<span dir='rtl'>1. **بررسی موجودی** هر کالا (۳ کالا ← ۳ بررسی)</span> <br>
<span dir='rtl'>2. **محاسبه مالیات** و **اعمال تخفیف** (این دو می‌توانند همزمان انجام شوند)</span> <br>
<span dir='rtl'>3. **جمع‌بندی** قیمت نهایی از نتایج بالا</span> <br>
<span dir='rtl'>4. **رزرو** کالاها در انبار</span> <br>
<span dir='rtl'>5. **پرداخت** از درگاه بانکی</span> <br>
<span dir='rtl'>6. **ارسال ایمیل تأیید** به مشتری</span> <br>

</div>

اگر این کارها را **دستی** صدا بزنی (هر تسک در پایانش تسک بعدی را صدا بزند)، کدت به «جهنم callback» تبدیل می‌شود:

<div align='right' dir='rtl'>

<span dir='rtl'>• **اگر یکی وسط راه خطا بدهد**، بقیه‌ی زنجیره بی‌صدا متوقف می‌شود.</span> <br>
<span dir='rtl'>• **اگر بخواهی موازی اجرا کنی** (مثلاً ۳ بررسی موجودی همزمان)، باید خودت Thread یا Process مدیریت کنی.</span> <br>
<span dir='rtl'>• **اگر بخواهی بعد از اتمام همه‌ی بررسی‌ها یک کار نهایی انجام دهی**، باید شمارشگر بگذاری که بفهمی همه تمام شدند یا نه.</span> <br>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>**Celery Canvas** دقیقاً برای همین ساخته شده: به جای اینکه خودت تسک‌ها را دستی به هم وصل کنی، **نقشه‌ی گردش کار** را یکجا تعریف می‌کنی و Celery آن را اجرا می‌کند.</span>

</div>

---

## 📚 درسنامه مرتبط

این پروژه همراه درس زیر است. **قبل از شروع، درس را بخوان:**

<div align='right' dir='rtl'>

<span dir='rtl'>• 🇮🇷 [**درس ۶ — <span dir='ltr'>Canvas</span>: <span dir='ltr'>Chain</span>، <span dir='ltr'>Group</span> و Chord**](/fa/06-canvas-chains-groups-chords/README.md)</span> <br>

</div>

نسخه انگلیسی:

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>🇬🇧</span> [Lesson 6 — Canvas: Chain, Group, and Chord](/en/06-canvas-chains-groups-chords/README.md)</span> <br>

</div>

---

## 🧩 سه مفهوم Canvas در یک نگاه

<div align='right' dir='rtl'>

### <span dir='rtl'>۱. Chain (زنجیره) — «پشت سر هم»</span>

</div>

مثل **دومینو**: هر مرحله بعد از قبلی. **خروجی هر مرحله به‌طور خودکار به مرحله‌ی بعدی می‌رود.**

```python
chain(step_a.s(), step_b.s(), step_c.s())
```

<div align='right' dir='rtl'>

### <span dir='rtl'>۲. Group (گروه) — «موازی»</span>

</div>

مثل **چند کارمند** که همزمان روی کارهای جداگانه کار می‌کنند. نتیجه‌ی همه در یک **لیست** جمع می‌شود.

```python
group(task_a.s(), task_b.s(), task_c.s())
```

<div align='right' dir='rtl'>

### <span dir='rtl'>۳. Chord (آکورد) — «موازی، بعد جمع‌بندی»</span>

</div>

ترکیب Group و یک **callback نهایی**: «این کارها را موازی انجام بده، **وقتی همه تمام شدند**، این کار نهایی را اجرا کن.»

```python
chord(group(task_a.s(), task_b.s()), final_callback.s())
```

---

## 🗺️ نقشه‌ی گردش کار این پروژه

```
                    ┌─────────────────────────────┐
                    │  build_order_workflow()     │
                    └──────────────┬──────────────┘
                                   │
              ┌────────────────────▼────────────────────┐
              │           CHAIN (sequential)            │
              └────────────────────┬────────────────────┘
                                   │
        ┌──────────────────────────┼──────────────────────────┐
        │                          │                          │
   ┌────▼─────┐              ┌─────▼──────┐           ┌───────▼────┐
   │ GROUP    │              │  CHORD     │           │   CHAIN    │
   │(parallel)│              │ (parallel  │           │  (cont.)   │
   │          │              │  + reduce) │           │            │
   │check_    │              │            │           │reserve_    │
   │stock×3   │              │tax +       │           │stock       │
   │          │              │discount    │           │            │
   └────┬─────┘              │  ↓         │           └─────┬──────┘
        │                    │aggregate   │                 │
        │                    │pricing     │                 │
        │                    └─────┬──────┘                 │
        │                          │                        │
        └──────────────────────────┴────────────────────────┘
                                   │
                         ┌─────────▼──────────┐
                         │  charge_payment    │
                         └─────────┬──────────┘
                                   │
                         ┌─────────▼──────────┐
                         │ send_confirmation  │
                         └────────────────────┘
```

---

## 📁 ساختار پروژه

```
06-order-workflow-canvas/
├── .venv/
├── requirements.txt
├── manage.py
├── config/
│   ├── __init__.py
│   ├── celery.py
│   ├── settings.py          ← CELERY_RESULT_EXPIRES, TIME_LIMIT
│   └── urls.py
├── orders/
│   ├── models.py            ← Order + WorkflowLog
│   ├── tasks.py             ← ۸ تسک + build_order_workflow
│   ├── views.py
│   └── urls.py
└── templates/orders/
    ├── form.html
    └── status.html
```

---

## 🧰 پیش‌نیازها

<div align='right' dir='rtl'>

<span dir='rtl'>1. **پایتون ۳.۱۰ یا بالاتر**</span> <br>
<span dir='rtl'>2. **Redis در حال اجرا روی localhost:6379**</span> <br>
<span dir='rtl'>3. **فقط کاربران ویندوز:** حتماً از <span dir='ltr'>`--pool=solo`</span> استفاده کنید.</span> <br>

</div>

> ✅ **قبل از شروع،** مطمئن شو Redis زنده است:

```bash
redis-cli ping
# یا در ویندوز با Memurai:
memurai-cli ping
# انتظار: PONG
```

---

## 🚀 چطور پروژه را اجرا کنم؟

### ترمینال ۱ — راه‌اندازی

```bash
cd projects/06-order-workflow-canvas
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
```

### ترمینال ۲ — سرور جنگو

```bash
python manage.py runserver
```

### ترمینال ۳ — Worker سلری

**لینوکس / مک:**

```bash
celery -A config worker --loglevel=info
```

**ویندوز (⚠️ الزامی):**

```bash
celery -A config worker --loglevel=info --pool=solo
```

---

<div align='right' dir='rtl'>

## <span dir='rtl'>⚠️ Pool ویندوز — این را بخوان</span>

</div>

روی ویندوز، pool پیش‌فرض `prefork` سلری **تسک‌ها را دریافت می‌کند ولی هرگز اجرا نمی‌کند**. این یک باگ شناخته‌شده‌ی ویندوز است.

<div align='center' dir='rtl'>

| Pool | سیستم‌عامل | رفتار |
|------|-----------|--------|
|<span dir='rtl'> <span dir='ltr'>`prefork`</span> (پیش‌فرض) </span>|<span dir='rtl'> لینوکس / مک </span>|<span dir='rtl'> ✅ بی‌نقص </span>|
| <span dir='ltr'>`prefork`</span> |<span dir='rtl'> **ویندوز** </span>|<span dir='rtl'> ❌ تسک‌ها روی `received` گیر می‌کنند </span>|
| <span dir='ltr'>`solo`</span> |<span dir='rtl'> هر سیستم </span>|<span dir='rtl'> ✅ کار می‌کند (روی لینوکس کندتر) </span>|
| <span dir='ltr'>`solo`</span> |<span dir='rtl'> **ویندوز** </span>|<span dir='rtl'> ✅ **الزامی** </span>|

</div>

---

## ⚠️ نکته‌ی مهم: <span dir='ltr'>`.s()`</span> در برابر <span dir='ltr'>`.si()`</span>

این مهم‌ترین نکته‌ی این پروژه است. اگر اشتباه کنی، به خطای `TypeError: takes N positional arguments but M were given` می‌خوری.

<div align='center' dir='rtl'>

| امضا | چه می‌کند | کِی استفاده کنیم؟ |
|------|-----------|---------------------|
| <span dir='ltr'>`.s(arg)`</span> (mutable) |<span dir='rtl'> `arg` را نگه می‌دارد **و** نتیجه‌ی مرحله‌ی قبل را هم به‌عنوان اولین آرگومان می‌گیرد. </span>|<span dir='rtl'> تسکی که **به نتیجه‌ی مرحله قبل نیاز دارد**. مثل <span dir='ltr'>`reserve_stock`</span>, <span dir='ltr'>`charge_payment`</span>, <span dir='ltr'>`aggregate_pricing`</span> </span>|
| <span dir='ltr'>`.si(arg)`</span> (immutable) |<span dir='rtl'> فقط `arg` را نگه می‌دارد. نتیجه‌ی مرحله قبل را **نادیده می‌گیرد**. </span>|<span dir='rtl'> تسکی که **به نتیجه‌ی مرحله قبل نیازی ندارد**. مثل <span dir='ltr'>`calculate_tax`</span>, <span dir='ltr'>`apply_discount`</span> </span>|

</div>

**مثال از این پروژه:**

```python
# ✅ درست: calculate_tax فقط order_id می‌خواهد، نیازی به نتیجه‌ی stock_check ندارد
calculate_tax.si(order_id)

# ✅ درست: aggregate_pricing به لیست نتایج tax و discount نیاز دارد (Chord body)
aggregate_pricing.s(order_id)

# ✅ درست: reserve_stock به نتیجه‌ی pricing (که total دارد) نیاز دارد
reserve_stock.s(order_id)
```

---

## 🧪 قدم‌به‌قدم تأیید

### قدم ۱ — Worker تمیز بالا می‌آید

باید ببینی:

```
[tasks]
  . orders.tasks.aggregate_pricing
  . orders.tasks.apply_discount
  . orders.tasks.calculate_tax
  . orders.tasks.charge_payment
  . orders.tasks.check_stock
  . orders.tasks.handle_workflow_error
  . orders.tasks.reserve_stock
  . orders.tasks.send_confirmation
```

**همه‌ی ۸ تسک** باید لیست شوند.

---

### قدم ۲ — سفارش موفق

<div align='right' dir='rtl'>

<span dir='rtl'>1. برو به <span dir='ltr'>`http://127.0.0.1:8000/orders/`</span></span> <br>
<span dir='rtl'>2. ایمیل و مبلغ را وارد کن</span> <br>
<span dir='rtl'>3. **Place Order** را بزن</span> <br>
<span dir='rtl'>4. صفحه‌ی وضعیت را تماشا کن</span> <br>

</div>

**انتظار در صفحه:** مراحل یکی‌یکی با رنگ زرد (در حال اجرا) و سپس سبز (موفق) می‌شوند. وضعیت نهایی `completed`.

**انتظار در ترمینال Worker (به ترتیب):**

```
Task orders.tasks.check_stock[...] succeeded         ← ×۳ موازی
Task orders.tasks.calculate_tax[...] succeeded       ← chord header ۱
Task orders.tasks.apply_discount[...] succeeded      ← chord header ۲
Task orders.tasks.aggregate_pricing[...] succeeded   ← chord body
Task orders.tasks.reserve_stock[...] succeeded
Task orders.tasks.charge_payment[...] succeeded
Task orders.tasks.send_confirmation[...] succeeded
```

**یک نشانه‌ی مهم:** `aggregate_pricing` **بعد از** هر دو `calculate_tax` و `apply_discount` اجرا می‌شود. این ثابت می‌کند Chord درست کار می‌کند.

---

### قدم ۳ — سناریوی شکست (اختیاری)

چند بار دیگر سفارش بده. گاهی (با احتمال ۱۰٪ در `check_stock` یا ۵٪ در `charge_payment`)، خطا رخ می‌دهد و:

<div align='right' dir='rtl'>

<span dir='rtl'>• `handle_workflow_error` صدا زده می‌شود</span> <br>
<span dir='rtl'>• سفارش به `failed` تغییر می‌کند</span> <br>
<span dir='rtl'>• در صفحه، مرحله‌ی شکست‌خورده **قرمز** نمایش داده می‌شود</span> <br>

</div>

---

## ✅ چک‌لیست موفقیت

<div align='right' dir='rtl'>

<span dir='rtl'>• [ ] <span dir='ltr'>`redis-cli ping`</span> ← `PONG`</span> <br>
<span dir='rtl'>• [ ] Worker بدون خطا بالا می‌آید و **همه‌ی ۸ تسک** را کشف می‌کند</span> <br>
<span dir='rtl'>• [ ] سفارش موفق: وضعیت `completed` و همه‌ی مراحل سبز</span> <br>
<span dir='rtl'>• [ ] در ترمینال Worker، ترتیب اجرا: <span dir='ltr'>check_stock ×۳</span> ← <span dir='ltr'>calculate_tax</span> ← <span dir='ltr'>apply_discount</span> ← <span dir='ltr'>aggregate_pricing</span> ← <span dir='ltr'>reserve_stock</span> ← <span dir='ltr'>charge_payment</span> ← <span dir='ltr'>send_confirmation</span></span> <br>
<span dir='rtl'>• [ ] `aggregate_pricing` بعد از **هر دو** `calculate_tax` و `apply_discount` اجرا می‌شود</span> <br>
<span dir='rtl'>• [ ] در <span dir='ltr'>`settings.py`</span>: `CELERY_RESULT_EXPIRES = 3600` تنظیم شده</span> <br>
<span dir='rtl'>• [ ] روی ویندوز از <span dir='ltr'>`--pool=solo`</span> استفاده شده</span> <br>

</div>

---

## 🧠 مفاهیم کلیدی (تکرار برای تثبیت)

<div align='right' dir='rtl'>

<span dir='rtl'>1. <span dir='ltr'>**Chain**</span> = تسک‌ها پشت سر هم. خروجی هر مرحله به مرحله بعد می‌رود.</span> <br>
<span dir='rtl'>2. <span dir='ltr'>**Group**</span> = تسک‌ها موازی. نتیجه‌شان در یک لیست جمع می‌شود.</span> <br>
<span dir='rtl'>3. <span dir='ltr'>**Chord**</span> = Group + یک callback نهایی که بعد از اتمام همه اجرا می‌شود.</span> <br>
<span dir='rtl'>4. **<span dir='ltr'>`.s()`</span> vs <span dir='ltr'>`.si()`</span>** = تفاوت بین «نتیجه مرحله قبل را بگیر» و «نگیر». **اشتباه در این‌جا رایج‌ترین باگ Canvas است.**</span> <br>
<span dir='rtl'>5. **<span dir='ltr'>`link_error`</span>** = مکانیزم Canvas برای مدیریت خطا. وقتی هر تسکی شکست بخورد، این تابع صدا زده می‌شود.</span> <br>
<span dir='rtl'>6. **<span dir='ltr'>`build_order_workflow()`</span>** = تابعی که Canvas را می‌سازد و برمی‌گرداند. جدا کردن تعریف از اجرا، کد را تمیز می‌کند.</span> <br>
<span dir='rtl'>7. **<span dir='ltr'>`workflow.apply_async()`</span>** = شروع اجرای کل <span dir='ltr'>Canvas</span>. `result.id` شناسه‌ی کل workflow است.</span> <br>
<span dir='rtl'>8. **<span dir='ltr'>`CELERY_RESULT_EXPIRES`</span>** = برای Chord حیاتی است. Chord از کلیدهای موقت در Redis استفاده می‌کند که باید منقضی شوند تا Redis پر نشود.</span> <br>
<span dir='rtl'>9. **<span dir='ltr'>`CELERY_TASK_TIME_LIMIT`</span>** = سقف زمانی برای هر تسک. اگر تسکی بیش از حد طول بکشد، کشته می‌شود.</span> <br>
<span dir='rtl'>10. **این الگو استاندارد صنعت است** — هر فروشگاه آنلاین یا سیستم رزرو، از همین الگو استفاده می‌کند.</span> <br>

</div>

---

## ⚠️ امنیت — این پروژه چه چیزهایی را انجام نمی‌دهد

<div align='center' dir='rtl'>

| تنظیم |<span dir='rtl'> فعلی (dev) </span>|<span dir='rtl'> نیاز production </span>|
|-------|-----------|-----------------|
| <span dir='ltr'>`SECRET_KEY`</span> |<span dir='rtl'> پیش‌فرض جنگو </span>|<span dir='rtl'> راز تصادفی در <span dir='ltr'>`.env`</span> </span>|
| <span dir='ltr'>`DEBUG`</span> | <span dir='ltr'>`True`</span> | <span dir='ltr'>`False`</span> |
| <span dir='ltr'>`ALLOWED_HOSTS`</span> |<span dir='rtl'> پیش‌فرض </span>|<span dir='rtl'> دامنه‌ی واقعی </span>|
|<span dir='rtl'> احراز هویت Redis </span>|<span dir='rtl'> ندارد </span>|<span dir='rtl'> رمز + <span dir='ltr'>`bind 127.0.0.1`</span> </span>|
|<span dir='rtl'> درگاه پرداخت </span>|<span dir='rtl'> شبیه‌سازی </span>|<span dir='rtl'> درگاه واقعی </span>|
|<span dir='rtl'> احراز هویت کاربر </span>|<span dir='rtl'> ندارد </span>|<span dir='rtl'> چک کنید کاربر مالک سفارش است </span>|

</div>

**کجا پوشش می‌دهیم:** **درس ۲۸ تا ۳۲ (فصل دیپلوی)**.

---

## 🔴 این پروژه هنوز چه چیزهایی را پوشش نمی‌دهد

<div align='center' dir='rtl'>

| ویژگی | پوشش؟ |
|-------|--------|
|<span dir='rtl'> <span dir='ltr'>Chain</span>، <span dir='ltr'>Group</span>، <span dir='ltr'>Chord</span> پایه </span>| ✅ |
|<span dir='rtl'> مدیریت خطا با `link_error` </span>| ✅ |
|<span dir='ltr'> `.s()` vs `.si()` </span>| ✅ |
|<span dir='rtl'> Callback chord با آرگومان </span>| ✅ |
|<span dir='rtl'> Chord با `retry` (پیچیدگی بیشتر) </span>|<span dir='rtl'> ❌ (درس ۷) </span>|
|<span dir='rtl'> تسک‌های زمان‌بندی‌شده (Beat) </span>|<span dir='rtl'> ❌ (درس ۷) </span>|
|<span dir='rtl'> صف‌های اولویت‌دار </span>|<span dir='rtl'> ❌ (درس ۸) </span>|
|<span dir='ltr'> Dead-Letter Queue </span>|<span dir='rtl'> ❌ (درس ۹) </span>|
|<span dir='rtl'> کش کردن نتیجه </span>|<span dir='rtl'> ❌ (فصل ۳) </span>|

</div>

---

## ⏭ جلسه بعد

**درس ۷ — Celery Beat: تسک‌های زمان‌بندی‌شده**

فایل: `fa/07-celery-beat-scheduling/README.md`

در درس بعد یاد می‌گیریم چطور تسک‌ها را **زمان‌بندی** کنیم (هر شب ساعت ۲، هر ۱۰ دقیقه، هر دوشنبه و...) — دقیقاً همان چیزی که برای گزارش‌های شبانه، پاک‌سازی داده‌های قدیمی، و ارسال ایمیل‌های دوره‌ای لازم است.
