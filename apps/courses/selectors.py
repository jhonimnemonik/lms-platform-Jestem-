"""
Read-only queries for courses app.
"""
from .models import Course, Lesson, Enrollment


def get_published_courses():
    """Return all published courses."""
    return Course.objects.filter(is_published=True)


def get_course_by_pk(pk, published_only=True):
    """Get course by primary key. Optionally filter by is_published."""
    qs = Course.objects.filter(pk=pk)
    if published_only:
        qs = qs.filter(is_published=True)
    return qs.first()


def get_lesson_by_pk(lesson_pk, course):
    """Get lesson by pk within a course."""
    return Lesson.objects.filter(pk=lesson_pk, course=course).first()


def user_has_course_access(user, course):
    """Check if user has active enrollment for the course."""
    return Enrollment.objects.filter(
        user=user,
        course=course,
        active=True
    ).exists()
