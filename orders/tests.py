from django.contrib.auth.models import User
from django.db import IntegrityError
from django.test import TestCase
from django.urls import reverse

from cart.models import Cart, CartItem
from products.models import Category, Color, Product, ProductVariant, Size
from .models import Order, OrderItem


class CheckoutTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='buyer', password='safe-password-123')
        category = Category.objects.create(title='Shoes', slug='shoes')
        product = Product.objects.create(category=category, title='Crocs', description='Comfortable shoes', price=10000)
        self.variant = ProductVariant.objects.create(
            product=product, color=Color.objects.create(name='Black'), size=Size.objects.create(name='42'), stock=3,
        )
        cart = Cart.objects.create(user=self.user)
        CartItem.objects.create(cart=cart, variant=self.variant, price=10000, quantity=2)

    def test_checkout_uses_cart_price_snapshot(self):
        self.variant.product.price = 15000
        self.variant.product.save(update_fields=('price',))
        self.client.login(username='buyer', password='safe-password-123')

        response = self.client.post(reverse('checkout'), {
            'full_name': 'Buyer', 'phone': '+77000000000', 'address': 'Main street 1',
            'delivery_method': 'courier', 'payment_method': 'cash', 'comment': '',
        })

        self.assertRedirects(response, reverse('orders'))
        order_item = OrderItem.objects.get()
        self.assertEqual(order_item.price, 10000)
        self.assertEqual(order_item.quantity, 2)
        self.variant.refresh_from_db()
        self.assertEqual(self.variant.stock, 1)

    def test_order_item_cannot_have_zero_quantity(self):
        order = Order.objects.create(user=self.user, full_name='Buyer', phone='+77000000000', address='Main street 1')
        with self.assertRaises(IntegrityError):
            OrderItem.objects.create(order=order, variant=self.variant, price=10000, quantity=0)
