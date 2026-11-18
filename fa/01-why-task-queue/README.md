<div align='right' dir='rtl'>

[🇬🇧 English](/en/01-why-task-queue/README.md)

</div>

# جلسه ۱ — چرا به صف تسک نیاز داریم؟

## 🎯 هدف این جلسه

در پایان این جلسه:

<p dir='rtl'>
• می‌فهمی چرا بعضی کارها نباید داخل پاسخ HTTP انجام بشن. <br>
• با چشم خودت می‌بینی اجرای همزمان چقدر کند است. <br>
• با یه راه‌حل ساده (Thread) سریع‌ترش می‌کنی. <br>
• می‌فهمی چرا حتی Thread هم کافی نیست و به صف تسک نیاز داریم.
</p>

**هیچ نیازی به نصب Redis یا Celery در این جلسه نداری.**
عمداً می‌خوایم اول درد رو حس کنیم، بعد دارو رو معرفی کنیم.

---

## 📖 بخش ۱: مفهوم همزمانی و غیرهمزمانی

### اصطلاحات پایه

**۱. اجرای همزمان (Synchronous Execution)**
یعنی برنامه کارها رو **یکی‌یکی** انجام می‌ده. تا کار قبلی تموم نشه، سراغ کار بعدی نمی‌ره. مثل صف نانوایی که هر نفر باید منتظر بمونه تا نوبتش بشه.

**۲. اجرای غیرهمزمان (Asynchronous Execution)**
یعنی برنامه کارها رو **هم‌زمان یا در پس‌زمینه** انجام می‌ده. وقتی یه کار سنگین شروع می‌شه، برنامه می‌تونه کارهای دیگه رو هم پیش ببره. مثل رستورانی که سفارش رو می‌گیره، آشپز توی آشپزخانه غذا رو آماده می‌کنه، و گارسون می‌تونه مشتری بعدی رو بپذیره.

<div align='right' dir='rtl'>

<span dir='rtl'>**۳. Blocking (مسدود کردن)**</span>
وقتی یه قطعه کد اجرا می‌شه و بقیه برنامه رو **قفل** می‌کنه تا تموم بشه. `time.sleep(2)` یه مثال ساده‌ی Blocking هست: برنامه ۲ ثانیه کاملاً متوقف می‌مونه.

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>**۴. Thread (نخ)**</span>
یه مسیر اجرای جداگانه داخل همون برنامه. فرض کن یه کارمند داری که چند کار رو هم‌زمان انجام می‌ده — هر Thread مثل یه کارمند جدیده که می‌تونه هم‌زمان با بقیه کار کنه. Threadها **حافظه** رو با هم شریک می‌شن و همین باعث پیچیدگی می‌شه.

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>**۵. Task Queue (صف تسک)**</span>
یه سیستم که کارها رو توی یه صف (لیست) می‌ریزه و بعد Workerها (کارگرها) یکی‌یکی برمی‌دارن و اجرا می‌کنن. این کار **جدا از برنامه اصلی** انجام می‌شه، پس برنامه اصلی کند نمی‌شه.

</div>

---

### مشکل چیه؟

تصور کن سایت ثبت‌نام داری. کاربر فرم رو پر می‌کنه و دکمه «ثبت‌نام» رو می‌زنه. تو باید یه ایمیل خوش‌آمدگویی بفرستی. ارسال ایمیل واقعی حدود ۲ ثانیه طول می‌کشه.

اگه کدت این‌طوری باشه:

```python
def register(request):
    user = User.objects.create(...)
    send_email(user.email)   # ← this line waits 2 seconds
    return redirect("success")
```

کاربر ۲ ثانیه باید منتظر بمونه تا صفحه موفقیت باز بشه. حالا فرض کن ۱۰۰۰ نفر همزمان ثبت‌نام کنن — سرور کند می‌شه و تجربه بدی رقم می‌خوره.

این همون **اجرای همزمان (Blocking)** هست.

**راه‌حل:** باید ارسال ایمیل رو از پاسخ HTTP جدا کنیم. یعنی کاربر بلافاصله صفحه موفقیت رو ببینه، و ایمیل توی **پس‌زمینه** ارسال بشه.

حالا بریم با پروژه، این مفهوم رو عملی ببینیم.

---

## 🧪 بخش ۲: پروژه عملی

### قدم ۱: ساخت پوشه و محیط مجازی

