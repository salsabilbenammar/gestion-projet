from django.contrib import admin
from django.urls import include, path

from apps.accounts.views import home_redirect

urlpatterns = [
    path('admin/', admin.site.urls),
    # API unifiée
    path('api/v1/', include('core.api_urls')),
    # Alias de compatibilité (JS / anciens clients)
    path('api/', include('core.api_urls')),
    # Web
    path('users/', include('apps.accounts.urls')),
    path('projects/', include('apps.projects.urls')),
    path('', home_redirect, name='home'),
]
