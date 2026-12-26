"""Celery tasks for ad serving."""

import json
from datetime import timedelta
from decimal import Decimal

from celery import shared_task
from django.db.models import Count, Q, Sum
from django.utils import timezone

from .models import AdImpression, DailyAdStat
from .services.redis_client import get_redis


@shared_task
def record_click(impression_id: int) -> str:
    AdImpression.objects.filter(pk=impression_id, clicked=False).update(clicked=True, clicked_at=timezone.now())
    return f"Click recorded for impression {impression_id}"


@shared_task
def aggregate_daily_stats() -> str:
    """Aggregate yesterday's impressions into DailyAdStat."""
    yesterday = timezone.localdate() - timedelta(days=1)

    rows = (
        AdImpression.objects.filter(created_at__date=yesterday)
        .values("ad_id")
        .annotate(
            impressions=Count("id"),
            clicks=Count("id", filter=Q(clicked=True)),
            skips=Count("id", filter=Q(skipped=True)),
            completions=Count("id", filter=Q(completed=True)),
            revenue=Sum("cost"),
        )
    )

    count = 0
    for row in rows:
        DailyAdStat.objects.update_or_create(
            ad_id=row["ad_id"],
            date=yesterday,
            defaults={
                "impressions": row["impressions"],
                "clicks": row["clicks"],
                "skips": row["skips"],
                "completions": row["completions"],
                "revenue": row["revenue"] or Decimal("0"),
            },
        )
        count += 1

    payload = {"date": str(yesterday), "ads": count}
    get_redis().set("ad:stats:last_aggregation", json.dumps(payload), ex=86400)

    return f"Aggregated {count} ads for {yesterday}"


@shared_task
def cleanup_old_impressions(days: int = 90) -> str:
    cutoff = timezone.now() - timedelta(days=days)
    deleted, _ = AdImpression.objects.filter(created_at__lt=cutoff).delete()
    return f"Deleted {deleted} impressions older than {days} days"
