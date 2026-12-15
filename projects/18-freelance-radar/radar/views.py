"""User-facing views: dashboard and post redirect."""

from django.contrib.auth.decorators import login_required
from django.http import HttpResponseBadRequest, HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_GET

from .models import Match, RawPost


@login_required
@require_GET
def dashboard(request):
    """List posts matched to the current user."""
    matches = (
        Match.objects.filter(user=request.user)
        .select_related("post", "post__source")
        .prefetch_related("post__skills_required")
        .order_by("-score", "-created_at")[:50]
    )
    return render(request, "radar/dashboard.html", {"matches": matches})


@login_required
@require_GET
def go(request, post_id: int):
    """Redirect to the original post URL on the source site."""
    post = get_object_or_404(RawPost, pk=post_id)
    if not post.url:
        return HttpResponseBadRequest("Post has no URL.")
    return HttpResponseRedirect(post.url)
