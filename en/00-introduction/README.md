[🇮🇷 فارسی](/fa/00-introduction/README.md)

# Lesson 0 — Welcome & Course Roadmap

## 👋 What Is This Course?

This is a **fully project-based** course on **Celery** and **Redis** in **Django**.

We start from **zero**:

- First, we understand **why** we need a task queue.
- Then we install and configure **Redis**.
- Then we integrate **Celery** into a Django project.
- Then we build **7 real-world projects**.
- Finally, we **dockerize and deploy** the projects.

**End goal:** after this course, you'll be able to professionally implement any Django project that needs background tasks or caching.

---

## 🎯 Who Is This For?

- Someone who knows **Python** (has written at least one simple project).
- Someone who knows **Django** at a beginner level (models, views, URLs, forms).
- Someone who wants to move slow work (sending emails, image processing, report generation) out of the HTTP response.
- Someone who wants to cache frequently-used data to make the site faster.

**If you're just starting with Python or Django, finish those first.**
This course assumes you know the basics of Python and Django.

---

## 📚 What You'll Learn

By the end of this course:

1. You'll understand **why** and **when** to use a task queue.
2. You'll install and configure **Redis** on any operating system.
3. You'll configure **Celery** in a Django project.
4. You'll write simple, scheduled, chained, and parallel tasks.
5. You'll handle errors, retries, and idempotency.
6. You'll build priority queues and a Dead-Letter Queue.
7. You'll configure **Redis** as a **cache** in Django.
8. You'll manage caching correctly (TTL, invalidation, cache stampede).
9. You'll run and deploy **Celery + Redis** projects with **Docker**.
10. You'll recognize real production challenges (visibility_timeout, single-threaded Redis, scalability).

---

## 🗺️ Course Roadmap

| Chapter | Topic | Lessons |
|---------|-------|---------|
| 1 | Fundamentals & Architecture | 01–05 |
| 2 | Getting Started with Celery in Django | 06–09 |
| 3 | Advanced Celery Concepts | 10–15 |
| 4 | Caching with Redis | 16–19 |
| 5 | Hands-On Projects | 20–27 |
| 6 | Bonus: Docker & Deployment | 28–32 |

---

## 🧰 Prerequisites

### Software

- **Python 3.10** or higher
- **Django 4.x** or **5.x**
- A code editor (VS Code, PyCharm, …)
- **Git** (to clone the repository)

### Knowledge

- Python basics (variables, functions, classes, lists, dicts)
- Django basics (models, views, URLs, migrations)
- Terminal basics (cd, ls, running commands)

**If you're missing one of these, don't worry.**
In the early lessons, we'll explain everything you need in **very simple language**.

---

## 🗂️ Repository Structure

```
django-celery-redis-mastery/
├── fa/           ← Persian lesson docs
├── en/           ← English lesson docs
├── projects/     ← Hands-on projects (code + bilingual READMEs)
└── deployment/   ← Deployment & Docker guides
```

**Important:** each project's number matches the lesson number it belongs to.
For example, project `projects/01-why-async/` pairs with lesson `01-why-task-queue`.

---

## 🧭 How Each Lesson Is Structured

Every lesson has 4 parts:

1. **Concept explanation** — plain language, everyday examples.
2. **Hands-on project** — step by step, with **line-by-line code explanation**.
3. **Run and verify** — a success checklist.
4. **Summary and connection to the next lesson.**

Project code lives in `projects/XX-.../`.
Lesson docs live in `fa/XX-.../README.md` and `en/XX-.../README.md`.

---

## 🚀 How to Use This Repository

1. Clone the repository:

   ```bash
   git clone https://github.com/QUANTORIS01/django-celery-redis-mastery.git
   cd django-celery-redis-mastery
   ```

2. Open `en/01-why-task-queue/README.md` (or the Persian version `fa/01-why-task-queue/README.md`).
3. Read the lessons **in order** and build the projects **yourself**.
4. For each project, read `README.md` (or `README.fa.md`) first, then type the code.
5. Pass the **success checklist** before moving to the next lesson.

**A key tip:** do **not** copy-paste the code. **Type it yourself.** This makes the concepts stick.

---

## ❌ What This Course Is Not

- ❌ Not a Python from scratch course.
- ❌ Not a Django from scratch course.
- ❌ Not the official Celery / Redis reference. (We focus on **practical use**.)
- ❌ Not a FastAPI course. (A FastAPI version will be created later.)

---

## ⚡ Quick Start (one-line summary)

```text
1. Lesson 0 (this file) → Lesson 1 → ...
2. Per lesson: read the project README → type the code → run it → check the list → next lesson.
3. At the end: dockerize and deploy the projects.
```

---

## ⏭ Ready?

Go to **Lesson 1 — Why Do We Need a Task Queue?** (`en/01-why-task-queue/README.md`) and let's build the first project together. 🚀
