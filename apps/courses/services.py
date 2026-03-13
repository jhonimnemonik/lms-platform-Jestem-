"""
Business logic and write operations for courses app.
"""
from .models import Course, Lesson, Enrollment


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
