from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("blog/", views.blog, name="blog"),
    path("video/", views.video, name="video"),
    path("audio/", views.audio, name="audio"),
    path("app/", views.app_simulator, name="app_simulator"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("api/ads/serve/<str:placement>/", views.api_serve_ad, name="api_serve_ad"),
    path("api/ads/click/<int:impression_id>/", views.api_click_ad, name="api_click_ad"),
    path("api/ads/skip/<int:impression_id>/", views.api_skip_ad, name="api_skip_ad"),
    path(
        "api/ads/complete/<int:impression_id>/",
        views.api_complete_ad,
        name="api_complete_ad",
    ),
    path(
        "api/ads/premium/subscribe/",
        views.api_subscribe_premium,
        name="api_subscribe_premium",
    ),
    path(
        "api/ads/premium/cancel/",
        views.api_cancel_premium,
        name="api_cancel_premium",
    ),
]
