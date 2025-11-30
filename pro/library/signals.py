from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import Profile
import uuid

@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):
    if created:
        # generate a simple unique library id (customize as needed)
        lib_id = f"LIB-{uuid.uuid4().hex[:8].upper()}"
        Profile.objects.create(user=instance, library_id=lib_id)
