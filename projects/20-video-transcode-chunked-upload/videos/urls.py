from django.urls import path

from . import api, views

app_name = "videos"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("upload/", views.upload_page, name="upload"),
    path("videos/<int:video_id>/", views.video_detail, name="video_detail"),
    path("api/init/", api.api_init, name="api_init"),
    path("api/<int:video_id>/chunk/", api.api_chunk, name="api_chunk"),
    path("api/<int:video_id>/status/", api.api_status, name="api_status"),
]
