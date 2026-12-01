from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from usuarios.management.commands.crear_usuarios_demo import GRUPOS_DEMO
from usuarios.models import PerfilUsuario


class InicioAplicacionesTests(TestCase):
    def test_paginas_de_aplicacion(self):
        paginas = (
            ('generales:index', 'Sistema de gestión escolar'),
            ('catalogos:index', 'Directorio de opciones'),
            ('inscripcion:index', 'Acciones de inscripción'),
            ('tutorias:index', 'Acompañamiento académico'),
            ('usuarios:index', 'Iniciar sesión'),
        )
        for nombre_ruta, texto in paginas:
            with self.subTest(ruta=nombre_ruta):
                respuesta = self.client.get(reverse(nombre_ruta))
                self.assertEqual(respuesta.status_code, 200)
                self.assertContains(respuesta, texto)

    def test_enlaces_del_menu_usan_rutas_de_django(self):
        respuesta = self.client.get(reverse('generales:index'))

        for nombre_ruta in (
            'generales:index',
            'catalogos:index',
            'inscripcion:index',
            'tutorias:index',
            'usuarios:index',
        ):
            self.assertContains(respuesta, reverse(nombre_ruta))

    def test_ruta_antigua_generales_sigue_disponible(self):
        respuesta = self.client.get('/generales/')

        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, 'Sistema de gestión escolar')

    def test_pagina_de_inscripciones_muestra_espacio_para_imagen(self):
        respuesta = self.client.get(reverse('inscripcion:index'))

        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, 'Inscripciones')
        self.assertContains(respuesta, 'portal.ine.mx/wp-content/uploads/2019/07/Despen-Tutorial1-Registro.png')
        self.assertContains(respuesta, reverse('inscripcion:nueva'))

    def test_acciones_de_inscripcion_abren_su_pagina(self):
        acciones = (
            ('inscripcion:nueva', 'Nueva inscripción'),
            ('inscripcion:requisitos', 'Requisitos'),
            ('inscripcion:estado', 'Consultar estado'),
        )
        for nombre_ruta, titulo in acciones:
            with self.subTest(ruta=nombre_ruta):
                respuesta = self.client.get(reverse(nombre_ruta))
                self.assertEqual(respuesta.status_code, 200)
                self.assertContains(respuesta, titulo)
                self.assertContains(respuesta, 'TecNM Campus Apizaco')
                self.assertContains(respuesta, '¿Qué puedes hacer?')

    def test_catalogos_muestra_campos_y_registros_de_ejemplo(self):
        respuesta = self.client.get(reverse('catalogos:index'))

        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, 'Clave')
        self.assertContains(respuesta, 'Categoría')
        self.assertContains(respuesta, 'Estado')
        self.assertContains(respuesta, 'CAT-005')
        self.assertContains(respuesta, 'Personal docente')
        self.assertContains(respuesta, 'Listar carreras')
        self.assertContains(
            respuesta,
            reverse('catalogos:listarCarreras'),
        )

    def test_formulario_de_usuario_permite_iniciar_y_cerrar_sesion(self):
        usuario = get_user_model().objects.create_user(
            username='alumno',
            password='ClaveSegura123!',
        )

        respuesta = self.client.post(
            reverse('usuarios:index'),
            {'username': usuario.username, 'password': 'ClaveSegura123!'},
        )

        self.assertRedirects(respuesta, reverse('generales:index'))
        self.assertTrue(respuesta.wsgi_request.user.is_authenticated)

        respuesta = self.client.post(reverse('usuarios:logout'))

        self.assertRedirects(respuesta, reverse('usuarios:index'))
        self.assertFalse(respuesta.wsgi_request.user.is_authenticated)

    def test_formulario_de_registro_crea_cuenta_y_inicia_sesion(self):
        respuesta = self.client.post(
            reverse('usuarios:registro'),
            {
                'username': 'nueva_alumna',
                'first_name': 'María',
                'last_name': 'López',
                'email': 'maria.lopez@example.com',
                'password1': 'ClaveSegura123!',
                'password2': 'ClaveSegura123!',
            },
        )

        self.assertRedirects(respuesta, reverse('generales:index'))
        self.assertTrue(respuesta.wsgi_request.user.is_authenticated)
        self.assertTrue(
            get_user_model().objects.filter(username='nueva_alumna').exists()
        )
        usuario = get_user_model().objects.get(username='nueva_alumna')
        self.assertEqual(usuario.first_name, 'María')
        self.assertEqual(usuario.last_name, 'López')
        self.assertEqual(usuario.email, 'maria.lopez@example.com')

    def test_registro_rechaza_contrasenas_distintas(self):
        respuesta = self.client.post(
            reverse('usuarios:registro'),
            {
                'username': 'nueva_alumna',
                'first_name': 'María',
                'last_name': 'López',
                'email': 'maria.lopez@example.com',
                'password1': 'ClaveSegura123!',
                'password2': 'OtraClaveSegura123!',
            },
        )

        self.assertEqual(respuesta.status_code, 200)
        self.assertIn('password2', respuesta.context['register_form'].errors)
        self.assertFalse(
            get_user_model().objects.filter(username='nueva_alumna').exists()
        )


