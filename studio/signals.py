from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import ArtistProfile, User, UserProfile


@receiver(post_save, sender=User)
def create_profiles(sender, instance: User, created: bool, **kwargs) -> None:
    if created:
        UserProfile.objects.create(user=instance)
    if instance.role == User.Role.ARTIST and not hasattr(instance, "artist_profile"):
        ArtistProfile.objects.create(user=instance)




