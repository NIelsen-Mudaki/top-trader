from django.utils import timezone
from django.shortcuts import render


from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Avg, Max, Min, Sum
from .models import Company, StockPrice, MarketIndex
from .serializers import *

class CompanyViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Company.objects.filter(is_active=True)
    serializer_class = CompanySerializer

class StockPriceViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = StockPriceSerializer
    
    def get_queryset(self):
        queryset = StockPrice.objects.all()
        symbol = self.request.query_params.get('symbol')
        timeframe = self.request.query_params.get('timeframe', '1d')
        
        if symbol:
            queryset = queryset.filter(company__symbol=symbol)
        
        # Filter by timeframe
        if timeframe == '1d':
            queryset = queryset.order_by('-timestamp')[:78]  # Last trading day
        elif timeframe == '1w':
            queryset = queryset.order_by('-timestamp')[:390]  # Last week
        
        return queryset
    
    @action(detail=False, methods=['get'])
    def latest(self, request):
        """Get latest prices for all companies"""
        latest_prices = []
        companies = Company.objects.filter(is_active=True)
        
        for company in companies:
            latest_price = StockPrice.objects.filter(
                company=company
            ).order_by('-timestamp').first()
            
            if latest_price:
                latest_prices.append({
                    'symbol': company.symbol,
                    'name': company.name,
                    'price': latest_price.close_price,
                    'volume': latest_price.volume,
                    'timestamp': latest_price.timestamp
                })
        
        return Response(latest_prices)

class MarketIndexViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = MarketIndex.objects.all()
    serializer_class = MarketIndexSerializer
    
    @action(detail=False, methods=['get'])
    def summary(self, request):
        """Market summary with indices and statistics"""
        indices = MarketIndex.objects.all()
        total_volume = StockPrice.objects.filter(
            timestamp__date=timezone.now().date()
        ).aggregate(total_volume=Sum('volume'))['total_volume']
        
        return Response({
            'indices': MarketIndexSerializer(indices, many=True).data,
            'total_volume': total_volume or 0,
            'last_updated': timezone.now()
        })