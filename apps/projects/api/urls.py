from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import ProjectViewSet, TaskViewSet

router = DefaultRouter()
router.register('projects', ProjectViewSet, basename='api-project')
router.register('tasks', TaskViewSet, basename='api-task')

urlpatterns = [
    path('', include(router.urls)),
]
