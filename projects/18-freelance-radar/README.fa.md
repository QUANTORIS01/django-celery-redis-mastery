<div align='right' dir='rtl'>

[🇬🇧 English](/projects/18-freelance-radar/README.md)

</div>

# پروژه ۱۸ — خط لوله‌ی وب‌اسکرپینگ (رادار فریلنسری)

## 🎯 هدف این پروژه

یک **رادار فریلنسری**: خط لوله‌ای که پست‌های فریلنسری رو از چند منبع
اسکرپ می‌کنه، مهارت‌های موردنیاز رو استخراج می‌کنه، با مهارت‌های هر کاربر
امتیازدهی می‌کنه، و یه داشبورد شخصی‌سازی‌شده نشون می‌ده.

<div align='right' dir='rtl'>

<span dir='rtl'>• **اسکرپ به‌عنوان کار پس‌زمینه** — جدا کردن اسکرپ از request/response جنگو.</span> <br>
<span dir='rtl'>• **Dedup** — هیچ پستی دو بار ذخیره نشه.</span> <br>
<span dir='rtl'>• **Fan-out** — یه اجرای اسکرپ، به تسک‌های per-source و بعد به per-post فان‌اوت می‌شه.</span> <br>
<span dir='rtl'>• **داشبورد تطبیق‌یافته** — فقط پست‌های مرتبط با هر کاربر.</span> <br>

</div>

---

## 📚 درسنامه مرتبط

این پروژه همراه درس زیر است. **قبل از شروع، درس را بخوان:**

<div align='right' dir='rtl'>

<span dir='rtl'>• 🇮🇷 [**درس ۱۸ — خط لوله‌ی وب‌اسکرپینگ**](/fa/18-web-scraping-pipeline/README.md)</span> <br>

</div>

نسخه انگلیسی:

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>🇬🇧</span> [Lesson 18 — Web Scraping Pipeline](/en/18-web-scraping-pipeline/README.md)</span> <br>

</div>

<div align='right' dir='rtl'>

> ⚠️ درسنامه توضیح می‌دهد **چرا** به خط لوله‌ی اسکرپینگ نیاز داریم و **چطور**
> مفاهیم Celery و <span dir='ltr'>Redis</span> (<span dir='ltr'>Retry</span>، <span dir='ltr'>Idempotency</span>، <span dir='ltr'>Canvas</span>، <span dir='ltr'>Beat</span>، <span dir='ltr'>Rate Limit</span>،
> <span dir='ltr'>Distributed Lock</span>) در کنار هم قرار می‌گیرند. این README توضیح می‌دهد
> **چطور پروژه را بسازی و اجرا کنی**.

</div>

---

## 🧠 چرا این پروژه؟

### داستان روزمره

تصور کن یه **پلتفرم فریلنسری** داری (مثل <span dir='ltr'>Upwork</span>، <span dir='ltr'>Freelancer</span>، پونیشا).
کاربرات (فریلنسرها) هر روز صبح بیدار می‌شن و می‌رن سایت‌های مختلف فریلنسری
دنبال پروژه‌های مناسب مهارت‌شون می‌گردن. این کار **ساعت‌ها** وقت می‌بره.

**راه‌حل:** یه سیستم که **خودکار** پست‌های جدید رو از چند منبع جمع کنه،
با مهارت‌های هر کاربر تطبیق بده، و **فقط پست‌های متناسب** رو نشون بده.

### این پروژه در بازار کار چه استفاده‌ای داره؟

هر پلتفرمی که محتوای بیرونی جمع می‌کنه، این الگو رو داره:

<div align='right' dir='rtl'>

<span dir='rtl'>• **پلتفرم‌های فریلنسری** — جمع‌آوری پروژه از منابع مختلف</span> <br>
<span dir='rtl'>• **پلتفرم‌های آگهی** — جمع‌آوری آگهی از سایت‌های مختلف</span> <br>
<span dir='rtl'>• **پلتفرم‌های قیمت‌یابی** — جمع‌آوری قیمت از فروشگاه‌ها</span> <br>
<span dir='rtl'>• **خبرخوان‌ها** — جمع‌آوری خبر از خبرگزاری‌ها</span> <br>
<span dir='rtl'>• **Job aggregatorها** — جمع‌آوری آگهی از <span dir='ltr'>LinkedIn</span>، <span dir='ltr'>Indeed</span> و...</span> <br>

</div>

**همه‌ی این‌ها یک الگوی مشترک دارن:** «منابع بیرونی ← نرمال‌سازی ← dedup ← تطبیق ← اعلان».

---

## 🛠️ چه چیزهایی می‌سازیم؟

