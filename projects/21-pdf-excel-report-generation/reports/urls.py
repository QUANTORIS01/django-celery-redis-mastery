from django.urls import path

from . import api, views

app_name = "reports"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("requests/create/", views.create, name="create"),
    path("requests/<int:request_id>/", views.detail, name="detail"),
    path("requests/<int:request_id>/download/", views.download, name="download"),
    path("api/requests/<int:request_id>/status/", api.api_status, name="api_status"),
]
