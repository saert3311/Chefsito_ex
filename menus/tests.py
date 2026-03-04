from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from .models import Restaurant, Menu, Category, MenuItem, DietaryTag, MenuItemModifier
from rest_framework import status

class OwnerApiTests(APITestCase):
    def setUp(self):
        # Create users
        self.user1 = User.objects.create_user(username='user1', password='password123')
        self.user2 = User.objects.create_user(username='user2', password='password123')

        # Create basic hierarchy for user1
        self.restaurant1 = Restaurant.objects.create(owner=self.user1, name="Joe's Pizza", slug="joes-pizza-user1")
        self.menu1 = Menu.objects.create(restaurant=self.restaurant1, name="Main Menu")
        self.cat1 = Category.objects.create(menu=self.menu1, name="Pizzas")
        self.item1 = MenuItem.objects.create(category=self.cat1, name="Margherita", price=10.00)
        self.mod1 = MenuItemModifier.objects.create(menu_item=self.item1, name="Large Size", extra_price=2.00)

        # Create basic hierarchy for user2
        self.restaurant2 = Restaurant.objects.create(owner=self.user2, name="Bob's Burgers", slug="bobs-burgers-user2")
        self.menu2 = Menu.objects.create(restaurant=self.restaurant2, name="Burger Menu")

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
        self.assertEqual(len(response.data), 1)
        self.assertNotEqual(response.data[0]['name'], "Joe's Pizza")

    def test_owner_can_create_restaurant(self):
        self.client.login(username='user1', password='password123')
        response = self.client.post('/api/owner/restaurants/', {
            'name': 'New Restaurant'
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Restaurant.objects.filter(owner=self.user1).count(), 2)

    def test_owner_can_create_menu(self):
        self.client.login(username='user1', password='password123')
        response = self.client.post('/api/owner/menus/', {
            'restaurant': self.restaurant1.id,
            'name': 'Drinks Menu',
            'is_active': True
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Verify the QR code was dynamically generated
        menu_id = response.data['id']
        created_menu = Menu.objects.get(id=menu_id)
        self.assertTrue(bool(created_menu.qr_code))
        self.assertIn("qr_menu_Drinks_Menu", created_menu.qr_code.name)

    def test_owner_cannot_modify_others_menu(self):
        self.client.login(username='user2', password='password123')
        response = self.client.patch(f'/api/owner/menus/{self.menu1.id}/', {
            'name': 'Hacked Menu'
        })
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_owner_can_manage_categories(self):
        self.client.login(username='user1', password='password123')
        # Create
        response = self.client.post('/api/owner/categories/', {
            'menu': self.menu1.id,
            'name': 'Drinks',
            'order': 1
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        cat_id = response.data['id']
        
        # Read
        response = self.client.get(f'/api/owner/categories/{cat_id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Update
        response = self.client.patch(f'/api/owner/categories/{cat_id}/', {'name': 'Beverages'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Delete
        response = self.client.delete(f'/api/owner/categories/{cat_id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_owner_can_manage_items_and_modifiers(self):
        self.client.login(username='user1', password='password123')
        
        # Create Item
        response = self.client.post('/api/owner/items/', {
            'category': self.cat1.id,
            'name': 'Pepperoni',
            'price': '12.00'
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        item_id = response.data['id']

        # Create Modifier
        response = self.client.post('/api/owner/modifiers/', {
            'menu_item': item_id,
            'name': 'Extra Cheese',
            'extra_price': '1.50'
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)


class SharedApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='user1', password='password123')
        self.tag1 = DietaryTag.objects.create(name='Vegan', icon_name='leaf')

    def test_unauthenticated_can_read_tags(self):
        response = self.client.get('/api/shared/dietary-tags/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_unauthenticated_cannot_create_tags(self):
        response = self.client.post('/api/shared/dietary-tags/', {'name': 'Gluten-Free'})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        
    def test_authenticated_can_create_tags(self):
        self.client.login(username='user1', password='password123')
        response = self.client.post('/api/shared/dietary-tags/', {'name': 'Gluten-Free'})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)


class PublicApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='user1', password='password')
        self.restaurant = Restaurant.objects.create(owner=self.user, name="Public Pizza", slug="public-pizza")
        self.menu = Menu.objects.create(restaurant=self.restaurant, name="Lunch")
        self.cat = Category.objects.create(menu=self.menu, name="Specials")
        
        self.tag = DietaryTag.objects.create(name='Spicy')
        self.item = MenuItem.objects.create(category=self.cat, name="Combo", price=15.00)
        self.item.dietary_tags.add(self.tag)
        
        self.mod = MenuItemModifier.objects.create(menu_item=self.item, name="Extra Hot", extra_price=1.00)

    def test_public_can_view_restaurants(self):
        response = self.client.get('/api/public/restaurants/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_public_can_view_restaurant_by_slug(self):
        response = self.client.get(f'/api/public/restaurants/{self.restaurant.slug}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['name'], "Public Pizza")

    def test_public_can_view_menu_by_slug(self):
        response = self.client.get(f'/api/public/menus/?restaurant={self.restaurant.slug}')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['name'], "Lunch")
        
        # Verify nested categories and items
        category_data = response.data[0]['categories'][0]
        self.assertEqual(category_data['name'], "Specials")
        
        item_data = category_data['items'][0]
        self.assertEqual(item_data['name'], "Combo")
        
        # Verify modifiers and tags are populated
        self.assertEqual(item_data['modifiers'][0]['name'], "Extra Hot")
        self.assertEqual(item_data['dietary_tags'][0]['name'], "Spicy")

    def test_public_cannot_modify_data(self):
        response = self.client.post('/api/public/menus/', {'name': 'Hacked', 'restaurant': self.restaurant.id})
        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
