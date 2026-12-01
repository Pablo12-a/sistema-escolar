from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import render

from generales.crud import (
    CrudCreateView,
    CrudDetailView,
    CrudListView,
    CrudUpdateView,
    ProtectedDeleteView,
)

from .forms import PersonalDocenteForm, SesionTutoriaForm
from .models import PersonalDocente, SesionTutoria


class StaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    login_url = 'usuarios:index'

    def test_func(self):
        return self.request.user.is_staff


def home(request):
    return render(request, 'tutorias/index.html')


class PersonalDocenteListView(StaffRequiredMixin, CrudListView):
    model = PersonalDocente
    title = 'Personal docente'
    description = 'Directorio interno del personal docente del campus.'
    create_label = 'Nuevo docente'
    create_url_name = 'tutorias:nuevoPersonal'
    detail_url_name = 'tutorias:detallePersonal'
    update_url_name = 'tutorias:editarPersonal'
    delete_url_name = 'tutorias:eliminarPersonal'
    columns = (
        ('Número de empleado', 'numero_empleado'),
        ('Nombre', 'nombres'),
        ('Apellidos', 'apellidos'),
        ('Correo electrónico', 'correo'),
        ('Teléfono', 'telefono'),
        ('Especialidad', 'especialidad'),
    )
    search_fields = (
        'numero_empleado',
        'nombres',
        'apellidos',
        'correo',
        'especialidad',
    )


class PersonalDocenteCreateView(StaffRequiredMixin, CrudCreateView):
    model = PersonalDocente
    form_class = PersonalDocenteForm
    title = 'Registrar personal docente'
    description = 'Captura la información de identificación y contacto.'
    list_url_name = 'tutorias:personal'


class PersonalDocenteUpdateView(StaffRequiredMixin, CrudUpdateView):
    model = PersonalDocente
    form_class = PersonalDocenteForm
    title = 'Editar personal docente'
    description = 'Actualiza los datos del docente.'
    list_url_name = 'tutorias:personal'


class PersonalDocenteDetailView(StaffRequiredMixin, CrudDetailView):
    model = PersonalDocente
    title = 'Detalle de personal docente'
    description = 'Información del integrante seleccionado.'
    list_url_name = 'tutorias:personal'
    update_url_name = 'tutorias:editarPersonal'
    delete_url_name = 'tutorias:eliminarPersonal'
    columns = PersonalDocenteListView.columns


class PersonalDocenteDeleteView(StaffRequiredMixin, ProtectedDeleteView):
    model = PersonalDocente
    title = 'Eliminar personal docente'
    description = 'Confirma la eliminación del integrante del directorio.'
    list_url_name = 'tutorias:personal'


class SesionTutoriaListView(StaffRequiredMixin, CrudListView):
    model = SesionTutoria
    title = 'Sesiones de tutoría'
    description = 'Consulta y administra el seguimiento de las tutorías.'
    create_label = 'Nueva sesión'
    create_url_name = 'tutorias:nuevaSesion'
    detail_url_name = 'tutorias:detalleSesion'
    update_url_name = 'tutorias:editarSesion'
    delete_url_name = 'tutorias:eliminarSesion'
    columns = (
        ('Fecha', 'fecha'),
        ('Estudiante', 'estudiante'),
        ('Tutor', 'personal_docente'),
        ('Tema', 'tema'),
    )
    search_fields = (
        'estudiante__matricula',
        'estudiante__nombres',
        'estudiante__apellidos',
        'personal_docente__numero_empleado',
        'personal_docente__nombres',
        'personal_docente__apellidos',
        'tema',
    )
    select_related_fields = ('estudiante', 'personal_docente')


class SesionTutoriaCreateView(StaffRequiredMixin, CrudCreateView):
    model = SesionTutoria
    form_class = SesionTutoriaForm
    title = 'Registrar sesión de tutoría'
    description = 'Asocia un estudiante con su tutor y captura el seguimiento.'
    list_url_name = 'tutorias:sesiones'


class SesionTutoriaUpdateView(StaffRequiredMixin, CrudUpdateView):
    model = SesionTutoria
    form_class = SesionTutoriaForm
    title = 'Editar sesión de tutoría'
    description = 'Actualiza los datos y observaciones de la sesión.'
    list_url_name = 'tutorias:sesiones'


class SesionTutoriaDetailView(StaffRequiredMixin, CrudDetailView):
    model = SesionTutoria
    title = 'Detalle de sesión de tutoría'
    description = 'Revisa la fecha, participantes, tema y observaciones.'
    list_url_name = 'tutorias:sesiones'
    update_url_name = 'tutorias:editarSesion'
    delete_url_name = 'tutorias:eliminarSesion'
    columns = (
        ('Fecha', 'fecha'),
        ('Estudiante', 'estudiante'),
        ('Tutor', 'personal_docente'),
        ('Tema', 'tema'),
        ('Observaciones', 'observaciones'),
    )


class SesionTutoriaDeleteView(StaffRequiredMixin, ProtectedDeleteView):
    model = SesionTutoria
    title = 'Eliminar sesión de tutoría'
    description = 'Confirma la eliminación de esta sesión de seguimiento.'
    list_url_name = 'tutorias:sesiones'
