from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    ContinentViewSet,
    CountryViewSet,
    DepartmentViewSet,
    PosteViewSet,
    WorkLocationViewSet,
)

router = DefaultRouter()
router.register('departments', DepartmentViewSet, basename='department')
router.register('postes', PosteViewSet, basename='poste')
router.register('continents', ContinentViewSet, basename='continent')
router.register('countries', CountryViewSet, basename='country')
router.register('locations', WorkLocationViewSet, basename='location')

urlpatterns = [
    path('', include(router.urls)),
]
