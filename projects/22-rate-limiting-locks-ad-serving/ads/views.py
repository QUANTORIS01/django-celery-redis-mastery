"""Views for ad serving, tracking, and admin dashboard."""

import json
from datetime import timedelta

from django.conf import settings
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Count, Q, Sum
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.utils import timezone
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST

from .models import Ad, AdImpression
from .services import ad_selector, rate_limiter

SAMPLE_VIDEO = "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample"
SAMPLE_AUDIO = "https://www.soundhelix.com/examples/mp3"


def _rate_limited(request) -> bool:
    ip = request.META.get("REMOTE_ADDR") or "0.0.0.0"
    return not rate_limiter.allow(
        rate_limiter.ip_key(ip),
        settings.AD_RATE_LIMIT_PER_MINUTE,
        60,
    )


@ensure_csrf_cookie
def home(request):
    return render(request, "ads/home.html")


@ensure_csrf_cookie
def blog(request):
    return render(request, "ads/blog.html")


@ensure_csrf_cookie
def video(request):
    return render(
        request,
        "ads/video.html",
        {
            "content_url": "/media/videos/sample.mp4",
            "mid_roll_at": 10,
        },
    )


@ensure_csrf_cookie
def audio(request):
    return render(
        request,
        "ads/audio.html",
        {"content_url": f"{SAMPLE_AUDIO}/SoundHelix-Song-1.mp3", "mid_roll_at": 20},
    )


@ensure_csrf_cookie
def app_simulator(request):
    return render(
        request,
        "ads/app_simulator.html",
        {"is_premium": request.session.get("is_premium", False)},
    )


@require_POST
def api_subscribe_premium(request):
    request.session["is_premium"] = True
    return JsonResponse({"ok": True, "is_premium": True})


@require_POST
def api_cancel_premium(request):
    request.session.pop("is_premium", None)
    return JsonResponse({"ok": True, "is_premium": False})


def _media_url(ad):
    if ad.media_file:
        return ad.media_file.url
    if ad.image:
        return ad.image.url
    return ad.media_url or ""


def api_serve_ad(request, placement):
    if _rate_limited(request):
        return JsonResponse({"ok": False, "error": "rate_limited"}, status=429)

    ad_type = request.GET.get("ad_type") or None
    ad, impression = ad_selector.serve_ad(request, placement, ad_type)
    if ad is None:
        return JsonResponse({"ok": True, "ad": None})

    return JsonResponse(
        {
            "ok": True,
            "ad": {
                "id": ad.id,
                "title": ad.title,
                "advertiser": ad.advertiser,
                "ad_type": ad.ad_type,
                "placement": ad.placement,
                "media": _media_url(ad),
                "target_url": ad.target_url,
                "duration_seconds": ad.duration_seconds,
                "skip_after_seconds": ad.skip_after_seconds,
            },
            "impression_id": impression.id,
        }
    )


@require_POST
def api_click_ad(request, impression_id: int):
    get_object_or_404(AdImpression, pk=impression_id)
    AdImpression.objects.filter(pk=impression_id, clicked=False).update(
        clicked=True, clicked_at=timezone.now()
    )
    return JsonResponse({"ok": True})


@require_POST
def api_skip_ad(request, impression_id: int):
    AdImpression.objects.filter(pk=impression_id).update(skipped=True)
    return JsonResponse({"ok": True})


@require_POST
def api_complete_ad(request, impression_id: int):
    AdImpression.objects.filter(pk=impression_id).update(completed=True)
    return JsonResponse({"ok": True})


@staff_member_required
def dashboard(request):
    total_impressions = AdImpression.objects.count()
    total_clicks = AdImpression.objects.filter(clicked=True).count()
    total_skips = AdImpression.objects.filter(skipped=True).count()
    total_completions = AdImpression.objects.filter(completed=True).count()
    total_revenue = AdImpression.objects.aggregate(t=Sum("cost"))["t"] or 0
    ctr = (total_clicks / total_impressions * 100) if total_impressions else 0

    ads_stats = (
        Ad.objects.annotate(
            impression_count=Count("impressions"),
            click_count=Count("impressions", filter=Q(impressions__clicked=True)),
            skip_count=Count("impressions", filter=Q(impressions__skipped=True)),
            revenue=Sum("impressions__cost"),
        )
        .order_by("-impression_count")
    )

    today = timezone.localdate()
    days = [today - timedelta(days=i) for i in range(6, -1, -1)]
    labels, imp_series, click_series, rev_series = [], [], [], []
    for d in days:
        qs = AdImpression.objects.filter(created_at__date=d)
        labels.append(d.strftime("%m/%d"))
        imp_series.append(qs.count())
        click_series.append(qs.filter(clicked=True).count())
        rev_series.append(float(qs.aggregate(t=Sum("cost"))["t"] or 0))

    return render(
        request,
        "ads/dashboard.html",
        {
            "total_impressions": total_impressions,
            "total_clicks": total_clicks,
            "total_skips": total_skips,
            "total_completions": total_completions,
            "total_revenue": total_revenue,
            "ctr": round(ctr, 2),
            "ads_stats": ads_stats,
            "chart_labels": json.dumps(labels),
            "chart_impressions": json.dumps(imp_series),
            "chart_clicks": json.dumps(click_series),
            "chart_revenue": json.dumps(rev_series),
        },
    )
