"""
Read-only queries for courses app.
"""
from .models import Course, Lesson, Enrollment, LessonProgress


def get_published_courses():
    """Return all published courses."""
    return Course.objects.filter(is_published=True)


def get_course_by_pk(pk, published_only=True):
    """Get course by primary key. Optionally filter by is_published."""
    qs = Course.objects.filter(pk=pk)
    if published_only:
        qs = qs.filter(is_published=True)
    return qs.first()


def get_course_by_slug(slug, published_only=True):
    """Get course by slug. Optionally filter by is_published."""
    qs = Course.objects.filter(slug=slug)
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


def get_lesson_progress(user, lesson):
    """Get progress record for user and lesson."""
    return LessonProgress.objects.filter(user=user, lesson=lesson).first()


def get_user_course_progress(user, course):
    """Get count of completed lessons for user in course."""
    lesson_ids = course.lessons.values_list('pk', flat=True)
    return LessonProgress.objects.filter(
        user=user,
        lesson_id__in=lesson_ids,
        completed_at__isnull=False
    ).count()


def get_course_completion_percent(user, course):
    """Return completion percentage (0-100) for user in course."""
    total = course.lessons.count()
    if total == 0:
        return 100
    completed = get_user_course_progress(user, course)
    return int(100 * completed / total)
