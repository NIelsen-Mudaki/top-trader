from celery import shared_task
from django.utils.timezone import now
from .data_collectors.scrapers import NSEScraper
from .data_collectors.historical_data import HistoricalDataCollector
from .models import StockPrice, Company

@shared_task
def collect_realtime_prices():
    """Task to collect real-time prices every minute"""
    scraper = NSEScraper()
    prices = scraper.get_current_prices()
    
    for price_data in prices:
        try:
            company = Company.objects.get(symbol=price_data['symbol'])
            StockPrice.objects.create(
                company=company,
                timestamp=price_data['timestamp'],
                close_price=price_data['last_price'],
                volume=price_data['volume']
            )
        except Company.DoesNotExist:
            continue
    
    return f"Collected {len(prices)} price updates"

@shared_task
def update_historical_data():
    """Update historical data daily"""
    collector = HistoricalDataCollector()
    collector.collect_all_historical_data()
    return "Historical data updated"

@shared_task
def cleanup_old_data():
    """Cleanup data older than 2 years"""
    from datetime import timedelta
    from django.utils.timezone import now
    
    cutoff_date = now() - timedelta(days=2*365)
    deleted_count = StockPrice.objects.filter(timestamp__lt=cutoff_date).delete()[0]
    
    return f"Cleaned up {deleted_count} old records"