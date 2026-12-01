from django.contrib import admin

from .models import Estudiante


@admin.register(Estudiante)
class EstudianteAdmin(admin.ModelAdmin):
    list_display = (
        'matricula',
        'nombres',
        'apellidos',
        'carrera',
        'fecha_ingreso',
        'activo',
    )
    list_filter = ('carrera', 'activo')
    search_fields = (
        'matricula',
        'nombres',
        'apellidos',
        'correo',
        'carrera__nombre',
    )
