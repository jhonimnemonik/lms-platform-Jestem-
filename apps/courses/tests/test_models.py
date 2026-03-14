from django.test import TestCase
from django.urls import reverse

from apps.courses.models import Course, Lesson


class CourseModelTests(TestCase):
    def test_slug_auto_generated(self):
        course = Course.objects.create(title="Hello World", description="D", is_published=True)
        self.assertEqual(course.slug, "hello-world")

    def test_slug_unique_when_duplicates(self):
        Course.objects.create(title="Test", description="D", is_published=True)
        course2 = Course.objects.create(title="Test", description="D", is_published=True)
        self.assertTrue(course2.slug.startswith("test-"))

    def test_get_absolute_url_uses_slug_when_available(self):
        course = Course.objects.create(title="My Course", slug="my-course", description="D", is_published=True)
        url = course.get_absolute_url()
        self.assertIn("my-course", url)
