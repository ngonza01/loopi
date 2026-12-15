import os

from django.conf import settings
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.decorators.cache import never_cache
from django.views.generic import RedirectView
from django.views.static import serve

urlpatterns = [
    path('admin/', admin.site.urls),
    # registrar urls de nuestra aplicación habitos
    path('', include('apps.habitos.urls')),
    # app móvil (carpeta mobile/): la misma que Capacitor empaqueta para Android/iOS
    path('app/', RedirectView.as_view(url='/app/index.html', permanent=False)),
    # never_cache: el navegador siempre pide la última versión de la app
    re_path(r'^app/(?P<path>.*)$', never_cache(serve), {'document_root': os.path.join(settings.BASE_DIR, 'mobile')}),
]
