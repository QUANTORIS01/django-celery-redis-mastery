from django.urls import path
from . import views

urlpatterns = [
    path("", views.create_order, name="create_order"),
    path("status/<int:order_id>/", views.order_status, name="order_status"),
    path("status/<int:order_id>/json/", views.order_status_json, name="order_status_json"),
]
