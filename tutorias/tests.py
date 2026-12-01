from datetime import date

from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse

from catalogos.models import Carrera
from inscripcion.models import Estudiante

from .models import PersonalDocente, SesionTutoria


class PersonalDocenteCrudTests(TestCase):
    def setUp(self):
        self.administrador = get_user_model().objects.create_user(
            username='administrador_tutorias',
            password='ClaveSegura123!',
            is_staff=True,
        )
        self.client.force_login(self.administrador)

    def test_personal_docente_crud(self):
        listado_url = reverse('tutorias:personal')
        crear_url = reverse('tutorias:nuevoPersonal')
        respuesta = self.client.post(
            crear_url,
            {
                'numero_empleado': 'DOC-100',
                'nombres': 'Laura',
                'apellidos': 'Méndez Ruiz',
                'correo': 'laura.mendez@example.com',
                'telefono': '2411234567',
                'especialidad': 'Matemáticas',
            },
        )
        self.assertRedirects(respuesta, listado_url)
        docente = PersonalDocente.objects.get(numero_empleado='DOC-100')
        self.assertContains(self.client.get(listado_url), docente.numero_empleado)
        self.assertContains(
            self.client.get(listado_url, {'q': 'Matemáticas'}),
            docente.numero_empleado,
        )
        self.assertEqual(
            self.client.get(
                reverse('tutorias:detallePersonal', kwargs={'pk': docente.pk})
            ).status_code,
            200,
        )

        respuesta = self.client.post(
            reverse('tutorias:editarPersonal', kwargs={'pk': docente.pk}),
            {
                'numero_empleado': 'DOC-100',
                'nombres': 'Laura',
                'apellidos': 'Méndez Ruiz',
                'correo': 'laura.mendez@example.com',
                'telefono': '2417654321',
                'especialidad': 'Álgebra',
            },
        )
        self.assertRedirects(respuesta, listado_url)
        docente.refresh_from_db()
        self.assertEqual(docente.telefono, '2417654321')
        self.assertEqual(docente.especialidad, 'Álgebra')

        respuesta = self.client.post(
            reverse('tutorias:eliminarPersonal', kwargs={'pk': docente.pk})
        )
        self.assertRedirects(respuesta, listado_url)
        self.assertFalse(
            PersonalDocente.objects.filter(pk=docente.pk).exists()
        )

    def test_personal_docente_requiere_personal_autorizado(self):
        self.client.logout()
        respuesta = self.client.get(reverse('tutorias:personal'))
        self.assertEqual(respuesta.status_code, 302)

        usuario = get_user_model().objects.create_user(
            username='usuario_sin_permisos',
            password='ClaveSegura123!',
        )
        self.client.force_login(usuario)
        self.assertEqual(
            self.client.get(reverse('tutorias:personal')).status_code,
            403,
        )


class SesionTutoriaCrudTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        carrera = Carrera.objects.create(
            clave='TUT',
            nombre='Carrera de prueba',
            duracion=8,
        )
        cls.estudiante = Estudiante.objects.create(
            matricula='TUT-001',
            nombres='Ana',
            apellidos='López Díaz',
            correo='ana.lopez@example.com',
            carrera=carrera,
            fecha_ingreso=date(2025, 8, 1),
        )
        cls.docente = PersonalDocente.objects.create(
            numero_empleado='TUT-DOC-01',
            nombres='Luis',
            apellidos='Pérez Soto',
            correo='luis.perez@example.com',
            especialidad='Orientación académica',
        )

    def setUp(self):
        administrador = get_user_model().objects.create_user(
            username='administrador_sesiones',
            password='ClaveSegura123!',
            is_staff=True,
        )
        self.client.force_login(administrador)

    def datos_sesion(
        self,
        tema='Hábitos de estudio',
        observaciones='Seguimiento inicial',
    ):
        return {
            'estudiante': self.estudiante.pk,
            'personal_docente': self.docente.pk,
            'fecha': '2026-11-25',
            'tema': tema,
            'observaciones': observaciones,
        }

    def test_sesion_tutoria_crud_busqueda_y_detalle(self):
        listado_url = reverse('tutorias:sesiones')
        crear_url = reverse('tutorias:nuevaSesion')
        respuesta = self.client.post(crear_url, self.datos_sesion())

        self.assertRedirects(respuesta, listado_url)
        sesion = SesionTutoria.objects.get(tema='Hábitos de estudio')
        self.assertContains(self.client.get(listado_url), 'Hábitos de estudio')
        self.assertContains(
            self.client.get(listado_url, {'q': 'TUT-001'}),
            'Hábitos de estudio',
        )
        detalle_url = reverse(
            'tutorias:detalleSesion',
            kwargs={'pk': sesion.pk},
        )
        self.assertEqual(self.client.get(detalle_url).status_code, 200)
        self.assertContains(self.client.get(detalle_url), 'Seguimiento inicial')

        respuesta = self.client.post(
            reverse('tutorias:editarSesion', kwargs={'pk': sesion.pk}),
            self.datos_sesion(
                tema='Organización del semestre',
                observaciones='Revisar el avance en dos semanas',
            ),
        )
        self.assertRedirects(respuesta, listado_url)
        sesion.refresh_from_db()
        self.assertEqual(sesion.tema, 'Organización del semestre')
        self.assertEqual(
            sesion.observaciones,
            'Revisar el avance en dos semanas',
        )

        respuesta = self.client.post(
            reverse('tutorias:eliminarSesion', kwargs={'pk': sesion.pk})
        )
        self.assertRedirects(respuesta, listado_url)
        self.assertFalse(SesionTutoria.objects.filter(pk=sesion.pk).exists())

    def test_sesion_tutoria_requiere_personal_autorizado(self):
        self.client.logout()
        respuesta = self.client.get(reverse('tutorias:sesiones'))
        self.assertEqual(respuesta.status_code, 302)

        usuario = get_user_model().objects.create_user(
            username='usuario_sesiones_sin_permisos',
            password='ClaveSegura123!',
        )
        self.client.force_login(usuario)
        self.assertEqual(
            self.client.get(reverse('tutorias:sesiones')).status_code,
            403,
        )
        self.assertEqual(
            self.client.get(reverse('tutorias:nuevaSesion')).status_code,
            403,
        )

    def test_sesion_tutoria_aparece_en_catalogos(self):
        respuesta = self.client.get(reverse('catalogos:index'))
        self.assertContains(respuesta, 'Sesiones de tutoría')
        self.assertContains(respuesta, 'Listar sesiones')

    def test_pagina_tutorias_enlaza_la_administracion_para_staff(self):
        respuesta = self.client.get(reverse('tutorias:index'))
        self.assertContains(respuesta, 'Administrar sesiones')
        self.assertContains(respuesta, 'tutorias/sesiones/')

    def test_estudiante_y_tutor_con_sesiones_no_se_pueden_eliminar(self):
        SesionTutoria.objects.create(
            estudiante=self.estudiante,
            personal_docente=self.docente,
            fecha=date(2026, 11, 25),
            tema='Seguimiento',
        )

        respuesta_estudiante = self.client.post(
            reverse(
                'inscripcion:eliminarEstudiante',
                kwargs={'pk': self.estudiante.pk},
            )
        )
        self.assertEqual(respuesta_estudiante.status_code, 409)
        self.assertTrue(
            Estudiante.objects.filter(pk=self.estudiante.pk).exists()
        )

        respuesta_docente = self.client.post(
            reverse(
                'tutorias:eliminarPersonal',
                kwargs={'pk': self.docente.pk},
            )
        )
        self.assertEqual(respuesta_docente.status_code, 409)
        self.assertTrue(
            PersonalDocente.objects.filter(pk=self.docente.pk).exists()
        )
