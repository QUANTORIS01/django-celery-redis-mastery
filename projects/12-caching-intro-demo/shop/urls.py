from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("api/products/no-cache/", views.products_without_cache, name="no_cache"),
    path("api/products/with-cache/", views.products_with_cache, name="with_cache"),
    path("api/cache/clear/", views.clear_cache, name="clear_cache"),
]
