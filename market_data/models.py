from django.db import models

class Company(models.Model):
    symbol = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=255)
    sector = models.CharField(max_length=100, blank=True, null=True)
    listing_date = models.DateField(blank=True, null=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Company"
        verbose_name_plural = "Companies"
        ordering = ['symbol']
        db_table = 'companies'
    def __str__(self):
        return f"{self.symbol} - {self.name}"

class StockPrice(models.Model):
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='stock_prices')
    timestamp = models.DateField()
    open_price = models.DecimalField(max_digits=10, decimal_places=2)
    high_price = models.DecimalField(max_digits=10, decimal_places=2)
    low_price = models.DecimalField(max_digits=10, decimal_places=2)
    close_price = models.DecimalField(max_digits=10, decimal_places=2)
    volume = models.BigIntegerField()

    class Meta:
        verbose_name = "Stock Price"
        verbose_name_plural = "Stock Prices"
        ordering = ['-date']
        db_table = 'stock_prices'
        unique_together = ['company', 'timestamp']

    def __str__(self):
        return f"{self.company.symbol} - {self.date} : {self.close_price}"

class MarketIndex(models.Model):
    name = models.CharField(max_length=100)
    symbol = models.CharField(max_length=20, unique=True)
    current_value = models.DecimalField(max_digits=10, decimal_places=2)
    last_updated = models.DateTimeField(auto_now=True)

class EconomicIndicator(models.Model):
    name = models.CharField(max_length=200)
    value = models.DecimalField(max_digits=15, decimal_places=4)
    date = models.DateField()
    source = models.CharField(max_length=100)