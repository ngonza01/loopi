from django.urls import include, path

from apps.habitos import api, views

app_name = 'habitos'

rutas_habitos = [
    path('', views.lista_habitos, name='lista-habitos'),
    path('crear/', views.crear_habito, name='crear-habito'),
    path('<int:pk>/', views.detalle_habito, name='detalle-habito'),
    path('<int:pk>/editar/', views.editar_habito, name='editar-habito'),
    path('<int:pk>/eliminar/', views.eliminar_habito, name='eliminar-habito'),
    path('<int:pk>/registrar/', views.registrar_habito, name='registrar-habito'),
]

rutas_categorias = [
    path('', views.lista_categorias, name='lista-categorias'),
    path('crear/', views.crear_categoria, name='crear-categoria'),
    path('<int:pk>/editar/', views.editar_categoria, name='editar-categoria'),
    path('<int:pk>/eliminar/', views.eliminar_categoria, name='eliminar-categoria'),
]

urlpatterns = [
    path('', views.iniciar_sesion, name='iniciar-sesion'),
    path('registrarse/', views.registrarse, name='registrarse'),
    path('salir/', views.cerrar_sesion, name='cerrar-sesion'),
    path('categorias/', include(rutas_categorias)),
    path('habitos/', include(rutas_habitos)),
    path('api/v1/habitos/', api.api_habitos, name='api-habitos'),
    path('api/v1/habitos/<int:pk>/', api.api_habito_detalle, name='api-habito-detalle'),
]