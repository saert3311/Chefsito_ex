from django.db import models
from django.contrib.auth.models import User

class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True

class Restaurant(models.fields.Field):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

class Restaurant(TimeStampedModel):
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='restaurants')
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    logo = models.ImageField(upload_to='restaurant_logos/', blank=True, null=True)
    slug = models.SlugField(unique=True, max_length=255, help_text="Unique URL-friendly name.")

    def __str__(self):
        return self.name

class Menu(TimeStampedModel):
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name='menus')
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    qr_code = models.ImageField(upload_to='menu_qrcodes/', blank=True, null=True)

    def __str__(self):
        return f"{self.name} - {self.restaurant.name}"

class DietaryTag(models.Model):
    name = models.CharField(max_length=50, unique=True)
    icon_name = models.CharField(max_length=50, blank=True, null=True, help_text="FontAwesome or similar icon class")

    def __str__(self):
        return self.name

class Category(models.Model):
    menu = models.ForeignKey(Menu, on_delete=models.CASCADE, related_name='categories')
    name = models.CharField(max_length=255)
    order = models.IntegerField(default=0, help_text="Order in which it appears on the menu")

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ['order']

    def __str__(self):
        return self.name

class MenuItem(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='items')
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    image = models.ImageField(upload_to='menu_items/', blank=True, null=True)
    is_available = models.BooleanField(default=True)
    dietary_tags = models.ManyToManyField(DietaryTag, blank=True, related_name='items')

    def __str__(self):
        return self.name

class MenuItemModifier(models.Model):
    menu_item = models.ForeignKey(MenuItem, on_delete=models.CASCADE, related_name='modifiers')
    name = models.CharField(max_length=255, help_text="e.g. 'Large Size', 'Extra Cheese'")
    extra_price = models.DecimalField(max_digits=6, decimal_places=2, default=0.00)
    is_mandatory = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.name} (+{self.extra_price})"
