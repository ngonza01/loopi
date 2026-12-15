from django.contrib import admin

from .models import Categoria, Habito, Registro, TokenApi


# registramos los modelos para poder administrarlos en /admin
# (aquí se crean las categorías)
@admin.register(Categoria, Habito, Registro, TokenApi)
class AdminGeneral(admin.ModelAdmin):
    pass
