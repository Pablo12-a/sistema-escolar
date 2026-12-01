from datetime import date

from django.core.management.base import BaseCommand
from django.db import transaction

from catalogos.models import Carrera, Grupo, Materia, Plan
from inscripcion.models import Estudiante
from tutorias.models import PersonalDocente, SesionTutoria


CARRERAS_DEMO = (
    {
        'clave': 'tics',
        'nombre': 'Ingeniería en Tecnologías de la Información y Comunicaciones',
        'duracion': 9,
        'plan': ('TIC-2025', 'Plan de estudios 2025'),
        'materias': (
            ('TIC-101', 'Fundamentos de programación', 1, 5),
            ('TIC-203', 'Bases de datos', 3, 5),
            ('TIC-405', 'Desarrollo web', 5, 5),
        ),
        'estudiantes': (
            ('DEMO-TIC-001', 'Ana Sofía', 'López García', 'ana.sofia@example.com'),
            ('DEMO-TIC-002', 'Diego', 'Hernández Cruz', 'diego.hernandez@example.com'),
        ),
    },
    {
        'clave': 'SIS',
        'nombre': 'Ingeniería en Sistemas Computacionales',
        'duracion': 9,
        'plan': ('SIS-2025', 'Plan de estudios 2025'),
        'materias': (
            ('SIS-101', 'Cálculo diferencial', 1, 5),
            ('SIS-203', 'Estructuras de datos', 3, 5),
            ('SIS-405', 'Ingeniería de software', 5, 5),
        ),
        'estudiantes': (
            ('DEMO-SIS-001', 'Valeria', 'Martínez Ruiz', 'valeria.martinez@example.com'),
            ('DEMO-SIS-002', 'Emiliano', 'Pérez Sánchez', 'emiliano.perez@example.com'),
        ),
    },
    {
        'clave': 'IND',
        'nombre': 'Ingeniería Industrial',
        'duracion': 9,
        'plan': ('IND-2025', 'Plan de estudios 2025'),
        'materias': (
            ('IND-101', 'Estudio del trabajo', 1, 5),
            ('IND-203', 'Investigación de operaciones', 3, 5),
            ('IND-405', 'Control estadístico de calidad', 5, 5),
        ),
        'estudiantes': (
            ('DEMO-IND-001', 'Camila', 'Ramírez Torres', 'camila.ramirez@example.com'),
            ('DEMO-IND-002', 'Mateo', 'Flores Díaz', 'mateo.flores@example.com'),
        ),
    },
    {
        'clave': 'MEC',
        'nombre': 'Ingeniería Mecatrónica',
        'duracion': 9,
        'plan': ('MEC-2025', 'Plan de estudios 2025'),
        'materias': (
            ('MEC-101', 'Dibujo asistido por computadora', 1, 5),
            ('MEC-203', 'Circuitos eléctricos', 3, 5),
            ('MEC-405', 'Sistemas de control', 5, 5),
        ),
        'estudiantes': (
            ('DEMO-MEC-001', 'Regina', 'Castillo Méndez', 'regina.castillo@example.com'),
            ('DEMO-MEC-002', 'Santiago', 'Morales Vega', 'santiago.morales@example.com'),
        ),
    },
    {
        'clave': 'IGE',
        'nombre': 'Ingeniería en Gestión Empresarial',
        'duracion': 9,
        'plan': ('IGE-2025', 'Plan de estudios 2025'),
        'materias': (
            ('IGE-101', 'Fundamentos de gestión empresarial', 1, 5),
            ('IGE-203', 'Costos empresariales', 3, 5),
            ('IGE-405', 'Gestión estratégica', 5, 5),
        ),
        'estudiantes': (
            ('DEMO-IGE-001', 'Lucía', 'Navarro Jiménez', 'lucia.navarro@example.com'),
            ('DEMO-IGE-002', 'Daniel', 'Ortega Campos', 'daniel.ortega@example.com'),
        ),
    },
)

GRUPOS_DEMO = (
    ('1A', 'Grupo 1A', '2025-2', 1, 'tics'),
    ('3A', 'Grupo 3A', '2025-2', 3, 'SIS'),
    ('5A', 'Grupo 5A', '2025-2', 5, 'IND'),
    ('3B', 'Grupo 3B', '2025-2', 3, 'MEC'),
    ('1B', 'Grupo 1B', '2025-2', 1, 'IGE'),
)

