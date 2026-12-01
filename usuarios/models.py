from django.db import models
from django.conf import settings


class PerfilUsuario(models.Model):
    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='perfil',
        verbose_name='usuario',
    )
    telefono = models.CharField('teléfono', max_length=20, blank=True)
    fecha_alta = models.DateTimeField('fecha de alta', auto_now_add=True)

    class Meta:
        verbose_name = 'perfil de usuario'
        verbose_name_plural = 'perfiles de usuario'
        ordering = ['usuario__username']

    def __str__(self):
        return f'Perfil de {self.usuario.get_username()}'
