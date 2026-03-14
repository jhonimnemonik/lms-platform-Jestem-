"""
Business logic and write operations for courses app.
"""
from django.utils import timezone
from .models import Course, Lesson, Enrollment, LessonProgress


def enroll_user_in_course(user, course):
    """
    Enroll a user in a course. Creates or reactivates enrollment.
    Returns (enrollment, created).
    """
    enrollment, created = Enrollment.objects.get_or_create(
        user=user,
        course=course,
        defaults={'active': True}
    )
    if not created and not enrollment.active:
        enrollment.active = True
        enrollment.save()
    return enrollment, created


def unenroll_user_from_course(user, course):
    """Deactivate user's enrollment in a course."""
    Enrollment.objects.filter(user=user, course=course).update(active=False)


def mark_lesson_complete(user, lesson):
    """Mark lesson as completed for user. Returns LessonProgress."""
    progress, _ = LessonProgress.objects.get_or_create(
        user=user,
        lesson=lesson,
        defaults={'completed_at': timezone.now()}
    )
    if not progress.completed_at:
        progress.completed_at = timezone.now()
        progress.save(update_fields=['completed_at', 'updated_at'])
    return progress


def update_lesson_position(user, lesson, seconds):
    """Update last watched position for video lesson."""
    progress, _ = LessonProgress.objects.get_or_create(
        user=user,
        lesson=lesson,
        defaults={}
    )
    progress.last_position_seconds = max(0, seconds)
    progress.save(update_fields=['last_position_seconds', 'updated_at'])
    return progress
