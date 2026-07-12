from django.contrib import admin

from .models import Project, Task


class TaskInline(admin.TabularInline):
    model = Task
    extra = 0
    autocomplete_fields = ('responsible',)


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'name',
        'project_class',
        'status',
        'progress',
        'country',
        'work_location',
        'project_manager',
    )
    list_filter = (
        'status',
        'project_class',
        'complexity',
        'confidentiality_project',
        'continent',
        'country',
        'progress',
    )
    search_fields = ('name', 'account_name', 'project_type')
    autocomplete_fields = (
        'project_owner',
        'project_manager',
        'continent',
        'country',
        'work_location',
    )
    filter_horizontal = ('members',)
    inlines = [TaskInline]


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'project', 'responsible', 'progress', 'start_date', 'end_date')
    list_filter = ('progress', 'project')
    search_fields = ('title', 'description', 'project__name')
    autocomplete_fields = ('project', 'responsible')
