from django.shortcuts import redirect, render
from django.contrib.auth import get_user_model, login, logout, authenticate
from django.contrib import messages

User = get_user_model()

def signup(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        email = request.POST.get("user_email")
        role = request.POST.get("role", "employee")  # Rôle par défaut : employé
        phone = request.POST.get("phone")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Ce nom d'utilisateur est déjà pris.")
            return render(request, 'signup.html')

        user = User(
            username=username,
            email=email,
            role=role,
            phone=phone
        )
        user.set_password(password)  # Hash correctement le mot de passe
        user.save()
        messages.success(request, "Inscription réussie ! Connectez-vous.")
        return redirect('login')

    return render(request, 'signup.html')

def login_user(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(username=username, password=password)
        if user:
            login(request, user)
            messages.success(request, "Connexion réussie !")
            return redirect('client_home')  # Rediriger vers la page d'accueil après connexion
        else:
            messages.error(request, "Nom d'utilisateur ou mot de passe incorrect.")

    return render(request, 'login.html')

def logout_user(request):
    logout(request)
    messages.success(request, "Déconnexion réussie.")
    return redirect('home')
from store.models import Product  # Remplace "app" par le nom de ton application