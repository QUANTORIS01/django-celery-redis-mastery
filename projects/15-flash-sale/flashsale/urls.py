from django.urls import path
from . import views

urlpatterns = [
    path("", views.product_page, name="product_page"),
    path("stock/", views.get_stock, name="get_stock"),
    path("buy/", views.buy, name="buy"),
    path("reset/", views.reset_stock, name="reset"),
]
