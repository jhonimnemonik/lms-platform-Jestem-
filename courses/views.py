from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Course, Lesson, Enrollment


def course_list(request):
    courses = Course.objects.filter(is_published=True)
    return render(request, "courses/course_list.html", {"courses": courses})


@login_required
def course_detail(request, pk):
    course = get_object_or_404(Course, pk=pk, is_published=True)

    has_access = Enrollment.objects.filter(
        user=request.user,
        course=course,
        active=True
    ).exists()

    return render(request, "courses/course_detail.html", {
        "course": course,
        "has_access": has_access
    })


@login_required
def lesson_detail(request, course_pk, lesson_pk):
    course = get_object_or_404(Course, pk=course_pk, is_published=True)
    lesson = get_object_or_404(Lesson, pk=lesson_pk, course=course)

    has_access = Enrollment.objects.filter(
        user=request.user,
        course=course,
        active=True
    ).exists()

    if not has_access:
        return render(request, "courses/no_access.html")

    return render(request, "courses/lesson_detail.html", {
        "lesson": lesson
    })
