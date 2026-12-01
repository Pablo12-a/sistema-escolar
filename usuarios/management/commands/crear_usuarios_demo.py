from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand
from django.db import transaction

from usuarios.models import PerfilUsuario


GRUPOS_DEMO = {
    'Administradores': ('administrador_1', 'administrador_2'),
    'Encargados de inventario': ('encargado_1', 'encargado_2'),
    'Cajeros': ('cajero_1', 'cajero_2'),
    'Almacenistas': ('almacenista_1', 'almacenista_2'),
}


class Command(BaseCommand):
    help = 'Crea cuatro grupos y dos cuentas de demostración por grupo.'

    @transaction.atomic
    def handle(self, *args, **options):
        Usuario = get_user_model()
        creados = 0

        for nombre_grupo, usernames in GRUPOS_DEMO.items():
            grupo, _ = Group.objects.get_or_create(name=nombre_grupo)
            for username in usernames:
                usuario, creado = Usuario.objects.get_or_create(
                    username=username,
                    defaults={
                        'first_name': username.replace('_', ' ').title(),
                        'is_active': False,
                    },
                )
                if creado:
                    usuario.set_unusable_password()
                    usuario.save(update_fields=['password'])
                    creados += 1
                usuario.groups.add(grupo)
                PerfilUsuario.objects.get_or_create(usuario=usuario)

        self.stdout.write(
            self.style.SUCCESS(
                f'Grupos preparados: {len(GRUPOS_DEMO)}. '
                f'Cuentas nuevas: {creados}. Las cuentas nuevas están inactivas '
                'y no tienen contraseña utilizable; actívalas y asígnales una '
                'contraseña desde el admin antes de iniciar sesión.'
            )
        )
