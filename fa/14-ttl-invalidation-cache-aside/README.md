<div align='right' dir='rtl'>

[🇬🇧 English](/en/14-ttl-invalidation-cache-aside/README.md)

</div>

# درس ۱۴ — <span dir='ltr'>TTL</span>، <span dir='ltr'>Invalidation</span>، <span dir='ltr'>Cache-Aside</span>، <span dir='ltr'>Keyspace Notifications</span> و Memory Management

## 🎯 هدف این درس

در پایان این درس:

<div align='right' dir='rtl'>

<span dir='rtl'>• **TTL** را کامل می‌فهمی — با مثال‌های روزمره.</span> <br>
<span dir='rtl'>• سه **استراتژی Invalidation** (پاک کردن کش) را یاد می‌گیری.</span> <br>
<span dir='rtl'>• **الگوی Cache-Aside** را کامل درک می‌کنی — همان الگویی که در ۹۹٪ پروژه‌ها استفاده می‌شود.</span> <br>
<span dir='rtl'>• با **Keyspace Notifications** آشنا می‌شوی — Redis چطور بهت خبر می‌دهد «کلید X منقضی شد».</span> <br>
<span dir='rtl'>• با <span dir='ltr'>**Memory Management**</span> (`maxmemory` و `maxmemory-policy`) آشنا می‌شوی — چطور Redis را از پر شدن نجات دهی.</span> <br>
<span dir='rtl'>• **خط‌به‌خط** کدهای پروژه ۱۴ را کامل می‌فهمی — بدون جا انداختن هیچ فایلی.</span> <br>

</div>

**پیش‌نیاز:** این درس را بعد از درس ۱۳ بخوان.

---

## 📖 بخش ۱: <span dir='ltr'>TTL</span> — Time To Live (زمان زنده ماندن)

<div align='right' dir='rtl'>

### <span dir='rtl'>TTL چیست؟ (مثال روزمره)</span>

</div>

تصور کن یه **شیر توی یخچال** داری. روی بسته‌ش نوشته «تا ۳ روز دیگه مصرف کن». بعد از ۳ روز، شیر خراب می‌شه، دورش می‌ریزی.

<div align='right' dir='rtl'>

<span dir='rtl'>**TTL در کش هم دقیقاً همینه.** به Redis می‌گی: «این داده رو ۵ دقیقه نگه دار. بعد از ۵ دقیقه، خودکار پاکش کن».</span>

</div>

### چرا TTL حیاتی است؟

**دلیل اول — جلوگیری از پر شدن Redis:** اگه TTL نباشه، Redis با داده‌های قدیمی پر می‌شه و از کار می‌افته.

**دلیل دوم — تازگی داده:** اگه TTL نباشه، داده‌ی کهنه تا ابد توی کش می‌مونه. مثلاً قیمت محصول ۳ ماه پیش!

**دلیل سوم — خودترمیمی:** اگه یه باگ باعث بشه داده‌ی اشتباه کش بشه، بعد از TTL خودش پاک می‌شه. **مثل یه قرنطینه‌ی خودکار.**

<div align='right' dir='rtl'>

### <span dir='rtl'>TTL مناسب چقدر است؟</span>

</div>

بستگی به **سرعت تغییر داده** داره:

<div align='center' dir='rtl'>

| نوع داده |<span dir='rtl'> TTL مناسب </span>| چرا؟ |
|----------|-----------|------|
|<span dir='rtl'> لیست محصولات </span>|<span dir='rtl'> ۵ دقیقه تا ۱ ساعت </span>|<span dir='rtl'> کم تغییر می‌کنه </span>|
|<span dir='rtl'> تنظیمات سایت </span>|<span dir='rtl'> ۱ ساعت تا ۱ روز </span>|<span dir='rtl'> تقریباً ثابته </span>|
|<span dir='rtl'> تعداد بازدید </span>|<span dir='rtl'> ۱-۵ دقیقه </span>|<span dir='rtl'> سریع تغییر می‌کنه </span>|
|<span dir='rtl'> قیمت ارز </span>|<span dir='rtl'> ۱۰-۳۰ ثانیه </span>|<span dir='rtl'> لحظه‌ای تغییر می‌کنه </span>|
|<span dir='rtl'> **موجودی صندلی سینما** </span>|<span dir='rtl'> **۳۰ ثانیه** </span>|<span dir='rtl'> **هر لحظه ممکنه یه بلیط فروخته بشه** </span>|

</div>

**قاعده‌ی کلی:** TTL رو **کوتاه‌تر** از «زمانی که کاربر متوجه کهنگی می‌شه» انتخاب کن. اگه کاربر بعد از ۳۰ ثانیه متوجه می‌شه موجودی صندلی عوض شده، TTL رو ۳۰ ثانیه بذار.

<div align='right' dir='rtl'>

### <span dir='rtl'>TTL در پروژه ۱۴ (نمونه‌های واقعی)</span>

</div>

در این پروژه، سه TTL متفاوت داریم:

```python
MOVIE_CACHE_TTL = 300   # ۵ دقیقه برای جزئیات فیلم
LIST_CACHE_TTL = 60     # ۱ دقیقه برای لیست فیلم‌ها
SEAT_CACHE_TTL = 30     # ۳۰ ثانیه برای موجودی صندلی
```

**چرا این تفاوت‌ها؟**

<div align='right' dir='rtl'>

<span dir='rtl'>• **جزئیات فیلم (۵ دقیقه):** اسم فیلم، ژانر، توضیحات — کم تغییر می‌کنن.</span> <br>
<span dir='rtl'>• **لیست فیلم‌ها (۱ دقیقه):** اگه ادمین فیلم جدید اضافه کنه، ۱ دقیقه بعد دیده می‌شه — کافیه.</span> <br>
<span dir='rtl'>• **موجودی صندلی (۳۰ ثانیه):** اگه ۵ دقیقه کش بشه، کاربر صندلی‌ای می‌بینه که فروخته شده — **فاجعه.**</span> <br>

</div>

### چطور TTL در Redis تنظیم می‌کنیم؟

**روش ۱ — <span dir='ltr'>`setex`</span> (<span dir='ltr'>SET</span> + <span dir='ltr'>EXpire</span>):**

```python
r.setex("key", 300, "value")   # TTL = 300 ثانیه
```

**روش ۲ — در Django Cache:**

```python
cache.set("key", value, timeout=300)
```

**روش ۳ — `expire` (تنظیم TTL روی کلید موجود):**

```python
r.expire("existing_key", 300)
```

**تفاوت:** `setex` هم ذخیره می‌کنه هم TTL می‌ده. `expire` فقط TTL می‌ده روی کلیدی که از قبل هست.

---

## 📖 بخش ۲: Invalidation — پاک کردن کش

<div align='right' dir='rtl'>

### <span dir='rtl'>Invalidation چیست؟ (مثال روزمره)</span>

</div>

تصور کن یه **منو توی رستوران** داری. ۵۰ نسخه چاپ کردی و دادی به گارسون‌ها. حالا یه غذا جدید اضافه کردی. اگه **منوهای قدیمی رو پاک نکنی**، گارسون‌ها همچنان منوی قدیمی می‌دن به مشتری.

<div align='right' dir='rtl'>

<span dir='rtl'>**Invalidation یعنی:** «وقتی داده تغییر کرد، کش قدیمی رو پاک کن تا دفعه‌ی بعد نسخه‌ی جدید ساخته بشه».</span>

</div>

### سه استراتژی Invalidation

#### استراتژی ۱ — TTL کوتاه (راحت‌ترین)

**ایده:** فقط TTL بذار (مثلاً ۵ دقیقه). بعد از ۵ دقیقه، خودکار پاک می‌شه.

**مزیت:** ساده. لازم نیست کد invalidation بنویسی.

**عیب:** داده تا ۵ دقیقه کهنه است.

**مثال:** لیست محصولات فروشگاه. اگه ۵ دقیقه قدیمی باشه، مشکلی نیست.

#### استراتژی ۲ — حذف صریح (دقیق‌ترین)

**ایده:** بعد از هر تغییر، <span dir='ltr'>`cache.delete(key)`</span> بزن.

```python
def article_edit(request, article_id):
    article = Article.objects.get(id=article_id)
    article.title = request.POST.get("title")
    article.save()
    
    cache.delete(f"article:detail:{article_id}")   # ← این خط
```

**مزیت:** دقیق. دفعه‌ی بعد که کاربر می‌خونه، حتماً داده‌ی تازه می‌گیره.

**عیب:** باید همه‌جا یادت باشه `delete` بزنی. اگه یه جا فراموش کنی، داده کهنه می‌مونه.

#### استراتژی ۳ — نسخه‌گذاری (برای تغییرات کلی)

**ایده:** یه `CACHE_VERSION` داشته باش. وقتی می‌خوای همه‌ی کش رو باطل کنی، فقط نسخه رو عوض کن.

```python
CACHE_VERSION = 2   # قبلاً ۱ بود
```

حالا کلیدها از <span dir='ltr'>`newsapp:1:article:1`</span> به <span dir='ltr'>`newsapp:2:article:1`</span> تغییر می‌کنن. **کلیدهای قدیمی (نسخه ۱) دیگه خونده نمی‌شن.** خودشون با TTL منقضی می‌شن.

**مزیت:** یه تغییر، همه‌ی کش باطل می‌شه.

**عیب:** برای invalidation یه کلید خاص مناسب نیست.

### کدام استراتژی را انتخاب کنیم؟

<div align='center' dir='rtl'>

| سناریو | استراتژی |
|--------|----------|
|<span dir='rtl'> داده کم تغییر می‌کنه و کمی کهنگی مهم نیست </span>|<span dir='rtl'> TTL کوتاه </span>|
|<span dir='rtl'> داده مهمه و کهنگی فاجعه‌ست </span>|<span dir='rtl'> حذف صریح </span>|
|<span dir='rtl'> تغییرات ساختاری کلی (مثلاً تغییر schema) </span>|<span dir='rtl'> نسخه‌گذاری </span>|

</div>

**در پروژه ۱۴، از ترکیب استفاده کردیم:**

<div align='right' dir='rtl'>

<span dir='rtl'>• **جزئیات فیلم:** حذف صریح (در `movie_edit`) + <span dir='ltr'>TTL</span> ۵ دقیقه</span> <br>
<span dir='rtl'>• **موجودی صندلی:** فقط <span dir='ltr'>TTL</span> ۳۰ ثانیه (چون هر لحظه عوض می‌شه)</span> <br>

</div>

---

## 📖 بخش ۳: الگوی Cache-Aside (کلاسیک)

<div align='right' dir='rtl'>

### <span dir='rtl'>Cache-Aside چیست؟ (مثال روزمره)</span>

</div>

تصور کن هر روز صبح می‌ری سر کار. برای ناهار، دو راه داری:

**راه اول (بدون Cache-Aside):** هر روز ظهر می‌ری رستوران، سفارش می‌دی، ۳۰ دقیقه صبر می‌کنی، غذا می‌خوری. **هر روز ۳۰ دقیقه.**

**راه دوم (با Cache-Aside):** یه بار می‌ری رستوران، **دو پرس** می‌خری. یکی رو می‌خوری، یکی رو **توی یخچال دفتر** می‌ذاری. فردا ظهر، اول **یخچال** رو چک می‌کنی:

<div align='right' dir='rtl'>

<span dir='rtl'>• اگه غذا توی یخچال بود (Cache Hit): **فوری می‌خوری.**</span> <br>
<span dir='rtl'>• اگه نبود (Cache Miss): **دوباره می‌ری رستوران** و این بار دوباره دو پرس می‌گیری.</span> <br>

