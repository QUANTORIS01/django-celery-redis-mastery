<div align='right' dir='rtl'>

[🇬🇧 English](/projects/22-rate-limiting-locks-ad-serving/README.md)

</div>

# پروژه ۲۲ — <span dir='ltr'>Rate Limiting</span> + <span dir='ltr'>Locks</span> + <span dir='ltr'>Ad Serving</span>

## 🎯 هدف این پروژه

<div align='right' dir='rtl'>

یه مینی‌پروژه‌ی **Ad Tech** که یه **پلتفرم واقعی نمایش تبلیغات** رو پیاده‌سازی می‌کنه:

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>• **۶ نوع تبلیغ**: <span dir='ltr'>Banner</span>، <span dir='ltr'>Pre-roll Video</span>، <span dir='ltr'>Mid-roll Video</span>، <span dir='ltr'>Audio</span>، <span dir='ltr'>Interstitial</span>، <span dir='ltr'>Native</span></span> <br>
<span dir='rtl'>• **پلیرهای واقعی** <span dir='ltr'>HTML5</span> — نه دکمه‌ی نمایشی. تبلیغ وسط محتوا قطع می‌شه.</span> <br>
<span dir='rtl'>• **Rate Limiting** — پنجره‌ی لغزان با <span dir='ltr'>Lua</span> + <span dir='ltr'>Sorted Set</span></span> <br>
<span dir='rtl'>• **Frequency Capping** — هر کاربر، هر تبلیغ، حداکثر <span dir='ltr'>N</span> بار</span> <br>
<span dir='rtl'>• **Distributed Lock** — <span dir='ltr'>SET NX EX</span> + <span dir='ltr'>Lua release</span></span> <br>
<span dir='rtl'>• **پنل ادمین اختصاصی** — ۶ کارت آماری + ۳ نمودار <span dir='ltr'>Chart.js</span> + جدول per-ad</span> <br>
<span dir='rtl'>• **Celery Beat** — تجمیع ساعتی + پاک‌سازی روزانه</span> <br>

</div>

<div align='right' dir='rtl'>

**هر نمایش تبلیغ از این مسیر می‌گذره:** <span dir='ltr'>`serve ← budget ← frequency ← lock ← eligibility`</span>

</div>

---

## 📚 درسنامه مرتبط

<div align='right' dir='rtl'>

<span dir='rtl'>• 🇮🇷 [**درس ۲۲ — <span dir='ltr'>Rate Limiting</span> + <span dir='ltr'>Locks</span> + <span dir='ltr'>Ad Serving</span>**](/fa/22-rate-limiting-locks-ad-serving/README.md)</span> <br>
<span dir='rtl'>• 🇬🇧 [<span dir='ltr'>Lesson 22 — Rate Limiting + Locks + Ad Serving</span>](/en/22-rate-limiting-locks-ad-serving/README.md)</span> <br>

</div>

---

## 🧠 چرا این پروژه؟

### داستان روزمره

<div align='right' dir='rtl'>

<span dir='rtl'>تصور کن یه **وب‌سایت تبلیغاتی** داری. اگه کاربر یه تبلیغ رو ۵۰ بار در ساعت ببینه، دیگه کلیک نمی‌کنه. شبکه‌ی تبلیغاتی گوگل بهت هشدار می‌ده. پس لازم داری:</span> <br>
<span dir='rtl'>• **Rate Limiting** — هر <span dir='ltr'>IP</span> حداکثر ۶۰ درخواست در دقیقه، وگرنه <span dir='ltr'>429</span></span> <br>
<span dir='rtl'>• **Frequency Capping** — همون کاربر، همون تبلیغ، حداکثر ۳ بار در ساعت</span> <br>
<span dir='rtl'>• **سقف بودجه** — وقتی تبلیغ‌دهنده ۱۰۰۰ دلار خرج کرد، تبلیغش قطع می‌شه</span> <br>
<span dir='rtl'>• **قفل توزیع‌شده** — دو <span dir='ltr'>Worker</span> همزمان ← فقط یکی نمایش می‌ده</span> <br>
<span dir='rtl'>• **آمار** — داشبورد <span dir='ltr'>CTR</span>، درآمد، بودجه‌ی باقی‌مانده</span> <br>
<span dir='rtl'>بدون این‌ها، پلتفرم تبلیغاتیت شکسته‌ست.</span> <br>

