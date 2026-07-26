from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django import forms

from apps.organization.models import Continent, Country, Department, Poste, WorkLocation

from .models import User, Role


class CascadeFormMixin:
    """Cascades: department→position and continent→country→site."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # --- Department / position ---
        self.fields['department'].queryset = Department.objects.all()
        self.fields['department'].required = False
        self.fields['poste'].required = False

        department_id = self._posted_or_instance('department')
        if department_id:
            self.fields['poste'].queryset = Poste.objects.filter(department_id=department_id)
        else:
            self.fields['poste'].queryset = Poste.objects.none()

        # --- Continent / country / site ---
        self.fields['continent'].queryset = Continent.objects.all()
        self.fields['continent'].required = False
        self.fields['country'].required = False
        self.fields['work_location'].required = False
        self.fields['work_location'].label = 'LEONI site'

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
            self.add_error('poste', 'The position must belong to the selected department.')
        if poste and not department:
            cleaned['department'] = poste.department

        continent = cleaned.get('continent')
        country = cleaned.get('country')
        site = cleaned.get('work_location')

        if country and continent and country.continent_id != continent.id:
            self.add_error('country', 'The country must belong to the selected continent.')
        if site and country and site.country_id != country.id:
            self.add_error('work_location', 'The site must belong to the selected country.')
        if site and not country:
            cleaned['country'] = site.country
            country = site.country
        if country and not continent:
            cleaned['continent'] = country.continent

        return cleaned


class UserCreateForm(CascadeFormMixin, UserCreationForm):
    """Create form: role is forced to User and is not exposed in the form."""

    PASSWORD_HELP = (
        'Use at least 8 characters including uppercase, lowercase, a number, and a symbol. '
        'Avoid names or email parts.'
    )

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
            'first_name': 'First name',
            'last_name': 'Last name',
            'department': 'Department',
            'poste': 'Position',
            'continent': 'Continent',
            'country': 'Country',
            'work_location': 'LEONI site',
            'phone_number': 'Phone',
            'password1': 'Password',
            'password2': 'Password confirmation',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        password_attrs = {
            'autocomplete': 'new-password',
            'class': 'form-control js-password-field',
        }
        self.fields['password1'].widget.attrs.update(password_attrs)
        self.fields['password2'].widget.attrs.update(password_attrs)
        self.fields['password1'].help_text = self.PASSWORD_HELP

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
            'first_name': 'First name',
            'last_name': 'Last name',
            'department': 'Department',
            'poste': 'Position',
            'continent': 'Continent',
            'country': 'Country',
            'work_location': 'LEONI site',
            'phone_number': 'Phone',
            'is_active': 'Active',
        }


class ProfileUpdateForm(CascadeFormMixin, forms.ModelForm):
    """Users can update only some of their account fields."""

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
            'first_name': 'First name',
            'last_name': 'Last name',
            'phone_number': 'Phone',
            'department': 'Department',
            'poste': 'Position',
            'continent': 'Continent',
            'country': 'Country',
            'work_location': 'LEONI site',
        }


class EmailAuthenticationForm(forms.Form):
    email = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(
            attrs={
                'class': 'form-control form-control-lg',
                'placeholder': 'firstname.lastname@leoni.com',
                'autocomplete': 'username',
            }
        ),
    )
    password = forms.CharField(
        label='Password',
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
