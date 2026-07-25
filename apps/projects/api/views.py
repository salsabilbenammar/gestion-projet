from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.projects.models import Project, Task, ProjectStatus
from .serializers import ProjectSerializer, TaskSerializer, UserMiniSerializer


class ProjectViewSet(viewsets.ModelViewSet):
    serializer_class = ProjectSerializer

    def get_queryset(self):
        qs = Project.objects.select_related(
            'continent',
            'country',
            'work_location',
            'project_owner',
            'project_manager',
        ).prefetch_related('members', 'tasks__responsible')
        if not self.request.user.is_admin:
            qs = qs.filter(status=ProjectStatus.ACTIVE)
        return qs

    @action(detail=True, methods=['get'])
    def members(self, request, pk=None):
        project = self.get_object()
        serializer = UserMiniSerializer(project.members.all(), many=True)
        return Response(serializer.data)


class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer

    def get_queryset(self):
        qs = Task.objects.select_related('project', 'responsible')
        if not self.request.user.is_admin:
            qs = qs.filter(project__status=ProjectStatus.ACTIVE)
        project_id = self.request.query_params.get('project')
        if project_id:
            qs = qs.filter(project_id=project_id)
        return qs
