from django.db import models
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views.generic import (
    ListView,
    DetailView,
    CreateView,
    UpdateView,
    DeleteView,
    TemplateView,
)
from django.views import View
from datetime import date

from apps.common.mixins import AdminRequiredMixin

from .context import set_current_project, get_current_project
from .forms import (
    ProjectForm,
    StakeholderAnalysisForm,
    TaskForm,
    TaskProgressForm,
    SubTaskForm,
    SubTaskFormSet,
)
from .models import Project, Task, SubTask, ProjectStatus, Progress
from .services import notify_project_completed

ACCESS_DENIED_MODIFY = 'You do not have access to modify this.'


def _projects_for_user(user):
    qs = Project.objects.all()
    if not user.is_admin:
        qs = qs.filter(status=ProjectStatus.ACTIVE)
    return qs


def _sort_tasks_by_end_date(items):
    return sorted(items, key=lambda x: (x['end_date'] is None, x['end_date'] or date.max))


def _build_my_task_items(user):
    items = []

    tasks = Task.objects.filter(responsible=user).select_related('project', 'responsible')
    if not user.is_admin:
        tasks = tasks.filter(project__status=ProjectStatus.ACTIVE)

    for task in tasks:
        items.append(
            {
                'kind': 'task',
                'task': task,
                'subtask': None,
                'project': task.project,
                'parent_title': None,
                'title': task.title,
                'end_date': task.end_date,
                'duration_days': task.duration_days,
                'progress': task.progress,
                'edit_url': reverse(
                    'projects:task_update',
                    kwargs={'project_pk': task.project_id, 'task_pk': task.pk},
                ),
            }
        )

    subtasks = SubTask.objects.filter(responsible=user).select_related(
        'task', 'task__project', 'responsible'
    )
    if not user.is_admin:
        subtasks = subtasks.filter(task__project__status=ProjectStatus.ACTIVE)

    for subtask in subtasks:
        items.append(
            {
                'kind': 'subtask',
                'task': subtask.task,
                'subtask': subtask,
                'project': subtask.task.project,
                'parent_title': subtask.task.title,
                'title': subtask.title,
                'end_date': subtask.end_date,
                'duration_days': subtask.duration_days,
                'progress': subtask.progress,
                'edit_url': reverse(
                    'projects:subtask_update',
                    kwargs={
                        'project_pk': subtask.task.project_id,
                        'task_pk': subtask.task_id,
                        'subtask_pk': subtask.pk,
                    },
                ),
            }
        )

    return _sort_tasks_by_end_date(items)


class MyTasksView(LoginRequiredMixin, TemplateView):
    """Tasks and sub-tasks assigned to the current user, sorted by end date."""

    template_name = 'projects/my_tasks.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        items = _build_my_task_items(self.request.user)
        context['task_items'] = items
        today = date.today()
        context['stats'] = {
            'total': len(items),
            'done': sum(1 for item in items if item['progress'] == Progress.P100),
            'urgent': sum(
                1 for item in items
                if item['end_date'] and item['end_date'] >= today
                and (item['end_date'] - today).days <= 7
                and item['progress'] != Progress.P100
            ),
        }
        return context


class ProjectListView(LoginRequiredMixin, ListView):
    model = Project
    template_name = 'projects/project_list.html'
    context_object_name = 'projects'
    paginate_by = 10

    def get_queryset(self):
        return _projects_for_user(self.request.user).select_related(
            'continent',
            'country',
            'work_location',
            'project_owner',
            'project_manager',
        ).prefetch_related('members', 'tasks', 'tasks__subtasks')


    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        qs = self.get_queryset()
        context['stats'] = {
            'total': qs.count(),
            'active': qs.filter(status=ProjectStatus.ACTIVE).count(),
            'archived': qs.filter(status=ProjectStatus.ARCHIVED).count(),
            'completed': sum(
                1 for project in qs if project.computed_progress == Progress.P100
            ),
        }
        return context


