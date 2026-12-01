from django.contrib.auth import login as auth_login, logout as auth_logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from generales.crud import (
    CrudCreateView,
    CrudDetailView,
    CrudListView,
    CrudUpdateView,
    ProtectedDeleteView,
)

from usuarios.forms import RegistroUsuarioForm
from .forms import PerfilUsuarioForm
from .models import PerfilUsuario


class StaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    login_url = 'usuarios:index'

    def test_func(self):
        return self.request.user.is_staff


def home(request):
    login_form = AuthenticationForm(request, data=request.POST or None)
    if request.method == 'POST' and login_form.is_valid():
        auth_login(request, login_form.get_user())
        return redirect('generales:index')

    return render(
        request,
        'usuarios/index.html',
        {'login_form': login_form, 'register_form': RegistroUsuarioForm()},
    )


def register(request):
    register_form = RegistroUsuarioForm(request.POST or None)
    if request.method == 'POST' and register_form.is_valid():
        user = register_form.save()
        auth_login(request, user)
        return redirect('generales:index')

    return render(
        request,
        'usuarios/index.html',
        {
            'login_form': AuthenticationForm(request),
            'register_form': register_form,
            'show_register': True,
        },
    )


@require_POST
def logout(request):
    auth_logout(request)
    return redirect('usuarios:index')


class PerfilUsuarioListView(StaffRequiredMixin, CrudListView):
    model = PerfilUsuario
    title = 'Perfiles de usuario'
    description = 'Administra los datos de contacto vinculados a las cuentas.'
    create_label = 'Nuevo perfil'
    create_url_name = 'usuarios:nuevoPerfil'
    detail_url_name = 'usuarios:detallePerfil'
    update_url_name = 'usuarios:editarPerfil'
    delete_url_name = 'usuarios:eliminarPerfil'
    columns = (
        ('Usuario', 'usuario'),
        ('Teléfono', 'telefono'),
        ('Fecha de alta', 'fecha_alta'),
    )
    search_fields = (
        'usuario__username',
        'usuario__first_name',
        'usuario__last_name',
        'telefono',
    )
    select_related_fields = ('usuario',)


class PerfilUsuarioCreateView(StaffRequiredMixin, CrudCreateView):
    model = PerfilUsuario
    form_class = PerfilUsuarioForm
    title = 'Registrar perfil de usuario'
    description = 'Asocia una cuenta existente con sus datos de contacto.'
    list_url_name = 'usuarios:perfiles'


class PerfilUsuarioUpdateView(StaffRequiredMixin, CrudUpdateView):
    model = PerfilUsuario
    form_class = PerfilUsuarioForm
    title = 'Editar perfil de usuario'
    description = 'Actualiza la cuenta asociada o su número telefónico.'
    list_url_name = 'usuarios:perfiles'


class PerfilUsuarioDetailView(StaffRequiredMixin, CrudDetailView):
    model = PerfilUsuario
    title = 'Detalle del perfil de usuario'
    description = 'Información de contacto de la cuenta seleccionada.'
    list_url_name = 'usuarios:perfiles'
    update_url_name = 'usuarios:editarPerfil'
    delete_url_name = 'usuarios:eliminarPerfil'
    columns = PerfilUsuarioListView.columns


class PerfilUsuarioDeleteView(StaffRequiredMixin, ProtectedDeleteView):
    model = PerfilUsuario
    title = 'Eliminar perfil de usuario'
    description = 'Confirma la eliminación de los datos de contacto del perfil.'
    list_url_name = 'usuarios:perfiles'