</div>

### این پروژه در بازار کار چه استفاده‌ای داره؟

<div align='right' dir='rtl'>

<span dir='rtl'>هر پلتفرم <span dir='ltr'>Ad Tech</span> / <span dir='ltr'>SaaS</span> که تبلیغات نمایش می‌ده، همین الگو رو داره:</span> <br>
<span dir='rtl'>• **<span dir='ltr'>Ad Tech</span>** — <span dir='ltr'>Google Ads</span>, <span dir='ltr'>Meta Ads</span>, <span dir='ltr'>Programmatic</span></span> <br>
<span dir='rtl'>• **فروشگاه آنلاین** — محصولات اسپانسرشده، بنر تخفیف</span> <br>
<span dir='rtl'>• **رسانه** — <span dir='ltr'>Pre-roll/Mid-roll</span> یوتیوب، تبلیغ صوتی اسپاتیفای</span> <br>
<span dir='rtl'>• **اپ موبایل** — <span dir='ltr'>Interstitial</span>، ویدیوی جایزه‌دار</span> <br>
<span dir='rtl'>• **وبلاگ/خبر** — <span dir='ltr'>Native Ads</span>، بنر کنار صفحه</span> <br>
<span dir='rtl'>**همه‌شون یه الگو دارن:** «درخواست ← چک Rate ← چک Frequency ← قفل ← چک بودجه ← نمایش».</span> <br>

</div>

---

## 🛠️ چه چیزهایی می‌سازیم؟

### مدل‌های دامنه (<span dir='ltr'>`ads/models.py`</span>)

<div align='right' dir='rtl'>

<span dir='rtl'>1. **`Ad`** — کمپین: عنوان، نوع، جایگاه، بودجه، سقف‌ها، مدیا</span> <br>
<span dir='rtl'>2. **`AdImpression`** — هر نمایش: کاربر، <span dir='ltr'>IP</span>، هزینه، کلیک، رد، تکمیل</span> <br>
<span dir='rtl'>3. **`DailyAdStat`** — آمار تجمیع‌شده‌ی روزانه (پر شده توسط <span dir='ltr'>Beat</span>)</span> <br>

</div>

### سرویس‌های <span dir='ltr'>Redis</span> (<span dir='ltr'>`ads/services/`</span>)

<div align='right' dir='rtl'>

<span dir='rtl'>• **<span dir='ltr'>`redis_client.py`</span>** — اتصال مشترک (DB 3)</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`rate_limiter.py`</span>** — پنجره لغزان <span dir='ltr'>Lua</span> (<span dir='ltr'>Sorted Set</span>)</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`lock.py`</span>** — <span dir='ltr'>SET NX EX</span> + <span dir='ltr'>Lua release</span></span> <br>
<span dir='rtl'>• **<span dir='ltr'>`frequency_capper.py`</span>** — <span dir='ltr'>INCR</span> + <span dir='ltr'>EXPIRE</span> به ازای هر کاربر/تبلیغ</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`ad_selector.py`</span>** — نمایش اتمیک (<span dir='ltr'>lock</span> ← <span dir='ltr'>frequency</span> ← <span dir='ltr'>budget</span> ← <span dir='ltr'>impression</span>)</span> <br>

</div>

### تسک‌های <span dir='ltr'>Celery</span> (<span dir='ltr'>`ads/tasks.py`</span>)

<div align='right' dir='rtl'>

