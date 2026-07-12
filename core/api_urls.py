"""Agrégateur des routes API REST (version 1)."""

from django.urls import include, path

urlpatterns = [
    path('', include('apps.organization.api.urls')),
    path('', include('apps.projects.api.urls')),
]
