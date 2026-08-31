from django.db import models
from django.conf import settings
from products.models import Product

class CartItem(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    weight = models.DecimalField(max_digits=5, decimal_places=2)
    added_at = models.DateTimeField(auto_now_add=True)

    def subtotal(self):
        if self.product.has_discount():
            return self.product.get_final_price() * self.weight
        return self.product.price * self.weight

    def __str__(self):
        return f"{self.weight} x {self.product.name}"