<span dir='rtl'>1. **`record_click`** — ثبت کلیک به‌صورت async</span> <br>
<span dir='rtl'>2. **`aggregate_daily_stats`** — <span dir='ltr'>Beat</span> ساعتی: آمار دیروز ← <span dir='ltr'>DailyAdStat</span></span> <br>
<span dir='rtl'>3. **`cleanup_old_impressions`** — <span dir='ltr'>Beat</span> روزانه: حذف قدیمی‌تر از ۹۰ روز</span> <br>

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'><span dir='ltr'>UI</span> (HTML/CSS خام + JS خام)</span>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>• **<span dir='ltr'>`home.html`</span>** — ۳ اسلات تبلیغ (بالا/وسط/پایین)</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`blog.html`</span>** — ۴ اسلات (بالا/native/کنار/پایین)</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`video.html`</span>** — پلیر واقعی <span dir='ltr'>HTML5</span> با <span dir='ltr'>pre-roll</span> + <span dir='ltr'>mid-roll</span></span> <br>
<span dir='rtl'>• **<span dir='ltr'>`audio.html`</span>** — پلیر واقعی صوتی با <span dir='ltr'>mid-roll</span></span> <br>
<span dir='rtl'>• **<span dir='ltr'>`app_simulator.html`</span>** — اپ قفل؛ باز شدن با تبلیغ یا پریمیوم</span> <br>
<span dir='rtl'>• **<span dir='ltr'>`dashboard.html`</span>** — ۶ کارت + ۳ نمودار <span dir='ltr'>Chart.js</span> + جدول per-ad</span> <br>

</div>

---

## 📁 ساختار پروژه

```text
22-rate-limiting-locks-ad-serving/
├── requirements.txt
├── manage.py
├── config/
│   ├── __init__.py
│   ├── celery.py
│   ├── settings.py
│   └── urls.py
└── ads/
    ├── models.py
    ├── admin.py
    ├── apps.py
    ├── tasks.py
    ├── views.py
    ├── urls.py
    ├── services/
    │   ├── redis_client.py
    │   ├── rate_limiter.py
    │   ├── lock.py
    │   ├── frequency_capper.py
    │   └── ad_selector.py
    ├── management/commands/
    │   └── seed_ads.py
    ├── templates/ads/
    │   ├── base.html
    │   ├── home.html
    │   ├── blog.html
    │   ├── video.html
    │   ├── audio.html
    │   ├── app_simulator.html
    │   └── dashboard.html
    ├── templates/registration/
    │   └── login.html
    └── static/ads/
        ├── ads.css
        └── ads.js
```

---

## 🧰 پیش‌نیازها

<div align='right' dir='rtl'>

<span dir='rtl'>• **<span dir='ltr'>Python 3.10+</span>**</span> <br>
<span dir='rtl'>• **<span dir='ltr'>Django 5.2.8+</span>**</span> <br>
<span dir='rtl'>• **<span dir='ltr'>Redis</span> (Memurai) روی <span dir='ltr'>localhost:6379</span>**</span> <br>

</div>

```powershell
memurai-cli ping
# PONG
```

---

## 📦 پکیج‌ها

<div align='center' dir='rtl'>

| پکیج | هدف |
|------|------|
| <span dir='ltr'>`Django>=5.2.8,<5.3`</span> | <span dir='rtl'>فریم‌ورک وب</span> |
| <span dir='ltr'>`celery==5.4.0`</span> | <span dir='rtl'>صف تسک</span> |
| <span dir='ltr'>`redis>=6.1.0`</span> | <span dir='rtl'>کلاینت Redis</span> |
| <span dir='ltr'>`packaging==24.2`</span> | <span dir='rtl'>مقایسه نسخه (نیاز Celery)</span> |

</div>

---

## 🚀 اجرا

### ترمینال ۱ — راه‌اندازی

```powershell
cd projects/22-rate-limiting-locks-ad-serving
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_ads
python manage.py createsuperuser
python manage.py runserver
```