</div>

**این دقیقاً الگوی Cache-Aside است.**

### الگو در کد

```python
def get_data(key):
    # ۱. اول کش رو چک کن
    cached = cache.get(key)
    
    if cached is not None:
        # Cache Hit — از کش برگردان
        return cached
    
    # ۲. Cache Miss — از منبع اصلی بخوان
    data = fetch_from_source()
    
    # ۳. در کش ذخیره کن
    cache.set(key, data, timeout=300)
    
    return data
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`cached = cache.get(key)`</span> |<span dir='rtl'> **«اول کش رو چک کن»** — اگه داده هست، برمی‌گردونه. اگه نیست، `None`. </span>|
| <span dir='ltr'>`if cached is not None:`</span> |<span dir='rtl'> **«اگه توی کش بود»** (Cache Hit). </span>|
| <span dir='ltr'>`return cached`</span> |<span dir='rtl'> «همون رو برگردان — سریع». </span>|
| <span dir='ltr'>`data = fetch_from_source()`</span> |<span dir='rtl'> **«اگه نبود»** (Cache Miss) — از منبع اصلی (دیتابیس، API، ...) بخوان. </span>|
| <span dir='ltr'>`cache.set(key, data, timeout=300)`</span> |<span dir='rtl'> **«در کش ذخیره کن»** — برای دفعه‌ی بعد. </span>|
| <span dir='ltr'>`return data`</span> |<span dir='rtl'> «داده رو برگردان». </span>|

</div>

### چرا `is not None` و نه فقط <span dir='ltr'>`if cached:`؟</span>

این یه نکته‌ی ظریفه:

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`if cached:`</span> ← اگه `cached` برابر <span dir='ltr'>`0`</span>، <span dir='ltr'>`False`</span>، <span dir='ltr'>`""`</span>، <span dir='ltr'>`[]`</span>، <span dir='ltr'>`{}`</span> باشه، این شرط **False** می‌شه! یعنی داده‌های معتبر (مثل عدد صفر) رد می‌شن.</span> <br>
<span dir='rtl'>• <span dir='ltr'>`if cached is not None:`</span> ← فقط اگه **واقعاً `None`** باشه (یعنی کش خالی) رد می‌شه. **دقیق‌تر.**</span> <br>

</div>

**مثال:**

```python
cache.set("count", 0)
cached = cache.get("count")
# cached = 0

if cached:          # ❌ False (چون 0 هست) — اشتباه!
    return cached

if cached is not None:  # ✅ True (چون 0 هست، نه None) — درست!
    return cached
```

<div align='right' dir='rtl'>

### <span dir='rtl'>Cache-Aside در پروژه ۱۴</span>

</div>

ویو `movie_detail` دقیقاً همین الگو رو پیاده می‌کنه:

```python
def movie_detail(request, movie_id):
    cache_key = _movie_key(movie_id)
    cached = cache.get(cache_key)

    if cached:
        source = "cache"
        movie_data = cached
    else:
        movie = get_object_or_404(Movie, id=movie_id)
        movie_data = {...}
        cache.set(cache_key, movie_data, timeout=MOVIE_CACHE_TTL)
        source = "database"
```

**دقیقاً:** اول کش رو چک می‌کنه ← اگه هست، از کش ← اگه نیست، از DB + کش.

---

## 📖 بخش ۴: Keyspace Notifications (اعلان‌های فضای کلید)

<div align='right' dir='rtl'>

### <span dir='rtl'>Keyspace Notifications چیست؟ (مثال روزمره)</span>

</div>

تصور کن یه **خانه‌ی هوشمند** داری. وقتی کسی از در خارج می‌شه، **دربازکن خودکار** یه پیام به گوشیت می‌فرسته: «سارا از خانه خارج شد».

<div align='right' dir='rtl'>

<span dir='rtl'>**Keyspace Notifications در Redis دقیقاً همینه:** Redis می‌تونه بهت بگه «کلید X منقضی شد» یا «کلید Y پاک شد» یا «کلید Z تغییر کرد».</span>

</div>

### چرا لازم است؟

**بدون <span dir='ltr'>Keyspace Notifications</span>:** باید مدام به Redis نگاه کنی که «آیا کلید X منقضی شده؟» (polling). **هزینه‌بر.**

**با <span dir='ltr'>Keyspace Notifications</span>:** Redis خودش **بهت خبر می‌ده** وقتی کلید منقضی شد. **مثل یه notification.**

### چطور فعال می‌شه؟

<div align='right' dir='rtl'>

<span dir='rtl'>Redis به‌طور پیش‌فرض این قابلیت رو **خاموش** داره (چون اگه روشن باشه، برای هر رویداد یه پیام منتشر می‌کنه — مصرف CPU). باید دستی فعالش کنی:</span>

</div>

```powershell
memurai-cli config set notify-keyspace-events Ex
```

**تشریح `Ex`:**

<div align='center' dir='rtl'>

| حرف | معنی |
|-----|------|
| <span dir='ltr'>`E`</span> |<span dir='rtl'> **Keyevent** — رویدادهای کلید (مثل <span dir='ltr'>`expired`</span>، <span dir='ltr'>`del`</span>، <span dir='ltr'>`set`</span>) </span>|
| <span dir='ltr'>`x`</span> |<span dir='rtl'> **Expired** — فقط رویدادهای انقضا </span>|

</div>

پس `Ex` یعنی «رویدادهای `expired` رو منتشر کن».

### گزینه‌های دیگر `notify-keyspace-events`

<div align='center' dir='rtl'>

| مقدار | چه چیزی رو منتشر می‌کنه |
|-------|--------------------------|
| <span dir='ltr'>`K`</span> |<span dir='rtl'> <span dir='ltr'>Keyspace</span> — رویدادها به اسم کلید </span>|
| <span dir='ltr'>`E`</span> |<span dir='rtl'> <span dir='ltr'>Keyevent</span> — رویدادها به اسم event </span>|
| <span dir='ltr'>`g`</span> |<span dir='rtl'> <span dir='ltr'>Generic</span> — <span dir='ltr'>`del`</span>، <span dir='ltr'>`expire`</span>، <span dir='ltr'>`rename`</span> و ... </span>|
| <span dir='ltr'>`$`</span> |<span dir='rtl'> <span dir='ltr'>String</span> — <span dir='ltr'>`set`</span>، <span dir='ltr'>`incr`</span>، ... </span>|
| <span dir='ltr'>`l`</span> |<span dir='rtl'> <span dir='ltr'>List</span> — <span dir='ltr'>`lpush`</span>، <span dir='ltr'>`rpop`</span>، ... </span>|
| <span dir='ltr'>`s`</span> |<span dir='rtl'> <span dir='ltr'>Set</span> — <span dir='ltr'>`sadd`</span>، <span dir='ltr'>`srem`</span>، ... </span>|
| <span dir='ltr'>`h`</span> |<span dir='rtl'> <span dir='ltr'>Hash</span> — <span dir='ltr'>`hset`</span>، <span dir='ltr'>`hdel`</span>، ... </span>|
| <span dir='ltr'>`z`</span> |<span dir='rtl'> <span dir='ltr'>Sorted Set</span> — <span dir='ltr'>`zadd`</span>، <span dir='ltr'>`zrem`</span>، ... </span>|
| <span dir='ltr'>`x`</span> |<span dir='rtl'> <span dir='ltr'>Expired</span> — <span dir='ltr'>`expired`</span> </span>|
| <span dir='ltr'>`e`</span> |<span dir='rtl'> <span dir='ltr'>Evicted</span> — <span dir='ltr'>`evicted`</span> (وقتی LRU کلید رو حذف می‌کنه) </span>|
| <span dir='ltr'>`A`</span> |<span dir='rtl'> همه‌ی موارد بالا </span>|

</div>

**مثال:** <span dir='ltr'>`KEx`</span> = «<span dir='ltr'>keyspace</span> + <span dir='ltr'>keyevent</span> + <span dir='ltr'>expired</span>». <span dir='ltr'>`AKE`</span> = «همه چیز».

### چطور در پایتون گوش بدیم؟

<div align='right' dir='rtl'>

<span dir='rtl'>Redis از **Pub/Sub** برای این کار استفاده می‌کنه. یعنی یه کانال داره که همه‌ی رویدادها رو منتشر می‌کنه. ما مشترک می‌شیم:</span>

</div>

```python
import redis

r = redis.Redis(host="127.0.0.1", port=6379, db=2)
pubsub = r.pubsub()
pubsub.subscribe("__keyevent@2__:expired")

for message in pubsub.listen():
    if message["type"] == "message":
        key = message["data"].decode("utf-8")
        print(f"Expired: {key}")
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`r = redis.Redis(...)`</span> |<span dir='rtl'> «به Redis وصل شو». <span dir='ltr'>`db=2`</span> یعنی DB 2 (کش). </span>|
| <span dir='ltr'>`pubsub = r.pubsub()`</span> |<span dir='rtl'> **«یه Pub/Sub بساز».** <span dir='ltr'>Pub/Sub</span> = <span dir='ltr'>Publish/Subscribe</span>. یعنی «مشترک یه کانال شو». </span>|
| <span dir='ltr'>`pubsub.subscribe("__keyevent@2__:expired")`</span> |<span dir='rtl'> **«مشترک کانال <span dir='ltr'>`__keyevent@2__:expired`</span>».** این کانال، همه‌ی رویدادهای `expired` توی DB 2 رو منتشر می‌کنه. </span>|
| <span dir='ltr'>`for message in pubsub.listen():`</span> |<span dir='rtl'> **«گوش بده به پیام‌ها».** `listen` یه **generator**ه که هر پیام جدید رو برمی‌گردونه. **blocking** — یعنی تا پیامی نیاد، منتظر می‌مونه. </span>|
| <span dir='ltr'>`if message["type"] == "message":`</span> |<span dir='rtl'> «اگه این یه پیام واقعیه» (نه یه پیام subscribe/confirm). </span>|
| <span dir='ltr'>`key = message["data"].decode("utf-8")`</span> |<span dir='rtl'> «کلیدی که منقضی شد». Redis بایت برمی‌گردونه، <span dir='ltr'>`.decode("utf-8")`</span> به رشته تبدیل می‌کنه. </span>|
| <span dir='ltr'>`print(f"Expired: {key}")`</span> |<span dir='rtl'> «چاپ کن». </span>|

</div>

### الگوی نام‌گذاری کانال

**فرمت کلی:** <span dir='ltr'>`__keyevent@<db>__:<event>`</span>

<div align='center' dir='rtl'>

| کانال | معنی |
|--------|------|
| <span dir='ltr'>`__keyevent@0__:expired`</span> |<span dir='rtl'> رویدادهای expiry توی DB 0 </span>|
| <span dir='ltr'>`__keyevent@2__:expired`</span> |<span dir='rtl'> رویدادهای expiry توی DB 2 </span>|
| <span dir='ltr'>`__keyspace@2__:mykey`</span> |<span dir='rtl'> رویدادهای مربوط به کلید `mykey` توی DB 2 </span>|

</div>

**توجه:** <span dir='ltr'>`@2`</span> یعنی DB 2. اگه کش روی DB 2 هست، باید همین کانال رو subscribe کنی.

---

## 📖 بخش ۵: Memory Management (مدیریت حافظه)

### چرا Memory Management مهمه؟ (مثال روزمره)

