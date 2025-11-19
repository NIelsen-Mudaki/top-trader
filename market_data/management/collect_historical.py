from django.core.management.base import BaseCommand
from market_data.data_collectors.historical_data import HistoricalDataCollector

class Command(BaseCommand):
    help = 'Collect historical market data'
    
    def add_arguments(self, parser):
        parser.add_argument('--symbol', type=str, help='Specific symbol to collect')
    
    def handle(self, *args, **options):
        collector = HistoricalDataCollector()
        
        if options['symbol']:
            # Collect for specific symbol
            pass
        else:
            collector.collect_all_historical_data()