### ترمینال ۲ — <span dir='ltr'>Worker</span> (⚠️ ویندوز: <span dir='ltr'>`--pool=solo`</span>)

```powershell
celery -A config worker -l info -Q ads,default --pool=solo
```

### ترمینال ۳ — <span dir='ltr'>Beat</span>

```powershell
celery -A config beat -l info
```

---

## 🧪 تست

### تست ۱ — خانه (۳ بنر متفاوت)

<div align='right' dir='rtl'>

<span dir='rtl'>1. برو <span dir='ltr'>`/`</span></span><br>
<span dir='rtl'>2. **انتظار:** ۳ بنر متفاوت در ۳ اسلات:</span><br>
   <span dir='rtl' style='margin-right:32px;'>⁌ بالا: <span dir='ltr'>Summer Sale Banner</span> یا <span dir='ltr'>Black Friday Banner</span></span> <br>
   <span dir='rtl' style='margin-right:32px;'>⁌ وسط: <span dir='ltr'>Home Mid Banner</span></span> <br>
   <span dir='rtl' style='margin-right:32px;'>⁌ پایین: <span dir='ltr'>Home Bottom Banner</span></span> <br>

</div>

### تست ۲ — وبلاگ (۴ تبلیغ متفاوت)

<div align='right' dir='rtl'>

<span dir='rtl'>1. برو <span dir='ltr'>`/blog/`</span></span><br>
<span dir='rtl'>2. **انتظار:** ۴ تبلیغ در ۴ موقعیت:</span><br>
   <span dir='rtl' style='margin-right:32px;'>⁌ بالا: <span dir='ltr'>Blog Top Banner</span></span> <br>
   <span dir='rtl' style='margin-right:32px;'>⁌ وسط: <span dir='ltr'>Native Blog Recommendation</span></span> <br>
   <span dir='rtl' style='margin-right:32px;'>⁌ کنار: <span dir='ltr'>Blog Sidebar Ad</span></span> <br>
   <span dir='rtl' style='margin-right:32px;'>⁌ پایین: <span dir='ltr'>Blog Footer Banner</span></span> <br>

</div>

### تست ۳ — ویدیو (<span dir='ltr'>pre-roll</span> + <span dir='ltr'>mid-roll</span> واقعی)

<div align='right' dir='rtl'>

<span dir='rtl'>1. برو <span dir='ltr'>`/video/`</span></span><br>
<span dir='rtl'>2. **Play** بزن</span><br>
<span dir='rtl'>3. **انتظار:**</span><br>
   <span dir='rtl' style='margin-right:32px;'>⁌ **pre-roll** واقعی پخش می‌شه</span> <br>
   <span dir='rtl' style='margin-right:32px;'>⁌ بعد از ۵ ثانیه دکمه‌ی <span dir='ltr'>Skip</span> ظاهر می‌شه</span> <br>
   <span dir='rtl' style='margin-right:32px;'>⁌ بعد **ویدیوی اصلی** شروع می‌شه</span> <br>
   <span dir='rtl' style='margin-right:32px;'>⁌ در ثانیه ۱۰ <span dir='ltr'>pause</span> ← **<span dir='ltr'>mid-roll</span>** واقعی</span> <br>
   <span dir='rtl' style='margin-right:32px;'>⁌ بعد ادامه‌ی ویدیو</span> <br>

</div>

> ⚠️ **نکته‌ی مهم:** تبلیغ‌های ویدیویی پیش‌فرض از URL گوگل استفاده می‌کنن (`commondatastorage.googleapis.com`). اگه در شبکه‌ی تو مسدود بود، تبلیغ به‌صورت متن fallback نمایش داده می‌شه (نه ویدیو). راه‌حل در بخش Troubleshooting.

### تست ۴ — صدا (mid-roll واقعی)

<div align='right' dir='rtl'>

