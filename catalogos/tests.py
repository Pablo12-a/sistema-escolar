from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from inscripcion.models import Estudiante
from tutorias.models import PersonalDocente, SesionTutoria

from .models import Carrera, Grupo, Materia, Plan


class CatalogosCrudTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.carrera = Carrera.objects.create(
            clave='SIS',
            nombre='Sistemas',
            duracion=9,
        )
        cls.plan = Plan.objects.create(
            carrera=cls.carrera,
            clave='SIS-2025',
            nombre='Plan 2025',
        )

    def test_carrera_crud_y_busqueda(self):
        listado = self.client.get(reverse('catalogos:listarCarreras'))
        self.assertEqual(listado.status_code, 200)
        self.assertContains(listado, 'table-striped')
        self.assertContains(listado, self.carrera.nombre)

        detalle_url = reverse(
            'catalogos:detalleCarrera',
            kwargs={'carrera_id': self.carrera.pk},
        )
        self.assertEqual(self.client.get(detalle_url).status_code, 200)

        crear_url = reverse('catalogos:nuevaCarrera')
        self.assertEqual(self.client.get(crear_url).status_code, 200)
        respuesta = self.client.post(
            crear_url,
            {'clave': 'IND', 'nombre': 'Industrial', 'duracion': 8},
        )
        self.assertRedirects(respuesta, reverse('catalogos:listarCarreras'))
        nueva = Carrera.objects.get(clave='IND')

        editar_url = reverse(
            'catalogos:editarCarrera',
            kwargs={'carrera_id': nueva.pk},
        )
        respuesta = self.client.post(
            editar_url,
            {'clave': 'IND', 'nombre': 'Industrial actualizada', 'duracion': 9},
        )
        self.assertRedirects(respuesta, reverse('catalogos:listarCarreras'))
        nueva.refresh_from_db()
        self.assertEqual(nueva.nombre, 'Industrial actualizada')

        respuesta = self.client.get(
            reverse(
                'catalogos:listarCarreras',
            ),
            {'q': 'actualizada'},
        )
        self.assertContains(respuesta, 'Industrial actualizada')
        self.assertNotContains(respuesta, self.carrera.nombre)

        respuesta = self.client.post(
            reverse(
                'catalogos:eliminarCarrera',
                kwargs={'carrera_id': nueva.pk},
            )
        )
        self.assertRedirects(respuesta, reverse('catalogos:listarCarreras'))
        self.assertFalse(Carrera.objects.filter(pk=nueva.pk).exists())

    def test_carrera_con_planes_no_se_puede_eliminar(self):
        url = reverse(
            'catalogos:eliminarCarrera',
            kwargs={'carrera_id': self.carrera.pk},
        )
        respuesta = self.client.post(url)
        self.assertEqual(respuesta.status_code, 409)
        self.assertContains(
            respuesta,
            'otros registros dependen de él',
            status_code=409,
        )
        self.assertTrue(Carrera.objects.filter(pk=self.carrera.pk).exists())

    def test_plan_crud_y_proteccion_si_tiene_materias(self):
        detalle_url = reverse(
            'catalogos:detallePlan',
            kwargs={'pk': self.plan.pk},
        )
        self.assertEqual(self.client.get(detalle_url).status_code, 200)
        self.assertContains(
            self.client.get(reverse('catalogos:listaPlanes')),
            self.plan.nombre,
        )

        crear_url = reverse('catalogos:nuevoPlan')
        respuesta = self.client.post(
            crear_url,
            {
                'carrera': self.carrera.pk,
                'clave': 'SIS-2026',
                'nombre': 'Plan 2026',
            },
        )
        self.assertRedirects(respuesta, reverse('catalogos:listaPlanes'))
        nuevo = Plan.objects.get(clave='SIS-2026')

        respuesta = self.client.post(
            reverse('catalogos:editarPlan', kwargs={'pk': nuevo.pk}),
            {
                'carrera': self.carrera.pk,
                'clave': 'SIS-2026',
                'nombre': 'Plan actualizado',
            },
        )
        self.assertRedirects(respuesta, reverse('catalogos:listaPlanes'))
        nuevo.refresh_from_db()
        self.assertEqual(nuevo.nombre, 'Plan actualizado')

        Materia.objects.create(
            plan=nuevo,
            clave='MAT-101',
            nombre='Matemáticas',
            semestre=1,
            creditos=5,
        )
        respuesta = self.client.post(
            reverse('catalogos:eliminarPlan', kwargs={'pk': nuevo.pk})
        )
        self.assertEqual(respuesta.status_code, 409)
        self.assertTrue(Plan.objects.filter(pk=nuevo.pk).exists())

    def test_materia_crud(self):
        crear_url = reverse('catalogos:nuevaMateria')
        self.assertEqual(self.client.get(crear_url).status_code, 200)
        respuesta = self.client.post(
            crear_url,
            {
                'plan': self.plan.pk,
                'clave': 'MAT-101',
                'nombre': 'Matemáticas',
                'semestre': 1,
                'creditos': 5,
            },
        )
        self.assertRedirects(respuesta, reverse('catalogos:listaMaterias'))
        materia = Materia.objects.get(clave='MAT-101')

        self.assertContains(
            self.client.get(reverse('catalogos:listaMaterias')),
            materia.nombre,
        )
        self.assertEqual(
            self.client.get(
                reverse('catalogos:detalleMateria', kwargs={'pk': materia.pk})
            ).status_code,
            200,
        )

        respuesta = self.client.post(
            reverse('catalogos:editarMateria', kwargs={'pk': materia.pk}),
            {
                'plan': self.plan.pk,
                'clave': 'MAT-101',
                'nombre': 'Matemáticas I',
                'semestre': 1,
                'creditos': 6,
            },
        )
        self.assertRedirects(respuesta, reverse('catalogos:listaMaterias'))
        materia.refresh_from_db()
        self.assertEqual(materia.nombre, 'Matemáticas I')

        respuesta = self.client.post(
            reverse('catalogos:eliminarMateria', kwargs={'pk': materia.pk})
        )
        self.assertRedirects(respuesta, reverse('catalogos:listaMaterias'))
        self.assertFalse(Materia.objects.filter(pk=materia.pk).exists())

    def test_grupo_crud_y_carrera_protegida(self):
        crear_url = reverse('catalogos:nuevoGrupo')
        respuesta = self.client.post(
            crear_url,
            {
                'clave': '1A',
                'nombre': 'Grupo 1A',
                'periodo': '2025-2',
                'semestre': 1,
                'carrera': self.carrera.pk,
            },
        )
        self.assertRedirects(respuesta, reverse('catalogos:listaGrupos'))
        grupo = Grupo.objects.get(clave='1A')

        self.assertContains(
            self.client.get(reverse('catalogos:listaGrupos')),
            grupo.nombre,
        )
        self.assertEqual(
            self.client.get(
                reverse('catalogos:detalleGrupo', kwargs={'pk': grupo.pk})
            ).status_code,
            200,
        )

        respuesta = self.client.post(
            reverse('catalogos:editarGrupo', kwargs={'pk': grupo.pk}),
            {
                'clave': '1A',
                'nombre': 'Grupo 1A actualizado',
                'periodo': '2025-2',
                'semestre': 2,
                'carrera': self.carrera.pk,
            },
        )
        self.assertRedirects(respuesta, reverse('catalogos:listaGrupos'))
        grupo.refresh_from_db()
        self.assertEqual(grupo.nombre, 'Grupo 1A actualizado')
        self.assertEqual(grupo.semestre, 2)

        respuesta = self.client.post(
            reverse('catalogos:eliminarGrupo', kwargs={'pk': grupo.pk})
        )
        self.assertRedirects(respuesta, reverse('catalogos:listaGrupos'))
        self.assertFalse(Grupo.objects.filter(pk=grupo.pk).exists())

    def test_catalogos_enlaza_grupos_y_personal(self):
        respuesta = self.client.get(reverse('catalogos:index'))
        self.assertContains(respuesta, 'Listar grupos')
        self.assertContains(respuesta, reverse('catalogos:listaGrupos'))
        self.assertContains(respuesta, 'Listar personal')
        self.assertContains(respuesta, reverse('tutorias:personal'))
        self.assertContains(respuesta, 'Listar sesiones')
        self.assertContains(respuesta, reverse('tutorias:sesiones'))
        self.assertContains(respuesta, 'Requiere acceso autorizado')


