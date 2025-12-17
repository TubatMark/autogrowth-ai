"""
Celery configuration for autogrowth project
"""
import os
from celery import Celery
from django.conf import settings

# Set the default Django settings module for the 'celery' program.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'autogrowth.settings')

app = Celery('autogrowth')

# Using a string here means the worker doesn't have to serialize
# the configuration object to child processes.
app.config_from_object('django.conf:settings', namespace='CELERY')

# Load task modules from all registered Django apps.
app.autodiscover_tasks()

# Celery Beat schedule
app.conf.beat_schedule = {
    'process-campaign-follow-ups': {
        'task': 'apps.campaigns.tasks.process_campaign_follow_ups',
        'schedule': 3600.0,  # Every hour
    },
    'update-email-tracking': {
        'task': 'apps.campaigns.tasks.update_email_tracking',
        'schedule': 300.0,  # Every 5 minutes
    },
    'cleanup-old-imports': {
        'task': 'apps.leads.tasks.cleanup_old_imports',
        'schedule': 86400.0,  # Daily
    },
    'cleanup-old-email-logs': {
        'task': 'apps.campaigns.tasks.cleanup_old_email_logs',
        'schedule': 86400.0,  # Daily
    },
}

app.conf.timezone = 'UTC'


@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')