<span dir='rtl'>1. برو <span dir='ltr'>`/audio/`</span></span><br>
<span dir='rtl'>2. **Play** بزن</span><br>
<span dir='rtl'>3. **انتظار:**</span><br>
   <span dir='rtl' style='margin-right:32px;'>⁌ پادکست <span dir='ltr'>SoundHelix</span> پخش می‌شه</span><br>
   <span dir='rtl' style='margin-right:32px;'>⁌ در ثانیه ۲۰ **ساکت** می‌شه</span><br>
   <span dir='rtl' style='margin-right:32px;'>⁌ **تبلیغ صوتی** <span dir='ltr'>SoundHelix-Song-2</span> با صدا پخش می‌شه</span><br>
   <span dir='rtl' style='margin-right:32px;'>⁌ بعد پادکست **از همون‌جا** ادامه می‌ده</span><br>

</div>

### تست ۵ — اپ (قفل تا تبلیغ یا پریمیوم)

<div align='right' dir='rtl'>

<span dir='rtl'>1. برو <span dir='ltr'>`/app/`</span></span><br>
<span dir='rtl'>2. **انتظار:** صفحه blur + مودال «App Locked» با دو دکمه</span><br>
<span dir='rtl'>3. **Watch Ad** ← تبلیغ ویدیویی واقعی ← Skip بعد از ۵ ثانیه ← اپ آزاد</span><br>
<span dir='rtl'>4. یا **<span dir='ltr'>Subscribe Premium</span>** ← <span dir='ltr'>reload</span> ← بدون مودال + بج <span dir='ltr'>`Premium ✓`</span></span><br>

</div>

### تست ۶ — Frequency Capping

<div align='right' dir='rtl'>

<span dir='rtl'>1. <span dir='ltr'>`/`</span> رو ۵ بار refresh کن</span><br>
<span dir='rtl'>2. **انتظار:** بعد از ۵ بار، بنرها دیگه ظاهر نمی‌شن (`No ad available`)</span><br>

</div>

### تست ۷ — <span dir='ltr'>Rate Limiting</span> (429)

<div align='right' dir='rtl'>

<span dir='rtl'>1. با <span dir='ltr'>F12</span> ← <span dir='ltr'>Network</span> ← <span dir='ltr'>Fetch/XHR</span> زیر نظر بگیر</span><br>
<span dir='rtl'>2. ۶۱ درخواست به <span dir='ltr'>`/api/ads/serve/<placement>/`</span> در ۱ دقیقه (refresh سریع)</span><br>
<span dir='rtl'>3. **انتظار:** درخواست ۶۱ام ← **<span dir='ltr'>429 Too Many Requests</span>**</span><br>

</div>

### تست ۸ — داشبورد

<div align='right' dir='rtl'>

<span dir='rtl'>1. با یه <span dir='ltr'>staff</span> لاگین کن</span><br>
<span dir='rtl'>2. برو <span dir='ltr'>`/dashboard/`</span></span><br>
<span dir='rtl'>3. **انتظار:**</span><br>
   <span dir='rtl' style='margin-right:32px;'>⁌ ۶ کارت آماری: <span dir='ltr'>Impressions</span> / <span dir='ltr'>Clicks</span> / <span dir='ltr'>CTR</span> / <span dir='ltr'>Revenue</span> / <span dir='ltr'>Skips</span> / <span dir='ltr'>Completions</span></span><br>
   <span dir='rtl' style='margin-right:32px;'>⁌ ۳ نمودار <span dir='ltr'>Chart.js</span> (۷ روز اخیر)</span><br>
   <span dir='rtl' style='margin-right:32px;'>⁌ جدول per-ad با بودجه‌ی باقی‌مانده</span><br>

</div>

### تست ۹ — ثبت کلیک

<div align='right' dir='rtl'>

