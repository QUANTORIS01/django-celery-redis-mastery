[🇮🇷 فارسی](/projects/21-pdf-excel-report-generation/README.fa.md)

# Project 21 — PDF/Excel Report Generation

## 🎯 Purpose

A **SaaS Analytics** mini-project that generates **PDF, Excel, or ZIP reports** asynchronously:

- The user picks a **report type** (Sales / Customers / Inventory), a **format** (PDF / Excel / ZIP), and a **date range**.
- The request is queued as a **Celery task** — the user is not blocked.
- A **progress bar** shows live status via **Redis Hash** + polling.
- When done, the file is stored on disk and a **download button** appears.

**Every `ReportRequest` moves through:** `pending` → `processing` → `ready` (or `failed`).

---

## 📚 Related Lesson

- 🇬🇧 [**Lesson 21 — PDF/Excel Report Generation**](/en/21-pdf-excel-report-generation/README.md)
- 🇮🇷 [<span dir='rtl'>درس ۲۱ — تولید گزارش PDF/Excel</span>](/fa/21-pdf-excel-report-generation/README.md)

---

## 🧠 Why This Project?

### Everyday Story

Imagine a **SaaS analytics dashboard**. A sales manager wants a weekly report:

- She picks "Sales Report, last 30 days, PDF"
- She clicks "Generate"
- **Without Celery:** the browser hangs while the server collects 10,000 rows and renders a PDF (5–15 seconds)
- **With Celery:** the request returns immediately, a progress bar fills, and when ready, a download button appears

### Job-Market Use

Any SaaS / fintech / CRM platform that offers **downloadable reports** uses this pattern:

- **SaaS analytics** — weekly/monthly reports (PDF + Excel)
- **Fintech** — transaction reports, VAT reports, statements
- **CRM** — customer reports, pipeline summaries
- **E-commerce** — sales, inventory, refund reports
- **HR** — payroll reports, attendance summaries

**All share one pattern:** "request → async generation → file storage → download".

---

## 🛠️ What Do We Build?

### Domain Models (`sales/models.py`, `reports/models.py`)

1. **`Order`** (sales app) — source data: customer, product, quantity, price, total, status, created_at
2. **`ReportRequest`** — a user's request: type, format, date range, status, error
3. **`GeneratedReport`** — the generated file: file, filename, file_size

### Celery Tasks (`reports/tasks.py`)

1. **`process_report_request`** — collect data → render file → save → mark `ready`
2. **`cleanup_old_reports`** — Beat every hour, deletes reports older than 7 days

### Redis Services (`reports/services/`)

- **`lock.py`** — `SET NX EX` per request — prevents double-processing
- **`progress.py`** — Redis Hash for live progress (percent, message, status)

### Renderer (`reports/services/renderer.py`)

- **`collect`** — query the DB and build a normalized `{title, columns, rows}` dict
- **`render`** — dispatch to PDF / Excel / ZIP
- **`_render_pdf`** — `reportlab` (pure Python PDF, no system libs)
- **`_render_excel`** — `openpyxl` (Excel with styled header)
- **ZIP** — `zipfile` (both PDF + Excel bundled)

### UI (raw HTML/CSS + vanilla JS)

- **`dashboard.html`** — list of user's report requests
- **`create.html`** — form: report type, format, date range
- **`detail.html`** — progress bar + polling + download button

---

## 📁 Project Structure

```
21-pdf-excel-report-generation/
├── config/
│   ├── __init__.py
│   ├── celery.py
│   ├── settings.py
│   └── urls.py
├── sales/
│   ├── models.py
│   ├── admin.py
│   ├── apps.py
│   ├── management/commands/seed_sales.py
│   └── migrations/
└── reports/
    ├── models.py
    ├── admin.py
    ├── tasks.py
    ├── signals.py
    ├── apps.py
    ├── forms.py
    ├── views.py
    ├── api.py
    ├── urls.py
    ├── services/
    │   ├── redis_client.py
    │   ├── lock.py
    │   ├── progress.py
    │   └── renderer.py
    ├── templates/reports/
    │   ├── base.html
    │   ├── dashboard.html
    │   ├── create.html
    │   └── detail.html
    ├── templates/registration/
    │   └── login.html
    └── static/reports/
        └── reports.css
```

---

## 🧰 Prerequisites

- **Python 3.10+**
- **Django 5.2.8+** (5.0.x breaks with Python 3.14)
- **Redis (Memurai) running on localhost:6379**

```bash
memurai-cli ping
# Expect: PONG
```

---

## 📦 Packages

