import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0002_user_department_alter_user_poste'),
        ('organization', '0002_continent_country_worklocation'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='user',
            name='work_location',
        ),
        migrations.AddField(
            model_name='user',
            name='continent',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='users',
                to='organization.continent',
                verbose_name='continent',
            ),
        ),
        migrations.AddField(
            model_name='user',
            name='country',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='users',
                to='organization.country',
                verbose_name='pays',
            ),
        ),
        migrations.AddField(
            model_name='user',
            name='work_location',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='users',
                to='organization.worklocation',
                verbose_name='lieu de travail',
            ),
        ),
    ]
