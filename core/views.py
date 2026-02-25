from django.shortcuts import redirect
from django.views import View
from django.views.generic import TemplateView


class HomeView(View):
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('dashboard')
        return redirect('landing')


class LandingView(TemplateView):
    template_name = 'core/landing.html'


class DashboardView(TemplateView):
    template_name = 'core/dashboard.html'