<div align='right' dir='rtl'>

<span dir='rtl'>1. **مدل <span dir='ltr'>`Skill`</span>** — <span dir='ltr'>Python</span>، <span dir='ltr'>Django</span>، <span dir='ltr'>React</span>، ...</span> <br>
<span dir='rtl'>2. **مدل `UserProfile`** — مهارت‌های کاربر + حداقل امتیاز</span> <br>
<span dir='rtl'>3. **مدل <span dir='ltr'>`Source`</span>** — <span dir='ltr'>mock</span> / <span dir='ltr'>remotive</span> / <span dir='ltr'>jobicy</span> / <span dir='ltr'>rss</span></span> <br>
<span dir='rtl'>4. **مدل `RawPost`** — پست اسکرپ‌شده با یکتایی <span dir='ltr'>`(source, external_id)`</span> <br>
<span dir='rtl'>5. **مدل <span dir='ltr'>`Match`</span>** — <span dir='ltr'>`(user, post, score, reasons)`</span></span> <br>
<span dir='rtl'>6. **اسکرپرها** — <span dir='ltr'>`MockScraper`</span>، <span dir='ltr'>`RemotiveScraper`</span>، <span dir='ltr'>`JobicyScraper`</span>، <span dir='ltr'>`GenericRSScraper`</span></span> <br>
<span dir='rtl'>7. **سرویس‌ها** — <span dir='ltr'>dedup</span> (Redis Set)، <span dir='ltr'>rate limit</span> (Lua token bucket)، <span dir='ltr'>lock</span>
   (SET NX EX)، <span dir='ltr'>progress</span> (Redis Hash)، <span dir='ltr'>matcher</span>، <span dir='ltr'>skill extractor</span></span> <br>
<span dir='rtl'>8. **تسک‌ها** — <span dir='ltr'>`scrape_all_sources`</span> (chord)، <span dir='ltr'>`scrape_source`</span> (<span dir='ltr'>retry</span> + <span dir='ltr'>acks_late</span>)،
   <span dir='ltr'>`process_raw_post`</span>، <span dir='ltr'>`match_post_for_all_users`</span>، <span dir='ltr'>`finalize_scrape_run`</span></span> <br>
<span dir='rtl'>9. **سیگنال‌ها** — <span dir='ltr'>`task_failure`</span> ← <span dir='ltr'>DLQ</span> در <span dir='ltr'>Redis</span> (`radar:dlq`)</span> <br>
<span dir='rtl'>10. **داشبورد** — جدول match‌های کاربر + دکمه‌ی redirect</span> <br>
<span dir='rtl'>11. **ادمین** — `SourceAdmin` یه اکشن **«Run scrape now»** داره</span> <br>

</div>

---

## 📁 ساختار پروژه

```
18-freelance-radar/
├── config/
│   ├── __init__.py
│   ├── celery.py
│   ├── settings.py
│   └── urls.py
├── accounts/
│   ├── models.py                # Skill, UserProfile
│   ├── admin.py
│   └── migrations/
├── radar/
│   ├── models.py                # Source, RawPost, Match
│   ├── admin.py                 # اکشن "Run scrape now"
│   ├── tasks.py
│   ├── signals.py               # task_failure ← DLQ
│   ├── apps.py
│   ├── scrapers/
│   │   ├── base.py
│   │   ├── mock.py
│   │   ├── remotive.py
│   │   ├── jobicy.py
│   │   ├── rss.py
│   │   └── registry.py
│   ├── services/
│   │   ├── redis_client.py
│   │   ├── dedup.py
│   │   ├── lock.py
│   │   ├── rate_limit.py
│   │   ├── progress.py
│   │   ├── skill_extractor.py
│   │   └── matcher.py
│   ├── management/commands/
│   │   ├── seed_skills.py
│   │   └── seed_sources.py
│   ├── templates/radar/
│   │   ├── base.html
│   │   ├── dashboard.html
│   │   └── registration/login.html
│   ├── static/radar/css/radar.css
│   ├── views.py
│   └── urls.py
└── manage.py
```

---

## 🧰 پیش‌نیازها

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>**Python 3.10+**</span></span> <br>
<span dir='rtl'>• <span dir='ltr'>**Django 5.2.8+**</span> (نسخه‌ی <span dir='ltr'>5.0.x</span> با Python 3.14 کرش می‌کنه — پایین‌تر توضیح دادم)</span> <br>
<span dir='rtl'>• **<span dir='ltr'>Redis</span> (Memurai) در حال اجرا روی localhost:6379**</span> <br>

</div>

