from django.db import models
from store.models import Product


class Sale(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField()
    quantity_paid = models.IntegerField(default=0)  
    sale_date = models.DateTimeField(auto_now_add=True)

    @property
    def is_fully_paid(self):
        return self.quantity_paid == self.quantity

    @property
    def remaining_unpaid(self):
        return self.quantity - self.quantity_paid
    
    @property
    def total_price(self):
        return self.quantity*self.product.price

    @property
    def total_paid(self):
        return self.quantity_paid*self.product.price  

    @property
    def total_restant(self):
        return self.total_price-self.total_paid
    
    def __str__(self):
        return f"{self.quantity} x {self.product.name} - {self.sale_date}"
