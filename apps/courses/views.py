from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required

from .models import Course, Lesson
from .selectors import (
    get_published_courses,
    get_course_by_slug,
    user_has_course_access,
    get_lesson_progress,
    get_course_completion_percent,
)


def _get_course(pk=None, slug=None, published_only=True):
    """Resolve course by pk or slug."""
    if slug:
        return get_object_or_404(Course, slug=slug, is_published=published_only)
    return get_object_or_404(Course, pk=pk, is_published=published_only)


def course_list(request):
    courses = get_published_courses()
    return render(request, "courses/course_list.html", {"courses": courses})


@login_required
def course_detail(request, pk=None, slug=None):
    course = _get_course(pk=pk, slug=slug)
    has_access = user_has_course_access(request.user, course)
    completion_percent = get_course_completion_percent(request.user, course) if has_access else 0
    return render(request, "courses/course_detail.html", {
        "course": course,
        "has_access": has_access,
        "completion_percent": completion_percent,
    })


@login_required
def lesson_detail(request, course_pk=None, course_slug=None, lesson_pk=None):
    course = _get_course(pk=course_pk, slug=course_slug)
    lesson = get_object_or_404(Lesson, pk=lesson_pk, course=course)
    has_access = user_has_course_access(request.user, course)

    if not has_access and not lesson.is_preview:
        return render(request, "courses/no_access.html")

    progress = get_lesson_progress(request.user, lesson) if request.user.is_authenticated else None
    return render(request, "courses/lesson_detail.html", {
        "lesson": lesson,
        "course": course,
        "progress": progress,
    })
