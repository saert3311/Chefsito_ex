from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from .models import Restaurant, Menu, Category, MenuItem
from rest_framework import status

class OwnerPermissionsTests(APITestCase):
    def setUp(self):
        # Create two users
        self.user1 = User.objects.create_user(username='user1', password='password123')
        self.user2 = User.objects.create_user(username='user2', password='password123')

        # Create a restaurant for user1
        self.restaurant1 = Restaurant.objects.create(owner=self.user1, name="Joe's Pizza", slug="joes-pizza-user1")
        self.menu1 = Menu.objects.create(restaurant=self.restaurant1, name="Main Menu")
        self.cat1 = Category.objects.create(menu=self.menu1, name="Pizzas")
        self.item1 = MenuItem.objects.create(category=self.cat1, name="Margherita", price=10.00)

    def test_owner_can_see_own_restaurants(self):
        self.client.login(username='user1', password='password123')
        response = self.client.get('/api/owner/restaurants/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['name'], "Joe's Pizza")

    def test_owner_cannot_see_others_restaurants(self):
        self.client.login(username='user2', password='password123')
        response = self.client.get('/api/owner/restaurants/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)

    def test_owner_can_create_menu(self):
        self.client.login(username='user1', password='password123')
        response = self.client.post('/api/owner/menus/', {
            'restaurant': self.restaurant1.id,
            'name': 'Drinks Menu',
            'is_active': True
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_owner_cannot_modify_others_menu(self):
        self.client.login(username='user2', password='password123')
        response = self.client.patch(f'/api/owner/menus/{self.menu1.id}/', {
            'name': 'Hacked Menu'
        })
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND) # Assuming it's filtered out from queryset

class PublicApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='user1', password='password')
        self.restaurant = Restaurant.objects.create(owner=self.user, name="Public Pizza", slug="public-pizza")
        self.menu = Menu.objects.create(restaurant=self.restaurant, name="Lunch")
        self.cat = Category.objects.create(menu=self.menu, name="Specials")
        self.item = MenuItem.objects.create(category=self.cat, name="Combo", price=15.00)

    def test_public_can_view_restaurants(self):
        response = self.client.get('/api/public/restaurants/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(len(response.data) > 0)

    def test_public_can_view_menu_by_slug(self):
        response = self.client.get(f'/api/public/menus/?restaurant={self.restaurant.slug}')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['name'], "Lunch")
        
        # Verify nested categories and items were returned
        self.assertEqual(response.data[0]['categories'][0]['name'], "Specials")
        self.assertEqual(response.data[0]['categories'][0]['items'][0]['name'], "Combo")
