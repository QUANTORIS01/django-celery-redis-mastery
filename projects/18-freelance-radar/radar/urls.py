from django.urls import path

from . import views

app_name = "radar"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("go/<int:post_id>/", views.go, name="go"),
]
