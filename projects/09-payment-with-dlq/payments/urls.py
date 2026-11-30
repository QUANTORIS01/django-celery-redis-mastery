from django.urls import path
from . import views

urlpatterns = [
    path("", views.payment_list, name="payment_list"),
    path("create/", views.create_payment, name="create_payment"),
    path("json/", views.payments_json, name="payments_json"),
    path("retry/<int:failed_task_id>/", views.retry_task, name="retry_task"),
]
