from django.shortcuts import get_object_or_404, render,redirect
from store.models import Product
from .forms import ProductForm
from django.contrib import messages

# Create your views here.

def home(request):
    return render(request,'home.html')

def client_home(request):
        products = Product.objects.all()  # Afficher tous les produits
        return render(request, 'client_home.html', {"products": products})

def contact_page(request):
    return render(request,'contact_page.html')

def about_page(request):
    return render(request,'about_page.html')

def afficheProduit(request):
    products=Product.objects.all()
    return render(request,'afficheProduit.html', context={"products":products})

def index(request):
    products=Product.objects.all()
    return render(request,'galerie.html', context={"products":products})

def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)
    return render(request, 'product_detail.html', {"product": product})


def product_list(request):
    query = request.GET.get('query', '')
    category = request.GET.get('category', '')
    price_filter = request.GET.get('price', '')
    quantity_filter = request.GET.get('quantity', '')
    action = request.GET.get('action', 'view')  # default: view

    products = Product.objects.all()

    if query:
        products = products.filter(name__icontains=query)

    if category:
        products = products.filter(category=category)

    if price_filter:
        try:
            if price_filter.startswith(">"):
                products = products.filter(price__gt=float(price_filter[1:]))
            elif price_filter.startswith("<"):
                products = products.filter(price__lt=float(price_filter[1:]))
            elif price_filter.startswith("="):
                products = products.filter(price=float(price_filter[1:]))
        except ValueError:
            pass

    if quantity_filter:
        try:
            if quantity_filter.startswith(">"):
                products = products.filter(quantity__gt=int(quantity_filter[1:]))
            elif quantity_filter.startswith("<"):
                products = products.filter(quantity__lt=int(quantity_filter[1:]))
            elif quantity_filter.startswith("="):
                products = products.filter(quantity=int(quantity_filter[1:]))
        except ValueError:
            pass

    context = {
        'products': products,
        'query': query,
        'category': category,
        'price_filter': price_filter,
        'quantity_filter': quantity_filter,
        'action': action,
    }

    return render(request, 'product_list.html', context)


def ajouter_produit(request):
    categories = [
        "Alimentation",
        "Ordinateur",
        "Téléphone portable",
        "Vêtement",
        "Chaussure",
        "Appareil ménager",
        "Autre"
    ]

    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Produit ajouté avec succès !")
            return redirect('ajouter_produit')
    else:
        form = ProductForm()

    return render(request, 'ajouter_produit.html', {'form': form, 'categories': categories})



def edit_product(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    
    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)
        if form.is_valid():
            form.save()
            return redirect('product_list')  # Redirection vers la liste des produits après modification
    else:
        form = ProductForm(instance=product)

    return render(request, 'edit_product.html', {'form': form, 'product': product})


def delete_product(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    if request.method == 'POST':
        product.delete()
        return redirect('product_list')

    return render(request, 'delete_product.html', {'product': product})

