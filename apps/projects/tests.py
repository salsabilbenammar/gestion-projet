from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.urls import reverse

from apps.organization.models import Continent, Country, WorkLocation
from apps.accounts.models import Role
from .models import Project, Task, ProjectClass, Progress, ProjectStatus

User = get_user_model()


class ProjectTaskRulesTests(TestCase):
    def setUp(self):
        self.u1 = User.objects.create_user(
            email='a@test.com', password='x', first_name='A', last_name='One'
        )
        self.u2 = User.objects.create_user(
            email='b@test.com', password='x', first_name='B', last_name='Two'
        )
        continent = Continent.objects.create(name='Europe')
        country = Country.objects.create(name='France', continent=continent)
        site = WorkLocation.objects.create(
            company_name='LEONI Test', city='Paris', country=country
        )
        self.project = Project.objects.create(
            name='P1',
            project_class=ProjectClass.INTERNAL,
            continent=continent,
            country=country,
            work_location=site,
        )
        self.project.members.set([self.u1])

    def test_task_responsible_must_be_member(self):
        task = Task(
            project=self.project,
            title='T1',
            progress=Progress.P0,
            responsible=self.u2,
        )
        with self.assertRaises(ValidationError):
            task.full_clean()

    def test_task_responsible_ok_for_member(self):
        task = Task(
            project=self.project,
            title='T1',
            progress=Progress.P0,
            responsible=self.u1,
        )
        task.full_clean()
        task.save()
        self.assertEqual(Task.objects.count(), 1)

    def test_project_computed_progress_from_tasks(self):
        Task.objects.create(
            project=self.project,
            title='T1',
            progress=Progress.P0,
            responsible=self.u1,
        )
        Task.objects.create(
            project=self.project,
            title='T2',
            progress=Progress.P100,
            responsible=self.u1,
        )
        self.assertEqual(self.project.computed_progress, Progress.P50)

    def test_project_computed_progress_without_tasks(self):
        self.assertEqual(self.project.computed_progress, Progress.P0)

    def test_project_cannot_be_archived_before_100_percent(self):
        Task.objects.create(
            project=self.project,
            title='T1',
            progress=Progress.P75,
            responsible=self.u1,
        )
        self.project.status = ProjectStatus.ARCHIVED
        with self.assertRaises(ValidationError):
            self.project.full_clean()

    def test_project_can_be_archived_at_100_percent(self):
        Task.objects.create(
            project=self.project,
            title='T1',
            progress=Progress.P100,
            responsible=self.u1,
        )
        self.project.status = ProjectStatus.ARCHIVED
        self.project.full_clean()

    def test_archived_project_hidden_from_regular_user(self):
        Task.objects.create(
            project=self.project,
            title='T1',
            progress=Progress.P100,
            responsible=self.u1,
        )
        self.project.status = ProjectStatus.ARCHIVED
        self.project.save()

        client = Client()
        client.force_login(self.u1)
        response = client.get(reverse('projects:project_list'))
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'P1')

        response = client.get(reverse('projects:project_update', kwargs={'pk': self.project.pk}))
        self.assertEqual(response.status_code, 404)

    def test_stakeholder_analysis_save_on_archived_project(self):
        Task.objects.create(
            project=self.project,
            title='T1',
            progress=Progress.P100,
            responsible=self.u1,
        )
        self.project.status = ProjectStatus.ARCHIVED
        self.project.save()

        admin = User.objects.create_user(
            email='admin@test.com',
            password='x',
            first_name='Admin',
            last_name='User',
            role=Role.ADMIN,
        )
        client = Client()
        client.force_login(admin)
        url = reverse('projects:stakeholder_analysis', kwargs={'pk': self.project.pk})
        response = client.post(
            url,
            {'members': [self.u1.pk, self.u2.pk]},
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn(self.u2, self.project.members.all())
