from django.db import models
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify
import unidecode

# Create your models here.
class Product(models.Model):
    name = models.CharField(max_length=255, unique=True)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField(blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField(default=0)  # Quantité totale en stock
    quantity_sold = models.PositiveIntegerField(default=0)  # Nombre déjà vendus
    is_paid = models.BooleanField(default=False)
    category = models.CharField(max_length=255, default="Autre") 
    created_at = models.DateTimeField(default=timezone.now)  
    updated_at = models.DateTimeField(auto_now=True)
    image=models.ImageField(upload_to="products", blank=True,null=True)

    
    def get_absolute_url(self):
        slug_value = self.slug or slugify(unidecode.unidecode(self.name))
        return reverse("details", kwargs={"slug": slug_value})


    # Méthode pour obtenir l'URL de vente basée sur l'ID du produit
    def get_absolute_id(self):
        return reverse('sell_product', args=[str(self.id)])
    
    def save(self, *args, **kwargs):
        if not self.slug:  # Générer le slug uniquement si vide
            self.slug = slugify(unidecode.unidecode(self.name))  # Supprime accents et espaces
        super().save(*args, **kwargs)
      

    def __str__(self):
        return f"{self.name} ({self.quantity})"

    def in_stock(self):
        return self.quantity > 0

    def low_stock(self):
        return self.quantity <= 5
    
    @property
    def quantity_available(self):
        return self.quantity - self.quantity_sold

