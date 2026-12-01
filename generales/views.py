from django.shortcuts import render
from django.http import JsonResponse

from catalogos.models import Carrera, Grupo, Materia, Plan
from inscripcion.models import Estudiante
from tutorias.models import PersonalDocente, SesionTutoria


def inicio(request):
    dashboard_stats = [
        {
            'label': 'Carreras',
            'value': Carrera.objects.count(),
            'icon': 'fa-graduation-cap',
            'color': 'primary',
        },
        {
            'label': 'Planes de estudio',
            'value': Plan.objects.count(),
            'icon': 'fa-book-open',
            'color': 'success',
        },
        {
            'label': 'Materias',
            'value': Materia.objects.count(),
            'icon': 'fa-book',
            'color': 'warning',
        },
        {
            'label': 'Grupos',
            'value': Grupo.objects.count(),
            'icon': 'fa-people-group',
            'color': 'info',
        },
    ]

    if request.user.is_staff:
        dashboard_stats.extend([
            {
                'label': 'Estudiantes activos',
                'value': Estudiante.objects.filter(activo=True).count(),
                'icon': 'fa-user-graduate',
                'color': 'primary',
            },
            {
                'label': 'Personal docente',
                'value': PersonalDocente.objects.count(),
                'icon': 'fa-chalkboard-user',
                'color': 'success',
            },
            {
                'label': 'Sesiones de tutoría',
                'value': SesionTutoria.objects.count(),
                'icon': 'fa-comments',
                'color': 'warning',
            },
        ])

    return render(
        request,
        'generales/inicio.html',
        {'dashboard_stats': dashboard_stats},
    )


def home(request):
    return inicio(request)


def json_view(request):
    data = {
        'numControl': '12345','nombre': 'Juan','semestre': '8tavo',
    }
    return JsonResponse(data)

def html(request):
    return render(request, 'index.html')
