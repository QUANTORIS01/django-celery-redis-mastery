"""Seed real ad campaigns with distinct placements and real media URLs."""

from decimal import Decimal

from django.core.management.base import BaseCommand

from ads.models import Ad

GVT = "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample"
AUDIO = "https://www.soundhelix.com/examples/mp3"

ADS = [
    {
        "title": "Summer Sale Banner",
        "advertiser": "Acme Store",
        "ad_type": "banner",
        "placement": "home",
        "target_url": "https://example.com/summer",
        "media_url": "https://picsum.photos/seed/adsummer/1200/300",
        "cpm": Decimal("50.00"),
    },
    {
        "title": "Black Friday Banner",
        "advertiser": "MegaShop",
        "ad_type": "banner",
        "placement": "home",
        "target_url": "https://example.com/blackfriday",
        "media_url": "https://picsum.photos/seed/adblack/1200/300",
        "cpm": Decimal("60.00"),
    },
    {
        "title": "Home Mid Banner",
        "advertiser": "MidAds",
        "ad_type": "banner",
        "placement": "home_mid",
        "target_url": "https://example.com/homemid",
        "media_url": "https://picsum.photos/seed/adhomemid/1200/300",
        "cpm": Decimal("45.00"),
    },
    {
        "title": "Home Bottom Banner",
        "advertiser": "BottomCo",
        "ad_type": "banner",
        "placement": "home_bottom",
        "target_url": "https://example.com/homebot",
        "media_url": "https://picsum.photos/seed/adhomebot/1200/300",
        "cpm": Decimal("40.00"),
    },
    {
        "title": "Native Blog Recommendation",
        "advertiser": "ContentHub",
        "ad_type": "native",
        "placement": "blog",
        "target_url": "https://example.com/blog-native",
        "media_url": "https://picsum.photos/seed/adblognat/600/400",
        "cpm": Decimal("30.00"),
    },
    {
        "title": "Blog Top Banner",
        "advertiser": "ContentHub",
        "ad_type": "banner",
        "placement": "blog_top",
        "target_url": "https://example.com/blog-top",
        "media_url": "https://picsum.photos/seed/adblogtop/1200/200",
        "cpm": Decimal("25.00"),
    },
    {
        "title": "Blog Sidebar Ad",
        "advertiser": "SidebarAds",
        "ad_type": "banner",
        "placement": "blog_sidebar",
        "target_url": "https://example.com/blog-side",
        "media_url": "https://picsum.photos/seed/adblogside/400/600",
        "cpm": Decimal("20.00"),
    },
    {
        "title": "Blog Footer Banner",
        "advertiser": "FooterAds",
        "ad_type": "banner",
        "placement": "blog_footer",
        "target_url": "https://example.com/blog-footer",
        "media_url": "https://picsum.photos/seed/adblogfoot/1200/200",
        "cpm": Decimal("22.00"),
    },
    {
        "title": "Pre-roll Video Ad",
        "advertiser": "VideoCorp",
        "ad_type": "pre_roll",
        "placement": "video",
        "target_url": "https://example.com/pre-roll",
        "media_url": f"{GVT}/ForBiggerBlazes.mp4",
        "duration_seconds": 15,
        "skip_after_seconds": 5,
        "cpm": Decimal("80.00"),
    },
    {
        "title": "Mid-roll Video Ad",
        "advertiser": "StreamAds",
        "ad_type": "mid_roll",
        "placement": "video",
        "target_url": "https://example.com/mid-roll",
        "media_url": f"{GVT}/ForBiggerEscapes.mp4",
        "duration_seconds": 15,
        "skip_after_seconds": 5,
        "cpm": Decimal("70.00"),
    },
    {
        "title": "Audio Podcast Ad",
        "advertiser": "PodcastNetwork",
        "ad_type": "audio",
        "placement": "audio",
        "target_url": "https://example.com/audio-ad",
        "media_url": f"{AUDIO}/SoundHelix-Song-2.mp3",
        "duration_seconds": 20,
        "cpm": Decimal("40.00"),
    },
    {
        "title": "App Interstitial Ad",
        "advertiser": "MobileApps Inc",
        "ad_type": "interstitial",
        "placement": "app",
        "target_url": "https://example.com/app-ad",
        "media_url": f"{GVT}/ForBiggerJoyrides.mp4",
        "duration_seconds": 15,
        "skip_after_seconds": 5,
        "cpm": Decimal("90.00"),
    },
]


class Command(BaseCommand):
    help = "Seed real ad campaigns with distinct placements."

    def handle(self, *args, **options):
        created = updated = 0
        for item in ADS:
            defaults = {k: v for k, v in item.items() if k != "title"}
            defaults.setdefault("budget_total", Decimal("1000.0000"))
            defaults.setdefault("daily_cap", 1000)
            defaults.setdefault("total_cap", 100000)
            defaults.setdefault("frequency_cap", 5)
            defaults.setdefault("frequency_window_seconds", 3600)
            defaults.setdefault("duration_seconds", 0)
            defaults.setdefault("skip_after_seconds", 0)
            defaults["is_active"] = True

            obj, was_created = Ad.objects.update_or_create(
                title=item["title"], defaults=defaults
            )
            if was_created:
                created += 1
            else:
                updated += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded ads: {created} created, {updated} updated."
            )
        )
