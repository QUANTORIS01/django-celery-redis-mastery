from django.contrib import admin
from django.contrib import admin, messages

from .models import Match, RawPost, Source
from .tasks import scrape_source


@admin.action(description="Run scrape now")
def run_scrape_now(modeladmin, request, queryset):
    """Trigger a scrape for the selected sources via Celery."""
    for source in queryset:
        scrape_source.delay(source.id)
    messages.success(request, f"Queued {queryset.count()} scrape task(s).")


@admin.register(Source)
class SourceAdmin(admin.ModelAdmin):
    list_display = ("name", "kind", "is_active", "schedule_minutes", "last_scraped_at")
    list_filter = ("kind", "is_active")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name", "slug")
    actions = [run_scrape_now]


@admin.register(RawPost)
class RawPostAdmin(admin.ModelAdmin):
    list_display = ("title", "source", "status", "posted_at", "created_at")
    list_filter = ("status", "source")
    search_fields = ("title", "description", "external_id")
    filter_horizontal = ("skills_required",)


@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    list_display = ("user", "post", "score", "created_at")
    list_filter = ("score",)
    search_fields = ("user__username", "post__title")
