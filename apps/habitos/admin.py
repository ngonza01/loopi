from django.contrib import admin

from .models import Categoria, Habito, Registro


# registramos los modelos para poder administrarlos en /admin
# (aquí se crean las categorías)
@admin.register(Categoria, Habito, Registro)
class AdminGeneral(admin.ModelAdmin):
    pass
