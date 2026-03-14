from django.urls import path
from . import views

urlpatterns = [
    path('', views.course_list, name='course_list'),
    path('<int:pk>/', views.course_detail, name='course_detail'),
    path('s/<slug:slug>/', views.course_detail, name='course_detail_slug'),
    path('<int:course_pk>/lesson/<int:lesson_pk>/', views.lesson_detail, name='lesson_detail'),
    path('s/<slug:course_slug>/lesson/<int:lesson_pk>/', views.lesson_detail, name='lesson_detail_slug'),
]
