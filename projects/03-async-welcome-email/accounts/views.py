from django.shortcuts import render, redirect
from django.contrib.auth.models import User

from .tasks import send_welcome_email


def signup(request):
    if request.method == "POST":
        email = request.POST.get("email", "").strip()

        if not email:
            return render(request, "accounts/signup.html", {
                "error": "Email is required."
            })

        if User.objects.filter(username=email).exists():
            return render(request, "accounts/signup.html", {
                "error": "This email is already registered. Please use another one."
            })

        user = User.objects.create_user(
            username=email,
            email=email,
            password="temporary-password",
        )

        send_welcome_email.delay(user.email)

        return redirect("signup_success")

    return render(request, "accounts/signup.html")


def signup_success(request):
    return render(request, "accounts/success.html")
