from django.contrib.auth import views as auth_views
from django.urls import path
from .views import admin_users, register, logout_view, profile

urlpatterns = [
    path('register/', register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='accounts/login.html'), name='login'),
    path('logout/', logout_view, name='logout'),
    path('profile/', profile, name='profile'),
    path('staff/admins/', admin_users, name='admin_users'),
]
