from django.urls import path
from .views import checkout, order_list

urlpatterns = [path('checkout/', checkout, name='checkout'), path('', order_list, name='orders')]
