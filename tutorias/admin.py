from django.contrib import admin

from .models import PersonalDocente, SesionTutoria


@admin.register(PersonalDocente)
class PersonalDocenteAdmin(admin.ModelAdmin):
    list_display = (
        'numero_empleado',
        'nombres',
        'apellidos',
        'correo',
        'especialidad',
    )
    search_fields = (
        'numero_empleado',
        'nombres',
        'apellidos',
        'correo',
        'especialidad',
    )


@admin.register(SesionTutoria)
class SesionTutoriaAdmin(admin.ModelAdmin):
    list_display = ('fecha', 'estudiante', 'personal_docente', 'tema')
    list_filter = ('fecha',)
    search_fields = (
        'estudiante__matricula',
        'estudiante__nombres',
        'estudiante__apellidos',
        'personal_docente__numero_empleado',
        'personal_docente__nombres',
        'personal_docente__apellidos',
        'tema',
    )
