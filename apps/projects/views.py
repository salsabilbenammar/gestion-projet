from django.db import models
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404
from django.urls import reverse, reverse_lazy
from django.views.generic import (
    ListView,
    DetailView,
    CreateView,
    UpdateView,
    DeleteView,
)

from apps.common.mixins import AdminRequiredMixin

from .forms import ProjectForm, StakeholderAnalysisForm, TaskForm, TaskProgressForm
from .models import Project, Task, ProjectStatus


class ProjectListView(LoginRequiredMixin, ListView):
    model = Project
    template_name = 'projects/project_list.html'
    context_object_name = 'projects'
    paginate_by = 10

    def get_queryset(self):
        qs = Project.objects.select_related(
            'continent',
            'country',
            'work_location',
            'project_owner',
            'project_manager',
        ).prefetch_related('members')
        # Les users ne voient que les projets actifs
        if not self.request.user.is_admin:
            qs = qs.filter(status=ProjectStatus.ACTIVE)
        return qs


class ProjectDetailView(LoginRequiredMixin, DetailView):
    model = Project
    template_name = 'projects/project_detail.html'
    context_object_name = 'project'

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


class ProjectCreateView(AdminRequiredMixin, CreateView):
    model = Project
    form_class = ProjectForm
    template_name = 'projects/project_form.html'

    def form_valid(self, form):
        messages.success(self.request, 'Project created successfully.')
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('projects:stakeholder_analysis', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Project Order'
        context['submit_label'] = 'Create'
        return context


class ProjectUpdateView(AdminRequiredMixin, UpdateView):
    model = Project
    form_class = ProjectForm
    template_name = 'projects/project_form.html'
    context_object_name = 'project'

    def get_success_url(self):
        return reverse('projects:project_detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        messages.success(self.request, 'Project updated.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Edit project'
        context['submit_label'] = 'Save'
        return context


class ProjectDeleteView(AdminRequiredMixin, DeleteView):
    model = Project
    template_name = 'projects/project_confirm_delete.html'
    context_object_name = 'project'
    success_url = reverse_lazy('projects:project_list')

    def form_valid(self, form):
        messages.success(self.request, 'Project deleted.')
        return super().form_valid(form)


class StakeholderAnalysisListView(AdminRequiredMixin, ListView):
    """List projects to open Stakeholder Analysis for each one."""

    model = Project
    template_name = 'projects/stakeholder_analysis_list.html'
    context_object_name = 'projects'
    paginate_by = 20

    def get_queryset(self):
        return Project.objects.select_related(
            'project_owner',
            'project_manager',
            'country',
        ).prefetch_related('members')


class StakeholderAnalysisView(AdminRequiredMixin, UpdateView):
    model = Project
    form_class = StakeholderAnalysisForm
    template_name = 'projects/stakeholder_analysis.html'
    context_object_name = 'project'

    def get_success_url(self):
        return reverse('projects:stakeholder_analysis_list')

    def form_valid(self, form):
        messages.success(self.request, 'Stakeholder analysis saved.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Stakeholder Analysis'
        context['submit_label'] = 'Save'
        return context


class TaskListView(AdminRequiredMixin, ListView):
    """List projects to open tasks for each one."""

    model = Project
    template_name = 'projects/task_list.html'
    context_object_name = 'projects'
    paginate_by = 20

    def get_queryset(self):
        return Project.objects.annotate(
            task_count=models.Count('tasks')
        ).select_related('project_manager').order_by('-created_at')


class ProjectTasksView(LoginRequiredMixin, DetailView):
    """Tasks for a single project."""

    model = Project
    template_name = 'projects/project_tasks.html'
    context_object_name = 'project'

    def get_queryset(self):
        qs = Project.objects.prefetch_related('tasks__responsible', 'members')
        if not self.request.user.is_admin:
            qs = qs.filter(status=ProjectStatus.ACTIVE)
        return qs


class TaskCreateView(AdminRequiredMixin, CreateView):
    model = Task
    form_class = TaskForm
    template_name = 'projects/task_form.html'

    def dispatch(self, request, *args, **kwargs):
        self.project = get_object_or_404(Project, pk=kwargs['project_pk'])
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['project'] = self.project
        return kwargs

    def get_success_url(self):
        return reverse('projects:project_tasks', kwargs={'pk': self.project.pk})

    def form_valid(self, form):
        messages.success(self.request, 'Task created.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['project'] = self.project
        context['title'] = f'New task — {self.project.name}'
        context['submit_label'] = 'Create'
        return context


class TaskUpdateView(AdminRequiredMixin, UpdateView):
    model = Task
    form_class = TaskForm
    template_name = 'projects/task_form.html'
    context_object_name = 'task'
    pk_url_kwarg = 'task_pk'

    def dispatch(self, request, *args, **kwargs):
        self.project = get_object_or_404(Project, pk=kwargs['project_pk'])
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        return Task.objects.filter(project=self.project)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['project'] = self.project
        return kwargs

    def get_success_url(self):
        return reverse('projects:project_tasks', kwargs={'pk': self.project.pk})

    def form_valid(self, form):
        messages.success(self.request, 'Task updated.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['project'] = self.project
        context['title'] = f'Edit task — {self.project.name}'
        context['submit_label'] = 'Save'
        return context


class TaskDeleteView(AdminRequiredMixin, DeleteView):
    model = Task
    template_name = 'projects/task_confirm_delete.html'
    context_object_name = 'task'
    pk_url_kwarg = 'task_pk'

    def dispatch(self, request, *args, **kwargs):
        self.project = get_object_or_404(Project, pk=kwargs['project_pk'])
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        return Task.objects.filter(project=self.project)

    def get_success_url(self):
        return reverse('projects:project_tasks', kwargs={'pk': self.project.pk})

    def form_valid(self, form):
        messages.success(self.request, 'Task deleted.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['project'] = self.project
        return context


class TaskProgressUpdateView(LoginRequiredMixin, UpdateView):
    """Only the task responsible can update the progress percentage."""

    model = Task
    form_class = TaskProgressForm
    template_name = 'projects/task_progress_form.html'
    context_object_name = 'task'
    pk_url_kwarg = 'task_pk'

    def dispatch(self, request, *args, **kwargs):
        self.project = get_object_or_404(Project, pk=kwargs['project_pk'])
        if not request.user.is_admin:
            if self.project.status != ProjectStatus.ACTIVE:
                raise PermissionDenied
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        return Task.objects.filter(project=self.project)

    def get_object(self, queryset=None):
        task = super().get_object(queryset)
        if not self.request.user.is_admin and task.responsible_id != self.request.user.id:
            raise PermissionDenied(
                'Only the person responsible for this task can update progress.'
            )
        return task

    def get_success_url(self):
        return reverse('projects:project_tasks', kwargs={'pk': self.project.pk})

    def form_valid(self, form):
        messages.success(self.request, 'Progress updated.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['project'] = self.project
        context['title'] = f'Progress — {self.object.title}'
        return context
