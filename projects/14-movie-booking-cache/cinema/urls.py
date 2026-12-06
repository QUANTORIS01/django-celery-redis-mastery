from django.urls import path
from . import views

urlpatterns = [
    path("", views.movie_list, name="movie_list"),
    path("movies/<int:movie_id>/", views.movie_detail, name="movie_detail"),
    path("movies/<int:movie_id>/edit/", views.movie_edit, name="movie_edit"),
    path("shows/<int:show_id>/", views.show_detail, name="show_detail"),
    path("cache/stats/", views.cache_stats, name="cache_stats"),
]
