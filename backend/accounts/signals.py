from django.contrib.auth import get_user_model
from django.db.models.signals import post_save
from django.dispatch import receiver

@receiver(post_save, sender=get_user_model())
def sync_superuser_role(sender, instance, **kwargs):
    if instance.is_superuser and instance.role != "ADMIN":
        sender.objects.filter(pk=instance.pk).update(role="ADMIN")
