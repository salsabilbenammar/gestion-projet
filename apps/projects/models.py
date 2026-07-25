from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils.translation import gettext_lazy as _


class ProjectClass(models.TextChoices):
    CUSTOMER = 'customer', _('Customer')
    INFRASTRUCTURE = 'infrastructure', _('Infrastructure')
    INTERNAL = 'internal', _('Internal')


class ProjectStatus(models.TextChoices):
    ACTIVE = 'active', _('Active')
    ARCHIVED = 'archived', _('Archived')


class Progress(models.TextChoices):
    P0 = '0%', '0%'
    P25 = '25%', '25%'
    P50 = '50%', '50%'
    P75 = '75%', '75%'
    P100 = '100%', '100%'

    @classmethod
    def to_percent(cls, value):
        mapping = {
            cls.P0: 0,
            cls.P25: 25,
            cls.P50: 50,
            cls.P75: 75,
            cls.P100: 100,
        }
        return mapping.get(value, 0)

    @classmethod
    def from_percent(cls, percent):
        rounded = min(100, max(0, round(percent / 25) * 25))
        return {
            0: cls.P0,
            25: cls.P25,
            50: cls.P50,
            75: cls.P75,
            100: cls.P100,
        }[rounded]


class ConfidentialityLevel(models.TextChoices):
    PUBLIC = 'public', _('Public')
    INTERNAL = 'internal', _('Internal')
    CONFIDENTIAL = 'confidential', _('Confidential')
    STRICTLY_CONFIDENTIAL = 'strictly_confidential', _('Strictly confidential')


class ProjectComplexity(models.TextChoices):
    LOW = 'low', _('Low')
    MEDIUM = 'medium', _('Medium')
    HIGH = 'high', _('High')
    VERY_HIGH = 'very_high', _('Very high')


class Project(models.Model):
    """
    Project linked to a LEONI site (workplace) and a user team.
    Tasks can only be assigned to selected members.
    """

    name = models.CharField(_('name'), max_length=255)
    project_class = models.CharField(
        _('class'),
        max_length=20,
        choices=ProjectClass.choices,
    )
    project_type = models.CharField(_('type'), max_length=150, blank=True)
    confidentiality_project = models.CharField(
        _('confidentiality of project'),
        max_length=30,
        choices=ConfidentialityLevel.choices,
        blank=True,
        default='',
    )
    confidentiality_data = models.CharField(
        _('confidentiality of project data'),
        max_length=30,
        choices=ConfidentialityLevel.choices,
        blank=True,
        default='',
    )
    complexity = models.CharField(
        _('project complexity'),
        max_length=20,
        choices=ProjectComplexity.choices,
        blank=True,
        default='',
    )
    project_owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='owned_projects',
        verbose_name=_('project owner'),
    )
    project_manager = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='managed_projects',
        verbose_name=_('project manager'),
    )
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=ProjectStatus.choices,
        default=ProjectStatus.ACTIVE,
    )
    start_date = models.DateField(_('start date'), null=True, blank=True)
    end_date = models.DateField(_('end date'), null=True, blank=True)
    account_name = models.CharField(_('account name'), max_length=255, blank=True)
    progress = models.CharField(
        _('progress'),
        max_length=10,
        choices=Progress.choices,
        default=Progress.P0,
    )
    initial_situation = models.TextField(_('initial situation'), blank=True)
    project_objectives = models.TextField(_('objectives'), blank=True)

    # Workplace = LEONI site (cascade continent → country → site)
    continent = models.ForeignKey(
        'organization.Continent',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='projects',
        verbose_name=_('continent'),
    )
    country = models.ForeignKey(
        'organization.Country',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='projects',
        verbose_name=_('country'),
    )
    work_location = models.ForeignKey(
        'organization.WorkLocation',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='projects',
        verbose_name=_('LEONI site / workplace'),
    )

    members = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name='projects',
        blank=True,
        verbose_name=_('project team'),
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('project')
        verbose_name_plural = _('projects')
        ordering = ['-created_at', 'name']

    def __str__(self):
        return self.name

    def clean(self):
        super().clean()
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValidationError({'end_date': _('End date must be after start date.')})
        if self.work_location_id and self.country_id:
            if self.work_location.country_id != self.country_id:
                raise ValidationError(
                    {'work_location': _('The site must belong to the selected country.')}
                )
        if self.country_id and self.continent_id:
            if self.country.continent_id != self.continent_id:
                raise ValidationError(
                    {'country': _('The country must belong to the selected continent.')}
                )
        if self.status == ProjectStatus.ARCHIVED and self.computed_progress != Progress.P100:
            becoming_archived = not self.pk
            if self.pk:
                previous_status = (
                    Project.objects.filter(pk=self.pk)
                    .values_list('status', flat=True)
                    .first()
                )
                becoming_archived = previous_status != ProjectStatus.ARCHIVED
            if becoming_archived:
                raise ValidationError(
                    {
                        'status': _(
                            'A project can only be archived when task progress reaches 100%.'
                        )
                    }
                )

    def save(self, *args, **kwargs):
        if self.work_location_id:
            if not self.country_id:
                self.country_id = self.work_location.country_id
            if not self.continent_id:
                self.continent_id = self.work_location.country.continent_id
        elif self.country_id and not self.continent_id:
            self.continent_id = self.country.continent_id
        super().save(*args, **kwargs)

    def get_task_progress_percents(self):
        """Numeric progress values from this project's tasks and sub-tasks."""
        percents = []
        for task in self.tasks.all():
            percents.append(Progress.to_percent(task.progress))
            for subtask in task.subtasks.all():
                percents.append(Progress.to_percent(subtask.progress))
        return percents

    @property
    def computed_progress(self):
        """Average task progress mapped to the nearest progress level."""
        percents = self.get_task_progress_percents()
        if not percents:
            return Progress.P0
        average = sum(percents) / len(percents)
        return Progress.from_percent(average)

    def sync_progress_from_tasks(self, save=True):
        """Persist task-based progress on the project record."""
        self.progress = self.computed_progress
        if save:
            self.save(update_fields=['progress', 'updated_at'])


