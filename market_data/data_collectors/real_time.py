import asyncio
import websockets
import requests
import json
from datetime import datetime
from django.utils.timezone import make_aware
from market_data.models import StockPrice, Company

class RealTimeDataCollector:
    def __init__(self):
        self.broker_websockets = {
            'kestrel': 'wss://kestrel.kestrel.com/websocket',
            'genghis': 'wss://genghis.com/api/websocket'
        }
    
    async def connect_to_broker(self, uri):
        """Connect to broker WebSocket for real-time data"""
        try:
            async with websockets.connect(uri) as websocket:
                # Subscribe to price updates
                await websocket.send(json.dumps({
                    "action": "subscribe",
                    "symbols": ["SCOM", "KCB", "EQTY", "COOP", "ABSA"]
                }))
                
                while True:
                    message = await websocket.recv()
                    data = json.loads(message)
                    await self.process_realtime_data(data)
                    
        except Exception as e:
            print(f"WebSocket error: {e}")
            await asyncio.sleep(5)  # Reconnect after 5 seconds
    
    async def process_realtime_data(self, data):
        """Process real-time price updates"""
        try:
            company = Company.objects.get(symbol=data['symbol'])
            StockPrice.objects.create(
                company=company,
                timestamp=make_aware(datetime.now()),
                open_price=data['open'],
                high_price=data['high'],
                low_price=data['low'],
                close_price=data['close'],
                volume=data['volume']
            )
            print(f"Updated {data['symbol']}: {data['close']}")
        except Exception as e:
            print(f"Error processing real-time data: {e}")
    
    def start_collection(self):
        """Start real-time data collection"""
        asyncio.run(self.connect_to_broker(self.broker_websockets['kestrel']))