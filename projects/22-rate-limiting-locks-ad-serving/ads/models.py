"""Ad serving domain models."""

from decimal import Decimal

from django.conf import settings
from django.db import models


class Ad(models.Model):
    """An advertisement campaign."""

    class AdType(models.TextChoices):
        BANNER = "banner", "Banner"
        PRE_ROLL = "pre_roll", "Pre-roll video"
        MID_ROLL = "mid_roll", "Mid-roll video"
        AUDIO = "audio", "Audio"
        INTERSTITIAL = "interstitial", "Interstitial"
        NATIVE = "native", "Native"

    class Placement(models.TextChoices):
        HOME = "home", "Home (top)"
        HOME_MID = "home_mid", "Home (middle)"
        HOME_BOTTOM = "home_bottom", "Home (bottom)"
        BLOG = "blog", "Blog (middle native)"
        BLOG_TOP = "blog_top", "Blog (top)"
        BLOG_SIDEBAR = "blog_sidebar", "Blog (sidebar)"
        BLOG_FOOTER = "blog_footer", "Blog (footer)"
        VIDEO = "video", "Video player"
        AUDIO = "audio", "Audio player"
        APP = "app", "Mobile app"

    title = models.CharField(max_length=200)
    advertiser = models.CharField(max_length=200)
    ad_type = models.CharField(max_length=16, choices=AdType.choices)
    placement = models.CharField(max_length=16, choices=Placement.choices)

    target_url = models.URLField()
    image = models.FileField(upload_to="ads/creatives/", blank=True)
    media_file = models.FileField(upload_to="ads/media/", blank=True)
    media_url = models.URLField(
        blank=True,
        help_text="External media URL (image/video/audio). Used when no uploaded file exists.",
    )

    # Video / audio behaviour
    duration_seconds = models.PositiveIntegerField(default=0)
    skip_after_seconds = models.PositiveIntegerField(default=0)

    # Budget and pricing
    budget_total = models.DecimalField(max_digits=12, decimal_places=4, default=0)
    budget_spent = models.DecimalField(max_digits=12, decimal_places=4, default=0)
    cpm = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    cpc = models.DecimalField(max_digits=8, decimal_places=2, default=0)

    # Caps
    daily_cap = models.PositiveIntegerField(default=0)       # 0 = unlimited
    total_cap = models.PositiveIntegerField(default=0)       # 0 = unlimited
    frequency_cap = models.PositiveIntegerField(default=3)
    frequency_window_seconds = models.PositiveIntegerField(default=3600)

    is_active = models.BooleanField(default=True)
    starts_at = models.DateTimeField(null=True, blank=True)
    ends_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["placement", "is_active"]),
            models.Index(fields=["ad_type", "is_active"]),
        ]

    def __str__(self):
        return f"{self.title} ({self.ad_type}, {self.placement})"

    @property
    def cost_per_impression(self) -> Decimal:
        """CPM is cost per 1000 impressions."""
        return (self.cpm / Decimal("1000")).quantize(Decimal("0.0001"))

    @property
    def remaining_budget(self):
        if self.budget_total <= 0:
            return None
        return max(Decimal("0"), self.budget_total - self.budget_spent)


class AdImpression(models.Model):
    """One served ad impression."""

    ad = models.ForeignKey(Ad, on_delete=models.CASCADE, related_name="impressions")
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="ad_impressions",
    )
    session_key = models.CharField(max_length=64, blank=True, db_index=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)

    placement = models.CharField(max_length=16, choices=Ad.Placement.choices)
    ad_type = models.CharField(max_length=16, choices=Ad.AdType.choices)

    cost = models.DecimalField(max_digits=10, decimal_places=4, default=0)

    clicked = models.BooleanField(default=False)
    clicked_at = models.DateTimeField(null=True, blank=True)
    skipped = models.BooleanField(default=False)
    completed = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["ad", "created_at"]),
            models.Index(fields=["placement", "created_at"]),
        ]

    def __str__(self):
        return f"Impression #{self.id} for ad #{self.ad_id}"


class DailyAdStat(models.Model):
    """Pre-aggregated daily stats per ad (populated by Beat)."""

    ad = models.ForeignKey(Ad, on_delete=models.CASCADE, related_name="daily_stats")
    date = models.DateField(db_index=True)
    impressions = models.PositiveIntegerField(default=0)
    clicks = models.PositiveIntegerField(default=0)
    skips = models.PositiveIntegerField(default=0)
    completions = models.PositiveIntegerField(default=0)
    revenue = models.DecimalField(max_digits=12, decimal_places=4, default=0)

    class Meta:
        unique_together = ("ad", "date")
        ordering = ["-date"]

    def __str__(self):
        return f"{self.ad.title} on {self.date}"
