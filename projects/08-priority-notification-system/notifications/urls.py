from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("json/", views.notifications_json, name="notifications_json"),
]