**محیط مجازی (Virtual Environment)** چیه؟
یه جعبه‌ی جداگانه که پکیج‌های پایتون رو داخلش نصب می‌کنی. هر پروژه جعبه‌ی خودش رو داره. این‌طوری پکیج‌های پروژه A با پروژه B تداخل نمی‌کنن. بدون venv، اگه یه پروژه به نسخه ۲.۰ از یه پکیج نیاز داشته باشه و پروژه دیگه به نسخه ۳.۰، به مشکل می‌خوری.

```bash
cd projects/01-why-async
python -m venv .venv
source .venv/bin/activate        # Linux / macOS
# .venv\Scripts\activate         # Windows (CMD)
# .venv\Scripts\Activate.ps1     # Windows (PowerShell)
```

**خط به خط:**

<div align='right' dir='rtl'>

<span dir='rtl'>• `python -m venv .venv` ← یه پوشه مخفی به اسم <span dir='ltr'>`.venv`</span> می‌سازه که پایتون مستقل خودش رو داره.</span> <br>
<span dir='rtl'>• `source .venv/bin/activate` ← محیط مجازی رو **فعال** می‌کنه. از این لحظه هر `pip install` داخل <span dir='ltr'>`.venv`</span> نصب می‌شه، نه روی سیستم کلی.</span> <br>

</div>

---

### قدم ۲: نوشتن `sync_send.py` — نسخه همزمان

```python
import time

def send_email(user: str) -> None:
    """Simulate sending an email that takes 2 seconds."""
    print(f"Sending email to {user} ...")
    time.sleep(2)  # Replace with real SMTP call
    print(f"Email to {user} sent.")

def main() -> None:
    users = ["Ali", "Sara", "Reza", "Maryam", "Hossein"]
    start = time.perf_counter()
    for user in users:
        send_email(user)  # Program waits here each iteration
    elapsed = time.perf_counter() - start
    print(f"\nTotal time: {elapsed:.2f} seconds")

if __name__ == "__main__":
    main()
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | کار |
|----|-----|
| <span dir='ltr'>`import time`</span> |<span dir='rtl'> ماژول زمان رو وارد می‌کنیم تا بتونیم `sleep` کنیم و زمان بگیریم. </span>|
| <span dir='ltr'>`def send_email(user: str) -> None:`</span> |<span dir='rtl'> یه تابع تعریف می‌کنیم که یه اسم کاربر می‌گیره و چیزی برنمی‌گردونه (<span dir='ltr'>`-> None`</span> یعنی خروجی نداره). </span>|
| <span dir='ltr'>`"""Simulate ..."""`</span> |<span dir='rtl'> Docstring — توضیحی که فقط برای خوندن انسان هست و اجرا نمی‌شه. </span>|
| <span dir='ltr'>`print(f"Sending email to {user} ...")`</span> |<span dir='rtl'> پیام شروع رو چاپ می‌کنیم. <span dir='ltr'>`f"..."`</span> یعنی f-string که متغیرها رو داخل متن جای‌گذاری می‌کنه. </span>|
| <span dir='ltr'>`time.sleep(2)`</span> |<span dir='rtl'> برنامه رو **۲ ثانیه متوقف** می‌کنه. این خط شبیه‌ساز ارسال واقعی ایمیل هست. </span>|
| <span dir='ltr'>`print(f"Email to {user} sent.")`</span> |<span dir='rtl'> پیام موفقیت رو چاپ می‌کنه. </span>|
| <span dir='ltr'>`def main() -> None:`</span> |<span dir='rtl'> تابع اصلی برنامه رو تعریف می‌کنیم. جدا کردن منطق اصلی توی `main` یه عادت خوبه. </span>|
| <span dir='ltr'>`users = [...]`</span> |<span dir='rtl'> لیست ۵ نفر رو می‌سازیم. </span>|
| <span dir='ltr'>`start = time.perf_counter()`</span> |<span dir='rtl'> زمان شروع رو با **دقیق‌ترین** تابع زمان‌گیری پایتون ثبت می‌کنیم. </span>|
| <span dir='ltr'>`for user in users:`</span> |<span dir='rtl'> یه حلقه که روی هر کاربر می‌چرخه. </span>|
| <span dir='ltr'>`send_email(user)`</span> |<span dir='rtl'> تابع رو صدا می‌زنیم. چون همزمانه، **برنامه اینجا ۲ ثانیه منتظر می‌مونه** و بعد می‌ره نفر بعدی. </span>|
| <span dir='ltr'>`elapsed = time.perf_counter() - start`</span> |<span dir='rtl'> اختلاف زمان شروع و پایان رو حساب می‌کنیم. </span>|
| <span dir='ltr'>`print(f"\nTotal time: {elapsed:.2f} seconds")`</span> |<span dir='rtl'> زمان کل رو با دو رقم اعشار چاپ می‌کنیم. <span dir='ltr'>`:.2f`</span> یعنی «دو رقم بعد از اعشار». </span>|
| <span dir='ltr'>`if __name__ == "__main__":`</span> |<span dir='rtl'> اگه فایل مستقیماً اجرا بشه، <span dir='ltr'>`main()`</span> صدا زده می‌شه. این یه استاندارد پایتونه تا از اجرای ناخواسته هنگام import جلوگیری بشه. </span>|

</div>

**نتیجه اجرا:** حدود **۱۰ ثانیه** (۵ × ۲ ثانیه).

---

### قدم ۳: نوشتن `async_send.py` — نسخه با Thread

```python
import threading
import time