تصور کن یه **کوله‌پشتی** داری. برای سفر، لباس‌ها رو توش می‌ذاری. یه جا **پر می‌شه**. حالا سه راه داری:

**راه اول:** کوله رو باز کن، همه‌چیز رو بریز بیرون (flush). **فاجعه.**

**راه دوم:** نذار چیزی جدید بذاری (خطا بده). **بد.**

**راه سوم (LRU):** لباس‌هایی رو که **کمتر استفاده کردی** دربیار، لباس جدید بذار. **هوشمندانه.**

<div align='right' dir='rtl'>

<span dir='rtl'>**Memory Management در Redis هم دقیقاً همینه:** وقتی Redis به سقف حافظه رسید، باید بدونی چه کلیدهایی رو حذف کنی (یا خطا بدی).</span>

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'>`maxmemory` — سقف حافظه</span>

</div>

```powershell
memurai-cli config set maxmemory 100mb
```

**تشریح:** «حداکثر ۱۰۰ مگابایت حافظه استفاده کن». اگه Redis به این سقف برسه، بر اساس `maxmemory-policy` عمل می‌کنه.

**مقادیر رایج:**

<div align='right' dir='rtl'>

<span dir='rtl'>• <span dir='ltr'>`100mb`</span> = ۱۰۰ مگابایت</sapn> <br>
<span dir='rtl'>• <span dir='ltr'>`1gb`</span> = ۱ گیگابایت</sapn> <br>
<span dir='rtl'>• <span dir='ltr'>`2gb`</span> = ۲ گیگابایت</sapn> <br>

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'>`maxmemory-policy` — سیاست حذف</span>

</div>

```powershell
memurai-cli config set maxmemory-policy allkeys-lru
```

**تشریح:** «وقتی حافظه پر شد، **کم‌استفاده‌ترین** کلیدها رو حذف کن».

### ۸ سیاست `maxmemory-policy`

<div align='center' dir='rtl'>

| سیاست | رفتار | کاربرد |
|-------|--------|--------|
| <span dir='ltr'>`noeviction`</span> |<span dir='rtl'> خطا بده، چیزی حذف نکن </span>|<span dir='rtl'> DB (داده از دست نره) </span>|
| <span dir='ltr'>`allkeys-lru`</span> |<span dir='rtl'> از همه‌ی کلیدها، کم‌استفاده‌ترین‌ها رو حذف کن </span>|<span dir='rtl'> **کش (این پروژه)** </span>|
| <span dir='ltr'>`allkeys-lfu`</span> |<span dir='rtl'> از همه‌ی کلیدها، کم‌تکرارترین‌ها رو حذف کن </span>|<span dir='rtl'> کش با الگوی تکرار نایکنواخت </span>|
| <span dir='ltr'>`allkeys-random`</span> |<span dir='rtl'> از همه‌ی کلیدها، تصادفی حذف کن </span>|<span dir='rtl'> کش (ساده) </span>|
| <span dir='ltr'>`volatile-lru`</span> |<span dir='rtl'> از کلیدهای **دارای TTL**، <span dir='ltr'>LRU</span> حذف کن </span>|<span dir='rtl'> میکس کش و DB </span>|
| <span dir='ltr'>`volatile-lfu`</span> |<span dir='rtl'> از کلیدهای **دارای TTL**، <span dir='ltr'>LFU</span> حذف کن </span>|<span dir='rtl'> میکس </span>|
| <span dir='ltr'>`volatile-random`</span> |<span dir='rtl'> از کلیدهای **دارای TTL**، تصادفی حذف کن </span>|<span dir='rtl'> میکس </span>|
| <span dir='ltr'>`volatile-ttl`</span> |<span dir='rtl'> از کلیدهای **دارای TTL**، نزدیک‌ترین به انقضا رو حذف کن </span>|<span dir='rtl'> کش با TTL کوتاه </span>|

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'>LRU چیست؟</span>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'><span dir='ltr'>**LRU**</span> = <span dir='ltr'>**Least Recently Used**</span> = «کم‌استفاده‌ترین اخیراً».</span>

</div>

**ایده:** هر بار که یه کلید خونده می‌شه، یه timestamp بهش می‌چسبه. وقتی حافظه پر شد، کلیدی که **قدیمی‌ترین timestamp** رو داره (یعنی مدت‌هاست کسی نخونده) حذف می‌شه.

**مثال:** یه کوله‌پشتی که اگه پر شد، لباسی رو درمی‌آری که **مدت‌هاست نپوشیدی**. **عاقلانه.**

### چرا برای کش `allkeys-lru` خوبه؟

<div align='right' dir='rtl'>

<span dir='rtl'>• ✅ حافظه خودکار مدیریت می‌شه (نیازی به `flush` دستی نیست).</span> <br>
<span dir='rtl'>• ✅ داده‌ی پرکاربرد می‌مونه، داده‌ی کم‌کاربرد حذف می‌شه.</span> <br>
<span dir='rtl'>• ✅ برای کش، **داده همیشه قابل بازسازی** است (از DB دوباره می‌خونیم).</span> <br>
<span dir='rtl'>• ❌ **برای DB مناسب نیست** — چون داده از دست می‌ره.</span> <br>

</div>

<div align='right' dir='rtl'>

### <span dir='rtl'>`maxmemory-policy noeviction` برای DB</span>

</div>

اگه Redis رو به‌عنوان **DB** استفاده می‌کنی (مثلاً صف Celery یا Session)، **هرگز** `allkeys-lru` نذار. چون ممکنه کلیدهای صف رو حذف کنه و تسک‌ها گم بشن.

**برای <span dir='ltr'>DB</span>:** `noeviction` (خطا بده — بهتر از گم شدن داده).

**برای کش:** `allkeys-lru` (داده قابل بازسازی).

---

## 🧪 بخش ۶: تشریح خط‌به‌خط کدهای پروژه ۱۴

قبل از شروع:

> **این بخش، قلب درس است.** هر خط از هر ۱۴ فایل رو کامل و ساده توضیح می‌دم. هیچ خطی جا نمی‌مونه.

---

### 🔹 فایل `requirements.txt` — لیست پکیج‌ها

```text
Django==5.0.6
django-redis==5.4.0
redis>=6.1.0
packaging==24.2
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`Django==5.0.6`</span> |<span dir='rtl'> «جنگو، دقیقاً نسخه ۵.۰.۶». دو مساوی یعنی «این نسخه و نه نسخه‌ی دیگر». </span>|
| <span dir='ltr'>`django-redis==5.4.0`</span> |<span dir='rtl'> «پکیج `django-redis`، دقیقاً ۵.۴.۰». این پکیج رسمی جنگو برای Redis Cache است. </span>|
| <span dir='ltr'>`redis>=6.1.0`</span> |<span dir='rtl'> «کلاینت Redis برای پایتون، حداقل ۶.۱.۰». `django-redis` بهش نیاز داره. </span>|
| <span dir='ltr'>`packaging==24.2`</span> |<span dir='rtl'> «پکیج کمکی برای مقایسه نسخه‌ها». </span>|

</div>

**نکته:** هیچ پکیج جدیدی نسبت به درس ۱۳ اضافه نشد. همین چهار پکیج کافیه.

**تکرار عمدی از درس‌های ۳ تا ۱۳:** این فایل مثل **لیست خرید** است. `pip install -r requirements.txt` این لیست را می‌خواند و همه را نصب می‌کند.

---

### 🔹 فایل `config/settings.py` — تنظیمات کش

**تغییر ۱:** <span dir='ltr'>`"cinema",`</span> را به `INSTALLED_APPS` اضافه کن.

```python
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "cinema",   # ← اضافه کن
]
```

**تشریح:** «ای جنگو، یک اپ جدید به اسم `cinema` داریم. راهش بنداز». بدون این خط، جنگو اپ را نمی‌شناسد.

**تکرار عمدی از درس‌های ۳ تا ۱۳.**

**تغییر ۲:** در انتهای فایل:

```python
# ===== Django Cache Framework =====
CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": "redis://127.0.0.1:6379/2",
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
        },
        "KEY_PREFIX": "cinema",
        "TIMEOUT": 300,
    },
}
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`CACHES = {`</span> |<span dir='rtl'> «دیکشنری کش‌ها را باز کن». جنگو دقیقاً دنبال دیکشنری با این اسم می‌گردد. </span>|
| <span dir='ltr'>`"default": {`</span> |<span dir='rtl'> **«بک‌اند پیش‌فرض».** هر وقت <span dir='ltr'>`cache.set()`</span> یا <span dir='ltr'>`cache.get()`</span> بزنی، از این استفاده می‌شود. </span>|
| <span dir='ltr'>`"BACKEND": "django_redis.cache.RedisCache"`</span> |<span dir='rtl'> «نوع: Redis Cache از پکیج `django-redis`». </span>|
| <span dir='ltr'>`"LOCATION": "redis://127.0.0.1:6379/2"`</span> |<span dir='rtl'> **«آدرس: Redis روی همین کامپیوتر، DB 2».** <span dir='ltr'>`redis://`</span> پروتکل، <span dir='ltr'>`127.0.0.1`</span> <span dir='ltr'>localhost</span>، <span dir='ltr'>`6379`</span> پورت، <span dir='ltr'>`/2`</span> دیتابیس شماره ۲. </span>|
| <span dir='ltr'>`"OPTIONS": {`</span> |<span dir='rtl'> «تنظیمات اضافی». </span>|
| <span dir='ltr'>`"CLIENT_CLASS": "django_redis.client.DefaultClient"`</span> |<span dir='rtl'> «کلاینت پیش‌فرض `django-redis`». </span>|
| <span dir='ltr'>`},`</span> |<span dir='rtl'> پایان OPTIONS. </span>|
| <span dir='ltr'>`"KEY_PREFIX": "cinema"`</span> |<span dir='rtl'> **«پیشوند کلیدها: `cinema`».** همه‌ی کلیدها با <span dir='ltr'>`cinema:`</span> شروع می‌شوند. جلوگیری از تداخل با اپ‌های دیگر. </span>|
| <span dir='ltr'>`"TIMEOUT": 300`</span> |<span dir='rtl'> «TTL پیش‌فرض: ۳۰۰ ثانیه (۵ دقیقه)». </span>|
| <span dir='ltr'>`}`</span> |<span dir='rtl'> پایان <span dir='ltr'>`"default"`</span>. </span>|
| <span dir='ltr'>`}`</span> |<span dir='rtl'> پایان `CACHES`. </span>|

</div>

**تکرار عمدی از درس‌های ۳ و ۱۳:** <span dir='ltr'>Redis</span> 16 دیتابیس دارد. DB 0 صف، DB 1 نتیجه، DB 2 کش. همین.

---

### 🔹 فایل `config/urls.py`

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("cinema/", include("cinema.urls")),
]
```

**تشریح:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from django.contrib import admin`</span> |<span dir='rtl'> «پنل مدیریت». </span>|
| <span dir='ltr'>`from django.urls import path, include`</span> |<span dir='rtl'> «`path` برای مسیر، `include` برای وارد کردن URLهای اپ دیگر». </span>|
| <span dir='ltr'>`path("admin/", admin.site.urls)`</span> |<span dir='rtl'> «<span dir='ltr'>`/admin/`</span> ← پنل». </span>|
| <span dir='ltr'>`path("cinema/", include("cinema.urls"))`</span> |<span dir='rtl'> «<span dir='ltr'>`/cinema/`</span> ← برو توی `cinema/urls.py`». </span>|

</div>

**تکرار عمدی از درس‌های ۳ تا ۱۳.**

---