```bash
memurai-cli ping
# Expect: PONG
```

---

## 🚀 اجرا (چهار ترمینال)

### ترمینال ۱ — راه‌اندازی

```bash
cd projects/18-freelance-radar
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_skills
python manage.py seed_sources
python manage.py createsuperuser
```

### ترمینال ۲ — Django

```bash
python manage.py runserver
```

### ترمینال ۳ — Worker (⚠️ روی ویندوز <span dir='ltr'>`--pool=solo`</span>)

```bash
celery -A config worker -l info -Q scraping,processing,matching,default --pool=solo
```

### ترمینال ۴ — Beat (اختیاری، هر ۵ دقیقه)

```bash
celery -A config beat -l info
```

---

## 🧪 تست

### آماده‌سازی — ساخت کاربر تست

<div align='right' dir='rtl'>

<span dir='rtl'>1. برو <span dir='ltr'>`http://127.0.0.1:8000/admin/`</span> <br>
<span dir='rtl'>2. **<span dir='ltr'>Auth</span> ← <span dir='ltr'>Users</span> ← <span dir='ltr'>Add user</span>** ← <span dir='ltr'>`alice`</span> / <span dir='ltr'>`test1234`</span></span> <br>
<span dir='rtl'>3. **<span dir='ltr'>Accounts</span> ← <span dir='ltr'>User profiles</span> ← <span dir='ltr'>Add</span>** ← <span dir='ltr'>user</span>=<span dir='ltr'>alice</span>، <span dir='ltr'>min_score</span>=<span dir='ltr'>30</span>،
   <span dir='ltr'>skills</span> = <span dir='ltr'>`python`</span>، <span dir='ltr'>`django`</span>، <span dir='ltr'>`celery`</span>، <span dir='ltr'>`redis`</span>، <span dir='ltr'>`docker`</span></span> <br>

</div>

### تست ۱ — تریگر اسکرپ از پنل ادمین

<div align='right' dir='rtl'>

<span dir='rtl'>1. **<span dir='ltr'>Radar</span> ← <span dir='ltr'>Sources</span>** ← تیک بزن روی **<span dir='ltr'>Mock Feed</span>** ← <span dir='ltr'>Action</span> ← **<span dir='ltr'>«Run scrape now»</span>**</span> <br>
<span dir='rtl'>2. ۱۰ ثانیه صبر کن</span> <br>

</div>

**انتظار در ترمینال Worker:**
```
Task radar.tasks.scrape_source[...] succeeded: {'source_id': 1, 'source_slug': 'mock', 'new_posts': 5, 'status': 'ok'}
Task radar.tasks.process_raw_post[...] succeeded: 'Processed post X with N skills'
Task radar.tasks.match_post_for_all_users[...] succeeded: 'Post X matched N new user(s)'
```

**ادمین ← <span dir='ltr'>Raw posts</span>:** ۵ پست از `mock`، همه `Processed`.<br>
**ادمین ← <span dir='ltr'>Matches</span>:** حدود ۳ match برای `alice`.

### تست ۲ — داشبورد

<div align='right' dir='rtl'>

<span dir='rtl'>1. لاگ‌اوت ← لاگین با <span dir='ltr'>`alice`</span> / <span dir='ltr'>`test1234`</span></span> <br>
<span dir='rtl'>2. **انتظار:** جدول match‌ها با <span dir='ltr'>score</span>، <span dir='ltr'>title</span>، <span dir='ltr'>source</span>، <span dir='ltr'>budget</span>، chip مهارت‌ها،
   و دکمه‌ی **Open ↗**.</span> <br>

</div>

### تست ۳ — Dedup

<div align='right' dir='rtl'>

<span dir='rtl'>1. ادمین ← <span dir='ltr'>**Mock Feed**</span> ← <span dir='ltr'>**«Run scrape now»**</span> دوباره</span> <br>
<span dir='rtl'>2. **ادمین ← Raw posts:** هنوز **۵** (نه ۱۰).</span> <br>

</div>

**انتظار در Worker:**
```
new_posts: 0, status: 'ok'
```
هیچ `process_raw_post` جدیدی صدا زده نمی‌شه.

### تست ۴ — Beat (اختیاری)

۵ دقیقه صبر کن. Beat لاگ می‌زنه:
```
Scheduler: Sending due task scrape-all-sources-every-5-min
```

<div align='right' dir='rtl'>

<span dir='rtl'>Worker کل chord رو اجرا می‌کنه. هنوز **۵ پست** (dedup).</span>

</div>

---

## ⚠️ نکته‌های مهم

