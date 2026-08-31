from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import CustomUser
from notifications.utils import notify_user

@receiver(post_save, sender=CustomUser)
def notify_vendor_on_approval(sender, instance, created, **kwargs):
    if not created and instance.role == 'vendor' and instance.is_vendor_approved:
        notify_user(instance, "✅ Your vendor account has been approved! You can now access the dashboard.")