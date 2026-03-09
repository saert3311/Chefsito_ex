from rest_framework import viewsets, permissions
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from .models import Restaurant, Menu, DietaryTag, Category, MenuItem, MenuItemModifier
from .serializers import (RestaurantSerializer, MenuSerializer, DietaryTagSerializer, 
                          CategorySerializer, MenuItemSerializer, MenuItemModifierSerializer)
from django.utils.text import slugify

class IsOwner(permissions.BasePermission):
    """
    Custom permission to only allow owners of an object to edit it.
    """
    def has_object_permission(self, request, view, obj):
        if hasattr(obj, 'owner'):
            return obj.owner == request.user
        if hasattr(obj, 'restaurant'):
            return obj.restaurant.owner == request.user
        if hasattr(obj, 'menu'):
            return obj.menu.restaurant.owner == request.user
        if hasattr(obj, 'category'):
            return obj.category.menu.restaurant.owner == request.user
        if hasattr(obj, 'menu_item'):
            return obj.menu_item.category.menu.restaurant.owner == request.user
        return False

# ----- OWNER VIEWS -----

class OwnerRestaurantViewSet(viewsets.ModelViewSet):
    queryset = Restaurant.objects.none() # For drf-spectacular introspection
    serializer_class = RestaurantSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner]

    def get_queryset(self):
        return Restaurant.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        # Auto-generate slug from name and username for uniqueness
        base_slug = slugify(serializer.validated_data['name'])
        slug = f"{base_slug}-{self.request.user.username}"
        serializer.save(owner=self.request.user, slug=slug)

class OwnerMenuViewSet(viewsets.ModelViewSet):
    queryset = Menu.objects.none()
    serializer_class = MenuSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner]

    def get_queryset(self):
        return Menu.objects.filter(restaurant__owner=self.request.user)

class OwnerCategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.none()
    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner]

    def get_queryset(self):
        return Category.objects.filter(menu__restaurant__owner=self.request.user)

class OwnerMenuItemViewSet(viewsets.ModelViewSet):
    queryset = MenuItem.objects.none()
    serializer_class = MenuItemSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner]

    def get_queryset(self):
        return MenuItem.objects.filter(category__menu__restaurant__owner=self.request.user)

class OwnerMenuItemModifierViewSet(viewsets.ModelViewSet):
    queryset = MenuItemModifier.objects.none()
    serializer_class = MenuItemModifierSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner]

    def get_queryset(self):
        return MenuItemModifier.objects.filter(menu_item__category__menu__restaurant__owner=self.request.user)

class DietaryTagViewSet(viewsets.ModelViewSet):
    # Tags can be created by anyone authenticated, but read by anyone
    queryset = DietaryTag.objects.all()
    serializer_class = DietaryTagSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]


# ----- PUBLIC VIEWS -----

class PublicRestaurantViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Restaurant.objects.all()
    serializer_class = RestaurantSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = 'slug' # Fetch by slug instead of ID for clean URLs

    @method_decorator(cache_page(60 * 15, key_prefix="public_api"))
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)

class PublicMenuViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Menu.objects.filter(is_active=True).prefetch_related(
        'categories__items__modifiers',
        'categories__items__dietary_tags'
    )
    serializer_class = MenuSerializer
    permission_classes = [permissions.AllowAny]

    @method_decorator(cache_page(60 * 15, key_prefix="public_api"))
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)

    def get_queryset(self):
        # Allow filtering by restaurant slug if provided
        restaurant_slug = self.request.query_params.get('restaurant', None)
        if restaurant_slug:
            return self.queryset.filter(restaurant__slug=restaurant_slug)
        return super().get_queryset()

