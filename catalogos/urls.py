from django.urls import path
from . import views


app_name = 'catalogos'

urlpatterns = [
    path('', views.home, name='index'),
    path(
        'listarCarreras/',
        views.CarreraListView.as_view(),
        name='listarCarreras-legacy',
    ),
    path('carreras/', views.CarreraListView.as_view(), name='listarCarreras'),
    path('carreras/nueva/', views.CarreraCreateView.as_view(), name='nuevaCarrera'),
    path(
        'carreras/<int:carrera_id>/',
        views.CarreraDetailView.as_view(),
        name='detalleCarrera',
    ),
    path(
        'carreras/<int:carrera_id>/editar/',
        views.CarreraUpdateView.as_view(),
        name='editarCarrera',
    ),
    path(
        'carreras/<int:carrera_id>/eliminar/',
        views.CarreraDeleteView.as_view(),
        name='eliminarCarrera',
    ),
    path('planes/', views.PlanListView.as_view(), name='listaPlanes'),
    path('planes/nuevo/', views.PlanCreateView.as_view(), name='nuevoPlan'),
    path('planes/<int:pk>/', views.PlanDetailView.as_view(), name='detallePlan'),
    path(
        'planes/<int:pk>/editar/',
        views.PlanUpdateView.as_view(),
        name='editarPlan',
    ),
    path(
        'planes/<int:pk>/eliminar/',
        views.PlanDeleteView.as_view(),
        name='eliminarPlan',
    ),
    path('materias/', views.MateriaListView.as_view(), name='listaMaterias'),
    path('materias/nueva/', views.MateriaCreateView.as_view(), name='nuevaMateria'),
    path(
        'materias/<int:pk>/',
        views.MateriaDetailView.as_view(),
        name='detalleMateria',
    ),
    path(
        'materias/<int:pk>/editar/',
        views.MateriaUpdateView.as_view(),
        name='editarMateria',
    ),
    path(
        'materias/<int:pk>/eliminar/',
        views.MateriaDeleteView.as_view(),
        name='eliminarMateria',
    ),
    path('grupos/', views.GrupoListView.as_view(), name='listaGrupos'),
    path('grupos/nuevo/', views.GrupoCreateView.as_view(), name='nuevoGrupo'),
    path('grupos/<int:pk>/', views.GrupoDetailView.as_view(), name='detalleGrupo'),
    path(
        'grupos/<int:pk>/editar/',
        views.GrupoUpdateView.as_view(),
        name='editarGrupo',
    ),
    path(
        'grupos/<int:pk>/eliminar/',
        views.GrupoDeleteView.as_view(),
        name='eliminarGrupo',
    ),
]
