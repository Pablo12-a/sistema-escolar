from django.test import TestCase
from django.urls import reverse

from catalogos.models import Carrera

from .models import Estudiante


class EstudianteCrudTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.carrera = Carrera.objects.create(
            clave='IND',
            nombre='Ingeniería Industrial',
            duracion=9,
        )

    def test_estudiante_crud_y_busqueda(self):
        listado_url = reverse('inscripcion:estudiantes')
        crear_url = reverse('inscripcion:nuevoEstudiante')
        self.assertEqual(self.client.get(crear_url).status_code, 200)

        respuesta = self.client.post(
            crear_url,
            {
                'matricula': '20260001',
                'nombres': 'Ana María',
                'apellidos': 'López Pérez',
                'correo': 'ana@example.com',
                'carrera': self.carrera.pk,
                'fecha_ingreso': '2026-08-01',
                'activo': 'on',
            },
        )
        self.assertRedirects(respuesta, listado_url)
        estudiante = Estudiante.objects.get(matricula='20260001')
        self.assertTrue(estudiante.activo)

        self.assertContains(self.client.get(listado_url), estudiante.matricula)
        self.assertContains(
            self.client.get(listado_url, {'q': 'Ana María'}),
            estudiante.matricula,
        )
        self.assertEqual(
            self.client.get(
                reverse(
                    'inscripcion:detalleEstudiante',
                    kwargs={'pk': estudiante.pk},
                )
            ).status_code,
            200,
        )

        respuesta = self.client.post(
            reverse(
                'inscripcion:editarEstudiante',
                kwargs={'pk': estudiante.pk},
            ),
            {
                'matricula': '20260001',
                'nombres': 'Ana',
                'apellidos': 'López Pérez',
                'correo': 'ana@example.com',
                'carrera': self.carrera.pk,
                'fecha_ingreso': '2026-08-01',
                'activo': '',
            },
        )
        self.assertRedirects(respuesta, listado_url)
        estudiante.refresh_from_db()
        self.assertEqual(estudiante.nombres, 'Ana')
        self.assertFalse(estudiante.activo)

        respuesta = self.client.post(
            reverse(
                'inscripcion:eliminarEstudiante',
                kwargs={'pk': estudiante.pk},
            )
        )
        self.assertRedirects(respuesta, listado_url)
        self.assertFalse(Estudiante.objects.filter(pk=estudiante.pk).exists())
