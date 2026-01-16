# notification_service/celery.py
# Create this file

import os
from celery import Celery

# Set default Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'notification_service.settings')

# Create Celery app
app = Celery('notification_service')

# Load config from Django settings
app.config_from_object('django.conf:settings', namespace='CELERY')

# Auto-discover tasks in all installed apps
app.autodiscover_tasks()


@app.task(bind=True)
def debug_task(self):
    """Debug task for testing Celery"""
    print(f'Request: {self.request!r}')


# notification_service/__init__.py
# Update this file to load Celery

from .celery import app as celery_app

__all__ = ('celery_app',)