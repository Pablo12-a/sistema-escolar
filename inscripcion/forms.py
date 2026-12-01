from django import forms

from generales.forms import BootstrapModelForm

from .models import Estudiante


class EstudianteForm(BootstrapModelForm):
    class Meta:
        model = Estudiante
        fields = (
            'matricula',
            'nombres',
            'apellidos',
            'correo',
            'carrera',
            'fecha_ingreso',
            'activo',
        )
        widgets = {
            'fecha_ingreso': forms.DateInput(attrs={'type': 'date'}),
        }
