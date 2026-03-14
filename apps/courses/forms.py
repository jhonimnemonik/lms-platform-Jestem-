"""
Forms for courses app.
"""
from django import forms
from .models import Course, Lesson


class CourseForm(forms.ModelForm):
    """Form for creating/editing courses (admin or teacher use)."""

    class Meta:
        model = Course
        fields = ['title', 'slug', 'description', 'price', 'is_published']


class LessonForm(forms.ModelForm):
    """Form for creating/editing lessons."""

    class Meta:
        model = Lesson
        fields = ['title', 'content', 'video_url', 'order', 'duration_minutes', 'is_preview']
