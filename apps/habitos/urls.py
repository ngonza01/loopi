from django.urls import path, include

from apps.habitos import views

app_name = 'habitos'

# rutas de los hábitos, todas parten con /habitos/
# <int:pk> es el número (id) del hábito
rutas_habitos = [
    path('', views.lista_habitos, name='lista-habitos'),
    path('crear/', views.crear_habito, name='crear-habito'),
    path('<int:pk>/', views.detalle_habito, name='detalle-habito'),
    path('<int:pk>/editar/', views.editar_habito, name='editar-habito'),
    path('<int:pk>/eliminar/', views.eliminar_habito, name='eliminar-habito'),
    path('<int:pk>/registrar/', views.registrar_habito, name='registrar-habito'),
]

urlpatterns = [
    path('', views.iniciar_sesion, name='iniciar-sesion'),
    path('registrarse/', views.registrarse, name='registrarse'),
    path('salir/', views.cerrar_sesion, name='cerrar-sesion'),
    path('categorias/', views.lista_categorias, name='lista-categorias'),
    path('habitos/', include(rutas_habitos)),
]
