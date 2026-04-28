from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal

class Category(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    status = models.CharField(
        max_length=10, 
        choices=[('Active', 'Active'), ('Inactive', 'Inactive')], 
        default='Active'
    )

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = "Categories"

class Product(models.Model):
    code = models.CharField(max_length=100, unique=True, help_text="e.g. 101")
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products')
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    status = models.CharField(
        max_length=10, 
        choices=[('Active', 'Active'), ('Inactive', 'Inactive')], 
        default='Active'
    )

    def __str__(self):
        return f"{self.code} - {self.name}"
    

class SystemSetting(models.Model):
    """Stores system-wide settings like default tax rate."""
    key = models.CharField(max_length=100, unique=True, help_text="e.g., 'default_tax_rate'")
    value = models.CharField(max_length=255)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.key
    
    @classmethod
    def get_tax_rate(cls):
        try:
            setting = cls.objects.get(key='default_tax_rate')
            return Decimal(setting.value)
        except cls.DoesNotExist:
            # Fallback if the setting hasn't been created yet
            return Decimal('0.00')
        
class Sale(models.Model):
    """The master record for a single sales transaction."""
    transaction_code = models.CharField(max_length=100, unique=True)
    date_created = models.DateTimeField(auto_now_add=True)
    
    # Financial Totals (calculated during the sale)
    sub_total = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    tax_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal('0.00'), help_text="Tax rate applied at time of sale")
    tax_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    grand_total = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))

    def __str__(self):
        return f"Sale {self.transaction_code} - Total: {self.grand_total}"
    

class SalesItem(models.Model):
    """Individual products within a Sale."""
    sale = models.ForeignKey(Sale, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    
    # Store the price at time of sale in case the product price changes later
    price_at_sale = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)
    
    # Total for this line item (qty * price_at_sale)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2)

    def __str__(self):
        return f"{self.product.name} (x{self.quantity}) - {self.total_amount}"