from django.urls import path
from . import views


app_name = 'usuarios'

urlpatterns = [
    path('', views.home, name='index'),
    path('perfiles/', views.PerfilUsuarioListView.as_view(), name='perfiles'),
    path(
        'perfiles/nuevo/',
        views.PerfilUsuarioCreateView.as_view(),
        name='nuevoPerfil',
    ),
    path(
        'perfiles/<int:pk>/',
        views.PerfilUsuarioDetailView.as_view(),
        name='detallePerfil',
    ),
    path(
        'perfiles/<int:pk>/editar/',
        views.PerfilUsuarioUpdateView.as_view(),
        name='editarPerfil',
    ),
    path(
        'perfiles/<int:pk>/eliminar/',
        views.PerfilUsuarioDeleteView.as_view(),
        name='eliminarPerfil',
    ),
    path('registro/', views.register, name='registro'),
    path('salir/', views.logout, name='logout'),
]
