from django.test import TestCase
from django.contrib.auth import get_user_model

from apps.courses.models import Course, Lesson, Enrollment
from apps.courses.selectors import (
    get_published_courses,
    get_course_by_pk,
    get_course_by_slug,
    user_has_course_access,
    get_course_completion_percent,
)

User = get_user_model()


class GetPublishedCoursesTests(TestCase):
    def test_returns_only_published(self):
        Course.objects.create(title="Published", description="D", is_published=True)
        Course.objects.create(title="Draft", description="D", is_published=False)
        courses = get_published_courses()
        self.assertEqual(courses.count(), 1)
        self.assertEqual(courses.first().title, "Published")


class GetCourseBySlugTests(TestCase):
    def test_returns_course_by_slug(self):
        course = Course.objects.create(title="Test Course", slug="test-course", description="D", is_published=True)
        result = get_course_by_slug("test-course")
        self.assertEqual(result, course)

    def test_returns_none_for_draft(self):
        Course.objects.create(title="Draft", slug="draft", description="D", is_published=False)
        result = get_course_by_slug("draft", published_only=True)
        self.assertIsNone(result)


class UserHasCourseAccessTests(TestCase):
    def test_returns_true_when_enrolled(self):
        user = User.objects.create_user(email="u@t.com", password="pass")
        course = Course.objects.create(title="C", description="D", is_published=True)
        Enrollment.objects.create(user=user, course=course, active=True)
        self.assertTrue(user_has_course_access(user, course))

    def test_returns_false_when_not_enrolled(self):
        user = User.objects.create_user(email="u@t.com", password="pass")
        course = Course.objects.create(title="C", description="D", is_published=True)
        self.assertFalse(user_has_course_access(user, course))
