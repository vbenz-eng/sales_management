from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .models import Inventory


class AuthenticationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='cashier',
            password='test-password-123',
        )

    def test_index_requires_login(self):
        response = self.client.get(reverse('index'))
        self.assertRedirects(
            response,
            f"{reverse('login')}?next={reverse('index')}",
            fetch_redirect_response=False,
        )

    def test_user_can_log_in_and_view_index(self):
        logged_in = self.client.login(
            username='cashier',
            password='test-password-123',
        )
        self.assertTrue(logged_in)

        response = self.client.get(reverse('index'))
        self.assertEqual(response.status_code, 200)

    def test_sell_grid_lists_products_and_adds_selected_item_to_cart(self):
        item = Inventory.objects.create(
            name='Grid product',
            description='Shown on the sell screen',
            quantity=3,
            price='12.00',
        )
        Inventory.objects.create(
            name='Unavailable product',
            description='Out of stock',
            quantity=0,
            price='15.00',
        )
        self.client.login(username='cashier', password='test-password-123')

        page = self.client.get(reverse('index'))

        self.assertContains(page, 'class="sell-grid"')
        self.assertContains(page, 'Grid product')
        self.assertContains(page, 'Unavailable product')
        self.assertContains(page, 'Out of stock')

        response = self.client.post(reverse('index'), {
            'form_type': 'sell_add',
            'item': item.pk,
            'quantity': 1,
        })

        self.assertRedirects(response, reverse('index'))
        self.assertEqual(self.client.session['cart'], {str(item.pk): 1})

    def test_staff_can_create_user_accounts(self):
        User.objects.create_user(
            username='admin',
            password='test-password-123',
            is_staff=True,
        )
        self.client.login(username='admin', password='test-password-123')

        page_response = self.client.get(reverse('user_management'))
        self.assertEqual(page_response.status_code, 200)

        response = self.client.post(reverse('user_management'), {
            'username': 'new-cashier',
            'role': 'seller',
            'password1': 'Fresh-User-Password-928!',
            'password2': 'Fresh-User-Password-928!',
        })

        self.assertRedirects(response, reverse('user_management'))
        new_user = User.objects.get(username='new-cashier')
        self.assertTrue(new_user.check_password('Fresh-User-Password-928!'))
        self.assertFalse(new_user.is_staff)

    def test_staff_can_create_administrator_accounts(self):
        User.objects.create_user(
            username='admin',
            password='test-password-123',
            is_staff=True,
        )
        self.client.login(username='admin', password='test-password-123')

        response = self.client.post(reverse('user_management'), {
            'username': 'new-admin',
            'role': 'admin',
            'password1': 'Fresh-Admin-Password-928!',
            'password2': 'Fresh-Admin-Password-928!',
        })

        self.assertRedirects(response, reverse('user_management'))
        new_admin = User.objects.get(username='new-admin')
        self.assertTrue(new_admin.is_staff)
        self.assertFalse(new_admin.is_superuser)

    def test_staff_can_edit_and_delete_other_accounts(self):
        admin = User.objects.create_user(
            username='admin',
            password='test-password-123',
            is_staff=True,
        )
        self.client.login(username='admin', password='test-password-123')

        page_response = self.client.get(reverse('edit_user', args=[self.user.pk]))
        self.assertEqual(page_response.status_code, 200)

        response = self.client.post(reverse('edit_user', args=[self.user.pk]), {
            'username': 'updated-cashier',
            'role': 'admin',
            'password1': '',
            'password2': '',
        })
        self.assertRedirects(response, reverse('user_management'))
        self.user.refresh_from_db()
        self.assertEqual(self.user.username, 'updated-cashier')
        self.assertTrue(self.user.is_staff)

        response = self.client.post(reverse('delete_user', args=[self.user.pk]))
        self.assertRedirects(response, reverse('user_management'))
        self.assertFalse(User.objects.filter(pk=self.user.pk).exists())
        self.assertTrue(User.objects.filter(pk=admin.pk).exists())

    def test_non_staff_cannot_manage_user_accounts(self):
        self.client.login(username='cashier', password='test-password-123')

        response = self.client.get(reverse('user_management'))

        self.assertEqual(response.status_code, 403)

    def test_seller_cannot_add_or_delete_stock(self):
        item = Inventory.objects.create(
            name='Test item',
            description='Stock for permission test',
            quantity=5,
            price='12.00',
        )
        self.client.login(username='cashier', password='test-password-123')

        add_response = self.client.post(reverse('index'), {
            'form_type': 'add',
            'name': 'Unauthorized item',
            'description': 'Should not be saved',
            'quantity': 4,
            'price': '10.00',
        })
        delete_response = self.client.post(reverse('index'), {
            'form_type': 'delete',
            'item': item.pk,
            'quantity': 1,
        })

        self.assertEqual(add_response.status_code, 403)
        self.assertEqual(delete_response.status_code, 403)
        self.assertFalse(Inventory.objects.filter(name='Unauthorized item').exists())
        item.refresh_from_db()
        self.assertEqual(item.quantity, 5)

    def test_seller_cannot_edit_stock_or_write_inventory_api(self):
        item = Inventory.objects.create(
            name='Test item',
            description='Stock for permission test',
            quantity=5,
            price='12.00',
        )
        self.client.login(username='cashier', password='test-password-123')

        edit_response = self.client.post(
            reverse('edit_inventory_item', args=[item.pk]),
            {
                'name': 'Changed item',
                'description': 'Changed',
                'quantity': 10,
                'price': '15.00',
            },
        )
        api_response = self.client.post('/api/inventory/', {
            'name': 'Unauthorized API item',
            'description': 'Should not be saved',
            'quantity': 1,
            'price': '1.00',
        })

        self.assertEqual(edit_response.status_code, 403)
        self.assertEqual(api_response.status_code, 403)
        item.refresh_from_db()
        self.assertEqual(item.name, 'Test item')
        self.assertFalse(Inventory.objects.filter(name='Unauthorized API item').exists())

    def test_staff_can_edit_stock_details(self):
        item = Inventory.objects.create(
            name='Test item',
            description='Old description',
            quantity=5,
            price='12.00',
        )
        User.objects.create_user(
            username='admin',
            password='test-password-123',
            is_staff=True,
        )
        self.client.login(username='admin', password='test-password-123')

        page_response = self.client.get(
            reverse('edit_inventory_item', args=[item.pk])
        )
        self.assertEqual(page_response.status_code, 200)

        response = self.client.post(
            reverse('edit_inventory_item', args=[item.pk]),
            {
                'name': 'Updated item',
                'description': 'Updated description',
                'quantity': 9,
                'price': '15.00',
            },
        )

        self.assertRedirects(response, reverse('index'))
        item.refresh_from_db()
        self.assertEqual(item.name, 'Updated item')
        self.assertEqual(item.description, 'Updated description')
        self.assertEqual(item.quantity, 9)
        self.assertEqual(str(item.price), '15.00')

    def test_inventory_api_requires_authentication(self):
        response = self.client.get('/api/inventory/')
        self.assertEqual(response.status_code, 403)

    def test_inventory_api_accepts_authenticated_session(self):
        self.client.login(
            username='cashier',
            password='test-password-123',
        )
        response = self.client.get('/api/inventory/')
        self.assertEqual(response.status_code, 200)


class SeedInventoryCommandTests(TestCase):
    def test_seed_inventory_is_idempotent(self):
        call_command('seed_inventory')
        call_command('seed_inventory')

        self.assertEqual(Inventory.objects.count(), 56)
        self.assertTrue(Inventory.objects.filter(name='A4 Notebook').exists())
