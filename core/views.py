from django.conf import settings
from django.contrib import messages
from django.core.mail import send_mail
from django.http import JsonResponse
from django.views.generic import DetailView, FormView, ListView, TemplateView
from types import SimpleNamespace

from .forms import ContactForm
from .models import Education, Experience, Profile, Project, Service, Skill


class SiteContextMixin:
    """Provide the owner profile to templates without a context processor."""

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['site_profile'] = Profile.objects.first()
        return context


class HomeView(SiteContextMixin, TemplateView):
    template_name = 'core/home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['profile'] = Profile.load()
        context['featured_projects'] = Project.objects.filter(featured=True)[:3]
        context['skills'] = Skill.objects.all()[:8]
        context['services'] = Service.objects.all()[:3]
        context['experiences'] = Experience.objects.all()
        context['education'] = Education.objects.all()
        context['recent_experience'] = Experience.objects.all()[:3]
        context['stats'] = {
            'projects': Project.objects.count(),
            'skills': Skill.objects.count(),
            'experience': Experience.objects.count(),
        }
        return context


class AboutView(SiteContextMixin, TemplateView):
    template_name = 'core/about.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['profile'] = Profile.load()
        context['skills'] = Skill.objects.all()
        context['experiences'] = Experience.objects.all()
        context['education'] = Education.objects.all()
        context['services'] = Service.objects.all()
        return context


class ProjectListView(SiteContextMixin, ListView):
    model = Project
    template_name = 'core/projects.html'
    context_object_name = 'projects'
    paginate_by = 6

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Project.objects.values_list('category', flat=True).distinct()
        context['active_category'] = self.request.GET.get('category', '')
        # Manually written default projects shown in the projects section,
        # each with its own image from the media folder.
        context['default_projects'] = [
            SimpleNamespace(
                title='Subway Dash 3D',
                slug='subway-suffer-game',
                summary='Subway suffer game — an endless subway runner built with Django, Three.js and plain JavaScript: dodge trains, jump barriers and chase the high score.',
                category='Game',
                featured=True,
                technologies=['django', 'Python', 'CSS', 'JS'],
                github_url='',
                live_url='https://suyoggame.onrender.com/',
                image=SimpleNamespace(url='/media/projects/Screenshot_2026-12-03_130328.png'),
            ),
            SimpleNamespace(
                title='Portfolio CMS',
                slug='portfolio-cms',
                summary='A Django-powered portfolio with a full admin content manager.',
                category='Web App',
                featured=True,
                technologies=['Django', 'Python', 'HTML', 'CSS'],
                github_url='https://github.com/suyogpantha',
                live_url='https://suyogportfolio.pythonanywhere.com/',
                image=SimpleNamespace(url='/media/projects/portfolio-cms.png'),
            ),
            SimpleNamespace(
                title='Restaurant',
                slug='restaurant',
                summary='A restaurant site with menus, reservations and admin-managed dishes.',
                category='Restaurant',
                featured=True,
                technologies=['Django', 'Python', 'HTML', 'CSS'],
                github_url='https://github.com/suyogpantha',
                live_url='https://suyog.pythonanywhere.com/',
                image=SimpleNamespace(url='/media/projects/restaurant.png'),
            ),
            SimpleNamespace(
                title='Shop Front',
                slug='shop-front',
                summary='A simple product catalogue with browsing and order history.',
                category='E-commerce',
                featured=True,
                technologies=['Django', 'HTML', 'CSS'],
                github_url='https://github.com/suyogpantha',
                live_url='https://suyog15.onrender.com/',
                image=SimpleNamespace(url='/media/projects/shop-front.png'),
            ),
            SimpleNamespace(
                title='Weather Dashboard',
                slug='weather-dashboard',
                summary='Live weather reports in a clean, responsive Django interface.',
                category='Dashboard',
                featured=True,
                technologies=['Django', 'Python', 'HTML', 'CSS'],
                github_url='https://github.com/suyogpantha',
                live_url='https://suyogweather.pythonanywhere.com/',
                image=SimpleNamespace(url='/media/projects/weather-dashboard-screenshot.png'),
            ),
        ]
        return context

    def get_queryset(self):
        queryset = super().get_queryset().order_by('-featured', 'pk')
        category = self.request.GET.get('category')
        if category:
            queryset = queryset.filter(category__iexact=category)
        return queryset


class ProjectDetailView(SiteContextMixin, DetailView):
    model = Project
    template_name = 'core/project_detail.html'
    context_object_name = 'project'


class ContactView(SiteContextMixin, FormView):
    template_name = 'core/contact.html'
    form_class = ContactForm
    success_url = '/contact/'

    def form_valid(self, form):
        message = form.save()
        try:
            send_mail(
                subject=f'Portfolio contact: {message.subject or message.name}',
                message=f'From: {message.name} <{message.email}>\n\n{message.body}',
                from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'portfolio@example.com'),
                recipient_list=[Profile.load().email],
                fail_silently=True,
            )
        except Exception:
            pass
        messages.success(self.request, 'Thanks! Your message has been sent.')
        return super().form_valid(form)


def project_api(request):
    """Small JSON endpoint that exposes public project data."""
    projects = [
        {
            'id': project.pk,
            'title': project.title,
            'slug': project.slug,
            'summary': project.summary,
            'category': project.category,
            'technologies': project.technology_list,
            'github_url': project.github_url,
            'live_url': project.live_url,
        }
        for project in Project.objects.all()
    ]
    return JsonResponse({'count': len(projects), 'projects': projects})