<span dir='rtl'>1. روی هر تبلیغ کلیک کن</span><br>
<span dir='rtl'>2. برو <span dir='ltr'>`/admin/ads/adimpression/`</span></span><br>
<span dir='rtl'>3. **انتظار:** ردیف با <span dir='ltr'>`clicked=True`</span></span><br>

</div>

### تست ۱۰ — تجمیع Beat

<div align='right' dir='rtl'>

<span dir='rtl'>1. صبر کن برای ساعت بعد (یا دستی اجرا کن):</span><br>

   <div align='left' dir='ltr'>

   ```powershell
   python manage.py shell -c "from ads.tasks import aggregate_daily_stats; aggregate_daily_stats()"
   ```

   </div>

<span dir='rtl'>2. **انتظار:** پیام <span dir='ltr'>`Aggregated N ads for YYYY-MM-DD`</span> + ردیف‌های جدید در <span dir='ltr'>`DailyAdStat`</span></span><br>

</div>

---

## ✅ چک‌لیست موفقیت

<div align='right' dir='rtl'>

<span dir='rtl'>• [ ] <span dir='ltr'>`memurai-cli ping`</span> ← `PONG`</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>`python manage.py migrate`</span> بدون خطا</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>`seed_ads`</span> ← ۱۲ تبلیغ</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>Worker</span> با <span dir='ltr'>`--pool=solo`</span></span> <br>
<span dir='rtl'>• [ ] تست ۱: ۳ بنر خانه</span> <br>
<span dir='rtl'>• [ ] تست ۲: ۴ تبلیغ وبلاگ</span> <br>
<span dir='rtl'>• [ ] تست ۳: ویدیو <span dir='ltr'>pre-roll</span> + <span dir='ltr'>mid-roll</span></span> <br>
<span dir='rtl'>• [ ] تست ۴: صدا <span dir='ltr'>mid-roll</span></span> <br>
<span dir='rtl'>• [ ] تست ۵: اپ قفل ← تبلیغ ← آزاد</span> <br>
<span dir='rtl'>• [ ] تست ۶: Frequency Cap بعد از ۵ بار</span> <br>
<span dir='rtl'>• [ ] تست ۷: <span dir='ltr'>429</span> بعد از ۶۰ درخواست</span> <br>
<span dir='rtl'>• [ ] تست ۸: داشبورد با ۶ کارت + ۳ نمودار</span> <br>
<span dir='rtl'>• [ ] تست ۹: کلیک در ادمین ثبت شده</span> <br>
<span dir='rtl'>• [ ] تست ۱۰: <span dir='ltr'>Beat</span> تجمیع</span> <br>

</div>

---

## 🧠 مفاهیم کلیدی

<div align='right' dir='rtl'>

<span dir='rtl'>1. **Sliding Window Rate Limiting** — <span dir='ltr'>Lua</span> + <span dir='ltr'>Sorted Set</span>. پنجره‌ی لغزان اتمیک. دقیق‌تر از Fixed Window.</span> <br>
<span dir='rtl'>2. **Distributed Lock** — <span dir='ltr'>SET NX EX</span> + <span dir='ltr'>Lua release</span>. فقط صاحب قفل آزاد می‌کنه.</span> <br>
<span dir='rtl'>3. **Frequency Capping** — <span dir='ltr'>INCR</span> + <span dir='ltr'>EXPIRE</span> به ازای هر کاربر/تبلیغ.</span> <br>
<span dir='rtl'>4. **رزرو اتمیک بودجه** — <span dir='ltr'>F()</span> expression در <span dir='ltr'>UPDATE</span>.</span> <br>
<span dir='rtl'>5. **Celery Beat** — تجمیع ساعتی + پاک‌سازی روزانه.</span> <br>
<span dir='rtl'>6. **Chart.js** — نمایش زنده‌ی آمار.</span> <br>
<span dir='rtl'>7. **داشبورد فقط staff** — <span dir='ltr'>`@staff_member_required`</span>.</span> <br>
<span dir='rtl'>8. **پلیرهای واقعی HTML5** — رویدادهای <span dir='ltr'>`<video>`</span> و <span dir='ltr'>`<audio>`</span>.</span> <br>
<span dir='rtl'>9. **Pre-roll / Mid-roll** — خط زمانی محتوا vs خط زمانی تبلیغ.</span> <br>
<span dir='rtl'>10. **Premium unlock** — اشتراک مبتنی بر session.</span> <br>
<span dir='rtl'>11. **<span dir='ltr'>Media URL fallback</span>** — URL خارجی یا فایل آپلودی.</span> <br>
<span dir='rtl'>12. **Lua در Redis** — منطق چندمرحله‌ای اتمیک.</span> <br>

