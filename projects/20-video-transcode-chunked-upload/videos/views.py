"""UI views: dashboard, upload page, video detail."""

from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render

from .models import Video


@login_required
def dashboard(request):
    videos = Video.objects.filter(owner=request.user).order_by("-created_at")
    return render(request, "videos/dashboard.html", {"videos": videos})


@login_required
def upload_page(request):
    return render(request, "videos/upload.html")


@login_required
def video_detail(request, video_id):
    video = get_object_or_404(Video, pk=video_id, owner=request.user)
    qualities = video.qualities.all()
    return render(request, "videos/video_detail.html", {"video": video, "qualities": qualities})
