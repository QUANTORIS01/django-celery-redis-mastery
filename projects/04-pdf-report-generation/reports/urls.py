from django.urls import path
from . import views

urlpatterns = [
    path("", views.request_report, name="request_report"),
    path("status/<str:task_id>/", views.report_status, name="report_status"),
    path("status/<str:task_id>/json/", views.task_status_json, name="task_status_json"),
    path("download/<str:filename>/", views.download_report, name="download_report"),
]
