from django import forms
from django.contrib.auth import get_user_model

from apps.organization.models import Continent, Country, WorkLocation

from .models import Project, Task

User = get_user_model()

ORDER_INPUT_CLASS = 'form-control order-input'
ORDER_SELECT_CLASS = 'form-select order-input'


class ProjectForm(forms.ModelForm):
    """Project Order: core project fields (no team/status)."""

    class Meta:
        model = Project
        fields = (
            'name',
            'project_class',
            'project_type',
            'confidentiality_project',
            'confidentiality_data',
            'complexity',
            'account_name',
            'project_owner',
            'project_manager',
            'continent',
            'country',
            'work_location',
            'initial_situation',
            'project_objectives',
            'start_date',
            'end_date',
        )
        widgets = {
            'name': forms.TextInput(
                attrs={
                    'class': ORDER_INPUT_CLASS,
                    'placeholder': '-Please enter a name-',
                }
            ),
            'project_class': forms.Select(attrs={'class': ORDER_SELECT_CLASS}),
            'project_type': forms.TextInput(attrs={'class': ORDER_INPUT_CLASS}),
            'confidentiality_project': forms.Select(attrs={'class': ORDER_SELECT_CLASS}),
            'confidentiality_data': forms.Select(attrs={'class': ORDER_SELECT_CLASS}),
            'complexity': forms.Select(attrs={'class': ORDER_SELECT_CLASS}),
            'account_name': forms.TextInput(attrs={'class': ORDER_INPUT_CLASS}),
            'project_owner': forms.Select(attrs={'class': ORDER_SELECT_CLASS}),
            'project_manager': forms.Select(attrs={'class': ORDER_SELECT_CLASS}),
            'continent': forms.Select(attrs={'class': ORDER_SELECT_CLASS}),
            'country': forms.Select(attrs={'class': ORDER_SELECT_CLASS}),
            'work_location': forms.Select(attrs={'class': ORDER_SELECT_CLASS}),
            'start_date': forms.DateInput(attrs={'type': 'date', 'class': ORDER_INPUT_CLASS}),
            'end_date': forms.DateInput(attrs={'type': 'date', 'class': ORDER_INPUT_CLASS}),
            'initial_situation': forms.Textarea(attrs={'rows': 6, 'class': ORDER_INPUT_CLASS}),
            'project_objectives': forms.Textarea(attrs={'rows': 6, 'class': ORDER_INPUT_CLASS}),
        }
        labels = {
            'name': 'Project Name',
            'project_class': 'Project Class',
            'project_type': 'Project Type',
            'confidentiality_project': 'Confidentiality Of Project',
            'confidentiality_data': 'Confidentiality Of Project Data',
            'complexity': 'Project Complexity',
            'account_name': 'Account Name',
            'project_owner': 'Project Owner',
            'project_manager': 'Program / Project Manager',
            'continent': 'Continent',
            'country': 'Country',
            'work_location': 'LEONI Site',
            'initial_situation': 'Initial situation',
            'project_objectives': 'Project Objectives (Targets)',
            'start_date': 'Start date',
            'end_date': 'End date',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        users = User.objects.filter(is_active=True).order_by('last_name', 'first_name')
        self.fields['project_owner'].queryset = users
        self.fields['project_manager'].queryset = users
        self.fields['project_owner'].required = False
        self.fields['project_manager'].required = False
        self.fields['confidentiality_project'].required = False
        self.fields['confidentiality_data'].required = False
        self.fields['complexity'].required = False
        self.fields['project_owner'].label_from_instance = lambda u: u.full_name
        self.fields['project_manager'].label_from_instance = lambda u: u.full_name

        self.fields['continent'].queryset = Continent.objects.all()
        self.fields['continent'].required = False
        self.fields['country'].required = False
        self.fields['work_location'].required = False

        continent_id = self._value('continent')
        if continent_id:
            self.fields['country'].queryset = Country.objects.filter(continent_id=continent_id)
        else:
            self.fields['country'].queryset = Country.objects.none()

        country_id = self._value('country')
        if country_id:
            self.fields['work_location'].queryset = WorkLocation.objects.filter(
                country_id=country_id
            )
        else:
            self.fields['work_location'].queryset = WorkLocation.objects.none()

    def _value(self, field_name):
        if self.data.get(field_name):
            return self.data.get(field_name)
        attr = f'{field_name}_id'
        if self.instance and self.instance.pk and getattr(self.instance, attr, None):
            return getattr(self.instance, attr)
        return None

    def clean(self):
        cleaned = super().clean()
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

        start = cleaned.get('start_date')
        end = cleaned.get('end_date')
        if start and end and end < start:
            self.add_error('end_date', 'End date must be after start date.')
        return cleaned


class StakeholderAnalysisForm(forms.ModelForm):
    """Team, status and progress for a project."""

    members = forms.ModelMultipleChoiceField(
        queryset=User.objects.filter(is_active=True).order_by('last_name', 'first_name'),
        widget=forms.SelectMultiple(
            attrs={
                'id': 'id_members',
                'class': 'form-select js-members-select',
                'data-placeholder': 'Select team members…',
            }
        ),
        required=True,
        label='Project team',
        help_text='Select the people who will work on this project.',
    )

    class Meta:
        model = Project
        fields = ('members', 'status', 'progress')
        widgets = {
            'status': forms.Select(attrs={'class': ORDER_SELECT_CLASS}),
            'progress': forms.Select(attrs={'class': ORDER_SELECT_CLASS}),
        }
        labels = {
            'status': 'Status',
            'progress': 'Progress',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        users = User.objects.filter(is_active=True).order_by('last_name', 'first_name')
        self.fields['members'].queryset = users
        self.fields['members'].label_from_instance = (
            lambda u: f'{u.full_name} ({u.email})'
        )

    def clean(self):
        cleaned = super().clean()
        members = cleaned.get('members')
        owner = self.instance.project_owner if self.instance else None
        manager = self.instance.project_manager if self.instance else None

        if members is not None:
            member_list = list(members)
            member_ids = {u.pk for u in member_list}
            if owner and owner.pk not in member_ids:
                member_list.append(owner)
                member_ids.add(owner.pk)
            if manager and manager.pk not in member_ids:
                member_list.append(manager)
            cleaned['members'] = member_list
        return cleaned


class TaskForm(forms.ModelForm):
    """Task: responsible must be a project member."""

    class Meta:
        model = Task
        fields = (
            'title',
            'description',
            'start_date',
            'end_date',
            'progress',
            'responsible',
        )
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
            'description': forms.Textarea(attrs={'rows': 3}),
        }
        labels = {
            'title': 'Title',
            'description': 'Description',
            'start_date': 'Start date',
            'end_date': 'End date',
            'progress': 'Progress',
            'responsible': 'Responsible',
        }

    def __init__(self, *args, project=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.project = project or (self.instance.project if self.instance.pk else None)
        if self.project:
            self.fields['responsible'].queryset = self.project.members.filter(
                is_active=True
            ).order_by('last_name', 'first_name')
        else:
            self.fields['responsible'].queryset = User.objects.none()
        self.fields['responsible'].required = True

    def clean_responsible(self):
        responsible = self.cleaned_data.get('responsible')
        if responsible and self.project:
            if not self.project.members.filter(pk=responsible.pk).exists():
                raise forms.ValidationError(
                    'The responsible person must be part of this project team.'
                )
        return responsible

    def clean(self):
        cleaned = super().clean()
        start = cleaned.get('start_date')
        end = cleaned.get('end_date')
        if start and end and end < start:
            self.add_error('end_date', 'End date must be after start date.')
        return cleaned

    def save(self, commit=True):
        task = super().save(commit=False)
        if self.project:
            task.project = self.project
        if commit:
            task.save()
        return task


class TaskProgressForm(forms.ModelForm):
    """Only the responsible person can update progress percentage."""

    class Meta:
        model = Task
        fields = ('progress',)
        labels = {'progress': 'Progress (%)'}
