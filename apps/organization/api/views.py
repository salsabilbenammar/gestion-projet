from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.organization.models import Continent, Country, Department, Poste, WorkLocation
from .serializers import (
    ContinentSerializer,
    CountryListSerializer,
    CountrySerializer,
    DepartmentSerializer,
    DepartmentWriteSerializer,
    PosteSerializer,
    WorkLocationSerializer,
)


class DepartmentViewSet(viewsets.ModelViewSet):
    queryset = Department.objects.prefetch_related('postes').all()

    def get_serializer_class(self):
        if self.action in ('create', 'update', 'partial_update'):
            return DepartmentWriteSerializer
        return DepartmentSerializer


class PosteViewSet(viewsets.ModelViewSet):
    serializer_class = PosteSerializer

    def get_queryset(self):
        qs = Poste.objects.select_related('department').all()
        department_id = self.request.query_params.get('department')
        if department_id:
            qs = qs.filter(department_id=department_id)
        return qs

    @action(detail=False, methods=['get'], url_path='by-department/(?P<department_id>[^/.]+)')
    def by_department(self, request, department_id=None):
        postes = self.get_queryset().filter(department_id=department_id)
        serializer = self.get_serializer(postes, many=True)
        return Response(serializer.data)


class ContinentViewSet(viewsets.ReadOnlyModelViewSet):
    """GET /api/v1/continents/ — list continents + countries."""

    queryset = Continent.objects.prefetch_related('countries').all()
    serializer_class = ContinentSerializer


class CountryViewSet(viewsets.ReadOnlyModelViewSet):
    """GET /api/v1/countries/?continent=<id>"""

    def get_queryset(self):
        qs = Country.objects.select_related('continent').prefetch_related('sites').all()
        continent_id = self.request.query_params.get('continent')
        if continent_id:
            qs = qs.filter(continent_id=continent_id)
        return qs

    def get_serializer_class(self):
        if self.action == 'list' and 'continent' in self.request.query_params:
            return CountryListSerializer
        if self.action == 'retrieve':
            return CountrySerializer
        return CountryListSerializer


class WorkLocationViewSet(viewsets.ReadOnlyModelViewSet):
    """GET /api/v1/locations/?country=<id>"""

    serializer_class = WorkLocationSerializer

    def get_queryset(self):
        qs = WorkLocation.objects.select_related('country', 'country__continent').all()
        country_id = self.request.query_params.get('country')
        continent_id = self.request.query_params.get('continent')
        if country_id:
            qs = qs.filter(country_id=country_id)
        elif continent_id:
            qs = qs.filter(country__continent_id=continent_id)
        return qs
