"""Select and serve an eligible ad safely."""

import random
from decimal import Decimal

from django.db.models import F, Q
from django.utils import timezone

from ..models import Ad, AdImpression
from . import frequency_capper, lock
from .redis_client import get_redis


def get_user_key(request) -> str:
    """Stable key for frequency capping: user id or session key."""
    if request.user.is_authenticated:
        return f"user:{request.user.pk}"

    if not request.session.session_key:
        request.session.save()
    return f"session:{request.session.session_key}"


def _eligible(ad: Ad) -> bool:
    now = timezone.now()

    if not ad.is_active:
        return False
    if ad.starts_at and ad.starts_at > now:
        return False
    if ad.ends_at and ad.ends_at < now:
        return False

    if ad.budget_total > 0 and ad.remaining_budget <= 0:
        return False

    if ad.daily_cap > 0:
        today = timezone.localdate()
        daily_count = AdImpression.objects.filter(ad=ad, created_at__date=today).count()
        if daily_count >= ad.daily_cap:
            return False

    if ad.total_cap > 0:
        if AdImpression.objects.filter(ad=ad).count() >= ad.total_cap:
            return False

    return True


def _reserve_budget(ad: Ad, cost: Decimal) -> bool:
    if ad.budget_total <= 0:
        return True

    updated = Ad.objects.filter(pk=ad.pk, budget_spent__lte=F("budget_total") - cost).update(budget_spent=F("budget_spent") + cost)
    return updated == 1


def _refund_budget(ad: Ad, cost: Decimal) -> None:
    if ad.budget_total <= 0:
        return
    Ad.objects.filter(pk=ad.pk).update(budget_spent=F("budget_spent") - cost)


def _has_media(ad) -> bool:
    return bool(ad.media_url or ad.media_file or ad.image)


def serve_ad(request, placement: str, ad_type: str | None = None):
    """Return (ad, impression) or (None, None) if nothing is servable."""
    now = timezone.now()

    qs = Ad.objects.filter(is_active=True, placement=placement)
    if ad_type:
        qs = qs.filter(ad_type=ad_type)
    qs = qs.filter(Q(starts_at__isnull=True) | Q(starts_at__lte=now))
    qs = qs.filter(Q(ends_at__isnull=True) | Q(ends_at__gte=now))

    candidates = list(qs)
    random.shuffle(candidates)

    user_key = get_user_key(request)

    for ad in candidates:
        if not _has_media(ad):
            continue
        if not _eligible(ad):
            continue

        cost = ad.cost_per_impression
        lock_key = f"ad:serve:{user_key}:{ad.pk}"
        token = lock.acquire(lock_key, 5)
        if token is None:
            continue

        frequency_reserved = False
        budget_reserved = False
        served = False
        try:
            if not frequency_capper.allow(
                user_key, ad.pk, ad.frequency_cap, ad.frequency_window_seconds
            ):
                continue
            frequency_reserved = True

            if not _reserve_budget(ad, cost):
                continue
            budget_reserved = True

            impression = AdImpression.objects.create(
                ad=ad,
                user=request.user if request.user.is_authenticated else None,
                session_key=request.session.session_key,
                ip_address=request.META.get("REMOTE_ADDR"),
                placement=placement,
                ad_type=ad.ad_type,
                cost=cost,
            )
            served = True
            return ad, impression
        finally:
            if frequency_reserved and not served:
                frequency_capper.rollback(user_key, ad.pk)
            if budget_reserved and not served:
                _refund_budget(ad, cost)
            lock.release(lock_key, token)

    return None, None


def record_click(impression_id: int) -> None:
    AdImpression.objects.filter(pk=impression_id, clicked=False).update(clicked=True, clicked_at=timezone.now())
