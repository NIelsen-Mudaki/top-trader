import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'trader.settings')

app = Celery('trader')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()

# Scheduled tasks
app.conf.beat_schedule = {
    'collect-realtime-prices': {
        'task': 'market_data.tasks.collect_realtime_prices',
        'schedule': 60.0,  # Every minute
    },
    'update-historical-daily': {
        'task': 'market_data.tasks.update_historical_data',
        'schedule': 86400.0,  # Daily
    },
    'cleanup-old-data': {
        'task': 'market_data.tasks.cleanup_old_data',
        'schedule': 604800.0,  # Weekly
    },
}