### 🔹 فایل `cinema/apps.py` — فعال‌سازی Listener

```python
from django.apps import AppConfig


class CinemaConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "cinema"

    def ready(self):
        from . import listeners
        listeners.start_in_thread()
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from django.apps import AppConfig`</span> |<span dir='rtl'> «کلاس پایه‌ی تنظیمات اپ». </span>|
| <span dir='ltr'>`class CinemaConfig(AppConfig):`</span> |<span dir='rtl'> «کلاس تنظیمات اپ `cinema`». <span dir='ltr'>`(AppConfig)`</span> یعنی «از AppConfig ارث می‌برد». </span>|
| <span dir='ltr'>`default_auto_field = "django.db.models.BigAutoField"`</span> |<span dir='rtl'> «نوع پیش‌فرض کلید اصلی: عدد بزرگ خودکار». </span>|
| <span dir='ltr'>`name = "cinema"`</span> |<span dir='rtl'> «اسم اپ». باید با اسم پوشه یکی باشد. </span>|
| <span dir='ltr'>`def ready(self):`</span> |<span dir='rtl'> **«متدی که جنگو یک بار، بعد از بالا آمدن کامل، صدا می‌زند».** </span>|
| <span dir='ltr'>`from . import listeners`</span> |<span dir='rtl'> «فایل `listeners.py` را import کن». </span>|
| <span dir='ltr'>`listeners.start_in_thread()`</span> |<span dir='rtl'> **«تابع `start_in_thread` را صدا بزن».** این تابع listener را در یک thread جداگانه اجرا می‌کند. </span>|

</div>

**چرا <span dir='ltr'>`ready()`</span> و نه `views.py`؟** چون listener باید **یک بار در شروع برنامه** راه بیفتد، نه هر بار که ویو صدا زده می‌شه. <span dir='ltr'>`ready()`</span> دقیقاً یک بار اجرا می‌شود.

**تکرار عمدی از درس‌های ۹ و ۱۴:** <span dir='ltr'>`ready()`</span> در درس ۹ برای ثبت signal handler استفاده شد. اینجا برای راه‌اندازی listener.

---

### 🔹 فایل `cinema/models.py` — جداول دیتابیس

```python
from django.db import models


class Movie(models.Model):
    title = models.CharField(max_length=200)
    genre = models.CharField(max_length=100)
    duration_minutes = models.IntegerField()
    description = models.TextField()

    def __str__(self):
        return self.title


class Show(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="shows")
    show_time = models.DateTimeField()
    total_seats = models.IntegerField()
    available_seats = models.IntegerField()

    def __str__(self):
        return f"{self.movie.title} @ {self.show_time}"
```

**تشریح خط به خط:**

**قسمت `Movie`:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from django.db import models`</span> |<span dir='rtl'> «ابزار ساخت جدول». </span>|
| <span dir='ltr'>`class Movie(models.Model):`</span> |<span dir='rtl'> «جدول `Movie` (فیلم)». </span>|
| <span dir='ltr'>`title = models.CharField(max_length=200)`</span> |<span dir='rtl'> «ستون عنوان: متن، حداکثر ۲۰۰ کاراکتر». </span>|
| <span dir='ltr'>`genre = models.CharField(max_length=100)`</span> |<span dir='rtl'> «ستون ژانر: متن، حداکثر ۱۰۰». </span>|
| <span dir='ltr'>`duration_minutes = models.IntegerField()`</span> |<span dir='rtl'> «ستون مدت زمان: عدد صحیح (دقیقه)». </span>|
| <span dir='ltr'>`description = models.TextField()`</span> |<span dir='rtl'> «ستون توضیحات: `TextField` برای متن بلند». </span>|
| <span dir='ltr'>`def __str__(self):`</span> |<span dir='rtl'> «متد نمایش ردیف». </span>|
| <span dir='ltr'>`return self.title`</span> |<span dir='rtl'> «فقط عنوان را نشان بده». </span>|

</div>

**قسمت `Show`:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`class Show(models.Model):`</span> |<span dir='rtl'> «جدول `Show` (نمایش)». </span>|
| <span dir='ltr'>`movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="shows")`</span> |<span dir='rtl'> **«کلید خارجی به `Movie`».** <span dir='ltr'>`on_delete=CASCADE`</span> = «اگر فیلم حذف شد، نمایش‌هایش هم حذف شوند». <span dir='ltr'>`related_name="shows"`</span> = «از سمت فیلم، <span dir='ltr'>`movie.shows.all()`</span> کار کند». </span>|
| <span dir='ltr'>`show_time = models.DateTimeField()`</span> |<span dir='rtl'> «ستون زمان نمایش: تاریخ و ساعت». </span>|
| <span dir='ltr'>`total_seats = models.IntegerField()`</span> |<span dir='rtl'> «ستون تعداد کل صندلی‌ها». </span>|
| <span dir='ltr'>`available_seats = models.IntegerField()`</span> |<span dir='rtl'> «ستون تعداد صندلی‌های موجود». </span>|
| <span dir='ltr'>`def __str__(self):`</span> |<span dir='rtl'> «متد نمایش». </span>|
| <span dir='ltr'>`return f"{self.movie.title} @ {self.show_time}"`</span> |<span dir='rtl'> «نمایش مثل <span dir='ltr'>`Inception @ 2025-12-07 18:00`</span>». </span>|

</div>

**تکرار عمدی از درس‌های ۵، ۶، ۹ تا ۱۳:** <span dir='ltr'>`CharField`</span>، <span dir='ltr'>`TextField`</span>، <span dir='ltr'>`IntegerField`</span>، <span dir='ltr'>`DateTimeField`</span>، <span dir='ltr'>`ForeignKey`</span>، <span dir='ltr'>`__str__`</span> — همه توضیح داده شدند.

---

### 🔹 فایل `cinema/views.py` — قلب درس

```python
from django.core.cache import cache
from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.cache import cache_page

from .models import Movie, Show
```

**تشریح importها:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from django.core.cache import cache`</span> |<span dir='rtl'> **«شیء سراسری `cache`».** به بک‌اند <span dir='ltr'>`"default"`</span> وصل است. </span>|
| <span dir='ltr'>`from django.shortcuts import render, get_object_or_404, redirect`</span> |<span dir='rtl'> «`render` نمایش قالب، <span dir='ltr'>`get_object_or_404`</span> گرفتن شیء یا 404، `redirect` انتقال». </span>|
| <span dir='ltr'>`from django.views.decorators.cache import cache_page`</span> |<span dir='rtl'> **«دکوراتور <span dir='ltr'>`@cache_page`</span>».** </span>|
| <span dir='ltr'>`from .models import Movie, Show`</span> |<span dir='rtl'> «دو مدل». </span>|

</div>

**ثابت‌ها:**

```python
MOVIE_CACHE_TTL = 300
LIST_CACHE_TTL = 60
SEAT_CACHE_TTL = 30
```

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`MOVIE_CACHE_TTL = 300`</span> |<span dir='rtl'> «TTL جزئیات فیلم: ۳۰۰ ثانیه (۵ دقیقه)». </span>|
| <span dir='ltr'>`LIST_CACHE_TTL = 60`</span> |<span dir='rtl'> «TTL لیست فیلم‌ها: ۶۰ ثانیه (۱ دقیقه)». </span>|
| <span dir='ltr'>`SEAT_CACHE_TTL = 30`</span> |<span dir='rtl'> **«TTL صندلی‌ها: ۳۰ ثانیه».** کوتاه، چون موجودی سریع عوض می‌شه. </span>|

</div>

**توابع کمکی کلید:**

```python
def _movie_key(movie_id):
    return f"movie:detail:{movie_id}"


def _seat_key(show_id):
    return f"show:seats:{show_id}"
```

**تشریح:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`def _movie_key(movie_id):`</span> |<span dir='rtl'> «تابع ساخت کلید کش برای فیلم». `_` یعنی «داخلی». </span>|
| <span dir='ltr'>`return f"movie:detail:{movie_id}"`</span> |<span dir='rtl'> **«کلید مثل <span dir='ltr'>`movie:detail:1`</span>».** الگو: `موضوع:نوع:شناسه`. </span>|
| <span dir='ltr'>`def _seat_key(show_id):`</span> |<span dir='rtl'> «تابع ساخت کلید کش برای صندلی‌ها». </span>|
| <span dir='ltr'>`return f"show:seats:{show_id}"`</span> |<span dir='rtl'> «کلید مثل <span dir='ltr'>`show:seats:1`</span>». </span>|

</div>

**نکته:** کلید نهایی در Redis <span dir='ltr'>`cinema:1:movie:detail:1`</span> است (<span dir='ltr'>`cinema`</span> از <span dir='ltr'>`KEY_PREFIX`</span>، <span dir='ltr'>`1`</span> نسخه، بقیه <span dir='ltr'>`user_key`</span>).

**ویو `movie_list` — با <span dir='ltr'>`@cache_page`</span>:**

```python
@cache_page(LIST_CACHE_TTL)
def movie_list(request):
    movies = Movie.objects.all()
    return render(request, "cinema/movie_list.html", {"movies": movies})
```

**تشریح:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`@cache_page(LIST_CACHE_TTL)`</span> |<span dir='rtl'> **«کل HTML این ویو را ۶۰ ثانیه کش کن».** </span>|
| <span dir='ltr'>`def movie_list(request):`</span> |<span dir='rtl'> «ویو لیست فیلم‌ها». `request` شیء درخواست HTTP. </span>|
| <span dir='ltr'>`movies = Movie.objects.all()`</span> |<span dir='rtl'> «همه‌ی فیلم‌ها را از دیتابیس بگیر». </span>|
| <span dir='ltr'>`return render(...)`</span> |<span dir='rtl'> «قالب `movie_list.html` را با لیست فیلم‌ها رندر کن». </span>|

</div>

**ویو `movie_detail` — با Cache-Aside:**

```python
def movie_detail(request, movie_id):
    cache_key = _movie_key(movie_id)
    cached = cache.get(cache_key)

    if cached:
        source = "cache"
        movie_data = cached
    else:
        movie = get_object_or_404(Movie, id=movie_id)
        movie_data = {
            "id": movie.id,
            "title": movie.title,
            "genre": movie.genre,
            "duration_minutes": movie.duration_minutes,
            "description": movie.description,
        }
        cache.set(cache_key, movie_data, timeout=MOVIE_CACHE_TTL)
        source = "database"

    return render(request, "cinema/movie_detail.html", {
        "movie": movie_data,
        "source": source,
        "ttl": MOVIE_CACHE_TTL,
    })
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`def movie_detail(request, movie_id):`</span> |<span dir='rtl'> «ویو جزئیات فیلم». `movie_id` از URL می‌آید. </span>|
| <span dir='ltr'>`cache_key = _movie_key(movie_id)`</span> |<span dir='rtl'> «کلید کش را بساز». </span>|
| <span dir='ltr'>`cached = cache.get(cache_key)`</span> |<span dir='rtl'> **«از کش بخوان».** اگه نبود، `None`. </span>|
| <span dir='ltr'>`if cached:`</span> |<span dir='rtl'> **«اگه کش خالی نبود»** (Cache Hit). </span>|
| <span dir='ltr'>`source = "cache"`</span> |<span dir='rtl'> «علامت: از کش». برای نمایش در UI. </span>|
| <span dir='ltr'>`movie_data = cached`</span> |<span dir='rtl'> «مستقیم از کش». </span>|
| <span dir='ltr'>`else:`</span> |<span dir='rtl'> **«اگه کش خالی بود»** (Cache Miss). </span>|
| <span dir='ltr'>`movie = get_object_or_404(Movie, id=movie_id)`</span> |<span dir='rtl'> «فیلم را از DB بگیر، اگه نبود 404». </span>|
| <span dir='ltr'>`movie_data = {...}`</span> |<span dir='rtl'> «داده را به شکل دیکشنری دربیار». **چرا دیکشنری و نه شیء `Movie`؟** چون Django objects را نمی‌شه مستقیم کش کرد. </span>|
| <span dir='ltr'>`cache.set(cache_key, movie_data, timeout=MOVIE_CACHE_TTL)`</span> |<span dir='rtl'> **«در کش ذخیره کن».** </span>|
| <span dir='ltr'>`source = "database"`</span> |<span dir='rtl'> «علامت: از DB». </span>|
| <span dir='ltr'>`return render(...)`</span> |<span dir='rtl'> «قالب را با داده رندر کن». </span>|

</div>

**ویو `movie_edit` — با Invalidation:**

```python
def movie_edit(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)

    if request.method == "POST":
        movie.title = request.POST.get("title", movie.title)
        movie.genre = request.POST.get("genre", movie.genre)
        movie.description = request.POST.get("description", movie.description)
        movie.save()

        cache.delete(_movie_key(movie.id))

        return redirect("movie_detail", movie_id=movie.id)

    return render(request, "cinema/movie_edit.html", {"movie": movie})
