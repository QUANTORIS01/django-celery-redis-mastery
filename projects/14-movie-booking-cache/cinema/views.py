from django.core.cache import cache
from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.cache import cache_page

from .models import Movie, Show


MOVIE_CACHE_TTL = 300
LIST_CACHE_TTL = 60
SEAT_CACHE_TTL = 30


def _movie_key(movie_id):
    return f"movie:detail:{movie_id}"


def _seat_key(show_id):
    return f"show:seats:{show_id}"


@cache_page(LIST_CACHE_TTL)
def movie_list(request):
    movies = Movie.objects.all()
    return render(request, "cinema/movie_list.html", {"movies": movies})


def movie_detail(request, movie_id):
    cache_key = _movie_key(movie_id)
    cached = cache.get(cache_key)

    if cached:
        source = "cache"
        movie_data = cached
    else:
        movie = get_object_or_404(Movie, id=movie_id)
        movie_data = {
            "id": movie.id,
            "title": movie.title,
            "genre": movie.genre,
            "duration_minutes": movie.duration_minutes,
            "description": movie.description,
        }
        cache.set(cache_key, movie_data, timeout=MOVIE_CACHE_TTL)
        source = "database"

    return render(request, "cinema/movie_detail.html", {
        "movie": movie_data,
        "source": source,
        "ttl": MOVIE_CACHE_TTL,
    })


def movie_edit(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)

    if request.method == "POST":
        movie.title = request.POST.get("title", movie.title)
        movie.genre = request.POST.get("genre", movie.genre)
        movie.description = request.POST.get("description", movie.description)
        movie.save()

        cache.delete(_movie_key(movie.id))

        return redirect("movie_detail", movie_id=movie.id)

    return render(request, "cinema/movie_edit.html", {"movie": movie})


def show_detail(request, show_id):
    cache_key = _seat_key(show_id)
    cached = cache.get(cache_key)

    if cached:
        source = "cache"
        show_data = cached
    else:
        show = get_object_or_404(Show, id=show_id)
        show_data = {
            "id": show.id,
            "movie_title": show.movie.title,
            "show_time": show.show_time.isoformat(),
            "total_seats": show.total_seats,
            "available_seats": show.available_seats,
        }
        cache.set(cache_key, show_data, timeout=SEAT_CACHE_TTL)
        source = "database"

    return render(request, "cinema/show_detail.html", {
        "show": show_data,
        "source": source,
        "ttl": SEAT_CACHE_TTL,
    })


def cache_stats(request):
    import redis

    stats = {}
    try:
        r = redis.Redis(host="127.0.0.1", port=6379, db=2, decode_responses=True)

        info = r.info("memory")
        config = r.config_get("maxmemory*")

        stats["memory"] = {
            "used_memory_human": info.get("used_memory_human"),
            "maxmemory_human": info.get("maxmemory_human"),
            "policy": config.get("maxmemory-policy"),
        }

        stats["movie_keys"] = r.keys("cinema:1:movie:*")
        stats["seat_keys"] = r.keys("cinema:1:show:*")
    except Exception as e:
        stats["error"] = str(e)

    return render(request, "cinema/cache_stats.html", {"stats": stats})
