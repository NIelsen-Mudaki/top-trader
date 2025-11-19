import requests
import pandas as pd
from datetime import datetime, timedelta
from django.utils.timezone import make_aware
from market_data.models import StockPrice, Company

class HistoricalDataCollector:
    def __init__(self):
        self.sources = {
            'nse': 'https://www.nse.co.ke/api/historical-data',
            'investing': 'https://api.investing.com/api/financialdata/historical'
        }
    
    def fetch_nse_historical_data(self, symbol, start_date, end_date):
        """Fetch historical data from NSE"""
        url = f"{self.sources['nse']}/{symbol}"
        params = {
            'start': start_date.strftime('%Y-%m-%d'),
            'end': end_date.strftime('%Y-%m-%d')
        }
        
        try:
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"Error fetching NSE data for {symbol}: {e}")
            return None
    
    def fetch_investing_com_data(self, symbol):
        """Alternative data source from Investing.com"""
        # Note: This might require API key or web scraping
        pass
    
    def import_historical_data(self, symbol, data):
        """Import historical data to database"""
        company = Company.objects.get(symbol=symbol)
        
        for record in data:
            timestamp = make_aware(datetime.strptime(
                record['date'], '%Y-%m-%d'
            ))
            
            StockPrice.objects.update_or_create(
                company=company,
                timestamp=timestamp,
                defaults={
                    'open_price': record['open'],
                    'high_price': record['high'],
                    'low_price': record['low'],
                    'close_price': record['close'],
                    'volume': record.get('volume', 0)
                }
            )
    
    def collect_all_historical_data(self):
        """Collect historical data for all companies"""
        companies = Company.objects.filter(is_active=True)
        
        for company in companies:
            print(f"Collecting historical data for {company.symbol}")
            
            # Get data for last 5 years
            end_date = datetime.now()
            start_date = end_date - timedelta(days=5*365)
            
            data = self.fetch_nse_historical_data(
                company.symbol, start_date, end_date
            )
            
            if data:
                self.import_historical_data(company.symbol, data)

if __name__ == "__main__":
    collector = HistoricalDataCollector()
    collector.collect_all_historical_data()