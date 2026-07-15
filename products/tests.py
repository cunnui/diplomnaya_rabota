from django.contrib.auth.models import User
from django.db import IntegrityError
from django.test import TestCase
from django.urls import reverse
from .models import Category, Color, Favorite, Product, ProductVariant, Review, Size


class CatalogAndFavoriteTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='buyer', password='safe-password-123')
        self.category = Category.objects.create(title='Обувь', slug='shoes')
        self.product = Product.objects.create(category=self.category, title='Белые кеды', description='Удобная модель', price=25000)

    def test_search_and_filter_show_matching_product(self):
        response = self.client.get(reverse('home'), {'q': 'кеды', 'min_price': '20000', 'sort': 'price_asc'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Белые кеды')

    def test_authenticated_user_can_toggle_favorite(self):
        self.client.login(username='buyer', password='safe-password-123')
        url = reverse('toggle_favorite', args=[self.product.pk])
        self.client.post(url)
        self.assertTrue(Favorite.objects.filter(user=self.user, product=self.product).exists())
        self.client.post(url)
        self.assertFalse(Favorite.objects.filter(user=self.user, product=self.product).exists())

    def test_favorite_toggle_returns_json_for_catalog_button(self):
        self.client.login(username='buyer', password='safe-password-123')
        response = self.client.post(
            reverse('toggle_favorite', args=[self.product.pk]),
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
        )
        self.assertEqual(response.status_code, 200)
        self.assertJSONEqual(response.content, {'success': True, 'is_favorite': True})

    def test_user_can_create_and_update_review(self):
        self.client.login(username='buyer', password='safe-password-123')
        url = reverse('add_review', args=[self.product.pk])
        self.client.post(url, {'rating': 5, 'text': 'Отличный товар'})
        self.client.post(url, {'rating': 4, 'text': 'Обновлённый отзыв'})
        self.assertEqual(Review.objects.filter(product=self.product, user=self.user).count(), 1)
        self.assertEqual(Review.objects.get(product=self.product, user=self.user).rating, 4)

    def test_product_price_must_be_positive(self):
        with self.assertRaises(IntegrityError):
            Product.objects.create(category=self.category, title='Free item', description='Not allowed', price=0)

    def test_product_variant_must_be_unique_for_color_and_size(self):
        color = Color.objects.create(name='Black')
        size = Size.objects.create(name='42')
        ProductVariant.objects.create(product=self.product, color=color, size=size, stock=3)
        with self.assertRaises(IntegrityError):
            ProductVariant.objects.create(product=self.product, color=color, size=size, stock=1)

    def test_invalid_price_filter_does_not_break_catalog(self):
        response = self.client.get(reverse('home'), {'min_price': 'not-a-price'})
        self.assertEqual(response.status_code, 200)

    def test_staff_user_can_publish_product_from_site(self):
        self.user.is_staff = True
        self.user.save(update_fields=('is_staff',))
        self.client.login(username='buyer', password='safe-password-123')
        response = self.client.post(reverse('product_create'), {
            'category': self.category.pk, 'title': 'New sneakers', 'description': 'A new item',
            'price': '32000', 'color_name': 'Black', 'size_name': '42', 'stock': 5,
        })

        product = Product.objects.get(title='New sneakers')
        self.assertRedirects(response, reverse('product_detail', args=[product.pk]))
        self.assertEqual(product.variants.get().stock, 5)

    def test_regular_user_cannot_publish_product(self):
        self.client.login(username='buyer', password='safe-password-123')
        response = self.client.get(reverse('product_create'))
        self.assertEqual(response.status_code, 302)
