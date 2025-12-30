from django.db import models
from shop.models import Product
# Create your models here.

class Cart(models.Model):
    cart_id = models.CharField(max_length=250, blank=True)
    date_added = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.cart_id

class CartItem(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, null=True)
    quantity = models.IntegerField()
    total = models.IntegerField(default=0, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.product.name
    
class CustomerInfo(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='customer_info')
    name = models.CharField(max_length=255)
    contact_number = models.CharField(max_length=15)
    address = models.TextField()

    def __str__(self):
        return self.name