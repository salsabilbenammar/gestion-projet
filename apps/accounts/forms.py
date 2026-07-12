from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django import forms

from apps.organization.models import Continent, Country, Department, Poste, WorkLocation

from .models import User, Role


class CascadeFormMixin:
    """Cascades : département→poste et continent→pays→site."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # --- Département / poste ---
        self.fields['department'].queryset = Department.objects.all()
        self.fields['department'].required = False
        self.fields['poste'].required = False

        department_id = self._posted_or_instance('department')
        if department_id:
            self.fields['poste'].queryset = Poste.objects.filter(department_id=department_id)
        else:
            self.fields['poste'].queryset = Poste.objects.none()

        # --- Continent / pays / site ---
        self.fields['continent'].queryset = Continent.objects.all()
        self.fields['continent'].required = False
        self.fields['country'].required = False
        self.fields['work_location'].required = False
        self.fields['work_location'].label = 'Site LEONI'

        continent_id = self._posted_or_instance('continent')
        if continent_id:
            self.fields['country'].queryset = Country.objects.filter(continent_id=continent_id)
        else:
            self.fields['country'].queryset = Country.objects.none()

        country_id = self._posted_or_instance('country')
        if country_id:
            self.fields['work_location'].queryset = WorkLocation.objects.filter(
                country_id=country_id
            )
        else:
            self.fields['work_location'].queryset = WorkLocation.objects.none()

    def _posted_or_instance(self, field_name):
        if self.data.get(field_name):
            return self.data.get(field_name)
        attr = f'{field_name}_id'
        if self.instance and self.instance.pk and getattr(self.instance, attr, None):
            return getattr(self.instance, attr)
        return None

    def clean(self):
        cleaned = super().clean()

        department = cleaned.get('department')
        poste = cleaned.get('poste')
        if poste and department and poste.department_id != department.id:
            self.add_error('poste', 'Le poste doit appartenir au département sélectionné.')
        if poste and not department:
            cleaned['department'] = poste.department

        continent = cleaned.get('continent')
        country = cleaned.get('country')
        site = cleaned.get('work_location')

        if country and continent and country.continent_id != continent.id:
            self.add_error('country', 'Le pays doit appartenir au continent sélectionné.')
        if site and country and site.country_id != country.id:
            self.add_error('work_location', 'Le site doit appartenir au pays sélectionné.')
        if site and not country:
            cleaned['country'] = site.country
            country = site.country
        if country and not continent:
            cleaned['continent'] = country.continent

        return cleaned


class UserCreateForm(CascadeFormMixin, UserCreationForm):
    """Create form: role is forced to User and is not exposed in the form."""

    class Meta:
        model = User
        fields = (
            'email',
            'first_name',
            'last_name',
            'department',
            'poste',
            'continent',
            'country',
            'work_location',
            'phone_number',
            'password1',
            'password2',
        )
        labels = {
            'email': 'Email',
            'first_name': 'Prénom',
            'last_name': 'Nom',
            'department': 'Département',
            'poste': 'Poste',
            'continent': 'Continent',
            'country': 'Pays',
            'work_location': 'Site LEONI',
            'phone_number': 'Téléphone',
        }

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = Role.USER
        if commit:
            user.save()
        return user


class UserUpdateForm(CascadeFormMixin, forms.ModelForm):
    class Meta:
        model = User
        fields = (
            'email',
            'first_name',
            'last_name',
            'department',
            'poste',
            'continent',
            'country',
            'work_location',
            'phone_number',
            'is_active',
        )
        labels = {
            'email': 'Email',
            'first_name': 'Prénom',
            'last_name': 'Nom',
            'department': 'Département',
            'poste': 'Poste',
            'continent': 'Continent',
            'country': 'Pays',
            'work_location': 'Site LEONI',
            'phone_number': 'Téléphone',
            'is_active': 'Actif',
        }


class ProfileUpdateForm(CascadeFormMixin, forms.ModelForm):
    """L'utilisateur peut modifier uniquement certaines infos de son compte."""

    class Meta:
        model = User
        fields = (
            'first_name',
            'last_name',
            'phone_number',
            'department',
            'poste',
            'continent',
            'country',
            'work_location',
        )
        labels = {
            'first_name': 'Prénom',
            'last_name': 'Nom',
            'phone_number': 'Téléphone',
            'department': 'Département',
            'poste': 'Poste',
            'continent': 'Continent',
            'country': 'Pays',
            'work_location': 'Site LEONI',
        }


class EmailAuthenticationForm(forms.Form):
    email = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(
            attrs={
                'class': 'form-control form-control-lg',
                'placeholder': 'prenom.nom@leoni.com',
                'autocomplete': 'username',
            }
        ),
    )
    password = forms.CharField(
        label='Mot de passe',
        widget=forms.PasswordInput(
            attrs={
                'class': 'form-control form-control-lg',
                'placeholder': '••••••••',
                'autocomplete': 'current-password',
            }
        ),
    )


class UserAdminCreationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ('email', 'first_name', 'last_name')


class UserAdminChangeForm(UserChangeForm):
    class Meta:
        model = User
        fields = (
            'email',
            'first_name',
            'last_name',
            'role',
            'department',
            'poste',
            'continent',
            'country',
            'work_location',
            'phone_number',
            'is_active',
            'is_staff',
            'is_superuser',
            'groups',
            'user_permissions',
        )
