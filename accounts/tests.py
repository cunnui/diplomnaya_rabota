from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class ProfileTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='buyer', password='safe-password-123', email='old@example.com')

    def test_profile_requires_login(self):
        response = self.client.get(reverse('profile'))
        self.assertEqual(response.status_code, 302)

    def test_user_can_update_profile(self):
        self.client.login(username='buyer', password='safe-password-123')
        response = self.client.post(reverse('profile'), {'first_name': 'Иван', 'last_name': 'Иванов', 'email': 'new@example.com'})
        self.assertRedirects(response, reverse('profile'))
        self.user.refresh_from_db()
        self.assertEqual(self.user.email, 'new@example.com')

    def test_superuser_can_create_staff_account_from_site(self):
        owner = User.objects.create_superuser(username='owner', password='safe-password-123', email='owner@example.com')
        self.client.login(username='owner', password='safe-password-123')
        response = self.client.post(reverse('admin_users'), {
            'username': 'content_admin', 'email': 'admin@example.com',
            'password1': 'another-safe-password-123', 'password2': 'another-safe-password-123',
        })

        self.assertRedirects(response, reverse('admin_users'))
        self.assertTrue(User.objects.get(username='content_admin').is_staff)
