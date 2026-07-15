from django.contrib.auth.models import User
from django.db import IntegrityError
from django.test import TestCase
from django.urls import reverse
from products.models import Category, Color, Product, ProductVariant, Size
from .models import CartItem


class CartTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='buyer', password='safe-password-123')
        category = Category.objects.create(title='Одежда', slug='clothes')
        product = Product.objects.create(category=category, title='Футболка', description='Хлопок', price=10000)
        self.variant = ProductVariant.objects.create(product=product, color=Color.objects.create(name='Белый'), size=Size.objects.create(name='M'), stock=3)

    def test_cart_redirects_anonymous_user_to_login(self):
        response = self.client.get(reverse('cart'))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('login'), response.url)

    def test_authenticated_user_adds_item_to_own_cart(self):
        self.client.login(username='buyer', password='safe-password-123')
        response = self.client.post(reverse('add_to_cart', args=[self.variant.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(CartItem.objects.get().cart.user, self.user)
        self.assertEqual(CartItem.objects.get().quantity, 1)

    def test_cart_keeps_price_from_time_of_adding(self):
        self.client.login(username='buyer', password='safe-password-123')
        self.client.post(reverse('add_to_cart', args=[self.variant.pk]))
        self.variant.product.price = 15000
        self.variant.product.save(update_fields=('price',))

        item = CartItem.objects.get()
        self.assertEqual(item.price, 10000)
        self.assertEqual(item.total_price, 10000)

    def test_same_variant_is_one_cart_row(self):
        self.client.login(username='buyer', password='safe-password-123')
        self.client.post(reverse('add_to_cart', args=[self.variant.pk]))
        self.client.post(reverse('add_to_cart', args=[self.variant.pk]))

        item = CartItem.objects.get()
        self.assertEqual(CartItem.objects.count(), 1)
        self.assertEqual(item.quantity, 2)

    def test_cart_item_cannot_have_zero_quantity(self):
        self.client.login(username='buyer', password='safe-password-123')
        self.client.post(reverse('add_to_cart', args=[self.variant.pk]))
        item = CartItem.objects.get()
        item.quantity = 0
        with self.assertRaises(IntegrityError):
            item.save(update_fields=('quantity',))
