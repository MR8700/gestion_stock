from django.urls import path
from .views import *


urlpatterns = [
    path('vente/', gestion_vente, name='gestion_vente'),
    path('vente/<int:product_id>/', sell_product, name='sell_product'),
    path('product/<int:product_id>/sales/', view_sales, name='view_sales'),
    path('sale/<int:sale_id>/edit/', modifier_vente, name='modifier_vente'),
    path('sale/<int:sale_id>/cancel/', annuler_vente, name='annuler_vente'),
    path('vente/paiement/<int:sale_id>/', mark_as_paid, name='mark_as_paid'),
    path('vente/annuler-paiement/<int:sale_id>/', cancel_payment, name='cancel_payment'),
]