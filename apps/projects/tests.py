from unittest.mock import patch

from django.test import TestCase, Client, override_settings
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.urls import reverse
from django.core import mail

from apps.organization.models import Continent, Country, WorkLocation
from apps.accounts.models import Role
from .models import Project, Task, ProjectClass, Progress, ProjectStatus
from .services import notify_project_completed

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


class ProjectCompletedEmailTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            email='admin@test.com',
            password='x',
            first_name='Admin',
            last_name='User',
            role=Role.ADMIN,
        )
        self.member = User.objects.create_user(
            email='member@test.com',
            password='x',
            first_name='Member',
            last_name='One',
        )
        self.other = User.objects.create_user(
            email='other@test.com',
            password='x',
            first_name='Other',
            last_name='User',
        )
        continent = Continent.objects.create(name='Europe')
        country = Country.objects.create(name='France', continent=continent)
        site = WorkLocation.objects.create(
            company_name='LEONI Test',
            city='Paris',
            country=country,
        )
        self.project = Project.objects.create(
            name='Completed Project',
            project_class=ProjectClass.INTERNAL,
            continent=continent,
            country=country,
            work_location=site,
        )
        self.project.members.set([self.member])
        Task.objects.create(
            project=self.project,
            title='T1',
            progress=Progress.P100,
            responsible=self.member,
        )

    def _archive_via_web(self):
        client = Client()
        client.force_login(self.admin)
        url = reverse('projects:project_update', kwargs={'pk': self.project.pk})
        return client.post(
            url,
            {
                'name': self.project.name,
                'project_class': self.project.project_class,
                'status': ProjectStatus.ARCHIVED,
                'continent': self.project.continent_id,
                'country': self.project.country_id,
                'work_location': self.project.work_location_id,
            },
            follow=True,
        )

    @override_settings(
        EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
        DEFAULT_FROM_EMAIL='test@leoni.com',
    )
    def test_notify_sends_email_to_project_members(self):
        self.project.status = ProjectStatus.ARCHIVED
        self.project.save()
        mail.outbox.clear()
        notify_project_completed(self.project, ProjectStatus.ACTIVE)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn(self.member.email, mail.outbox[0].to)
        self.assertNotIn(self.other.email, mail.outbox[0].to)

    @override_settings(
        EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
        DEFAULT_FROM_EMAIL='test@leoni.com',
    )
    def test_email_sent_when_project_becomes_archived(self):
        mail.outbox.clear()
        response = self._archive_via_web()
        self.project.refresh_from_db()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.project.status, ProjectStatus.ARCHIVED)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn(self.member.email, mail.outbox[0].to)
        self.assertIn('Completed Project', mail.outbox[0].subject)

    @override_settings(
        EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
        DEFAULT_FROM_EMAIL='test@leoni.com',
    )
    @patch('apps.projects.views.notify_project_completed')
    def test_archive_via_web_triggers_notification(self, mock_notify):
        response = self._archive_via_web()
        self.project.refresh_from_db()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.project.status, ProjectStatus.ARCHIVED)
        mock_notify.assert_called_once()
        project_arg, previous_status = mock_notify.call_args[0]
        self.assertEqual(project_arg.pk, self.project.pk)
        self.assertEqual(previous_status, ProjectStatus.ACTIVE)

    @override_settings(
        EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
        DEFAULT_FROM_EMAIL='test@leoni.com',
    )
    def test_no_email_when_project_already_archived(self):
        self.project.status = ProjectStatus.ARCHIVED
        self.project.save()

        mail.outbox.clear()
        notify_project_completed(self.project, ProjectStatus.ARCHIVED)
        self.assertEqual(len(mail.outbox), 0)

    def test_email_failure_does_not_block_project_update(self):
        with patch(
            'apps.projects.services.email_service.EmailService.send_project_completed_notifications',
            side_effect=RuntimeError('SMTP unavailable'),
        ):
            response = self._archive_via_web()

        self.project.refresh_from_db()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.project.status, ProjectStatus.ARCHIVED)
