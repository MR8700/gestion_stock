from django import forms
from .models import Product

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name', 'description', 'category', 'price', 'quantity', 'image']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom du produit'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Description'}),
            'category': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Catégorie'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Prix'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Quantité'}),
        }

class SellProductForm(forms.Form):
    quantity = forms.IntegerField(min_value=1, label="Quantité à vendre", widget=forms.NumberInput(attrs={
        'class': 'form-control',
        'placeholder': 'Entrer la quantité à vendre'
    }))

class SellProductFormEdit(forms.Form):
    quantity = forms.IntegerField(min_value=1, label="Nouvelle Quantité", widget=forms.NumberInput(attrs={
        'class': 'form-control',
        'placeholder': 'Entrer la nouvelle quantité du produit'
    }))


