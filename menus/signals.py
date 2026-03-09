import qrcode
from io import BytesIO
from django.core.files import File
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.core.cache import cache
from .models import Menu, Category, MenuItem, MenuItemModifier, DietaryTag

@receiver(post_save, sender=Menu)
def generate_menu_qr(sender, instance, created, **kwargs):
    """
    Decoupled logic for generating a QR code when a Menu is created.
    """
    if created and not instance.qr_code:
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(f"http://localhost:8000/api/public/menus/{instance.id}/") # Change domain in prod
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white").convert('RGB')
        fname = f"qr_menu_{instance.name}-{instance.restaurant.id}.png"
        buffer = BytesIO()
        img.save(buffer, 'PNG')
        
        # Save the image field without triggering another full save() 
        # to prevent infinite recursion if `update_fields` is not used properly elsewhere.
        instance.qr_code.save(fname, File(buffer), save=False)
        # Simply save the model field to the database manually
        Menu.objects.filter(id=instance.id).update(qr_code=instance.qr_code)

def invalidate_public_menu_cache(sender, instance, **kwargs):
    """
    Clears the cache when a menu item, category, modifier or tag is updated.
    """
    cache.clear()

for model in [Menu, Category, MenuItem, MenuItemModifier, DietaryTag]:
    post_save.connect(invalidate_public_menu_cache, sender=model)
    post_delete.connect(invalidate_public_menu_cache, sender=model)
