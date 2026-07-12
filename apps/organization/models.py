from django.db import models
from django.utils.translation import gettext_lazy as _


class Department(models.Model):
    """Department with associated positions."""

    name = models.CharField(_('name'), max_length=150, unique=True)

    class Meta:
        verbose_name = _('department')
        verbose_name_plural = _('departments')
        ordering = ['name']

    def __str__(self):
        return self.name


class Poste(models.Model):
    """Position linked to a department."""

    name = models.CharField(_('name'), max_length=255)
    department = models.ForeignKey(
        Department,
        on_delete=models.CASCADE,
        related_name='postes',
        verbose_name=_('department'),
    )

    class Meta:
        verbose_name = _('position')
        verbose_name_plural = _('positions')
        ordering = ['name']
        unique_together = [('department', 'name')]

    def __str__(self):
        return f'{self.name} ({self.department.name})'


class Continent(models.Model):
    """Continent / geographic region."""

    name = models.CharField(_('name'), max_length=100, unique=True)

    class Meta:
        verbose_name = _('continent')
        verbose_name_plural = _('continents')
        ordering = ['name']

    def __str__(self):
        return self.name


class Country(models.Model):
    """Country linked to a continent."""

    name = models.CharField(_('name'), max_length=100)
    continent = models.ForeignKey(
        Continent,
        on_delete=models.CASCADE,
        related_name='countries',
        verbose_name=_('continent'),
    )

    class Meta:
        verbose_name = _('country')
        verbose_name_plural = _('countries')
        ordering = ['name']
        unique_together = [('continent', 'name')]

    def __str__(self):
        return f'{self.name} ({self.continent.name})'


class WorkLocation(models.Model):
    """LEONI site (workplace)."""

    company_name = models.CharField(_('entity'), max_length=255)
    city = models.CharField(_('city / site'), max_length=255)
    country = models.ForeignKey(
        Country,
        on_delete=models.CASCADE,
        related_name='sites',
        verbose_name=_('country'),
    )

    class Meta:
        verbose_name = _('workplace')
        verbose_name_plural = _('workplaces')
        ordering = ['country__name', 'city', 'company_name']
        unique_together = [('country', 'company_name', 'city')]

    def __str__(self):
        return f'{self.company_name} — {self.city}'

    @property
    def label(self):
        return str(self)
