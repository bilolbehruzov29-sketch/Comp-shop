from allauth.account.signals import user_signed_up
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils.translation import get_language

from apps.notifications.models import Notification
from apps.notifications.services import notify

from .models import User, UserProfile


@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.get_or_create(user=instance, defaults={"language": (get_language() or "tg")[:2]})


@receiver(user_signed_up)
def welcome(sender, request, user, **kwargs):
    notify(user, Notification.Kind.REGISTRATION, link="/")
