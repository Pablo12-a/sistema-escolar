from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django import forms

from generales.forms import BootstrapModelForm

from .models import PerfilUsuario


class RegistroUsuarioForm(UserCreationForm):
    first_name = forms.CharField(
        label='Nombre(s)',
        max_length=150,
        required=True,
    )
    last_name = forms.CharField(
        label='Apellidos',
        max_length=150,
        required=True,
    )
    email = forms.EmailField(label='Correo electrónico', required=True)

    class Meta(UserCreationForm.Meta):
        model = get_user_model()
        fields = (
            'username',
            'first_name',
            'last_name',
            'email',
        )


class PerfilUsuarioForm(BootstrapModelForm):
    class Meta:
        model = PerfilUsuario
        fields = ('usuario', 'telefono')
