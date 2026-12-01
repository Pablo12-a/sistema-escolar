from django.db import models
from inscripcion.models import Estudiante


class PersonalDocente(models.Model):
    numero_empleado = models.CharField(
        'número de empleado',
        max_length=20,
        unique=True,
    )
    nombres = models.CharField('nombre(s)', max_length=80)
    apellidos = models.CharField('apellidos', max_length=100)
    correo = models.EmailField('correo electrónico')
    telefono = models.CharField('teléfono', max_length=20, blank=True)
    especialidad = models.CharField('especialidad', max_length=100)

    class Meta:
        ordering = ['apellidos', 'nombres']
        verbose_name = 'personal docente'
        verbose_name_plural = 'personal docente'

    def __str__(self):
        return f'{self.numero_empleado} - {self.nombres} {self.apellidos}'


class SesionTutoria(models.Model):
    estudiante = models.ForeignKey(
        Estudiante,
        on_delete=models.PROTECT,
        related_name='sesiones_tutoria',
        verbose_name='estudiante',
    )
    personal_docente = models.ForeignKey(
        PersonalDocente,
        on_delete=models.PROTECT,
        related_name='sesiones_tutoria',
        verbose_name='tutor',
    )
    fecha = models.DateField('fecha de la tutoría')
    tema = models.CharField('tema', max_length=150)
    observaciones = models.TextField('observaciones', blank=True)

    class Meta:
        ordering = ['-fecha', 'id']
        verbose_name = 'sesión de tutoría'
        verbose_name_plural = 'sesiones de tutoría'

    def __str__(self):
        return f'{self.fecha:%d/%m/%Y} - {self.estudiante}'
