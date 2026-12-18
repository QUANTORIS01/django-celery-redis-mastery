"""Custom dashboards: student, teacher, course detail, enrollment."""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.decorators import role_required

from .forms import ReminderForm
from .models import Course, EmailReminder, Enrollment, Lesson
from .services import stats


@role_required("student", "teacher")
def dashboard(request):
    """Student dashboard: enrolled courses + upcoming deadlines."""
    enrollments = Enrollment.objects.filter(student=request.user).select_related("course")
    upcoming_lessons = Lesson.objects.filter(
        course__in=[e.course for e in enrollments],
        deadline_at__gte=timezone.now(),
        is_published=True,
    ).select_related("course").order_by("deadline_at")[:10]

    return render(
        request,
        "lms/student_dashboard.html",
        {"enrollments": enrollments, "upcoming_lessons": upcoming_lessons},
    )


@role_required("teacher")
def teacher_dashboard(request):
    """Teacher dashboard: own courses + all reminders across them."""
    courses = Course.objects.filter(instructor=request.user)
    reminders = EmailReminder.objects.filter(
        lesson__course__instructor=request.user
    ).select_related("lesson__course").order_by("send_at")

    return render(
        request,
        "lms/teacher_dashboard.html",
        {"courses": courses, "reminders": reminders},
    )


@role_required("teacher")
def lesson_reminders(request, lesson_id: int):
    """Create + list reminders for a specific lesson (only own lessons)."""
    lesson = get_object_or_404(Lesson, pk=lesson_id, course__instructor=request.user)

    if request.method == "POST":
        form = ReminderForm(request.POST)
        if form.is_valid():
            reminder = form.save(commit=False)
            reminder.lesson = lesson
            reminder.save()
            messages.success(request, "Reminder scheduled.")
            return redirect("lms:lesson_reminders", lesson_id=lesson.id)
    else:
        form = ReminderForm()

    reminders = lesson.reminders.select_related("lesson").all()
    live_stats = {r.id: stats.get(r.id) for r in reminders if r.status != "pending"}

    return render(
        request,
        "lms/reminder_form.html",
        {
            "lesson": lesson,
            "form": form,
            "reminders": reminders,
            "live_stats": live_stats,
        },
    )


@role_required("student", "teacher")
def course_list(request):
    """Public list of published courses."""
    courses = Course.objects.filter(is_published=True).select_related("instructor")
    enrolled_ids = set(Enrollment.objects.filter(student=request.user).values_list("course_id", flat=True))
    return render(request, "lms/course_list.html", {"courses": courses, "enrolled_ids": enrolled_ids})


@role_required("student", "teacher")
def enroll(request, course_id: int):
    """POST: enroll the current student in a course."""
    if request.method != "POST":
        return redirect("lms:course_list")

    course = get_object_or_404(Course, pk=course_id, is_published=True)
    _, created = Enrollment.objects.get_or_create(student=request.user, course=course)
    if created:
        messages.success(request, f"Enrolled in {course.title}")
    else:
        messages.info(request, "Already enrolled.")
    return redirect("lms:course_list")
