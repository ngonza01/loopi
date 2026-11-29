from django.urls import path

from . import api, views

# rutas de la aplicación habitos
# <int:pk> es el número (id) del hábito o categoría
urlpatterns = [
    # CRUD de hábitos
    path("habitos/", views.habito_lista, name="habito_lista"),
    path("habitos/crear/", views.habito_form, name="habito_crear"),
    path("habitos/<int:pk>/", views.habito_detalle, name="habito_detalle"),
    path("habitos/<int:pk>/editar/", views.habito_form, name="habito_editar"),
    path("habitos/<int:pk>/eliminar/", views.habito_eliminar, name="habito_eliminar"),
    path("habitos/<int:pk>/registrar/", views.habito_registrar, name="habito_registrar"),
    # CRUD de categorías
    path("categorias/", views.categoria_lista, name="categoria_lista"),
    path("categorias/crear/", views.categoria_form, name="categoria_crear"),
    path("categorias/<int:pk>/editar/", views.categoria_form, name="categoria_editar"),
    path("categorias/<int:pk>/eliminar/", views.categoria_eliminar, name="categoria_eliminar"),
    # cuentas
    path("registrarse/", views.registrarse, name="registrarse"),
    # API para la app móvil (devuelve JSON)
    path("api/v1/habitos/", api.api_habitos, name="api_habitos"),
    path("api/v1/habitos/<int:pk>/", api.api_habito, name="api_habito"),
]
