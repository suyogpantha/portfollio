from datetime import date

from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .models import Education, Experience, Message, Profile, Project, Skill


class PortfolioTests(TestCase):
    def setUp(self):
        call_command('seed_portfolio', verbosity=0)

    def test_public_pages_load(self):
        for name in ('home', 'about', 'projects', 'contact'):
            response = self.client.get(reverse(f'core:{name}'))
            self.assertEqual(response.status_code, 200)

    def test_project_detail(self):
        project = Project.objects.first()
        response = self.client.get(reverse('core:project_detail', args=[project.slug]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, project.title)

    def test_seed_creates_single_profile(self):
        self.assertEqual(Profile.objects.count(), 1)

    def test_contact_form_saves_message(self):
        response = self.client.post(
            reverse('core:contact'),
            {
                'name': 'Jane',
                'email': 'jane@example.com',
                'subject': 'Hello',
                'body': 'I would like to work with you on a project.',
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Message.objects.filter(email='jane@example.com').exists())

    def test_project_api(self):
        response = self.client.get(reverse('core:project_api'))
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['count'], Project.objects.count())

    def test_seed_populates_profile_and_education(self):
        profile = Profile.load()
        self.assertEqual(profile.name, 'Suyog')
        self.assertEqual(profile.phone, '9841119564')
        education = Education.objects.get(school='Soft Yatri')
        self.assertEqual(education.degree, 'Django with Python')
        self.assertEqual(education.start_date, date(2026, 1, 1))
        self.assertEqual(education.end_date, date(2026, 4, 30))

        senior = Experience.objects.get(role='Senior Developer')
        self.assertEqual(senior.start_date, date(2026, 1, 1))
        self.assertTrue(senior.current)

        backend = Experience.objects.get(role='Backend Developer')
        self.assertEqual(backend.start_date, date(2026, 1, 1))
        self.assertEqual(backend.end_date, date(2026, 4, 30))

    def test_pages_have_no_javascript(self):
        response = self.client.get(reverse('core:home'))
        self.assertNotContains(response, '<script')

    def test_images_are_attached(self):
        profile = Profile.load()
        self.assertTrue(profile.avatar.name.endswith('suyog-profile.jpg'))
        self.assertTrue(Project.objects.exclude(image='').exists())
        self.assertTrue(
            Project.objects.get(title='Restaurant').image.name.endswith('restaurant.png')
        )
        self.assertTrue(
            Project.objects.get(title='Weather Dashboard').image.name.endswith('weather-dashboard-screenshot.png')
        )

    def test_project_live_links(self):
        weather = Project.objects.get(title='Weather Dashboard')
        self.assertEqual(weather.live_url, 'https://suyogweather.pythonanywhere.com/')
        self.assertTrue(weather.featured)

        restaurant = Project.objects.get(title='Restaurant')
        self.assertEqual(restaurant.live_url, 'https://suyog.pythonanywhere.com/')

        portfolio = Project.objects.get(title='Portfolio CMS')
        self.assertEqual(portfolio.live_url, '')

    def test_projects_exclude_unwanted_technologies(self):
        technologies = ' '.join(
            Project.objects.values_list('technologies', flat=True)
        ).lower()
        for unwanted in ('javascript', 'stripe', 'chart.js', 'postgresql'):
            self.assertNotIn(unwanted, technologies)
        self.assertTrue(Project.objects.filter(title='Restaurant').exists())
        self.assertFalse(Skill.objects.filter(name__in=['PostgreSQL', 'JavaScript']).exists())
