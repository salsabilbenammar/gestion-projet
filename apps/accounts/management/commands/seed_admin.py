from django.core.management.base import BaseCommand
from django.conf import settings

from apps.accounts.models import User, Role


class Command(BaseCommand):
    help = 'Crée / met à jour le compte administrateur LEONI en base.'

    def handle(self, *args, **options):
        email = getattr(settings, 'ADMIN_EMAIL', 'admin@leoni.com')
        password = getattr(settings, 'ADMIN_PASSWORD', 'Admin@LEONI2026')
        first_name = getattr(settings, 'ADMIN_FIRST_NAME', 'Admin')
        last_name = getattr(settings, 'ADMIN_LAST_NAME', 'LEONI')

        user, created = User.objects.get_or_create(
            email=email,
            defaults={
                'first_name': first_name,
                'last_name': last_name,
                'role': Role.ADMIN,
                'is_staff': True,
                'is_superuser': True,
                'is_active': True,
            },
        )
        user.first_name = first_name
        user.last_name = last_name
        user.role = Role.ADMIN
        user.is_staff = True
        user.is_superuser = True
        user.is_active = True
        user.set_password(password)
        user.save()

        action = 'créé' if created else 'mis à jour'
        self.stdout.write(
            self.style.SUCCESS(
                f'Compte admin {action} : {email} (mot de passe défini via ADMIN_PASSWORD)'
            )
        )