```

**تشریح:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`def movie_edit(request, movie_id):`</span> |<span dir='rtl'> «ویو ویرایش». </span>|
| <span dir='ltr'>`movie = get_object_or_404(Movie, id=movie_id)`</span> |<span dir='rtl'> «فیلم را بگیر». </span>|
| <span dir='ltr'>`if request.method == "POST":`</span> |<span dir='rtl'> «اگه فرم ارسال شد». </span>|
| <span dir='ltr'>`movie.title = request.POST.get("title", movie.title)`</span> |<span dir='rtl'> «عنوان جدید، اگه نبود قبلی». </span>|
| <span dir='ltr'>`movie.genre = ...`</span> |<span dir='rtl'> «ژانر جدید». </span>|
| <span dir='ltr'>`movie.description = ...`</span> |<span dir='rtl'> «توضیحات جدید». </span>|
| <span dir='ltr'>`movie.save()`</span> |<span dir='rtl'> «ذخیره در DB». </span>|
| <span dir='ltr'>**`cache.delete(_movie_key(movie.id))`**</span> |<span dir='rtl'> **«کش این فیلم را پاک کن».** این همون **Invalidation** است. </span>|
| <span dir='ltr'>`return redirect("movie_detail", movie_id=movie.id)`</span> |<span dir='rtl'> «برو به صفحه‌ی جزئیات». </span>|
| <span dir='ltr'>`return render(...)`</span> |<span dir='rtl'> «اگه GET بود، فرم را نمایش بده». </span>|

</div>

**ویو <span dir='ltr'>`show_detail`</span> — TTL کوتاه:**

```python
def show_detail(request, show_id):
    cache_key = _seat_key(show_id)
    cached = cache.get(cache_key)

    if cached:
        source = "cache"
        show_data = cached
    else:
        show = get_object_or_404(Show, id=show_id)
        show_data = {
            "id": show.id,
            "movie_title": show.movie.title,
            "show_time": show.show_time.isoformat(),
            "total_seats": show.total_seats,
            "available_seats": show.available_seats,
        }
        cache.set(cache_key, show_data, timeout=SEAT_CACHE_TTL)
        source = "database"

    return render(request, "cinema/show_detail.html", {
        "show": show_data,
        "source": source,
        "ttl": SEAT_CACHE_TTL,
    })
```

**تشریح:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`def show_detail(request, show_id):`</span> |<span dir='rtl'> «ویو جزئیات نمایش». </span>|
| <span dir='ltr'>`cache_key = _seat_key(show_id)`</span> |<span dir='rtl'> «کلید کش صندلی». </span>|
| <span dir='ltr'>`cached = cache.get(cache_key)`</span> |<span dir='rtl'> «از کش بخوان». </span>|
| <span dir='ltr'>`if cached:`</span> |<span dir='rtl'> «اگه بود» (Cache Hit). </span>|
| <span dir='ltr'>`show_data = cached`</span> |<span dir='rtl'> «از کش». </span>|
| <span dir='ltr'>`else:`</span> |<span dir='rtl'> «اگه نبود» (Cache Miss). </span>|
| <span dir='ltr'>`show = get_object_or_404(Show, id=show_id)`</span> |<span dir='rtl'> «نمایش را از DB بگیر». </span>|
| <span dir='ltr'>`show_data = {...}`</span> |<span dir='rtl'> «داده را دیکشنری کن». </span>|
| <span dir='ltr'>`"movie_title": show.movie.title`</span> |<span dir='rtl'> «اسم فیلم مربوطه» (از طریق `ForeignKey`). </span>|
| <span dir='ltr'>`"show_time": show.show_time.isoformat()`</span> |<span dir='rtl'> **«زمان نمایش به شکل رشته ISO».** برای ذخیره در کش، رشته لازم است. </span>|
| <span dir='ltr'>`cache.set(cache_key, show_data, timeout=SEAT_CACHE_TTL)`</span> |<span dir='rtl'> **«در کش ذخیره کن با <span dir='ltr'>TTL</span> ۳۰ ثانیه».** </span>|
| <span dir='ltr'>`return render(...)`</span> |<span dir='rtl'> «قالب را رندر کن». </span>|

</div>

**ویو `cache_stats`:**

```python
def cache_stats(request):
    import redis

    stats = {}
    try:
        r = redis.Redis(host="127.0.0.1", port=6379, db=2, decode_responses=True)

        info = r.info("memory")
        config = r.config_get("maxmemory*")

        stats["memory"] = {
            "used_memory_human": info.get("used_memory_human"),
            "maxmemory_human": info.get("maxmemory_human"),
            "policy": config.get("maxmemory-policy"),
        }

        stats["movie_keys"] = r.keys("cinema:1:movie:*")
        stats["seat_keys"] = r.keys("cinema:1:show:*")
    except Exception as e:
        stats["error"] = str(e)

    return render(request, "cinema/cache_stats.html", {"stats": stats})
```

**تشریح:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`def cache_stats(request):`</span> |<span dir='rtl'> «ویو آمار کش». </span>|
| <span dir='ltr'>`import redis`</span> |<span dir='rtl'> «`redis` خام را برای بررسی مستقیم import کن». (توجه: داخل تابع، نه بالای فایل — چون فقط اینجا لازمه.) </span>|
| <span dir='ltr'>`stats = {}`</span> |<span dir='rtl'> «دیکشنری خالی». </span>|
| <span dir='ltr'>`try:`</span> |<span dir='rtl'> «سعی کن». </span>|
| <span dir='ltr'>`r = redis.Redis(...)`</span> |<span dir='rtl'> «اتصال مستقیم به <span dir='ltr'>Redis</span> DB 2». </span>|
| <span dir='ltr'>`info = r.info("memory")`</span> |<span dir='rtl'> **«اطلاعات حافظه».** یه دیکشنری برمی‌گردونه با <span dir='ltr'>`used_memory`</span>، <span dir='ltr'>`maxmemory`</span>، <span dir='ltr'>`maxmemory_policy`</span> و ... . </span>|
| <span dir='ltr'>`config = r.config_get("maxmemory*")`</span> |<span dir='rtl'> **«تنظیمات <span dir='ltr'>`maxmemory*`</span>».** `*` یعنی wildcard. </span>|
| <span dir='ltr'>`stats["memory"] = {...}`</span> |<span dir='rtl'> «اطلاعات حافظه را ذخیره کن». </span>|
| <span dir='ltr'>`"used_memory_human": info.get("used_memory_human")`</span> |<span dir='rtl'> «حافظه‌ی مصرف‌شده، خوانا (مثل <span dir='ltr'>`810.84K`</span>)». </span>|
| <span dir='ltr'>`"maxmemory_human": info.get("maxmemory_human")`</span> |<span dir='rtl'> «سقف حافظه، خوانا (مثل <span dir='ltr'>`100.00M`</span>)». </span>|
| <span dir='ltr'>`"policy": config.get("maxmemory-policy")`</span> |<span dir='rtl'> «سیاست حذف (مثل `allkeys-lru`)». </span>|
| <span dir='ltr'>`stats["movie_keys"] = r.keys("cinema:1:movie:*")`</span> |<span dir='rtl'> **«کلیدهای فیلم».** <span dir='ltr'>`keys(pattern)`</span> همه‌ی کلیدهای مطابق الگو را برمی‌گردونه. </span>|
| <span dir='ltr'>`stats["seat_keys"] = r.keys("cinema:1:show:*")`</span> |<span dir='rtl'> «کلیدهای صندلی». </span>|
| <span dir='ltr'>`except Exception as e:`</span> |<span dir='rtl'> «اگه خطا داد (مثلاً Redis خاموش)». </span>|
| <span dir='ltr'>`stats["error"] = str(e)`</span> |<span dir='rtl'> «خطا را ذخیره کن». </span>|
| <span dir='ltr'>`return render(...)`</span> |<span dir='rtl'> «قالب را رندر کن». </span>|

</div>

**تکرار عمدی:** <span dir='ltr'>`try/except`</span>، <span dir='ltr'>`dict`</span>، <span dir='ltr'>`return`</span>، <span dir='ltr'>`render`</span> — همه در درس‌های قبل توضیح داده شدند.

---

### 🔹 فایل `cinema/urls.py`

```python
from django.urls import path
from . import views

urlpatterns = [
    path("", views.movie_list, name="movie_list"),
    path("movies/<int:movie_id>/", views.movie_detail, name="movie_detail"),
    path("movies/<int:movie_id>/edit/", views.movie_edit, name="movie_edit"),
    path("shows/<int:show_id>/", views.show_detail, name="show_detail"),
    path("cache/stats/", views.cache_stats, name="cache_stats"),
]
```

**تشریح:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from django.urls import path`</span> |<span dir='rtl'> «تابع `path`». </span>|
| <span dir='ltr'>`from . import views`</span> |<span dir='rtl'> «views». </span>|
| <span dir='ltr'>`path("", views.movie_list, name="movie_list")`</span> |<span dir='rtl'> «<span dir='ltr'>`/cinema/`</span> ← لیست فیلم‌ها». </span>|
| <span dir='ltr'>`path("movies/<int:movie_id>/", views.movie_detail, name="movie_detail")`</span> |<span dir='rtl'> «<span dir='ltr'>`/cinema/movies/<id>/`</span> ← جزئیات». <span dir='ltr'>`<int:movie_id>`</span> یعنی عدد صحیح. </span>|
| <span dir='ltr'>`path("movies/<int:movie_id>/edit/", views.movie_edit, name="movie_edit")`</span> |<span dir='rtl'> «<span dir='ltr'>`/cinema/movies/<id>/edit/`</span> ← ویرایش». </span>|
| <span dir='ltr'>`path("shows/<int:show_id>/", views.show_detail, name="show_detail")`</span> |<span dir='rtl'> «<span dir='ltr'>`/cinema/shows/<id>/`</span> ← نمایش صندلی‌ها». </span>|
| <span dir='ltr'>`path("cache/stats/", views.cache_stats, name="cache_stats")`</span> |<span dir='rtl'> «<span dir='ltr'>`/cinema/cache/stats/`</span> ← آمار کش». </span>|

</div>

**تکرار عمدی از درس‌های ۳ تا ۱۳.**

