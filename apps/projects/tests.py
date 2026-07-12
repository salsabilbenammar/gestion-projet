from django.test import TestCase
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError

from apps.organization.models import Continent, Country, WorkLocation
from .models import Project, Task, ProjectClass, Progress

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