class ProjectDetailView(LoginRequiredMixin, DetailView):
    model = Project
    template_name = 'projects/project_detail.html'
    context_object_name = 'project'

    def get_queryset(self):
        return _projects_for_user(self.request.user).select_related(
            'continent',
            'country',
            'work_location',
            'project_owner',
            'project_manager',
        ).prefetch_related('members', 'tasks__responsible', 'tasks__subtasks')

    def get(self, request, *args, **kwargs):
        response = super().get(request, *args, **kwargs)
        set_current_project(request, self.object)
        return response


class ProjectCreateView(AdminRequiredMixin, CreateView):
    model = Project
    form_class = ProjectForm
    template_name = 'projects/project_form.html'

    def form_valid(self, form):
        messages.success(self.request, 'Project created successfully.')
        response = super().form_valid(form)
        set_current_project(self.request, self.object)
        return response

    def get_success_url(self):
        return reverse('projects:project_update', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Project Order'
        context['submit_label'] = 'Create'
        context['can_edit'] = True
        return context


class ProjectUpdateView(LoginRequiredMixin, UpdateView):
    """Project Order for an existing project: admin edits, users consult only."""

    model = Project
    form_class = ProjectForm
    template_name = 'projects/project_form.html'
    context_object_name = 'project'

    def get_queryset(self):
        return _projects_for_user(self.request.user).select_related(
            'continent',
            'country',
            'work_location',
            'project_owner',
            'project_manager',
        ).prefetch_related('tasks', 'tasks__subtasks')

    def get(self, request, *args, **kwargs):
        response = super().get(request, *args, **kwargs)
        set_current_project(request, self.object)
        return response

    def post(self, request, *args, **kwargs):
        if not request.user.is_admin:
            messages.error(request, ACCESS_DENIED_MODIFY)
            return redirect('projects:project_update', pk=kwargs['pk'])
        return super().post(request, *args, **kwargs)

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        if not self.request.user.is_admin:
            for field in form.fields.values():
                field.disabled = True
        return form

    def get_success_url(self):
        return reverse('projects:project_update', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        previous_status = (
            Project.objects.filter(pk=self.object.pk)
            .values_list('status', flat=True)
            .first()
        )
        messages.success(self.request, 'Project Order saved.')
        response = super().form_valid(form)
        if previous_status is not None:
            notify_project_completed(self.object, previous_status)
        if (
            previous_status != ProjectStatus.ARCHIVED
            and self.object.status == ProjectStatus.ARCHIVED
        ):
            messages.info(self.request, 'Project archived successfully.')
            current = get_current_project(self.request)
            if current and current.pk == self.object.pk:
                set_current_project(self.request, None)
        else:
            set_current_project(self.request, self.object)
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Project Order'
        context['submit_label'] = 'Save'
        context['can_edit'] = self.request.user.is_admin
        return context


class ProjectDeleteView(AdminRequiredMixin, DeleteView):
    model = Project
    template_name = 'projects/project_confirm_delete.html'
    context_object_name = 'project'
    success_url = reverse_lazy('projects:project_list')

    def form_valid(self, form):
        project = self.get_object()
        current = get_current_project(self.request)
        if current and current.pk == project.pk:
            set_current_project(self.request, None)
        messages.success(self.request, 'Project deleted.')
        return super().form_valid(form)


class StakeholderAnalysisListView(AdminRequiredMixin, ListView):
    """Redirect to selected project, or list projects to pick one."""

    model = Project
    template_name = 'projects/stakeholder_analysis_list.html'
    context_object_name = 'projects'
    paginate_by = 20

    def dispatch(self, request, *args, **kwargs):
        current = get_current_project(request)
        if current:
            return redirect('projects:stakeholder_analysis', pk=current.pk)
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        return Project.objects.select_related(
            'project_owner',
            'project_manager',
            'country',
        ).prefetch_related('members', 'tasks', 'tasks__subtasks')


class StakeholderAnalysisView(AdminRequiredMixin, UpdateView):
    model = Project
    form_class = StakeholderAnalysisForm
    template_name = 'projects/stakeholder_analysis.html'
    context_object_name = 'project'

    def get_queryset(self):
        return Project.objects.prefetch_related('members')

    def get(self, request, *args, **kwargs):
        response = super().get(request, *args, **kwargs)
        set_current_project(request, self.object)
        return response

    def get_success_url(self):
        return reverse('projects:project_detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        messages.success(self.request, 'Stakeholder analysis saved.')
        response = super().form_valid(form)
        set_current_project(self.request, self.object)
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Stakeholder Analysis'
        context['submit_label'] = 'Save'
        return context


class TaskListView(AdminRequiredMixin, ListView):
    """Redirect to selected project tasks, or list projects to pick one."""

    model = Project
    template_name = 'projects/task_list.html'
    context_object_name = 'projects'
    paginate_by = 20

    def dispatch(self, request, *args, **kwargs):
        current = get_current_project(request)
        if current:
            return redirect('projects:project_tasks', pk=current.pk)
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        return Project.objects.annotate(
            task_count=models.Count('tasks')
        ).select_related('project_manager').prefetch_related(
            'tasks', 'tasks__subtasks'
        ).order_by('-created_at')


class ProjectTasksView(LoginRequiredMixin, DetailView):
    """Tasks for a single project."""

    model = Project
    template_name = 'projects/project_tasks.html'
    context_object_name = 'project'

    def get_queryset(self):
        return _projects_for_user(self.request.user).prefetch_related(
            'tasks__responsible',
            'tasks__subtasks__responsible',
            'members',
        )

    def get(self, request, *args, **kwargs):
        response = super().get(request, *args, **kwargs)
        set_current_project(request, self.object)
        return response


class TaskCreateView(LoginRequiredMixin, CreateView):
    model = Task
    form_class = TaskForm
    template_name = 'projects/task_form.html'

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        self.project = get_object_or_404(_projects_for_user(request.user), pk=kwargs['project_pk'])
        set_current_project(request, self.project)
        if not request.user.is_admin:
            messages.error(request, ACCESS_DENIED_MODIFY)
            return redirect('projects:project_tasks', pk=self.project.pk)
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['project'] = self.project
        return kwargs

    def get_subtask_formset(self):
        kwargs = {'form_kwargs': {'project': self.project}}
        if self.request.method == 'POST':
            kwargs['data'] = self.request.POST
        if getattr(self, 'object', None):
            kwargs['instance'] = self.object
        return SubTaskFormSet(**kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['project'] = self.project
        context['title'] = f'New task — {self.project.name}'
        context['submit_label'] = 'Create'
        context['can_edit_responsible'] = True
        context['can_manage_subtasks'] = True
        context['subtask_formset'] = self.get_subtask_formset()
        return context

    def form_valid(self, form):
        self.object = form.save()
        subtask_formset = SubTaskFormSet(
            self.request.POST,
            instance=self.object,
            form_kwargs={'project': self.project},
        )
        if subtask_formset.is_valid():
            subtask_formset.save()
            messages.success(self.request, 'Task created.')
            return redirect(self.get_success_url())
        return self.render_to_response(
            self.get_context_data(form=form, subtask_formset=subtask_formset)
        )

    def get_success_url(self):
        return reverse('projects:project_tasks', kwargs={'pk': self.project.pk})


class TaskUpdateView(LoginRequiredMixin, UpdateView):
    model = Task
    form_class = TaskForm
    template_name = 'projects/task_form.html'
    context_object_name = 'task'
    pk_url_kwarg = 'task_pk'

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        self.project = get_object_or_404(_projects_for_user(request.user), pk=kwargs['project_pk'])
        set_current_project(request, self.project)
        if not request.user.is_admin:
            if self.project.status != ProjectStatus.ACTIVE:
                messages.error(request, ACCESS_DENIED_MODIFY)
                return redirect('projects:project_tasks', pk=self.project.pk)
            task = get_object_or_404(
                Task,
                pk=kwargs['task_pk'],
                project=self.project,
            )
            if task.responsible_id != request.user.id:
                messages.error(request, ACCESS_DENIED_MODIFY)
                return redirect('projects:project_tasks', pk=self.project.pk)
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        return Task.objects.filter(project=self.project)

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        if not self.request.user.is_admin:
            form.fields['responsible'].disabled = True
        return form

    def _can_manage_subtasks(self):
        if self.request.user.is_admin:
            return True
        task = getattr(self, 'object', None)
        return task and task.responsible_id == self.request.user.id

    def get_subtask_formset(self):
        kwargs = {
            'instance': self.object,
            'form_kwargs': {'project': self.project},
        }
        if self.request.method == 'POST':
            kwargs['data'] = self.request.POST
        return SubTaskFormSet(**kwargs)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['project'] = self.project
        return kwargs

    def get_success_url(self):
        return reverse('projects:project_tasks', kwargs={'pk': self.project.pk})

    def form_valid(self, form):
        self.object = form.save()
        if self._can_manage_subtasks():
            subtask_formset = SubTaskFormSet(
                self.request.POST,
                instance=self.object,
                form_kwargs={'project': self.project},
            )
            if not subtask_formset.is_valid():
                return self.render_to_response(
                    self.get_context_data(form=form, subtask_formset=subtask_formset)
                )
            subtask_formset.save()
        messages.success(self.request, 'Task updated.')
        return redirect(self.get_success_url())

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['project'] = self.project
        context['title'] = f'Edit task — {self.project.name}'
        context['submit_label'] = 'Save'
        context['can_edit_responsible'] = self.request.user.is_admin
        context['can_manage_subtasks'] = self._can_manage_subtasks()
        if context['can_manage_subtasks']:
            context.setdefault('subtask_formset', self.get_subtask_formset())
        return context


class TaskDeleteView(LoginRequiredMixin, DeleteView):
    model = Task
    template_name = 'projects/task_confirm_delete.html'
    context_object_name = 'task'
    pk_url_kwarg = 'task_pk'

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        self.project = get_object_or_404(_projects_for_user(request.user), pk=kwargs['project_pk'])
        set_current_project(request, self.project)
        if not request.user.is_admin:
            messages.error(request, ACCESS_DENIED_MODIFY)
            return redirect('projects:project_tasks', pk=self.project.pk)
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
        self.project = get_object_or_404(_projects_for_user(request.user), pk=kwargs['project_pk'])
        set_current_project(request, self.project)
        if not request.user.is_admin:
            if self.project.status != ProjectStatus.ACTIVE:
                messages.error(request, ACCESS_DENIED_MODIFY)
                return redirect('projects:project_tasks', pk=self.project.pk)
            task = get_object_or_404(
                Task,
                pk=kwargs['task_pk'],
                project=self.project,
            )
            if task.responsible_id != request.user.id:
                messages.error(request, ACCESS_DENIED_MODIFY)
                return redirect('projects:project_tasks', pk=self.project.pk)
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        return Task.objects.filter(project=self.project)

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


class SubTaskUpdateView(LoginRequiredMixin, UpdateView):
    """Edit a sub-task — admin or assigned responsible."""

    model = SubTask
    form_class = SubTaskForm
    template_name = 'projects/subtask_form.html'
    context_object_name = 'subtask'
    pk_url_kwarg = 'subtask_pk'

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        self.project = get_object_or_404(_projects_for_user(request.user), pk=kwargs['project_pk'])
        self.parent_task = get_object_or_404(
            Task,
            pk=kwargs['task_pk'],
            project=self.project,
        )
        set_current_project(request, self.project)
        subtask = get_object_or_404(
            SubTask,
            pk=kwargs['subtask_pk'],
            task=self.parent_task,
        )
        if not request.user.is_admin:
            if self.project.status != ProjectStatus.ACTIVE:
                messages.error(request, ACCESS_DENIED_MODIFY)
                return redirect('projects:my_tasks')
            if subtask.responsible_id != request.user.id:
                messages.error(request, ACCESS_DENIED_MODIFY)
                return redirect('projects:my_tasks')
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        return SubTask.objects.filter(task=self.parent_task)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['project'] = self.project
        return kwargs

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        if not self.request.user.is_admin:
            form.fields['responsible'].disabled = True
        return form

    def get_success_url(self):
        if self.request.user.is_admin:
            return reverse(
                'projects:task_update',
                kwargs={'project_pk': self.project.pk, 'task_pk': self.parent_task.pk},
            )
        return reverse('projects:my_tasks')

    def form_valid(self, form):
        messages.success(self.request, 'Sub-task updated.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['project'] = self.project
        context['parent_task'] = self.parent_task
        context['title'] = f'Edit sub-task — {self.parent_task.title}'
        context['submit_label'] = 'Save'
        context['can_edit_responsible'] = self.request.user.is_admin
        return context