class Task(models.Model):
    """Project task — responsible must be a project member."""

    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name='tasks',
        verbose_name=_('project'),
    )
    title = models.CharField(_('title'), max_length=255)
    description = models.TextField(_('description'), blank=True)
    start_date = models.DateField(_('start date'), null=True, blank=True)
    end_date = models.DateField(_('end date'), null=True, blank=True)
    progress = models.CharField(
        _('progress'),
        max_length=10,
        choices=Progress.choices,
        default=Progress.P0,
    )
    responsible = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='tasks',
        verbose_name=_('responsible'),
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('task')
        verbose_name_plural = _('tasks')
        ordering = ['start_date', 'title']

    def __str__(self):
        return f'{self.title} ({self.project.name})'

    def clean(self):
        super().clean()
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValidationError({'end_date': _('End date must be after start date.')})
        if self.responsible_id and self.project_id:
            if not self.project.members.filter(pk=self.responsible_id).exists():
                raise ValidationError(
                    {
                        'responsible': _(
                            'The responsible person must be part of this project team.'
                        )
                    }
                )

    @property
    def duration_days(self):
        if self.start_date and self.end_date:
            return (self.end_date - self.start_date).days + 1
        return None

    @property
    def progress_level(self):
        return self.progress.replace('%', '')


class SubTask(models.Model):
    """Sub-task under a project task — can have its own responsible."""

    task = models.ForeignKey(
        Task,
        on_delete=models.CASCADE,
        related_name='subtasks',
        verbose_name=_('parent task'),
    )
    title = models.CharField(_('title'), max_length=255)
    description = models.TextField(_('description'), blank=True)
    start_date = models.DateField(_('start date'), null=True, blank=True)
    end_date = models.DateField(_('end date'), null=True, blank=True)
    progress = models.CharField(
        _('progress'),
        max_length=10,
        choices=Progress.choices,
        default=Progress.P0,
    )
    responsible = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_subtasks',
        verbose_name=_('responsible'),
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('sub-task')
        verbose_name_plural = _('sub-tasks')
        ordering = ['start_date', 'title']

    def __str__(self):
        return f'{self.title} ({self.task.title})'

    @property
    def project(self):
        return self.task.project

    @property
    def duration_days(self):
        if self.start_date and self.end_date:
            return (self.end_date - self.start_date).days + 1
        return None

    @property
    def progress_level(self):
        return self.progress.replace('%', '')

    def clean(self):
        super().clean()
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValidationError({'end_date': _('End date must be after start date.')})
        if self.responsible_id and self.task_id:
            if not self.task.project.members.filter(pk=self.responsible_id).exists():
                raise ValidationError(
                    {
                        'responsible': _(
                            'The responsible person must be part of this project team.'
                        )
                    }
                )


