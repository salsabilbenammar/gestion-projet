from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils.translation import gettext_lazy as _


class Role(models.TextChoices):
    ADMIN = 'Admin', _('Admin')
    USER = 'User', _('User')


class UserManager(BaseUserManager):
    """Manager for the custom User model (email as identifier)."""

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError(_('An email address is required.'))
        email = self.normalize_email(email)
        extra_fields.setdefault('role', Role.USER)
        extra_fields.setdefault('is_staff', False)
        extra_fields.setdefault('is_superuser', False)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('role', Role.ADMIN)
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        if extra_fields.get('is_staff') is not True:
            raise ValueError(_('Superuser must have is_staff=True.'))
        if extra_fields.get('is_superuser') is not True:
            raise ValueError(_('Superuser must have is_superuser=True.'))
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """
    Custom user matching the UML diagram.
    Business cascade: department → position
    Geo cascade: continent → country → LEONI site
    """

    email = models.EmailField(_('email'), unique=True, max_length=255)
    first_name = models.CharField(_('first name'), max_length=150)
    last_name = models.CharField(_('last name'), max_length=150)
    role = models.CharField(
        _('role'),
        max_length=10,
        choices=Role.choices,
        default=Role.USER,
    )
    department = models.ForeignKey(
        'organization.Department',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='users',
        verbose_name=_('department'),
    )
    poste = models.ForeignKey(
        'organization.Poste',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='users',
        verbose_name=_('position'),
    )
    continent = models.ForeignKey(
        'organization.Continent',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='users',
        verbose_name=_('continent'),
    )
    country = models.ForeignKey(
        'organization.Country',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='users',
        verbose_name=_('country'),
    )
    work_location = models.ForeignKey(
        'organization.WorkLocation',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='users',
        verbose_name=_('workplace'),
    )
    phone_number = models.CharField(_('phone number'), max_length=30, blank=True)

    is_active = models.BooleanField(_('active'), default=True)
    is_staff = models.BooleanField(_('staff status'), default=False)
    date_joined = models.DateTimeField(_('date joined'), auto_now_add=True)

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']

    class Meta:
        verbose_name = _('user')
        verbose_name_plural = _('users')
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f'{self.first_name} {self.last_name} <{self.email}>'

    @property
    def full_name(self):
        return f'{self.first_name} {self.last_name}'.strip()

    @property
    def is_admin(self):
        return self.role == Role.ADMIN or self.is_superuser

    def clean(self):
        from django.core.exceptions import ValidationError

        super().clean()
        if self.poste_id and self.department_id:
            if self.poste.department_id != self.department_id:
                raise ValidationError(
                    {'poste': _('The position must belong to the selected department.')}
                )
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

    def save(self, *args, **kwargs):
        if not self.role:
            self.role = Role.USER
        if self.poste_id and not self.department_id:
            self.department_id = self.poste.department_id
        if self.work_location_id:
            if not self.country_id:
                self.country_id = self.work_location.country_id
            if not self.continent_id:
                self.continent_id = self.work_location.country.continent_id
        elif self.country_id and not self.continent_id:
            self.continent_id = self.country.continent_id
        super().save(*args, **kwargs)
