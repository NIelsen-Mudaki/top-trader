from rest_framework import serializers
from .models import Company, StockPrice, MarketIndex

class CompanySerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = '__all__'

class StockPriceSerializer(serializers.ModelSerializer):
    symbol = serializers.CharField(source='company.symbol')
    
    class Meta:
        model = StockPrice
        fields = ['symbol', 'timestamp', 'open_price', 'high_price', 
                    'low_price', 'close_price', 'volume']

class MarketIndexSerializer(serializers.ModelSerializer):
    class Meta:
        model = MarketIndex
        fields = '__all__'