</div>

---

## ⚠️ امنیت

<div align='center' dir='rtl'>

| تنظیم |<span dir='rtl'> فعلی (dev) </span>|<span dir='rtl'> نیاز production </span>|
|-------|-----------|-----------------|
| <span dir='ltr'>`SECRET_KEY`</span> | <span dir='ltr'>Hardcoded</span> | <span dir='rtl'>راز تصادفی در <span dir='ltr'>`.env`</span></span> |
| <span dir='ltr'>`DEBUG`</span> | <span dir='ltr'>`True`</span> | <span dir='ltr'>`False`</span> |
| <span dir='ltr'>Redis auth</span> |<span dir='rtl'> ندارد </span>| <span dir='rtl'>رمز + <span dir='ltr'>`bind 127.0.0.1`</span></span> |
| <span dir='ltr'>Rate limit store</span> | <span dir='ltr'>Redis</span> | <span dir='rtl'>همون، یا Cloudflare</span> |
| <span dir='ltr'>Ad serving</span> | <span dir='ltr'>SQLite + Redis</span> | <span dir='ltr'>Postgres + Redis Cluster</span> |
| <span dir='rtl'>دسترسی داشبورد</span> | <span dir='ltr'>`staff_member_required`</span> | <span dir='ltr'>+ audit log</span> |
| <span dir='ltr'>Video URLs</span> | <span dir='ltr'>local / CDN</span> | <span dir='rtl'>CDN با Signed URLs</span> |

</div>

---

<div align='right' dir='rtl'>

## <span dir='rtl'>🔧 Troubleshooting — ویدیو تبلیغ پخش نمی‌شه</span>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>اگه <span dir='ltr'>pre-roll</span> یا <span dir='ltr'>mid-roll</span> به‌صورت متن نمایش داده می‌شه (نه ویدیو)، یعنی URL گوگل در شبکه‌ی تو مسدود شده. **دو راه‌حل:**</span> <br>

</div>

### راه‌حل ۱ — ویدیوی لوکال (توصیه‌شده)

**قدم ۱:** یه ویدیوی کوتاه (زیر ۵ مگ) دانلود کن:

```text
http://clips.vorwaerts-gmbh.de/big_buck_bunny.mp4
```

**قدم ۲:** فایل رو بذار توی:

```text
media/videos/sample.mp4
```

**قدم ۳:** توی `ads/management/commands/seed_ads.py`، برای تبلیغ‌های ویدیویی:

```python
"media_url": "/media/videos/sample.mp4",
```

**قدم ۴:** دوباره seed کن:

```powershell
python manage.py seed_ads
```

### راه‌حل ۲ — CDN جایگزین

اگه نمی‌خوای دانلود کنی، `media_url` تبلیغ‌های ویدیویی رو به یه CDN دیگه عوض کن:

```text
https://media.w3.org/2010/05/sintel/trailer.mp4
```

---

## ⏭ جلسه بعد

<div align='right' dir='rtl'>

<span dir='rtl'>**درس ۲۳ — فروشگاه چندفروشندگی (<span dir='ltr'>Multi-vendor E-commerce</span>)**</span> <br>
<span dir='rtl'>فایل: `fa/23-multi-vendor-ecommerce/README.md`</span> <br>

</div>
