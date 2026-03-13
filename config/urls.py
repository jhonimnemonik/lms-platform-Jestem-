from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path, include

from .views import HomeView, LandingView, DashboardView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', HomeView.as_view(), name='home'),
    path('landing/', LandingView.as_view(), name='landing'),
    path('dashboard/', DashboardView.as_view(), name='dashboard'),
    path('courses/', include('apps.courses.urls')),
    path('login/', auth_views.LoginView.as_view(template_name='core/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='landing'), name='logout'),
    path('accounts/', include('apps.accounts.urls')),
]
