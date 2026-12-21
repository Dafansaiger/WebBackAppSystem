from django.apps import AppConfig
from django.db.models.signals import post_migrate

def SetDefaultStatus(sender, **kwargs):
    from .models import Status
    for name in ['Static','Dynamic','None']:
        Status.objects.get_or_create(Name = name)


class BackappConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'BackApp'

    def ready(self):
        post_migrate.connect(SetDefaultStatus,sender=self)
