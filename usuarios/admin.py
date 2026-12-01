from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin
from .models import PerfilUsuario


class PerfilUsuarioInline(admin.StackedInline):
    model = PerfilUsuario
    can_delete = False
    extra = 0


@admin.register(PerfilUsuario)
class PerfilUsuarioAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'telefono', 'fecha_alta')
    search_fields = ('usuario__username', 'usuario__first_name', 'usuario__last_name')


Usuario = get_user_model()


class UsuarioAdmin(UserAdmin):
    inlines = (PerfilUsuarioInline,)


admin.site.unregister(Usuario)
admin.site.register(Usuario, UsuarioAdmin)
