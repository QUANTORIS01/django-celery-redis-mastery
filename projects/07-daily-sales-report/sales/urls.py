from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("trigger-report/", views.trigger_report, name="trigger_report"),
]
