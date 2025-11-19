import requests
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime

class NSEScraper:
    def __init__(self):
        self.base_url = "https://www.nse.co.ke"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
    
    def get_current_prices(self):
        """Scrape current market prices from NSE website"""
        url = f"{self.base_url}/market-statistics/live-market"
        
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            prices = []
            table = soup.find('table', {'class': 'market-table'})
            
            if table:
                for row in table.find_all('tr')[1:]:  # Skip header
                    cols = row.find_all('td')
                    if len(cols) >= 5:
                        prices.append({
                            'symbol': cols[0].text.strip(),
                            'last_price': float(cols[1].text.strip()),
                            'change': cols[2].text.strip(),
                            'volume': int(cols[3].text.strip().replace(',', '')),
                            'timestamp': datetime.now()
                        })
            
            return prices
            
        except Exception as e:
            print(f"Error scraping NSE data: {e}")
            return []