from django.urls import path
from account.views import *


urlpatterns = [
    path('login/',login_user, name='login'),
    path('register/',signup, name='register'),
    path('logout/',logout_user, name='logout'),
]