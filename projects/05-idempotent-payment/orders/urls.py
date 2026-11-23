from django.urls import path
from . import views

urlpatterns = [
    path("", views.create_order, name="create_order"),
    path("status/<str:task_id>/", views.order_status, name="order_status"),
    path("status/<str:task_id>/json/", views.task_status_json, name="task_status_json"),
]
