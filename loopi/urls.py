from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    # registrar urls de nuestra aplicación habitos
    path('', include('apps.habitos.urls')),
]
