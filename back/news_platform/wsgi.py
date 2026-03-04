"""
WSGI config for news_platform project.
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'news_platform.settings')

application = get_wsgi_application()
