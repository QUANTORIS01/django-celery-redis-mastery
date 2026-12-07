import random
import time
import uuid

import redis
from django.conf import settings
from django.core.cache import cache
from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404

from .lua_scripts import (
    DECREMENT_STOCK_LUA,
    ACQUIRE_LOCK_LUA,
    RELEASE_LOCK_LUA,
)
from .models import Product


STOCK_KEY = "product:1:stock"
LOCK_KEY = "product:1:lock"
STOCK_CACHE_TTL = 10


def _redis():
    return redis.Redis.from_url(settings.CACHES["default"]["LOCATION"])


def product_page(request):
    product = get_object_or_404(Product, id=1)
    return render(request, "flashsale/product.html", {"product": product})


def get_stock(request):
    """Cache Stampede demo: without lock, many simultaneous requests hit DB."""
    r = _redis()
    lock_token = str(uuid.uuid4())

    stock = r.get(STOCK_KEY)

    if stock is not None:
        return JsonResponse({
            "stock": int(stock),
            "source": "cache",
        })

    # Cache miss — acquire lock to prevent stampede
    acquired = r.eval(ACQUIRE_LOCK_LUA, 1, LOCK_KEY, lock_token, 5)

    if acquired == 1:
        try:
            # Only this process hits DB
            product = Product.objects.get(id=1)
            r.set(STOCK_KEY, product.stock, ex=STOCK_CACHE_TTL)
            return JsonResponse({
                "stock": product.stock,
                "source": "database (lock holder)",
            })
        finally:
            r.eval(RELEASE_LOCK_LUA, 1, LOCK_KEY, lock_token)

    # Another process holds the lock — wait and retry
    for _ in range(20):
        time.sleep(0.05)
        stock = r.get(STOCK_KEY)
        if stock is not None:
            return JsonResponse({
                "stock": int(stock),
                "source": "cache (after waiting)",
            })

    return JsonResponse({"error": "timeout waiting for lock"}, status=503)


def buy(request):
    """Lua script: atomic check + decrement. No over-selling."""
    r = _redis()

    # Ensure stock key exists (initialize from DB if missing)
    if r.get(STOCK_KEY) is None:
        product = Product.objects.get(id=1)
        r.set(STOCK_KEY, product.stock, ex=STOCK_CACHE_TTL)

    # Atomic decrement via Lua
    new_stock = r.eval(DECREMENT_STOCK_LUA, 1, STOCK_KEY, "0")

    if new_stock == -1:
        return JsonResponse({
            "success": False,
            "message": "Sold out!",
        }, status=409)

    # Update DB (best effort — may lag behind cache)
    Product.objects.filter(id=1, stock__gt=0).update(stock=new_stock)

    return JsonResponse({
        "success": True,
        "message": f"Purchase successful. {new_stock} left.",
        "new_stock": new_stock,
    })


def reset_stock(request):
    """Reset for testing."""
    r = _redis()
    r.delete(STOCK_KEY)
    Product.objects.filter(id=1).update(stock=100)
    return JsonResponse({"status": "ok", "stock": 100})
