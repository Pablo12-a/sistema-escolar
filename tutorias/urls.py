from django.urls import path
from . import views


app_name = 'tutorias'

urlpatterns = [
    path('', views.home, name='index'),
    path('personal/', views.PersonalDocenteListView.as_view(), name='personal'),
    path(
        'personal/nuevo/',
        views.PersonalDocenteCreateView.as_view(),
        name='nuevoPersonal',
    ),
    path(
        'personal/<int:pk>/',
        views.PersonalDocenteDetailView.as_view(),
        name='detallePersonal',
    ),
    path(
        'personal/<int:pk>/editar/',
        views.PersonalDocenteUpdateView.as_view(),
        name='editarPersonal',
    ),
    path(
        'personal/<int:pk>/eliminar/',
        views.PersonalDocenteDeleteView.as_view(),
        name='eliminarPersonal',
    ),
    path('sesiones/', views.SesionTutoriaListView.as_view(), name='sesiones'),
    path(
        'sesiones/nueva/',
        views.SesionTutoriaCreateView.as_view(),
        name='nuevaSesion',
    ),
    path(
        'sesiones/<int:pk>/',
        views.SesionTutoriaDetailView.as_view(),
        name='detalleSesion',
    ),
    path(
        'sesiones/<int:pk>/editar/',
        views.SesionTutoriaUpdateView.as_view(),
        name='editarSesion',
    ),
    path(
        'sesiones/<int:pk>/eliminar/',
        views.SesionTutoriaDeleteView.as_view(),
        name='eliminarSesion',
    ),
]
