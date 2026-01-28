
from django.contrib import admin
from django.urls import path,include
from django.conf.urls.static import static
from stockApp import settings

urlpatterns = [
    path('admin/', admin.site.urls),
    path('',include('store.urls')),
    path('account/',include('account.urls')),
    path('ventes/',include('vente.urls')),    
    path('ventes/',include('rapport_app.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)


