from django.core.cache import cache, caches
from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.cache import cache_page
from django.views.decorators.vary import vary_on_cookie

from .models import Article


ARTICLE_CACHE_TTL = 300   # 5 minutes
LIST_CACHE_TTL = 60       # 1 minutes


def _article_cache_key(article_id):
    return f"article:detail:{article_id}"


# ===== 1) @cache_page — Caching the entire view =====
@cache_page(LIST_CACHE_TTL)
def article_list(request):
    articles = Article.objects.all()[:20]
    return render(request, "news/list.html", {"articles": articles})


# ===== 2) Low-level cache — Manual caching with cache.get/set =====
def article_detail(request, article_id):
    cache_key = _article_cache_key(article_id)

    cached = cache.get(cache_key)
    if cached:
        source = "cache"
        article_data = cached
    else:
        article = get_object_or_404(Article, id=article_id)
        article.view_count += 1
        article.save(update_fields=["view_count"])

        article_data = {
            "id": article.id,
            "title": article.title,
            "body": article.body,
            "category": article.category,
            "view_count": article.view_count,
            "updated_at": article.updated_at.isoformat(),
        }
        cache.set(cache_key, article_data, timeout=ARTICLE_CACHE_TTL)
        source = "database"

    if request.headers.get("Accept") == "application/json":
        return JsonResponse({"source": source, **article_data})

    return render(request, "news/detail.html", {
        "article": article_data,
        "source": source,
        "ttl": ARTICLE_CACHE_TTL,
    })


# ===== 3) Cache Invalidation via Versioning =====
def article_edit(request, article_id):
    article = get_object_or_404(Article, id=article_id)

    if request.method == "POST":
        article.title = request.POST.get("title", article.title)
        article.body = request.POST.get("body", article.body)
        article.save()

        # Clear the cache for this article
        cache.delete(_article_cache_key(article.id))

        return redirect("detail", article_id=article.id)

    return render(request, "news/detail.html", {
        "article": {
            "id": article.id,
            "title": article.title,
            "body": article.body,
            "category": article.category,
            "view_count": article.view_count,
            "updated_at": article.updated_at.isoformat(),
        },
        "source": "database (edit mode)",
        "ttl": ARTICLE_CACHE_TTL,
        "edit_mode": True,
    })


# ===== 4) Cache Stats — Displaying the status of two backends =====
def cache_stats(request):
    stats = {}

    for alias in ["default", "local"]:
        c = caches[alias]
        c.set("ping", "pong", timeout=10)
        stats[alias] = {
            "backend": str(type(c)),
            "ping_result": c.get("ping"),
        }

    try:
        import redis
        r = redis.Redis(host="127.0.0.1", port=6379, db=2, decode_responses=True)
        r.ping()
        keys = r.keys("newsapp:*")
        stats["redis"] = {
            "connected": True,
            "key_count": len(keys),
            "sample_keys": keys[:10],
        }
    except Exception as e:
        stats["redis"] = {"connected": False, "error": str(e)}

    return render(request, "news/cache_stats.html", {"stats": stats})
