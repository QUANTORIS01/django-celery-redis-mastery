from django.contrib import admin

from .models import Ad, AdImpression


@admin.register(Ad)
class AdAdmin(admin.ModelAdmin):
    list_display = (
        "id", "title", "advertiser", "ad_type", "placement", "is_active",
        "remaining_budget_display", "daily_cap", "frequency_cap", "created_at"
    )
    list_filter = ("ad_type", "placement", "is_active")
    search_fields = ("title", "advertiser")
    actions = ["activate_ads", "deactivate_ads"]

    @admin.display(description="Remaining budget")
    def remaining_budget_display(self, obj):
        if obj.remaining_budget is None:
            return "Unlimited"
        return obj.remaining_budget

    @admin.action(description="Activate selected ads")
    def activate_ads(self, request, queryset):
        queryset.update(is_active=True)

    @admin.action(description="Deactivate selected ads")
    def deactivate_ads(self, request, queryset):
        queryset.update(is_active=False)


@admin.register(AdImpression)
class AdImpressionAdmin(admin.ModelAdmin):
    list_display = ("id", "ad", "user", "placement", "ad_type", "cost", "clicked", "skipped", "completed", "created_at")
    list_filter = ("placement", "ad_type", "clicked", "skipped", "completed")
    search_fields = ("ad__title", "ip_address")
    readonly_fields = ("created_at",)