| Package | Purpose |
|---------|---------|
| `Django>=5.2.8,<5.3` | Web framework |
| `celery==5.4.0` | Task queue |
| `redis>=6.1.0` | Redis client |
| `packaging==24.2` | Version comparison (Celery dep) |
| `reportlab>=4.0.0` | **PDF generation** (pure Python, no system libs) |
| `openpyxl>=3.1.2` | **Excel generation** (XLSX) |

---

## 🚀 How to Run

### Terminal 1 — Setup

```powershell
cd projects/21-pdf-excel-report-generation
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py makemigrations sales reports
python manage.py migrate
python manage.py seed_sales --count 200
python manage.py createsuperuser
python manage.py runserver
```

### Terminal 2 — Worker (⚠️ Windows: `--pool=solo`)

```powershell
celery -A config worker -l info -Q reports,default --pool=solo
```

### Terminal 3 — Beat (optional, for cleanup)

```powershell
celery -A config beat -l info
```

---

## 🧪 Testing

### Test 1 — Sales report (PDF)

1. Log in, go to `/requests/create/`
2. Pick:
   - **Report type:** Sales
   - **Format:** PDF
   - **Date from / to:** last 30 days (pre-filled)
3. Click **Generate**
4. **Expected:** detail page shows progress bar `20% → 60% → 90% → 100%`
5. Worker logs: `Task reports.tasks.process_report_request[...] succeeded: 'Report 1 ready: sales_1.pdf'`
6. **Download** button appears

### Test 2 — Customers report (Excel)

Same flow, but pick **Customers** + **Excel**.
- Worker logs: `Report 2 ready: customers_2.xlsx`
- Download opens an Excel with columns: Customer, Email, Orders, Total Spent

### Test 3 — Inventory report (ZIP)

Pick **Inventory** + **PDF + Excel (ZIP)**.
- Worker logs: `Report 3 ready: inventory_3.zip`
- Download is a ZIP containing both PDF and Excel

### Test 4 — Files on disk

Check `media/reports/`:
- `sales_1.pdf`, `customers_2.xlsx`, `inventory_3.zip`

### Test 5 — Admin

- `/admin/reports/reportrequest/` → status `ready`, `finished_at` filled
- `/admin/reports/generatedreport/` → 3 rows with filenames

### Test 6 — Cleanup (Beat, optional)

Wait for the hourly Beat task:
```
Scheduler: Sending due task cleanup-old-reports-every-hour
```
Any report older than 7 days (`REPORT_CLEANUP_DAYS`) is deleted (file + row).

---

## ✅ Success Checklist

- [ ] `memurai-cli ping` → `PONG`
- [ ] `python manage.py migrate` without errors
- [ ] `seed_sales --count 200` → 200 orders
- [ ] Worker with `--pool=solo`
- [ ] Test 1: Sales PDF → download works
- [ ] Test 2: Customers Excel → download works
- [ ] Test 3: Inventory ZIP → download works (contains 2 files)
- [ ] Test 4: `media/reports/` populated
- [ ] Test 5: Admin shows `ready` requests + generated files
- [ ] Test 6: Beat cleanup runs (optional)

---

## 🧠 Key Concepts

1. **Async file generation** — the user is not blocked while the report is built
2. **Progress in Redis Hash** — `HSET` + `HINCRBY` for live status
3. **Atomic state transition** — `filter(pk=..., status=PENDING).update(status=PROCESSING)` — only one worker wins
4. **Distributed Lock** — `SET NX EX` per request — prevents double-processing
5. **DLQ via signals** — `task_failure` → `reports:dlq` list
6. **Beat cleanup** — automatic deletion of old reports (TTL via Beat)
7. **`FileResponse`** — Django's streaming response for downloads
8. **`post_delete` signal** — file cleanup when the report row is deleted
9. **`reportlab`** — pure-Python PDF generation (no system deps)
10. **`openpyxl`** — XLSX with styled headers
11. **`zipfile`** — bundle PDF + Excel into one ZIP
12. **Retry + `acks_late`** — `autoretry_for=(Exception,)` on the task

---

## ⚠️ Security

| Setting | Current (dev) | Production requirement |
|---------|---------------|------------------------|
| `SECRET_KEY` | Hard-coded | Random secret in `.env` |
| `DEBUG` | `True` | `False` |
| Redis auth | None | Password + `bind 127.0.0.1` |
| `MEDIA_ROOT` | Local disk | S3 / MinIO |
| Report access | `owner`-scoped | Signed URLs + audit log |
| Cleanup | Beat 1h, 7 days | Configurable per tenant |

**Covered in Lessons 28–32 (Deployment).**

---

## ⏭ Next Lesson

**Lesson 22 — Rate Limiting + Locks + Ad Serving**

File: `en/22-rate-limiting-locks-ad-serving/README.md`
