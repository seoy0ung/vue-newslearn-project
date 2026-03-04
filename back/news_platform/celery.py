from __future__ import absolute_import, unicode_literals
import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'news_platform.settings')

app = Celery('news_platform')

# Django 설정을 Celery로 가져오기
app.config_from_object('django.conf:settings', namespace='CELERY')

# 자동으로 tasks.py 찾기
app.autodiscover_tasks()
