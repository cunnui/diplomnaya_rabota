from django.urls import path
from . import views
from .views import (
    home,
    about,
    order_info,
    help_page,
    delivery,
)

urlpatterns = [
    path('', home, name='home'),
    path('staff/products/new/', views.product_create, name='product_create'),
    path("product/<int:pk>/", views.product_detail, name="product_detail"),
    path('product/<int:pk>/favorite/', views.toggle_favorite, name='toggle_favorite'),
    path('product/<int:pk>/review/', views.add_review, name='add_review'),
    path('favorites/', views.favorites, name='favorites'),
    path("about/", about, name="about"),
    path("order-info/", order_info, name="order_info"),
    path("help/", help_page, name="help"),
    path("delivery/", delivery, name="delivery"),

]
