from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import AVATAR_COLORS, Profile


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        color = AVATAR_COLORS[instance.id % len(AVATAR_COLORS)][0]
        Profile.objects.get_or_create(user=instance, defaults={"avatar_color": color})
