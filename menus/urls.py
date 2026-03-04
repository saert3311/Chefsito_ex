from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (OwnerRestaurantViewSet, OwnerMenuViewSet, OwnerCategoryViewSet, 
                    OwnerMenuItemViewSet, OwnerMenuItemModifierViewSet, DietaryTagViewSet,
                    PublicRestaurantViewSet, PublicMenuViewSet)

# Create a router for the Owner APIs
owner_router = DefaultRouter()
owner_router.register(r'restaurants', OwnerRestaurantViewSet, basename='owner-restaurant')
owner_router.register(r'menus', OwnerMenuViewSet, basename='owner-menu')
owner_router.register(r'categories', OwnerCategoryViewSet, basename='owner-category')
owner_router.register(r'items', OwnerMenuItemViewSet, basename='owner-item')
owner_router.register(r'modifiers', OwnerMenuItemModifierViewSet, basename='owner-modifier')

# Create a router for the Public APIs
public_router = DefaultRouter()
public_router.register(r'restaurants', PublicRestaurantViewSet, basename='public-restaurant')
public_router.register(r'menus', PublicMenuViewSet, basename='public-menu')

# Create a router for shared resources like tags
shared_router = DefaultRouter()
shared_router.register(r'dietary-tags', DietaryTagViewSet, basename='dietary-tag')

urlpatterns = [
    # API endpoints for Restaurant Owners (requires authentication)
    path('api/owner/', include(owner_router.urls)),
    
    # API endpoints for the Public Frontend Menu (read-only)
    path('api/public/', include(public_router.urls)),

    # Shared APIs
    path('api/shared/', include(shared_router.urls)),
]
