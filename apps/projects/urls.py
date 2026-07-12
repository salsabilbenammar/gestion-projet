from django.urls import path

from .views import (
    ProjectListView,
    ProjectDetailView,
    ProjectCreateView,
    ProjectUpdateView,
    ProjectDeleteView,
    TaskCreateView,
    TaskUpdateView,
    TaskDeleteView,
    TaskProgressUpdateView,
)

app_name = 'projects'

urlpatterns = [
    path('', ProjectListView.as_view(), name='project_list'),
    path('create/', ProjectCreateView.as_view(), name='project_create'),
    path('<int:pk>/', ProjectDetailView.as_view(), name='project_detail'),
    path('<int:pk>/edit/', ProjectUpdateView.as_view(), name='project_update'),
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
        '<int:project_pk>/tasks/<int:task_pk>/delete/',
        TaskDeleteView.as_view(),
        name='task_delete',
    ),
]
