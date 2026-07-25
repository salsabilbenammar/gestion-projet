from django.urls import path
from django.views.generic import RedirectView

from .views import (
    ProjectListView,
    ProjectDetailView,
    ProjectCreateView,
    ProjectUpdateView,
    ProjectDeleteView,
    StakeholderAnalysisListView,
    StakeholderAnalysisView,
    TaskListView,
    ProjectTasksView,
    MyTasksView,
    TaskCreateView,
    TaskUpdateView,
    TaskDeleteView,
    TaskProgressUpdateView,
    SubTaskUpdateView,
)

app_name = 'projects'

urlpatterns = [
    path('', ProjectListView.as_view(), name='project_list'),
    path('create/', ProjectCreateView.as_view(), name='project_create'),
    path(
        'stakeholder-analysis/',
        StakeholderAnalysisListView.as_view(),
        name='stakeholder_analysis_list',
    ),
    path('tasks/', TaskListView.as_view(), name='task_list'),
    path('my-tasks/', MyTasksView.as_view(), name='my_tasks'),
    path(
        'notifications/',
        RedirectView.as_view(pattern_name='projects:project_list', permanent=False),
        name='notifications',
    ),
    path('<int:pk>/', ProjectDetailView.as_view(), name='project_detail'),
    path('<int:pk>/edit/', ProjectUpdateView.as_view(), name='project_update'),
    path(
        '<int:pk>/stakeholder-analysis/',
        StakeholderAnalysisView.as_view(),
        name='stakeholder_analysis',
    ),
    path('<int:pk>/tasks/', ProjectTasksView.as_view(), name='project_tasks'),
    path('<int:pk>/delete/', ProjectDeleteView.as_view(), name='project_delete'),
    path('<int:project_pk>/tasks/create/', TaskCreateView.as_view(), name='task_create'),
    path(
        '<int:project_pk>/tasks/<int:task_pk>/edit/',
        TaskUpdateView.as_view(),
        name='task_update',
    ),
    path(
        '<int:project_pk>/tasks/<int:task_pk>/progress/',
        TaskProgressUpdateView.as_view(),
        name='task_progress',
    ),
    path(
        '<int:project_pk>/tasks/<int:task_pk>/subtasks/<int:subtask_pk>/edit/',
        SubTaskUpdateView.as_view(),
        name='subtask_update',
    ),
    path(
        '<int:project_pk>/tasks/<int:task_pk>/delete/',
        TaskDeleteView.as_view(),
        name='task_delete',
    ),
]
