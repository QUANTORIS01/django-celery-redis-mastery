import json
import time

import redis
from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import render

from .models import Product


PRODUCT_CACHE_KEY = "products:list:top1000"
CACHE_TTL = 60
DB_HITS_NO_CACHE = "stats:db_hits_no_cache"
DB_HITS_WITH_CACHE = "stats:db_hits_with_cache"

# Simulating latency for a remote database (such as PostgreSQL on another server)
SIMULATED_DB_LATENCY = 0.15  # 150 milliseconds


def get_redis():
    return redis.Redis(
        host="localhost",
        port=6379,
        db=settings.REDIS_CACHE_DB,
        decode_responses=True,
    )


def _fetch_from_db():
    """Simulating a slow query to a remote database."""
    time.sleep(SIMULATED_DB_LATENCY)
    return list(
        Product.objects.values("id", "name", "price", "category")[:1000]
    )


def _serialize(products):
    return [
        {
            "id": p["id"],
            "name": p["name"],
            "price": float(p["price"]),
            "category": p["category"],
        }
        for p in products
    ]


def dashboard(request):
    return render(request, "shop/dashboard.html", {
        "ttl": CACHE_TTL,
        "cache_key": PRODUCT_CACHE_KEY,
    })


def products_without_cache(request):
    try:
        r = get_redis()
        r.ping()
    except redis.ConnectionError:
        return JsonResponse(
            {"error": "Redis not running. Start it with 'memurai-cli ping'."},
            status=500,
        )

    start = time.perf_counter()
    products = _fetch_from_db()
    r.incr(DB_HITS_NO_CACHE)
    elapsed = time.perf_counter() - start

    return JsonResponse({
        "source": "database",
        "count": len(products),
        "elapsed_seconds": round(elapsed, 4),
        "total_db_hits": int(r.get(DB_HITS_NO_CACHE) or 0),
    })


def products_with_cache(request):
    try:
        r = get_redis()
        r.ping()
    except redis.ConnectionError:
        return JsonResponse(
            {"error": "Redis not running. Start it with 'memurai-cli ping'."},
            status=500,
        )

    start = time.perf_counter()

    cached = r.get(PRODUCT_CACHE_KEY)
    if cached:
        serialized = json.loads(cached)
        source = "cache"
    else:
        products = _fetch_from_db()
        serialized = _serialize(products)
        r.setex(PRODUCT_CACHE_KEY, CACHE_TTL, json.dumps(serialized))
        r.incr(DB_HITS_WITH_CACHE)
        source = "database"

    elapsed = time.perf_counter() - start

    return JsonResponse({
        "source": source,
        "count": len(serialized),
        "elapsed_seconds": round(elapsed, 4),
        "total_db_hits": int(r.get(DB_HITS_WITH_CACHE) or 0),
    })


def clear_cache(request):
    try:
        r = get_redis()
        r.delete(PRODUCT_CACHE_KEY)
        return JsonResponse({"status": "ok", "message": "Cache cleared"})
    except redis.ConnectionError:
        return JsonResponse({"error": "Redis not running."}, status=500)
