from rest_framework import serializers
from django.contrib.auth import get_user_model

from apps.projects.models import Project, Task, Progress, ProjectStatus
from apps.projects.services import notify_project_completed

User = get_user_model()


class UserMiniSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(read_only=True)

    class Meta:
        model = User
        fields = ('id', 'email', 'first_name', 'last_name', 'full_name')


class TaskSerializer(serializers.ModelSerializer):
    responsible_detail = UserMiniSerializer(source='responsible', read_only=True)

    class Meta:
        model = Task
        fields = (
            'id',
            'project',
            'title',
            'description',
            'start_date',
            'end_date',
            'progress',
            'responsible',
            'responsible_detail',
        )

    def validate(self, attrs):
        project = attrs.get('project') or getattr(self.instance, 'project', None)
        responsible = attrs.get('responsible')
        if self.instance and 'responsible' not in attrs:
            responsible = self.instance.responsible
        if responsible and project and not project.members.filter(pk=responsible.pk).exists():
            raise serializers.ValidationError(
                {
                    'responsible': (
                        'The responsible person must be part of this project team.'
                    )
                }
            )
        return attrs


class ProjectSerializer(serializers.ModelSerializer):
    members_detail = UserMiniSerializer(source='members', many=True, read_only=True)
    tasks = TaskSerializer(many=True, read_only=True)
    workplace = serializers.StringRelatedField(source='work_location', read_only=True)

    class Meta:
        model = Project
        fields = (
            'id',
            'name',
            'project_class',
            'project_type',
            'confidentiality_project',
            'confidentiality_data',
            'complexity',
            'project_owner',
            'project_manager',
            'status',
            'start_date',
            'end_date',
            'account_name',
            'progress',
            'initial_situation',
            'project_objectives',
            'continent',
            'country',
            'work_location',
            'workplace',
            'members',
            'members_detail',
            'tasks',
            'created_at',
            'updated_at',
        )

    def validate(self, attrs):
        status = attrs.get('status')
        if self.instance and 'status' not in attrs:
            status = self.instance.status
        if status == ProjectStatus.ARCHIVED:
            project = self.instance
            if project and project.computed_progress != Progress.P100:
                raise serializers.ValidationError(
                    {
                        'status': (
                            'A project can only be archived when task progress reaches 100%.'
                        )
                    }
                )
        return attrs

    def update(self, instance, validated_data):
        previous_status = instance.status
        instance = super().update(instance, validated_data)
        notify_project_completed(instance, previous_status)
        return instance