def send_email(user: str) -> None:
    print(f"Sending email to {user} ...")
    time.sleep(2)
    print(f"Email to {user} sent.")

def main() -> None:
    users = ["Ali", "Sara", "Reza", "Maryam", "Hossein"]
    start = time.perf_counter()

    threads = [threading.Thread(target=send_email, args=(u,)) for u in users]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    elapsed = time.perf_counter() - start
    print(f"\nTotal time: {elapsed:.2f} seconds")

if __name__ == "__main__":
    main()
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | کار |
|----|-----|
| <span dir='ltr'>`import threading`</span> |<span dir='rtl'> ماژول Threadهای پایتون رو وارد می‌کنیم. با این ماژول می‌تونیم کارها رو موازی اجرا کنیم. </span>|
| <span dir='ltr'>`threading.Thread(target=send_email, args=(u,))`</span> |<span dir='rtl'> یه Thread جدید می‌سازه. `target` یعنی کدوم تابع اجرا بشه. `args` یعنی آرگومان‌ها. <span dir='ltr'>`(u,)`</span> یه تاپل تک‌عضویه — **کاما حتماً لازمه**، وگرنه پایتون فکر می‌کنه فقط یه پرانتزه. </span>|
| <span dir='ltr'>`for u in users`</span> |<span dir='rtl'> برای هر کاربر یه Thread می‌سازیم (list comprehension). این خط فقط Threadها رو **می‌سازه**، هنوز اجراشون نکرده. </span>|
| <span dir='ltr'>`t.start()`</span> |<span dir='rtl'> Thread رو **شروع** می‌کنه. از این لحظه، هم‌زمان با بقیه Threadها اجرا می‌شه. </span>|
| <span dir='ltr'>`t.join()`</span> |<span dir='rtl'> برنامه اصلی **منتظر می‌مونه** تا این Thread تموم بشه. چرا؟ چون می‌خوایم زمان کل رو دقیق اندازه بگیریم. اگه join نکنیم، ممکنه `elapsed` رو حساب کنیم قبل از اینکه Threadها تموم بشن. </span>|

</div>

**نتیجه اجرا:** حدود **۲ ثانیه** (همه با هم).

---

### قدم ۴: نوشتن `async_problems.py` — نشون دادن مشکلات Thread

```python
import threading
import time
import random

def send_email(user: str) -> None:
    print(f"Sending email to {user}")
    time.sleep(random.uniform(0.5, 1.5))
    if random.random() < 0.3:
        raise RuntimeError(f"SMTP down for {user}")
    print(f"Email to {user} sent successfully")

def main() -> None:
    users = [f"user{i}" for i in range(10)]
    for u in users:
        threading.Thread(target=send_email, args=(u,)).start()

if __name__ == "__main__":
    main()
```

**تشریح خط به خط:**

<div align='center' dir='rtl'>

