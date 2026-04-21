"""
Celery Configuration
====================
Background job configuration with Redis broker
"""

from celery import Celery
from celery.schedules import crontab
import os

# Create Celery instance
celery = Celery(
    'placement_portal',
    broker=os.environ.get('REDIS_URL', 'redis://localhost:6379/0'),
    backend=os.environ.get('REDIS_URL', 'redis://localhost:6379/0'),
    include=['jobs.scheduled', 'jobs.exports']
)

# Celery configuration
celery.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=3600,  # 1 hour
    worker_prefetch_multiplier=1,
)

# Scheduled tasks (beat schedule)
celery.conf.beat_schedule = {
    # Daily reminders at 9 AM
    'daily-deadline-reminders': {
        'task': 'jobs.scheduled.send_deadline_reminders',
        'schedule': crontab(hour=9, minute=0),
    },
    # Monthly report on 1st of each month at 8 AM
    'monthly-activity-report': {
        'task': 'jobs.scheduled.generate_monthly_report',
        'schedule': crontab(day_of_month=1, hour=8, minute=0),
    },
}
