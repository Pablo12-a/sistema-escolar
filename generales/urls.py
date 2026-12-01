
from django.urls import path
from . import views

app_name = 'generales'

urlpatterns = [
    path('', views.inicio, name='index'),
    path('home/', views.home, name='home'),
    path('json/', views.json_view, name='json'),
    path('html/', views.html, name='html'),
]