### ۱. ویندوز: Worker باید <span dir='ltr'>`--pool=solo`</span> داشته باشه

پیش‌فرض <span dir='ltr'>Celery</span> (`prefork`) روی ویندوز کار نمی‌کنه (ویندوز فقط `spawn` داره،
نه `fork`). خروجی به‌هم‌ریخته می‌شه و Worker بسته نمی‌شه.

**راه‌حل:** <span dir='ltr'>`--pool=solo`</span> رو به دستور Worker اضافه کن. برای توقف،
`Ctrl+Break` یا <span dir='ltr'>`taskkill /F /IM celery.exe`</span>.

<div align='right' dir='rtl'>

### <span dir='rtl'>۲. <span dir='ltr'>Django 5.0.x</span> + <span dir='ltr'>Python 3.14</span> = کرش ادمین</span>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>Python 3.14 رفتار <span dir='ltr'>`super()`</span> رو تغییر داد، و <span dir='ltr'>Django < 5.2.8</span> می‌شکنه:</span>

</div>

```
AttributeError: 'super' object has no attribute 'dicts'
```
**راه‌حل:** Django رو به <span dir='ltr'>`>=5.2.8`</span> ارتقاء بده.

<div align='right' dir='rtl'>

### <span dir='rtl'>۳. DB منبع حقیقته، نه Redis</span>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>**درسی که به‌سختی گرفتیم:** نوشتن توی DB رو به چک Redis وابسته نکن.<br>
Redis می‌تونه با DB ناهماهنگ بشه (<span dir='ltr'>DB reset</span>، <span dir='ltr'>partial loss</span>، <span dir='ltr'>backup restore</span>)،
و اون‌وقت داده‌ها **برای همیشه** گم می‌شن.</span>

</div>

**الگوی درست:**
```python
post, created = RawPost.objects.get_or_create(
    source=source,
    external_id=sp.external_id,
    defaults={...},
)
```

<div align='right' dir='rtl'>

<span dir='rtl'><span dir='ltr'>`unique_together = ("source", "external_id")`</span> توی DB، تضمین واقعی idempotency‌ه.</span> <br>
<span dir='rtl'>Redis فقط برای <span dir='ltr'>observability</span> (`mark_seen`) و بهینه‌سازی (bulk pipeline checks).</span> <br>

</div>

### ۴. نکته‌ی حقوقی

<div align='right' dir='rtl'>

<span dir='rtl'>بسیاری از سایت‌های فریلنسری (<span dir='ltr'>Upwork</span>، <span dir='ltr'>Fiverr</span>، <span dir='ltr'>Freelancer</span>، پونیشا، ...) در<br>
**Terms of Service** خودشون اسکرپینگ رو **ممنوع** کردن. توی production:</span>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>1. اول **API رسمی** رو چک کن.</span> <br>
<span dir='rtl'>2. اگه نبود، **RSS** یا **sitemap** رو چک کن.</span> <br>
<span dir='rtl'>3. همیشه `robots.txt` رو بخون.</span> <br>
<span dir='rtl'>4. همیشه **rate limit** رعایت کن و **User-Agent** شفاف بفرست.</span> <br>

</div>

این دمو فقط از **APIهای عمومی** (<span dir='ltr'>Remotive</span>، <span dir='ltr'>Jobicy</span>) و یه منبع **Mock**
استفاده می‌کنه.

---

## ✅ چک‌لیست موفقیت

<div align='right' dir='rtl'>

<span dir='rtl'>• [ ] <span dir='ltr'>`memurai-cli ping`</span> ← `PONG`</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>`python manage.py migrate`</span> بدون خطا</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>`seed_skills`</span> ← ۲۶ مهارت</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>`seed_sources`</span> ← ۳ منبع</span> <br>
<span dir='rtl'>• [ ] Worker با <span dir='ltr'>`--pool=solo`</span> (ویندوز)</span> <br>
<span dir='rtl'>• [ ] تست ۱: اسکرپ <span dir='ltr'>Mock</span> ← ۵ <span dir='ltr'>`new_posts`</span>، ۵ <span dir='ltr'>`RawPost`</span></span> <br>
<span dir='rtl'>• [ ] تست ۲: داشبورد <span dir='ltr'>`alice`</span> ← ۳-۴ <span dir='ltr'>match</span></span> <br>
<span dir='rtl'>• [ ] تست ۳: اسکرپ دوباره ← <span dir='ltr'>`new_posts: 0`</span> (dedup)</span> <br>
<span dir='rtl'>• [ ] تست ۴: Beat هر ۵ دقیقه تریگر می‌کنه (اختیاری)</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>`radar:dlq`</span> توی Redis (اگه منبعی fail کرده)</span> <br>

