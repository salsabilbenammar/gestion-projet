from django import forms
from django.contrib.auth import get_user_model

from apps.organization.models import Continent, Country, WorkLocation

from .models import Project, Task, Progress

User = get_user_model()


class ProjectForm(forms.ModelForm):
    """Création / édition projet avec cascade workplace + équipe."""

    members = forms.ModelMultipleChoiceField(
        queryset=User.objects.filter(is_active=True).order_by('last_name', 'first_name'),
        widget=forms.SelectMultiple(
            attrs={
                'id': 'id_members',
                'class': 'form-select js-members-select',
                'data-placeholder': 'Choisir les membres de l’équipe…',
            }
        ),
        required=True,
        label='Équipe projet',
        help_text='Cliquez pour ouvrir la liste et sélectionner plusieurs personnes.',
    )

    class Meta:
        model = Project
        fields = (
            'name',
            'project_class',
            'project_type',
            'project_owner',
            'project_manager',
            'status',
            'start_date',
            'end_date',
            'account_name',
            'progress',
            'initial_situation',
            'project_objectives',
            'continent',
            'country',
            'work_location',
            'members',
        )
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
            'initial_situation': forms.Textarea(attrs={'rows': 3}),
            'project_objectives': forms.Textarea(attrs={'rows': 3}),
        }
        labels = {
            'name': 'Nom du projet',
            'project_class': 'Classe',
            'project_type': 'Type',
            'project_owner': 'Project owner',
            'project_manager': 'Project manager',
            'status': 'Statut',
            'start_date': 'Date début',
            'end_date': 'Date fin',
            'account_name': 'Account name',
            'progress': 'Avancement',
            'initial_situation': 'Situation initiale',
            'project_objectives': 'Objectifs',
            'continent': 'Continent',
            'country': 'Pays',
            'work_location': 'Site LEONI (workplace)',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        users = User.objects.filter(is_active=True).order_by('last_name', 'first_name')
        self.fields['project_owner'].queryset = users
        self.fields['project_manager'].queryset = users
        self.fields['project_owner'].required = False
        self.fields['project_manager'].required = False
        self.fields['members'].queryset = users
        self.fields['members'].label_from_instance = (
            lambda u: f'{u.full_name} ({u.email})'
        )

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
        members = cleaned.get('members')

        if country and continent and country.continent_id != continent.id:
            self.add_error('country', 'Le pays doit appartenir au continent sélectionné.')
        if site and country and site.country_id != country.id:
            self.add_error('work_location', 'Le site doit appartenir au pays sélectionné.')
        if site and not country:
            cleaned['country'] = site.country
            country = site.country
        if country and not continent:
            cleaned['continent'] = country.continent

        owner = cleaned.get('project_owner')
        manager = cleaned.get('project_manager')
        if members is not None:
            member_list = list(members)
            member_ids = {u.pk for u in member_list}
            if owner and owner.pk not in member_ids:
                member_list.append(owner)
                member_ids.add(owner.pk)
            if manager and manager.pk not in member_ids:
                member_list.append(manager)
            cleaned['members'] = member_list

        start = cleaned.get('start_date')
        end = cleaned.get('end_date')
        if start and end and end < start:
            self.add_error('end_date', 'La date de fin doit être après la date de début.')
        return cleaned


class TaskForm(forms.ModelForm):
    """Tâche : responsable limité aux membres du projet."""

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
            'title': 'Titre',
            'description': 'Description',
            'start_date': 'Date début',
            'end_date': 'Date fin',
            'progress': 'Avancement',
            'responsible': 'Responsable',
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
                    'Le responsable doit faire partie de l’équipe de ce projet.'
                )
        return responsible

    def clean(self):
        cleaned = super().clean()
        start = cleaned.get('start_date')
        end = cleaned.get('end_date')
        if start and end and end < start:
            self.add_error('end_date', 'La date de fin doit être après la date de début.')
        return cleaned

    def save(self, commit=True):
        task = super().save(commit=False)
        if self.project:
            task.project = self.project
        if commit:
            task.save()
        return task


class TaskProgressForm(forms.ModelForm):
    """Seul le responsable peut modifier le pourcentage d'avancement."""

    class Meta:
        model = Task
        fields = ('progress',)
        labels = {'progress': 'Avancement (%)'}

