"""Populate the site with demo content and an admin account.

Run: python manage.py seed_portfolio
"""

from datetime import date

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from core.models import Education, Experience, Profile, Project, Service, Skill

User = get_user_model()


class Command(BaseCommand):
    help = 'Seed the portfolio with example data (safe to run more than once).'

    def handle(self, *args, **options):
        profile = Profile.load()
        profile.name = 'Suyog'
        profile.headline = 'Full-stack Django Developer'
        profile.bio = (
            "Hi, I'm Suyog. I build clean, fast web applications with Django and modern "
            'frontend tools. I care about thoughtful design, readable code and great '
            'user experiences.'
        )
        profile.email = 'suyog@example.com'
        profile.phone = '9841119564'
        profile.location = 'Kathmandu, Nepal'
        profile.github_url = 'https://github.com/suyogpantha'
        profile.linkedin_url = 'https://www.linkedin.com/'
        profile.avatar.name = 'profile/suyog-portrait.webp'
        profile.available_for_hire = True
        profile.save()
        verbose = options['verbosity']
        if verbose:
            self.stdout.write(self.style.SUCCESS('Profile ready.'))

        skills = [
            ('Python', 'language', 90, '🐍', 1),
            ('HTML & CSS', 'language', 85, '🧩', 2),
            ('Django', 'framework', 88, '🎯', 3),
            ('SQLite', 'database', 85, '🗄️', 4),
            ('Git', 'tool', 85, '🔧', 5),
        ]
        Skill.objects.filter(name__in=['PostgreSQL', 'JavaScript', 'React', 'Docker']).delete()
        for name, category, proficiency, icon, order in skills:
            Skill.objects.update_or_create(
                name=name,
                defaults={
                    'category': category,
                    'proficiency': proficiency,
                    'icon': icon,
                    'order': order,
                },
            )

        # Replace the old demo project when re-seeding an existing database.
        Project.objects.filter(title='Task Tracker').delete()

        projects = [
            {
                'title': 'Portfolio CMS',
                'summary': 'A Django-powered portfolio with a full admin content manager.',
                'description': (
                    'A responsive personal site where every section is editable from the Django admin. '
                    'Includes a contact form, a JSON API and image handling.'
                ),
                'category': 'Web App',
                'technologies': 'Django, Python, HTML, CSS',
                'image': 'projects/portfolio-cms.png',
                'github_url': 'https://github.com/suyogpantha',
                'live_url': 'https://suyog15.onrender.com/',
                'featured': True,
                'order': 1,
            },
            {
                'title': 'Restaurant',
                'summary': 'A restaurant site with menus, reservations and admin-managed dishes.',
                'description': (
                    'A complete restaurant website with categorized menus, chef specials, table '
                    'reservations and a clean admin panel for staff to update daily offerings.'
                ),
                'category': 'Restaurant',
                'technologies': 'Django, Python, HTML, CSS',
                'image': 'projects/restaurant.png',
                'github_url': 'https://github.com/suyogpantha',
                'live_url': 'https://suyog.pythonanywhere.com/',
                'featured': True,
                'order': 2,
            },
            {
                'title': 'Shop Front',
                'summary': 'A simple product catalogue with browsing and order history.',
                'description': 'A demo storefront with product listings, categories and saved order history.',
                'category': 'E-commerce',
                'technologies': 'Django, HTML, CSS',
                'image': 'projects/shop-front.png',
                'github_url': 'https://github.com/suyogpantha',
                'live_url': '',
                'featured': True,
                'order': 3,
            },
            {
                'title': 'Weather Dashboard',
                'summary': 'Live weather reports in a clean, responsive Django interface.',
                'description': 'Fetches a public weather API and renders forecasts and summaries in Django templates.',
                'category': 'Dashboard',
                'technologies': 'Django, Python, HTML, CSS',
                'image': 'projects/weather-dashboard-screenshot.png',
                'github_url': 'https://github.com/suyogpantha',
                'live_url': 'https://suyogweather.pythonanywhere.com/',
                'featured': True,
                'order': 4,
            },
        ]
        for project in projects:
            Project.objects.update_or_create(title=project['title'], defaults=project)

        # Remove demo entries from earlier seed runs before writing the updated history.
        Experience.objects.filter(role='Senior Django Developer').delete()
        Education.objects.filter(
            degree='BSc Computer Science', school='State University'
        ).delete()

        experiences = [
            {
                'role': 'Senior Developer',
                'company': 'Acme Studio',
                'start_date': date(2026, 1, 1),
                'end_date': None,
                'current': True,
                'description': 'Building and maintaining client web applications and APIs.',
                'order': 1,
            },
            {
                'role': 'Backend Developer',
                'company': 'Northwind Labs',
                'start_date': date(2026, 1, 1),
                'end_date': date(2026, 4, 30),
                'current': False,
                'description': 'Developed REST services and improved deployment workflows.',
                'order': 2,
            },
        ]
        for experience in experiences:
            Experience.objects.update_or_create(
                role=experience['role'],
                company=experience['company'],
                defaults=experience,
            )

        Education.objects.update_or_create(
            degree='Django with Python',
            school='Soft Yatri',
            defaults={
                'start_date': date(2026, 1, 1),
                'end_date': date(2026, 4, 30),
                'description': 'Focused on Django, Python and web application development.',
                'order': 1,
            },
        )

        services = [
            ('Web Development', 'Custom Django websites and web applications.', '💻', 1),
            ('API Development', 'REST APIs with clean documentation and tests.', '🔌', 2),
            ('Consulting', 'Code reviews, architecture advice and debugging.', '💡', 3),
        ]
        for title, description, icon, order in services:
            Service.objects.update_or_create(
                title=title,
                defaults={'description': description, 'icon': icon, 'order': order},
            )

        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser(
                username='admin',
                email='admin@example.com',
                password='admin123',
            )
            if verbose:
                self.stdout.write(self.style.WARNING('Admin created: admin / admin123 (change this!)'))
        elif verbose:
            self.stdout.write('Admin account already exists.')

        if verbose:
            self.stdout.write(self.style.SUCCESS('Seed complete. Run: python manage.py runserver'))