---

### 🔹 فایل `cinema/listeners.py` — گوش دادن به Keyspace Notifications

```python
import threading

import redis
from django.conf import settings


def start_expiry_listener():
    r = redis.Redis.from_url(settings.CACHES["default"]["LOCATION"])
    pubsub = r.pubsub()
    pubsub.subscribe("__keyevent@2__:expired")

    print("[LISTENER] Started. Listening for expired keys in DB 2...")

    for message in pubsub.listen():
        if message["type"] != "message":
            continue
        key = message["data"].decode("utf-8")
        if key.startswith("cinema:"):
            print(f"[LISTENER] Cache key expired: {key}")


def start_in_thread():
    t = threading.Thread(target=start_expiry_listener, daemon=True)
    t.start()
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`import threading`</span> |<span dir='rtl'> «ابزار thread برای اجرای موازی». </span>|
| <span dir='ltr'>`import redis`</span> |<span dir='rtl'> «کلاینت Redis». </span>|
| <span dir='ltr'>`from django.conf import settings`</span> |<span dir='rtl'> «دسترسی به `settings.py`». برای خوندن `LOCATION`. </span>|
| <span dir='ltr'>`def start_expiry_listener():`</span> |<span dir='rtl'> **«تابع اصلی listener».** </span>|
| <span dir='ltr'>`r = redis.Redis.from_url(settings.CACHES["default"]["LOCATION"])`</span> |<span dir='rtl'> **«اتصال به Redis از روی URL».** <span dir='ltr'>`settings.CACHES["default"]["LOCATION"]`</span> برابر <span dir='ltr'>`"redis://127.0.0.1:6379/2"`</span> است. `from_url` این رشته را به پارامترهای اتصال تبدیل می‌کند. </span>|
| <span dir='ltr'>`pubsub = r.pubsub()`</span> |<span dir='rtl'> **«یه Pub/Sub بساز».** </span>|
| <span dir='ltr'>`pubsub.subscribe("__keyevent@2__:expired")`</span> |<span dir='rtl'> **«مشترک کانال <span dir='ltr'>`__keyevent@2__:expired`</span>».** <span dir='ltr'>`@2`</span> = DB 2، <span dir='ltr'>`expired`</span> = رویداد انقضا. </span>|
| <span dir='ltr'>`print("[LISTENER] Started...")`</span> |<span dir='rtl'> «پیام شروع». </span>|
| <span dir='ltr'>`for message in pubsub.listen():`</span> |<span dir='rtl'> **«گوش بده به پیام‌ها».** `listen` یه generator بی‌پایانه. blocking — تا پیام نیاد منتظر می‌مونه. </span>|
| <span dir='ltr'>`if message["type"] != "message":`</span> |<span dir='rtl'> «اگه این پیام subscribe/confirm بود، رد کن». فقط <span dir='ltr'>`type == "message"`</span> یعنی پیام واقعی. </span>|
| <span dir='ltr'>`continue`</span> |<span dir='rtl'> «برو پیام بعدی». </span>|
| <span dir='ltr'>`key = message["data"].decode("utf-8")`</span> |<span dir='rtl'> **«کلید را از بایت به رشته تبدیل کن».** Redis بایت برمی‌گردونه. </span>|
| <span dir='ltr'>`if key.startswith("cinema:"):`</span> |<span dir='rtl'> **«فقط کلیدهای <span dir='ltr'>`cinema:`</span>».** کلیدهای اپ‌های دیگه رو نادیده بگیر. </span>|
| <span dir='ltr'>`print(f"[LISTENER] Cache key expired: {key}")`</span> |<span dir='rtl'> «چاپ کن». </span>|
| <span dir='ltr'>`def start_in_thread():`</span> |<span dir='rtl'> «تابع کمکی برای اجرای listener در thread جداگانه». </span>|
| <span dir='ltr'>`t = threading.Thread(target=start_expiry_listener, daemon=True)`</span> |<span dir='rtl'> **«یه thread بساز».** `target` = تابعی که اجرا می‌شه. <span dir='ltr'>`daemon=True`</span> = «اگه برنامه‌ی اصلی بسته شد، این thread هم بمیره» (وگرنه برنامه بسته نمی‌شه). |
| <span dir='ltr'>`t.start()`</span> |<span dir='rtl'> «شروع کن». </span>|

</div>

**چرا `threading`؟** چون <span dir='ltr'>`pubsub.listen()`</span> **blocking** است. اگه در thread اصلی اجرا بشه، Django بالا نمیاد. با `threading`، در پس‌زمینه اجرا می‌شه و Django آزاد است.

**چرا `daemon=True`؟** بدون این، وقتی Django رو می‌بندی، این thread زنده می‌مونه و برنامه بسته نمی‌شه.

---

### 🔹 فایل `cinema/management/commands/seed_movies.py` — پر کردن دیتابیس

```python
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from cinema.models import Movie, Show


class Command(BaseCommand):
    help = "Seed 5 movies with 3 shows each"

    def handle(self, *args, **options):
        if Movie.objects.count() > 0:
            self.stdout.write(self.style.WARNING("Already seeded. Skipping."))
            return

        movies_data = [
            ("Inception", "Sci-Fi", 148, "A thief who steals corporate secrets through dream-sharing."),
            ("Interstellar", "Sci-Fi", 169, "A team travels through a wormhole in search of a new home."),
            ("The Dark Knight", "Action", 152, "Batman faces the Joker in Gotham City."),
            ("Pulp Fiction", "Crime", 154, "The lives of two mob hitmen intertwine."),
            ("Forrest Gump", "Drama", 142, "The story of a man with a low IQ who achieves great things."),
        ]

        base_time = timezone.now() + timedelta(days=1)

        for i, (title, genre, duration, desc) in enumerate(movies_data, start=1):
            movie = Movie.objects.create(
                title=title, genre=genre, duration_minutes=duration, description=desc
            )
            for j in range(3):
                Show.objects.create(
                    movie=movie,
                    show_time=base_time + timedelta(hours=j * 3),
                    total_seats=100,
                    available_seats=100,
                )

        self.stdout.write(self.style.SUCCESS(
            f"Created {Movie.objects.count()} movies with {Show.objects.count()} shows"
        ))
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`from datetime import timedelta`</span> |<span dir='rtl'> «ابزار بازه‌ی زمانی». </span>|
| <span dir='ltr'>`from django.core.management.base import BaseCommand`</span> |<span dir='rtl'> «کلاس `BaseCommand`». هر دستور custom ازش ارث می‌بره. </span>|
| <span dir='ltr'>`from django.utils import timezone`</span> |<span dir='rtl'> **«زمان با <span dir='ltr'>timezone</span>».** <span dir='ltr'>`timezone.now()`</span> = aware datetime. </span>|
| <span dir='ltr'>`from cinema.models import Movie, Show`</span> |<span dir='rtl'> «دو مدل». </span>|
| <span dir='ltr'>`class Command(BaseCommand):`</span> |<span dir='rtl'> «کلاس دستور (اسم ثابت)». </span>|
| <span dir='ltr'>`help = "Seed 5 movies with 3 shows each"`</span> |<span dir='rtl'> «توضیح دستور». </span>|
| <span dir='ltr'>`def handle(self, *args, **options):`</span> |<span dir='rtl'> **«متد اصلی دستور».** Django صداش می‌زنه. </span>|
| <span dir='ltr'>`if Movie.objects.count() > 0:`</span> |<span dir='rtl'> «اگه قبلاً فیلم هست...». </span>|
| <span dir='ltr'>`self.stdout.write(self.style.WARNING(...))`</span> |<span dir='rtl'> «...هشدار زرد چاپ کن». </span>|
| <span dir='ltr'>`return`</span> |<span dir='rtl'> «خارج شو». </span>|
| <span dir='ltr'>`movies_data = [...]`</span> |<span dir='rtl'> «لیست ۵ فیلم». هر عضو یه <span dir='ltr'>tuple</span>: <span dir='ltr'>`(title, genre, duration, desc)`</span>. </span>|
| <span dir='ltr'>`base_time = timezone.now() + timedelta(days=1)`</span> |<span dir='rtl'> **«فردا، همین ساعت».** <span dir='ltr'>`timezone.now()`</span> = <span dir='ltr'>aware</span>. <span dir='ltr'>`+ timedelta(days=1)`</span> = «یک روز بعد». </span>|
| <span dir='ltr'>`for i, (title, genre, duration, desc) in enumerate(movies_data, start=1):`</span> |<span dir='rtl'> **«حلقه با شماره».** <span dir='ltr'>`enumerate(..., start=1)`</span> = «با شماره از ۱». <span dir='ltr'>`(title, genre, duration, desc)`</span> = «tuple را باز کن به ۴ متغیر». </span>|
| <span dir='ltr'>`movie = Movie.objects.create(...)`</span> |<span dir='rtl'> «فیلم بساز». </span>|
| <span dir='ltr'>`for j in range(3):`</span> |<span dir='rtl'> «۳ بار». </span>|
| <span dir='ltr'>`Show.objects.create(...)`</span> |<span dir='rtl'> «نمایش بساز». </span>|
| <span dir='ltr'>`show_time = base_time + timedelta(hours=j * 3)`</span> |<span dir='rtl'> **«ساعت نمایش: <span dir='ltr'>base</span> + <span dir='ltr'>j×۳</span> ساعت».** <span dir='ltr'>`j=0`</span> ← <span dir='ltr'>base</span>، <span dir='ltr'>`j=1`</span> ← <span dir='ltr'>base+۳h</span>، <span dir='ltr'>`j=2`</span> ← <span dir='ltr'>base+۶h</span>. </span>|
| <span dir='ltr'>`total_seats=100, available_seats=100`</span> |<span dir='rtl'> «۱۰۰ صندلی، همه خالی». </span>|
| <span dir='ltr'>`self.stdout.write(self.style.SUCCESS(...))`</span> |<span dir='rtl'> «پیام سبز موفقیت». </span>|

</div>

**نکته‌ی مهم:** استفاده از <span dir='ltr'>`timezone.now()`</span> به‌جای <span dir='ltr'>`datetime.now()`</span> — چون Django با <span dir='ltr'>`USE_TZ = True`</span> انتظار **aware datetime** داره. <span dir='ltr'>`datetime.now()`</span> **naive** برمی‌گردونه و هشدار می‌ده.

**تکرار عمدی از درس ۱۲:** <span dir='ltr'>`BaseCommand`</span>، <span dir='ltr'>`handle`</span>، <span dir='ltr'>`self.stdout.write`</span> — همه توضیح داده شدند.

---

### 🔹 فایل `templates/cinema/movie_list.html`

