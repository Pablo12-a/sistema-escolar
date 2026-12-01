from django.shortcuts import render

from generales.crud import (
    CrudCreateView,
    CrudDetailView,
    CrudListView,
    CrudUpdateView,
    ProtectedDeleteView,
)

from .forms import EstudianteForm
from .models import Estudiante


def home(request):
    return render(
        request,
        'inscripcion/index.html',
        {'campus': 'TecNM Campus Apizaco'},
    )


def accion(request, accion):
    detalles = {
        'nueva': {
            'titulo': 'Nueva inscripción',
            'descripcion': (
                'Prepara tus datos personales y académicos para comenzar el '
                'proceso de inscripción en el TecNM Campus Apizaco.'
            ),
            'pasos': [
                'Reúne tu número de control y datos de contacto.',
                'Verifica que la información académica esté actualizada.',
                'Acude al área de Servicios Escolares para completar el trámite.',
            ],
        },
        'requisitos': {
            'titulo': 'Requisitos',
            'descripcion': (
                'Consulta con Servicios Escolares los requisitos y fechas '
                'vigentes para el periodo de inscripción.'
            ),
            'pasos': [
                'Identificación y documentación personal solicitada.',
                'Comprobante de estudios y documentos académicos.',
                'Comprobante de pago, cuando corresponda al trámite.',
            ],
        },
        'estado': {
            'titulo': 'Consultar estado',
            'descripcion': (
                'Para verificar una solicitud, ten a la mano tu número de '
                'control y comunícate con Servicios Escolares del campus.'
            ),
            'pasos': [
                'Localiza tu número de control.',
                'Revisa los avisos oficiales del TecNM Campus Apizaco.',
                'Solicita seguimiento en Servicios Escolares si tienes dudas.',
            ],
        },
    }
    return render(
        request,
        'inscripcion/index.html',
        {
            'accion_seleccionada': detalles[accion],
            'campus': 'TecNM Campus Apizaco',
        },
    )


class EstudianteListView(CrudListView):
    model = Estudiante
    title = 'Estudiantes'
    description = 'Administra los datos personales y académicos del alumnado.'
    create_label = 'Nuevo estudiante'
    create_url_name = 'inscripcion:nuevoEstudiante'
    detail_url_name = 'inscripcion:detalleEstudiante'
    update_url_name = 'inscripcion:editarEstudiante'
    delete_url_name = 'inscripcion:eliminarEstudiante'
    columns = (
        ('Matrícula', 'matricula'),
        ('Nombre', 'nombres'),
        ('Apellidos', 'apellidos'),
        ('Carrera', 'carrera'),
        ('Correo electrónico', 'correo'),
        ('Activo', 'activo'),
    )
    search_fields = (
        'matricula',
        'nombres',
        'apellidos',
        'correo',
        'carrera__nombre',
    )
    select_related_fields = ('carrera',)


class EstudianteCreateView(CrudCreateView):
    model = Estudiante
    form_class = EstudianteForm
    title = 'Registrar estudiante'
    description = 'Completa sus datos personales, carrera y fecha de ingreso.'
    list_url_name = 'inscripcion:estudiantes'


class EstudianteUpdateView(CrudUpdateView):
    model = Estudiante
    form_class = EstudianteForm
    title = 'Editar estudiante'
    description = 'Actualiza los datos personales y académicos del estudiante.'
    list_url_name = 'inscripcion:estudiantes'


class EstudianteDetailView(CrudDetailView):
    model = Estudiante
    title = 'Detalle de estudiante'
    description = 'Información personal y académica del estudiante.'
    list_url_name = 'inscripcion:estudiantes'
    update_url_name = 'inscripcion:editarEstudiante'
    delete_url_name = 'inscripcion:eliminarEstudiante'
    columns = EstudianteListView.columns


class EstudianteDeleteView(ProtectedDeleteView):
    model = Estudiante
    title = 'Eliminar estudiante'
    description = 'Confirma la eliminación del registro del estudiante.'
    list_url_name = 'inscripcion:estudiantes'