| خط | کار |
|----|-----|
| <span dir='ltr'>`import random`</span> |<span dir='rtl'> برای شبیه‌سازی تاخیر متغیر و خطای تصادفی لازمه. </span>|
| <span dir='ltr'>`random.uniform(0.5, 1.5)`</span> |<span dir='rtl'> یه عدد اعشاری تصادفی بین ۰.۵ و ۱.۵ برمی‌گردونه — شبیه تاخیر واقعی SMTP. </span>|
| <span dir='ltr'>`random.random() < 0.3`</span> |<span dir='rtl'> با احتمال ۳۰٪ این شرط `True` می‌شه. یعنی ۳۰٪ مواقع شبیه‌سازی خطا می‌کنیم. </span>|
| <span dir='ltr'>`raise RuntimeError(...)`</span> |<span dir='rtl'> یه خطا ایجاد می‌کنه. **مهم:** این خطا توی Thread اتفاق می‌افته و برنامه اصلی هیچ‌وقت نمی‌فهمه. </span>|
| <span dir='ltr'>`[f"user{i}" for i in range(10)]`</span> |<span dir='rtl'> List comprehension — یه لیست از `user0` تا `user9` می‌سازه. </span>|
| <span dir='ltr'>`Thread(...).start()`</span> |<span dir='rtl'> یه Thread می‌سازه و **همون لحظه** شروعش می‌کنه (بدون نگه‌داشتن رفرنس). </span>|
|<span dir='rtl'> **⚠️ توجه** </span>|<span dir='rtl'> <span dir='ltr'>`join()`</span> نداریم. یعنی برنامه اصلی بلافاصله بعد از حلقه تموم می‌شه و ممکنه بعضی Threadها نیمه‌کاره بمونن. </span>|

</div>

**نتیجه اجرا:** چند تا `RuntimeError` می‌بینی، بعضی تسک‌ها گم می‌شن، هیچ لاگ و وضعیتی نداری.

---

### قدم ۵: تأیید موفقیت پروژه

قبل از رفتن به بخش بعد، مطمئن شو:

<div align='right' dir='rtl'>

<span dir='rtl'>• [ ] `python sync_send.py` ← حدود ۱۰ ثانیه</span> <br>
<span dir='rtl'>• [ ] `python async_send.py` ← حدود ۲ ثانیه</span> <br>
<span dir='rtl'>• [ ] `python async_problems.py` ← حداقل یک `RuntimeError` می‌بینی</span> <br>
<span dir='rtl'>• [ ] در `async_problems.py` هیچ‌جا نمی‌فهمی کدوم تسک موفق و کدوم ناموفق بود</span> <br>

</div>

اگه همه تیک خورد ← ✅ **پروژه با موفقیت کار می‌کنه** ← وقت نتیجه‌گیری.

---

## 🧠 بخش ۳: نتیجه‌گیری

<div align='center' dir='rtl'>

| مفهوم | نکته کلیدی |
|-------|-----------|
| <span dir='rtl'>**همزمان (Sync)**</span> |<span dir='rtl'> کند، کاربر منتظر می‌مونه، تجربه بد </span>|
| <span dir='ltr'>**Thread**</span> |<span dir='rtl'> سریع‌تر، ولی بدون پایداری، بدون retry، بدون ردیابی </span>|
| <span dir='rtl'>**صف تسک (Task Queue)**</span> |<span dir='rtl'> راه‌حل حرفه‌ای: پایدار، قابل ردیابی، مقیاس‌پذیر، توزیع‌شده </span>|

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>**Thread این مشکلات رو داره:**</span>

</div>

<div align='right' dir='rtl'>

<span dir='rtl'>• ❌ اگه برنامه کرش کنه، تسک‌های در حال اجرا **گم می‌شن**.</span> <br>
<span dir='rtl'>• ❌ خطای داخل Thread بی‌صدا می‌مونه و کسی خبردار نمی‌شه.</span> <br>
<span dir='rtl'>• ❌ retry خودکار (تلاش مجدد) نداره.</span> <br>
<span dir='rtl'>• ❌ وضعیت تسک‌ها (موفق/ناموفق/در حال اجرا) ذخیره نمی‌شه.</span> <br>
<span dir='rtl'>• ❌ روی چند سرور قابل توزیع نیست.</span> <br>

</div>

پس ما به یه سیستم نیاز داریم که **همه این‌ها رو** حل کنه.
اسمش **Celery** هست و بهترین دوستش **Redis**.

---

## ⏭ جلسه بعد

**درس ۲ — ردیس (Redis) چیست و چگونه می‌تواند به عنوان یک صف عمل کند؟**

<p dir='rtl'>
Redis چیه؟ چرا می‌تونه به عنوان صف عمل کنه؟ و چطور با پایتون باهاش کار کنیم؟
</p>

**قبل از جلسه بعد:** اگه تونستی، پروژه <span dir='ltr'>`01-why-async`</span> رو یه بار دیگه از صفر بساز و کدهاش رو خودت تایپ کن (کپی نکن). این کار باعث می‌شه مطالب عمیقاً توی ذهنت جا بگیره.
