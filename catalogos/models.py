from django.core.validators import MinValueValidator
from django.db import models

class Carrera (models.Model):
    clave = models.CharField(max_length=10, unique=True)
    nombre = models.CharField(max_length=50)
    duracion = models.IntegerField(
        validators=[MinValueValidator(1)],
    )

    def __str__(self):
        return self.nombre

class Plan(models.Model):
    carrera = models.ForeignKey(
        Carrera,
        on_delete=models.PROTECT,
        related_name='planes',
        verbose_name='carrera',
    )
    clave = models.CharField('clave', max_length=20, unique=True)
    nombre = models.CharField('nombre', max_length=50)
  

    def __str__(self):
        return self.nombre


class Materia(models.Model):
    plan = models.ForeignKey(
        Plan,
        on_delete=models.PROTECT,
        related_name='materias',
        verbose_name='plan de estudios',
    )
    clave = models.CharField('clave', max_length=20, unique=True)
    nombre = models.CharField('nombre', max_length=100)
    semestre = models.PositiveSmallIntegerField(
        'semestre',
        validators=[MinValueValidator(1)],
    )
    creditos = models.PositiveSmallIntegerField(
        'créditos',
        validators=[MinValueValidator(1)],
    )

    class Meta:
        ordering = ['plan__carrera__nombre', 'plan__nombre', 'semestre', 'nombre']
        verbose_name = 'materia'
        verbose_name_plural = 'materias'

    def __str__(self):
        return f'{self.clave} - {self.nombre}'


class Grupo(models.Model):
    carrera = models.ForeignKey(
        Carrera,
        on_delete=models.PROTECT,
        related_name='grupos',
        verbose_name='carrera',
    )
    clave = models.CharField('clave del grupo', max_length=20)
    nombre = models.CharField('nombre del grupo', max_length=50)
    periodo = models.CharField('periodo escolar', max_length=20)
    semestre = models.PositiveSmallIntegerField(
        'semestre',
        validators=[MinValueValidator(1)],
    )

    class Meta:
        ordering = ['periodo', 'carrera__nombre', 'semestre', 'clave']
        constraints = [
            models.UniqueConstraint(
                fields=('carrera', 'clave', 'periodo'),
                name='unique_grupo_carrera_clave_periodo',
            ),
        ]
        verbose_name = 'grupo'
        verbose_name_plural = 'grupos'

    def __str__(self):
        return f'{self.clave} - {self.nombre} ({self.periodo})'