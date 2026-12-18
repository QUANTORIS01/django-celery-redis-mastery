"""Seed demo data: users, course, enrollment, lesson, a reminder due soon."""

from datetime import timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from accounts.models import UserProfile
from lms.models import Course, EmailReminder, Enrollment, Lesson


class Command(BaseCommand):
    help = "Seed LMS demo data."

    def handle(self, *args, **options):
        # Users
        admin, _ = User.objects.get_or_create(
            username="admin", defaults={"email": "admin@lms.local", "is_superuser": True, "is_staff": True}
        )
        admin.set_password("admin1234")
        admin.save()
        UserProfile.objects.update_or_create(user=admin, defaults={"role": "admin"})

        teacher, _ = User.objects.get_or_create(username="teacher1", defaults={"email": "teacher1@lms.local"})
        teacher.set_password("teacher1234")
        teacher.save()
        UserProfile.objects.update_or_create(user=teacher, defaults={"role": "teacher"})

        student, _ = User.objects.get_or_create(username="student1", defaults={"email": "student1@lms.local"})
        student.set_password("student1234")
        student.save()
        UserProfile.objects.update_or_create(user=student, defaults={"role": "student"})

        # Course + Lesson
        course, _ = Course.objects.update_or_create(
            slug="python-basics",
            defaults={
                "title": "Python Basics",
                "description": "Intro to Python",
                "instructor": teacher,
                "is_published": True,
            },
        )

        deadline = timezone.now() + timedelta(days=7)
        lesson, _ = Lesson.objects.get_or_create(
            course=course,
            title="Lesson 1: Variables",
            defaults={"deadline_at": deadline, "is_published": True},
        )

        # Enrollment
        Enrollment.objects.get_or_create(student=student, course=course)

        # Reminder due in 2 minutes (for testing)
        EmailReminder.objects.get_or_create(
            lesson=lesson,
            name="7 days before",
            defaults={
                "send_at": timezone.now() + timedelta(minutes=2),
                "subject": "Reminder: {{lesson_title}}",
                "body_template": (
                    "Hi {{student_name}},\n\n"
                    "This is a reminder for '{{lesson_title}}' in '{{course_title}}'. "
                    "Deadline: {{deadline}}.\n\nGood luck!"
                ),
                "status": EmailReminder.Status.PENDING,
            },
        )

        self.stdout.write(self.style.SUCCESS("Seeded. Logins: admin/admin1234, teacher1/teacher1234, student1/student1234"))
