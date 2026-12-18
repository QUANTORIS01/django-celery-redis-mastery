from django.urls import path

from . import views

app_name = "lms"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("teacher/", views.teacher_dashboard, name="teacher_dashboard"),
    path("teacher/lessons/<int:lesson_id>/reminders/", views.lesson_reminders, name="lesson_reminders"),
    path("courses/", views.course_list, name="course_list"),
    path("courses/<int:course_id>/enroll/", views.enroll, name="enroll"),
]