```html
<!DOCTYPE html>
<html>
<head>
  <title>Now Showing</title>
  <style>
    body { font-family: sans-serif; max-width: 800px; margin: 40px auto; padding: 20px; }
    .movie { padding: 15px; margin: 10px 0; background: #f5f5f5; border-radius: 6px; }
    .movie h3 { margin: 0; }
    .movie a { color: #0066cc; text-decoration: none; }
    .badge { background: #0066cc; color: white; padding: 2px 8px; border-radius: 12px; font-size: 0.85em; }
    .notice { background: #e7f3ff; padding: 15px; border-left: 4px solid #0066cc; border-radius: 4px; margin: 15px 0; }
    code { background: #f0f0f0; padding: 2px 6px; border-radius: 3px; }
  </style>
</head>
<body>
  <h1>🎬 Now Showing</h1>
  <div class="notice">
    This page uses <code>@cache_page(60)</code>. Refresh rapidly — the page is served from cache.
  </div>

  <p><a href="{% url 'cache_stats' %}">📊 View Cache Stats</a></p>

  {% for movie in movies %}
    <div class="movie">
      <h3>
        <a href="{% url 'movie_detail' movie.id %}">{{ movie.title }}</a>
        <span class="badge">{{ movie.genre }}</span>
      </h3>
      <small>{{ movie.duration_minutes }} min</small>
    </div>
  {% empty %}
    <p>No movies. Run <code>python manage.py seed_movies</code></p>
  {% endfor %}
</body>
</html>
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`<!DOCTYPE html>`</span> |<span dir='rtl'> «HTML5». </span>|
| <span dir='ltr'>`<html>`</span> |<span dir='rtl'> «ریشه سند». </span>|
| <span dir='ltr'>`<head><title>Now Showing</title></head>`</span> |<span dir='rtl'> «بخش سر، عنوان تب». </span>|
| <span dir='ltr'>`<style>...</style>`</span> |<span dir='rtl'> «CSS داخلی». </span>|
| <span dir='ltr'>`body { max-width: 800px; margin: 40px auto; }`</span> |<span dir='rtl'> «صفحه وسط‌چین، حداکثر ۸۰۰ پیکسل». </span>|
| <span dir='ltr'>`.movie { padding: 15px; background: #f5f5f5; border-radius: 6px; }`</span> |<span dir='rtl'> «جعبه‌ی هر فیلم». </span>|
| <span dir='ltr'>`.badge { background: #0066cc; color: white; padding: 2px 8px; border-radius: 12px; }`</span> |<span dir='rtl'> «برچسب آبی». </span>|
| <span dir='ltr'>`.notice { background: #e7f3ff; border-left: 4px solid #0066cc; }`</span> |<span dir='rtl'> «جعبه‌ی اطلاعیه». </span>|
| <span dir='ltr'>`<h1>🎬 Now Showing</h1>`</span> |<span dir='rtl'> «عنوان بزرگ». </span>|
| <span dir='ltr'>`<div class="notice">`</span> |<span dir='rtl'> «جعبه‌ی اطلاعیه». </span>|
| <span dir='ltr'>`This page uses <code>@cache_page(60)</code>.`</span> |<span dir='rtl'> «متن اطلاعیه». <span dir='ltr'>`<code>`</span> = فونت monospace. </span>|
| <span dir='ltr'>`<a href="{% url 'cache_stats' %}">📊 View Cache Stats</a>`</span> |<span dir='rtl'> «لینک به آمار». <span dir='ltr'>`{% url 'cache_stats' %}`</span> = «آدرس با نام `cache_stats`». </span>|
| <span dir='ltr'>`{% for movie in movies %}`</span> |<span dir='rtl'> «حلقه روی فیلم‌ها». </span>|
| <span dir='ltr'>`<div class="movie">`</span> |<span dir='rtl'> «جعبه‌ی فیلم». </span>|
| <span dir='ltr'>`<a href="{% url 'movie_detail' movie.id %}">{{ movie.title }}</a>`</span> |<span dir='rtl'> «لینک به جزئیات». </span>|
| <span dir='ltr'>`<span class="badge">{{ movie.genre }}</span>`</span> |<span dir='rtl'> «برچسب ژانر». </span>|
| <span dir='ltr'>`<small>{{ movie.duration_minutes }} min</small>`</span> |<span dir='rtl'> «مدت زمان». </span>|
| <span dir='ltr'>`{% empty %}`</span> |<span dir='rtl'> «اگه لیست خالی بود». </span>|
| <span dir='ltr'>`<p>No movies. Run <code>python manage.py seed_movies</code></p>`</span> |<span dir='rtl'> «پیام». </span>|
| <span dir='ltr'>`{% endfor %}`</span> |<span dir='rtl'> «پایان حلقه». </span>|

</div>

**تکرار عمدی از درس‌های ۶، ۷، ۹، ۱۰، ۱۲، ۱۳.**

---

### 🔹 فایل `templates/cinema/movie_detail.html`

```html
<!DOCTYPE html>
<html>
<head>
  <title>{{ movie.title }}</title>
  <style>
    body { font-family: sans-serif; max-width: 800px; margin: 40px auto; padding: 20px; }
    .source { padding: 10px; margin: 15px 0; border-radius: 4px; }
    .source.cache { background: #d4edda; border-left: 4px solid #28a745; }
    .source.database { background: #fff3cd; border-left: 4px solid #f0ad4e; }
    .body { padding: 20px; background: #f9f9f9; border-radius: 6px; line-height: 1.7; }
    a { color: #0066cc; }
  </style>
</head>
<body>
  <p><a href="{% url 'movie_list' %}">← Back</a></p>
  <h1>{{ movie.title }}</h1>
  <p><strong>Genre:</strong> {{ movie.genre }} — <strong>Duration:</strong> {{ movie.duration_minutes }} min</p>

  {% if source == "cache" %}
    <div class="source cache">
      <strong>⚡ Served from cache</strong> — TTL: {{ ttl }}s
    </div>
  {% else %}
    <div class="source database">
      <strong>🐢 Served from database</strong> — Now cached for {{ ttl }}s
    </div>
  {% endif %}

  <div class="body">{{ movie.description }}</div>
  <p>
    <a href="{% url 'movie_edit' movie.id %}">✏️ Edit this movie</a>
  </p>
</body>
</html>
```

**تشریح:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`<title>{{ movie.title }}</title>`</span> |<span dir='rtl'> «عنوان تب = اسم فیلم». </span>|
| <span dir='ltr'>`.source.cache { background: #d4edda; }`</span> |<span dir='rtl'> «جعبه‌ی سبز (از کش)». </span>|
| <span dir='ltr'>`.source.database { background: #fff3cd; }`</span> |<span dir='rtl'> «جعبه‌ی زرد (از DB)». </span>|
| <span dir='ltr'>`<a href="{% url 'movie_list' %}">← Back</a>`</span> |<span dir='rtl'> «لینک بازگشت». </span>|
| <span dir='ltr'>`<h1>{{ movie.title }}</h1>`</span> |<span dir='rtl'> «عنوان بزرگ». </span>|
| <span dir='ltr'>`<p><strong>Genre:</strong> {{ movie.genre }} — <strong>Duration:</strong> {{ movie.duration_minutes }} min</p>`</span> |<span dir='rtl'> «اطلاعات». <span dir='ltr'>`<strong>`</span> = ضخیم. </span>|
| <span dir='ltr'>`{% if source == "cache" %}`</span> |<span dir='rtl'> «اگه از کش بود...». </span>|
| <span dir='ltr'>`<div class="source cache">`</span> |<span dir='rtl'> «...جعبه‌ی سبز». </span>|
| <span dir='ltr'>`⚡ Served from cache`</span> |<span dir='rtl'> «متن». </span>|
| <span dir='ltr'>`{% else %}`</span> |<span dir='rtl'> «وگرنه...». </span>|
| <span dir='ltr'>`<div class="source database">`</span> |<span dir='rtl'> «...جعبه‌ی زرد». </span>|
| <span dir='ltr'>`🐢 Served from database`</span> |<span dir='rtl'> «متن». </span>|
| <span dir='ltr'>`{% endif %}`</span> |<span dir='rtl'> «پایان if». </span>|
| <span dir='ltr'>`<div class="body">{{ movie.description }}</div>`</span> |<span dir='rtl'> «توضیحات». </span>|
| <span dir='ltr'>`<a href="{% url 'movie_edit' movie.id %}">✏️ Edit this movie</a>`</span> |<span dir='rtl'> «لینک ویرایش». </span>|

</div>

**تکرار عمدی از درس‌های ۹، ۱۰، ۱۲، ۱۳.**

---

### 🔹 فایل `templates/cinema/movie_edit.html`

```html
<!DOCTYPE html>
<html>
<head>
  <title>Edit {{ movie.title }}</title>
  <style>
    body { font-family: sans-serif; max-width: 800px; margin: 40px auto; padding: 20px; }
    input, textarea { padding: 8px; width: 100%; box-sizing: border-box; margin: 5px 0; }
    button { padding: 10px 20px; background: #0066cc; color: white; border: none; border-radius: 4px; cursor: pointer; }
    a { color: #0066cc; }
  </style>
</head>
<body>
  <p><a href="{% url 'movie_detail' movie.id %}">← Back</a></p>
  <h1>Edit Movie</h1>
  <form method="post">
    {% csrf_token %}
    <label>Title:</label>
    <input type="text" name="title" value="{{ movie.title }}" required>
    <label>Genre:</label>
    <input type="text" name="genre" value="{{ movie.genre }}" required>
    <label>Description:</label>
    <textarea name="description" rows="6" required>{{ movie.description }}</textarea>
    <button type="submit">Save</button>
  </form>
</body>
</html>
```

**تشریح:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`<form method="post">`</span> |<span dir='rtl'> «فرم POST». </span>|
| <span dir='ltr'>`{% csrf_token %}`</span> |<span dir='rtl'> **«توکن CSRF».** بدون این، Django POST را رد می‌کند (خطای 403). </span>|
| <span dir='ltr'>`<input type="text" name="title" value="{{ movie.title }}" required>`</span> |<span dir='rtl'> «فیلد عنوان». `value` = «مقدار اولیه». `required` = «اجباری». </span>|
| <span dir='ltr'>`<input type="text" name="genre" value="{{ movie.genre }}" required>`</span> |<span dir='rtl'> «فیلد ژانر». </span>|
| <span dir='ltr'>`<textarea name="description" rows="6" required>{{ movie.description }}</textarea>`</span> |<span dir='rtl'> «فیلد توضیحات». <span dir='ltr'>`<textarea>`</span> = «متن چندخطی». <span dir='ltr'>`rows="6"`</span> = «۶ خط». </span>|
| <span dir='ltr'>`<button type="submit">Save</button>`</span> |<span dir='rtl'> «دکمه ارسال». </span>|

</div>

**تکرار عمدی از درس‌های ۴، ۶، ۹ تا ۱۳.**

---

### 🔹 فایل `templates/cinema/show_detail.html`

```html
<!DOCTYPE html>
<html>
<head>
  <title>{{ show.movie_title }} — Seats</title>
  <style>
    body { font-family: sans-serif; max-width: 800px; margin: 40px auto; padding: 20px; }
    .source { padding: 10px; margin: 15px 0; border-radius: 4px; }
    .source.cache { background: #d4edda; border-left: 4px solid #28a745; }
    .source.database { background: #fff3cd; border-left: 4px solid #f0ad4e; }
    .seats { padding: 20px; background: #f9f9f9; border-radius: 6px; font-size: 1.2em; }
    a { color: #0066cc; }
  </style>
</head>
<body>
  <p><a href="{% url 'movie_list' %}">← Back</a></p>
  <h1>{{ show.movie_title }}</h1>
  <p><strong>Show time:</strong> {{ show.show_time }}</p>

  {% if source == "cache" %}
    <div class="source cache">
      <strong>⚡ Served from cache</strong> — TTL: {{ ttl }}s (short TTL because seats change fast)
    </div>
  {% else %}
    <div class="source database">
      <strong>🐢 Served from database</strong> — Now cached for only {{ ttl }}s
    </div>
  {% endif %}

  <div class="seats">
    <strong>Available seats:</strong> {{ show.available_seats }} / {{ show.total_seats }}
  </div>
</body>
</html>
```

**تشریح:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`<title>{{ show.movie_title }} — Seats</title>`</span> |<span dir='rtl'> «عنوان تب: اسم فیلم + صندلی‌ها». </span>|
| <span dir='ltr'>`<h1>{{ show.movie_title }}</h1>`</span> |<span dir='rtl'> «عنوان بزرگ». </span>|
| <span dir='ltr'>`<p><strong>Show time:</strong> {{ show.show_time }}</p>`</span> |<span dir='rtl'> «زمان نمایش». </span>|
| <span dir='ltr'>`{% if source == "cache" %}`</span> |<span dir='rtl'> «اگه از کش...». </span>|
| <span dir='ltr'>`TTL: {{ ttl }}s (short TTL because seats change fast)`</span> |<span dir='rtl'> «توضیح: چرا TTL کوتاه». </span>|
| <span dir='ltr'>`{% else %}`</span> |<span dir='rtl'> «وگرنه...». </span>|
| <span dir='ltr'>`<div class="seats">`</span> |<span dir='rtl'> «جعبه‌ی صندلی‌ها». </span>|
| <span dir='ltr'>`<strong>Available seats:</strong> {{ show.available_seats }} / {{ show.total_seats }}`</span> |<span dir='rtl'> **«صندلی‌های موجود: X / Y».** </span>|

</div>

**تکرار عمدی از درس‌های ۹، ۱۰، ۱۲، ۱۳.**

---

### 🔹 فایل `templates/cinema/cache_stats.html`

```html
<!DOCTYPE html>
<html>
<head>
  <title>Cache Stats</title>
  <style>
    body { font-family: sans-serif; max-width: 800px; margin: 40px auto; padding: 20px; }
    .card { background: #f5f5f5; padding: 20px; border-radius: 8px; margin: 15px 0; }
    pre { background: #2b2b2b; color: #f0f0f0; padding: 15px; border-radius: 6px; overflow-x: auto; }
    a { color: #0066cc; }
  </style>
</head>
<body>
  <p><a href="{% url 'movie_list' %}">← Back</a></p>
  <h1>📊 Cache Stats</h1>

  <div class="card">
    <h2>Memory</h2>
    <pre>{{ stats.memory }}</pre>
  </div>

  <div class="card">
    <h2>Movie Keys</h2>
    <pre>{{ stats.movie_keys }}</pre>
  </div>

  <div class="card">
    <h2>Show Keys</h2>
    <pre>{{ stats.seat_keys }}</pre>
  </div>
</body>
</html>
```

**تشریح:**

<div align='center' dir='rtl'>

| خط | معنی به فارسی |
|----|----------------|
| <span dir='ltr'>`<pre>{{ stats.memory }}</pre>`</span> |<span dir='rtl'> **«نمایش اطلاعات حافظه».** <span dir='ltr'>`<pre>`</span> = «preformatted» — فاصله‌ها و خطوط حفظ می‌شوند. <span dir='ltr'>`{{ stats.memory }}`</span> = «دیکشنری memory». </span>|
| <span dir='ltr'>`<pre>{{ stats.movie_keys }}</pre>`</span> |<span dir='rtl'> «کلیدهای فیلم». </span>|
| <span dir='ltr'>`<pre>{{ stats.seat_keys }}</pre>`</span> |<span dir='rtl'> «کلیدهای صندلی». </span>|

</div>

**تکرار عمدی:** <span dir='ltr'>`{{ ... }}`</span>، <span dir='ltr'>`<pre>`</span> — همه در درس‌های قبل توضیح داده شدند.

---

## 🚀 بخش ۷: اجرا و تست

### راه‌اندازی

```powershell
cd projects/14-movie-booking-cache
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_movies
python manage.py runserver
```

### تست‌ها (خلاصه)

<div align='right' dir='rtl'>

<span dir='rtl'>1. <span dir='ltr'>`@cache_page`</span> روی لیست ← refresh فوری</span> <br>
<span dir='rtl'>2. Cache-Aside روی جزئیات ← بار اول DB، بار دوم cache</span> <br>
<span dir='rtl'>3. <span dir='ltr'>Invalidation</span> ← <span dir='ltr'>Edit</span> ← <span dir='ltr'>Save</span> ← بار بعد DB</span> <br>
<span dir='rtl'>4. TTL کوتاه صندلی ← بعد از ۳۰s دوباره DB</span> <br>
<span dir='rtl'>5. Keyspace Notifications ← پیام <span dir='ltr'>`[LISTENER] Cache key expired:`</span></span> <br>
<span dir='rtl'>6. <span dir='ltr'>Memory Management</span> ← <span dir='ltr'>`maxmemory: 100M`</span>، <span dir='ltr'>`policy: allkeys-lru`</span></span> <br>

</div>

---

## ✅ بخش ۸: چک‌لیست موفقیت

<div align='right' dir='rtl'>

<span dir='rtl'>• [ ] <span dir='ltr'>`memurai-cli ping`</span> ← `PONG`</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>`notify-keyspace-events`</span> روی `Ex`</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>`maxmemory`</span> روی `100mb`</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>`maxmemory-policy`</span> روی `allkeys-lru`</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>`@cache_page`</span> روی لیست</span> <br>
<span dir='rtl'>• [ ] Cache-Aside روی جزئیات</span> <br>
<span dir='rtl'>• [ ] Invalidation بعد از Edit</span> <br>
<span dir='rtl'>• [ ] TTL صندلی ۳۰s</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>Keyspace Notifications</span> (پیام <span dir='ltr'>`[LISTENER]`</span>)</span> <br>
<span dir='rtl'>• [ ] <span dir='ltr'>Memory Management</span> (<span dir='ltr'>`maxmemory: 100M`</span>, <span dir='ltr'>`policy: allkeys-lru`</span>)</span> <br>

</div>

---

## 🧪 بخش ۹: عیب‌یابی

### مشکل ۱: خطای <span dir='ltr'>`You don't have permission to access that port`

**علت:** ویندوز پورت ۸۰۰۰ رو رزرو کرده (Hyper-V یا Docker).

**راه‌حل:** از پورت دیگه استفاده کن:

```powershell
python manage.py runserver 8081
```

### مشکل ۲: <span dir='ltr'>`[LISTENER]`</span> دو بار چاپ می‌شه

**علت:** `StatReloader` جنگو دو پروسه داره (<span dir='ltr'>watcher</span> + <span dir='ltr'>child</span>). هر دو <span dir='ltr'>`ready()`</span> رو صدا می‌زنن.

**راه‌حل:** در production (با `gunicorn` یا `uwsgi`) این مشکل نیست. برای dev، می‌تونی <span dir='ltr'>`sys.argv`</span> رو چک کنی و در پروسه‌ی فرزند listener رو استارت نزنی. (در پروژه‌های بعدی این رو نشون می‌دیم.)

### مشکل ۳: <span dir='ltr'>`RuntimeWarning: naive datetime`</span>

**علت:** <span dir='ltr'>`datetime.now()`</span> به‌جای <span dir='ltr'>`timezone.now()`</span> استفاده شده.

**راه‌حل:** <span dir='ltr'>`from django.utils import timezone`</span> و <span dir='ltr'>`timezone.now()`</span>.

### مشکل ۴: <span dir='ltr'>`[LISTENER]`</span> هیچ پیامی نمی‌ده

**علت:** <span dir='ltr'>`notify-keyspace-events`</span> فعال نیست.

**راه‌حل:** <span dir='ltr'>`memurai-cli config set notify-keyspace-events Ex`</span> و Memurai رو ری‌استارت کن.

---

## 🧠 بخش ۱۰: جمع‌بندی و مفاهیم کلیدی

<div align='right' dir='rtl'>

<span dir='rtl'>1. **<span dir='ltr'>TTL</span>** = زمان زنده ماندن داده در کش. مثل شیر در یخچال.</span> <br>
<span dir='rtl'>2. **<span dir='ltr'>TTL</span> مناسب** = کوتاه‌تر از «زمانی که کاربر متوجه کهنگی می‌شه».</span> <br>
<span dir='rtl'>3. **سه استراتژی <span dir='ltr'>Invalidation</span>:** TTL کوتاه، حذف صریح، نسخه‌گذاری.</span> <br>
<span dir='rtl'>4. **<span dir='ltr'>Cache-Aside</span>** = چک کش ← اگه نبود، از DB + کش. الگوی استاندارد.</span> <br>
<span dir='rtl'>5. **<span dir='ltr'>`if cached is not None`</span>** بهتر از <span dir='ltr'>`if cached`</span> (چون 0 و False رو درست هندل می‌کنه).</span> <br>
<span dir='rtl'>6. **<span dir='ltr'>Keyspace Notifications</span>** = Redis بهت خبر می‌ده «کلید X منقضی شد».</span> <br>
<span dir='rtl'>7. **<span dir='ltr'>`notify-keyspace-events Ex`</span>** = رویدادهای expired رو منتشر کن.</span> <br>
<span dir='rtl'>8. **<span dir='ltr'>`__keyevent@2__:expired`</span>** = کانال Pub/Sub برای expiry در DB 2.</span> <br>
<span dir='rtl'>9. **<span dir='ltr'>Memory Management</span>** = <span dir='ltr'>`maxmemory`</span> (سقف) + <span dir='ltr'>`maxmemory-policy`</span> (سیاست حذف).</span> <br>
<span dir='rtl'>10. **<span dir='ltr'>`allkeys-lru`</span>** = حذف کم‌استفاده‌ترین کلیدها. مناسب برای کش.</span> <br>
<span dir='rtl'>11. **<span dir='ltr'>`noeviction`</span>** = خطا بده، چیزی حذف نکن. مناسب برای DB.</span> <br>
<span dir='rtl'>12. **<span dir='ltr'>`timezone.now()`</span>** بهتر از <span dir='ltr'>`datetime.now()`</span> در <span dir='ltr'>Django</span> (aware vs naive).</span> <br>

</div>

---

## ⚠️ بخش ۱۱: نکته امنیتی

<div align='center' dir='rtl'>

| تنظیم |<span dir='rtl'> فعلی (dev) </span>|<span dir='rtl'> نیاز production </span>|
|-------|-----------|-----------------|
| <span dir='ltr'>`SECRET_KEY`</span> |<span dir='rtl'> پیش‌فرض </span>|<span dir='rtl'> راز تصادفی در <span dir='ltr'>`.env`</span> </span>|
| <span dir='ltr'>`DEBUG`</span> | <span dir='ltr'>`True`</span> | <span dir='ltr'>`False`</span> |
| <span dir='ltr'>Redis auth</span> |<span dir='rtl'> ندارد </span>|<span dir='rtl'> رمز + <span dir='ltr'>`bind 127.0.0.1`</span> </span>|
| <span dir='ltr'>Keyspace Notifications</span> |<span dir='rtl'> همه کلیدها </span>|<span dir='rtl'> فیلترشده </span>|
|<span dir='rtl'> Session در Redis </span>|<span dir='rtl'> بدون رمز </span>| <span dir='ltr'>Redis auth</span> + <span dir='ltr'>HTTPS</span> |

</div>

**کجا پوشش می‌دهیم:** درس ۲۸ تا ۳۲ (فصل دیپلوی).

---

## ⏭ بخش ۱۲: جلسه بعد

**درس ۱۵ — <span dir='ltr'>Cache Stampede</span>، <span dir='ltr'>Distributed Locks</span> و Lua Scripting**

فایل: `fa/15-cache-stampede-locks-lua/README.md`

**قبل از جلسه بعد:** پروژه ۱۴ را یک بار دیگر از صفر بساز و کدها را **خودت تایپ کن**.
