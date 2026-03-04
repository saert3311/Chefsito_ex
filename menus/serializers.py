from rest_framework import serializers
from .models import Restaurant, Menu, DietaryTag, Category, MenuItem, MenuItemModifier

class RestaurantSerializer(serializers.ModelSerializer):
    class Meta:
        model = Restaurant
        fields = '__all__'
        read_only_fields = ('owner', 'slug') # Slug should be auto-generated ideally, owner is set in create.

class DietaryTagSerializer(serializers.ModelSerializer):
    class Meta:
        model = DietaryTag
        fields = '__all__'

class MenuItemModifierSerializer(serializers.ModelSerializer):
    class Meta:
        model = MenuItemModifier
        fields = '__all__'

class MenuItemSerializer(serializers.ModelSerializer):
    modifiers = MenuItemModifierSerializer(many=True, read_only=True)
    dietary_tags = DietaryTagSerializer(many=True, read_only=True)

    class Meta:
        model = MenuItem
        fields = '__all__'

class CategorySerializer(serializers.ModelSerializer):
    items = MenuItemSerializer(many=True, read_only=True)

    class Meta:
        model = Category
        fields = '__all__'

class MenuSerializer(serializers.ModelSerializer):
    categories = CategorySerializer(many=True, read_only=True)
    restaurant_name = serializers.CharField(source='restaurant.name', read_only=True)

    class Meta:
        model = Menu
        fields = '__all__'
        read_only_fields = ('qr_code',) # QR is generated automatically in save

