from django.urls import path
from .views import *


urlpatterns = [        
    path('',home, name='home'),
    path('client_home/', client_home, name='client_home'),
    path('afficherProduits/',afficheProduit, name='afficheProduit'),
    path('galerie/',index, name='algalerie'),
    path('product/<str:slug>/', product_detail, name="details"),
    path('ajouter-produit/', ajouter_produit, name='ajouter_produit'),
    path('products/', product_list, name='product_list'),
    path('products/edit/<int:product_id>/', edit_product, name='edit_product'),
    path('products/delete/<int:product_id>/', delete_product, name='delete_product'),
    path('contact_page/',contact_page, name='contact_page'),
    path('about_page/',about_page, name='about_page'),
]