class CrearUsuariosDemoTests(TestCase):
    def test_crea_cuatro_grupos_y_dos_usuarios_inactivos_por_grupo(self):
        call_command('crear_usuarios_demo')

        Usuario = get_user_model()
        self.assertEqual(
            set(Group.objects.values_list('name', flat=True)),
            set(GRUPOS_DEMO),
        )
        self.assertEqual(Usuario.objects.count(), 8)
        self.assertEqual(PerfilUsuario.objects.count(), 8)

        for nombre_grupo, usernames in GRUPOS_DEMO.items():
            grupo = Group.objects.get(name=nombre_grupo)
            self.assertEqual(
                set(grupo.user_set.values_list('username', flat=True)),
                set(usernames),
            )
            for usuario in grupo.user_set.all():
                self.assertFalse(usuario.is_active)
                self.assertFalse(usuario.has_usable_password())

    def test_comando_es_idempotente(self):
        call_command('crear_usuarios_demo')
        call_command('crear_usuarios_demo')

        self.assertEqual(Group.objects.count(), 4)
        self.assertEqual(get_user_model().objects.count(), 8)
        self.assertEqual(PerfilUsuario.objects.count(), 8)


class PerfilUsuarioCrudTests(TestCase):
    def setUp(self):
        Usuario = get_user_model()
        self.administrador = Usuario.objects.create_user(
            username='administrador',
            password='ClaveSegura123!',
            is_staff=True,
        )
        self.usuario = Usuario.objects.create_user(
            username='alumna',
            password='ClaveSegura123!',
        )
        self.client.force_login(self.administrador)

    def test_perfil_crud(self):
        crear_url = reverse('usuarios:nuevoPerfil')
        self.assertEqual(self.client.get(crear_url).status_code, 200)
        respuesta = self.client.post(
            crear_url,
            {'usuario': self.usuario.pk, 'telefono': '2461234567'},
        )
        self.assertRedirects(respuesta, reverse('usuarios:perfiles'))
        perfil = PerfilUsuario.objects.get(usuario=self.usuario)

        self.assertContains(
            self.client.get(reverse('usuarios:perfiles')),
            self.usuario.username,
        )
        self.assertEqual(
            self.client.get(
                reverse('usuarios:detallePerfil', kwargs={'pk': perfil.pk})
            ).status_code,
            200,
        )

        respuesta = self.client.post(
            reverse('usuarios:editarPerfil', kwargs={'pk': perfil.pk}),
            {'usuario': self.usuario.pk, 'telefono': '2467654321'},
        )
        self.assertRedirects(respuesta, reverse('usuarios:perfiles'))
        perfil.refresh_from_db()
        self.assertEqual(perfil.telefono, '2467654321')

        respuesta = self.client.post(
            reverse('usuarios:eliminarPerfil', kwargs={'pk': perfil.pk})
        )
        self.assertRedirects(respuesta, reverse('usuarios:perfiles'))
        self.assertFalse(PerfilUsuario.objects.filter(pk=perfil.pk).exists())

    def test_perfiles_solo_disponibles_para_personal_autorizado(self):
        self.client.logout()
        respuesta = self.client.get(reverse('usuarios:perfiles'))
        self.assertEqual(respuesta.status_code, 302)
        self.assertTrue(respuesta.url.startswith(reverse('usuarios:index')))

        usuario_regular = get_user_model().objects.create_user(
            username='usuario_regular',
            password='ClaveSegura123!',
        )
        self.client.force_login(usuario_regular)
        self.assertEqual(
            self.client.get(reverse('usuarios:perfiles')).status_code,
            403,
        )
