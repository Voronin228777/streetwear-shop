"""
WSGI config for streetwear_project project.
"""

import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'streetwear_project.settings')

import django
django.setup()

from django.core.management import call_command
call_command('migrate', verbosity=0)

from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@mail.ru', 'Admin1337!')

application = get_wsgi_application()