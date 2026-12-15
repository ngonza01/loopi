from datetime import timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.habitos.models import Categoria, Habito, Registro

# Mismos hábitos que aparecen en la pantalla "Mis hábitos" del mockup de Figma Make.
# (nombre, meta, unidad, categoría, días cumplidos de los últimos 7 sin contar hoy)
HABITOS_DEMO = [
    ('Leer', 20, 'min', 'Estudio', 6),
    ('Beber agua', 2, 'litros', 'Salud', 5),
    ('Caminar', 30, 'min', 'Salud', 6),
    ('Meditar', 10, 'min', 'Bienestar', 4),
]


class Command(BaseCommand):
    help = 'Crea (o reinicia) el usuario demo / demo1234 con hábitos de ejemplo.'

    def handle(self, *args, **options):
        usuario, _ = User.objects.get_or_create(username='demo')
        usuario.first_name = 'Lucía'
        usuario.set_password('demo1234')
        usuario.save()
        # se borran los datos anteriores para que la demo siempre parta igual
        Habito.objects.filter(usuario=usuario).delete()
        Categoria.objects.filter(usuario=usuario).delete()

        hoy = timezone.localdate()
        for nombre, meta, unidad, nombre_cat, dias in HABITOS_DEMO:
            categoria, _ = Categoria.objects.get_or_create(usuario=usuario, nombre=nombre_cat)
            habito = Habito.objects.create(
                usuario=usuario, nombre=nombre, meta=meta, unidad=unidad,
                categoria=categoria, fecha_inicio=hoy - timedelta(days=20),
            )
            for i in range(1, dias + 1):
                Registro.objects.create(habito=habito, fecha=hoy - timedelta(days=i), cantidad=meta)
        self.stdout.write(self.style.SUCCESS('Usuario demo listo (demo / demo1234).'))
