from django.db import models
from catalogos.models import Carrera


class Estudiante(models.Model):
    matricula = models.CharField('matrícula', max_length=20, unique=True)
    nombres = models.CharField('nombre(s)', max_length=80)
    apellidos = models.CharField('apellidos', max_length=100)
    correo = models.EmailField('correo electrónico', blank=True)
    carrera = models.ForeignKey(
        Carrera,
        on_delete=models.PROTECT,
        related_name='estudiantes',
        verbose_name='carrera',
    )
    fecha_ingreso = models.DateField('fecha de ingreso')
    activo = models.BooleanField('estudiante activo', default=True)

    class Meta:
        ordering = ['apellidos', 'nombres']
        verbose_name = 'estudiante'
        verbose_name_plural = 'estudiantes'

    def __str__(self):
        return f'{self.matricula} - {self.nombres} {self.apellidos}'
