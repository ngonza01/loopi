"""Configuración WSGI del proyecto Loopi."""
import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'loopi.settings')

application = get_wsgi_application()
