from django import forms

from generales.forms import BootstrapModelForm

from .models import PersonalDocente, SesionTutoria


class PersonalDocenteForm(BootstrapModelForm):
    class Meta:
        model = PersonalDocente
        fields = (
            'numero_empleado',
            'nombres',
            'apellidos',
            'correo',
            'telefono',
            'especialidad',
        )


class SesionTutoriaForm(BootstrapModelForm):
    class Meta:
        model = SesionTutoria
        fields = (
            'estudiante',
            'personal_docente',
            'fecha',
            'tema',
            'observaciones',
        )
        widgets = {
            'fecha': forms.DateInput(attrs={'type': 'date'}),
            'observaciones': forms.Textarea(attrs={'rows': 4}),
        }
