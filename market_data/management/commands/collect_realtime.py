from django.core.management.base import BaseCommand
from market_data.data_collectors.real_time import RealTimeDataCollector

class Command(BaseCommand):
    help = 'Start real-time data collection'
    
    def handle(self, *args, **options):
        self.stdout.write('Starting real-time data collection...')
        collector = RealTimeDataCollector()
        collector.start_collection()