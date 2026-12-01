# Guía técnica del Portal Escolar

## Desarrollo, funcionamiento y explicación del código

**Proyecto:** Portal Escolar del TecNM Campus Apizaco  
**Tecnología principal:** Python 3.13 y Django 6.1  
**Fecha de esta guía:** 25 de noviembre de 2026  
**Audiencia:** estudiantes, desarrolladores y personas que necesiten explicar o mantener la aplicación

---

## Cómo interpretar esta guía

Este documento describe el estado actual del proyecto y reconstruye su evolución a partir de los archivos que existen y del historial de trabajo disponible en esta conversación. No se encontró un historial Git ni otro registro completo de cada cambio original; por ello, cuando no es posible demostrar exactamente cuándo se creó un archivo, la guía explica **qué hace hoy** y distingue esa explicación de la cronología conocida.

La expresión “línea por línea” se aborda por líneas y bloques lógicos: se explica cada importación, campo, configuración, clase, método, ruta, plantilla y prueba relevante del desarrollo funcional. Los archivos generados automáticamente por Django (por ejemplo, migraciones) se explican por operación y efecto en la base de datos. No se copia el valor de la clave secreta ni información de cuentas reales.

---

## Índice

1. [Resumen del sistema](#1-resumen-del-sistema)
2. [Evolución reconstruida del proyecto](#2-evolución-reconstruida-del-proyecto)
3. [Preparar el entorno](#3-preparar-el-entorno)
4. [Estructura y responsabilidades](#4-estructura-y-responsabilidades)
5. [Arquitectura de una petición](#5-arquitectura-de-una-petición)
6. [Configuración principal](#6-configuración-principal)
7. [Modelos y relaciones](#7-modelos-y-relaciones)
8. [Formularios y validación](#8-formularios-y-validación)
9. [Reutilización del CRUD](#9-reutilización-del-crud)
10. [Las cinco operaciones CRUD](#10-las-cinco-operaciones-crud)
11. [Rutas y direcciones](#11-rutas-y-direcciones)
12. [Interfaz, plantillas y Bootstrap](#12-interfaz-plantillas-y-bootstrap)
13. [Acceso, sesión y permisos](#13-acceso-sesión-y-permisos)
14. [Migraciones y base de datos](#14-migraciones-y-base-de-datos)
15. [Datos de demostración](#15-datos-de-demostración)
16. [Pruebas automatizadas](#16-pruebas-automatizadas)
17. [Guía de uso del sitio](#17-guía-de-uso-del-sitio)
18. [Cómo añadir otro módulo](#18-cómo-añadir-otro-módulo)
19. [Diagnóstico de problemas comunes](#19-diagnóstico-de-problemas-comunes)
20. [Aspectos pendientes antes de producción](#20-aspectos-pendientes-antes-de-producción)
21. [Glosario](#21-glosario)
22. [Mapa de archivos explicados](#22-mapa-de-archivos-explicados)

---

## 1. Resumen del sistema

El Portal Escolar es una aplicación web construida con Django. Presenta una página institucional, navegación común, acceso y registro de usuarios, información de inscripción, catálogos académicos y pantallas administrativas para mantener información mediante CRUD.

CRUD es el acrónimo de:

- **C — Create:** crear un registro.
- **R — Read:** consultar o listar registros.
- **U — Update:** modificar un registro existente.
- **D — Delete:** eliminarlo después de confirmar.

En el estado descrito aquí existen los siguientes modelos académicos, institucionales y de identidad:

1. `Carrera`
2. `Plan`
3. `Materia`
4. `Grupo`
5. `Estudiante`
6. `PersonalDocente`
7. `SesionTutoria`
8. `PerfilUsuario`, asociado al modelo de usuario de Django.

Son ocho modelos contando el perfil de usuario. Cinco pertenecen al dominio académico principal (Carrera, Plan, Materia, Grupo y Estudiante); PersonalDocente y PerfilUsuario cubren el directorio institucional y la cuenta de acceso, mientras que SesionTutoria registra el seguimiento académico.

Las operaciones web usan un conjunto de vistas y plantillas compartidas. Así, cada modelo puede tener su propio listado y formulario sin duplicar la misma lógica de paginación, búsqueda, confirmación y diseño.

### Alcance funcional actual

| Área | Funciones implementadas |
|---|---|
| Inicio | Página institucional y navegación del portal. |
| Catálogos | Accesos a estudiantes, carreras, materias, grupos, planes y personal. |
| Carreras | CRUD, búsqueda, paginación y protección ante relaciones dependientes. |
| Planes | CRUD, búsqueda, paginación y protección ante materias asociadas. |
| Materias | CRUD, búsqueda y relación con un plan de estudios. |
| Grupos | CRUD, búsqueda y relación con una carrera. |
| Estudiantes | CRUD, búsqueda y relación con una carrera. |
| Personal docente | CRUD; acceso restringido a usuarios `is_staff`. |
| Sesiones de tutoría | CRUD para registrar estudiante, tutor, fecha, tema y observaciones; acceso restringido a usuarios `is_staff`. |
| Perfiles | CRUD; acceso restringido a usuarios `is_staff`. |
| Inscripción | Páginas informativas para nueva inscripción, requisitos y estado. |
| Datos de demostración | Comando idempotente para generar datos académicos ficticios. |
| Administración | Modelos registrados en Django Admin. |

---

## 2. Evolución reconstruida del proyecto

Esta cronología se limita a hechos disponibles. La estructura contiene código anterior a los cambios descritos y no existe un registro histórico completo que permita atribuir con precisión todas las líneas a una fecha.

### Etapa A: proyecto Django y aplicaciones

El proyecto ya tenía una estructura Django llamada `proy1`, con aplicaciones para `catalogos`, `usuarios`, `inscripcion`, `tutorias` y `generales`. Las aplicaciones separan responsabilidades, pero pueden relacionarse a través de modelos y URLs.

Al comenzar el trabajo disponible, `Carrera` existía como modelo, `Plan` ya aparecía en una migración temprana, `PerfilUsuario` estaba relacionado con el usuario estándar de Django, y algunas aplicaciones todavía no tenían modelos propios. También había páginas informativas y rutas de navegación.

### Etapa B: error de configuración de base de datos

Al ejecutar `python manage.py runserver`, Django fallaba durante la importación de settings porque se accedía directamente a `os.environ["POSTGRES_PASSWORD"]`. La variable no estaba configurada en ese PowerShell y Python lanzó `KeyError`.

Se ajustó la selección de base de datos para que:

- use PostgreSQL si existe `POSTGRES_PASSWORD`;
- de lo contrario, use el archivo SQLite local `db.sqlite3`.

La intención fue permitir que el desarrollo local arranque sin inventar una contraseña. Django `check` pasó después del cambio en los entornos probados.

### Etapa C: Bootstrap en la tabla de carreras

La plantilla de carreras ya presentaba filas HTML. Se agregaron clases Bootstrap a la tabla —estilo rayado, hover, bordes y alineación—, y a los controles de editar, eliminar y crear carrera.

La biblioteca Bootstrap ya se cargaba desde la plantilla base. Por esa razón bastó asignar clases en el HTML; no fue necesario instalar una librería Python.

### Etapa D: CRUD académico compartido

Se amplió el trabajo de “una tabla de carreras” a CRUD reutilizables para carreras y los modelos académicos relacionados. Se creó una capa común en `generales.crud`, formularios con clases Bootstrap, plantillas de lista/detalle/formulario/confirmación y rutas con nombres.

### Etapa E: nuevos modelos académicos

Se añadieron `Estudiante` y `Materia`, conectados respectivamente a `Carrera` y `Plan`. Se generaron y aplicaron migraciones. Se agregaron pantallas para los modelos, pruebas de las operaciones y registros de ejemplo para que los listados no estuvieran vacíos.

### Etapa F: enlaces visibles desde Catálogos

Se actualizó el directorio de Catálogos para ofrecer enlaces que llegan directamente a cada listado. El enlace de carreras quedó rotulado “Listar carreras”. Después se incorporó el enlace “Listar grupos” y el enlace “Listar personal”.

### Etapa G: grupos y personal docente

A petición del usuario, y después de confirmar los campos, se implementaron `Grupo` y `PersonalDocente`, sus formularios, vistas, rutas, administración Django, migraciones, pruebas y registros ficticios. Las páginas de personal docente exigen una cuenta autorizada.

### Etapa H: seguimiento interactivo de tutorías

Se añadió `SesionTutoria` para relacionar a un estudiante con un integrante del personal docente y guardar fecha, tema y observaciones. Se habilitó el CRUD de sesiones reutilizando las vistas genéricas y plantillas Bootstrap existentes. El acceso está limitado a `is_staff`; las sesiones aparecen como tarjeta en Tutorías y como acceso staff-only en Catálogos. El comando de datos de ejemplo también genera tres sesiones ficticias. Las relaciones protegidas impiden eliminar por error un estudiante o tutor con sesiones.

### Etapa I: guía actual

Esta guía reúne el comportamiento presente, explica las piezas principales del código y muestra cómo ejecutar, comprobar y extender el sistema. Las pruebas reportadas en el ciclo de desarrollo validaron el conjunto de funcionalidades existente; el resultado exacto del comando de prueba más reciente debe comprobarse de nuevo si el proyecto cambió desde entonces.

---

## 3. Preparar el entorno

### 3.1 Requisitos observados

El entorno revisado para este proyecto tenía Python 3.13 y Django 6.1.1 en un entorno virtual `.venv`. También tenía el adaptador `psycopg` para PostgreSQL y `python-dotenv`; la aplicación no necesitó instalar un paquete adicional para las plantillas Bootstrap.

La versión y los paquetes instalados pueden variar en otra computadora. Para comprobarlos desde el entorno virtual:

```powershell
.\.venv\Scripts\python.exe --version
.\.venv\Scripts\python.exe -m django --version
```

### 3.2 Activar el entorno virtual

Desde PowerShell, en la carpeta del proyecto:

```powershell
.\.venv\Scripts\Activate.ps1
```

Cuando la activación no sea posible, se puede invocar directamente el ejecutable:

```powershell
.\.venv\Scripts\python.exe manage.py check
```

Esto evita ejecutar accidentalmente otra instalación de Python global.

### 3.3 Iniciar el sitio

```powershell
python manage.py runserver
```

La dirección de desarrollo predeterminada de Django suele ser `http://127.0.0.1:8000/`. Es un servidor para desarrollo, no un servidor de producción.

### 3.4 Comandos básicos

```powershell
python manage.py check
python manage.py showmigrations
python manage.py migrate
python manage.py test
```

- `check` valida la configuración y ciertos errores del proyecto.
- `showmigrations` muestra cuáles migraciones conoce y cuáles se han aplicado.
- `migrate` lleva el esquema de la base de datos al estado definido por las migraciones.
- `test` ejecuta las pruebas automatizadas.

---

## 4. Estructura y responsabilidades

```text
proy1/
├── manage.py
├── db.sqlite3
├── proy1/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── templates/
│   ├── base.html
│   └── crud/
│       ├── list.html
│       ├── form.html
│       ├── detail.html
│       └── confirm_delete.html
├── generales/
│   ├── crud.py
│   ├── forms.py
│   ├── views.py
│   └── urls.py
├── catalogos/
│   ├── models.py
│   ├── forms.py
│   ├── views.py
│   ├── urls.py
│   ├── admin.py
│   ├── tests.py
│   ├── migrations/
│   └── management/commands/
├── inscripcion/
├── tutorias/
└── usuarios/
```

### Qué significa cada nivel

- **Proyecto `proy1/`:** configuración que coordina todas las aplicaciones.
- **Aplicación Django:** unidad que agrupa modelos, vistas, formularios, rutas, pruebas y migraciones de una función.
- **`models.py`:** describe los datos y las relaciones que Django traduce al esquema de la base.
- **`forms.py`:** define qué campos se capturan, cómo se validan y qué widgets HTML se usan.
- **`views.py`:** recibe la petición, obtiene o modifica datos y decide qué respuesta devolver.
- **`urls.py`:** asigna un patrón URL a una vista.
- **`templates/`:** construye el HTML que recibe el navegador.
- **`admin.py`:** configura la interfaz administrativa incluida con Django.
- **`tests.py`:** comprueba con peticiones simuladas que las rutas y operaciones funcionen.
- **`migrations/`:** historial ejecutable de cambios del esquema.
- **`management/commands/`:** comandos de terminal propios del proyecto.

---

## 5. Arquitectura de una petición

Cuando una persona visita una página, ocurre este recorrido:

1. El navegador envía una petición HTTP a una dirección, por ejemplo `/catalogos/carreras/`.
2. Django consulta `proy1/urls.py`, que incluye el conjunto de rutas de `catalogos`.
3. `catalogos/urls.py` identifica la ruta `carreras/` y selecciona `CarreraListView`.
4. La vista pide al ORM los objetos `Carrera`, aplica filtros de búsqueda si existe `?q=...` y limita el conjunto para la paginación.
5. Django entrega los objetos y los metadatos de interfaz a `templates/crud/list.html`.
6. La plantilla extiende `templates/base.html`, inserta el contenido de la tabla y produce HTML.
7. El navegador interpreta el HTML y aplica las clases CSS de Bootstrap.

En una operación de guardado:

1. El formulario envía una petición POST con el token CSRF.
2. El formulario Django convierte los datos a tipos apropiados y valida requisitos.
3. Si hay errores, se devuelve el formulario con mensajes.
4. Si todo es válido, `CreateView` o `UpdateView` guarda el modelo.
5. La vista redirige al listado.

Para eliminar, primero se muestra una confirmación con GET. Solo el POST que incluye CSRF ejecuta la eliminación. En modelos relacionados, `on_delete=PROTECT` y la captura de `ProtectedError` impiden perder datos dependientes silenciosamente.

---

## 6. Configuración principal

### Archivo: `proy1/settings.py`

#### Imports y raíz del proyecto

- `import os` permite consultar variables del sistema operativo, necesarias para la configuración de PostgreSQL.
- `from pathlib import Path` se usa para formar rutas de archivos sin concatenar texto manualmente.
- `BASE_DIR = Path(__file__).resolve().parent.parent` calcula la carpeta raíz del proyecto tomando como punto de partida el archivo `settings.py`.

#### Clave, modo de depuración y hosts

- `SECRET_KEY` es una clave privada que Django utiliza para funciones de seguridad. El archivo actual tiene una clave de desarrollo escrita en el código. Su valor no se reproduce en esta guía.
- `DEBUG = True` hace que Django muestre herramientas e información detallada durante desarrollo. No debe permanecer habilitado en producción.
- `ALLOWED_HOSTS = []` no configura nombres de dominio de producción; habrá que ajustarlo al desplegar.

#### Aplicaciones instaladas

`INSTALLED_APPS` combina componentes Django (`admin`, `auth`, `sessions`, etc.) con las aplicaciones del sistema (`catalogos`, `usuarios`, `inscripcion`, `tutorias`, `generales`). Django usa esa lista para descubrir modelos, migraciones, rutas administrativas y plantillas.

#### Middleware

La lista `MIDDLEWARE` procesa peticiones y respuestas en cadena. Incluye protección de seguridad, sesiones, normalización de URL, protección CSRF, autenticación, mensajes y protección contra iframes no deseados.

#### Rutas y plantillas

- `ROOT_URLCONF = 'proy1.urls'` establece el módulo de rutas principal.
- `TEMPLATES` usa el backend de Django, activa plantillas dentro de las apps (`APP_DIRS=True`) y establece `templates/` como carpeta común.
- Los `context_processors` añaden a las plantillas la petición, usuario autenticado, mensajes y permisos.
- `WSGI_APPLICATION` y el módulo ASGI especifican puntos de entrada del servidor.

#### Selección de base de datos

El bloque condicional comprueba si existe `POSTGRES_PASSWORD`:

- Si existe, configura el backend PostgreSQL y lee nombre, usuario, contraseña, host y puerto del entorno. Los valores predeterminados son para desarrollo y no sustituyen credenciales válidas del servidor.
- Si no existe, el backend es SQLite y el archivo se coloca en `BASE_DIR / 'db.sqlite3'`.

La decisión resolvió el error `KeyError` al iniciar Django sin la variable de contraseña. El nombre SQLite/usuario no se pasan al motor SQLite; solo se usa el archivo.

#### Validadores, idioma y zona horaria

- `AUTH_PASSWORD_VALIDATORS` conecta las reglas estándar para contraseñas de Django.
- `LANGUAGE_CODE = 'es'` selecciona español.
- `TIME_ZONE = 'America/Mexico_City'` fija la zona horaria del proyecto.
- `USE_I18N` activa traducción y formatos localizados.
- `USE_TZ` permite trabajar con fechas y horas conscientes de zona.
- `STATIC_URL` define el prefijo de archivos estáticos.

#### Configuración de correo

El diccionario `MAILERS` declara un backend de consola, pero Django espera normalmente `EMAIL_BACKEND` como setting. Por ello, no se debe asumir que `MAILERS` basta para configurar el correo estándar de Django sin verificar una integración específica.

### Archivo: `proy1/urls.py`

- `from django.contrib import admin` importa las rutas del administrador.
- `include` delega una parte de las rutas a una aplicación.
- `path` define cada prefijo.
- `path('admin/', admin.site.urls)` conecta el panel administrativo.
- `path('', include(...generales...))` hace que el inicio del portal esté en `/`.
- El prefijo `generales/` conserva además una ruta alternativa de compatibilidad.
- Los prefijos `usuarios/`, `catalogos/`, `inscripcion/` y `tutorias/` conectan cada sección.
- `namespace` permite usar nombres de ruta cualificados, por ejemplo `catalogos:listarCarreras`, evitando depender de escribir URLs fijas en plantillas.

### Archivo: `manage.py`

Este archivo es el punto de entrada para comandos. Importa `os` y `sys`, establece `DJANGO_SETTINGS_MODULE` en `proy1.settings`, importa `execute_from_command_line` y pasa `sys.argv` a Django. Así, `manage.py migrate` y `manage.py runserver` usan la misma configuración.

---

## 7. Modelos y relaciones

Un modelo Django es una clase Python que representa una entidad persistente. Cada campo se convierte en una columna; cada instancia representa una fila.

### 7.1 Carrera — `catalogos/models.py`

| Campo | Tipo | Significado |
|---|---|---|
| `clave` | `CharField`, máximo 10, único | Identificador legible del programa. |
| `nombre` | `CharField`, máximo 50 | Nombre visible de la carrera. |
| `duracion` | `IntegerField` con mínimo 1 | Duración en años; el validador rechaza valores menores que uno en formularios/model validation. |

`__str__` devuelve el nombre de la carrera. Django lo muestra en listas de selección, páginas administrativas y representaciones de objetos relacionados.

### 7.2 Plan — `catalogos/models.py`

| Campo | Tipo | Significado |
|---|---|---|
| `carrera` | `ForeignKey` a `Carrera` | Cada plan pertenece a una carrera. |
| `clave` | `CharField`, máximo 20, único | Identificador global del plan. |
| `nombre` | `CharField`, máximo 50 | Nombre descriptivo del plan. |

`on_delete=PROTECT` impide borrar una Carrera cuando todavía existen planes que la referencian. `related_name='planes'` permite consultar `carrera.planes`. `verbose_name` es la etiqueta humana del campo. `__str__` presenta el nombre del plan.

### 7.3 Materia — `catalogos/models.py`

| Campo | Tipo | Significado |
|---|---|---|
| `plan` | `ForeignKey` a `Plan` con `PROTECT` | El plan al que pertenece la asignatura. |
| `clave` | `CharField`, máximo 20, único | Código de la asignatura. |
| `nombre` | `CharField`, máximo 100 | Nombre de la materia. |
| `semestre` | entero pequeño positivo, mínimo 1 | Semestre recomendado. |
| `creditos` | entero pequeño positivo, mínimo 1 | Créditos de la asignatura. |

`Meta.ordering` ordena materias primero por carrera, luego por plan, semestre y nombre. Los metadatos `verbose_name` y `verbose_name_plural` definen nombres de presentación. `__str__` combina clave y nombre para distinguir materias en selectores.

### 7.4 Grupo — `catalogos/models.py`

| Campo | Tipo | Significado |
|---|---|---|
| `carrera` | `ForeignKey` a `Carrera` con `PROTECT` | Programa al que pertenece el grupo. |
| `clave` | texto de hasta 20 caracteres | Clave como `1A`. |
| `nombre` | texto de hasta 50 caracteres | Nombre legible del grupo. |
| `periodo` | texto de hasta 20 caracteres | Periodo escolar, por ejemplo `2025-2`. |
| `semestre` | entero positivo, mínimo 1 | Semestre del grupo. |

La restricción `UniqueConstraint(fields=('carrera', 'clave', 'periodo'))` permite reutilizar una clave en otra carrera o periodo, pero no duplicar el mismo grupo para esa combinación. `Meta.ordering` organiza los listados y `__str__` muestra clave, nombre y periodo.

### 7.5 Estudiante — `inscripcion/models.py`

| Campo | Tipo | Significado |
|---|---|---|
| `matricula` | texto de hasta 20, único | Identificador escolar. |
| `nombres` | texto de hasta 80 | Nombre(s). |
| `apellidos` | texto de hasta 100 | Apellidos. |
| `correo` | `EmailField`, opcional | Correo validado como dirección de correo. |
| `carrera` | `ForeignKey` a `Carrera`, `PROTECT` | Carrera del estudiante. |
| `fecha_ingreso` | `DateField` | Fecha de ingreso. |
| `activo` | `BooleanField`, predeterminado verdadero | Estado académico del registro. |

El orden predeterminado es por apellidos y nombres. El método `__str__` agrega matrícula y nombre completo. Los campos se organizan por propósitos: identificación, contacto, relación académica, ingreso y estado.

### 7.6 PersonalDocente — `tutorias/models.py`

| Campo | Tipo | Significado |
|---|---|---|
| `numero_empleado` | texto de hasta 20, único | Identificador laboral. |
| `nombres`, `apellidos` | campos de texto | Identidad del integrante. |
| `correo` | `EmailField` obligatorio | Correo de contacto. |
| `telefono` | texto opcional | Teléfono de contacto. |
| `especialidad` | texto de hasta 100 | Área de conocimiento. |

La ordenación predeterminada es por apellidos y nombres. `__str__` genera una etiqueta con número de empleado y nombre.

### 7.7 SesionTutoria — `tutorias/models.py`

Este modelo registra una reunión de seguimiento entre un estudiante y un tutor:

| Campo | Tipo | Significado |
|---|---|---|
| `estudiante` | `ForeignKey` a `Estudiante`, `PROTECT` | Estudiante atendido en la sesión. |
| `personal_docente` | `ForeignKey` a `PersonalDocente`, `PROTECT` | Docente que actúa como tutor. |
| `fecha` | `DateField` | Día de la sesión. |
| `tema` | texto de hasta 150 caracteres | Motivo o asunto tratado. |
| `observaciones` | texto largo opcional | Notas de seguimiento. |

`related_name='sesiones_tutoria'` permite consultar las sesiones desde el estudiante o el tutor. `PROTECT` impide borrar cualquiera de esas personas mientras tenga sesiones registradas. El orden predeterminado es desde la fecha más reciente; `__str__` identifica la sesión mediante fecha y estudiante.

### 7.8 PerfilUsuario — `usuarios/models.py`

Este modelo extiende la cuenta de Django con datos complementarios:

- `settings.AUTH_USER_MODEL` evita acoplarse a una clase de usuario concreta.
- `OneToOneField` significa que cada cuenta puede tener como máximo un perfil y cada perfil pertenece a una sola cuenta.
- `on_delete=CASCADE` hace que al eliminarse la cuenta se elimine su perfil.
- `related_name='perfil'` permite acceder a `usuario.perfil`.
- `telefono` acepta texto vacío.
- `fecha_alta` se rellena automáticamente al crear el registro.
- `Meta.ordering` ordena perfiles por nombre de usuario.
- `__str__` devuelve una etiqueta usando el nombre de usuario.

### 7.9 Diagrama conceptual

```text
Carrera 1 ───── N Plan 1 ───── N Materia
   │
   ├─────────── N Estudiante
   │
   └─────────── N Grupo

Cuenta Django 1 ───── 0..1 PerfilUsuario

Estudiante 1 ───── N SesionTutoria N ───── 1 PersonalDocente
```

La cifra `1 ─ N` indica que un padre puede tener varios registros hijos. `PROTECT` conserva relaciones académicas y el historial de tutorías; `CASCADE` en perfil refleja que el perfil no tiene sentido sin su cuenta.

---

## 8. Formularios y validación

### Archivo común: `generales/forms.py`

`BootstrapModelForm` hereda de `forms.ModelForm`, por lo tanto conserva la construcción y validación de formularios desde un modelo.

En `__init__`:

1. Llama a `super().__init__` para que Django inicialice los campos.
2. Recorre `self.fields.values()`.
3. Si el widget es una casilla (`CheckboxInput`), añade `form-check-input`.
4. Si es un selector (`Select` o `SelectMultiple`), añade `form-select`.
5. Para los demás widgets, añade `form-control`.
6. Guarda la clase CSS en `widget.attrs['class']`, conservando cualquier clase previa.

Esto centraliza el aspecto de formularios y evita tener que repetir clases Bootstrap en cada HTML.

### Formularios por app

#### `catalogos/forms.py`

- `CarreraForm` usa `Carrera` y expone clave, nombre y duración. El rótulo de duración incluye “años” y el widget numérico sugiere mínimo uno.
- `PlanForm` expone carrera, clave y nombre. Django convierte `carrera` en selector porque es una clave foránea.
- `MateriaForm` expone plan, clave, nombre, semestre y créditos. Los campos numéricos reciben atributo HTML `min=1`.
- `GrupoForm` expone clave, nombre, periodo, semestre y carrera; semestre es numérico.

#### `inscripcion/forms.py`

`EstudianteForm` declara explícitamente los campos del formulario. El widget `DateInput` con `type=date` deja que el navegador presente un selector de fecha. Carrera es un selector relacional y activo es una casilla.

#### `tutorias/forms.py`

`PersonalDocenteForm` publica los seis campos del modelo: número de empleado, nombres, apellidos, correo, teléfono y especialidad.

`SesionTutoriaForm` expone el estudiante, tutor, fecha, tema y observaciones. Django genera selectores para las relaciones; el widget de fecha usa el control HTML `date` y observaciones se presenta en un área de texto de cuatro renglones.

#### `usuarios/forms.py`

- `RegistroUsuarioForm` hereda de `UserCreationForm`, que gestiona contraseña y confirmación de contraseña.
- Añade nombres, apellidos y correo obligatorios para el registro.
- En `Meta`, usa `get_user_model()` para respetar el modelo configurado por Django.
- `PerfilUsuarioForm` permite elegir una cuenta y capturar teléfono; la fecha de alta se genera en el modelo.

---

## 9. Reutilización del CRUD

### Archivo: `generales/crud.py`

El objetivo de esta capa es reunir el comportamiento que se repite entre modelos. Las vistas específicas solo declaran qué modelo, campos visibles, búsquedas, títulos y rutas deben utilizar.

### 9.1 `CrudListView`

Hereda de `ListView`, la vista genérica de Django para mostrar un conjunto de objetos.

#### Atributos de clase

- `template_name`: apunta a `crud/list.html`.
- `context_object_name='records'`: nombre de la colección disponible en la plantilla.
- `paginate_by=20`: máximo de 20 objetos por página.
- `title`, `description` y `create_label`: texto presentado al usuario.
- `create_url_name`, `detail_url_name`, `update_url_name`, `delete_url_name`: identificadores de ruta, no URLs escritas a mano.
- `columns`: pares de etiqueta y nombre de atributo del modelo.
- `search_fields`: campos por los que se filtra.
- `select_related_fields`: relaciones que conviene recuperar en una sola consulta SQL.

#### Método `get_queryset`

1. `super().get_queryset()` obtiene la colección base del modelo.
2. `select_related(*self.select_related_fields)` optimiza las relaciones de tipo ForeignKey/OneToOne declaradas en cada vista.
3. Si el QuerySet no viene ordenado, `order_by('pk')` crea un orden estable. Un orden fijo es importante para que páginas consecutivas no salten registros.
4. Lee el parámetro HTTP `q` y quita espacios a los extremos.
5. Cuando hay búsqueda y campos configurados, construye un objeto `Q`.
6. Cada búsqueda usa `__icontains`, que significa “contiene, sin distinguir mayúsculas”.
7. El operador OR (`|=`) combina alternativas: coincide si el texto está en cualquiera de los campos.
8. `queryset.filter(search)` aplica el filtro antes de paginar.

#### Método `get_context_data`

1. `super()` prepara el contexto estándar de Django, que incluye información de paginación.
2. Obtiene los registros de la página actual.
3. Añade título, descripción, botón de alta y encabezados de la tabla.
4. Resuelve nombres de rutas con `reverse`; los nombres definidos en `urls.py` son la fuente de las direcciones.
5. Convierte cada objeto en una fila con celdas y enlaces de detalle/edición/eliminación.
6. Marca valores booleanos para que la plantilla los dibuje con una etiqueta “Sí/No”.

### 9.2 `CrudFormMixin`, `CrudCreateView` y `CrudUpdateView`

- `CrudFormMixin` comparte el nombre de plantilla `crud/form.html`, título, descripción y ruta de regreso.
- `get_success_url()` usa `reverse` para volver a la lista después de guardar.
- `get_context_data()` agrega etiquetas de página y `is_update`, que permite distinguir alta de edición.
- `CrudCreateView` combina el mixin con `CreateView`: crea un objeto nuevo cuando el formulario POST es válido.
- `CrudUpdateView` combina el mixin con `UpdateView`: carga una instancia existente, la presenta y guarda cambios validados.

Los `pass` de estas dos clases no son funciones vacías por accidente: indican que toda la implementación se obtiene de las clases padre y la configuración específica de cada subclase.

### 9.3 `CrudDetailView`

Hereda de `DetailView`:

- carga un objeto por su clave primaria;
- agrega título, descripción, enlaces y una lista de (etiqueta, valor);
- utiliza `crud/detail.html`.

### 9.4 `ProtectedDeleteView`

Hereda de `DeleteView`, pero personaliza el borrado:

- `get_success_url()` regresa al listado;
- `get_context_data()` expone la información de confirmación y un mensaje de bloqueo;
- `form_valid()` intenta eliminar solo después del POST;
- `ProtectedError` se captura cuando el modelo tiene dependencias protegidas;
- en ese caso se vuelve a mostrar la confirmación con HTTP 409 y una explicación;
- si el borrado funciona, `HttpResponseRedirect` envía al usuario al listado.

La captura es específica: no oculta errores ajenos a la integridad referencial.

---

## 10. Las cinco operaciones CRUD

En cada modelo, la estructura repetida es equivalente:

### Crear

La ruta de alta usa una `CrudCreateView`; la vista enlaza el modelo con su formulario. GET dibuja el formulario vacío. POST valida CSRF y campos; si son válidos, guarda y redirige a la lista.

### Leer lista

`CrudListView` consulta el modelo. Construye cabeceras a partir de `columns`, admite `?q=texto`, ordena y pagina el conjunto. La plantilla muestra enlaces a las operaciones por registro.

### Leer detalle

`CrudDetailView` consulta un registro por `pk` y presenta las parejas `columns`. Desde esa página se accede a editar, eliminar y regresar.

### Actualizar

`CrudUpdateView` carga el objeto identificado por `pk` y el formulario inicializa sus valores. Solo se escriben los campos incluidos en `Meta.fields`.

### Eliminar

GET muestra una confirmación; POST confirma. Los modelos con relaciones `PROTECT` no se eliminan si tienen dependencias. La respuesta 409 da un mensaje en vez de borrar entidades relacionadas.

### Configuración por modelo

| Modelo | Clase de listado | Campos que aparecen | Campos buscables |
|---|---|---|---|
| Carrera | `CarreraListView` | Clave, nombre, duración | Clave, nombre |
| Plan | `PlanListView` | Carrera, clave, nombre | Carrera, clave, nombre |
| Materia | `MateriaListView` | Plan, clave, nombre, semestre, créditos | Plan, carrera, clave, nombre |
| Grupo | `GrupoListView` | Clave, nombre, periodo, semestre, carrera | Clave, nombre, periodo, carrera |
| Estudiante | `EstudianteListView` | Matrícula, nombres, apellidos, carrera, correo, activo | Matrícula, nombres, apellidos, correo, carrera |
| PerfilUsuario | `PerfilUsuarioListView` | Usuario, teléfono, fecha de alta | Usuario, nombre, apellido, teléfono |
| PersonalDocente | `PersonalDocenteListView` | Número, nombre, apellidos, correo, teléfono, especialidad | Número, nombre, apellidos, correo, especialidad |
| SesionTutoria | `SesionTutoriaListView` | Fecha, estudiante, tutor, tema | Matrícula/nombre del estudiante, número/nombre del tutor, tema |

En cada clase de listado, la lista `columns` controla a la vez los encabezados y qué atributos se muestran. `search_fields` define búsqueda. `select_related_fields` evita una consulta adicional por cada carrera, usuario, estudiante o tutor mostrado.

---

## 11. Rutas y direcciones

Las direcciones están definidas en las URLs de cada aplicación y usan nombres para que el código no dependa de la ruta textual. Los patrones actuales son:

### Catálogos

| Dirección | Nombre de ruta | Acción |
|---|---|---|
| `/catalogos/` | `catalogos:index` | Directorio de catálogos. |
| `/catalogos/carreras/` | `catalogos:listarCarreras` | Listar carreras. |
| `/catalogos/carreras/nueva/` | `catalogos:nuevaCarrera` | Crear carrera. |
| `/catalogos/carreras/<id>/` | `catalogos:detalleCarrera` | Ver carrera. |
| `/catalogos/carreras/<id>/editar/` | `catalogos:editarCarrera` | Modificar carrera. |
| `/catalogos/carreras/<id>/eliminar/` | `catalogos:eliminarCarrera` | Confirmar eliminación. |
| `/catalogos/planes/` | `catalogos:listaPlanes` | Listar planes. |
| `/catalogos/planes/nuevo/` | `catalogos:nuevoPlan` | Crear plan. |
| `/catalogos/planes/<id>/` | `catalogos:detallePlan` | Ver plan. |
| `/catalogos/planes/<id>/editar/` | `catalogos:editarPlan` | Modificar plan. |
| `/catalogos/planes/<id>/eliminar/` | `catalogos:eliminarPlan` | Eliminar plan. |
| `/catalogos/materias/` | `catalogos:listaMaterias` | Listar materias. |
| `/catalogos/materias/nueva/` | `catalogos:nuevaMateria` | Crear materia. |
| `/catalogos/materias/<id>/` | `catalogos:detalleMateria` | Ver materia. |
| `/catalogos/materias/<id>/editar/` | `catalogos:editarMateria` | Modificar materia. |
| `/catalogos/materias/<id>/eliminar/` | `catalogos:eliminarMateria` | Eliminar materia. |
| `/catalogos/grupos/` | `catalogos:listaGrupos` | Listar grupos. |
| `/catalogos/grupos/nuevo/` | `catalogos:nuevoGrupo` | Crear grupo. |
| `/catalogos/grupos/<id>/` | `catalogos:detalleGrupo` | Ver grupo. |
| `/catalogos/grupos/<id>/editar/` | `catalogos:editarGrupo` | Modificar grupo. |
| `/catalogos/grupos/<id>/eliminar/` | `catalogos:eliminarGrupo` | Eliminar grupo. |

La ruta histórica `/catalogos/listarCarreras/` se conserva como alias para no romper un enlace anterior.

### Inscripción, usuarios y tutorías

- Estudiantes: `/inscripcion/estudiantes/` y rutas `nuevoEstudiante`, `detalleEstudiante`, `editarEstudiante`, `eliminarEstudiante`.
- Perfiles: `/usuarios/perfiles/` y sus rutas de alta, detalle, edición y eliminación.
- Personal docente: `/tutorias/personal/` y sus rutas de alta, detalle, edición y eliminación.
- Sesiones de tutoría: `/tutorias/sesiones/`, alta `/tutorias/sesiones/nueva/`, detalle `/tutorias/sesiones/<id>/`, edición y eliminación. Todas requieren una cuenta staff.
- Acceso de usuarios: `/usuarios/`, registro `/usuarios/registro/`, salida `/usuarios/salir/`.
- Inscripción informativa: `/inscripcion/nueva/`, `/inscripcion/requisitos/`, `/inscripcion/estado/`.

`<int:pk>` indica que la ruta espera un entero como identificador. `reverse('app:nombre')` traduce un nombre lógico a su URL; `{% url ... %}` hace lo mismo desde una plantilla.

---

## 12. Interfaz, plantillas y Bootstrap

### 12.1 Plantilla base: `templates/base.html`

Esta es la estructura que comparten las pantallas.

- `<!DOCTYPE html>` activa el modo HTML moderno del navegador.
- `<html lang="es">` declara el idioma.
- `{% load static %}` habilita la etiqueta de archivos estáticos de Django.
- `charset`, `viewport` y `theme-color` controlan codificación y presentación móvil.
- `{% block title %}` deja a cada plantilla cambiar el título de la pestaña.
- El `<link>` CDN carga Bootstrap 5.3.3 con `integrity` y `crossorigin`.
- El segundo `<link>` carga Font Awesome para iconos.
- Las reglas CSS propias definen variables, sidebar, barra superior, tipografía y soporte responsivo.
- El bloque de navegación usa el namespace y nombre de ruta para marcar el módulo activo.
- El bloque `{% block titulo %}` cambia el encabezado principal.
- `{% block descripcion %}` añade texto contextual de la página.
- `{% block contenido %}` es el área que cada subplantilla rellena.
- El pie muestra el año actual con `{% now "Y" %}`.
- Bootstrap JS y el script final controlan el menú lateral adaptable.

La plantilla también conserva estilos heredados del portal. Las pantallas CRUD nuevas usan utilidades Bootstrap directamente. La regla `.submenu a:not(.btn)` evita que el estilo antiguo de enlaces convierta en botones manuales aquellos enlaces que ya tienen una clase Bootstrap `btn`.

### 12.2 Listado: `templates/crud/list.html`

- `{% extends "base.html" %}` hereda el marco general.
- Los bloques de título y descripción reciben valores dinámicos de la vista.
- `card`, `card-header` y `card-body` forman el contenedor visual.
- `paginator.count` muestra el total filtrado.
- `create_url` y `create_label` generan el botón apropiado a cada modelo.
- El formulario de búsqueda usa GET; por ello la búsqueda aparece en la dirección y puede compartirse.
- El campo `q` conserva el texto buscado.
- `table-responsive` permite desplazarse horizontalmente en pantallas pequeñas.
- `table`, `table-striped`, `table-hover`, `table-bordered` y `align-middle` son clases Bootstrap para formato, bandas, resaltado, bordes y alineación.
- El encabezado se construye con un bucle sobre `columns`.
- Cada fila presenta sus celdas, convirtiendo valores booleanos a insignias “Sí/No”.
- Los botones de detalle, edición y eliminación utilizan URLs resueltas desde la vista.
- `{% empty %}` muestra un estado vacío cuando la consulta no tiene resultados.
- La paginación conserva el valor `q` en los enlaces Anterior/Siguiente.

### 12.3 Formulario: `templates/crud/form.html`

- Itera sobre los campos que definió `ModelForm`.
- Añade etiquetas asociadas al `id_for_label`.
- Distingue casillas de verificación para usar `form-check`.
- Señala campos obligatorios con un asterisco visual.
- Presenta `help_text`, errores individuales y errores generales.
- `csrf_token` protege las operaciones POST.
- Botón Guardar envía; Cancelar vuelve a la lista.

### 12.4 Detalle: `templates/crud/detail.html`

- Encabezado presenta `object`, la representación `__str__` del modelo.
- `details` se recorre en pares de etiqueta/valor.
- Los valores booleanos se representan con insignias de Bootstrap.
- Los botones llevan a editar, eliminar y listado.

### 12.5 Confirmación: `templates/crud/confirm_delete.html`

- Se utiliza una tarjeta con borde rojo para enfatizar una acción destructiva.
- El nombre del objeto aparece antes de confirmar.
- El botón de borrado está dentro de un formulario POST con CSRF.
- Si `ProtectedDeleteView` detectó relaciones protegidas, presenta alerta y no muestra el botón de confirmación.
- Siempre se ofrece volver al listado.

### 12.6 Catálogos y otras páginas

`catalogos/templates/catalogos/index.html` itera el directorio enviado por `home()`. Cada fila muestra clave, nombre, categoría, descripción, estado, referencia y botón de administración. La etiqueta del botón puede ser “Listar carreras”, “Listar grupos”, “Listar personal” o “Listar sesiones”. Para personal, perfiles y sesiones se muestra una nota de acceso autorizado si el usuario no es `is_staff`; el permiso real lo vuelve a verificar la vista, no solo el texto de la interfaz.

`inscripcion/templates/inscripcion/index.html` muestra los accesos informativos y el botón de administrar estudiantes. Cuando se abre una acción, presenta el título, descripción y pasos correspondientes.

`usuarios/templates/usuarios/index.html` cambia entre sesión iniciada y formulario de acceso/registro. La sección de perfil solo ofrece el enlace de administración de perfiles a personal `is_staff`.

`tutorias/templates/tutorias/index.html` mantiene el texto de orientación académica y agrega tarjetas de Bootstrap para sesiones y personal docente. El enlace para administrarlas se muestra a personal `is_staff`; otros usuarios ven un aviso. Las vistas aplican el permiso de nuevo, por lo que la condición de plantilla solo mejora la interfaz y no es una barrera de seguridad.

Las plantillas antiguas de Carrera (`listarCarreras.html`, `formularioCarrera.html`, `confirmarEliminarCarrera.html`) pertenecen al primer flujo de CRUD. Las rutas actuales usan las vistas reutilizables y `templates/crud/`; esas plantillas viejas pueden seguir en el repositorio, pero no son las plantillas configuradas para las nuevas `CrudListView`/`CrudFormMixin`.

---

## 13. Acceso, sesión y permisos

### Inicio de sesión

En `usuarios/views.py`, `home(request)` construye `AuthenticationForm` con los datos POST cuando se envía el formulario. Si la petición es POST y `is_valid()` es verdadero:

1. `get_user()` obtiene el usuario autenticado.
2. `auth_login()` crea la sesión autenticada.
3. `redirect('generales:index')` lleva al inicio.

Una petición GET muestra el formulario de inicio de sesión y el formulario de registro.

### Registro

`register(request)` crea `RegistroUsuarioForm`. Cuando el POST es válido:

1. `save()` crea la cuenta y almacena la contraseña de forma segura conforme al sistema de Django.
2. `auth_login()` inicia sesión automáticamente.
3. Se redirige al inicio.

Si hay errores, la plantilla vuelve a mostrarse con los mensajes.

### Cerrar sesión

`@require_POST` restringe el cierre a POST; `auth_logout()` limpia la sesión. Esto evita que un simple enlace GET ejecute la acción.

### Personal autorizado

`StaffRequiredMixin` combina `LoginRequiredMixin` y `UserPassesTestMixin`:

- la primera parte requiere una sesión;
- `test_func()` retorna `request.user.is_staff`;
- un usuario sin sesión se redirige a `usuarios:index`;
- un usuario que inició sesión pero no es staff recibe rechazo de acceso (403).

Este mixin se aplica tanto a la lista como a alta, detalle, edición y borrado de perfiles y personal docente. La seguridad se controla en servidor; ocultar un botón no sería suficiente.

### Grupos de usuario de demostración

`usuarios/management/commands/crear_usuarios_demo.py` contiene la constante `GRUPOS_DEMO`, un comando para preparar grupos y cuentas ficticias:

- `get_user_model()` usa el modelo de usuario configurado.
- `Group.objects.get_or_create()` evita crear grupos duplicados.
- Los usuarios nuevos se crean inactivos.
- `set_unusable_password()` garantiza que no puedan iniciar sesión con una contraseña inventada.
- Cada usuario se vincula al grupo con `usuario.groups.add(grupo)`.
- Se crea su perfil si aún no existe.
- `@transaction.atomic` mantiene la carga como una unidad de base de datos.

Estos usuarios de demostración no son credenciales de acceso; deben activarse y asignárseles una contraseña desde un proceso autorizado para poder usarlos.

---

## 14. Migraciones y base de datos

Una migración convierte los cambios de modelos en pasos repetibles para crear o cambiar tablas. No se debe editar la base manualmente para simular una migración.

### Cadena relevante

- `catalogos/0001_initial.py`: crea Carrera.
- `catalogos/0002_plan.py`: agrega Plan y su relación inicial con Carrera.
- `catalogos/0003_...py`: ajusta campos y relación de Plan, y crea Materia.
- `inscripcion/0001_initial.py`: crea Estudiante y declara dependencia de la migración de catálogos.
- `catalogos/0004_grupo.py`: crea Grupo y su restricción única por carrera/clave/periodo.
- `tutorias/0001_initial.py`: crea PersonalDocente.
- `tutorias/0002_sesiontutoria.py`: crea SesionTutoria y sus claves foráneas a Estudiante y PersonalDocente.
- `usuarios/0001_initial.py`: crea PerfilUsuario dependiendo del modelo de autenticación configurado.

Los archivos de migración importan clases de Django, definen `dependencies` y una lista `operations`. `CreateModel` crea tabla; `AlterField` altera una columna o relación. Las dependencias garantizan que la tabla referenciada exista antes de crear su clave foránea.

### Flujo después de cambiar un modelo

```powershell
python manage.py makemigrations
python manage.py migrate
python manage.py showmigrations
```

`makemigrations` genera la descripción del cambio. `migrate` la aplica a la base elegida por `settings.py`. `showmigrations` sirve para confirmar el estado aplicado.

### SQLite y PostgreSQL

- SQLite usa un solo archivo, `db.sqlite3`, práctico para desarrollo local.
- PostgreSQL requiere servidor activo, base, usuario y contraseña válidos.
- La configuración selecciona PostgreSQL cuando se exporta `POSTGRES_PASSWORD`; las demás variables pueden ajustarse con `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_HOST` y `POSTGRES_PORT`.
- Si se cambia de SQLite a PostgreSQL, las bases son separadas: hay que ejecutar `migrate` para crear el esquema en PostgreSQL. Las filas de SQLite no aparecen automáticamente en PostgreSQL.

---

## 15. Datos de demostración

### Comando académico

El comando `catalogos/management/commands/cargar_datos_academicos_demo.py` crea ejemplos relacionados de carreras, planes, materias, estudiantes, grupos, personal docente y sesiones de tutoría.

#### Imports

- `date` construye la fecha de ingreso de los estudiantes ficticios.
- `BaseCommand` integra el programa al sistema `manage.py`.
- `transaction` permite ejecutar la carga atómicamente.
- Se importan los modelos que serán cargados.

#### Constantes de datos

- `CARRERAS_DEMO` es una tupla de diccionarios; cada elemento agrupa una carrera, su plan, materias y estudiantes.
- `GRUPOS_DEMO` lista clave, nombre, periodo, semestre y clave de carrera.
- `PERSONAL_DEMO` contiene identificadores y datos completamente ficticios para pruebas.
- `SESIONES_TUTORIA_DEMO` relaciona matrículas y números de empleado de ejemplo con fecha, tema y notas ficticias.
- Los correos usan dominios `example.com` reservados para ejemplos.

#### Método `handle`

- Inicializa contadores de registros creados.
- Recorre cada configuración de carrera.
- Usa `get_or_create(clave=...)` para no repetir registros y solo define datos iniciales mediante `defaults`.
- Crea un Plan asociado a la carrera resuelta.
- Recorre materias y estudiantes relacionados.
- Después busca carreras para crear grupos, con `get_or_create` usando los campos que identifican el grupo.
- Al final prepara personal por número de empleado.
- Crea las sesiones relacionando estudiante y docente ya cargados; `get_or_create` evita repetir la misma combinación de participantes, fecha y tema.
- Imprime el número de registros nuevos por categoría.

`@transaction.atomic` asegura que un fallo no deje la carga a medias. La idempotencia significa que ejecutar de nuevo el comando produce cero duplicados; no modifica registros ya existentes.

### Uso

```powershell
python manage.py cargar_datos_academicos_demo
```

En el estado de la base local después de las cargas realizadas hay cinco grupos, cinco docentes y tres sesiones de tutoría ficticias. La salida del comando cuenta únicamente los registros nuevos; las cantidades dependen de si ya existían datos y de la base activa.

---

## 16. Pruebas automatizadas

Las pruebas usan `django.test.TestCase`; cada prueba trabaja con una base aislada para no alterar la base local real.

### Pruebas de catálogos

`catalogos/tests.py` crea una Carrera y un Plan para usar como datos base. Comprueba:

- que la tabla se entrega con la clase visual Bootstrap;
- que se ve el detalle;
- que se crea, modifica y elimina una carrera;
- que el filtro `q` muestra coincidencias;
- que no se puede borrar una Carrera con dependencias protegidas;
- operaciones CRUD para Plan y Materia;
- operaciones CRUD para Grupo;
- que el directorio de Catálogos presenta enlaces para grupos, personal y sesiones;
- que la carga de demostración crea relaciones, no cambia una Carrera existente y no duplica datos académicos ni sesiones al ejecutarse dos veces.

`setUpTestData()` prepara datos una vez por clase para mejorar velocidad. `reverse()` resuelve nombres de URL. `assertContains`, `assertRedirects`, `assertEqual` y `assertFalse` verifican contenido, navegación y efectos.

### Pruebas de estudiantes

`inscripcion/tests.py` cubre registro, búsqueda, detalle, cambio de estado activo y eliminación de Estudiante.

### Pruebas de personal docente

`tutorias/tests.py` comprueba alta, lista, búsqueda, detalle, actualización y borrado de un docente y una sesión de tutoría. Verifica además que las sesiones se enlacen desde Catálogos, que un usuario no autenticado sea redirigido, que un usuario común reciba 403 y que no se eliminen estudiantes o tutores con sesiones.

### Pruebas de usuarios y navegación

`usuarios/tests.py` cubre:

- respuesta correcta de las páginas principales;
- enlaces del menú;
- disponibilidad de la ruta de compatibilidad `/generales/`;
- acciones informativas de inscripción;
- enlaces de Catálogos;
- login/logout;
- registro y rechazo de contraseñas distintas;
- creación repetible de cuentas demo;
- CRUD de PerfilUsuario y control staff.

### Validación recomendada antes de entregar cambios

```powershell
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
```

El primer comando valida configuración; el segundo confirma que no se olvidó generar migraciones; el tercero prueba el comportamiento de las aplicaciones.

---

## 17. Guía de uso del sitio

1. Inicia el servidor con `python manage.py runserver`.
2. Abre `http://127.0.0.1:8000/`.
3. Entra a Catálogos.
4. Usa el botón “Listar carreras”, “Listar grupos” u otro acceso visible.
5. En una tabla, escribe en Buscar y pulsa el botón para filtrar.
6. Pulsa “Nuevo ...” para crear un elemento.
7. En cada fila usa Ver, Editar o Eliminar.
8. En Eliminar, confirma con el botón POST. Si existen dependencias protegidas, lee el aviso y resuelve esas relaciones primero.
9. Para personal y perfiles, inicia sesión con una cuenta cuyo indicador `is_staff` esté activo.

Las páginas de inscripción tienen también acciones informativas: iniciar inscripción, consultar requisitos y consultar estado. No equivalen a un trámite transaccional oficial: el contenido actual orienta a contactar Servicios Escolares.

---

## 18. Cómo añadir otro módulo

Para agregar, por ejemplo, un modelo `Aula`, sigue una secuencia coherente:

1. **Definir el modelo** en la app que corresponde: campos, restricciones, relaciones, orden y `__str__`.
2. **Crear un `ModelForm`** que herede de `BootstrapModelForm` y exponga solo campos editables.
3. **Añadir vistas**: una lista con título, columnas, búsqueda y nombres de rutas; vistas de alta, edición, detalle y eliminación.
4. **Registrar rutas** en el `urls.py` de la app; asignar nombres únicos y usar `<int:pk>` para registros.
5. **Añadir acceso de navegación** si el usuario debe llegar al módulo desde Catálogos.
6. **Registrar en Admin** si hace falta mantenimiento desde el panel de Django.
7. **Generar migración:** `python manage.py makemigrations`.
8. **Aplicarla localmente:** `python manage.py migrate`.
9. **Escribir pruebas** para listado, búsqueda, guardado, modificación, eliminación, restricciones y permisos.
10. **Validar** con `check`, `makemigrations --check --dry-run` y `test`.

La decisión más importante es el modelo y su relación. Las pantallas comunes no sustituyen reglas de negocio específicas; si un modelo necesita filtros por usuario, permisos o flujo especial, hay que implementarlos en la vista/servidor y probarlos.

---

## 19. Diagnóstico de problemas comunes

### `KeyError: 'POSTGRES_PASSWORD'`

La variable de entorno no está presente. Con la configuración de desarrollo, Django debe usar SQLite si no se define. Si se pretende usar PostgreSQL, configura `POSTGRES_PASSWORD` y las demás variables de conexión con valores de tu servidor.

### `OperationalError` al conectar con PostgreSQL

Comprueba servidor, puerto, base, usuario, contraseña, servicio y conectividad. Verifica qué variables ve el proceso antes de ejecutar `runserver`; no pongas claves en capturas o documentos compartidos.

### `no such table` o tabla inexistente

La migración no está aplicada a la base activa. Ejecuta `python manage.py showmigrations` y después `python manage.py migrate`. Confirma que el comando se ejecuta con el mismo entorno y configuración del servidor.

### El catálogo aparece vacío

Comprueba que se cargaron los datos en la misma base, que la relación padre existe y que el filtro de búsqueda está limpio. Si se desean ejemplos, ejecuta `cargar_datos_academicos_demo`.

### Un enlace da 404 o NoReverseMatch

Revisa el `name` de la ruta, el namespace y los parámetros `pk`/`carrera_id`. En plantilla usa `{% url %}`; en Python usa `reverse()`. Asegúrate de incluir el `urls.py` de la app en `proy1/urls.py`.

### Usuario redirigido o recibe 403

Las rutas de PersonalDocente, SesionTutoria y PerfilUsuario requieren una sesión activa y `is_staff=True`. Un usuario estándar no obtiene acceso aunque conozca la URL.

### No se puede borrar un registro

Es posible que `PROTECT` esté funcionando correctamente. Revisa las materias, planes, grupos o estudiantes que referencian la entidad. Elimina o reasigna las dependencias mediante una operación autorizada.

### No se ven estilos Bootstrap

La plantilla base carga Bootstrap por CDN. Confirma conexión a internet, que la plantilla extienda `base.html`, que no haya bloque CSS sobrescribiendo `.btn`/`.table` y que el HTML contenga las clases Bootstrap esperadas.

---

## 20. Aspectos pendientes antes de producción

La aplicación está preparada para desarrollo y demostración. Antes de publicarla se deben revisar, como mínimo:

1. **Secreto Django:** la configuración actual contiene una clave de desarrollo codificada en `settings.py`. Debe reemplazarse por una variable secreta segura y rotarse; no se debe incluir en repositorios.
2. **Modo DEBUG:** `DEBUG=True` es inadecuado en producción. Debe ser `False`.
3. **Hosts permitidos:** establecer `ALLOWED_HOSTS` con dominios válidos.
4. **HTTPS y cookies:** configurar HTTPS, cookies seguras y encabezados según la plataforma de despliegue.
5. **Base de datos:** usar PostgreSQL gestionado, respaldos, usuario de mínimo privilegio y secretos fuera del código.
6. **Autorización:** `is_staff` es un control amplio. Para diferentes roles de estudiante, docente y administrador, conviene modelar permisos específicos y políticas de acceso por objeto.
7. **Privacidad:** limitar exposición de teléfono, correo y demás datos personales; revisar retención y auditoría.
8. **Dependencias:** el proyecto no mostró un manifiesto de dependencias en la raíz al momento de la inspección; conviene crear/actualizar uno con versiones compatibles.
9. **Archivos estáticos:** configurar `collectstatic` y un servidor de archivos estáticos para producción.
10. **Política de correo:** configurar el setting de correo correcto y credenciales protegidas cuando se envíen notificaciones reales.
11. **Datos de ejemplo:** no confundir registros ficticios de demostración con información real; en producción no cargar datos de prueba sin aprobación.
12. **Contenido institucional:** validar periodos, requisitos, URLs de imágenes y nombres con la organización.

---

## 21. Glosario

| Término | Explicación |
|---|---|
| App / aplicación Django | Módulo funcional que contiene modelos, vistas, rutas, formularios y pruebas. |
| ORM | Capa de Django que consulta y modifica la base usando objetos Python. |
| Modelo | Definición de una entidad persistente y sus campos. |
| Migración | Instrucción versionada que cambia el esquema de base de datos. |
| Vista | Código que responde a una petición HTTP. |
| Vista genérica | Clase Django que implementa un patrón web común, como listar o editar. |
| URL namespace | Prefijo lógico para evitar colisiones entre nombres de ruta. |
| ModelForm | Formulario Django generado desde un modelo. |
| ForeignKey | Relación de varios registros hacia un registro padre. |
| OneToOneField | Relación única entre dos registros. |
| `PROTECT` | Impide borrar el objeto mientras haya filas dependientes. |
| CSRF | Falsificación de petición entre sitios; Django usa token para proteger POST. |
| Bootstrap | Framework CSS/JS utilizado para dar formato adaptable a tablas, formularios y botones. |
| `is_staff` | Indicador estándar Django para permitir acceso al sitio administrativo y controles usados aquí. |
| Idempotente | Repetir una acción no produce duplicados ni cambios inesperados. |
| `select_related` | Optimización ORM para traer relaciones ForeignKey en la consulta principal. |
| HTTP 403 | La petición se entendió, pero no tiene autorización. |
| HTTP 409 | Conflicto con el estado actual, utilizado aquí para relaciones que impiden borrar. |

---

## 22. Mapa de archivos explicados

| Archivo | Responsabilidad |
|---|---|
| `manage.py` | Arranque de comandos Django. |
| `proy1/settings.py` | Apps, middleware, plantillas, base de datos, idioma y seguridad. |
| `proy1/urls.py` | Enrutamiento principal del proyecto. |
| `generales/crud.py` | Comportamiento reutilizable de listas, formularios, detalles y eliminación. |
| `generales/forms.py` | Clases Bootstrap para campos de ModelForm. |
| `catalogos/models.py` | Carrera, Plan, Materia y Grupo. |
| `catalogos/forms.py` | Formularios de catálogos. |
| `catalogos/views.py` | Directorio y vistas CRUD de entidades de catálogo. |
| `catalogos/urls.py` | Rutas de Catálogos. |
| `catalogos/admin.py` | Listas, filtros y búsquedas administrativas. |
| `catalogos/tests.py` | Pruebas de catálogos, grupos y comando de ejemplo. |
| `inscripcion/models.py` | Modelo Estudiante. |
| `inscripcion/forms.py` | Formulario de estudiante. |
| `inscripcion/views.py` | Información de inscripción y CRUD de estudiante. |
| `inscripcion/urls.py` | Rutas de inscripción y estudiantes. |
| `inscripcion/admin.py` | Configuración de Estudiante en Admin. |
| `inscripcion/tests.py` | Pruebas de CRUD de estudiantes. |
| `tutorias/models.py` | Modelos PersonalDocente y SesionTutoria. |
| `tutorias/forms.py` | Formularios de personal docente y sesiones. |
| `tutorias/views.py` | Página informativa y CRUD staff-only de personal y sesiones. |
| `tutorias/urls.py` | Rutas de tutorías, personal y sesiones. |
| `tutorias/admin.py` | Configuración administrativa del directorio y las sesiones. |
| `tutorias/tests.py` | Pruebas de CRUD, relaciones y permisos. |
| `tutorias/migrations/0002_sesiontutoria.py` | Creación de la tabla y relaciones de las sesiones. |
| `tutorias/templates/tutorias/index.html` | Página de Tutorías con accesos a sesiones y personal. |
| `usuarios/models.py` | Perfil relacionado uno a uno con usuario. |
| `usuarios/forms.py` | Registro y formulario de perfil. |
| `usuarios/views.py` | Inicio/cierre de sesión, registro y CRUD protegido de perfiles. |
| `usuarios/urls.py` | Rutas de usuario y perfiles. |
| `usuarios/admin.py` | Perfil inline en el usuario y configuración de Admin. |
| `usuarios/management/commands/crear_usuarios_demo.py` | Creación repetible de cuentas demo inactivas. |
| `catalogos/management/commands/cargar_datos_academicos_demo.py` | Datos ficticios enlazados para los catálogos. |
| `templates/base.html` | Diseño y navegación que comparten las páginas. |
| `templates/crud/list.html` | Lista Bootstrap con búsqueda y paginación. |
| `templates/crud/form.html` | Alta y edición Bootstrap. |
| `templates/crud/detail.html` | Detalle de objeto. |
| `templates/crud/confirm_delete.html` | Confirmación y bloqueo de eliminación. |
| `catalogos/templates/catalogos/index.html` | Directorio de catálogos y enlaces. |
| `inscripcion/templates/inscripcion/index.html` | Página informativa y acceso a estudiantes. |
| `usuarios/templates/usuarios/index.html` | Inicio de sesión y registro. |

---

## Cierre

El Portal Escolar se organiza con el patrón habitual de Django: los modelos describen datos, los formularios validan entradas, las vistas gestionan solicitudes, las URLs conectan direcciones con vistas y las plantillas componen la interfaz. La abstracción `generales.crud` concentra el comportamiento visual y operativo común, mientras que cada aplicación especifica el modelo y sus reglas.

Para presentar el proyecto, una demostración clara es abrir Catálogos, listar una carrera, mostrar su detalle, registrar un grupo asociado a una carrera, buscar un estudiante, editar una materia y finalmente enseñar que una entidad relacionada no se elimina hasta resolver sus dependencias. Esa secuencia muestra tanto las operaciones CRUD como las relaciones del modelo y la protección de datos.
