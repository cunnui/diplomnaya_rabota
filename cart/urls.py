from django.urls import path
from . import views

urlpatterns = [
    path("", views.cart_detail, name="cart"),

    path("add/<int:variant_id>/", views.add_to_cart, name="add_to_cart"),

    path("remove/<int:variant_id>/", views.remove_from_cart, name="remove_from_cart"),

    path("items/", views.cart_items, name="cart_items"),
    
    path("plus/<int:item_id>/",views.increase_quantity,name="increase_quantity"),

    path("minus/<int:item_id>/",views.decrease_quantity,name="decrease_quantity"),
]
