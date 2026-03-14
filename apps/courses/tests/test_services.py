from django.test import TestCase
from django.contrib.auth import get_user_model

from apps.courses.models import Course, Lesson, Enrollment, LessonProgress
from apps.courses.services import (
    enroll_user_in_course,
    unenroll_user_from_course,
    mark_lesson_complete,
)

User = get_user_model()


class EnrollUserInCourseTests(TestCase):
    def test_creates_enrollment(self):
        user = User.objects.create_user(email="u@t.com", password="pass")
        course = Course.objects.create(title="C", description="D", is_published=True)
        enrollment, created = enroll_user_in_course(user, course)
        self.assertTrue(created)
        self.assertTrue(enrollment.active)
        self.assertEqual(Enrollment.objects.count(), 1)

    def test_reactivates_existing_inactive(self):
        user = User.objects.create_user(email="u@t.com", password="pass")
        course = Course.objects.create(title="C", description="D", is_published=True)
        Enrollment.objects.create(user=user, course=course, active=False)
        enrollment, created = enroll_user_in_course(user, course)
        self.assertFalse(created)
        self.assertTrue(enrollment.active)


class MarkLessonCompleteTests(TestCase):
    def test_creates_progress_and_sets_completed(self):
        user = User.objects.create_user(email="u@t.com", password="pass")
        course = Course.objects.create(title="C", description="D", is_published=True)
        lesson = Lesson.objects.create(course=course, title="L1", order=0)
        progress = mark_lesson_complete(user, lesson)
        self.assertIsNotNone(progress.completed_at)
        self.assertEqual(LessonProgress.objects.count(), 1)
