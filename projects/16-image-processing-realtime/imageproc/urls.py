from django.urls import path
from . import views

urlpatterns = [
    path("", views.upload, name="upload"),
    path("progress/<int:image_id>/", views.progress, name="progress"),
    path("progress/<int:image_id>/json/", views.progress_json, name="progress_json"),
]