class DatosAcademicosDemoTests(TestCase):
    def test_comando_crea_datos_relacionados_y_es_idempotente(self):
        carrera_existente = Carrera.objects.create(
            clave='tics',
            nombre='Carrera existente',
            duracion=8,
        )

        call_command('cargar_datos_academicos_demo')

        self.assertEqual(Carrera.objects.count(), 5)
        self.assertEqual(Plan.objects.count(), 5)
        self.assertEqual(Materia.objects.count(), 15)
        self.assertEqual(Estudiante.objects.count(), 10)
        self.assertEqual(Grupo.objects.count(), 5)
        self.assertEqual(PersonalDocente.objects.count(), 5)
        self.assertEqual(SesionTutoria.objects.count(), 3)
        carrera_existente.refresh_from_db()
        self.assertEqual(carrera_existente.nombre, 'Carrera existente')
        self.assertTrue(
            all(
                materia.plan.carrera_id
                for materia in Materia.objects.select_related('plan')
            )
        )
        self.assertTrue(Estudiante.objects.filter(carrera__isnull=False).exists())

        call_command('cargar_datos_academicos_demo')

        self.assertEqual(Carrera.objects.count(), 5)
        self.assertEqual(Plan.objects.count(), 5)
        self.assertEqual(Materia.objects.count(), 15)
        self.assertEqual(Estudiante.objects.count(), 10)
        self.assertEqual(Grupo.objects.count(), 5)
        self.assertEqual(PersonalDocente.objects.count(), 5)
        self.assertEqual(SesionTutoria.objects.count(), 3)
