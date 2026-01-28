from django.shortcuts import get_object_or_404, render,redirect
from .models import Sale
from store.models import Product
from .forms import SellProductFormEdit
import matplotlib.pyplot as pl
from reportlab.lib.pagesizes import letter, landscape
from django.contrib import messages
from .forms import SellProductForm

# Create your views here.

def gestion_vente(request):
    query = request.GET.get("query", "")
    sort = request.GET.get("sort", "")

    produits = Product.objects.all()

    if query:
        produits = produits.filter(name__icontains=query)

    # Tri
    if sort == "stock_max":
        produits = produits.order_by("-quantity")
    elif sort == "stock_min":
        produits = produits.order_by("quantity")
    elif sort == "price_max":
        produits = produits.order_by("-price")
    elif sort == "price_min":
        produits = produits.order_by("price")

    # Associer la dernière vente à chaque produit
    for produit in produits:
        latest_sale = Sale.objects.filter(product=produit).order_by('-sale_date').first()
        produit.latest_sale = latest_sale  # Ajout dynamique à l'objet produit

    context = {
        "products": produits,
        "query": query,
        "sort": sort,
    }
    return render(request, "gestion_vente.html", context)

def sell_product(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    if request.method == 'POST':
        form = SellProductForm(request.POST)
        if form.is_valid():
            quantity_to_sell = form.cleaned_data['quantity']
            if quantity_to_sell <= product.quantity:
                # Mise à jour cumulative de la quantité vendue
                product.save()
                
                # Création de la vente sans assigner total_price (il sera calculé automatiquement)
                sale = Sale.objects.create(
                    product=product,
                    quantity=quantity_to_sell,
                    quantity_paid=0  # Paiement en attente par défaut
                )
                
                messages.success(
                    request, 
                    f"✅ {quantity_to_sell} unité(s) de {product.name} vendue(s) avec succès et en attente de paiement."
                )
                return redirect('gestion_vente')
            else:
                messages.error(
                    request, 
                    f"❌ Quantité à vendre ({quantity_to_sell}) supérieure au stock disponible ({product.quantity_available})."
                )
    else:
        form = SellProductForm()

    return render(request, 'sell_product.html', {'product': product, 'form': form})



def mark_as_paid(request, sale_id):
    try:
        sale = Sale.objects.get(id=sale_id)
        product=sale.product
    except Sale.DoesNotExist:
        messages.error(request, "La vente spécifiée n'existe pas.")
        return redirect('gestion_vente')
    sale = get_object_or_404(Sale, id=sale_id)
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'full':
            if sale.quantity_paid!=0:
                to_paid=sale.quantity-sale.quantity_paid
                sale.quantity_paid += to_paid
                product.quantity-=to_paid
                product.quantity_sold+=to_paid
                product.save()
                sale.save()
                messages.success(request, "Paiement marqué comme total.")
            else :
                to_paid=sale.quantity
                sale.quantity_paid = to_paid
                product.quantity-=sale.quantity_paid
                product.quantity_sold+=sale.quantity_paid
                product.save()
                sale.save()
                messages.success(request, "Paiement marqué comme total.")
        elif action == 'partial':
            try:
                qty = int(request.POST.get('partial_quantity'))
                if qty <= 0 or qty > sale.remaining_unpaid:
                    messages.error(request, "Quantité invalide.")
                else:
                    sale.quantity_paid += qty
                    product.quantity-=qty
                    product.quantity_sold+=qty
                    product.save()
                    sale.save()
                    messages.success(request, f"{sale.quantity_paid} payé(s) sur {sale.quantity}.")
            except ValueError:
                messages.error(request, "Entrée invalide.")
        return redirect('gestion_vente')
    
    return render(request, 'mark_as_paid.html', {'sale': sale})

def cancel_payment(request, sale_id):
    sale = get_object_or_404(Sale, id=sale_id)
    if request.method == 'POST':
        product = sale.product
        product.quantity += sale.quantity_paid
        product.quantity_sold -= sale.quantity_paid
        product.save()
        products=get_object_or_404(Product, id=product.id)
        products.save()
        sale.quantity_paid = 0

        sale.save()
        messages.info(request, "Paiement annulé.")
        return redirect('gestion_vente')
    
    return render(request, 'cancel_payment.html', {'sale': sale})


def view_sales(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    sales = Sale.objects.filter(product=product)

    return render(request, 'view_sales.html', {'product': product, 'sales': sales})

def modifier_vente(request, sale_id):
    sale = get_object_or_404(Sale, id=sale_id)
    product = sale.product
    if sale.quantity_paid!=0:
        form = SellProductFormEdit(request.POST)
        messages.info(request, f"Vous avez recemment validé le payement de {sale.quantity_paid} {product.name} d'un coût total de {sale.quantity_paid * product.price}.\nVeuillez choisir une quantité supérieure ou égale à {sale.quantity_paid}")
        if request.method == 'POST':
            form = SellProductFormEdit(request.POST)
            if form.is_valid():
                quantity_to_modify = form.cleaned_data['quantity']
                if (quantity_to_modify > sale.quantity_paid)  and (product.quantity - (quantity_to_modify-sale.quantity_paid)) >= 0:
                    # Calculer la différence entre l'ancienne quantité et la nouvelle quantité
                    sale.quantity = quantity_to_modify
                    sale.save()
                    messages.success(request, f"✅ Vente modifiée. Quantité mise à jour avec succès.")
                    return redirect('view_sales', product_id=product.id)
                else:
                    messages.error(request, f"❌ Vous avez recemment validé le payement de {sale.quantity_paid} {product.name} d'un coût total de {sale.quantity_paid * product.price}.\nVeuillez choisir une quantité supérieure ou égale à {sale.quantity_paid}")
    # Formulaire de modification de la quantité
    elif request.method == 'POST':
        form = SellProductFormEdit(request.POST)
        if form.is_valid():
            quantity_to_modify = form.cleaned_data['quantity']
            # Vérifier si la quantité disponible est suffisante
            if (product.quantity - quantity_to_modify) >= 0:
                sale.quantity = quantity_to_modify
                # Mise à jour du stock
                sale.save()

                messages.success(request, f"✅ Vente modifiée. Quantité mise à jour avec succès.")
                return redirect('view_sales', product_id=product.id)
            else:
                messages.error(request, f"❌ Stock insuffisant pour modifier la vente.")

    else:
        form = SellProductFormEdit(initial={'quantity': sale.quantity})

    return render(request, 'modifier_vente.html', {'sale': sale, 'form': form})

def annuler_vente(request, sale_id):
    sale = get_object_or_404(Sale, id=sale_id)
    product = sale.product
    products = get_object_or_404(Product, id=product.id)
     # Confirmer l'annulation
    if request.method == 'POST':
        # Réajouter la quantité à l'inventaire
        if sale.quantity_paid!=0 :
            qty=sale.quantity_paid
            product.quantity += qty
            product.quantity_sold-=qty
            product.save()
            sale.save()
            # Supprimer la vente
            sale.delete()
        elif sale.quantity_paid==0 :
            # Supprimer la vente
            sale.delete()
        
        messages.success(request, f"✅ Vente annulée avec succès.")
        return redirect('view_sales', product_id=product.id)

    return render(request, 'confirmation_annulation.html', {'sale': sale})
    