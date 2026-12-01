from django.shortcuts import render

from generales.crud import (
    CrudCreateView,
    CrudDetailView,
    CrudListView,
    CrudUpdateView,
    ProtectedDeleteView,
)

from .forms import CarreraForm, GrupoForm, MateriaForm, PlanForm
from .models import Carrera, Grupo, Materia, Plan


def home(request):
    opciones = [
        {
            'clave': 'CAT-001',
            'nombre': 'Estudiantes',
            'categoria': 'Escolar',
            'descripcion': 'Información general y datos de identificación estudiantil.',
            'estado': 'Disponible',
            'actualizacion': 'Catálogo institucional',
            'url': 'inscripcion:estudiantes',
        },
        {
            'clave': 'CAT-002',
            'nombre': 'Carreras',
            'categoria': 'Académico',
            'descripcion': 'Programas educativos impartidos en el campus.',
            'estado': 'Disponible',
            'actualizacion': 'Oferta educativa',
            'url': 'catalogos:listarCarreras',
            'link_label': 'Listar carreras',
        },
        {
            'clave': 'CAT-003',
            'nombre': 'Materias',
            'categoria': 'Académico',
            'descripcion': 'Asignaturas organizadas por programa y semestre.',
            'estado': 'Disponible',
            'actualizacion': 'Planes de estudio',
            'url': 'catalogos:listaMaterias',
        },
        {
            'clave': 'CAT-004',
            'nombre': 'Grupos',
            'categoria': 'Escolar',
            'descripcion': 'Grupos académicos asignados a cada periodo escolar.',
            'estado': 'Disponible',
            'actualizacion': 'Periodo vigente',
            'url': 'catalogos:listaGrupos',
            'link_label': 'Listar grupos',
        },
        {
            'clave': 'CAT-005',
            'nombre': 'Personal docente',
            'categoria': 'Institucional',
            'descripcion': 'Directorio de docentes y áreas de atención.',
            'estado': 'Disponible',
            'actualizacion': 'Directorio del campus',
            'url': 'tutorias:personal',
            'link_label': 'Listar personal',
            'staff_only': True,
        },
        {
            'clave': 'CAT-006',
            'nombre': 'Planes de estudio',
            'categoria': 'Académico',
            'descripcion': 'Planes asociados a cada carrera.',
            'estado': 'Disponible',
            'actualizacion': 'Oferta educativa',
            'url': 'catalogos:listaPlanes',
        },
        {
            'clave': 'CAT-007',
            'nombre': 'Perfiles de usuario',
            'categoria': 'Institucional',
            'descripcion': 'Datos de contacto asociados a las cuentas del portal.',
            'estado': 'Disponible',
            'actualizacion': 'Directorio del campus',
            'url': 'usuarios:perfiles',
            'staff_only': True,
        },
        {
            'clave': 'CAT-008',
            'nombre': 'Sesiones de tutoría',
            'categoria': 'Acompañamiento académico',
            'descripcion': 'Seguimiento de reuniones entre estudiantes y tutores.',
            'estado': 'Disponible',
            'actualizacion': 'Registro de tutorías',
            'url': 'tutorias:sesiones',
            'link_label': 'Listar sesiones',
            'staff_only': True,
        },
    ]
    return render(request, 'catalogos/index.html', {'opciones': opciones})


class CarreraListView(CrudListView):
    model = Carrera
    title = 'Carreras'
    description = 'Administra los programas educativos del campus.'
    create_label = 'Nueva carrera'
    create_url_name = 'catalogos:nuevaCarrera'
    detail_url_name = 'catalogos:detalleCarrera'
    update_url_name = 'catalogos:editarCarrera'
    delete_url_name = 'catalogos:eliminarCarrera'
    columns = (
        ('Clave', 'clave'),
        ('Nombre', 'nombre'),
        ('Duración (años)', 'duracion'),
    )
    search_fields = ('clave', 'nombre')


class CarreraCreateView(CrudCreateView):
    model = Carrera
    form_class = CarreraForm
    title = 'Registrar carrera'
    description = 'Captura la clave, el nombre y la duración del programa.'
    list_url_name = 'catalogos:listarCarreras'


class CarreraUpdateView(CrudUpdateView):
    model = Carrera
    form_class = CarreraForm
    title = 'Editar carrera'
    description = 'Actualiza los datos del programa educativo.'
    list_url_name = 'catalogos:listarCarreras'
    pk_url_kwarg = 'carrera_id'


class CarreraDetailView(CrudDetailView):
    model = Carrera
    title = 'Detalle de carrera'
    description = 'Información del programa educativo seleccionado.'
    list_url_name = 'catalogos:listarCarreras'
    update_url_name = 'catalogos:editarCarrera'
    delete_url_name = 'catalogos:eliminarCarrera'
    columns = CarreraListView.columns
    pk_url_kwarg = 'carrera_id'


class CarreraDeleteView(ProtectedDeleteView):
    model = Carrera
    title = 'Eliminar carrera'
    description = 'Confirma la eliminación del programa educativo.'
    list_url_name = 'catalogos:listarCarreras'
    pk_url_kwarg = 'carrera_id'


