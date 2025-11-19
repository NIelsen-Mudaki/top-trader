from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CompanyViewSet, StockPriceViewSet, MarketIndexViewSet

router = DefaultRouter()
router.register(r'companies', CompanyViewSet)
router.register(r'prices', StockPriceViewSet)
router.register(r'indices', MarketIndexViewSet)

urlpatterns = [
    path('api/', include(router.urls)),
]