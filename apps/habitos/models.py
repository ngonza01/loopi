from datetime import date, timedelta

from django.contrib.auth.models import User
from django.db import models
from django.urls import reverse_lazy


# Clase base con los campos que se repiten en varios modelos.
# Es "abstracta", o sea, no crea una tabla propia, solo se hereda.
# (En el ejemplo del curso se llamaba BaseName)
class ModeloBase(models.Model):
    nombre = models.CharField(max_length=150, verbose_name='Nombre')
    creado = models.DateTimeField(auto_now_add=True)  # se llena solo al crear
    actualizado = models.DateTimeField(auto_now=True)  # se actualiza solo al guardar

    class Meta:
        abstract = True

    def __str__(self):
        # así se muestra el objeto en el admin y en los select
        return self.nombre


# Categorías para agrupar los hábitos (Salud, Estudio, etc.)
class Categoria(ModeloBase):
    descripcion = models.CharField(max_length=200, blank=True, verbose_name='Descripción')

    class Meta:
        verbose_name = 'Categoría'
        verbose_name_plural = 'Categorías'


# El hábito que el usuario quiere formar (reemplaza a Movies del ejemplo)
class Habito(ModeloBase):
    # cada hábito pertenece a un usuario; si se borra el usuario se borran sus hábitos
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Usuario')
    descripcion = models.CharField(max_length=256, blank=True, verbose_name='Descripción')
    # si se borra la categoría, el hábito queda sin categoría (no se borra)
    categoria = models.ForeignKey(Categoria, on_delete=models.SET_NULL, null=True, blank=True,
                                  verbose_name='Categoría')
    meta = models.PositiveIntegerField(default=1, verbose_name='Meta diaria')
    unidad = models.CharField(max_length=30, default='veces', verbose_name='Unidad (vasos, minutos, páginas)')
    fecha_inicio = models.DateField(default=date.today, verbose_name='Fecha de inicio')
    activo = models.BooleanField(default=True, verbose_name='Activo')

    class Meta:
        verbose_name = 'Hábito'
        verbose_name_plural = 'Hábitos'

    # métodos que arman las URL de cada acción (igual que en el ejemplo)
    def url_editar(self):
        return reverse_lazy('habitos:editar-habito', kwargs={'pk': self.pk})

    def url_eliminar(self):
        return reverse_lazy('habitos:eliminar-habito', kwargs={'pk': self.pk})

    def url_detalle(self):
        return reverse_lazy('habitos:detalle-habito', kwargs={'pk': self.pk})

    def url_registrar(self):
        return reverse_lazy('habitos:registrar-habito', kwargs={'pk': self.pk})

    def cumplido_hoy(self):
        # revisa si hay un registro con la fecha de hoy
        return self.registro_set.filter(fecha=date.today()).exists()

    def racha_actual(self):
        # primero juntamos en una lista todas las fechas en que se cumplió
        fechas = []
        for registro in self.registro_set.all():
            fechas.append(registro.fecha)

        # partimos desde hoy, pero si hoy todavía no lo marca partimos desde ayer
        # (así la racha no se pierde en la mañana antes de cumplir)
        dia = date.today()
        if dia not in fechas:
            dia = dia - timedelta(days=1)

        # vamos retrocediendo de a un día mientras haya registro
        racha = 0
        while dia in fechas:
            racha = racha + 1
            dia = dia - timedelta(days=1)
        return racha


# Cada registro significa "este hábito se cumplió este día"
class Registro(models.Model):
    habito = models.ForeignKey(Habito, on_delete=models.CASCADE, verbose_name='Hábito')
    fecha = models.DateField(default=date.today, verbose_name='Fecha')

    class Meta:
        verbose_name = 'Registro'
        verbose_name_plural = 'Registros'
        ordering = ['-fecha']  # los más nuevos primero

    def __str__(self):
        return f'{self.habito} - {self.fecha}'
