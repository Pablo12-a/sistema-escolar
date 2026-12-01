from django.test import TestCase

from django.contrib.auth import get_user_model

from catalogos.models import Carrera, Grupo, Materia, Plan
from inscripcion.models import Estudiante


class DashboardTests(TestCase):
    def setUp(self):
        self.carrera = Carrera.objects.create(
            clave='SIS',
            nombre='Sistemas',
            duracion=9,
        )
        self.plan = Plan.objects.create(
            carrera=self.carrera,
            clave='SIS-2026',
            nombre='Plan Sistemas 2026',
        )
        Materia.objects.create(
            plan=self.plan,
            clave='SIS101',
            nombre='Fundamentos',
            semestre=1,
            creditos=5,
        )
        Grupo.objects.create(
            carrera=self.carrera,
            clave='A',
            nombre='Grupo A',
            periodo='2026-1',
            semestre=1,
        )

    def test_dashboard_shows_academic_counts_and_expandable_sections(self):
        response = self.client.get('/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Resumen del portal')
        self.assertContains(response, 'Planes de estudio')
        self.assertContains(response, 'dashboardCatalogs')
        self.assertContains(response, 'id="dashboardSearch"')
        self.assertNotContains(response, 'Estudiantes activos')
        stats = {stat['label']: stat['value'] for stat in response.context['dashboard_stats']}
        self.assertEqual(stats['Carreras'], 1)
        self.assertEqual(stats['Planes de estudio'], 1)
        self.assertEqual(stats['Materias'], 1)
        self.assertEqual(stats['Grupos'], 1)

    def test_staff_dashboard_includes_private_operational_counts(self):
        user = get_user_model().objects.create_user(
            username='personal',
            password='test-password',
            is_staff=True,
        )
        Estudiante.objects.create(
            matricula='A001',
            nombres='Ana',
            apellidos='Ejemplo',
            carrera=self.carrera,
            fecha_ingreso='2026-01-15',
            activo=True,
        )
        self.client.force_login(user)

        response = self.client.get('/')

        stats = {stat['label']: stat['value'] for stat in response.context['dashboard_stats']}
        self.assertEqual(stats['Estudiantes activos'], 1)
        self.assertIn('Personal docente', stats)
        self.assertIn('Sesiones de tutoría', stats)
        self.assertContains(response, 'Administrar sesiones')
