from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("events/create/", views.create_event, name="create_event"),
    path("json/", views.events_json, name="events_json"),
]
