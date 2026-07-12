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


class Project(models.Model):
    """
    Projet lié à un site LEONI (workplace) et à une équipe d'utilisateurs.
    Les tâches ne peuvent être affectées qu'aux membres sélectionnés.
    """

    name = models.CharField(_('nom'), max_length=255)
    project_class = models.CharField(
        _('classe'),
        max_length=20,
        choices=ProjectClass.choices,
    )
    project_type = models.CharField(_('type'), max_length=150, blank=True)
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
        _('statut'),
        max_length=20,
        choices=ProjectStatus.choices,
        default=ProjectStatus.ACTIVE,
    )
    start_date = models.DateField(_('date début'), null=True, blank=True)
    end_date = models.DateField(_('date fin'), null=True, blank=True)
    account_name = models.CharField(_('account name'), max_length=255, blank=True)
    progress = models.CharField(
        _('pourcentage'),
        max_length=10,
        choices=Progress.choices,
        default=Progress.P0,
    )
    initial_situation = models.TextField(_('situation initiale'), blank=True)
    project_objectives = models.TextField(_('objectifs'), blank=True)

    # Workplace = Site LEONI (cascade continent → pays → site)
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
        verbose_name=_('pays'),
    )
    work_location = models.ForeignKey(
        'organization.WorkLocation',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='projects',
        verbose_name=_('site LEONI / workplace'),
    )

    members = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name='projects',
        blank=True,
        verbose_name=_('équipe projet'),
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('projet')
        verbose_name_plural = _('projets')
        ordering = ['-created_at', 'name']

    def __str__(self):
        return self.name

    def clean(self):
        super().clean()
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValidationError({'end_date': _('La date de fin doit être après la date de début.')})
        if self.work_location_id and self.country_id:
            if self.work_location.country_id != self.country_id:
                raise ValidationError(
                    {'work_location': _('Le site doit appartenir au pays sélectionné.')}
                )
        if self.country_id and self.continent_id:
            if self.country.continent_id != self.continent_id:
                raise ValidationError(
                    {'country': _('Le pays doit appartenir au continent sélectionné.')}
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


class Task(models.Model):
    """Tâche d'un projet — responsable obligatoirement membre du projet."""

    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name='tasks',
        verbose_name=_('projet'),
    )
    title = models.CharField(_('titre'), max_length=255)
    description = models.TextField(_('description'), blank=True)
    start_date = models.DateField(_('date début'), null=True, blank=True)
    end_date = models.DateField(_('date fin'), null=True, blank=True)
    progress = models.CharField(
        _('avancement'),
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
        verbose_name=_('responsable'),
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('tâche')
        verbose_name_plural = _('tâches')
        ordering = ['start_date', 'title']

    def __str__(self):
        return f'{self.title} ({self.project.name})'

    def clean(self):
        super().clean()
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValidationError({'end_date': _('La date de fin doit être après la date de début.')})
        if self.responsible_id and self.project_id:
            if not self.project.members.filter(pk=self.responsible_id).exists():
                raise ValidationError(
                    {
                        'responsible': _(
                            'Le responsable doit faire partie de l’équipe sélectionnée pour ce projet.'
                        )
                    }
                )
