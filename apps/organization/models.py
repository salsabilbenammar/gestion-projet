from django.db import models
from django.utils.translation import gettext_lazy as _


class Department(models.Model):
    """Département : id, nom, et liste de postes associés."""

    name = models.CharField(_('nom'), max_length=150, unique=True)

    class Meta:
        verbose_name = _('département')
        verbose_name_plural = _('départements')
        ordering = ['name']

    def __str__(self):
        return self.name


class Poste(models.Model):
    """Poste rattaché à un département."""

    name = models.CharField(_('nom'), max_length=255)
    department = models.ForeignKey(
        Department,
        on_delete=models.CASCADE,
        related_name='postes',
        verbose_name=_('département'),
    )

    class Meta:
        verbose_name = _('poste')
        verbose_name_plural = _('postes')
        ordering = ['name']
        unique_together = [('department', 'name')]

    def __str__(self):
        return f'{self.name} ({self.department.name})'


class Continent(models.Model):
    """Continent / région géographique."""

    name = models.CharField(_('nom'), max_length=100, unique=True)

    class Meta:
        verbose_name = _('continent')
        verbose_name_plural = _('continents')
        ordering = ['name']

    def __str__(self):
        return self.name


class Country(models.Model):
    """Pays rattaché à un continent."""

    name = models.CharField(_('nom'), max_length=100)
    continent = models.ForeignKey(
        Continent,
        on_delete=models.CASCADE,
        related_name='countries',
        verbose_name=_('continent'),
    )

    class Meta:
        verbose_name = _('pays')
        verbose_name_plural = _('pays')
        ordering = ['name']
        unique_together = [('continent', 'name')]

    def __str__(self):
        return f'{self.name} ({self.continent.name})'


class WorkLocation(models.Model):
    """Site LEONI (lieu de travail)."""

    company_name = models.CharField(_('entité'), max_length=255)
    city = models.CharField(_('ville / site'), max_length=255)
    country = models.ForeignKey(
        Country,
        on_delete=models.CASCADE,
        related_name='sites',
        verbose_name=_('pays'),
    )

    class Meta:
        verbose_name = _('lieu de travail')
        verbose_name_plural = _('lieux de travail')
        ordering = ['country__name', 'city', 'company_name']
        unique_together = [('country', 'company_name', 'city')]

    def __str__(self):
        return f'{self.company_name} — {self.city}'

    @property
    def label(self):
        return str(self)
