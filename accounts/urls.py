from django.urls import include, path

from . import views

app_name = 'accounts'

urlpatterns = [
    path('register/', views.register, name='register'),
    path('profile/', views.profile, name='profile'),
    # стандартные: login, logout, password_change и т.д.
    path('', include('django.contrib.auth.urls')),
]