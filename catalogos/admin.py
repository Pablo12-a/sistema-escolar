from django.contrib import admin
from .models import Carrera, Grupo, Materia, Plan


@admin.register(Carrera)
class CarreraAdmin(admin.ModelAdmin):
    list_display = ('clave', 'nombre', 'duracion')
    search_fields = ('clave', 'nombre')


@admin.register(Plan)
class PlanAdmin(admin.ModelAdmin):
    list_display = ('clave', 'nombre', 'carrera')
    list_filter = ('carrera',)
    search_fields = ('clave', 'nombre', 'carrera__nombre')


@admin.register(Materia)
class MateriaAdmin(admin.ModelAdmin):
    list_display = ('clave', 'nombre', 'plan', 'semestre', 'creditos')
    list_filter = ('plan__carrera', 'semestre')
    search_fields = ('clave', 'nombre', 'plan__nombre', 'plan__carrera__nombre')


@admin.register(Grupo)
class GrupoAdmin(admin.ModelAdmin):
    list_display = ('clave', 'nombre', 'periodo', 'semestre', 'carrera')
    list_filter = ('periodo', 'semestre', 'carrera')
    search_fields = ('clave', 'nombre', 'periodo', 'carrera__nombre')
