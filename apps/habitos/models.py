import secrets
from datetime import timedelta

from django.conf import settings
from django.db import models
from django.urls import reverse_lazy
from django.utils import timezone


# Clase base con los campos que se repiten en varios modelos.
# Es "abstracta", o sea, no crea una tabla propia, solo se hereda.
class ModeloBase(models.Model):
    nombre = models.CharField(max_length=150, verbose_name='Nombre')
    creado = models.DateTimeField(auto_now_add=True)  # se llena solo al crear
    actualizado = models.DateTimeField(auto_now=True)  # se actualiza solo al guardar

    class Meta:
        abstract = True

    def __str__(self):
        # así se muestra el objeto en el admin y en los select
        return self.nombre


# Categorías para agrupar los hábitos (Salud, Estudio, etc.), asociadas a un usuario
class Categoria(ModeloBase):
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='categorias',
        verbose_name='Usuario',
    )
    descripcion = models.CharField(max_length=200, blank=True, verbose_name='Descripción')

    class Meta:
        verbose_name = 'Categoría'
        verbose_name_plural = 'Categorías'
        ordering = ['nombre']
        constraints = [
            models.UniqueConstraint(
                fields=['usuario', 'nombre'],
                name='categoria_unica_por_usuario',
            )
        ]

    def url_editar(self):
        return reverse_lazy('habitos:editar-categoria', kwargs={'pk': self.pk})

    def url_eliminar(self):
        return reverse_lazy('habitos:eliminar-categoria', kwargs={'pk': self.pk})


# El hábito que el usuario quiere formar
class Habito(ModeloBase):
    FRECUENCIAS = [
        ('diaria', 'Diaria'),
        ('semanal', 'Semanal'),
    ]

    # cada hábito pertenece a un usuario; si se borra el usuario se borran sus hábitos
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='habitos',
        verbose_name='Usuario',
    )
    descripcion = models.CharField(max_length=256, blank=True, verbose_name='Descripción')
    # si se borra la categoría, el hábito queda sin categoría (no se borra)
    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='habitos',
        verbose_name='Categoría',
    )
    frecuencia = models.CharField(
        max_length=10,
        choices=FRECUENCIAS,
        default='diaria',
        verbose_name='Frecuencia',
    )
    meta = models.PositiveIntegerField(default=1, verbose_name='Meta diaria')
    unidad = models.CharField(
        max_length=30,
        default='veces',
        verbose_name='Unidad (vasos, minutos, páginas)',
    )
    hora_recordatorio = models.TimeField(
        null=True,
        blank=True,
        verbose_name='Hora de recordatorio',
    )
    fecha_inicio = models.DateField(default=timezone.localdate, verbose_name='Fecha de inicio')
    activo = models.BooleanField(default=True, verbose_name='Activo')

    class Meta:
        verbose_name = 'Hábito'
        verbose_name_plural = 'Hábitos'
        ordering = ['-activo', 'nombre']

    def url_editar(self):
        return reverse_lazy('habitos:editar-habito', kwargs={'pk': self.pk})

    def url_eliminar(self):
        return reverse_lazy('habitos:eliminar-habito', kwargs={'pk': self.pk})

    def url_detalle(self):
        return reverse_lazy('habitos:detalle-habito', kwargs={'pk': self.pk})

    def url_registrar(self):
        return reverse_lazy('habitos:registrar-habito', kwargs={'pk': self.pk})

    def _queryset_registros(self):
        # soporta tanto related_name='registros' como registro_set si existiera
        return getattr(self, 'registros', self.registro_set)

    def cumplido_hoy(self):
        # revisa si hay un registro con la fecha de hoy
        return self.registros.filter(fecha=timezone.localdate()).exists()

    def racha_actual(self):
        fechas = set(self.registros.values_list('fecha', flat=True))

        dia = timezone.localdate()
        if dia not in fechas:
            dia -= timedelta(days=1)

        racha = 0
        while dia in fechas:
            racha += 1
            dia -= timedelta(days=1)
        return racha

    def racha(self):
        return self.racha_actual()

    def porcentaje_30d(self, dias=30):
        hoy = timezone.localdate()
        desde = max(self.fecha_inicio, hoy - timedelta(days=dias - 1))
        total = (hoy - desde).days + 1
        hechos = self.registros.filter(fecha__gte=desde, fecha__lte=hoy).count()
        return round(100 * hechos / total) if total > 0 else 0
    
    def porcentaje(self, dias=30):
        return self.porcentaje_30d(dias=dias)

    def porcentaje_semanal(self):
        # lo que muestra la lista "Mis hábitos" del mockup (ej: "86 % semanal")
        return self.porcentaje_30d(dias=7)


# Cada registro significa "este hábito se cumplió este día"
class Registro(models.Model):
    habito = models.ForeignKey(
        Habito,
        on_delete=models.CASCADE,
        related_name='registros',
        verbose_name='Hábito',
    )
    fecha = models.DateField(default=timezone.localdate, verbose_name='Fecha')
    cantidad = models.PositiveIntegerField(default=1, verbose_name='Cantidad')
    nota = models.CharField(max_length=200, blank=True, verbose_name='Nota')

    class Meta:
        verbose_name = 'Registro'
        verbose_name_plural = 'Registros'
        ordering = ['-fecha']
        constraints = [
            models.UniqueConstraint(
                fields=['habito', 'fecha'],
                name='un_registro_por_dia',
            )
        ]

    def __str__(self):
        return f'{self.habito} - {self.fecha}'


# Token para que la app móvil (Capacitor) inicie sesión sin cookies.
# La API de la semana 9 usaba la sesión de la web (@login_required), pero una
# app instalada en el teléfono no comparte esa cookie; por eso cada usuario
# tiene una clave propia que la app envía en la cabecera Authorization.
class TokenApi(models.Model):
    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='token_api',
        verbose_name='Usuario',
    )
    clave = models.CharField(max_length=40, unique=True)
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Token de la API'
        verbose_name_plural = 'Tokens de la API'

    @classmethod
    def para(cls, usuario):
        # devuelve el token del usuario y, si no tiene, le crea uno al azar
        token, _ = cls.objects.get_or_create(
            usuario=usuario,
            defaults={'clave': secrets.token_hex(20)},
        )
        return token

    def __str__(self):
        return f'Token de {self.usuario}'
