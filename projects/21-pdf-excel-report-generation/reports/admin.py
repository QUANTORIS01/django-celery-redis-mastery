from django.contrib import admin

from .models import GeneratedReport, ReportRequest


@admin.register(ReportRequest)
class ReportRequestAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "report_type", "format", "status", "created_at", "finished_at")
    list_filter = ("status", "report_type", "format")
    search_fields = ("user__username",)


@admin.register(GeneratedReport)
class GeneratedReportAdmin(admin.ModelAdmin):
    list_display = ("id", "request", "filename", "file_size", "created_at")
    search_fields = ("filename",)