class PlanListView(CrudListView):
    model = Plan
    title = 'Planes de estudio'
    description = 'Administra los planes asociados a cada carrera.'
    create_label = 'Nuevo plan'
    create_url_name = 'catalogos:nuevoPlan'
    detail_url_name = 'catalogos:detallePlan'
    update_url_name = 'catalogos:editarPlan'
    delete_url_name = 'catalogos:eliminarPlan'
    columns = (
        ('Carrera', 'carrera'),
        ('Clave', 'clave'),
        ('Nombre', 'nombre'),
    )
    search_fields = ('carrera__nombre', 'clave', 'nombre')
    select_related_fields = ('carrera',)


class PlanCreateView(CrudCreateView):
    model = Plan
    form_class = PlanForm
    title = 'Registrar plan de estudio'
    description = 'Selecciona la carrera a la que pertenece este plan.'
    list_url_name = 'catalogos:listaPlanes'


class PlanUpdateView(CrudUpdateView):
    model = Plan
    form_class = PlanForm
    title = 'Editar plan de estudio'
    description = 'Actualiza la carrera y los datos del plan.'
    list_url_name = 'catalogos:listaPlanes'


class PlanDetailView(CrudDetailView):
    model = Plan
    title = 'Detalle del plan de estudio'
    description = 'Información del plan seleccionado.'
    list_url_name = 'catalogos:listaPlanes'
    update_url_name = 'catalogos:editarPlan'
    delete_url_name = 'catalogos:eliminarPlan'
    columns = PlanListView.columns


class PlanDeleteView(ProtectedDeleteView):
    model = Plan
    title = 'Eliminar plan de estudio'
    description = 'Confirma la eliminación del plan de estudio.'
    list_url_name = 'catalogos:listaPlanes'


class MateriaListView(CrudListView):
    model = Materia
    title = 'Materias'
    description = 'Administra las asignaturas de cada plan y semestre.'
    create_label = 'Nueva materia'
    create_url_name = 'catalogos:nuevaMateria'
    detail_url_name = 'catalogos:detalleMateria'
    update_url_name = 'catalogos:editarMateria'
    delete_url_name = 'catalogos:eliminarMateria'
    columns = (
        ('Plan de estudios', 'plan'),
        ('Clave', 'clave'),
        ('Nombre', 'nombre'),
        ('Semestre', 'semestre'),
        ('Créditos', 'creditos'),
    )
    search_fields = ('plan__nombre', 'plan__carrera__nombre', 'clave', 'nombre')
    select_related_fields = ('plan__carrera',)


class MateriaCreateView(CrudCreateView):
    model = Materia
    form_class = MateriaForm
    title = 'Registrar materia'
    description = 'Asocia la asignatura a un plan e indica semestre y créditos.'
    list_url_name = 'catalogos:listaMaterias'


class MateriaUpdateView(CrudUpdateView):
    model = Materia
    form_class = MateriaForm
    title = 'Editar materia'
    description = 'Actualiza los datos de la asignatura.'
    list_url_name = 'catalogos:listaMaterias'


class MateriaDetailView(CrudDetailView):
    model = Materia
    title = 'Detalle de materia'
    description = 'Información de la asignatura seleccionada.'
    list_url_name = 'catalogos:listaMaterias'
    update_url_name = 'catalogos:editarMateria'
    delete_url_name = 'catalogos:eliminarMateria'
    columns = MateriaListView.columns


class MateriaDeleteView(ProtectedDeleteView):
    model = Materia
    title = 'Eliminar materia'
    description = 'Confirma la eliminación de la asignatura.'
    list_url_name = 'catalogos:listaMaterias'


class GrupoListView(CrudListView):
    model = Grupo
    title = 'Grupos'
    description = 'Administra los grupos por carrera, semestre y periodo.'
    create_label = 'Nuevo grupo'
    create_url_name = 'catalogos:nuevoGrupo'
    detail_url_name = 'catalogos:detalleGrupo'
    update_url_name = 'catalogos:editarGrupo'
    delete_url_name = 'catalogos:eliminarGrupo'
    columns = (
        ('Clave', 'clave'),
        ('Nombre', 'nombre'),
        ('Periodo escolar', 'periodo'),
        ('Semestre', 'semestre'),
        ('Carrera', 'carrera'),
    )
    search_fields = ('clave', 'nombre', 'periodo', 'carrera__nombre')
    select_related_fields = ('carrera',)


class GrupoCreateView(CrudCreateView):
    model = Grupo
    form_class = GrupoForm
    title = 'Registrar grupo'
    description = 'Captura sus datos y selecciona carrera, semestre y periodo.'
    list_url_name = 'catalogos:listaGrupos'


class GrupoUpdateView(CrudUpdateView):
    model = Grupo
    form_class = GrupoForm
    title = 'Editar grupo'
    description = 'Actualiza los datos del grupo académico.'
    list_url_name = 'catalogos:listaGrupos'


class GrupoDetailView(CrudDetailView):
    model = Grupo
    title = 'Detalle de grupo'
    description = 'Información del grupo académico seleccionado.'
    list_url_name = 'catalogos:listaGrupos'
    update_url_name = 'catalogos:editarGrupo'
    delete_url_name = 'catalogos:eliminarGrupo'
    columns = GrupoListView.columns


class GrupoDeleteView(ProtectedDeleteView):
    model = Grupo
    title = 'Eliminar grupo'
    description = 'Confirma la eliminación del grupo académico.'
    list_url_name = 'catalogos:listaGrupos'