PERSONAL_DEMO = (
    ('DOC-001', 'Mariana', 'Soto Reyes', 'mariana.soto@example.com', '2411000001', 'Desarrollo de software'),
    ('DOC-002', 'Jorge', 'Vázquez León', 'jorge.vazquez@example.com', '2411000002', 'Matemáticas'),
    ('DOC-003', 'Patricia', 'Núñez Rojas', 'patricia.nunez@example.com', '2411000003', 'Procesos industriales'),
    ('DOC-004', 'Roberto', 'García Luna', 'roberto.garcia@example.com', '2411000004', 'Electrónica y control'),
    ('DOC-005', 'Elena', 'Cruz Molina', 'elena.cruz@example.com', '2411000005', 'Gestión empresarial'),
)

SESIONES_TUTORIA_DEMO = (
    (
        'DEMO-TIC-001',
        'DOC-001',
        date(2026, 11, 24),
        'Hábitos de estudio y organización',
        'Definir un horario semanal y revisar avances en la siguiente sesión.',
    ),
    (
        'DEMO-SIS-001',
        'DOC-002',
        date(2026, 11, 20),
        'Seguimiento de materias del semestre',
        'Identificar dudas de cálculo y acordar recursos de apoyo.',
    ),
    (
        'DEMO-IND-001',
        'DOC-003',
        date(2026, 11, 18),
        'Planeación de actividades académicas',
        'Revisar entregas próximas y priorizar actividades.',
    ),
)


class Command(BaseCommand):
    help = (
        'Agrega carreras, planes, materias, estudiantes, grupos, personal '
        'docente y sesiones de tutoría de ejemplo.'
    )

    @transaction.atomic
    def handle(self, *args, **options):
        totales = {
            'carreras': 0,
            'planes': 0,
            'materias': 0,
            'estudiantes': 0,
            'grupos': 0,
            'personal docente': 0,
            'sesiones de tutoría': 0,
        }

        for datos in CARRERAS_DEMO:
            carrera, creada = Carrera.objects.get_or_create(
                clave=datos['clave'],
                defaults={
                    'nombre': datos['nombre'],
                    'duracion': datos['duracion'],
                },
            )
            totales['carreras'] += int(creada)

            plan_clave, plan_nombre = datos['plan']
            plan, creado = Plan.objects.get_or_create(
                clave=plan_clave,
                defaults={
                    'carrera': carrera,
                    'nombre': plan_nombre,
                },
            )
            totales['planes'] += int(creado)

            for clave, nombre, semestre, creditos in datos['materias']:
                _, creada = Materia.objects.get_or_create(
                    clave=clave,
                    defaults={
                        'plan': plan,
                        'nombre': nombre,
                        'semestre': semestre,
                        'creditos': creditos,
                    },
                )
                totales['materias'] += int(creada)

            for matricula, nombres, apellidos, correo in datos['estudiantes']:
                _, creado = Estudiante.objects.get_or_create(
                    matricula=matricula,
                    defaults={
                        'nombres': nombres,
                        'apellidos': apellidos,
                        'correo': correo,
                        'carrera': carrera,
                        'fecha_ingreso': date(2025, 8, 18),
                        'activo': True,
                    },
                )
                totales['estudiantes'] += int(creado)

        for clave, nombre, periodo, semestre, clave_carrera in GRUPOS_DEMO:
            carrera = Carrera.objects.get(clave=clave_carrera)
            _, creado = Grupo.objects.get_or_create(
                carrera=carrera,
                clave=clave,
                periodo=periodo,
                defaults={
                    'nombre': nombre,
                    'semestre': semestre,
                },
            )
            totales['grupos'] += int(creado)

        for numero, nombres, apellidos, correo, telefono, especialidad in PERSONAL_DEMO:
            _, creado = PersonalDocente.objects.get_or_create(
                numero_empleado=numero,
                defaults={
                    'nombres': nombres,
                    'apellidos': apellidos,
                    'correo': correo,
                    'telefono': telefono,
                    'especialidad': especialidad,
                },
            )
            totales['personal docente'] += int(creado)

        for matricula, numero_docente, fecha, tema, observaciones in SESIONES_TUTORIA_DEMO:
            estudiante = Estudiante.objects.get(matricula=matricula)
            docente = PersonalDocente.objects.get(numero_empleado=numero_docente)
            _, creada = SesionTutoria.objects.get_or_create(
                estudiante=estudiante,
                personal_docente=docente,
                fecha=fecha,
                tema=tema,
                defaults={'observaciones': observaciones},
            )
            totales['sesiones de tutoría'] += int(creada)

        self.stdout.write(
            self.style.SUCCESS(
                'Datos de ejemplo agregados (nuevos registros): '
                f"{totales['carreras']} carreras, "
                f"{totales['planes']} planes, "
                f"{totales['materias']} materias y "
                f"{totales['estudiantes']} estudiantes, "
                f"{totales['grupos']} grupos y "
                f"{totales['personal docente']} integrantes de personal docente "
                f"y {totales['sesiones de tutoría']} sesiones de tutoría. "
                'Los registros existentes no se modificaron.'
            )
        )