</div>

---

## 🧠 مفاهیم کلیدی

<div align='right' dir='rtl'>

<span dir='rtl'>1. **<span dir='ltr'>Fan-out</span> با <span dir='ltr'>chord</span>** — <span dir='ltr'>`scrape_all_sources`</span> به تسک‌های per-source
   فان‌اوت می‌شه، بعد <span dir='ltr'>`finalize_scrape_run`</span> پس از اتمام همه اجرا می‌شه.</span> <br>
<span dir='rtl'>2. **<span dir='ltr'>Idempotency</span>** — <span dir='ltr'>`unique_together = ("source", "external_id")`</span> +
   <span dir='ltr'>`get_or_create`</span>. DB منبع حقیقته.</span> <br>
<span dir='rtl'>3. **<span dir='ltr'>Retry</span> با <span dir='ltr'>backoff</span>** — <span dir='ltr'>`autoretry_for=(Exception,)`</span>،
   <span dir='ltr'>`max_retries=3`</span>، <span dir='ltr'>`retry_backoff=True`</span>.</span> <br>
<span dir='rtl'>4. **<span dir='ltr'>acks_late</span>** — تسک **بعد از** اتمام ack می‌شه، پس کرش Worker
   باعث گم شدنش نمی‌شه.</span> <br>
<span dir='rtl'>5. **صف‌های اولویت‌دار** — <span dir='ltr'>`scraping`</span>، <span dir='ltr'>`processing`</span>، <span dir='ltr'>`matching`</span>، <span dir='ltr'>`default`</span>
   جدا هستن؛ اسکرپ کند، matching رو بلاک نمی‌کنه.</span> <br>
<span dir='rtl'>6. **قفل <span dir='ltr'>per-source</span>** — <span dir='ltr'>`SET NX EX`</span> (<span dir='ltr'>`radar:lock:{slug}`</span>) جلوی
   اسکرپ همزمان دو Worker رو از یه منبع می‌گیره.</span> <br>
<span dir='rtl'>7. **<span dir='ltr'>Rate limit</span>** — <span dir='ltr'>Lua token bucket</span> (<span dir='ltr'>`radar:rate:{slug}`</span>) تعداد
   درخواست در دقیقه رو محدود می‌کنه.</span> <br>
<span dir='rtl'>8. **<span dir='ltr'>Progress tracking</span>** — <span dir='ltr'>Redis Hash</span> (<span dir='ltr'>`radar:progress:{run_id}`</span>)
   شمارنده‌های <span dir='ltr'>`done`</span>/<span dir='ltr'>`failed`</span> رو نگه می‌داره.</span> <br>
<span dir='rtl'>9. **<span dir='ltr'>DLQ</span>** — سیگنال <span dir='ltr'>`task_failure`</span> شکست‌ها رو به <span dir='ltr'>`radar:dlq`</span> می‌فرسته.</span> <br>
<span dir='rtl'>10. **<span dir='ltr'>Beat</span>** — <span dir='ltr'>`scrape_all_sources`</span> هر ۵ دقیقه.</span> <br>
    
</div>

---

## ⚠️ امنیت

<div align='center' dir='rtl'>

| تنظیم |<span dir='rtl'> فعلی (dev) </span>|<span dir='rtl'> نیاز production </span>|
|-------|-----------|-----------------|
| <span dir='ltr'>`SECRET_KEY`</span> |<span dir='rtl'> پیش‌فرض Django </span>|<span dir='rtl'> راز تصادفی در <span dir='ltr'>`.env`</span> </span>|
| <span dir='ltr'>`DEBUG`</span> | <span dir='ltr'>`True`</span> | <span dir='ltr'>`False`</span> |
| <span dir='ltr'>Redis auth</span> |<span dir='rtl'> ندارد </span>|<span dir='rtl'> رمز + <span dir='ltr'>`bind 127.0.0.1`</span> </span>|
| <span dir='ltr'>`SCRAPER_USER_AGENT`</span> | <span dir='ltr'>Hard-coded</span> |<span dir='rtl'> قابل تنظیم از env </span>|
| <span dir='ltr'>Django version</span> | <span dir='ltr'>5.2.8+</span> | <span dir='ltr'>5.2.8+</span> (Python 3.14) |

</div>

**کجا پوشش می‌دهیم:** درس ۲۸ تا ۳۲ (فصل دیپلوی).

---

## ⏭ جلسه بعد

**درس ۱۹ — زمان‌بند کمپین ایمیلی**

فایل: `fa/19-email-campaign-scheduler/README.md`
