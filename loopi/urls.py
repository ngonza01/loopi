import os

from django.conf import settings
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.generic import RedirectView
from django.views.static import serve

urlpatterns = [
    path('admin/', admin.site.urls),
    # registrar urls de nuestra aplicación habitos
    path('', include('apps.habitos.urls')),
    # app móvil (carpeta mobile/): la misma que Capacitor empaqueta para Android/iOS
    path('app/', RedirectView.as_view(url='/app/index.html', permanent=False)),
    re_path(r'^app/(?P<path>.*)$', serve, {'document_root': os.path.join(settings.BASE_DIR, 'mobile')}),
]
