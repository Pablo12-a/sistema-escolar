# Módulo de usuarios

## Esquema

El módulo reutiliza las tablas de autenticación de Django en lugar de definir
un sistema paralelo de contraseñas:

- `auth_user` (modelo `User`): nombre de usuario, contraseña almacenada con
  hash, correo y estado de la cuenta.
- `auth_group` (`Group`): roles del sistema.
- `auth_user_groups`: relación muchos-a-muchos entre usuarios y grupos.
- `auth_permission` y `auth_group_permissions`: permisos por modelo asignables
  a los grupos desde el administrador de Django.
- `usuarios_perfilusuario` (`PerfilUsuario`): relación uno-a-uno con el usuario,
  teléfono y fecha de alta.

Los grupos iniciales propuestos son **Administradores**, **Encargados de
inventario**, **Cajeros** y **Almacenistas**. Cada grupo tiene dos usuarios de
demostración. Los permisos concretos se asignan según las operaciones que cada
rol deba realizar.

## Crear los datos de demostración

Después de aplicar las migraciones, ejecuta:

```powershell
python manage.py migrate
python manage.py crear_usuarios_demo
```

El comando es repetible: no duplica grupos, usuarios ni perfiles. Las cuentas
nuevas quedan inactivas y sin contraseña utilizable; desde `/admin/` un
administrador debe establecer sus contraseñas y activar las cuentas antes de
permitirles iniciar sesión. No se incluyen contraseñas compartidas en el código.

## Páginas principales

- `/usuarios/`
- `/catalogos/`
- `/inscripcion/`
- `/tutorias/`
- `/generales/`

La ruta `/` muestra el inicio del sistema y enlaza a las aplicaciones.
