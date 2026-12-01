from django import forms

from generales.forms import BootstrapModelForm

from .models import Carrera, Grupo, Materia, Plan


class CarreraForm(BootstrapModelForm):
    class Meta:
        model = Carrera
        fields = ('clave', 'nombre', 'duracion')
        labels = {
            'duracion': 'Duración (años)',
        }
        widgets = {
            'duracion': forms.NumberInput(attrs={'min': 1}),
        }


class PlanForm(BootstrapModelForm):
    class Meta:
        model = Plan
        fields = ('carrera', 'clave', 'nombre')


class MateriaForm(BootstrapModelForm):
    class Meta:
        model = Materia
        fields = ('plan', 'clave', 'nombre', 'semestre', 'creditos')
        widgets = {
            'semestre': forms.NumberInput(attrs={'min': 1}),
            'creditos': forms.NumberInput(attrs={'min': 1}),
        }


class GrupoForm(BootstrapModelForm):
    class Meta:
        model = Grupo
        fields = ('clave', 'nombre', 'periodo', 'semestre', 'carrera')
        widgets = {
            'semestre': forms.NumberInput(attrs={'min': 1}),
        }
