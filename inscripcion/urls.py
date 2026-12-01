from django.urls import path
from . import views


app_name = 'inscripcion'

urlpatterns = [
    path('', views.home, name='index'),
    path('estudiantes/', views.EstudianteListView.as_view(), name='estudiantes'),
    path(
        'estudiantes/nuevo/',
        views.EstudianteCreateView.as_view(),
        name='nuevoEstudiante',
    ),
    path(
        'estudiantes/<int:pk>/',
        views.EstudianteDetailView.as_view(),
        name='detalleEstudiante',
    ),
    path(
        'estudiantes/<int:pk>/editar/',
        views.EstudianteUpdateView.as_view(),
        name='editarEstudiante',
    ),
    path(
        'estudiantes/<int:pk>/eliminar/',
        views.EstudianteDeleteView.as_view(),
        name='eliminarEstudiante',
    ),
    path('nueva/', views.accion, {'accion': 'nueva'}, name='nueva'),
    path(
        'requisitos/',
        views.accion,
        {'accion': 'requisitos'},
        name='requisitos',
    ),
    path('estado/', views.accion, {'accion': 'estado'}, name='estado'),
]
