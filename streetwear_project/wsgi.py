"""
WSGI config for streetwear_project project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/6.1/howto/deployment/wsgi/
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'streetwear_project.settings')

import django
django.setup()

from django.core.management import call_command
try:
    call_command('migrate', verbosity=0)
except Exception:
    pass

application = get_wsgi_application()